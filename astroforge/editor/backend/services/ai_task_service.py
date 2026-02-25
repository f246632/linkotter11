#!/usr/bin/env python3
"""AI task orchestration service for the ASTROFORGE dashboard.

This module coordinates Claude AI, the precompiler, and the conversation
system to power all AI-driven dashboard features: per-issue fixes, batch
fix-all, structured-data audits, and SEO opportunity discovery.

Services:
    AITaskService: Main orchestration class

Architecture:
    FastAPI Route → AITaskService → ClaudeDaemon / PrecompilerService
                                  → ConversationService (persistence)

Global instance management::

    from editor.backend.services.ai_task_service import init_ai_task_service, get_ai_task_service

    # At app startup:
    init_ai_task_service(project_root, precompiler_service)

    # In route handlers:
    service = get_ai_task_service()

Example:
    >>> from pathlib import Path
    >>> from editor.backend.services.ai_task_service import AITaskService
    >>> from editor.backend.services.precompiler_service import PrecompilerService
    >>> ps = PrecompilerService(project_root=Path("/path/to/project"))
    >>> service = AITaskService(project_root=Path("/path/to/project"), precompiler_service=ps)
    >>> result = service.fix_issue(
    ...     project_id="tejl-agency",
    ...     rule_id="SEO003",
    ...     affected_file="pages/home.yaml",
    ...     message="Missing meta description",
    ...     field_path="meta_description",
    ...     issue_context="",
    ... )
    >>> result["success"]
    True
"""
import logging
import re
from pathlib import Path
from typing import Any

try:
    from editor.backend.claude_daemon import claude_daemon
    from editor.backend.prompts.seo_system_prompt import build_prompt
    from editor.backend.services.conversation_service import ConversationService
    from editor.backend.services.precompiler_service import PrecompilerService
except ImportError:
    from claude_daemon import claude_daemon  # type: ignore[no-redef]
    from prompts.seo_system_prompt import build_prompt  # type: ignore[no-redef]
    from services.conversation_service import ConversationService  # type: ignore[no-redef]
    from services.precompiler_service import PrecompilerService  # type: ignore[no-redef]

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level helpers
# ---------------------------------------------------------------------------


