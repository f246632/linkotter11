"""SEO validation rules.

Detects:
- Missing critical SEO fields (meta_title, meta_description, slug)
- SEO field length violations (title/description too short/long)
- Invalid Schema.org type references
- L1 URL slug conflicts (ADR-005)
"""

from typing import Any, Literal

from .base import CATEGORY_SEO, Issue

# Schema.org types commonly used in the framework
# Based on schema_rich sections and collection types
VALID_SCHEMA_TYPES = {
    # General
    "WebPage",
    "WebSite",
    "Organization",
    "Person",
    # Content types
    "Article",
    "BlogPosting",
    "NewsArticle",
    "TechArticle",
    # Schema-rich sections
    "Course",
    "Book",
    "SoftwareApplication",
    "Event",
    "Recipe",
    "JobPosting",
    "ItemList",
    "HowTo",
    # E-commerce
    "Product",
    "Offer",
    "AggregateRating",
    "Review",
    # Business
    "LocalBusiness",
    "Service",
    "Place",
    # Media
    "ImageObject",
    "VideoObject",
}


class MissingSEOFieldsRule:
    """Detect missing critical SEO fields.

    Required fields for all pages:
    - meta_title (or fallback to title)
    - meta_description
    - slug
    - canonical (auto-generated but validate presence)

    Rule ID: SEO001
    Severity: ERROR

    Example:
        >>> rule = MissingSEOFieldsRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {
        ...             "page_id": "home",
        ...             "title": {"en": "Home"},
        ...             # Missing meta_description and slug!
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues) >= 1
        True
        >>> any("meta_description" in issue.message for issue in issues)
        True
    """

    rule_id = "SEO001"
    category = CATEGORY_SEO
    description = "Detect missing critical SEO fields"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for missing SEO fields.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for missing SEO fields
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})

        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"

            # Check for slug
            if "slug" not in page_data or not page_data["slug"]:
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Page '{page_id}' missing required 'slug' field",
                        affected_file=page_file,
                        field_path="slug",
                        proposed_fix=f"Add slug field with URL-friendly identifier (e.g., slug: '{page_id}')",
                    )
                )

            # Check for meta_description
            if "meta_description" not in page_data or not page_data["meta_description"]:
                severity_desc: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                issues.append(
                    Issue(
                        severity=severity_desc,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Page '{page_id}' missing required 'meta_description' field",
                        affected_file=page_file,
                        field_path="meta_description",
                        proposed_fix="Add meta_description with 150-160 character summary for search engines",
                    )
                )

            # Check for meta_title (can fallback to title)
            if "meta_title" not in page_data and "title" not in page_data:
                severity_title: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                issues.append(
                    Issue(
                        severity=severity_title,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Page '{page_id}' missing both 'meta_title' and 'title' fields",
                        affected_file=page_file,
                        field_path="meta_title",
                        proposed_fix="Add meta_title (50-60 characters) or title field",
                    )
                )

        # Check collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"

                if "slug" not in item or not item["slug"]:
                    severity_item: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                    issues.append(
                        Issue(
                            severity=severity_item,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Collection item '{collection_id}/{item_id}' missing 'slug' field",
                            affected_file=item_file,
                            field_path="slug",
                            proposed_fix=f"Add slug field (e.g., slug: '{item_id}')",
                        )
                    )

        return issues


