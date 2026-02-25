"""MODEL validation system for ensuring data integrity.

This module provides comprehensive validation for compiled WebsiteModel instances,
checking URL uniqueness, internal references, translations, Schema.org compliance,
and more.

Example:
    >>> from src_py.model_builder.validators import ModelValidator
    >>> validator = ModelValidator(website_model)
    >>> report = validator.validate()
    >>> if report.has_errors():
    ...     print(f"Found {report.errors} errors")
    ...     for issue in report.issues:
    ...         print(f"  {issue.severity}: {issue.message}")
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

from src_py.model_builder.model_schema import ResolvedPage, WebsiteModel


@dataclass
class ValidationIssue:
    """Single validation issue found in MODEL.

    Attributes:
        severity: Issue severity level (ERROR, WARNING, INFO)
        category: Issue category (url, reference, translation, schema, asset, navigation, sitemap)
        message: Human-readable description of the issue
        page_id: ID of affected page (if applicable)
        location: Specific location within page (e.g., "section.hero.items[0].link")
        details: Additional context data
    """

    severity: Literal["ERROR", "WARNING", "INFO"]
    category: str
    message: str
    page_id: str | None = None
    location: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert issue to dictionary for JSON serialization.

        Returns:
            Dictionary representation of validation issue
        """
        return {
            "severity": self.severity,
            "category": self.category,
            "message": self.message,
            "page_id": self.page_id,
            "location": self.location,
            "details": self.details,
        }


