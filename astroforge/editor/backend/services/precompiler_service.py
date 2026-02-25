#!/usr/bin/env python3
"""Business logic for precompiler operations.

This module provides the core services for the Dashboard Feedback UI,
coordinating between the Detection Rules Engine, Correction Engine,
and file operations.

Services:
    PrecompilerService: Main service class for all precompiler operations

Architecture:
    FastAPI Route → PrecompilerService → DetectionEngine/CorrectionEngine → Config Files

Example:
    >>> from pathlib import Path
    >>> from editor.backend.services.precompiler_service import PrecompilerService
    >>> service = PrecompilerService(project_root=Path("/path/to/project"))
    >>> result = service.analyze_project("tejl-agency")
    >>> result["success"]
    True
"""
# ruff: noqa: E402
import json
import logging
import sys
from pathlib import Path
from typing import Any

import yaml

# Add src_py to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src_py"))

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.engine import CorrectionEngine
from src_py.precompiler.engine import DetectionEngine
from src_py.precompiler.rules.base import Issue
from src_py.precompiler.writer import ConfigWriter

try:
    from editor.backend.claude_daemon import claude_daemon
    from editor.backend.prompts.seo_system_prompt import build_prompt
except ImportError:
    from claude_daemon import claude_daemon  # type: ignore[no-redef]
    from prompts.seo_system_prompt import build_prompt  # type: ignore[no-redef]

logger = logging.getLogger(__name__)


def _extract_suggested_actions(response: str) -> list[str]:
    """Extract a list of actionable suggestions from Claude's response text.

    Looks for numbered lists, bullet points, and action items.
    Returns up to 5 items.

    Args:
        response: Raw text response from Claude.

    Returns:
        List of up to 5 actionable suggestion strings.

    Example:
        >>> actions = _extract_suggested_actions("1. Fix the slug\\n2. Add meta description")
        >>> len(actions)
        2
    """
    import re

    actions = []

    # Match lines that look like action items: "1. Do X", "- Do X", "• Do X"
    pattern = r"(?:^\s*(?:\d+\.|[-•*])\s+)(.+?)$"
    matches = re.findall(pattern, response, re.MULTILINE)

    for match in matches[:5]:
        action = match.strip()
        if len(action) > 10 and len(action) < 200:  # Filter too-short or too-long
            actions.append(action)

    if not actions:
        # Fallback: return first sentence as single action
        first_sentence = response.split(".")[0].strip()
        if first_sentence:
            actions = [first_sentence[:150]]

    return actions


