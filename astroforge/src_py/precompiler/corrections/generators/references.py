"""Correction generators for reference issues.

Handles creation of missing pages when references are broken:
- Author pages (authors-colllection/)
- Category pages (categories in collections)
- Generic page references

This module implements the ReferencesCorrectionGenerator which processes
reference validation issues (REF001, REF002, REF003) and generates
corrections by creating missing YAML configuration files.

Rule Coverage:
- REF001: Missing referenced pages (generic references)
- REF002: Broken author references
- REF003: Invalid category references

The generator analyzes the Issue object to determine:
1. What type of reference is missing (author, category, regular page)
2. What the reference ID is (extracted from Issue message)
3. Where the missing page should be created
4. What YAML content to generate

Generated pages include:
- Minimal required fields for Pydantic validation
- Multilingual content for all configured site languages
- Sensible defaults derived from the reference ID

Examples
--------
    >>> generator = ReferencesCorrectionGenerator(
    ...     config_dir=Path("config/tejl-agency"),
    ...     all_pages={"home": {...}, "blog": {...}}
    ... )
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="References",
    ...     rule_id="REF002",
    ...     message="Referenced author 'john-doe' does not exist",
    ...     affected_file="pages/blog-colllection/my-post.yaml",
    ...     field_path="author"
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.action
    'create_file'
    >>> correction.target_file
    'pages/authors-colllection/john-doe.yaml'

See Also
--------
    - WO-019: Auto-correction Generator specification
    - YAMLGenerator: YAML content generation utility
    - DiffGenerator: Unified diff creation utility

"""

import re
from pathlib import Path
from typing import Any

import yaml

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.corrections.yaml_generator import YAMLGenerator
from src_py.precompiler.rules.base import Issue


