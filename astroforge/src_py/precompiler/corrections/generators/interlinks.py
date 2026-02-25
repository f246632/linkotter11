"""Interlinks correction generator.

Generates automated corrections for interlink validation issues:
- LINK001: Broken internal links → offer to create missing page or update href
- LINK002: External links missing attributes → add rel="noopener" etc.
- LINK003: Broken anchors → validate section IDs exist

This module provides the InterlinksCorrectionGenerator class that produces
Correction objects for issues detected by the Interlinks detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"home": {...}, "about": {...}}
    >>> generator = InterlinksCorrectionGenerator(config_dir, all_pages)
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="Interlinks",
    ...     rule_id="LINK002",
    ...     message="External link missing rel='noopener'",
    ...     affected_file="pages/home.yaml",
    ...     field_path="sections[0].cta.rel"
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.safety
    'safe'
    >>> correction.action
    'modify_file'

"""

from pathlib import Path
from typing import Any

import yaml

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.rules.base import Issue


class InterlinksCorrectionGenerator:
    """Generates corrections for interlink validation issues.

    Handles automatic correction generation for broken internal links,
    external links missing security attributes, and broken anchor links.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        diff_gen: DiffGenerator instance for creating unified diffs

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"home": {"page_id": "home", "slug": {"en": ""}}}
        >>> generator = InterlinksCorrectionGenerator(config_dir, pages)
        >>> correction = generator.generate_correction(link002_issue)
        >>> correction.preview
        "Add rel='noopener' to external link with target='_blank'"

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any]) -> None:
        """Initialize the interlinks correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used to validate internal link targets.

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for an interlinks issue.

        Routes to specific correction methods based on rule_id:
        - LINK001: Broken internal links
        - LINK002: Missing external link attributes
        - LINK003: Broken anchor links

        Args:
        ----
            issue: The detected interlinks issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="WARNING",
            ...     category="Interlinks",
            ...     rule_id="LINK002",
            ...     message="External link missing noopener",
            ...     affected_file="pages/home.yaml",
            ...     field_path="sections[0].cta.rel"
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction is not None
            True
            >>> correction.safety
            'safe'

        """
        if issue.rule_id == "LINK001":
            return self._correct_broken_internal_link(issue)
        elif issue.rule_id == "LINK002":
            return self._correct_missing_external_attributes(issue)
        elif issue.rule_id == "LINK003":
            return self._correct_broken_anchor(issue)
        else:
            return None

    def _correct_broken_internal_link(self, issue: Issue) -> Correction | None:
        """Correct broken internal link (LINK001).

        For broken internal links, we offer to update the href to suggest
        valid alternatives. Cannot auto-create pages as that requires
        more context about page type and content.

        Args:
        ----
            issue: LINK001 issue with broken internal link

        Returns:
        -------
            Correction to comment the broken link with suggestion, or None
            if file cannot be read.

        Notes:
        -----
            - Safety: "review" (user should verify the link fix)
            - We don't auto-create pages (too complex, needs more context)
            - Instead we add a comment suggesting valid URLs

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Extract broken URL from message
        # Message format: "Internal link '/broken/' points to non-existent page"
        import re

        match = re.search(r"'([^']+)'", issue.message)
        if not match:
            return None

        broken_url = match.group(1)

        # Build list of valid URLs for suggestion
        valid_urls = []
        for page_id, page_data in self.all_pages.items():
            slug_data = page_data.get("slug", {})
            if isinstance(slug_data, dict):
                for lang, slug in slug_data.items():
                    url = f"/{slug}/" if slug else "/"
                    valid_urls.append(url)
            elif isinstance(slug_data, str):
                url = f"/{slug_data}/" if slug_data else "/"
                valid_urls.append(url)

        # Sort and deduplicate
        valid_urls = sorted(set(valid_urls))

        # Add comment to broken link
        suggestion = (
            f"# FIXME: Broken link '{broken_url}' - valid URLs: {', '.join(valid_urls[:5])}"
        )
        new_content = old_content.replace(
            f'href: "{broken_url}"', f'{suggestion}\n      href: "{broken_url}"'
        ).replace(f"href: '{broken_url}'", f"{suggestion}\n      href: '{broken_url}'")

        if new_content == old_content:
            # Couldn't find the exact href, skip
            return None

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment with valid URL suggestions for broken link '{broken_url}'",
            safety="review",
            rationale=f"Broken internal link '{broken_url}' detected. Added comment with valid alternatives. Review and update href manually.",
        )

    def _correct_missing_external_attributes(self, issue: Issue) -> Correction | None:
        """Correct missing external link attributes (LINK002).

        Adds rel="noopener" to external links with target="_blank" to prevent
        security vulnerabilities (window.opener access).

        Args:
        ----
            issue: LINK002 issue with missing external link attributes

        Returns:
        -------
            Correction to add rel="noopener", or None if file cannot be read.

        Notes:
        -----
            - Safety: "safe" (security fix, no side effects)
            - Adds "noopener" to existing rel or creates new rel field

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Parse YAML to modify
        try:
            data = yaml.safe_load(old_content)
        except yaml.YAMLError:
            return None

        # Navigate to the field_path
        if not issue.field_path:
            return None

        # Parse field_path to navigate nested structure
        # Example: "sections[0].cta.rel"
        parts = issue.field_path.replace("]", "").replace("[", ".").split(".")
        current = data

        for i, part in enumerate(parts[:-1]):
            if part.isdigit():
                current = current[int(part)]
            else:
                current = current.get(part, {})

        # Last part is the field to modify (typically "rel")
        parts[-1]

        # Get the parent object (the CTA/link object)
        if isinstance(current, dict):
            target_obj = current
        else:
            return None

        # Add or update rel field
        if "rel" not in target_obj:
            target_obj["rel"] = "noopener"
        else:
            existing_rel = target_obj["rel"]
            if "noopener" not in existing_rel:
                target_obj["rel"] = f"{existing_rel} noopener".strip()

        # Generate new YAML
        new_content = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview="Add rel='noopener' to external link with target='_blank'",
            safety="safe",
            rationale="External links with target='_blank' must have rel='noopener' for security (prevents window.opener access vulnerability).",
        )

    def _correct_broken_anchor(self, issue: Issue) -> Correction | None:
        """Correct broken anchor link (LINK003).

        For broken anchor links, we add a comment suggesting to verify the
        target section ID exists. Cannot auto-fix as section IDs are content-dependent.

        Args:
        ----
            issue: LINK003 issue with broken anchor link

        Returns:
        -------
            Correction to add comment about broken anchor, or None if not applicable.

        Notes:
        -----
            - Safety: "review" (needs manual verification)
            - Anchors depend on section IDs in page content
            - Cannot auto-generate section IDs without knowing content structure

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Extract anchor from message
        import re

        match = re.search(r"'#([^']+)'", issue.message)
        if not match:
            return None

        anchor_id = match.group(1)

        # Add comment about broken anchor
        suggestion = (
            f"# FIXME: Broken anchor '#{anchor_id}' - ensure section with id='{anchor_id}' exists"
        )
        new_content = old_content.replace(
            f'href: "#{anchor_id}"', f'{suggestion}\n      href: "#{anchor_id}"'
        ).replace(f"href: '#{anchor_id}'", f"{suggestion}\n      href: '#{anchor_id}'")

        if new_content == old_content:
            return None

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment to verify anchor '#{anchor_id}' target exists",
            safety="review",
            rationale=f"Anchor link '#{anchor_id}' may be broken. Added comment to verify section ID exists in page content.",
        )
