"""
Structured Data Validator Module

Validates JSON-LD structured data on all pages with three strictness levels:
- Level 1 (Lenient): Basic validation - @type exists, @id present
- Level 2 (Standard): All required properties, cross-references valid
- Level 3 (Strict): Full Schema.org compliance, all recommended properties

Validates:
- Valid JSON syntax
- Required Schema.org types present
- No broken URLs or double slashes
- Correct language in inLanguage field
- Every page has structured data
- Schema.org type requirements based on strictness level
"""
import json
import logging
import os
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from .validation_logger import ValidationResult

# Import schema registry for strictness-based validation
try:
    from src_py.schema_registry import (
        SchemaValidator,
        StrictnessLevel,
    )

    SCHEMA_REGISTRY_AVAILABLE = True
except ImportError:
    SCHEMA_REGISTRY_AVAILABLE = False


class JsonLdParser(HTMLParser):
    """Parser to extract JSON-LD structured data from HTML."""

    def __init__(self):
        super().__init__()
        self.json_ld_blocks: list[str] = []
        self.in_json_ld = False
        self.current_content = ""
        self.page_lang: str | None = None

    def handle_starttag(self, tag: str, attrs: list):
        attrs_dict = dict(attrs)

        if tag == "html" and "lang" in attrs_dict:
            self.page_lang = attrs_dict["lang"]

        if tag == "script":
            script_type = attrs_dict.get("type", "")
            if script_type == "application/ld+json":
                self.in_json_ld = True
                self.current_content = ""

    def handle_endtag(self, tag: str):
        if tag == "script" and self.in_json_ld:
            self.in_json_ld = False
            if self.current_content.strip():
                self.json_ld_blocks.append(self.current_content.strip())
            self.current_content = ""

    def handle_data(self, data: str):
        if self.in_json_ld:
            self.current_content += data


