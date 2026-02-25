"""Navigation validation rules.

Detects:
- Broken navigation links (pointing to non-existent pages)
- Mega menu structure violations (too many groups, too deep nesting)
"""

from typing import Any, Literal

from .base import CATEGORY_NAVIGATION, Issue


class BrokenNavigationLinkRule:
    """Detect navigation links pointing to non-existent pages.

    Checks all navigation menu items across all languages to ensure
    href targets exist as valid pages.

    Rule ID: NAV001
    Severity: ERROR

    Example:
        >>> rule = BrokenNavigationLinkRule()
        >>> config = {
        ...     "site_config": {
        ...         "navigation": {
        ...             "main": {
        ...                 "en": [
        ...                     {"label": "About", "href": "/about/"},
        ...                     {"label": "Blog", "href": "/blog/"}  # Exists
        ...                 ]
        ...             }
        ...         }
        ...     },
        ...     "pages": {
        ...         "blog": {"slug": {"en": "blog"}}
        ...         # 'about' page missing!
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues) >= 1
        True
        >>> "about" in issues[0].message
        True
    """

    rule_id = "NAV001"
    category = CATEGORY_NAVIGATION
    description = "Detect navigation links pointing to non-existent pages"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for broken navigation links.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for broken navigation links
        """
        issues: list[Issue] = []

        site_config = config_data.get("site_config", {})
        navigation = site_config.get("navigation", {})
        pages = config_data.get("pages", {})
        collection_items = config_data.get("collection_items", {})

        # Build set of valid internal URLs
        valid_urls = self._build_valid_urls(pages, collection_items, site_config)

        # Check each navigation menu
        for menu_name, menu_data in navigation.items():
            if not isinstance(menu_data, dict):
                continue

            # Menu data is multilingual: {lang: [items]}
            for lang, items in menu_data.items():
                if not isinstance(items, list):
                    continue

                lang_valid_urls = valid_urls.get(lang, set())

                for idx, item in enumerate(items):
                    if not isinstance(item, dict):
                        continue

                    # Check main item
                    href = item.get("href", "")
                    if href and self._is_internal_link(href):
                        if href not in lang_valid_urls:
                            severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                            issues.append(
                                Issue(
                                    severity=severity,
                                    category=self.category,
                                    rule_id=self.rule_id,
                                    message=f"Navigation '{menu_name}' has broken link to '{href}' [{lang}]",
                                    affected_file="site_config.yaml",
                                    field_path=f"navigation.{menu_name}.{lang}[{idx}].href",
                                    proposed_fix=f"Create page with slug matching '{href}' or fix navigation href",
                                )
                            )

                    # Check submenu items
                    submenu = item.get("submenu", [])
                    if isinstance(submenu, list):
                        for sub_idx, sub_item in enumerate(submenu):
                            if not isinstance(sub_item, dict):
                                continue

                            sub_href = sub_item.get("href", "")
                            if sub_href and self._is_internal_link(sub_href):
                                if sub_href not in lang_valid_urls:
                                    severity_sub: Literal["ERROR", "WARNING", "SUGGESTION"] = (
                                        "ERROR"
                                    )
                                    issues.append(
                                        Issue(
                                            severity=severity_sub,
                                            category=self.category,
                                            rule_id=self.rule_id,
                                            message=f"Navigation '{menu_name}' submenu has broken link to '{sub_href}' [{lang}]",
                                            affected_file="site_config.yaml",
                                            field_path=f"navigation.{menu_name}.{lang}[{idx}].submenu[{sub_idx}].href",
                                            proposed_fix=f"Create page with slug matching '{sub_href}' or fix submenu href",
                                        )
                                    )

                    # Check mega menu items
                    mega_menu = item.get("mega_menu")
                    if isinstance(mega_menu, dict):
                        groups = mega_menu.get("groups", [])
                        if isinstance(groups, list):
                            for group_idx, group in enumerate(groups):
                                if not isinstance(group, dict):
                                    continue

                                group_items = group.get("items", [])
                                if isinstance(group_items, list):
                                    for item_idx, mega_item in enumerate(group_items):
                                        if not isinstance(mega_item, dict):
                                            continue

                                        mega_href = mega_item.get("href", "")
                                        if mega_href and self._is_internal_link(mega_href):
                                            if mega_href not in lang_valid_urls:
                                                severity_mega: Literal[
                                                    "ERROR", "WARNING", "SUGGESTION"
                                                ] = "ERROR"
                                                issues.append(
                                                    Issue(
                                                        severity=severity_mega,
                                                        category=self.category,
                                                        rule_id=self.rule_id,
                                                        message=f"Navigation '{menu_name}' mega menu has broken link to '{mega_href}' [{lang}]",
                                                        affected_file="site_config.yaml",
                                                        field_path=f"navigation.{menu_name}.{lang}[{idx}].mega_menu.groups[{group_idx}].items[{item_idx}].href",
                                                        proposed_fix=f"Create page with slug matching '{mega_href}' or fix mega menu href",
                                                    )
                                                )

        return issues

    def _build_valid_urls(
        self,
        pages: dict[str, Any],
        collection_items: dict[str, Any],
        site_config: dict[str, Any],
    ) -> dict[str, set[str]]:
        """Build set of valid internal URLs by language.

        Args:
            pages: All page configurations
            collection_items: All collection items
            site_config: Site configuration

        Returns:
            Dict mapping language to set of valid URLs
        """
        languages = site_config.get("languages", ["en"])
        valid_urls: dict[str, set[str]] = {
            lang: {"/"} for lang in languages
        }  # Homepage always valid

        # Add page URLs
        for page_id, page_data in pages.items():
            slug_data = page_data.get("slug")
            if not slug_data:
                continue

            if isinstance(slug_data, dict):
                for lang in languages:
                    if lang in slug_data:
                        slug = slug_data[lang]
                        valid_urls[lang].add(f"/{slug}/")
            elif isinstance(slug_data, str):
                for lang in languages:
                    valid_urls[lang].add(f"/{slug_data}/")

        # Add collection item URLs (flattened to L1 per ADR-005)
        for collection_id, items in collection_items.items():
            for item in items:
                slug_data = item.get("slug")
                if not slug_data:
                    continue

                if isinstance(slug_data, dict):
                    for lang in languages:
                        if lang in slug_data:
                            slug = slug_data[lang]
                            valid_urls[lang].add(f"/{slug}/")
                elif isinstance(slug_data, str):
                    for lang in languages:
                        valid_urls[lang].add(f"/{slug_data}/")

        # Add category URLs (flattened to L1 per ADR-005)
        for page_id, page_data in pages.items():
            categories = page_data.get("categories", [])
            for category in categories:
                if not isinstance(category, dict):
                    continue

                slug_data = category.get("slug")
                if not slug_data:
                    continue

                if isinstance(slug_data, dict):
                    for lang in languages:
                        if lang in slug_data:
                            slug = slug_data[lang]
                            valid_urls[lang].add(f"/{slug}/")
                elif isinstance(slug_data, str):
                    for lang in languages:
                        valid_urls[lang].add(f"/{slug_data}/")

        return valid_urls

    def _is_internal_link(self, href: str) -> bool:
        """Check if href is an internal link.

        Args:
            href: Link to check

        Returns:
            True if internal link, False if external or anchor
        """
        if not href:
            return False

        # External links
        if href.startswith("http://") or href.startswith("https://"):
            return False

        # Anchor links
        if href.startswith("#"):
            return False

        # mailto, tel, etc.
        if ":" in href and not href.startswith("/"):
            return False

        return True


class MegaMenuStructureRule:
    """Validate mega menu structure constraints.

    Per navigation system specification:
    - Max 4 groups per mega menu
    - Max 2 levels of nesting
    - CTA buttons must have valid hrefs

    Rule ID: NAV002
    Severity: WARNING

    Example:
        >>> rule = MegaMenuStructureRule()
        >>> config = {
        ...     "site_config": {
        ...         "navigation": {
        ...             "main": {
        ...                 "en": [
        ...                     {
        ...                         "label": "Products",
        ...                         "mega_menu": {
        ...                             "groups": [
        ...                                 {"title": "Group 1", "items": []},
        ...                                 {"title": "Group 2", "items": []},
        ...                                 {"title": "Group 3", "items": []},
        ...                                 {"title": "Group 4", "items": []},
        ...                                 {"title": "Group 5", "items": []},  # Too many!
        ...                             ]
        ...                         }
        ...                     }
        ...                 ]
        ...             }
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues) >= 1
        True
    """

    rule_id = "NAV002"
    category = CATEGORY_NAVIGATION
    description = "Validate mega menu structure constraints"

    MAX_GROUPS = 4
    MAX_NESTING_LEVELS = 2

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check mega menu structure.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for mega menu violations
        """
        issues: list[Issue] = []

        site_config = config_data.get("site_config", {})
        navigation = site_config.get("navigation", {})

        for menu_name, menu_data in navigation.items():
            if not isinstance(menu_data, dict):
                continue

            # Menu data is multilingual: {lang: [items]}
            for lang, items in menu_data.items():
                if not isinstance(items, list):
                    continue

                for idx, item in enumerate(items):
                    if not isinstance(item, dict):
                        continue

                    mega_menu = item.get("mega_menu")
                    if not isinstance(mega_menu, dict):
                        continue

                    # Check number of groups
                    groups = mega_menu.get("groups", [])
                    if isinstance(groups, list) and len(groups) > self.MAX_GROUPS:
                        severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                        issues.append(
                            Issue(
                                severity=severity,
                                category=self.category,
                                rule_id=self.rule_id,
                                message=f"Mega menu '{item.get('label', 'unnamed')}' has {len(groups)} groups (max {self.MAX_GROUPS}) [{lang}]",
                                affected_file="site_config.yaml",
                                field_path=f"navigation.{menu_name}.{lang}[{idx}].mega_menu.groups",
                                proposed_fix=f"Reduce to {self.MAX_GROUPS} groups or split into multiple menu items",
                            )
                        )

                    # Check CTA buttons have hrefs
                    cta = mega_menu.get("cta")
                    if isinstance(cta, dict):
                        if "href" not in cta or not cta["href"]:
                            severity_cta: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                            issues.append(
                                Issue(
                                    severity=severity_cta,
                                    category=self.category,
                                    rule_id=self.rule_id,
                                    message=f"Mega menu '{item.get('label', 'unnamed')}' CTA button missing href [{lang}]",
                                    affected_file="site_config.yaml",
                                    field_path=f"navigation.{menu_name}.{lang}[{idx}].mega_menu.cta.href",
                                    proposed_fix="Add href to CTA button for navigation",
                                )
                            )

                    # Check nesting depth
                    for group_idx, group in enumerate(groups):
                        if not isinstance(group, dict):
                            continue

                        group_items = group.get("items", [])
                        if not isinstance(group_items, list):
                            continue

                        for item_idx, group_item in enumerate(group_items):
                            if not isinstance(group_item, dict):
                                continue

                            # Check if item has submenu (would be level 3)
                            if "submenu" in group_item or "mega_menu" in group_item:
                                severity_depth: Literal["ERROR", "WARNING", "SUGGESTION"] = (
                                    "WARNING"
                                )
                                issues.append(
                                    Issue(
                                        severity=severity_depth,
                                        category=self.category,
                                        rule_id=self.rule_id,
                                        message=f"Mega menu item has nested submenu (exceeds {self.MAX_NESTING_LEVELS} levels) [{lang}]",
                                        affected_file="site_config.yaml",
                                        field_path=f"navigation.{menu_name}.{lang}[{idx}].mega_menu.groups[{group_idx}].items[{item_idx}]",
                                        proposed_fix=f"Remove nested submenu (max {self.MAX_NESTING_LEVELS} levels allowed)",
                                    )
                                )

        return issues