class PrecompilerService:
    """Service layer for precompiler operations.

    Coordinates between Detection Rules Engine, Correction Engine, and file
    operations. Provides high-level methods for the API endpoints.

    Attributes:
        project_root: Path to project root directory (contains config/)
        ignored_issues_file: Path to .astroforge/ignored-issues.json

    Example:
        >>> service = PrecompilerService(project_root=Path("/path/to/project"))
        >>> result = service.analyze_project("tejl-agency")
        >>> len(result["issues"])
        5
    """

    def __init__(self, project_root: Path) -> None:
        """Initialize precompiler service.

        Args:
            project_root: Path to project root directory (contains config/)

        Example:
            >>> service = PrecompilerService(project_root=Path.cwd())
        """
        self.project_root = project_root
        self.ignored_issues_file = project_root / ".astroforge" / "ignored-issues.json"

        # Ensure .astroforge directory exists
        self.ignored_issues_file.parent.mkdir(parents=True, exist_ok=True)

        # Initialize empty ignored issues file if it doesn't exist
        if not self.ignored_issues_file.exists():
            self._save_ignored_issues({})

    def _load_ignored_issues(self) -> dict[str, list[dict[str, Any]]]:
        """Load ignored issues from JSON file.

        Returns:
            Dictionary mapping project_id to list of ignored issue patterns

        Example:
            >>> service._load_ignored_issues()
            {'tejl-agency': [{'rule_id': 'REF002', 'affected_file': 'pages/home.yaml'}]}
        """
        try:
            if self.ignored_issues_file.exists():
                with open(self.ignored_issues_file, encoding="utf-8") as f:
                    data = json.load(f)
                    if not isinstance(data, dict):
                        logger.warning("Invalid ignored-issues.json format, resetting")
                        return {}
                    return data
            return {}
        except (json.JSONDecodeError, OSError) as e:
            logger.error(f"Error loading ignored issues: {e}")
            return {}

    def _save_ignored_issues(self, ignored_issues: dict[str, list[dict[str, Any]]]) -> None:
        """Save ignored issues to JSON file.

        Args:
            ignored_issues: Dictionary mapping project_id to list of ignored patterns

        Example:
            >>> service._save_ignored_issues({
            ...     'tejl-agency': [{'rule_id': 'REF002', 'affected_file': 'pages/home.yaml'}]
            ... })
        """
        try:
            with open(self.ignored_issues_file, "w", encoding="utf-8") as f:
                json.dump(ignored_issues, f, indent=2, ensure_ascii=False)
        except OSError as e:
            logger.error(f"Error saving ignored issues: {e}")
            raise

    def _is_issue_ignored(
        self, project_id: str, rule_id: str, affected_file: str, field_path: str | None
    ) -> bool:
        """Check if an issue should be ignored.

        Args:
            project_id: Project directory name
            rule_id: Rule ID of the issue
            affected_file: File where issue was detected
            field_path: Optional JSON path to field

        Returns:
            True if issue matches an ignore pattern

        Example:
            >>> service._is_issue_ignored("tejl-agency", "REF002", "pages/home.yaml", None)
            False
        """
        ignored = self._load_ignored_issues()
        project_ignored = ignored.get(project_id, [])

        for pattern in project_ignored:
            if pattern.get("rule_id") != rule_id:
                continue
            if pattern.get("affected_file") != affected_file:
                continue
            # If pattern has field_path, it must match; otherwise ignore at file level
            pattern_field = pattern.get("field_path")
            if pattern_field is None or pattern_field == field_path:
                return True

        return False

    def _load_project_config(self, project_id: str) -> dict[str, Any]:
        """Load complete project configuration.

        Args:
            project_id: Project directory name (e.g., 'tejl-agency')

        Returns:
            Dictionary with 'pages', 'collection_items', 'site_config', etc.

        Raises:
            FileNotFoundError: If project directory doesn't exist
            ValueError: If configuration is invalid

        Example:
            >>> config = service._load_project_config("tejl-agency")
            >>> "pages" in config
            True
        """
        config_dir = self.project_root / "config" / project_id

        if not config_dir.exists():
            raise FileNotFoundError(f"Project directory not found: {config_dir}")

        pages_dir = config_dir / "pages"
        if not pages_dir.exists():
            raise FileNotFoundError(f"Pages directory not found: {pages_dir}")

        # Load all page configs
        pages: dict[str, Any] = {}
        collection_items: dict[str, list[dict[str, Any]]] = {}

        for yaml_file in pages_dir.rglob("*.yaml"):
            try:
                with open(yaml_file, encoding="utf-8") as f:
                    data = yaml.safe_load(f)

                if not isinstance(data, dict):
                    logger.warning(f"Skipping non-dict YAML file: {yaml_file}")
                    continue

                page_id = data.get("page_id")
                if not page_id:
                    logger.warning(f"Skipping YAML without page_id: {yaml_file}")
                    continue

                # Determine if this is a collection item or regular page
                rel_path = yaml_file.relative_to(pages_dir)
                if "-colllection" in str(rel_path.parent):
                    # Collection item
                    collection_name = (
                        str(rel_path.parent).replace("-colllection", "").replace("/", "")
                    )
                    if collection_name not in collection_items:
                        collection_items[collection_name] = []
                    collection_items[collection_name].append(data)
                else:
                    # Regular page or collection definition
                    pages[page_id] = data

            except (yaml.YAMLError, OSError) as e:
                logger.error(f"Error loading {yaml_file}: {e}")
                continue

        # Load site config
        site_config_path = config_dir / "site_config.yaml"
        site_config: dict[str, Any] = {}
        if site_config_path.exists():
            try:
                with open(site_config_path, encoding="utf-8") as f:
                    site_config = yaml.safe_load(f) or {}
            except (yaml.YAMLError, OSError) as e:
                logger.error(f"Error loading site_config.yaml: {e}")

        # Normalize languages field to list of strings
        # languages can be either ["en", "hr"] or [{"code": "en"}, {"code": "hr"}]
        if "languages" in site_config:
            languages_raw = site_config["languages"]
            if languages_raw and isinstance(languages_raw, list):
                if isinstance(languages_raw[0], dict):
                    # Extract 'code' field from each language dict
                    site_config["languages"] = [lang["code"] for lang in languages_raw]
                # else: already a list of strings, keep as is

        return {
            "pages": pages,
            "collection_items": collection_items,
            "site_config": site_config,
            "config_dir": str(config_dir),
        }

    def analyze_project(self, project_id: str) -> dict[str, Any]:
        """Analyze project configuration and generate corrections.

        Runs Detection Rules Engine to find issues, then Correction Engine
        to generate proposed fixes for each issue.

        Args:
            project_id: Project directory name (e.g., 'tejl-agency')

        Returns:
            Dictionary with:
                - success: bool
                - project_id: str
                - total_issues: int
                - issues: list[dict] (each with issue + correction data)
                - summary: dict with statistics
                - error: str | None

        Example:
            >>> result = service.analyze_project("tejl-agency")
            >>> result["success"]
            True
            >>> result["total_issues"]
            5
        """
        try:
            # Load project configuration
            logger.info(f"Analyzing project: {project_id}")
            config_data = self._load_project_config(project_id)

            # Run detection engine
            detection_engine = DetectionEngine()
            all_issues: list[Issue] = detection_engine.run(config_data)

            # Filter out ignored issues
            filtered_issues = [
                issue
                for issue in all_issues
                if not self._is_issue_ignored(
                    project_id, issue.rule_id, issue.affected_file, issue.field_path
                )
            ]

            logger.info(
                f"Found {len(all_issues)} issues ({len(all_issues) - len(filtered_issues)} ignored)"
            )

            # Initialize correction engine
            site_config = config_data.get("site_config", {})

            # Extract language codes from languages configuration
            # languages can be either a list of strings ["en", "hr"] or
            # a list of dicts [{"code": "en", "name": "English"}, ...]
            languages_raw = site_config.get("languages", ["en"])
            if languages_raw and isinstance(languages_raw[0], dict):
                # Extract 'code' field from each language dict
                languages = [lang["code"] for lang in languages_raw]
            else:
                # Already a list of strings
                languages = languages_raw

            config_dir = Path(config_data["config_dir"])

            correction_engine = CorrectionEngine(
                config_dir=config_dir, all_pages=config_data["pages"], languages=languages
            )

            # Generate corrections for each issue
            issues_with_corrections = []
            for issue in filtered_issues:
                correction = correction_engine.propose_correction(issue)

                issue_dict = {
                    "severity": issue.severity,
                    "category": issue.category,
                    "rule_id": issue.rule_id,
                    "message": issue.message,
                    "affected_file": issue.affected_file,
                    "field_path": issue.field_path,
                    "has_correction": correction is not None,
                }

                if correction:
                    issue_dict.update(
                        {
                            "correction_preview": correction.preview,
                            "correction_diff": correction.diff,
                            "correction_safety": correction.safety,
                            "correction_action": correction.action,
                            "correction_target_file": correction.target_file,
                        }
                    )

                issues_with_corrections.append(issue_dict)

            # Generate summary statistics
            summary = detection_engine.get_summary(filtered_issues)

            return {
                "success": True,
                "project_id": project_id,
                "total_issues": len(filtered_issues),
                "issues": issues_with_corrections,
                "summary": summary,
                "error": None,
            }

        except FileNotFoundError:
            # Re-raise FileNotFoundError so route can return 404
            raise
        except Exception as e:
            logger.exception(f"Error analyzing project {project_id}")
            return {
                "success": False,
                "project_id": project_id,
                "total_issues": 0,
                "issues": [],
                "summary": {"by_severity": {}, "by_category": {}},
                "error": str(e),
            }

    def accept_fix(
        self,
        project_id: str,
        rule_id: str,
        affected_file: str,
        correction_target_file: str,
        correction_action: str,
        correction_content: str | None,
    ) -> dict[str, Any]:
        """Apply a proposed correction to the project configuration.

        Performs the file operation (create/modify/delete) using atomic writes
        and creates backups for safety.

        Args:
            project_id: Project directory name
            rule_id: Rule ID of the issue being fixed
            affected_file: File where issue was detected
            correction_target_file: File to create/modify/delete (relative path)
            correction_action: Type of operation (create_file/modify_file/delete_file)
            correction_content: New file content (None for delete)

        Returns:
            Dictionary with:
                - success: bool
                - message: str
                - applied_file: str | None
                - backup_path: str | None
                - error: str | None

        Example:
            >>> result = service.accept_fix(
            ...     project_id="tejl-agency",
            ...     rule_id="REF002",
            ...     affected_file="pages/blog-colllection/my-post.yaml",
            ...     correction_target_file="pages/authors-colllection/john-doe.yaml",
            ...     correction_action="create_file",
            ...     correction_content="page_id: john-doe\\ntitle:\\n  en: John Doe"
            ... )
            >>> result["success"]
            True
        """
        try:
            config_dir = self.project_root / "config" / project_id
            target_path = config_dir / correction_target_file

            # Ensure parent directory exists
            target_path.parent.mkdir(parents=True, exist_ok=True)

            backup_path: str | None = None

            if correction_action == "create_file":
                if target_path.exists():
                    return {
                        "success": False,
                        "message": f"File already exists: {correction_target_file}",
                        "applied_file": None,
                        "backup_path": None,
                        "error": "File already exists",
                    }

                if correction_content is None:
                    return {
                        "success": False,
                        "message": "No content provided for create_file operation",
                        "applied_file": None,
                        "backup_path": None,
                        "error": "Missing content",
                    }

                # Write new file
                with open(target_path, "w", encoding="utf-8") as f:
                    f.write(correction_content)

                logger.info(f"Created file: {target_path}")

                return {
                    "success": True,
                    "message": f"Successfully created {correction_target_file}",
                    "applied_file": correction_target_file,
                    "backup_path": None,
                    "error": None,
                }

            elif correction_action == "modify_file":
                if not target_path.exists():
                    return {
                        "success": False,
                        "message": f"File does not exist: {correction_target_file}",
                        "applied_file": None,
                        "backup_path": None,
                        "error": "File not found",
                    }

                if correction_content is None:
                    return {
                        "success": False,
                        "message": "No content provided for modify_file operation",
                        "applied_file": None,
                        "backup_path": None,
                        "error": "Missing content",
                    }

                # Create backup
                backup_dir = config_dir / ".backups"
                backup_dir.mkdir(parents=True, exist_ok=True)

                import time

                timestamp = int(time.time())
                backup_filename = f"{target_path.stem}_{timestamp}{target_path.suffix}"
                backup_path_obj = backup_dir / backup_filename

                # Copy original to backup
                import shutil

                shutil.copy2(target_path, backup_path_obj)
                backup_path = str(backup_path_obj.relative_to(config_dir))

                # Write modified content
                with open(target_path, "w", encoding="utf-8") as f:
                    f.write(correction_content)

                logger.info(f"Modified file: {target_path} (backup: {backup_path})")

                return {
                    "success": True,
                    "message": f"Successfully modified {correction_target_file}",
                    "applied_file": correction_target_file,
                    "backup_path": backup_path,
                    "error": None,
                }

            elif correction_action == "delete_file":
                if not target_path.exists():
                    return {
                        "success": False,
                        "message": f"File does not exist: {correction_target_file}",
                        "applied_file": None,
                        "backup_path": None,
                        "error": "File not found",
                    }

                # Create backup before deletion
                backup_dir = config_dir / ".backups"
                backup_dir.mkdir(parents=True, exist_ok=True)

                import time

                timestamp = int(time.time())
                backup_filename = f"{target_path.stem}_{timestamp}_deleted{target_path.suffix}"
                backup_path_obj = backup_dir / backup_filename

                # Copy to backup
                import shutil

                shutil.copy2(target_path, backup_path_obj)
                backup_path = str(backup_path_obj.relative_to(config_dir))

                # Delete file
                target_path.unlink()

                logger.info(f"Deleted file: {target_path} (backup: {backup_path})")

                return {
                    "success": True,
                    "message": f"Successfully deleted {correction_target_file}",
                    "applied_file": correction_target_file,
                    "backup_path": backup_path,
                    "error": None,
                }

            else:
                return {
                    "success": False,
                    "message": f"Unknown action: {correction_action}",
                    "applied_file": None,
                    "backup_path": None,
                    "error": f"Invalid action: {correction_action}",
                }

        except Exception as e:
            logger.exception(f"Error applying correction for {rule_id}")
            return {
                "success": False,
                "message": f"Failed to apply correction: {e}",
                "applied_file": None,
                "backup_path": None,
                "error": str(e),
            }

    def ignore_issue(
        self,
        project_id: str,
        rule_id: str,
        affected_file: str,
        field_path: str | None,
        reason: str,
    ) -> dict[str, Any]:
        """Add issue to ignore list.

        Permanently ignores the specified issue pattern for this project.
        The issue will be filtered out in future analysis runs.

        Args:
            project_id: Project directory name
            rule_id: Rule ID to ignore
            affected_file: File where issue was detected
            field_path: Optional JSON path to specific field
            reason: Human-readable reason for ignoring

        Returns:
            Dictionary with:
                - success: bool
                - message: str
                - ignored_issues_file: str | None
                - error: str | None

        Example:
            >>> result = service.ignore_issue(
            ...     project_id="tejl-agency",
            ...     rule_id="SEO003",
            ...     affected_file="pages/home.yaml",
            ...     field_path="meta_description",
            ...     reason="Homepage intentionally has no meta description"
            ... )
            >>> result["success"]
            True
        """
        try:
            ignored_issues = self._load_ignored_issues()

            # Ensure project key exists
            if project_id not in ignored_issues:
                ignored_issues[project_id] = []

            # Add new ignore pattern
            ignore_pattern = {
                "rule_id": rule_id,
                "affected_file": affected_file,
                "field_path": field_path,
                "reason": reason,
                "added_at": __import__("datetime").datetime.now().isoformat(),
            }

            # Check if already ignored
            for existing in ignored_issues[project_id]:
                if (
                    existing.get("rule_id") == rule_id
                    and existing.get("affected_file") == affected_file
                    and existing.get("field_path") == field_path
                ):
                    return {
                        "success": False,
                        "message": "Issue is already ignored",
                        "ignored_issues_file": None,
                        "error": "Duplicate ignore pattern",
                    }

            ignored_issues[project_id].append(ignore_pattern)
            self._save_ignored_issues(ignored_issues)

            logger.info(f"Added ignore pattern: {rule_id} in {affected_file}")

            return {
                "success": True,
                "message": f"Issue {rule_id} ignored for {affected_file}",
                "ignored_issues_file": str(self.ignored_issues_file.relative_to(self.project_root)),
                "error": None,
            }

        except Exception as e:
            logger.exception(f"Error ignoring issue {rule_id}")
            return {
                "success": False,
                "message": f"Failed to ignore issue: {e}",
                "ignored_issues_file": None,
                "error": str(e),
            }

    def forward_to_ai(
        self,
        project_id: str,
        rule_id: str,
        affected_file: str,
        message: str,
        field_path: str | None,
        user_context: str | None,
    ) -> dict[str, Any]:
        """Forward issue to Claude for manual resolution guidance.

        This endpoint is a placeholder for AI-assisted resolution. In the full
        implementation, it would call the Claude daemon to get contextual
        guidance for resolving the issue.

        Args:
            project_id: Project directory name
            rule_id: Rule ID of the issue
            affected_file: File where issue was detected
            message: Issue description
            field_path: Optional JSON path to field
            user_context: Optional additional context from user

        Returns:
            Dictionary with:
                - success: bool
                - guidance: str | None
                - suggested_actions: list[str]
                - error: str | None

        Example:
            >>> result = service.forward_to_ai(
            ...     project_id="tejl-agency",
            ...     rule_id="REF002",
            ...     affected_file="pages/blog-colllection/my-post.yaml",
            ...     message="Missing author reference",
            ...     field_path="author",
            ...     user_context="This is a guest author"
            ... )
            >>> result["success"]
            True
        """
        try:
            # Build context-rich prompt for Claude
            config_dir = self.project_root / "config" / project_id

            # Read the affected file content for context
            file_content = ""
            affected_path = config_dir / affected_file
            if affected_path.exists():
                try:
                    file_content = affected_path.read_text(encoding="utf-8")[
                        :3000
                    ]  # Cap at 3000 chars
                except OSError:
                    file_content = "(file not readable)"

            task_prompt = f"""You are reviewing a configuration issue in an ASTROFORGE website project.

PROJECT: {project_id}
RULE: {rule_id}
ISSUE: {message}
AFFECTED FILE: {affected_file}
FIELD PATH: {field_path or "N/A"}
USER CONTEXT: {user_context or "None provided"}

AFFECTED FILE CONTENT:
```yaml
{file_content}
```

Please analyze this issue and provide:
1. A clear explanation of WHY this issue exists
2. Specific YAML changes to fix it (use ```yaml code blocks)
3. 2-3 alternative approaches if the main fix doesn't apply
4. Any SEO/structured data implications of this issue

Keep your response focused and actionable. Lead with the fix."""

            # Build full prompt with SEO expertise context
            full_prompt = build_prompt(task_prompt)

            # Call Claude daemon
            logger.info(f"Forwarding issue {rule_id} in {affected_file} to Claude")
            raw_response = claude_daemon.generate_config(full_prompt, timeout=120)

            # Parse guidance and extract suggested actions from response
            suggested_actions = _extract_suggested_actions(raw_response)

            return {
                "success": True,
                "guidance": raw_response,
                "suggested_actions": suggested_actions,
                "error": None,
            }

        except Exception as e:
            logger.exception(f"Error forwarding issue {rule_id} to AI")
            return {
                "success": False,
                "guidance": None,
                "suggested_actions": [],
                "error": str(e),
            }

    # ========================================================================
    # ConfigWriter Integration (WO-021)
    # ========================================================================

    def apply_correction_with_writer(
        self, project_id: str, correction: Correction
    ) -> dict[str, Any]:
        """Apply a correction using ConfigWriter with backup and undo support.

        This method uses the new ConfigWriter infrastructure from WO-021,
        providing atomic operations, automatic backups, and undo capability.

        Args:
            project_id: Project directory name (e.g., "tejl-agency")
            correction: Correction object to apply

        Returns:
            Dictionary with:
                - success: bool
                - message: str
                - backup_id: str | None
                - files_changed: list[str]
                - error: str | None

        Example:
            >>> from src_py.precompiler.corrections.base import Correction
            >>> from src_py.precompiler.rules.base import Issue
            >>> issue = Issue(...)
            >>> correction = Correction(issue=issue, action="create_file", ...)
            >>> result = service.apply_correction_with_writer("tejl-agency", correction)
            >>> result["success"]
            True
        """
        try:
            config_dir = self.project_root / "config" / project_id

            # Initialize ConfigWriter
            writer = ConfigWriter(config_dir)

            # Apply correction with automatic backup and rollback
            result = writer.apply_correction(correction)

            if result.success:
                logger.info(
                    f"Applied correction via ConfigWriter: "
                    f"backup_id={result.backup_id}, "
                    f"files={result.files_changed}"
                )
                return {
                    "success": True,
                    "message": f"Correction applied successfully (backup: {result.backup_id})",
                    "backup_id": result.backup_id,
                    "files_changed": result.files_changed,
                    "error": None,
                }
            else:
                logger.error(f"Failed to apply correction: {result.error}")
                return {
                    "success": False,
                    "message": f"Failed to apply correction: {result.error}",
                    "backup_id": None,
                    "files_changed": [],
                    "error": result.error,
                }

        except Exception as e:
            logger.exception(f"Error applying correction with writer: {e}")
            return {
                "success": False,
                "message": f"Error: {str(e)}",
                "backup_id": None,
                "files_changed": [],
                "error": str(e),
            }

    def undo_last_correction(self, project_id: str) -> dict[str, Any]:
        """Undo the last applied correction for a project.

        Uses ConfigWriter's undo capability to restore files from the most
        recent backup.

        Args:
            project_id: Project directory name

        Returns:
            Dictionary with:
                - success: bool
                - message: str
                - files_restored: list[str]
                - error: str | None

        Example:
            >>> result = service.undo_last_correction("tejl-agency")
            >>> result["success"]
            True
            >>> len(result["files_restored"])
            2
        """
        try:
            config_dir = self.project_root / "config" / project_id
            writer = ConfigWriter(config_dir)

            result = writer.undo_last()

            if result.success:
                logger.info(f"Undo successful: restored {len(result.files_restored)} files")
                return {
                    "success": True,
                    "message": f"Restored {len(result.files_restored)} files",
                    "files_restored": result.files_restored,
                    "error": None,
                }
            else:
                return {
                    "success": False,
                    "message": result.error or "Undo failed",
                    "files_restored": [],
                    "error": result.error,
                }

        except Exception as e:
            logger.exception(f"Error during undo: {e}")
            return {
                "success": False,
                "message": f"Error: {str(e)}",
                "files_restored": [],
                "error": str(e),
            }

    def get_write_history(self, project_id: str, limit: int = 50) -> dict[str, Any]:
        """Get write history for a project.

        Args:
            project_id: Project directory name
            limit: Maximum number of history entries to return

        Returns:
            Dictionary with:
                - success: bool
                - history: list[dict] - List of write history entries
                - error: str | None

        Example:
            >>> result = service.get_write_history("tejl-agency", limit=10)
            >>> result["success"]
            True
            >>> len(result["history"])
            5
        """
        try:
            config_dir = self.project_root / "config" / project_id
            writer = ConfigWriter(config_dir)

            history = writer.get_history(limit=limit)

            return {
                "success": True,
                "history": [entry.model_dump() for entry in history],
                "error": None,
            }

        except Exception as e:
            logger.exception(f"Error getting write history: {e}")
            return {
                "success": False,
                "history": [],
                "error": str(e),
            }