class StructuredDataValidator:
    """Validates JSON-LD structured data on generated pages."""

    def __init__(
        self,
        output_dir: str,
        site_domain: str,
        languages: list[str],
        default_language: str,
        logger: logging.Logger,
        strictness_level: int = 2,
    ):
        """
        Initialize the structured data validator.

        Args:
            output_dir: Path to the generated website output
            site_domain: Site domain from config
            languages: List of language codes
            default_language: Default language code
            logger: Logger instance
            strictness_level: Validation strictness (1=lenient, 2=standard, 3=strict)
        """
        self.output_dir = output_dir
        self.site_domain = site_domain.rstrip("/")
        self.languages = languages
        self.default_language = default_language
        self.logger = logger
        self.strictness_level = strictness_level

        # Initialize schema validator if available
        self.schema_validator = None
        if SCHEMA_REGISTRY_AVAILABLE:
            self.schema_validator = SchemaValidator(
                strictness=StrictnessLevel(strictness_level), logger=logger
            )

        # Required Schema.org types that should be present on certain pages
        self.required_types = {
            "home": ["Organization", "WebSite", "WebPage"],
            "blog_post": ["WebPage", "BlogPosting", "BreadcrumbList"],
            "category": ["WebPage", "CollectionPage", "BreadcrumbList"],
            "page": ["WebPage", "BreadcrumbList"],
            "blog_listing": ["WebPage"],
            "archive": ["WebPage", "CollectionPage"],
        }

        # Types that MUST have @id when present
        self.types_requiring_id = {
            "Organization",
            "WebSite",
            "WebPage",
            "BreadcrumbList",
        }

    def validate_all(self) -> ValidationResult:
        """
        Run all structured data validations.

        Returns:
            ValidationResult with all issues found.
        """
        result = ValidationResult()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("  STRUCTURED DATA VALIDATION")
        self.logger.info("=" * 60)

        if not os.path.exists(self.output_dir):
            result.add_error("JSONLD", f"Output directory not found: {self.output_dir}")
            return result

        html_files = list(Path(self.output_dir).rglob("*.html"))

        if not html_files:
            result.add_error("JSONLD", "No HTML files found in output directory")
            return result

        self.logger.info(f"\n--- Validating Structured Data on {len(html_files)} Pages ---")

        pages_with_jsonld = 0
        pages_without_jsonld = 0

        for html_file in html_files:
            rel_path = html_file.relative_to(self.output_dir)
            url_path = "/" + str(rel_path.parent).replace("\\", "/")
            if url_path == "/.":
                url_path = "/"
            else:
                url_path = url_path.rstrip("/") + "/"

            page_result, has_jsonld = self._validate_page_structured_data(html_file, url_path)
            result.merge(page_result)

            if has_jsonld:
                pages_with_jsonld += 1
            else:
                pages_without_jsonld += 1

        self.logger.info(f"\n  Pages with JSON-LD: {pages_with_jsonld}")
        if pages_without_jsonld > 0:
            self.logger.warning(f"  Pages WITHOUT JSON-LD: {pages_without_jsonld}")

        return result

    def _validate_page_structured_data(self, file_path: Path, url_path: str) -> tuple:
        """
        Validate structured data on a single page.

        Returns:
            Tuple of (ValidationResult, has_jsonld: bool)
        """
        result = ValidationResult()

        try:
            with open(file_path, encoding="utf-8") as f:
                html_content = f.read()
        except Exception as e:
            result.add_error("JSONLD", f"Cannot read {file_path}: {e}")
            return result, False

        parser = JsonLdParser()
        try:
            parser.feed(html_content)
        except Exception as e:
            result.add_error("JSONLD", f"Cannot parse HTML in {file_path}: {e}")
            return result, False

        page_lang = parser.page_lang or self.default_language

        if not parser.json_ld_blocks:
            result.add_error(
                "JSONLD",
                f"Page {url_path} ({page_lang}): No JSON-LD structured data found",
                str(file_path),
                suggestion="Add Schema.org JSON-LD to this page",
            )
            return result, False

        # Validate each JSON-LD block
        all_types_found: set[str] = set()

        # Pre-collect all @ids from ALL blocks on the page before validation
        # This ensures cross-block references (WebPage -> BreadcrumbList) work
        if self.schema_validator:
            for block in parser.json_ld_blocks:
                try:
                    data = json.loads(block)
                    self._pre_collect_ids(data)
                except json.JSONDecodeError:
                    pass

        for i, block in enumerate(parser.json_ld_blocks):
            block_result, types = self._validate_json_ld_block(
                block, url_path, page_lang, file_path, i + 1
            )
            result.merge(block_result)
            all_types_found.update(types)

        # Verify expected types are present (based on page type)
        page_type = self._detect_page_type(url_path)
        expected_types = self.required_types.get(page_type, ["WebPage"])

        for expected in expected_types:
            if expected not in all_types_found:
                # Don't error for optional types, just warn
                result.add_warning(
                    "JSONLD",
                    f"Page {url_path} ({page_lang}): Expected '{expected}' type not found",
                    str(file_path),
                )

        return result, True

    def _pre_collect_ids(self, data: Any) -> None:
        """Pre-collect all @ids from JSON-LD data to enable cross-block reference validation."""
        if isinstance(data, dict):
            if "@id" in data and "@type" in data:
                # Register this @id with the schema validator
                self.schema_validator.collected_ids[data["@id"]] = data.get("@type", "Unknown")
            # Recurse into nested objects
            for value in data.values():
                self._pre_collect_ids(value)
        elif isinstance(data, list):
            for item in data:
                self._pre_collect_ids(item)

    def _validate_json_ld_block(
        self, json_str: str, url_path: str, page_lang: str, file_path: Path, block_num: int
    ) -> tuple:
        """
        Validate a single JSON-LD block.

        Returns:
            Tuple of (ValidationResult, set of @types found)
        """
        result = ValidationResult()
        types_found: set[str] = set()

        # 1. Validate JSON syntax
        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            result.add_error(
                "JSONLD",
                f"Page {url_path}: Invalid JSON in block #{block_num}: {e}",
                str(file_path),
            )
            return result, types_found

        # Handle JSON-LD arrays (multiple objects in one script tag)
        if isinstance(data, list):
            for i, item in enumerate(data):
                item_result, item_types = self._validate_single_json_ld_object(
                    item, url_path, page_lang, file_path, f"{block_num}.{i+1}"
                )
                result.merge(item_result)
                types_found.update(item_types)
            return result, types_found

        # Single object
        return self._validate_single_json_ld_object(
            data, url_path, page_lang, file_path, str(block_num)
        )

    def _validate_single_json_ld_object(
        self, data: dict, url_path: str, page_lang: str, file_path: Path, block_id: str
    ) -> tuple:
        """
        Validate a single JSON-LD object (not an array).

        Returns:
            Tuple of (ValidationResult, set of @types found)
        """
        result = ValidationResult()
        types_found: set[str] = set()

        if not isinstance(data, dict):
            result.add_error(
                "JSONLD",
                f"Page {url_path}: JSON-LD block #{block_id} is not an object",
                str(file_path),
            )
            return result, types_found

        # 2. Validate @context
        if "@context" not in data:
            result.add_error(
                "JSONLD", f"Page {url_path}: Missing @context in block #{block_id}", str(file_path)
            )
        elif data["@context"] != "https://schema.org":
            result.add_warning(
                "JSONLD",
                f"Page {url_path}: Non-standard @context in block #{block_id}: {data['@context']}",
                str(file_path),
            )
        else:
            result.add_pass()

        # 3. Validate @type
        if "@type" not in data:
            result.add_error(
                "JSONLD", f"Page {url_path}: Missing @type in block #{block_id}", str(file_path)
            )
        else:
            schema_type = data["@type"]
            if isinstance(schema_type, list):
                types_found.update(schema_type)
                primary_type = schema_type[0] if schema_type else None
            else:
                types_found.add(schema_type)
                primary_type = schema_type
            result.add_pass()

            # 3b. Validate @id for types that require it
            if primary_type and primary_type in self.types_requiring_id:
                if "@id" not in data:
                    result.add_error(
                        "JSONLD_ID",
                        f"Page {url_path}: {primary_type} must have @id for entity linking in block #{block_id}",
                        str(file_path),
                        suggestion=f"Add @id like: {self.site_domain}/#organization",
                    )
                else:
                    # Validate @id format
                    entity_id = data["@id"]
                    if not entity_id.startswith(("http://", "https://", "#")):
                        result.add_warning(
                            "JSONLD_ID",
                            f"Page {url_path}: @id '{entity_id}' should be a URL or fragment in block #{block_id}",
                            str(file_path),
                        )
                    else:
                        result.add_pass()

        # 4. Use schema registry for strictness-based validation (if available)
        if self.schema_validator and SCHEMA_REGISTRY_AVAILABLE:
            page_url = f"{self.site_domain}{url_path}"
            schema_result = self.schema_validator.validate(
                data, path=f"block#{block_id}", page_url=page_url, language=page_lang
            )

            # Convert schema validation issues to our result format
            for issue in schema_result.get_errors_for_level(self.strictness_level):
                result.add_error(
                    "JSONLD_SCHEMA",
                    f"Page {url_path}: {issue.message} (at {issue.path})",
                    str(file_path),
                    suggestion=f"Schema type: {issue.schema_type}" if issue.schema_type else None,
                )

            for issue in schema_result.get_warnings_for_level(self.strictness_level):
                result.add_warning(
                    "JSONLD_SCHEMA",
                    f"Page {url_path}: {issue.message} (at {issue.path})",
                    str(file_path),
                )

            # Update types found from schema validation
            types_found.update(schema_result.types_found)

        # 5. Recursively check all URLs in the data
        url_issues = self._check_urls_in_data(data, url_path, file_path)
        result.merge(url_issues)

        # 6. Validate inLanguage if present (basic check, schema validator does deeper check)
        if "inLanguage" in data and not self.schema_validator:
            in_lang = data["inLanguage"]
            if in_lang != page_lang:
                result.add_warning(
                    "JSONLD",
                    f"Page {url_path}: inLanguage '{in_lang}' doesn't match page lang '{page_lang}'",
                    str(file_path),
                )
            else:
                result.add_pass()

        return result, types_found

    def _check_urls_in_data(
        self, data: Any, url_path: str, file_path: Path, path: str = ""
    ) -> ValidationResult:
        """Recursively check all URLs in JSON-LD data for issues."""
        result = ValidationResult()

        if isinstance(data, dict):
            for key, value in data.items():
                current_path = f"{path}.{key}" if path else key

                # Check if value is a URL
                if isinstance(value, str) and (
                    value.startswith("http://")
                    or value.startswith("https://")
                    or (
                        key in ["url", "@id", "item", "image", "logo", "sameAs"]
                        and value.startswith("/")
                    )
                ):
                    url_result = self._validate_url(value, url_path, file_path, current_path)
                    result.merge(url_result)
                else:
                    # Recurse
                    result.merge(self._check_urls_in_data(value, url_path, file_path, current_path))

        elif isinstance(data, list):
            for i, item in enumerate(data):
                result.merge(self._check_urls_in_data(item, url_path, file_path, f"{path}[{i}]"))

        return result

    def _validate_url(
        self, url: str, page_url_path: str, file_path: Path, json_path: str
    ) -> ValidationResult:
        """Validate a single URL for common issues."""
        result = ValidationResult()

        # Check for double slashes (not in protocol)
        url_without_protocol = url.replace("https://", "").replace("http://", "")
        if "//" in url_without_protocol:
            result.add_error(
                "JSONLD_URL",
                f"Page {page_url_path}: Double slash in URL at {json_path}",
                str(file_path),
                suggestion=f"Fix URL: {url}",
            )
        else:
            result.add_pass()

        # Check URL is not empty
        if not url or url == "/" or url == self.site_domain:
            # These are acceptable
            result.add_pass()
        elif url.startswith(self.site_domain):
            # Full URL - validate it looks reasonable
            path_part = url.replace(self.site_domain, "")
            if not path_part.startswith("/"):
                result.add_warning(
                    "JSONLD_URL",
                    f"Page {page_url_path}: URL path doesn't start with / at {json_path}",
                    str(file_path),
                    suggestion=f"URL: {url}",
                )

        return result

    def _detect_page_type(self, url_path: str) -> str:
        """Detect the type of page based on URL path."""
        if url_path == "/" or url_path.rstrip("/") in ["", "/hr", "/en"]:
            return "home"

        parts = url_path.strip("/").split("/")

        # Remove language prefix if present
        if parts and parts[0] in self.languages:
            parts = parts[1:]

        if not parts:
            return "home"

        # Check for blog patterns
        if "blog" in parts:
            if len(parts) >= 3:
                return "blog_post"  # /blog/category/slug/ or /lang/blog/category/slug/
            elif len(parts) == 2:
                return "category"  # /blog/category/
            else:
                return "blog_listing"

        # Check for author, tags pages
        if parts[0] in ["author", "autor", "tags", "oznake"]:
            return "archive"

        return "page"


