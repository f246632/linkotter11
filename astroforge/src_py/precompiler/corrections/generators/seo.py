"""SEO correction generator.

Generates automated corrections for SEO validation issues:
- SEO001: Missing meta descriptions → generate from page title
- SEO002: Duplicate titles → append differentiator
- SEO003: Slug conflicts → suggest alternative slug
- SEO004: Missing Schema.org → add appropriate schema type

This module provides the SEOCorrectionGenerator class that produces
Correction objects for issues detected by the SEO detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"home": {...}, "about": {...}}
    >>> languages = ["en", "hr"]
    >>> generator = SEOCorrectionGenerator(config_dir, all_pages, languages)
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="SEO",
    ...     rule_id="SEO001",
    ...     message="Page 'about' missing 'meta_description' field",
    ...     affected_file="pages/about.yaml",
    ...     field_path="meta_description"
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.safety
    'safe'

"""

from pathlib import Path
from typing import Any

import yaml

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.rules.base import Issue


class SEOCorrectionGenerator:
    """Generates corrections for SEO validation issues.

    Handles automatic correction generation for missing SEO fields, length
    violations, invalid schema types, and slug conflicts.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        languages: List of configured language codes (e.g., ["en", "hr", "de"])
        diff_gen: DiffGenerator instance for creating unified diffs

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"home": {"page_id": "home", "title": {"en": "Home"}}}
        >>> langs = ["en"]
        >>> generator = SEOCorrectionGenerator(config_dir, pages, langs)
        >>> correction = generator.generate_correction(seo001_issue)
        >>> "meta_description" in correction.new_content
        True

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any], languages: list[str]) -> None:
        """Initialize the SEO correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used for detecting conflicts and generating SEO content.
            languages: List of ISO 639-1 language codes configured for the site
                (e.g., ["en", "hr", "de"]).

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.languages = languages
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for an SEO issue.

        Routes to specific correction methods based on rule_id:
        - SEO001: Missing SEO fields
        - SEO002: SEO field length violations
        - SEO003: Invalid Schema.org types
        - SEO004: L1 slug conflicts

        Args:
        ----
            issue: The detected SEO issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="ERROR",
            ...     category="SEO",
            ...     rule_id="SEO001",
            ...     message="Page 'contact' missing 'slug' field",
            ...     affected_file="pages/contact.yaml",
            ...     field_path="slug"
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction is not None
            True

        """
        if issue.rule_id == "SEO001":
            return self._correct_missing_seo_fields(issue)
        elif issue.rule_id == "SEO002":
            return self._correct_seo_field_length(issue)
        elif issue.rule_id == "SEO003":
            return self._correct_invalid_schema_type(issue)
        elif issue.rule_id == "SEO004":
            return self._correct_slug_conflict(issue)
        else:
            return None

    def _correct_missing_seo_fields(self, issue: Issue) -> Correction | None:
        """Correct missing SEO fields (SEO001).

        Adds missing meta_description, slug, or meta_title fields by generating
        sensible defaults from existing page data.

        Args:
        ----
            issue: SEO001 issue with missing SEO field

        Returns:
        -------
            Correction to add missing SEO field, or None if file cannot be read.

        Notes:
        -----
            - Safety: "safe" (adds new field, doesn't modify existing content)
            - meta_description: Generated from title + "Learn more about..."
            - slug: Uses page_id in kebab-case
            - meta_title: Uses title field if available

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Parse YAML
        try:
            data = yaml.safe_load(old_content)
        except yaml.YAMLError:
            return None

        if not issue.field_path:
            return None

        page_id = data.get("page_id", "page")
        title = data.get("title", {})

        # Generate missing field based on field_path
        if issue.field_path == "meta_description":
            # Generate meta_description from title
            if isinstance(title, dict):
                data["meta_description"] = {
                    lang: f"Learn more about {title.get(lang, page_id.replace('_', ' ').title())}"
                    for lang in self.languages
                }
            else:
                data["meta_description"] = {
                    lang: f"Learn more about {page_id.replace('_', ' ').title()}"
                    for lang in self.languages
                }

        elif issue.field_path == "slug":
            # Generate slug from page_id (convert snake_case to kebab-case)
            slug_value = page_id.replace("_", "-")
            data["slug"] = {lang: slug_value for lang in self.languages}

        elif issue.field_path == "meta_title":
            # Use title if available, otherwise generate from page_id
            if isinstance(title, dict):
                data["meta_title"] = title.copy()
            else:
                data["meta_title"] = {
                    lang: page_id.replace("_", " ").title() for lang in self.languages
                }

        else:
            # Unknown field, cannot auto-correct
            return None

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
            preview=f"Add missing '{issue.field_path}' field with generated default value",
            safety="safe",
            rationale=f"Missing required SEO field '{issue.field_path}'. Generated default value based on page content. Review and customize as needed.",
        )

    def _correct_seo_field_length(self, issue: Issue) -> Correction | None:
        """Correct SEO field length violations (SEO002).

        For length violations, we add a comment rather than truncating/expanding
        automatically, as this requires content knowledge and SEO expertise.

        Args:
        ----
            issue: SEO002 issue with field length violation

        Returns:
        -------
            Correction to add comment about length issue, or None if not applicable.

        Notes:
        -----
            - Safety: "review" (length changes affect SEO and require judgment)
            - Adds comment with optimal length guidelines
            - Preserves original content for manual editing

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        if not issue.field_path:
            return None

        # Extract recommended length from message
        # Message format: "Page 'home' meta_title too long (100 chars, max 60)"
        import re

        match = re.search(r"(\d+) chars.*?(\d+)", issue.message)
        if match:
            current_length = match.group(1)
            recommended = match.group(2)
            comment = f"# SEO: Current length {current_length} chars, optimal: {recommended} chars"
        else:
            comment = "# SEO: Review field length for optimal search engine display"

        # Add comment before the field
        lines = old_content.split("\n")
        field_key = issue.field_path.split(".")[-1] if "." in issue.field_path else issue.field_path

        new_lines = []
        comment_added = False

        for i, line in enumerate(lines):
            if not comment_added and field_key in line and ":" in line:
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment)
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
            preview=f"Add comment about SEO field length issue for '{issue.field_path}'",
            safety="review",
            rationale=f"SEO field length violation: {issue.message}. Added comment with recommendations for manual editing.",
        )

    def _correct_invalid_schema_type(self, issue: Issue) -> Correction | None:
        """Correct invalid Schema.org type (SEO003).

        Suggests appropriate Schema.org type based on page context, or removes
        invalid schema_type field.

        Args:
        ----
            issue: SEO003 issue with invalid schema type

        Returns:
        -------
            Correction to fix schema_type, or None if file cannot be read.

        Notes:
        -----
            - Safety: "safe" (replaces with valid type or removes field)
            - Detects page type from collection_type or page_id
            - Defaults to "WebPage" if context unclear

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Parse YAML
        try:
            data = yaml.safe_load(old_content)
        except yaml.YAMLError:
            return None

        # Determine appropriate schema type based on page context
        collection_type = data.get("collection_type", "")
        page_id = data.get("page_id", "")
        page_type = data.get("type", "")

        # Map to Schema.org types
        if collection_type == "blog" or "blog" in page_id:
            suggested_type = "BlogPosting"
        elif collection_type == "portfolio" or "portfolio" in page_id:
            suggested_type = "CreativeWork"
        elif collection_type == "products" or "product" in page_id:
            suggested_type = "Product"
        elif page_type == "collection_item":
            suggested_type = "Article"
        else:
            suggested_type = "WebPage"

        # Update schema_type
        data["schema_type"] = suggested_type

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
            preview=f"Replace invalid schema_type with '{suggested_type}'",
            safety="safe",
            rationale=f"Invalid Schema.org type detected. Replaced with '{suggested_type}' based on page context. Verify this matches your content type.",
        )

    def _correct_slug_conflict(self, issue: Issue) -> Correction | None:
        """Correct L1 slug conflict (SEO004).

        For slug conflicts, we suggest alternative slugs by appending a suffix.
        Cannot auto-fix as it requires understanding which page should change.

        Args:
        ----
            issue: SEO004 issue with slug conflict

        Returns:
        -------
            Correction to add comment with suggested alternative slug, or None
            if not applicable.

        Notes:
        -----
            - Safety: "review" (changing slugs breaks URLs, needs manual decision)
            - Suggests adding suffix (e.g., "-page", "-v2")
            - User must decide which conflicting page to rename

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Parse YAML
        try:
            data = yaml.safe_load(old_content)
        except yaml.YAMLError:
            return None

        # Extract conflicting slug from message
        import re

        match = re.search(r"'/([\w-]+)/'", issue.message)
        if not match:
            return None

        conflicting_slug = match.group(1)
        page_id = data.get("page_id", "page")

        # Suggest alternative slug
        suggested_slug = f"{conflicting_slug}-{page_id}"

        # Add comment with suggestion
        comment = f"# FIXME: Slug conflict - '/{conflicting_slug}/' already used\n# Suggested alternative: slug: {suggested_slug}"

        lines = old_content.split("\n")
        new_lines = []
        comment_added = False

        for i, line in enumerate(lines):
            if not comment_added and "slug:" in line:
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
            preview="Add comment suggesting alternative slug to resolve conflict",
            safety="review",
            rationale=f"L1 slug conflict detected for '/{conflicting_slug}/'. Added comment with suggested alternative. Changing slugs affects URLs - review carefully before applying.",
        )