class SEOFieldLengthRule:
    """Validate SEO field length constraints.

    Optimal lengths based on Google SERP display:
    - meta_title: 50-60 characters (truncated at ~60)
    - meta_description: 150-160 characters (truncated at ~155-160)

    Rule ID: SEO002
    Severity: WARNING

    Example:
        >>> rule = SEOFieldLengthRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {
        ...             "page_id": "home",
        ...             "meta_title": {"en": "A" * 100},  # Too long!
        ...             "meta_description": {"en": "Short"},  # Too short!
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues) >= 2
        True
    """

    rule_id = "SEO002"
    category = CATEGORY_SEO
    description = "Validate SEO field length constraints"

    # Length constraints
    META_TITLE_MIN = 30
    META_TITLE_MAX = 60
    META_DESC_MIN = 120
    META_DESC_MAX = 160

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check SEO field lengths.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for length violations
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})
        site_config = config_data.get("site_config", {})
        languages = site_config.get("languages", ["en"])

        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"

            # Check meta_title length
            meta_title = page_data.get("meta_title") or page_data.get("title")
            if meta_title:
                issues.extend(
                    self._check_field_length(
                        meta_title,
                        "meta_title",
                        self.META_TITLE_MIN,
                        self.META_TITLE_MAX,
                        page_id,
                        page_file,
                        languages,
                    )
                )

            # Check meta_description length
            meta_desc = page_data.get("meta_description")
            if meta_desc:
                issues.extend(
                    self._check_field_length(
                        meta_desc,
                        "meta_description",
                        self.META_DESC_MIN,
                        self.META_DESC_MAX,
                        page_id,
                        page_file,
                        languages,
                    )
                )

        return issues

    def _check_field_length(
        self,
        field_value: dict[str, str] | str,
        field_name: str,
        min_length: int,
        max_length: int,
        page_id: str,
        page_file: str,
        languages: list[str],
    ) -> list[Issue]:
        """Check length of multilingual or single field.

        Args:
            field_value: Field value (dict or string)
            field_name: Field name for error messages
            min_length: Minimum character length
            max_length: Maximum character length
            page_id: Page identifier
            page_file: Page file path
            languages: List of configured languages

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        # Handle multilingual fields
        if isinstance(field_value, dict):
            for lang in languages:
                if lang not in field_value:
                    continue

                text = field_value[lang]
                if not isinstance(text, str):
                    continue

                length = len(text)
                if length < min_length:
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Page '{page_id}' {field_name} too short ({length} chars, min {min_length}) [{lang}]",
                            affected_file=page_file,
                            field_path=f"{field_name}.{lang}",
                            proposed_fix=f"Expand {field_name} to {min_length}-{max_length} characters for better SEO",
                        )
                    )
                elif length > max_length:
                    severity_long: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity_long,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Page '{page_id}' {field_name} too long ({length} chars, max {max_length}) [{lang}]",
                            affected_file=page_file,
                            field_path=f"{field_name}.{lang}",
                            proposed_fix=f"Shorten {field_name} to {min_length}-{max_length} characters (Google truncates at ~{max_length})",
                        )
                    )

        # Handle non-multilingual fields
        elif isinstance(field_value, str):
            length = len(field_value)
            if length < min_length or length > max_length:
                severity_str: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                violation = "short" if length < min_length else "long"
                issues.append(
                    Issue(
                        severity=severity_str,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Page '{page_id}' {field_name} too {violation} ({length} chars)",
                        affected_file=page_file,
                        field_path=field_name,
                        proposed_fix=f"Adjust {field_name} to {min_length}-{max_length} characters",
                    )
                )

        return issues


class InvalidSchemaTypeRule:
    """Validate Schema.org type references.

    Checks that schema_type field references valid Schema.org types
    commonly used in the framework.

    Rule ID: SEO003
    Severity: ERROR

    Example:
        >>> rule = InvalidSchemaTypeRule()
        >>> config = {
        ...     "pages": {
        ...         "blog": {
        ...             "page_id": "blog",
        ...             "schema_type": "InvalidType"  # Not in valid list
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues) >= 1
        True
        >>> "InvalidType" in issues[0].message
        True
    """

    rule_id = "SEO003"
    category = CATEGORY_SEO
    description = "Validate Schema.org type references"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for invalid Schema.org types.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for invalid schema types
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})

        for page_id, page_data in pages.items():
            schema_type = page_data.get("schema_type")
            if schema_type and schema_type not in VALID_SCHEMA_TYPES:
                page_file = f"pages/{page_id}.yaml"
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Page '{page_id}' has invalid schema_type '{schema_type}'",
                        affected_file=page_file,
                        field_path="schema_type",
                        proposed_fix=f"Use valid Schema.org type: {', '.join(sorted(list(VALID_SCHEMA_TYPES)[:10]))}...",
                    )
                )

        # Check collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                schema_type = item.get("schema_type")
                if schema_type and schema_type not in VALID_SCHEMA_TYPES:
                    item_id = item.get("item_id", "unknown")
                    item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                    severity_item: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                    issues.append(
                        Issue(
                            severity=severity_item,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Collection item '{collection_id}/{item_id}' has invalid schema_type '{schema_type}'",
                            affected_file=item_file,
                            field_path="schema_type",
                            proposed_fix=f"Use valid Schema.org type from: {', '.join(sorted(list(VALID_SCHEMA_TYPES)[:5]))}...",
                        )
                    )

        return issues


class SlugConflictRule:
    """Detect L1 URL slug conflicts.

    Per ADR-005 (URL Flattening), all collection items and category
    archives are at L1 (root level), so slugs must be unique across:
    - Regular pages
    - Collection listings
    - Collection items
    - Category archives

    Rule ID: SEO004
    Severity: ERROR

    Example:
        >>> rule = SlugConflictRule()
        >>> config = {
        ...     "pages": {
        ...         "about": {"slug": {"en": "about"}},
        ...         "blog": {"collection_type": "blog"}
        ...     },
        ...     "collection_items": {
        ...         "blog": [{"item_id": "post", "slug": {"en": "about"}}]  # Conflict!
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues) >= 1
        True
        >>> "conflict" in issues[0].message.lower()
        True
    """

    rule_id = "SEO004"
    category = CATEGORY_SEO
    description = "Detect L1 URL slug conflicts (ADR-005)"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for L1 slug conflicts.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for slug conflicts
        """
        issues: list[Issue] = []

        site_config = config_data.get("site_config", {})
        languages = site_config.get("languages", ["en"])
        pages = config_data.get("pages", {})
        collection_items = config_data.get("collection_items", {})

        # Track slugs by language: {lang: {slug: [(source_type, source_id, file_path)]}}
        slug_registry: dict[str, dict[str, list[tuple[str, str, str]]]] = {
            lang: {} for lang in languages
        }

        # Collect regular page slugs
        for page_id, page_data in pages.items():
            slug_data = page_data.get("slug")
            if not slug_data:
                continue

            page_file = f"pages/{page_id}.yaml"

            if isinstance(slug_data, dict):
                for lang in languages:
                    if lang in slug_data:
                        slug = slug_data[lang]
                        if slug not in slug_registry[lang]:
                            slug_registry[lang][slug] = []
                        slug_registry[lang][slug].append(("page", page_id, page_file))
            elif isinstance(slug_data, str):
                # Non-multilingual slug
                for lang in languages:
                    if slug_data not in slug_registry[lang]:
                        slug_registry[lang][slug_data] = []
                    slug_registry[lang][slug_data].append(("page", page_id, page_file))

        # Collect collection item slugs
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                slug_data = item.get("slug")
                if not slug_data:
                    continue

                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"

                if isinstance(slug_data, dict):
                    for lang in languages:
                        if lang in slug_data:
                            slug = slug_data[lang]
                            if slug not in slug_registry[lang]:
                                slug_registry[lang][slug] = []
                            slug_registry[lang][slug].append(
                                ("collection_item", f"{collection_id}/{item_id}", item_file)
                            )
                elif isinstance(slug_data, str):
                    for lang in languages:
                        if slug_data not in slug_registry[lang]:
                            slug_registry[lang][slug_data] = []
                        slug_registry[lang][slug_data].append(
                            ("collection_item", f"{collection_id}/{item_id}", item_file)
                        )

        # Collect category slugs (from collection pages with categories defined)
        for page_id, page_data in pages.items():
            if "categories" not in page_data:
                continue

            categories = page_data.get("categories", [])
            for category in categories:
                if not isinstance(category, dict):
                    continue

                category_id = category.get("id", "")
                slug_data = category.get("slug")
                if not slug_data:
                    continue

                page_file = f"pages/{page_id}.yaml"

                if isinstance(slug_data, dict):
                    for lang in languages:
                        if lang in slug_data:
                            slug = slug_data[lang]
                            if slug not in slug_registry[lang]:
                                slug_registry[lang][slug] = []
                            slug_registry[lang][slug].append(
                                ("category", f"{page_id}/{category_id}", page_file)
                            )
                elif isinstance(slug_data, str):
                    for lang in languages:
                        if slug_data not in slug_registry[lang]:
                            slug_registry[lang][slug_data] = []
                        slug_registry[lang][slug_data].append(
                            ("category", f"{page_id}/{category_id}", page_file)
                        )

        # Find conflicts
        for lang, slugs in slug_registry.items():
            for slug, sources in slugs.items():
                if len(sources) > 1:
                    # Conflict detected
                    source_descriptions = [
                        f"{source_type}: {source_id}" for source_type, source_id, _ in sources
                    ]
                    affected_files = [file_path for _, _, file_path in sources]

                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"L1 slug conflict for '/{slug}/' [{lang}]: {', '.join(source_descriptions)}",
                            affected_file=affected_files[0],  # Report first file
                            field_path="slug",
                            proposed_fix=f"Rename one of the conflicting slugs. ADR-005: All items/categories at L1. Conflicts: {'; '.join(source_descriptions)}",
                        )
                    )

        return issues
