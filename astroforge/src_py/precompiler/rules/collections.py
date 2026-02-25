"""Collection validation rules.

Detects:
- Empty collections (collection page without items)
- Orphan collection items (items without parent collection)
- Category pages without parent collection
"""

from typing import Any, Literal

from .base import CATEGORY_COLLECTIONS, Issue


class EmptyCollectionRule:
    """Detect collection pages with no items.

    UNIVERSAL: Works for any collection type.

    If a page has collection_type field but no items in
    {page_id}-colllection/ folder, report as warning.

    Rule ID: COLL001
    Severity: WARNING

    Example:
        >>> rule = EmptyCollectionRule()
        >>> config = {
        ...     "pages": {
        ...         "blog": {"page_id": "blog", "collection_type": "blog"}
        ...     },
        ...     "collection_items": {
        ...         "blog": []  # No items!
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'WARNING'
        >>> "no items" in issues[0].message.lower()
        True
    """

    rule_id = "COLL001"
    category = CATEGORY_COLLECTIONS
    description = "Detect collection pages with no items"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for empty collections.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for empty collections
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})
        collection_items = config_data.get("collection_items", {})

        # Find all collection pages
        for page_id, page_data in pages.items():
            if "collection_type" in page_data:
                # Check if collection has items
                items = collection_items.get(page_id, [])

                if len(items) == 0:
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Collection '{page_id}' has no items",
                            affected_file=f"pages/{page_id}.yaml",
                            field_path="collection_type",
                            proposed_fix=f"Add items to pages/{page_id}-colllection/ folder or remove collection_type field",
                        )
                    )

        return issues


class OrphanCollectionItemRule:
    """Detect collection items without parent collection page.

    If folder {collection}-colllection/ exists (or items reference it)
    but no page with page_id={collection} and collection_type field,
    items are orphaned.

    Rule ID: COLL002
    Severity: ERROR

    Example:
        >>> rule = OrphanCollectionItemRule()
        >>> config = {
        ...     "pages": {},  # No collection page
        ...     "collection_items": {
        ...         "blog": [{"item_id": "post-1"}]  # But has items!
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'ERROR'
        >>> "orphaned" in issues[0].message.lower()
        True
    """

    rule_id = "COLL002"
    category = CATEGORY_COLLECTIONS
    description = "Detect collection items without parent collection page"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for orphaned collection items.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for orphaned items
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})
        collection_items = config_data.get("collection_items", {})

        # Find all collection IDs that have items
        for collection_id, items in collection_items.items():
            if len(items) == 0:
                continue

            # Check if parent collection page exists
            parent_page = pages.get(collection_id)

            if parent_page is None or "collection_type" not in parent_page:
                item_count = len(items)
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Collection '{collection_id}' has {item_count} orphaned items (no parent collection page)",
                        affected_file=f"pages/{collection_id}-colllection/",
                        field_path=None,
                        proposed_fix=f"Create pages/{collection_id}.yaml with collection_type field",
                    )
                )

        return issues


class CategoryWithoutCollectionRule:
    """Detect category pages referencing non-existent collection.

    Category archives require parent collection to exist.

    Rule ID: COLL003
    Severity: ERROR

    Example:
        >>> rule = CategoryWithoutCollectionRule()
        >>> config = {
        ...     "pages": {
        ...         "category-tech": {
        ...             "page_id": "category-tech",
        ...             "is_category": True,
        ...             "parent_collection": "blog"  # But blog doesn't exist!
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'ERROR'
    """

    rule_id = "COLL003"
    category = CATEGORY_COLLECTIONS
    description = "Detect category pages referencing non-existent collection"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for category pages without parent collection.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for invalid category pages
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})

        # Find all collection page IDs
        collection_ids = {
            page_id for page_id, page_data in pages.items() if "collection_type" in page_data
        }

        # Check all pages for category references
        for page_id, page_data in pages.items():
            # Check if this is a category page
            is_category = page_data.get("is_category", False)
            parent_collection = page_data.get("parent_collection")

            if is_category and parent_collection:
                if parent_collection not in collection_ids:
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Category page '{page_id}' references non-existent collection '{parent_collection}'",
                            affected_file=f"pages/{page_id}.yaml",
                            field_path="parent_collection",
                            proposed_fix=f"Create collection page pages/{parent_collection}.yaml or fix parent_collection reference",
                        )
                    )

        return issues
