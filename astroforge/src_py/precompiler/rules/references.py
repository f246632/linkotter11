"""Reference validation rules.

Detects:
- Missing author references
- Missing category references
- Missing tag references
- Broken related content links
- Invalid Schema.org itemRef
"""

from typing import Any, Literal

from .base import CATEGORY_REFERENCES, Issue


class MissingReferenceRule:
    """Detect missing referenced items (authors, categories, etc.).

    This rule is UNIVERSAL - works for ANY collection type.
    It checks all reference fields regardless of collection name.

    Rule ID: REF001
    Severity: ERROR

    Example:
        >>> rule = MissingReferenceRule()
        >>> config = {
        ...     "pages": {
        ...         "blog": {"collection_type": "blog"},
        ...         "author-john": {"page_id": "author-john"}
        ...     },
        ...     "collection_items": {
        ...         "blog": [
        ...             {
        ...                 "item_id": "post-1",
        ...                 "author": "author-john"  # Exists
        ...             },
        ...             {
        ...                 "item_id": "post-2",
        ...                 "author": "author-jane"  # Missing!
        ...             }
        ...         ]
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'ERROR'
        >>> "author-jane" in issues[0].message
        True
    """

    rule_id = "REF001"
    category = CATEGORY_REFERENCES
    description = "Detect references to non-existent items"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for missing references.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for missing references
        """
        issues: list[Issue] = []

        # Get all pages
        pages = config_data.get("pages", {})

        # Find collection pages
        for page_id, page_data in pages.items():
            if "collection_type" in page_data:
                # Universal collection handling
                collection_issues = self._check_collection_references(
                    page_id, page_data, pages, config_data
                )
                issues.extend(collection_issues)

        return issues

    def _check_collection_references(
        self,
        collection_id: str,
        collection_page: dict[str, Any],
        all_pages: dict[str, Any],
        config_data: dict[str, Any],
    ) -> list[Issue]:
        """Check references in collection items.

        Args:
            collection_id: Collection page ID
            collection_page: Collection page config
            all_pages: All pages in site
            config_data: Complete config data

        Returns:
            List of issues
        """
        issues: list[Issue] = []

        # Collection items are in pages/{collection_id}-colllection/
        collection_folder = f"pages/{collection_id}-colllection"

        # Get collection items from config_data
        collection_items = config_data.get("collection_items", {}).get(collection_id, [])

        for item in collection_items:
            item_id = item.get("item_id", "unknown")
            item_file = f"{collection_folder}/{item_id}.yaml"

            # Check reference fields (author, category, related, etc.)
            reference_fields = ["author", "category", "related", "tags"]

            for field in reference_fields:
                if field in item:
                    ref_value = item[field]

                    # Skip if not a string or list (e.g., dict objects)
                    if not isinstance(ref_value, str | list):
                        continue

                    # Handle single reference or list of references
                    refs = [ref_value] if isinstance(ref_value, str) else ref_value

                    for ref in refs:
                        if isinstance(ref, str) and not self._reference_exists(ref, all_pages):
                            severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                            issues.append(
                                Issue(
                                    severity=severity,
                                    category=self.category,
                                    rule_id=self.rule_id,
                                    message=f"Referenced {field} '{ref}' does not exist",
                                    affected_file=item_file,
                                    field_path=field,
                                    proposed_fix=f"Create missing reference: pages/{field}s-colllection/{ref}.yaml",
                                )
                            )

        return issues

    def _reference_exists(self, ref_id: str, all_pages: dict[str, Any]) -> bool:
        """Check if referenced page exists.

        Args:
            ref_id: Reference ID to check
            all_pages: All pages in site

        Returns:
            True if reference exists, False otherwise
        """
        # Check if page with this ID exists
        return ref_id in all_pages
