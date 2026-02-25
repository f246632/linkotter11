"""Navigation correction generator.

Generates automated corrections for navigation validation issues:
- NAV001: Orphaned pages → add to navigation
- NAV002: Broken nav links → fix href or remove entry

This module provides the NavigationCorrectionGenerator class that produces
Correction objects for issues detected by the Navigation detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"home": {...}, "about": {...}}
    >>> generator = NavigationCorrectionGenerator(config_dir, all_pages)
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="Navigation",
    ...     rule_id="NAV001",
    ...     message="Navigation 'main' has broken link to '/missing/'",
    ...     affected_file="site_config.yaml",
    ...     field_path="navigation.main.en[0].href"
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.safety
    'review'

"""

from pathlib import Path
from typing import Any

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.rules.base import Issue


class NavigationCorrectionGenerator:
    """Generates corrections for navigation validation issues.

    Handles automatic correction generation for broken navigation links
    and mega menu structure violations.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        diff_gen: DiffGenerator instance for creating unified diffs

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"home": {"slug": {"en": ""}}, "about": {"slug": {"en": "about"}}}
        >>> generator = NavigationCorrectionGenerator(config_dir, pages)
        >>> correction = generator.generate_correction(nav001_issue)
        >>> correction is not None
        True

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any]) -> None:
        """Initialize the navigation correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used for validating navigation link targets.

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for a navigation issue.

        Routes to specific correction methods based on rule_id:
        - NAV001: Broken navigation links
        - NAV002: Mega menu structure violations

        Args:
        ----
            issue: The detected navigation issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="ERROR",
            ...     category="Navigation",
            ...     rule_id="NAV001",
            ...     message="Navigation 'main' has broken link",
            ...     affected_file="site_config.yaml",
            ...     field_path="navigation.main.en[0].href"
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction.safety
            'review'

        """
        if issue.rule_id == "NAV001":
            return self._correct_broken_nav_link(issue)
        elif issue.rule_id == "NAV002":
            return self._correct_mega_menu_structure(issue)
        else:
            return None

    def _correct_broken_nav_link(self, issue: Issue) -> Correction | None:
        """Correct broken navigation link (NAV001).

        Adds comment with suggestions for valid URLs to replace the broken link.
        Cannot auto-fix as it requires knowing user's intent for navigation structure.

        Args:
        ----
            issue: NAV001 issue with broken navigation link

        Returns:
        -------
            Correction to add comment with valid URL suggestions, or None if
            file cannot be read.

        Notes:
        -----
            - Safety: "review" (navigation changes affect site UX)
            - Lists valid URLs as suggestions
            - User must choose correct replacement

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Extract broken URL from message
        import re

        match = re.search(r"to '([^']+)'", issue.message)
        if not match:
            return None

        broken_url = match.group(1)

        # Build list of valid URLs for suggestion
        valid_urls = self._get_valid_urls()

        # Sort and limit to top 10
        valid_urls_list = sorted(valid_urls)[:10]

        # Add comment with suggestions
        comment = f"# FIXME: Broken navigation link '{broken_url}'\n# Valid URLs: {', '.join(valid_urls_list)}"

        lines = old_content.split("\n")
        new_lines = []
        comment_added = False

        # Find the line with the broken href
        for i, line in enumerate(lines):
            if (
                not comment_added
                and f'href: "{broken_url}"' in line
                or f"href: '{broken_url}'" in line
            ):
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment.replace("\n", f"\n{' ' * indent}"))
                comment_added = True
            new_lines.append(line)

        if not comment_added:
            # Couldn't find exact href line, add at top
            new_lines.insert(0, comment)

        new_content = "\n".join(new_lines)

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment with valid URL suggestions for broken navigation link '{broken_url}'",
            safety="review",
            rationale=f"Broken navigation link '{broken_url}' detected. Added comment with valid alternatives. Review and update href manually.",
        )

    def _correct_mega_menu_structure(self, issue: Issue) -> Correction | None:
        """Correct mega menu structure violation (NAV002).

        For mega menu violations (too many groups, missing CTA href), we add
        comments rather than auto-fixing, as this affects design and UX.

        Args:
        ----
            issue: NAV002 issue with mega menu structure violation

        Returns:
        -------
            Correction to add comment about structure issue, or None if not applicable.

        Notes:
        -----
            - Safety: "review" (mega menu changes affect UX and design)
            - Adds comment with specific violation details
            - User must restructure manually

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        if not issue.field_path:
            return None

        # Create comment based on issue type
        if "groups" in issue.message and "max" in issue.message:
            # Too many groups
            comment = f"# FIXME: Mega menu structure violation\n# {issue.message}\n# Reduce groups or split into multiple menu items"
        elif "CTA" in issue.message and "href" in issue.message:
            # Missing CTA href
            comment = "# FIXME: Mega menu CTA missing href\n# Add href field to CTA button"
        elif "nesting" in issue.message or "levels" in issue.message:
            # Nesting too deep
            comment = f"# FIXME: Mega menu nesting too deep\n# {issue.message}\n# Flatten navigation structure"
        else:
            comment = f"# FIXME: Mega menu structure issue\n# {issue.message}"

        # Add comment before the problematic field
        lines = old_content.split("\n")
        field_key = issue.field_path.split(".")[-1] if "." in issue.field_path else issue.field_path

        new_lines = []
        comment_added = False

        for i, line in enumerate(lines):
            if not comment_added and field_key in line and ":" in line:
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment.replace("\n", f"\n{' ' * indent}"))
                comment_added = True
            new_lines.append(line)

        if not comment_added:
            new_lines.insert(0, comment)

        new_content = "\n".join(new_lines)

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment about mega menu structure violation at '{issue.field_path}'",
            safety="review",
            rationale=f"Mega menu structure violation: {issue.message}. Added comment for manual correction.",
        )

    def _get_valid_urls(self) -> set[str]:
        """Get set of all valid internal URLs from pages.

        Returns
        -------
            Set of valid URL paths (e.g., {"/", "/about/", "/contact/"})

        Notes
        -----
            - Includes homepage "/"
            - Handles multilingual slugs (takes all language variants)
            - Returns flattened L1 URLs per ADR-005

        """
        valid_urls: set[str] = {"/"}

        for page_id, page_data in self.all_pages.items():
            slug_data = page_data.get("slug", {})

            if isinstance(slug_data, dict):
                # Multilingual slugs
                for lang, slug in slug_data.items():
                    if slug == "":
                        url = "/"
                    elif slug.startswith("/"):
                        url = slug if slug.endswith("/") else f"{slug}/"
                    else:
                        url = f"/{slug}/"
                    valid_urls.add(url)
            elif isinstance(slug_data, str):
                # Non-multilingual slug
                slug = slug_data
                if slug == "":
                    url = "/"
                elif slug.startswith("/"):
                    url = slug if slug.endswith("/") else f"{slug}/"
                else:
                    url = f"/{slug}/"
                valid_urls.add(url)

        return valid_urls