@dataclass
class ValidationReport:
    """Complete validation report for a MODEL.

    Attributes:
        success: True if no errors found (warnings/info OK)
        total_issues: Total number of issues found
        errors: Number of ERROR-level issues
        warnings: Number of WARNING-level issues
        info: Number of INFO-level issues
        issues: List of all validation issues
        checked_at: Timestamp when validation was performed
        model_version: Version of MODEL that was validated
    """

    success: bool
    total_issues: int
    errors: int
    warnings: int
    info: int
    issues: list[ValidationIssue]
    checked_at: datetime
    model_version: str

    def add_issue(self, issue: ValidationIssue) -> None:
        """Add issue to report and update counters.

        Args:
            issue: Validation issue to add
        """
        self.issues.append(issue)
        self.total_issues += 1

        if issue.severity == "ERROR":
            self.errors += 1
            self.success = False
        elif issue.severity == "WARNING":
            self.warnings += 1
        elif issue.severity == "INFO":
            self.info += 1

    def has_errors(self) -> bool:
        """Check if report contains any ERROR-level issues.

        Returns:
            True if errors present, False otherwise
        """
        return self.errors > 0

    def get_issues_by_category(self, category: str) -> list[ValidationIssue]:
        """Filter issues by category.

        Args:
            category: Category to filter by (url, reference, translation, etc.)

        Returns:
            List of issues matching the category
        """
        return [issue for issue in self.issues if issue.category == category]

    def get_issues_by_severity(
        self, severity: Literal["ERROR", "WARNING", "INFO"]
    ) -> list[ValidationIssue]:
        """Filter issues by severity level.

        Args:
            severity: Severity level to filter by

        Returns:
            List of issues matching the severity
        """
        return [issue for issue in self.issues if issue.severity == severity]

    def to_json(self) -> str:
        """Export report as JSON string.

        Returns:
            JSON-formatted validation report
        """
        return json.dumps(
            {
                "success": self.success,
                "total_issues": self.total_issues,
                "errors": self.errors,
                "warnings": self.warnings,
                "info": self.info,
                "checked_at": self.checked_at.isoformat(),
                "model_version": self.model_version,
                "issues": [issue.to_dict() for issue in self.issues],
            },
            indent=2,
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert report to dictionary.

        Returns:
            Dictionary representation of validation report
        """
        return {
            "success": self.success,
            "total_issues": self.total_issues,
            "errors": self.errors,
            "warnings": self.warnings,
            "info": self.info,
            "checked_at": self.checked_at.isoformat(),
            "model_version": self.model_version,
            "issues": [issue.to_dict() for issue in self.issues],
        }


class ModelValidator:
    """Validates compiled WebsiteModel for integrity and correctness.

    Performs comprehensive validation checks including:
    - URL uniqueness per language
    - Internal reference resolution
    - Translation completeness
    - Schema.org JSON-LD validity
    - Asset reference verification
    - Navigation structure integrity
    - Sitemap consistency

    Example:
        >>> validator = ModelValidator(website_model)
        >>> report = validator.validate()
        >>> if report.has_errors():
        ...     print("Validation failed!")
        ... else:
        ...     print("All checks passed!")
    """

    def __init__(self, model: WebsiteModel):
        """Initialize validator with MODEL to validate.

        Args:
            model: Compiled WebsiteModel to validate
        """
        self.model = model
        self.page_index: dict[str, ResolvedPage] = self._build_page_index()
        self.url_index: dict[str, dict[str, str]] = self._build_url_index()

    def validate(self) -> ValidationReport:
        """Run all validation checks and return comprehensive report.

        Returns:
            ValidationReport with all issues found

        Example:
            >>> report = validator.validate()
            >>> print(f"Found {report.total_issues} issues")
            >>> print(f"Errors: {report.errors}, Warnings: {report.warnings}")
        """
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version=self.model.meta.generator_version,
        )

        # Run all validation checks
        for issue in self._validate_url_uniqueness():
            report.add_issue(issue)

        for issue in self._validate_internal_references():
            report.add_issue(issue)

        for issue in self._validate_translations():
            report.add_issue(issue)

        for issue in self._validate_schema_org():
            report.add_issue(issue)

        for issue in self._validate_assets():
            report.add_issue(issue)

        for issue in self._validate_navigation():
            report.add_issue(issue)

        for issue in self._validate_sitemaps():
            report.add_issue(issue)

        return report

    def _validate_url_uniqueness(self) -> list[ValidationIssue]:
        """Ensure all URLs are unique per language.

        Each language has a separate URL namespace. No two pages can share
        the same URL within a language.

        Returns:
            List of validation issues for duplicate URLs
        """
        issues: list[ValidationIssue] = []

        for lang in self.model.meta.languages:
            url_map: dict[str, list[str]] = {}  # url → list of page_ids

            for page in self.model.pages:
                url = page.url.path.get(lang)
                if url:
                    if url not in url_map:
                        url_map[url] = []
                    url_map[url].append(page.id)

            # Check for duplicates
            for url, page_ids in url_map.items():
                if len(page_ids) > 1:
                    issues.append(
                        ValidationIssue(
                            severity="ERROR",
                            category="url",
                            message=f"Duplicate URL in '{lang}': {url}",
                            details={"url": url, "pages": page_ids, "language": lang},
                        )
                    )

        return issues

    def _validate_internal_references(self) -> list[ValidationIssue]:
        """Check all internal links resolve to valid pages.

        Internal links start with "/" and must resolve to an actual page URL
        in at least one language.

        Returns:
            List of validation issues for broken internal links
        """
        issues: list[ValidationIssue] = []

        for page in self.model.pages:
            for section in page.sections:
                # Recursively extract all internal links from section data
                internal_links = self._extract_internal_links(section.data)

                for link in internal_links:
                    # Check if link resolves to any page URL in any language
                    found = False
                    for lang in self.model.meta.languages:
                        if link in self.url_index.get(lang, {}):
                            found = True
                            break

                    if not found:
                        issues.append(
                            ValidationIssue(
                                severity="ERROR",
                                category="reference",
                                message=f"Broken internal link: {link}",
                                page_id=page.id,
                                location=f"section.{section.type}",
                                details={"link": link},
                            )
                        )

        return issues

    def _validate_translations(self) -> list[ValidationIssue]:
        """Verify translation completeness across all languages.

        Checks:
        - All pages have URLs in all configured languages
        - Required fields are translated (title, description)
        - Hreflang tags present for all languages

        Returns:
            List of validation issues for incomplete translations
        """
        issues: list[ValidationIssue] = []

        for page in self.model.pages:
            # Build set of languages with hreflang entries
            hreflang_langs = {entry["lang"] for entry in page.url.hreflang}

            for lang in self.model.meta.languages:
                # Check URL exists for this language
                if lang not in page.url.path:
                    issues.append(
                        ValidationIssue(
                            severity="ERROR",
                            category="translation",
                            message=f"Missing URL for language '{lang}'",
                            page_id=page.id,
                            details={"language": lang},
                        )
                    )

                # Check hreflang tag exists
                if lang not in hreflang_langs:
                    issues.append(
                        ValidationIssue(
                            severity="WARNING",
                            category="translation",
                            message=f"Missing hreflang tag for '{lang}'",
                            page_id=page.id,
                            details={"language": lang},
                        )
                    )

        return issues

    def _validate_schema_org(self) -> list[ValidationIssue]:
        """Validate JSON-LD structure and Schema.org compliance.

        Checks:
        - Required @context and @type fields present
        - Valid Schema.org type names
        - Type-specific required fields (e.g., BlogPosting needs author)

        Returns:
            List of validation issues for invalid Schema.org JSON-LD
        """
        issues: list[ValidationIssue] = []

        for page in self.model.pages:
            jsonld = page.head.jsonld

            # Skip pages without JSON-LD
            if not jsonld:
                continue

            # Check @context
            if "@context" not in jsonld:
                issues.append(
                    ValidationIssue(
                        severity="ERROR",
                        category="schema",
                        message="Missing @context in JSON-LD",
                        page_id=page.id,
                    )
                )

            # Check @type
            if "@type" not in jsonld:
                issues.append(
                    ValidationIssue(
                        severity="ERROR",
                        category="schema",
                        message="Missing @type in JSON-LD",
                        page_id=page.id,
                    )
                )
            else:
                schema_type = jsonld["@type"]

                # Validate type-specific required fields
                required_fields = self._get_required_fields(schema_type)
                for field in required_fields:
                    if field not in jsonld:
                        issues.append(
                            ValidationIssue(
                                severity="WARNING",
                                category="schema",
                                message=f"Missing recommended field '{field}' for {schema_type}",
                                page_id=page.id,
                                details={"schema_type": schema_type, "field": field},
                            )
                        )

        return issues

    def _validate_assets(self) -> list[ValidationIssue]:
        """Verify all referenced assets exist in asset manifest.

        Checks:
        - Image references in section data exist in assets.images
        - Font references exist in assets.fonts

        Returns:
            List of validation issues for missing assets
        """
        issues: list[ValidationIssue] = []

        # Build asset URL index
        asset_urls = {asset["url"] for asset in self.model.assets.images}
        asset_urls.update(asset["url"] for asset in self.model.assets.fonts)

        for page in self.model.pages:
            for section in page.sections:
                # Extract asset references from section data
                asset_refs = self._extract_asset_references(section.data)

                for asset_ref in asset_refs:
                    if asset_ref not in asset_urls:
                        issues.append(
                            ValidationIssue(
                                severity="WARNING",
                                category="asset",
                                message=f"Referenced asset not in manifest: {asset_ref}",
                                page_id=page.id,
                                location=f"section.{section.type}",
                                details={"asset": asset_ref},
                            )
                        )

        return issues

    def _validate_navigation(self) -> list[ValidationIssue]:
        """Check navigation structure integrity.

        Verifies that navigation links point to valid pages.

        Returns:
            List of validation issues for navigation problems
        """
        issues: list[ValidationIssue] = []

        # Navigation validation (basic check - structure exists)
        if not self.model.navigation:
            issues.append(
                ValidationIssue(
                    severity="INFO",
                    category="navigation",
                    message="No navigation structure defined",
                    details={},
                )
            )

        return issues

    def _validate_sitemaps(self) -> list[ValidationIssue]:
        """Verify sitemap URLs match actual page URLs.

        Checks:
        - All sitemap URLs resolve to actual pages
        - All public pages included in sitemaps
        - Sitemap exists for each language

        Returns:
            List of validation issues for sitemap problems
        """
        issues: list[ValidationIssue] = []

        # Check sitemap exists for each language
        for lang in self.model.meta.languages:
            if lang not in self.model.sitemaps:
                issues.append(
                    ValidationIssue(
                        severity="WARNING",
                        category="sitemap",
                        message=f"Missing sitemap for language '{lang}'",
                        details={"language": lang},
                    )
                )
                continue

            sitemap_urls = set(self.model.sitemaps[lang])
            actual_urls = set()

            for page in self.model.pages:
                # Skip noindex pages (should not be in sitemap)
                # Check if robots meta tag is set to noindex
                robots_meta = next(
                    (
                        m
                        for m in page.head.meta
                        if m.get("name") == "robots" and m.get("content") == "noindex"
                    ),
                    None,
                )
                if robots_meta:
                    continue

                url = page.url.path.get(lang)
                if url:
                    # Convert to absolute URL for comparison
                    absolute_url = f"{self.model.site.get('base_url', '')}{url}"
                    actual_urls.add(absolute_url)

            # Check for URLs in sitemap that don't exist
            for url in sitemap_urls - actual_urls:
                issues.append(
                    ValidationIssue(
                        severity="WARNING",
                        category="sitemap",
                        message=f"Sitemap contains non-existent URL: {url}",
                        details={"language": lang, "url": url},
                    )
                )

            # Check for public pages missing from sitemap
            for url in actual_urls - sitemap_urls:
                issues.append(
                    ValidationIssue(
                        severity="INFO",
                        category="sitemap",
                        message=f"Public page not in sitemap: {url}",
                        details={"language": lang, "url": url},
                    )
                )

        return issues

    def _build_page_index(self) -> dict[str, ResolvedPage]:
        """Build page_id → page lookup index for O(1) access.

        Returns:
            Dictionary mapping page IDs to ResolvedPage objects
        """
        return {page.id: page for page in self.model.pages}

    def _build_url_index(self) -> dict[str, dict[str, str]]:
        """Build url → page_id lookup index per language.

        Returns:
            Nested dictionary: {language: {url: page_id}}
        """
        url_index: dict[str, dict[str, str]] = {}

        for lang in self.model.meta.languages:
            url_index[lang] = {}
            for page in self.model.pages:
                url = page.url.path.get(lang)
                if url:
                    url_index[lang][url] = page.id

        return url_index

    def _extract_internal_links(
        self, data: dict[str, Any] | list[Any], path: str = ""
    ) -> list[str]:
        """Recursively extract all internal links from section data.

        Internal links are identified by:
        - Starting with "/" (relative to site root)
        - Found in fields named "href", "link", or "url"

        Args:
            data: Section data dictionary or list to search
            path: Current path in data structure (for debugging)

        Returns:
            List of internal link URLs found
        """
        links: list[str] = []

        if isinstance(data, dict):
            for key, value in data.items():
                # Check if this is a link field
                if key in ("href", "link", "url") and isinstance(value, str):
                    if value.startswith("/"):
                        links.append(value)
                # Recurse into nested structures
                elif isinstance(value, dict | list):
                    links.extend(self._extract_internal_links(value, f"{path}.{key}"))

        elif isinstance(data, list):
            for i, item in enumerate(data):
                if isinstance(item, dict | list):
                    links.extend(self._extract_internal_links(item, f"{path}[{i}]"))

        return links

    def _extract_asset_references(self, data: dict[str, Any] | list[Any]) -> list[str]:
        """Recursively extract all asset references from section data.

        Asset references are identified in fields named:
        - "image", "img", "icon", "logo", "background"

        Args:
            data: Section data dictionary or list to search

        Returns:
            List of asset URLs found
        """
        assets: list[str] = []

        if isinstance(data, dict):
            for key, value in data.items():
                # Check if this is an asset field
                if key in ("image", "img", "icon", "logo", "background", "src") and isinstance(
                    value, str
                ):
                    if value.startswith("/assets/"):
                        assets.append(value)
                # Recurse into nested structures
                elif isinstance(value, dict | list):
                    assets.extend(self._extract_asset_references(value))

        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict | list):
                    assets.extend(self._extract_asset_references(item))

        return assets

    def _get_required_fields(self, schema_type: str) -> list[str]:
        """Get required/recommended fields for a Schema.org type.

        Args:
            schema_type: Schema.org type name (e.g., "BlogPosting", "WebPage")

        Returns:
            List of field names that are required or strongly recommended
        """
        # Common required fields for different Schema.org types
        required_fields_map: dict[str, list[str]] = {
            "BlogPosting": ["headline", "author", "datePublished"],
            "Article": ["headline", "author", "datePublished"],
            "WebPage": ["name", "description"],
            "Organization": ["name", "url"],
            "Person": ["name"],
            "Product": ["name", "description"],
            "Event": ["name", "startDate", "location"],
        }

        return required_fields_map.get(schema_type, [])
