"""Interlink validation rules.

Detects:
- Broken internal links
- External links missing security/SEO attributes
- Duplicate link targets in sections
"""

from typing import Any, Literal

from .base import CATEGORY_INTERLINKS, Issue


class BrokenInternalLinkRule:
    """Detect internal links pointing to non-existent pages.

    Checks all href values starting with '/' to ensure target page exists.
    Works universally across all page types and collections.

    Rule ID: LINK001
    Severity: ERROR

    Example:
        >>> rule = BrokenInternalLinkRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {"page_id": "home", "slug": ""},
        ...         "about": {"page_id": "about", "slug": "about"}
        ...     },
        ...     "all_urls": ["/", "/about/"],
        ...     "sections": {
        ...         "home": [
        ...             {"cta": {"href": "/contact/"}}  # Missing!
        ...         ]
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> "contact" in issues[0].message
        True
    """

    rule_id = "LINK001"
    category = CATEGORY_INTERLINKS
    description = "Detect internal links pointing to non-existent pages"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for broken internal links.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for broken internal links
        """
        issues: list[Issue] = []

        # Collect all valid URLs from pages and collections
        valid_urls = self._collect_valid_urls(config_data)

        # Check links in all pages
        pages = config_data.get("pages", {})
        for page_id, page_data in pages.items():
            page_file = self._get_page_file(page_id, config_data)
            page_issues = self._check_links_in_data(page_data, page_file, valid_urls, prefix="")
            issues.extend(page_issues)

        # Check links in collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                item_issues = self._check_links_in_data(item, item_file, valid_urls, prefix="")
                issues.extend(item_issues)

        return issues

    def _collect_valid_urls(self, config_data: dict[str, Any]) -> set[str]:
        """Collect all valid URLs from site configuration.

        Args:
            config_data: Complete site configuration

        Returns:
            Set of valid URL paths
        """
        valid_urls: set[str] = set()

        # Add homepage
        valid_urls.add("/")

        # Add all page URLs
        pages = config_data.get("pages", {})
        for page_data in pages.values():
            slug_value = page_data.get("slug", "")

            # Handle multilingual slugs (dict) and non-multilingual (string)
            slugs_to_check = []
            if isinstance(slug_value, dict):
                # Multilingual: {"en": "home", "hr": "pocetna"}
                slugs_to_check = list(slug_value.values())
            elif isinstance(slug_value, str):
                # Non-multilingual: "home"
                slugs_to_check = [slug_value] if slug_value else []

            for slug in slugs_to_check:
                if slug == "":
                    url = "/"
                elif slug.startswith("/"):
                    url = slug if slug.endswith("/") else f"{slug}/"
                else:
                    url = f"/{slug}/" if not slug.endswith("/") else f"/{slug}"
                valid_urls.add(url)

        # Add collection item URLs (per ADR-005, these are flattened to L1)
        collection_items = config_data.get("collection_items", {})
        for items in collection_items.values():
            for item in items:
                slug_value = item.get("slug", "")

                # Handle multilingual and non-multilingual slugs
                slugs_to_check = []
                if isinstance(slug_value, dict):
                    slugs_to_check = list(slug_value.values())
                elif isinstance(slug_value, str) and slug_value:
                    slugs_to_check = [slug_value]

                for slug in slugs_to_check:
                    url = f"/{slug}/" if not slug.endswith("/") else f"/{slug}"
                    valid_urls.add(url)

        # Add category URLs (also flattened to L1)
        pages_with_categories = [
            p for p in pages.values() if "categories" in p and "collection_type" in p
        ]
        for page_data in pages_with_categories:
            categories = page_data.get("categories", [])
            for category in categories:
                if isinstance(category, dict):
                    cat_slug_value = category.get("slug", "")

                    # Handle multilingual and non-multilingual category slugs
                    slugs_to_check = []
                    if isinstance(cat_slug_value, dict):
                        slugs_to_check = list(cat_slug_value.values())
                    elif isinstance(cat_slug_value, str) and cat_slug_value:
                        slugs_to_check = [cat_slug_value]

                    for cat_slug in slugs_to_check:
                        url = f"/{cat_slug}/" if not cat_slug.endswith("/") else f"/{cat_slug}"
                        valid_urls.add(url)

        return valid_urls

    def _get_page_file(self, page_id: str, config_data: dict[str, Any]) -> str:
        """Get file path for a page.

        Args:
            page_id: Page identifier
            config_data: Complete site configuration

        Returns:
            File path string
        """
        # Check if this is a collection page
        pages = config_data.get("pages", {})
        page_data = pages.get(page_id, {})

        if "collection_type" in page_data:
            return f"pages/{page_id}.yaml"
        return f"pages/{page_id}.yaml"

    def _check_links_in_data(
        self,
        data: Any,
        file_path: str,
        valid_urls: set[str],
        prefix: str,
    ) -> list[Issue]:
        """Recursively check for broken links in data structure.

        Args:
            data: Data to check (dict, list, or primitive)
            file_path: File path for error reporting
            valid_urls: Set of valid URL paths
            prefix: Current field path prefix

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        if isinstance(data, dict):
            for key, value in data.items():
                new_prefix = f"{prefix}.{key}" if prefix else key

                # Check href fields
                if key in ("href", "url", "link") and isinstance(value, str):
                    if value.startswith("/") and not value.startswith("//"):
                        # Internal link - normalize and check
                        normalized_url = value if value.endswith("/") else f"{value}/"
                        if normalized_url not in valid_urls:
                            severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                            issues.append(
                                Issue(
                                    severity=severity,
                                    category=self.category,
                                    rule_id=self.rule_id,
                                    message=f"Internal link '{value}' points to non-existent page",
                                    affected_file=file_path,
                                    field_path=new_prefix,
                                    proposed_fix=f"Create page with slug '{value.strip('/')}' or update link to valid URL",
                                )
                            )

                # Recurse into nested structures
                issues.extend(self._check_links_in_data(value, file_path, valid_urls, new_prefix))

        elif isinstance(data, list):
            for idx, item in enumerate(data):
                new_prefix = f"{prefix}[{idx}]"
                issues.extend(self._check_links_in_data(item, file_path, valid_urls, new_prefix))

        return issues


