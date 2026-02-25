"""Translation validation rules.

Detects:
- Missing translations for required fields
- Inconsistent translation structure across languages
"""

from typing import Any, Literal

from .base import CATEGORY_TRANSLATIONS, Issue


class MissingTranslationRule:
    """Detect missing translations for required multilingual fields.

    UNIVERSAL: Works for all page types and collections.

    Required multilingual fields:
    - title (all pages)
    - description (all pages)
    - Navigation labels
    - Section content
    - CTA buttons

    Rule ID: TRANS001
    Severity: ERROR

    Example:
        >>> rule = MissingTranslationRule()
        >>> config = {
        ...     "site_config": {
        ...         "languages": ["en", "hr"]
        ...     },
        ...     "pages": {
        ...         "home": {
        ...             "title": {"en": "Home", "hr": "Naslovnica"},
        ...             "description": {"en": "Welcome"}  # Missing Croatian!
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> "description" in issues[0].field_path
        True
    """

    rule_id = "TRANS001"
    category = CATEGORY_TRANSLATIONS
    description = "Detect missing translations for required fields"

    # Fields that must be translated in all languages
    REQUIRED_MULTILINGUAL_FIELDS = [
        "title",
        "description",
        "meta_title",
        "meta_description",
        "label",
        "text",
        "heading",
        "subheading",
    ]

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for missing translations.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for missing translations
        """
        issues: list[Issue] = []

        # Get configured languages
        site_config = config_data.get("site_config", {})
        languages = site_config.get("languages", ["en"])

        # Check all pages
        pages = config_data.get("pages", {})
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            page_issues = self._check_translations_in_data(
                page_data, page_file, languages, prefix=""
            )
            issues.extend(page_issues)

        # Check collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                item_issues = self._check_translations_in_data(
                    item, item_file, languages, prefix=""
                )
                issues.extend(item_issues)

        return issues

    def _check_translations_in_data(
        self, data: Any, file_path: str, languages: list[str], prefix: str
    ) -> list[Issue]:
        """Recursively check for missing translations.

        Args:
            data: Data to check
            file_path: File path for error reporting
            languages: List of configured languages
            prefix: Current field path prefix

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        if isinstance(data, dict):
            for key, value in data.items():
                new_prefix = f"{prefix}.{key}" if prefix else key

                # Check if this is a multilingual field
                if key in self.REQUIRED_MULTILINGUAL_FIELDS and isinstance(value, dict):
                    # This should be a language dict {en: ..., hr: ...}
                    missing_langs = [lang for lang in languages if lang not in value]

                    for missing_lang in missing_langs:
                        severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                        issues.append(
                            Issue(
                                severity=severity,
                                category=self.category,
                                rule_id=self.rule_id,
                                message=f"Missing translation for '{key}' in language '{missing_lang}'",
                                affected_file=file_path,
                                field_path=f"{new_prefix}.{missing_lang}",
                                proposed_fix=f"Add translation: {new_prefix}.{missing_lang}: 'Translation text here'",
                            )
                        )

                # Recurse into nested structures
                if isinstance(value, dict | list):
                    issues.extend(
                        self._check_translations_in_data(value, file_path, languages, new_prefix)
                    )

        elif isinstance(data, list):
            for idx, item in enumerate(data):
                new_prefix = f"{prefix}[{idx}]"
                issues.extend(
                    self._check_translations_in_data(item, file_path, languages, new_prefix)
                )

        return issues