class StructuredDataIntegrityValidator:
    """
    Additional integrity checks for structured data consistency
    across language versions.
    """

    def __init__(self, output_dir: str, languages: list[str], logger: logging.Logger):
        self.output_dir = output_dir
        self.languages = languages
        self.logger = logger

    def validate_cross_language_consistency(self) -> ValidationResult:
        """
        Validate that structured data is consistent across language versions.
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Cross-Language Structured Data Consistency ---")

        # Group pages by their base path (without language prefix)
        page_groups: dict[str, dict[str, list[dict]]] = {}  # base_path -> {lang: [json_ld_data]}

        html_files = list(Path(self.output_dir).rglob("*.html"))

        for html_file in html_files:
            try:
                with open(html_file, encoding="utf-8") as f:
                    content = f.read()

                parser = JsonLdParser()
                parser.feed(content)

                # Get page info
                rel_path = html_file.relative_to(self.output_dir)
                url_path = "/" + str(rel_path.parent).replace("\\", "/")
                if url_path == "/.":
                    url_path = "/"
                else:
                    url_path = url_path.rstrip("/") + "/"

                page_lang = parser.page_lang or self.languages[0]
                base_path = self._get_base_path(url_path, page_lang)

                # Parse JSON-LD
                json_data = []
                for block in parser.json_ld_blocks:
                    try:
                        json_data.append(json.loads(block))
                    except Exception:
                        pass

                if base_path not in page_groups:
                    page_groups[base_path] = {}
                page_groups[base_path][page_lang] = json_data

            except Exception:
                pass

        # Compare structured data across languages
        for base_path, lang_data in page_groups.items():
            if len(lang_data) < 2:
                continue  # Only one language, skip

            # Get types from each language
            lang_types: dict[str, set[str]] = {}
            for lang, data_list in lang_data.items():
                types = set()
                for data in data_list:
                    if "@type" in data:
                        t = data["@type"]
                        if isinstance(t, list):
                            types.update(t)
                        else:
                            types.add(t)
                lang_types[lang] = types

            # Compare types
            all_types = set()
            for types in lang_types.values():
                all_types.update(types)

            for lang, types in lang_types.items():
                missing = all_types - types
                if missing:
                    result.add_warning(
                        "JSONLD_CONSISTENCY",
                        f"Page '{base_path}' ({lang}): Missing schema types that exist in other languages: {missing}",
                    )
                else:
                    result.add_pass()

        return result

    def _get_base_path(self, url_path: str, lang: str) -> str:
        """Get base path without language prefix."""
        parts = url_path.strip("/").split("/")
        if parts and parts[0] in self.languages:
            return "/" + "/".join(parts[1:]) + "/" if len(parts) > 1 else "/"
        return url_path