class ExternalLinkAttributesRule:
    """Ensure external links have proper security/SEO attributes.

    External links should have:
    - rel="noopener" (security - prevents window.opener access)
    - target="_blank" should have noopener

    Rule ID: LINK002
    Severity: WARNING

    Example:
        >>> rule = ExternalLinkAttributesRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {
        ...             "sections": [
        ...                 {
        ...                     "cta": {
        ...                         "href": "https://external.com",
        ...                         "target": "_blank"
        ...                         # Missing rel="noopener"!
        ...                     }
        ...                 }
        ...             ]
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
    """

    rule_id = "LINK002"
    category = CATEGORY_INTERLINKS
    description = "Ensure external links have proper security/SEO attributes"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for external links missing security attributes.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for external links
        """
        issues: list[Issue] = []

        # Check links in all pages
        pages = config_data.get("pages", {})
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            page_issues = self._check_external_links_in_data(page_data, page_file, prefix="")
            issues.extend(page_issues)

        # Check links in collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                item_issues = self._check_external_links_in_data(item, item_file, prefix="")
                issues.extend(item_issues)

        return issues

    def _check_external_links_in_data(self, data: Any, file_path: str, prefix: str) -> list[Issue]:
        """Recursively check for external links missing attributes.

        Args:
            data: Data to check
            file_path: File path for error reporting
            prefix: Current field path prefix

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        if isinstance(data, dict):
            # Check if this is a link object
            href = data.get("href", "")
            target = data.get("target", "")
            rel = data.get("rel", "")

            if href and self._is_external_url(href):
                # External link with target="_blank" should have noopener
                if target == "_blank" and "noopener" not in rel:
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"External link '{href}' with target='_blank' missing rel='noopener' (security risk)",
                            affected_file=file_path,
                            field_path=f"{prefix}.rel" if prefix else "rel",
                            proposed_fix="Add rel='noopener' or rel='noopener nofollow' to the link",
                        )
                    )

            # Recurse into nested structures
            for key, value in data.items():
                new_prefix = f"{prefix}.{key}" if prefix else key
                issues.extend(self._check_external_links_in_data(value, file_path, new_prefix))

        elif isinstance(data, list):
            for idx, item in enumerate(data):
                new_prefix = f"{prefix}[{idx}]"
                issues.extend(self._check_external_links_in_data(item, file_path, new_prefix))

        return issues

    def _is_external_url(self, url: str) -> bool:
        """Check if URL is external.

        Args:
            url: URL to check

        Returns:
            True if external, False otherwise
        """
        if not url:
            return False

        # External URLs start with http:// or https:// or //
        return url.startswith("http://") or url.startswith("https://") or url.startswith("//")