class InconsistentTranslationStructureRule:
    """Detect mismatched translation structures across languages.

    Example issues:
    - English version has 3 CTA buttons, Croatian has 2
    - English has a list of 5 items, Croatian has 3
    - Array lengths don't match between translations

    Rule ID: TRANS002
    Severity: WARNING

    Example:
        >>> rule = InconsistentTranslationStructureRule()
        >>> config = {
        ...     "site_config": {
        ...         "languages": ["en", "hr"]
        ...     },
        ...     "pages": {
        ...         "home": {
        ...             "sections": [
        ...                 {
        ...                     "items": {
        ...                         "en": [
        ...                             {"title": "Item 1"},
        ...                             {"title": "Item 2"},
        ...                             {"title": "Item 3"}
        ...                         ],
        ...                         "hr": [
        ...                             {"title": "Stavka 1"},
        ...                             {"title": "Stavka 2"}  # Missing 3rd item!
        ...                         ]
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

    rule_id = "TRANS002"
    category = CATEGORY_TRANSLATIONS
    description = "Detect inconsistent translation structures"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for inconsistent translation structures.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for structural inconsistencies
        """
        issues: list[Issue] = []

        # Get configured languages
        site_config = config_data.get("site_config", {})
        languages = site_config.get("languages", ["en"])

        # Check all pages
        pages = config_data.get("pages", {})
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            page_issues = self._check_structure_in_data(page_data, page_file, languages, prefix="")
            issues.extend(page_issues)

        # Check collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                item_issues = self._check_structure_in_data(item, item_file, languages, prefix="")
                issues.extend(item_issues)

        return issues

    def _check_structure_in_data(
        self, data: Any, file_path: str, languages: list[str], prefix: str
    ) -> list[Issue]:
        """Recursively check for structural inconsistencies.

        Args:
            data: Data to check
            file_path: File path for error reporting
            languages: List of configured languages
            prefix: Current field path prefix

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        if isinstance(data, dict):
            # Check if this looks like a language dict
            if self._is_language_dict(data, languages):
                # Check consistency across languages
                structure_issues = self._check_language_dict_consistency(
                    data, file_path, languages, prefix
                )
                issues.extend(structure_issues)
            else:
                # Recurse into nested structures
                for key, value in data.items():
                    new_prefix = f"{prefix}.{key}" if prefix else key
                    if isinstance(value, dict | list):
                        issues.extend(
                            self._check_structure_in_data(value, file_path, languages, new_prefix)
                        )

        elif isinstance(data, list):
            for idx, item in enumerate(data):
                new_prefix = f"{prefix}[{idx}]"
                if isinstance(item, dict | list):
                    issues.extend(
                        self._check_structure_in_data(item, file_path, languages, new_prefix)
                    )

        return issues

    def _is_language_dict(self, data: dict[str, Any], languages: list[str]) -> bool:
        """Check if dict is a language translation dict.

        A dict is a language dict if:
        - All keys are language codes
        - At least 2 languages present

        Args:
            data: Dict to check
            languages: List of configured languages

        Returns:
            True if language dict, False otherwise
        """
        if not data or len(data) < 2:
            return False

        # Check if all keys are language codes
        return all(key in languages for key in data.keys())

    def _check_language_dict_consistency(
        self, lang_dict: dict[str, Any], file_path: str, languages: list[str], prefix: str
    ) -> list[Issue]:
        """Check consistency across language variants.

        Args:
            lang_dict: Dictionary with language variants
            file_path: File path for error reporting
            languages: List of configured languages
            prefix: Current field path prefix

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        # Get all language values
        lang_values = {lang: lang_dict.get(lang) for lang in languages if lang in lang_dict}

        if len(lang_values) < 2:
            return issues  # Need at least 2 languages to compare

        # Check if all values are lists
        list_values = {lang: val for lang, val in lang_values.items() if isinstance(val, list)}

        if len(list_values) >= 2:
            # Check array lengths
            lengths = {lang: len(val) for lang, val in list_values.items()}
            unique_lengths = set(lengths.values())

            if len(unique_lengths) > 1:
                # Inconsistent array lengths
                length_info = ", ".join(f"{lang}: {length}" for lang, length in lengths.items())
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Inconsistent array lengths across translations at '{prefix}' ({length_info})",
                        affected_file=file_path,
                        field_path=prefix,
                        proposed_fix="Ensure all language variants have same number of items in arrays",
                    )
                )

        # Check if values are nested dicts - compare structure
        dict_values = {lang: val for lang, val in lang_values.items() if isinstance(val, dict)}

        if len(dict_values) >= 2:
            # Compare keys across language variants
            key_sets = {lang: set(val.keys()) for lang, val in dict_values.items()}
            all_keys = set.union(*key_sets.values())

            # Check if all languages have all keys
            for lang, keys in key_sets.items():
                missing_keys = all_keys - keys
                if missing_keys:
                    severity_val: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity_val,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Translation '{lang}' missing keys at '{prefix}': {', '.join(sorted(missing_keys))}",
                            affected_file=file_path,
                            field_path=f"{prefix}.{lang}",
                            proposed_fix=f"Add missing keys to {lang} translation: {', '.join(sorted(missing_keys))}",
                        )
                    )

        return issues