class ReferencesCorrectionGenerator:
    """Generates corrections for broken references.

    Creates missing page YAML files when the Detection Rules Engine
    identifies broken references (authors, categories, or regular pages).

    The generator:
    1. Analyzes the Issue to extract reference details
    2. Determines the appropriate folder for the missing page
    3. Generates valid YAML content with multilingual support
    4. Creates a Correction with diff preview

    Attributes
    ----------
        config_dir: Root config directory (e.g., config/tejl-agency/)
        all_pages: Dictionary of all loaded page configurations
        yaml_gen: YAMLGenerator instance for content creation
        diff_gen: DiffGenerator instance for diff creation

    Examples
    --------
        >>> generator = ReferencesCorrectionGenerator(
        ...     config_dir=Path("config/my-site"),
        ...     all_pages=loaded_pages
        ... )
        >>> correction = generator.generate_correction(missing_author_issue)
        >>> print(correction.preview)
        "Create missing author page 'jane-smith' with bio template"

    See Also
    --------
        - YAMLGenerator: Handles YAML content generation
        - DiffGenerator: Creates unified diffs
        - CorrectionEngine: Routes issues to this generator

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any]):
        """Initialize the references correction generator.

        Args:
        ----
            config_dir: Root config directory path (e.g., Path("config/tejl-agency"))
            all_pages: Dictionary mapping page_id to page configuration data

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.yaml_gen = YAMLGenerator()
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for reference issue.

        Routes the issue to the appropriate correction method based on
        the rule_id (REF001, REF002, REF003).

        Args:
        ----
            issue: Reference issue from Detection Rules Engine with one of:
                - REF001: Missing referenced page (generic reference)
                - REF002: Broken author reference
                - REF003: Invalid category reference

        Returns:
        -------
            Correction object creating the missing referenced page,
            or None if the rule_id is not recognized.

        Examples:
        --------
            >>> issue_author = Issue(rule_id="REF002", ...)
            >>> correction = generator.generate_correction(issue_author)
            >>> correction.action
            'create_file'

            >>> issue_unknown = Issue(rule_id="REF999", ...)
            >>> correction = generator.generate_correction(issue_unknown)
            >>> correction is None
            True

        """
        if issue.rule_id == "REF001":
            return self._create_missing_reference(issue)
        elif issue.rule_id == "REF002":
            return self._create_missing_author(issue)
        elif issue.rule_id == "REF003":
            return self._create_missing_category(issue)

        return None

    def _create_missing_reference(self, issue: Issue) -> Correction:
        """Create missing referenced page (generic reference).

        Handles REF001 issues by creating a minimal page configuration
        for the missing reference. Determines whether it's an author,
        category, or regular page based on the field_path.

        Args:
        ----
            issue: REF001 issue with missing reference details in message

        Returns:
        -------
            Correction creating the missing page with appropriate folder

        Examples:
        --------
            >>> issue = Issue(
            ...     rule_id="REF001",
            ...     message="Referenced author 'jane-doe' does not exist",
            ...     affected_file="pages/blog-colllection/post.yaml",
            ...     field_path="author"
            ... )
            >>> correction = generator._create_missing_reference(issue)
            >>> "authors-colllection" in correction.target_file
            True

        """
        # Extract reference ID from message
        # Message format: "Referenced {field} '{ref_id}' does not exist"
        ref_id = self._extract_reference_id(issue.message)

        # Determine reference type from field_path
        ref_type = self._determine_reference_type(issue.field_path)

        # Determine target folder based on reference type
        if ref_type == "author":
            folder = "pages/authors-colllection"
        elif ref_type == "category":
            folder = self._infer_category_folder(issue)
        else:
            folder = "pages"

        target_file = f"{folder}/{ref_id}.yaml"
        self.config_dir / target_file

        # Get site languages
        languages = self._get_site_languages()

        # Generate minimal YAML content
        yaml_content = self.yaml_gen.generate_minimal_page(
            page_id=ref_id, page_type=ref_type, languages=languages
        )

        # Generate diff (old_content is None for new files)
        diff = self.diff_gen.generate_diff(
            old_content=None, new_content=yaml_content, file_path=target_file
        )

        return Correction(
            issue=issue,
            action="create_file",
            target_file=target_file,
            new_content=yaml_content,
            old_content=None,
            diff=diff,
            preview=f"Create missing {ref_type} page '{ref_id}'",
            safety="safe",
            rationale=f"Referenced {ref_type} '{ref_id}' does not exist in {folder}/",
        )

    def _create_missing_author(self, issue: Issue) -> Correction:
        """Create missing author page with richer defaults.

        Handles REF002 issues by creating an author page with bio template,
        social links, and role information. Uses more comprehensive defaults
        than generic page creation.

        Args:
        ----
            issue: REF002 issue with missing author details

        Returns:
        -------
            Correction creating author page with bio and social templates

        Examples:
        --------
            >>> issue = Issue(
            ...     rule_id="REF002",
            ...     message="Referenced author 'john-smith' does not exist",
            ...     affected_file="pages/blog-colllection/post.yaml",
            ...     field_path="author"
            ... )
            >>> correction = generator._create_missing_author(issue)
            >>> "bio" in correction.new_content
            True
            >>> "social" in correction.new_content
            True

        """
        # Extract author ID from message
        author_id = self._extract_reference_id(issue.message)

        # Get site languages
        languages = self._get_site_languages()

        # Generate author-specific YAML with bio, social, etc.
        yaml_content = self.yaml_gen.generate_author_page(author_id=author_id, languages=languages)

        target_file = f"pages/authors-colllection/{author_id}.yaml"

        # Generate diff
        diff = self.diff_gen.generate_diff(
            old_content=None, new_content=yaml_content, file_path=target_file
        )

        return Correction(
            issue=issue,
            action="create_file",
            target_file=target_file,
            new_content=yaml_content,
            old_content=None,
            diff=diff,
            preview=f"Create missing author page '{author_id}' with bio template",
            safety="safe",
            rationale=f"Author '{author_id}' is referenced but does not exist in pages/authors-colllection/",
        )

    def _create_missing_category(self, issue: Issue) -> Correction:
        """Create missing category page for collection organization.

        Handles REF003 issues by creating a category archive page that
        belongs to a specific collection. Infers the parent collection
        from the issue's affected_file path.

        Args:
        ----
            issue: REF003 issue with missing category details

        Returns:
        -------
            Correction creating category archive page linked to collection

        Examples:
        --------
            >>> issue = Issue(
            ...     rule_id="REF003",
            ...     message="Referenced category 'tutorials' does not exist",
            ...     affected_file="pages/blog-colllection/post.yaml",
            ...     field_path="category"
            ... )
            >>> correction = generator._create_missing_category(issue)
            >>> "category_archive" in correction.new_content
            True

        """
        # Extract category ID from message
        category_id = self._extract_reference_id(issue.message)

        # Infer parent collection from affected_file path
        collection_id = self._infer_collection_from_path(issue.affected_file)

        # Get site languages
        languages = self._get_site_languages()

        # Generate category-specific YAML
        yaml_content = self.yaml_gen.generate_category_page(
            category_id=category_id, collection_id=collection_id, languages=languages
        )

        # Categories are stored in pages/ folder (not in collection folder)
        target_file = f"pages/{collection_id}_category_{category_id.replace('-', '_')}.yaml"

        # Generate diff
        diff = self.diff_gen.generate_diff(
            old_content=None, new_content=yaml_content, file_path=target_file
        )

        return Correction(
            issue=issue,
            action="create_file",
            target_file=target_file,
            new_content=yaml_content,
            old_content=None,
            diff=diff,
            preview=f"Create missing category page '{category_id}' for collection '{collection_id}'",
            safety="safe",
            rationale=f"Category '{category_id}' is referenced in collection '{collection_id}' but does not exist",
        )

    def _extract_reference_id(self, message: str) -> str:
        """Extract reference ID from issue message.

        Parses the issue message to extract the reference identifier.
        Message format: "Referenced {field} '{ref_id}' does not exist"

        Args:
        ----
            message: Issue message containing reference ID in quotes

        Returns:
        -------
            Extracted reference ID (e.g., 'john-doe', 'tutorials')

        Examples:
        --------
            >>> msg = "Referenced author 'john-doe' does not exist"
            >>> generator._extract_reference_id(msg)
            'john-doe'

            >>> msg = "Referenced category 'web-development' does not exist"
            >>> generator._extract_reference_id(msg)
            'web-development'

        Raises:
        ------
            ValueError: If message format is unexpected and ID cannot be extracted

        """
        # Pattern: Referenced {field} '{ref_id}' does not exist
        match = re.search(r"'([^']+)'", message)
        if match:
            return match.group(1)

        # Fallback: try to extract anything that looks like a kebab-case ID
        match = re.search(r"\b([a-z0-9]+(?:-[a-z0-9]+)*)\b", message)
        if match:
            return match.group(1)

        raise ValueError(f"Could not extract reference ID from message: {message}")

    def _determine_reference_type(self, field_path: str | None) -> str:
        """Determine reference type from field path.

        Maps field names to reference types (author, category, regular).

        Args:
        ----
            field_path: Field path from Issue (e.g., 'author', 'category', 'related')

        Returns:
        -------
            Reference type: 'author', 'category', or 'regular'

        Examples:
        --------
            >>> generator._determine_reference_type("author")
            'author'
            >>> generator._determine_reference_type("category")
            'category'
            >>> generator._determine_reference_type("related")
            'regular'
            >>> generator._determine_reference_type(None)
            'regular'

        """
        if field_path is None:
            return "regular"

        field_path_lower = field_path.lower()

        if "author" in field_path_lower:
            return "author"
        elif "category" in field_path_lower or "categories" in field_path_lower:
            return "category"
        else:
            return "regular"

    def _get_site_languages(self) -> list[str]:
        """Extract languages from site_config.yaml.

        Loads the site configuration and extracts the list of language codes.

        Returns
        -------
            List of ISO 639-1 language codes (e.g., ['en', 'hr', 'sl'])
            Defaults to ['en'] if site_config.yaml is not found or has no languages

        Examples
        --------
            >>> languages = generator._get_site_languages()
            >>> 'en' in languages
            True

        """
        site_config_path = self.config_dir / "site_config.yaml"

        if not site_config_path.exists():
            # Fallback to English if site_config.yaml doesn't exist
            return ["en"]

        try:
            with open(site_config_path, encoding="utf-8") as f:
                site_config = yaml.safe_load(f)

            # Extract language codes from languages list
            languages = site_config.get("languages", [])

            if isinstance(languages, list) and len(languages) > 0:
                # Languages may be objects with 'code' field or just strings
                lang_codes = []
                for lang in languages:
                    if isinstance(lang, dict) and "code" in lang:
                        lang_codes.append(lang["code"])
                    elif isinstance(lang, str):
                        lang_codes.append(lang)

                return lang_codes if lang_codes else ["en"]

            return ["en"]

        except Exception:
            # Fallback to English on any error
            return ["en"]

    def _infer_category_folder(self, issue: Issue) -> str:
        """Infer which collection folder the category belongs to.

        Determines the parent collection by analyzing the affected_file path.
        Categories in ASTROFORGE are stored in pages/ folder, not in collection folders.

        Args:
        ----
            issue: Issue object with affected_file path

        Returns:
        -------
            Folder path where category page should be created (always "pages")

        Examples:
        --------
            >>> issue = Issue(affected_file="pages/blog-colllection/post.yaml", ...)
            >>> generator._infer_category_folder(issue)
            'pages'

        Notes:
        -----
            Categories are NOT stored in collection folders. They are regular pages
            in pages/ folder with type="category_archive". The page_id includes
            the collection name for namespacing: {collection}_category_{category_id}

        """
        # Categories are always in pages/ folder (not in collection folders)
        # The page_id includes collection name: {collection}_category_{category_id}
        return "pages"

    def _infer_collection_from_path(self, affected_file: str) -> str:
        """Infer parent collection ID from affected file path.

        Extracts the collection identifier from a collection item file path.
        Path format: "pages/{collection_id}-colllection/{item_id}.yaml"

        Args:
        ----
            affected_file: Path to the affected file (e.g., "pages/blog-colllection/post.yaml")

        Returns:
        -------
            Collection ID extracted from path (e.g., "blog")

        Examples:
        --------
            >>> path = "pages/blog-colllection/my-post.yaml"
            >>> generator._infer_collection_from_path(path)
            'blog'

            >>> path = "pages/portfolio-colllection/project-1.yaml"
            >>> generator._infer_collection_from_path(path)
            'portfolio'

            >>> path = "pages/home.yaml"  # Not a collection item
            >>> generator._infer_collection_from_path(path)
            'unknown'

        Notes:
        -----
            - Collection folders use "-colllection" suffix (3 L's, not 2)
            - Returns "unknown" if path doesn't match collection pattern

        """
        # Pattern: pages/{collection_id}-colllection/{item_id}.yaml
        match = re.search(r"pages/([a-z0-9_-]+)-colllection/", affected_file)
        if match:
            return match.group(1)

        # Fallback if not a collection item path
        return "unknown"