class DuplicateLinkTargetsRule:
    """Detect multiple links to same target in a section.

    Having many duplicate links in one section is usually unintentional
    and creates poor UX.

    Rule ID: LINK003
    Severity: SUGGESTION

    Example:
        >>> rule = DuplicateLinkTargetsRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {
        ...             "sections": [
        ...                 {
        ...                     "items": [
        ...                         {"cta": {"href": "/contact/"}},
        ...                         {"cta": {"href": "/contact/"}},
        ...                         {"cta": {"href": "/contact/"}},
        ...                         {"cta": {"href": "/contact/"}},
        ...                         {"cta": {"href": "/contact/"}}  # 5 times!
        ...                     ]
        ...                 }
        ...             ]
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
    """

    rule_id = "LINK003"
    category = CATEGORY_INTERLINKS
    description = "Detect excessive duplicate links in sections"

    # Threshold for duplicate links
    DUPLICATE_THRESHOLD = 4

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for duplicate link targets.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for duplicate links
        """
        issues: list[Issue] = []

        # Check sections in all pages
        pages = config_data.get("pages", {})
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            sections = page_data.get("sections", [])

            for idx, section in enumerate(sections):
                section_issues = self._check_section_duplicates(
                    section, page_file, f"sections[{idx}]"
                )
                issues.extend(section_issues)

        # Check sections in collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                sections = item.get("sections", [])

                for idx, section in enumerate(sections):
                    section_issues = self._check_section_duplicates(
                        section, item_file, f"sections[{idx}]"
                    )
                    issues.extend(section_issues)

        return issues

    def _check_section_duplicates(
        self, section: dict[str, Any], file_path: str, section_path: str
    ) -> list[Issue]:
        """Check for duplicate links in a section.

        Args:
            section: Section data
            file_path: File path for error reporting
            section_path: Path to section in config

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        # Collect all links in this section
        links = self._collect_links_in_data(section)

        # Count occurrences
        link_counts: dict[str, int] = {}
        for link in links:
            link_counts[link] = link_counts.get(link, 0) + 1

        # Report duplicates above threshold
        for link, count in link_counts.items():
            if count >= self.DUPLICATE_THRESHOLD:
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "SUGGESTION"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Link '{link}' appears {count} times in section (possible UX issue)",
                        affected_file=file_path,
                        field_path=section_path,
                        proposed_fix="Consider reducing duplicate links to same target",
                    )
                )

        return issues

    def _collect_links_in_data(self, data: Any) -> list[str]:
        """Recursively collect all href values from data.

        Args:
            data: Data to collect links from

        Returns:
            List of href values
        """
        links: list[str] = []

        if isinstance(data, dict):
            # Check for href field
            href = data.get("href")
            if href and isinstance(href, str):
                links.append(href)

            # Recurse
            for value in data.values():
                links.extend(self._collect_links_in_data(value))

        elif isinstance(data, list):
            for item in data:
                links.extend(self._collect_links_in_data(item))

        return links
