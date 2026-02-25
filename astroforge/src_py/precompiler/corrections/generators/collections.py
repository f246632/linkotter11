"""Collections correction generator.

Generates automated corrections for collection validation issues:
- COLL001: Empty collections → add placeholder item
- COLL002: Missing templates → create basic template
- COLL003: Unused categories → remove or link to collection

This module provides the CollectionsCorrectionGenerator class that produces
Correction objects for issues detected by the Collections detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"blog": {"collection_type": "blog"}}
    >>> generator = CollectionsCorrectionGenerator(config_dir, all_pages)
    >>> issue = Issue(
    ...     severity="WARNING",
    ...     category="Collections",
    ...     rule_id="COLL001",
    ...     message="Collection 'blog' has no items",
    ...     affected_file="pages/blog.yaml",
    ...     field_path="collection_type"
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
from src_py.precompiler.corrections.yaml_generator import YAMLGenerator
from src_py.precompiler.rules.base import Issue


class CollectionsCorrectionGenerator:
    """Generates corrections for collection validation issues.

    Handles automatic correction generation for empty collections, missing
    templates, and unused categories.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        diff_gen: DiffGenerator instance for creating unified diffs
        yaml_gen: YAMLGenerator instance for creating YAML content

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"blog": {"page_id": "blog", "collection_type": "blog"}}
        >>> generator = CollectionsCorrectionGenerator(config_dir, pages)
        >>> correction = generator.generate_correction(coll001_issue)
        >>> correction.action
        'create_file'

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any]) -> None:
        """Initialize the collections correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used for collection validation and item generation.

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.diff_gen = DiffGenerator()
        self.yaml_gen = YAMLGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for a collections issue.

        Routes to specific correction methods based on rule_id:
        - COLL001: Empty collections
        - COLL002: Orphan collection items
        - COLL003: Category without collection

        Args:
        ----
            issue: The detected collections issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="WARNING",
            ...     category="Collections",
            ...     rule_id="COLL001",
            ...     message="Collection 'portfolio' has no items",
            ...     affected_file="pages/portfolio.yaml",
            ...     field_path="collection_type"
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction.preview
            "Create placeholder item for collection 'portfolio'"

        """
        if issue.rule_id == "COLL001":
            return self._correct_empty_collection(issue)
        elif issue.rule_id == "COLL002":
            return self._correct_orphan_collection_items(issue)
        elif issue.rule_id == "COLL003":
            return self._correct_category_without_collection(issue)
        else:
            return None

    def _correct_empty_collection(self, issue: Issue) -> Correction | None:
        """Correct empty collection (COLL001).

        Creates a placeholder item in the collection's items folder to help
        users understand the structure and get started.

        Args:
        ----
            issue: COLL001 issue with empty collection

        Returns:
        -------
            Correction to create placeholder collection item, or None if
            collection ID cannot be determined.

        Notes:
        -----
            - Safety: "safe" (creates example item, doesn't modify existing content)
            - Creates file in {collection_id}-colllection/ folder
            - Item has [PLACEHOLDER] markers for user to replace

        """
        # Extract collection_id from affected_file
        # Format: "pages/blog.yaml" -> collection_id = "blog"
        import re

        match = re.search(r"pages/([^/]+)\.yaml", issue.affected_file)
        if not match:
            return None

        collection_id = match.group(1)

        # Get collection page data to determine languages
        self.all_pages.get(collection_id, {})

        # Try to infer languages from site config or default to ["en"]
        # In a full implementation, we'd read site_config.yaml
        languages = ["en"]  # Default fallback

        # Create placeholder item
        item_id = "example-item"
        item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
        item_file_path = self.config_dir / item_file

        # Generate placeholder item content
        placeholder_content = self.yaml_gen.generate_minimal_page(
            page_id=item_id, page_type="collection_item", languages=languages
        )

        # Add placeholder marker
        placeholder_content = f"# PLACEHOLDER: Example item for collection '{collection_id}'\n# Replace this with your actual content\n\n{placeholder_content}"

        # Create directory if needed
        item_dir = item_file_path.parent
        if not item_dir.exists():
            item_dir.mkdir(parents=True, exist_ok=True)

        diff = self.diff_gen.generate_diff(None, placeholder_content, item_file)

        return Correction(
            issue=issue,
            action="create_file",
            target_file=item_file,
            new_content=placeholder_content,
            old_content=None,
            diff=diff,
            preview=f"Create placeholder item 'example-item' for collection '{collection_id}'",
            safety="safe",
            rationale=f"Collection '{collection_id}' is empty. Created placeholder item to demonstrate structure. Replace with actual content.",
        )

    def _correct_orphan_collection_items(self, issue: Issue) -> Correction | None:
        """Correct orphan collection items (COLL002).

        Creates the missing parent collection page for orphaned items.

        Args:
        ----
            issue: COLL002 issue with orphan collection items

        Returns:
        -------
            Correction to create parent collection page, or None if collection
            ID cannot be determined.

        Notes:
        -----
            - Safety: "safe" (creates new file, doesn't modify existing content)
            - Creates collection page with collection_type field
            - Automatically links to existing items

        """
        # Extract collection_id from affected_file
        # Format: "pages/blog-colllection/" -> collection_id = "blog"
        import re

        match = re.search(r"pages/([^/]+)-colllection", issue.affected_file)
        if not match:
            return None

        collection_id = match.group(1)

        # Determine languages (default to ["en"])
        languages = ["en"]

        # Create collection page
        collection_file = f"pages/{collection_id}.yaml"
        collection_file_path = self.config_dir / collection_file

        if collection_file_path.exists():
            # Page exists but missing collection_type, modify it
            old_content = collection_file_path.read_text()
            try:
                data = yaml.safe_load(old_content)
                data["collection_type"] = collection_id
                new_content = yaml.dump(
                    data, default_flow_style=False, allow_unicode=True, sort_keys=False
                )

                diff = self.diff_gen.generate_diff(old_content, new_content, collection_file)

                return Correction(
                    issue=issue,
                    action="modify_file",
                    target_file=collection_file,
                    new_content=new_content,
                    old_content=old_content,
                    diff=diff,
                    preview=f"Add collection_type field to '{collection_id}' page",
                    safety="safe",
                    rationale=f"Collection items exist in '{collection_id}-colllection/' but parent page lacks collection_type field. Added field to link items.",
                )
            except yaml.YAMLError:
                return None
        else:
            # Create new collection page
            collection_content = self.yaml_gen.generate_minimal_page(
                page_id=collection_id, page_type="regular", languages=languages
            )

            # Add collection_type field
            data = yaml.safe_load(collection_content)
            data["collection_type"] = collection_id
            collection_content = yaml.dump(
                data, default_flow_style=False, allow_unicode=True, sort_keys=False
            )

            diff = self.diff_gen.generate_diff(None, collection_content, collection_file)

            return Correction(
                issue=issue,
                action="create_file",
                target_file=collection_file,
                new_content=collection_content,
                old_content=None,
                diff=diff,
                preview=f"Create collection page '{collection_id}' for orphaned items",
                safety="safe",
                rationale=f"Collection items exist in '{collection_id}-colllection/' but no parent collection page. Created page to link items.",
            )

    def _correct_category_without_collection(self, issue: Issue) -> Correction | None:
        """Correct category without collection (COLL003).

        Adds comment suggesting to create parent collection or remove category reference.

        Args:
        ----
            issue: COLL003 issue with category referencing non-existent collection

        Returns:
        -------
            Correction to add comment about missing collection, or None if
            file cannot be read.

        Notes:
        -----
            - Safety: "review" (requires user decision on whether to create collection)
            - Cannot auto-create collection without knowing its purpose
            - Adds comment with options

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Extract collection reference from message
        import re

        match = re.search(r"collection '([^']+)'", issue.message)
        if not match:
            return None

        missing_collection = match.group(1)

        # Add comment with suggestions
        comment = f"# FIXME: Category references non-existent collection '{missing_collection}'\n# Option 1: Create pages/{missing_collection}.yaml with collection_type field\n# Option 2: Remove parent_collection reference if not needed"

        lines = old_content.split("\n")
        new_lines = []
        comment_added = False

        for i, line in enumerate(lines):
            if not comment_added and "parent_collection:" in line:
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
            preview=f"Add comment about missing parent collection '{missing_collection}'",
            safety="review",
            rationale=f"Category references non-existent collection '{missing_collection}'. Added comment with correction options.",
        )