def _extract_yaml_fix(text: str) -> str | None:
    """Return the content of the first ```yaml ... ``` block in *text*.

    Strips the fences and returns the inner YAML string, or ``None`` if no
    fenced YAML block is found.

    Args:
        text: Raw text that may contain one or more fenced code blocks.

    Returns:
        YAML content string (without fences) or ``None``.

    Example:
        >>> _extract_yaml_fix("Here is the fix:\\n```yaml\\nfoo: bar\\n```")
        'foo: bar'
        >>> _extract_yaml_fix("No code block here") is None
        True
    """
    match = re.search(r"```yaml\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return None


def _read_file_safe(path: Path, max_chars: int = 3000) -> str:
    """Read a file and return its content, capped at *max_chars*.

    Returns the string ``"(not readable)"`` on any :class:`OSError`.

    Args:
        path: Filesystem path to read.
        max_chars: Maximum number of characters to return. Defaults to 3000.

    Returns:
        File content string (possibly truncated) or ``"(not readable)"``.

    Example:
        >>> from pathlib import Path
        >>> _read_file_safe(Path("/nonexistent/file.yaml"))
        '(not readable)'
    """
    try:
        content = path.read_text(encoding="utf-8")
        return content[:max_chars]
    except OSError:
        return "(not readable)"


# ---------------------------------------------------------------------------
# AITaskService
# ---------------------------------------------------------------------------


class AITaskService:
    """Orchestrates all AI-powered dashboard features.

    Connects the Claude daemon, the precompiler, and the conversation
    service to produce per-issue fixes, batch fixes, structured-data audits,
    and broad SEO opportunity reports — each persisted as a conversation
    thread for the dashboard inbox.

    Attributes:
        project_root: Absolute path to the ASTROFORGE project root.
        precompiler_service: Shared :class:`PrecompilerService` instance.
        conversation_service: :class:`ConversationService` instance bound to
            the same project root.

    Example:
        >>> from pathlib import Path
        >>> from editor.backend.services.precompiler_service import PrecompilerService
        >>> ps = PrecompilerService(project_root=Path.cwd())
        >>> svc = AITaskService(project_root=Path.cwd(), precompiler_service=ps)
    """

    def __init__(self, project_root: Path, precompiler_service: PrecompilerService) -> None:
        """Initialise the AI task service.

        Args:
            project_root: Absolute path to the ASTROFORGE project root (the
                directory that contains ``config/``, ``.astroforge/``, etc.).
            precompiler_service: An initialised
                :class:`~editor.backend.services.precompiler_service.PrecompilerService`
                instance used for project analysis.

        Example:
            >>> svc = AITaskService(project_root=Path.cwd(), precompiler_service=ps)
            >>> svc.project_root == Path.cwd()
            True
        """
        self.project_root = project_root
        self.precompiler_service = precompiler_service
        self.conversation_service = ConversationService(project_root)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def fix_issue(
        self,
        project_id: str,
        rule_id: str,
        affected_file: str,
        message: str,
        field_path: str | None,
        issue_context: str,
    ) -> dict[str, Any]:
        """Ask Claude to diagnose and fix a single precompiler issue.

        Reads the affected YAML file (up to 3 000 chars), builds a
        structured prompt, calls the Claude daemon, persists the exchange
        as a conversation thread, and returns a YAML fix if Claude produced
        one.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            rule_id: Precompiler rule identifier (e.g. ``"SEO003"``).
            affected_file: Path of the problematic file relative to the
                project's ``config/<project_id>/`` directory.
            message: Human-readable issue description from the precompiler.
            field_path: Optional dot-notation path to the specific field
                (e.g. ``"meta_description"``).
            issue_context: Any additional user-supplied context for the fix.

        Returns:
            Dictionary with keys:

            - ``success`` (bool)
            - ``conversation_id`` (str | None)
            - ``guidance`` (str | None) — full Claude response
            - ``yaml_fix`` (str | None) — first YAML block from response
            - ``affected_file`` (str)
            - ``error`` (str | None)

        Example:
            >>> result = svc.fix_issue(
            ...     project_id="tejl-agency",
            ...     rule_id="SEO003",
            ...     affected_file="pages/home.yaml",
            ...     message="Missing meta description",
            ...     field_path="meta_description",
            ...     issue_context="",
            ... )
            >>> result["success"]
            True
        """
        try:
            config_dir = self.project_root / "config" / project_id
            file_content = _read_file_safe(config_dir / affected_file)

            task_prompt = (
                f"You are reviewing a configuration issue in an ASTROFORGE website project.\n\n"
                f"PROJECT: {project_id}\n"
                f"RULE: {rule_id}\n"
                f"ISSUE: {message}\n"
                f"AFFECTED FILE: {affected_file}\n"
                f"FIELD PATH: {field_path or 'N/A'}\n"
                f"ADDITIONAL CONTEXT: {issue_context or 'None provided'}\n\n"
                f"AFFECTED FILE CONTENT:\n"
                f"```yaml\n{file_content}\n```\n\n"
                f"Please provide:\n"
                f"1. A clear explanation of WHY this issue exists\n"
                f"2. Specific YAML changes to fix it (use ```yaml code blocks)\n"
                f"3. Any SEO / structured-data implications\n\n"
                f"Lead with the fix. Be direct and actionable."
            )

            full_prompt = build_prompt(task_prompt)
            logger.info("Calling Claude for fix_issue: rule=%s file=%s", rule_id, affected_file)
            response = claude_daemon.generate_config(full_prompt, timeout=120)

            # Persist to conversation inbox
            conv = self.conversation_service.create_conversation(
                project_id=project_id,
                task_type="precompiler_fix",
                title=f"{rule_id} - {affected_file}",
                initial_message=task_prompt,
                metadata={"rule_id": rule_id, "affected_file": affected_file},
            )
            self.conversation_service.add_message(
                project_id=project_id,
                conversation_id=conv["id"],
                role="assistant",
                content=response,
            )

            yaml_fix = _extract_yaml_fix(response)

            return {
                "success": True,
                "conversation_id": conv["id"],
                "guidance": response,
                "yaml_fix": yaml_fix,
                "affected_file": affected_file,
                "error": None,
            }

        except Exception as exc:
            logger.exception("fix_issue failed for rule=%s file=%s", rule_id, affected_file)
            return {
                "success": False,
                "conversation_id": None,
                "guidance": None,
                "yaml_fix": None,
                "affected_file": affected_file,
                "error": str(exc),
            }

    def fix_all(
        self,
        project_id: str,
        severity_filter: list[str],
        max_issues: int,
    ) -> dict[str, Any]:
        """Ask Claude to fix multiple precompiler issues in one batch.

        Runs project analysis, filters issues by severity, calls Claude for
        each issue (failures are captured individually so the batch continues),
        and persists the entire session as a single conversation thread.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            severity_filter: List of severity values to include, e.g.
                ``["error", "warning"]``.  An empty list means *all* severities.
            max_issues: Upper bound on the number of issues to process.

        Returns:
            Dictionary with keys:

            - ``success`` (bool)
            - ``conversation_id`` (str | None)
            - ``total_issues`` (int) — total issues found before limiting
            - ``fixed_count`` (int) — number that received a Claude response
            - ``fixes`` (list[dict]) — per-issue results, each containing
              ``rule_id``, ``affected_file``, ``yaml_fix``, ``error``
            - ``error`` (str | None) — top-level error if analysis itself failed

        Example:
            >>> result = svc.fix_all(
            ...     project_id="tejl-agency",
            ...     severity_filter=["error"],
            ...     max_issues=10,
            ... )
            >>> result["success"]
            True
        """
        try:
            analysis = self.precompiler_service.analyze_project(project_id)
            if not analysis.get("success"):
                return {
                    "success": False,
                    "conversation_id": None,
                    "total_issues": 0,
                    "fixed_count": 0,
                    "fixes": [],
                    "error": analysis.get("error", "Analysis failed"),
                }

            all_issues: list[dict[str, Any]] = analysis.get("issues", [])

            # Apply severity filter
            if severity_filter:
                filtered = [i for i in all_issues if i.get("severity") in severity_filter]
            else:
                filtered = list(all_issues)

            total_issues = len(filtered)
            issues_to_fix = filtered[:max_issues]

            logger.info(
                "fix_all: project=%s total=%d capped=%d",
                project_id,
                total_issues,
                len(issues_to_fix),
            )

            # Create one conversation for the whole batch
            summary_message = (
                f"Batch fix requested for project '{project_id}'.\n"
                f"Severity filter: {severity_filter or 'all'}.\n"
                f"Total matching issues: {total_issues}. Processing: {len(issues_to_fix)}."
            )
            conv = self.conversation_service.create_conversation(
                project_id=project_id,
                task_type="precompiler_fix",
                title=f"Fix All - {len(issues_to_fix)} issues",
                initial_message=summary_message,
                metadata={
                    "severity_filter": severity_filter,
                    "total_issues": total_issues,
                    "capped_at": len(issues_to_fix),
                },
            )

            fixes: list[dict[str, Any]] = []
            fixed_count = 0

            for issue in issues_to_fix:
                rule_id: str = issue.get("rule_id", "UNKNOWN")
                affected_file: str = issue.get("affected_file", "")
                issue_message: str = issue.get("message", "")
                field_path: str | None = issue.get("field_path")

                try:
                    config_dir = self.project_root / "config" / project_id
                    file_content = _read_file_safe(config_dir / affected_file)

                    issue_prompt = (
                        f"Fix the following ASTROFORGE config issue.\n\n"
                        f"PROJECT: {project_id}\n"
                        f"RULE: {rule_id}\n"
                        f"ISSUE: {issue_message}\n"
                        f"FILE: {affected_file}\n"
                        f"FIELD: {field_path or 'N/A'}\n\n"
                        f"FILE CONTENT:\n```yaml\n{file_content}\n```\n\n"
                        f"Provide the corrected YAML using a ```yaml code block."
                    )

                    full_prompt = build_prompt(issue_prompt)
                    response = claude_daemon.generate_config(full_prompt, timeout=120)

                    yaml_fix = _extract_yaml_fix(response)

                    self.conversation_service.add_message(
                        project_id=project_id,
                        conversation_id=conv["id"],
                        role="assistant",
                        content=f"### {rule_id} — {affected_file}\n\n{response}",
                        metadata={"rule_id": rule_id, "affected_file": affected_file},
                    )

                    fixes.append(
                        {
                            "rule_id": rule_id,
                            "affected_file": affected_file,
                            "yaml_fix": yaml_fix,
                            "error": None,
                        }
                    )
                    fixed_count += 1

                except Exception as issue_exc:
                    logger.warning(
                        "fix_all: Claude call failed for rule=%s file=%s: %s",
                        rule_id,
                        affected_file,
                        issue_exc,
                    )
                    fixes.append(
                        {
                            "rule_id": rule_id,
                            "affected_file": affected_file,
                            "yaml_fix": None,
                            "error": str(issue_exc),
                        }
                    )

            return {
                "success": True,
                "conversation_id": conv["id"],
                "total_issues": total_issues,
                "fixed_count": fixed_count,
                "fixes": fixes,
                "error": None,
            }

        except Exception as exc:
            logger.exception("fix_all failed for project=%s", project_id)
            return {
                "success": False,
                "conversation_id": None,
                "total_issues": 0,
                "fixed_count": 0,
                "fixes": [],
                "error": str(exc),
            }

    def fix_structured_data(
        self,
        project_id: str,
        page_ids: list[str],
    ) -> dict[str, Any]:
        """Audit structured data (JSON-LD) across project pages with Claude.

        Scans ``config/<project_id>/pages/`` for YAML page files, optionally
        restricted to *page_ids*, then asks Claude to identify missing or
        inconsistent Schema.org structured data and return per-page YAML
        additions.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            page_ids: List of page IDs to restrict the audit to.  Pass an
                empty list to audit all pages.

        Returns:
            Dictionary with keys:

            - ``success`` (bool)
            - ``conversation_id`` (str | None)
            - ``pages_analyzed`` (int)
            - ``issues_found`` (list[Any]) — parsed from Claude's response
            - ``error`` (str | None)

        Example:
            >>> result = svc.fix_structured_data(
            ...     project_id="tejl-agency",
            ...     page_ids=[],
            ... )
            >>> result["success"]
            True
        """
        try:
            pages_dir = self.project_root / "config" / project_id / "pages"
            page_files = sorted(pages_dir.rglob("*.yaml")) if pages_dir.exists() else []

            # Filter to requested page IDs when specified
            if page_ids:
                page_files = [
                    p for p in page_files if any(pid in p.stem or pid in str(p) for pid in page_ids)
                ]

            pages_analyzed = len(page_files)
            logger.info(
                "fix_structured_data: project=%s pages=%d",
                project_id,
                pages_analyzed,
            )

            # Build a summary of each page file (name + first 400 chars)
            page_summaries: list[str] = []
            for pf in page_files:
                snippet = _read_file_safe(pf, max_chars=400)
                page_summaries.append(f"### {pf.relative_to(pages_dir)}\n```yaml\n{snippet}\n```")

            pages_block = "\n\n".join(page_summaries) if page_summaries else "(no pages found)"

            task_prompt = (
                f"You are auditing the structured data (JSON-LD / Schema.org) for the "
                f"ASTROFORGE project '{project_id}'.\n\n"
                f"PAGES ANALYSED ({pages_analyzed}):\n\n"
                f"{pages_block}\n\n"
                f"Please:\n"
                f"1. Identify pages that are missing JSON-LD blocks (Organisation, Service, "
                f"FAQ, BreadcrumbList, Article, etc.).\n"
                f"2. Flag inconsistencies between pages (e.g. mismatched business name, "
                f"missing BreadcrumbList on inner pages).\n"
                f"3. Return specific YAML additions for each page that needs a fix — use "
                f"```yaml code blocks labelled with the filename.\n\n"
                f"Be systematic. Cover every page that needs attention."
            )

            full_prompt = build_prompt(task_prompt)
            response = claude_daemon.generate_config(full_prompt, timeout=120)

            conv = self.conversation_service.create_conversation(
                project_id=project_id,
                task_type="structured_data",
                title=f"Structured Data Audit - {project_id}",
                initial_message=task_prompt,
                metadata={"pages_analyzed": pages_analyzed, "page_ids": page_ids},
            )
            self.conversation_service.add_message(
                project_id=project_id,
                conversation_id=conv["id"],
                role="assistant",
                content=response,
            )

            # Best-effort parse of issues: collect labelled yaml blocks as issues
            issues_found: list[Any] = _parse_structured_data_issues(response)

            return {
                "success": True,
                "conversation_id": conv["id"],
                "pages_analyzed": pages_analyzed,
                "issues_found": issues_found,
                "error": None,
            }

        except Exception as exc:
            logger.exception("fix_structured_data failed for project=%s", project_id)
            return {
                "success": False,
                "conversation_id": None,
                "pages_analyzed": 0,
                "issues_found": [],
                "error": str(exc),
            }

    def find_opportunities(
        self,
        project_id: str,
        focus_areas: list[str],
    ) -> dict[str, Any]:
        """Discover SEO improvement opportunities across a project with Claude.

        Collects site metadata and a sample of page files, then asks Claude
        for a comprehensive SEO analysis covering the requested focus areas.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            focus_areas: List of focus area tags to include in the analysis.
                Supported values: ``"schema"``, ``"meta"``, ``"content"``,
                ``"interlinks"``.  An empty list activates all areas.

        Returns:
            Dictionary with keys:

            - ``success`` (bool)
            - ``conversation_id`` (str | None)
            - ``opportunities`` (list[dict]) — each with ``type``, ``priority``,
              ``title``, ``description``, ``yaml_fix``
            - ``total_found`` (int)
            - ``error`` (str | None)

        Example:
            >>> result = svc.find_opportunities(
            ...     project_id="tejl-agency",
            ...     focus_areas=["schema", "meta"],
            ... )
            >>> result["success"]
            True
        """
        try:
            config_dir = self.project_root / "config" / project_id

            # Read site config
            site_config_content = _read_file_safe(config_dir / "site_config.yaml", max_chars=2000)

            # Collect up to 5 page files for the sample
            pages_dir = config_dir / "pages"
            page_files = sorted(pages_dir.rglob("*.yaml"))[:5] if pages_dir.exists() else []
            page_snippets: list[str] = []
            for pf in page_files:
                snippet = _read_file_safe(pf, max_chars=500)
                page_snippets.append(f"#### {pf.relative_to(config_dir)}\n```yaml\n{snippet}\n```")

            # List all pages for context
            all_page_names = (
                [str(p.relative_to(config_dir)) for p in sorted(pages_dir.rglob("*.yaml"))]
                if pages_dir.exists()
                else []
            )

            # Determine which focus areas to cover
            active_areas = (
                focus_areas if focus_areas else ["schema", "meta", "content", "interlinks"]
            )
            area_instructions: list[str] = []
            if "schema" in active_areas:
                area_instructions.append(
                    "SCHEMA: Identify missing or incomplete Schema.org structured data "
                    "(Organisation, Service, FAQ, BreadcrumbList, Article, LocalBusiness, etc.)."
                )
            if "meta" in active_areas:
                area_instructions.append(
                    "META: Evaluate meta titles and meta descriptions — length, keyword "
                    "alignment, uniqueness, and missing entries."
                )
            if "content" in active_areas:
                area_instructions.append(
                    "CONTENT: Assess content structure, heading hierarchy (H1/H2/H3), "
                    "thin-content pages, and search-intent alignment."
                )
            if "interlinks" in active_areas:
                area_instructions.append(
                    "INTERLINKS: Find internal linking opportunities between existing pages "
                    "to improve crawl depth and topical authority."
                )

            areas_block = "\n".join(f"- {instr}" for instr in area_instructions)
            pages_block = "\n\n".join(page_snippets) if page_snippets else "(no pages sampled)"
            all_pages_list = "\n".join(f"  - {n}" for n in all_page_names) or "  (none)"

            task_prompt = (
                f"Perform a comprehensive SEO opportunity analysis for the ASTROFORGE "
                f"project '{project_id}'.\n\n"
                f"SITE CONFIG:\n```yaml\n{site_config_content}\n```\n\n"
                f"ALL PAGES ({len(all_page_names)}):\n{all_pages_list}\n\n"
                f"PAGE SAMPLES (first {len(page_files)}):\n\n{pages_block}\n\n"
                f"FOCUS AREAS:\n{areas_block}\n\n"
                f"For each opportunity found, provide:\n"
                f"- type: one of schema | meta | content | interlinks\n"
                f"- priority: high | medium | low\n"
                f"- title: short label (max 80 chars)\n"
                f"- description: what needs to change and why\n"
                f"- yaml_fix: concrete YAML addition/change in a ```yaml block "
                f"(or 'N/A' if not directly expressible as YAML)\n\n"
                f"List every opportunity. Be exhaustive and concrete."
            )

            full_prompt = build_prompt(task_prompt)
            logger.info(
                "find_opportunities: project=%s focus=%s",
                project_id,
                active_areas,
            )
            response = claude_daemon.generate_config(full_prompt, timeout=180)

            conv = self.conversation_service.create_conversation(
                project_id=project_id,
                task_type="opportunity",
                title=f"SEO Opportunities - {project_id}",
                initial_message=task_prompt,
                metadata={"focus_areas": active_areas, "pages_total": len(all_page_names)},
            )
            self.conversation_service.add_message(
                project_id=project_id,
                conversation_id=conv["id"],
                role="assistant",
                content=response,
            )

            opportunities = _parse_opportunities(response)

            return {
                "success": True,
                "conversation_id": conv["id"],
                "opportunities": opportunities,
                "total_found": len(opportunities),
                "error": None,
            }

        except Exception as exc:
            logger.exception("find_opportunities failed for project=%s", project_id)
            return {
                "success": False,
                "conversation_id": None,
                "opportunities": [],
                "total_found": 0,
                "error": str(exc),
            }


# ---------------------------------------------------------------------------
# Response parsing helpers (module-level, not public API)
# ---------------------------------------------------------------------------


def _parse_structured_data_issues(response: str) -> list[Any]:
    """Extract structured-data issues from a Claude response.

    Collects all fenced YAML blocks together with the heading immediately
    preceding each block (if any) as a simple list of dicts.

    Args:
        response: Raw text response from Claude.

    Returns:
        List of dicts, each with keys ``"label"`` and ``"yaml_fix"``.
        Returns an empty list if no fenced YAML blocks are found.
    """
    issues: list[Any] = []
    # Split on yaml fences and collect each block with its preceding heading
    segments = re.split(r"```yaml\n(.*?)```", response, flags=re.DOTALL)
    # segments: [pre0, block1, inter1, block2, inter2, ...]
    for i in range(1, len(segments), 2):
        block = segments[i].strip()
        preceding = segments[i - 1]
        # Find last heading-like line before the block
        heading_match = re.search(r"(?:^|\n)#+\s*(.+?)(?:\n|$)", preceding)
        label = heading_match.group(1).strip() if heading_match else f"issue_{(i // 2) + 1}"
        issues.append({"label": label, "yaml_fix": block})
    return issues


def _parse_opportunities(response: str) -> list[dict[str, Any]]:
    """Parse a structured list of SEO opportunities from a Claude response.

    Performs best-effort extraction. For each YAML block found, constructs
    an opportunity dict.  Falls back to a single generic entry containing
    the full response when no structured content is detected.

    Args:
        response: Raw text response from Claude.

    Returns:
        List of opportunity dicts, each containing ``type``, ``priority``,
        ``title``, ``description``, and ``yaml_fix``.
    """
    opportunities: list[dict[str, Any]] = []

    # Look for blocks introduced by lines like "**type:** schema"
    # Split response around numbered items or markdown headings
    # Strategy: find all heading-separated sections and extract fields
    sections = re.split(r"\n(?:#+\s|\d+\.\s|\*\*\d+\*\*\s)", response)
    for section in sections[1:]:  # skip preamble before first heading
        if len(section.strip()) < 20:
            continue

        def _field(key: str, text: str) -> str:
            """Extract a named field value from a text section."""
            m = re.search(
                rf"(?:^|\n)\s*[-*]?\s*\*?{re.escape(key)}\*?\s*[:\-]\s*(.+?)(?:\n|$)",
                text,
                re.IGNORECASE,
            )
            return m.group(1).strip() if m else ""

        opp_type = _field("type", section) or "general"
        priority = _field("priority", section) or "medium"
        title = _field("title", section) or section.split("\n")[0][:80]
        description = _field("description", section) or ""
        yaml_fix = _extract_yaml_fix(section)

        opportunities.append(
            {
                "type": opp_type,
                "priority": priority,
                "title": title[:80],
                "description": description,
                "yaml_fix": yaml_fix,
            }
        )

    if not opportunities and response.strip():
        # Fallback: return the whole response as a single generic opportunity
        opportunities.append(
            {
                "type": "general",
                "priority": "medium",
                "title": "SEO Opportunities",
                "description": response[:500],
                "yaml_fix": _extract_yaml_fix(response),
            }
        )

    return opportunities


# ---------------------------------------------------------------------------
# Global instance management
# ---------------------------------------------------------------------------

_ai_task_service: AITaskService | None = None


def init_ai_task_service(project_root: Path, precompiler_service: PrecompilerService) -> None:
    """Initialise the module-level :class:`AITaskService` singleton.

    Must be called once at application startup before any route handler
    calls :func:`get_ai_task_service`.

    Args:
        project_root: Absolute path to the ASTROFORGE project root.
        precompiler_service: Initialised
            :class:`~editor.backend.services.precompiler_service.PrecompilerService`
            instance.

    Example:
        >>> from pathlib import Path
        >>> from editor.backend.services.precompiler_service import PrecompilerService
        >>> ps = PrecompilerService(project_root=Path.cwd())
        >>> init_ai_task_service(project_root=Path.cwd(), precompiler_service=ps)
    """
    global _ai_task_service
    _ai_task_service = AITaskService(project_root, precompiler_service)
    logger.info("AITaskService initialised (project_root=%s)", project_root)


def get_ai_task_service() -> AITaskService:
    """Return the module-level :class:`AITaskService` singleton.

    Raises:
        RuntimeError: If :func:`init_ai_task_service` has not been called.

    Returns:
        The singleton :class:`AITaskService` instance.

    Example:
        >>> svc = get_ai_task_service()
        >>> isinstance(svc, AITaskService)
        True
    """
    if _ai_task_service is None:
        raise RuntimeError(
            "AITaskService has not been initialised. "
            "Call init_ai_task_service() at application startup."
        )
    return _ai_task_service
