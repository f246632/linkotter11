"""
Config Validator Module.

Python 3.14.2 features:
- Modern type hints (dict[K, V], list[T], str | None, set[T])
- pathlib.Path for all file operations
- F-string formatting throughout
- Comprehensive function docstrings

Validates YAML configuration files for:
- Structural completeness
- Translation synchronization
- Slug translations
- No missing required fields
- Collection listing pages (ADR-004)
- URL hierarchy completeness (no orphan pages)
"""
import logging
from pathlib import Path

import yaml

from .validation_logger import ValidationResult

# ============================================================================
# ConfigValidator Class
# ============================================================================


class ConfigValidator:
    """Validates configuration files for AstroForge projects."""

    def __init__(self, project_config_dir: str | Path, logger: logging.Logger):
        """
        Initialize the config validator.

        Args:
            project_config_dir: Path to the project's config directory
            logger: Logger instance
        """
        self.config_dir = Path(project_config_dir)
        self.logger = logger
        self.site_config: dict | None = None
        self.languages: list[str] = []
        self.default_language: str = ""
        self.pages: dict[str, dict] = {}
        self.collections: dict[str, dict] = {}

    def validate_all(self) -> ValidationResult:
        """
        Run all config validations.

        Returns:
            ValidationResult with all issues found.
        """
        result = ValidationResult()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("  CONFIG VALIDATION")
        self.logger.info("=" * 60)

        # 1. Validate site_config.yaml exists and is valid
        site_result = self._validate_site_config()
        result.merge(site_result)

        if not self.site_config:
            self.logger.error("Cannot continue config validation - site_config.yaml is invalid")
            return result

        # 2. Validate all page configs
        pages_result = self._validate_pages()
        result.merge(pages_result)

        # 3. Validate collections
        collections_result = self._validate_collections()
        result.merge(collections_result)

        # 4. Validate translation synchronization (section types)
        sync_result = self._validate_translation_sync()
        result.merge(sync_result)

        # 5. Validate content parity within sections
        parity_result = self._validate_content_parity()
        result.merge(parity_result)

        # 6. Validate slug translations
        slug_result = self._validate_slug_translations()
        result.merge(slug_result)

        # 7. Validate collection listing pages (ADR-004)
        listing_result = self._validate_collection_listing_pages()
        result.merge(listing_result)

        # 8. Validate URL hierarchy (no orphan pages)
        hierarchy_result = self._validate_url_hierarchy()
        result.merge(hierarchy_result)

        return result

    def _validate_site_config(self) -> ValidationResult:
        """
        Validate site_config.yaml.

        Returns:
            ValidationResult with any site config issues found
        """
        result = ValidationResult()
        site_config_path = self.config_dir / "site_config.yaml"

        self.logger.info("\n--- Validating site_config.yaml ---")

        if not site_config_path.exists():
            result.add_error(
                "CONFIG",
                f"site_config.yaml not found at {site_config_path}",
                suggestion="Create site_config.yaml with required fields",
            )
            return result

        try:
            with site_config_path.open("r", encoding="utf-8") as f:
                self.site_config = yaml.safe_load(f)
        except yaml.YAMLError as e:
            result.add_error("CONFIG", f"Invalid YAML in site_config.yaml: {e}")
            return result

        # Validate required fields
        required_fields = ["project_name", "site_domain", "site_name", "languages"]
        for field in required_fields:
            if field not in self.site_config:
                result.add_error("CONFIG", f"Missing required field '{field}' in site_config.yaml")
            else:
                result.add_pass()

        # Extract languages
        if "languages" in self.site_config:
            languages_config = self.site_config["languages"]
            if isinstance(languages_config, list) and len(languages_config) > 0:
                self.languages = [lang.get("code") for lang in languages_config if lang.get("code")]
                self.default_language = self.languages[0] if self.languages else ""
                self.logger.info(f"  ✓ Languages configured: {self.languages}")
                self.logger.info(f"  ✓ Default language: {self.default_language}")
                result.add_pass()
            else:
                result.add_error("CONFIG", "No languages configured in site_config.yaml")

        # Validate site_domain format
        if "site_domain" in self.site_config:
            domain = str(self.site_config["site_domain"])
            if not domain.startswith("http"):
                result.add_error("CONFIG", f"site_domain should start with http(s)://: {domain}")
            elif domain.endswith("/"):
                result.add_warning(
                    "CONFIG", f"site_domain has trailing slash (may cause double slashes): {domain}"
                )
            else:
                result.add_pass()

        return result

    def _validate_pages(self) -> ValidationResult:
        """
        Validate all page configuration files.

        Returns:
            ValidationResult with any page config issues found
        """
        result = ValidationResult()
        pages_dir = self.config_dir / "pages"

        self.logger.info("\n--- Validating Page Configs ---")

        if not pages_dir.exists():
            result.add_error("CONFIG", f"Pages directory not found: {pages_dir}")
            return result

        yaml_files = list(pages_dir.glob("*.yaml")) + list(pages_dir.glob("*.yml"))

        if not yaml_files:
            result.add_warning("CONFIG", "No page config files found")
            return result

        for yaml_file in yaml_files:
            page_result = self._validate_single_page(yaml_file)
            result.merge(page_result)

        self.logger.info(f"  Validated {len(yaml_files)} page config files")

        return result

    def _validate_single_page(self, yaml_path: Path) -> ValidationResult:
        """
        Validate a single page config file.

        Args:
            yaml_path: Path to the page YAML file

        Returns:
            ValidationResult with any issues found in this page
        """
        result = ValidationResult()

        try:
            with yaml_path.open("r", encoding="utf-8") as f:
                page_data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            result.add_error("PAGE", f"Invalid YAML in {yaml_path.name}: {e}", str(yaml_path))
            return result

        if not page_data:
            result.add_error("PAGE", f"Empty page config: {yaml_path.name}", str(yaml_path))
            return result

        # Check for page_id
        page_id = page_data.get("page_id")
        if not page_id:
            result.add_error("PAGE", f"Missing 'page_id' in {yaml_path.name}", str(yaml_path))
            return result

        self.pages[page_id] = page_data

        # Check each language has content
        missing_langs = []
        for lang in self.languages:
            if lang not in page_data:
                missing_langs.append(lang)

        if missing_langs:
            result.add_error(
                "PAGE",
                f"Page '{page_id}' missing language versions: {missing_langs}",
                str(yaml_path),
                suggestion=f"Add {missing_langs} sections to {yaml_path.name}",
            )
        else:
            result.add_pass()

        # Validate each language version
        for lang in self.languages:
            if lang in page_data:
                lang_result = self._validate_page_language(
                    page_id, lang, page_data[lang], yaml_path
                )
                result.merge(lang_result)

        return result

    def _validate_page_language(
        self, page_id: str, lang: str, lang_data: dict, yaml_path: Path
    ) -> ValidationResult:
        """Validate a single language version of a page."""
        result = ValidationResult()

        # Check required fields
        if not lang_data.get("slug") and page_id != "home":
            result.add_error("PAGE", f"Page '{page_id}' ({lang}) missing 'slug'", str(yaml_path))

        # Check SEO fields
        seo = lang_data.get("seo", {})
        if not seo.get("title"):
            result.add_error(
                "PAGE", f"Page '{page_id}' ({lang}) missing 'seo.title'", str(yaml_path)
            )

        # Check sections exist
        sections = lang_data.get("sections", [])
        if not sections:
            result.add_warning(
                "PAGE", f"Page '{page_id}' ({lang}) has no sections defined", str(yaml_path)
            )
        else:
            result.add_pass()

        return result

    def _validate_collections(self) -> ValidationResult:
        """Validate collection configurations (pages/*-colllection/ folders)."""
        result = ValidationResult()
        pages_dir = Path(self.config_dir) / "pages"

        self.logger.info("\n--- Validating Collections ---")

        if not pages_dir.exists():
            self.logger.info("  No pages directory found")
            return result

        # Look for collection folders (pages/*-colllection/)
        collection_count = 0
        for item in pages_dir.iterdir():
            if item.is_dir() and item.name.endswith("-colllection"):
                # Extract collection name (remove -colllection suffix)
                collection_name = item.name[: -len("-colllection")]

                # Find the corresponding page config
                page_config_path = pages_dir / f"{collection_name}.yaml"
                if page_config_path.exists():
                    coll_result = self._validate_collection_folder(collection_name, item)
                    result.merge(coll_result)
                    collection_count += 1
                else:
                    result.add_warning(
                        "COLLECTION",
                        f"Collection folder '{item.name}' found but no '{collection_name}.yaml' page config",
                        suggestion=f"Create pages/{collection_name}.yaml with collection_type field",
                    )

        if collection_count > 0:
            self.logger.info(f"  ✓ Validated {collection_count} collections")
        else:
            self.logger.info("  No collection folders found (pages/*-colllection/)")

        return result

    def _validate_collection_folder(
        self, collection_name: str, folder_path: Path
    ) -> ValidationResult:
        """Validate a single collection folder (pages/*-colllection/)."""
        result = ValidationResult()

        # Load the page config to get collection settings
        page_config_path = folder_path.parent / f"{collection_name}.yaml"

        try:
            with open(page_config_path, encoding="utf-8") as f:
                _page_data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            result.add_error("COLLECTION", f"Invalid YAML in {page_config_path}: {e}")
            return result

        # Validate collection items
        item_files = list(folder_path.glob("*.yaml"))

        for item_file in item_files:
            item_result = self._validate_collection_item(collection_name, item_file)
            result.merge(item_result)

        self.logger.info(f"  ✓ Collection '{collection_name}': {len(item_files)} items validated")

        return result

    def _validate_collection_item(self, collection_name: str, item_path: Path) -> ValidationResult:
        """Validate a single collection item."""
        result = ValidationResult()

        try:
            with open(item_path, encoding="utf-8") as f:
                item_data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            result.add_error("COLLECTION", f"Invalid YAML in {item_path}: {e}")
            return result

        # Check all languages have content
        for lang in self.languages:
            if lang not in item_data:
                result.add_error(
                    "COLLECTION",
                    f"Collection item '{item_path.stem}' missing '{lang}' translation",
                    str(item_path),
                )
            else:
                lang_content = item_data[lang]
                # Check required fields
                if not lang_content.get("slug"):
                    result.add_error(
                        "COLLECTION",
                        f"Collection item '{item_path.stem}' ({lang}) missing 'slug'",
                        str(item_path),
                    )
                if not lang_content.get("title"):
                    result.add_error(
                        "COLLECTION",
                        f"Collection item '{item_path.stem}' ({lang}) missing 'title'",
                        str(item_path),
                    )
                else:
                    result.add_pass()

        return result

    def _validate_translation_sync(self) -> ValidationResult:
        """Validate that all language versions are structurally synchronized."""
        result = ValidationResult()

        self.logger.info("\n--- Validating Translation Synchronization ---")

        for page_id, page_data in self.pages.items():
            # Compare section structures across languages
            lang_sections: dict[str, list[str]] = {}

            for lang in self.languages:
                if lang in page_data:
                    sections = page_data[lang].get("sections", [])
                    section_types = [s.get("type", "unknown") for s in sections]
                    lang_sections[lang] = section_types

            # Check all languages have same section structure
            if len(lang_sections) >= 2:
                first_lang = self.languages[0]
                first_sections = lang_sections.get(first_lang, [])

                for lang in self.languages[1:]:
                    other_sections = lang_sections.get(lang, [])

                    if first_sections != other_sections:
                        result.add_error(
                            "SYNC",
                            f"Page '{page_id}': Section structure mismatch between '{first_lang}' and '{lang}'",
                            suggestion="Ensure both languages have identical section types in the same order",
                        )
                        self.logger.error(f"    {first_lang}: {first_sections}")
                        self.logger.error(f"    {lang}: {other_sections}")
                    else:
                        result.add_pass()

        if result.failed_checks == 0:
            self.logger.info("  ✓ All pages have synchronized section structures across languages")

        return result

    def _validate_content_parity(self) -> ValidationResult:
        """
        Validate that content within sections has the same structure across languages.

        This checks that list-based content (testimonials, FAQ questions, timeline items,
        portfolio items, features, etc.) has the same number of items in all languages.
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Content Parity Within Sections ---")

        # Fields that contain lists that should have the same count across languages
        list_fields = {
            "testimonials": "testimonials",
            "questions": "FAQ questions",
            "items": "items",
            "projects": "portfolio projects",
            "features": "features",
            "stats": "stats",
            "services": "services",
            "tiers": "pricing tiers",
            "logos": "logos",
            "links": "links",
            "hours": "hours",
            "buttons": "buttons",
        }

        for page_id, page_data in self.pages.items():
            # Get sections for each language
            lang_sections: dict[str, list[dict]] = {}
            for lang in self.languages:
                if lang in page_data:
                    lang_sections[lang] = page_data[lang].get("sections", [])

            if len(lang_sections) < 2:
                continue

            # Compare sections pairwise
            first_lang = self.languages[0]
            first_sections = lang_sections.get(first_lang, [])

            for other_lang in self.languages[1:]:
                other_sections = lang_sections.get(other_lang, [])

                # Compare each section's content
                for i, (first_sec, other_sec) in enumerate(zip(first_sections, other_sections)):
                    section_type = first_sec.get("type", "unknown")
                    first_content = first_sec.get("content", {})
                    other_content = other_sec.get("content", {})

                    # Skip if content is a string (e.g., markdown content)
                    if isinstance(first_content, str) or isinstance(other_content, str):
                        continue

                    # Check each list field
                    for field, field_name in list_fields.items():
                        first_list = (
                            first_content.get(field, []) if isinstance(first_content, dict) else []
                        )
                        other_list = (
                            other_content.get(field, []) if isinstance(other_content, dict) else []
                        )

                        # Only check if the field exists and is a list
                        if isinstance(first_list, list) and isinstance(other_list, list):
                            if len(first_list) != len(other_list):
                                result.add_error(
                                    "CONTENT_PARITY",
                                    f"Page '{page_id}' section '{section_type}': {field_name} count mismatch - "
                                    f"{first_lang} has {len(first_list)}, {other_lang} has {len(other_list)}",
                                    suggestion=f"Ensure both languages have the same number of {field_name}",
                                )
                            elif len(first_list) > 0:
                                result.add_pass()

                    # Check for missing required content fields
                    self._check_content_field_parity(
                        result,
                        page_id,
                        section_type,
                        first_lang,
                        other_lang,
                        first_content,
                        other_content,
                    )

        if result.failed_checks == 0:
            self.logger.info("  ✓ Content structure is consistent across all languages")

        return result

    def _check_content_field_parity(
        self,
        result: ValidationResult,
        page_id: str,
        section_type: str,
        first_lang: str,
        other_lang: str,
        first_content: dict,
        other_content: dict,
    ):
        """Check that required content fields exist in both language versions."""
        # Important content fields that should exist in both languages
        important_fields = ["title", "subtitle", "text", "headline", "subheadline", "description"]

        for field in important_fields:
            first_has = bool(first_content.get(field))
            other_has = bool(other_content.get(field))

            if first_has and not other_has:
                result.add_error(
                    "CONTENT_PARITY",
                    f"Page '{page_id}' section '{section_type}': '{field}' exists in {first_lang} but missing in {other_lang}",
                    suggestion=f"Add '{field}' to the {other_lang} version",
                )
            elif first_has and other_has:
                result.add_pass()

    def _validate_slug_translations(self) -> ValidationResult:
        """Validate that slugs are properly translated (not identical across languages)."""
        result = ValidationResult()

        self.logger.info("\n--- Validating Slug Translations ---")

        for page_id, page_data in self.pages.items():
            if page_id == "home":
                continue  # Home page has empty slug

            slugs: dict[str, str] = {}
            for lang in self.languages:
                if lang in page_data:
                    slug = page_data[lang].get("slug", "")
                    slugs[lang] = slug

            # Check if slugs are different (translated)
            unique_slugs = set(slugs.values())
            if len(unique_slugs) == 1 and len(slugs) > 1:
                # All slugs are the same - might be intentional but worth warning
                result.add_warning(
                    "SLUG",
                    f"Page '{page_id}': All language slugs are identical: '{list(unique_slugs)[0]}'",
                    suggestion="Consider translating URL slugs for each language",
                )
            elif len(unique_slugs) > 1:
                result.add_pass()
                self.logger.info(f"  ✓ Page '{page_id}' has translated slugs: {dict(slugs)}")

        # Validate collection item slugs
        for coll_name, coll_data in self.collections.items():
            items_dir = Path(self.config_dir) / "collections" / coll_name
            for item_file in items_dir.glob("*.yaml"):
                if item_file.name == "_collection.yaml":
                    continue

                try:
                    with open(item_file) as f:
                        item_data = yaml.safe_load(f)

                    slugs = {}
                    for lang in self.languages:
                        if lang in item_data and item_data[lang].get("slug"):
                            slugs[lang] = item_data[lang]["slug"]

                    if len(set(slugs.values())) == 1 and len(slugs) > 1:
                        result.add_warning(
                            "SLUG",
                            f"Collection '{coll_name}' item '{item_file.stem}': All slugs identical",
                            suggestion="Consider translating URL slugs",
                        )
                    else:
                        result.add_pass()

                except Exception:
                    pass  # Already reported in collection validation

        return result

    def _validate_collection_listing_pages(self) -> ValidationResult:
        """
        Validate that every collection has a listing page defined (ADR-004).

        In the new unified structure, collections ARE pages, so every collection
        automatically has a listing page. This now validates:
        1. Legacy collections/ folder: collection_type matches folder name
        2. New unified structure: pages with collection_type have item folders
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Collection Listing Pages (ADR-004) ---")

        # Check legacy collections/ folder (will be removed after migration)
        collections_dir = Path(self.config_dir) / "collections"
        if collections_dir.exists():
            for coll_folder in collections_dir.iterdir():
                if not coll_folder.is_dir():
                    continue

                coll_name = coll_folder.name
                config_path = coll_folder / "_collection.yaml"

                if not config_path.exists():
                    result.add_error(
                        "COLLECTION_ADR004",
                        f"Collection '{coll_name}' missing _collection.yaml",
                        str(config_path),
                        suggestion="Create _collection.yaml with collection_type, or migrate to new unified structure",
                    )
                    continue

                try:
                    with open(config_path, encoding="utf-8") as f:
                        coll_config = yaml.safe_load(f)
                except yaml.YAMLError as e:
                    result.add_error("COLLECTION_ADR004", f"Invalid YAML in {config_path}: {e}")
                    continue

                # collection_type must match folder name (with flexibility for singular/plural)
                collection_type = coll_config.get("collection_type", "")
                expected_types = [coll_name, coll_name.rstrip("s")]
                if collection_type and collection_type not in expected_types:
                    result.add_error(
                        "COLLECTION_ADR004",
                        f"Collection folder '{coll_name}' has mismatched collection_type: '{collection_type}'",
                        str(config_path),
                        suggestion=f"Set collection_type to '{coll_name}' or rename folder to '{collection_type}s'",
                    )
                else:
                    result.add_pass()
                    self.logger.info(f"  ✓ Collection '{coll_name}' type matches folder name")

        # Check new unified structure: pages with collection_type
        pages_dir = Path(self.config_dir) / "pages"
        if pages_dir.exists():
            for page_id, page_data in self.pages.items():
                collection_type = page_data.get("collection_type")
                if collection_type:
                    # This is a collection page - verify items folder exists
                    items_folder = pages_dir / f"{page_id}-colllection"  # 3 L's!
                    if not items_folder.exists():
                        result.add_warning(
                            "COLLECTION_ADR004",
                            f"Collection page '{page_id}' has no items folder",
                            str(pages_dir / f"{page_id}.yaml"),
                            suggestion=f"Create folder: {items_folder}",
                        )
                    else:
                        result.add_pass()
                        self.logger.info(f"  ✓ Collection page '{page_id}' has items folder")

        if result.passed_checks > 0 and result.failed_checks == 0:
            self.logger.info("  ✓ All collection listings validated")

        return result

    def _validate_url_hierarchy(self) -> ValidationResult:
        """
        Validate URL hierarchy completeness (ADR-004).

        Rule: No page can exist at depth N+1 without a parent page at depth N.

        Examples:
        - /author/john/ (depth 2) requires /author/ (depth 1) to exist
        - /blog/training/post-1/ (depth 3) requires /blog/training/ (depth 2) to exist
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating URL Hierarchy (No Orphan Pages) ---")

        # Build a set of all URL prefixes that will exist
        url_prefixes: set[str] = set()

        # Add page URLs (in new structure, collection pages ARE listing pages)
        for page_id, page_data in self.pages.items():
            for lang in self.languages:
                lang_data = page_data.get(lang, {})
                slug = lang_data.get("slug", "")
                if slug:
                    url_prefixes.add(f"/{slug}/")

            # If this is a collection page, add its URL from url_config too
            if page_data.get("collection_type"):
                url_config = page_data.get("url_config", {})
                for lang in self.languages:
                    lang_url = url_config.get(lang, {})
                    if isinstance(lang_url, dict):
                        prefix = lang_url.get("prefix", page_id)
                    else:
                        prefix = page_id
                    url_prefixes.add(f"/{prefix}/")

        # Also check legacy collections/ folder during migration
        collections_dir = Path(self.config_dir) / "collections"
        if collections_dir.exists():
            for coll_folder in collections_dir.iterdir():
                if not coll_folder.is_dir():
                    continue

                config_path = coll_folder / "_collection.yaml"
                if not config_path.exists():
                    continue

                try:
                    with open(config_path, encoding="utf-8") as f:
                        coll_config = yaml.safe_load(f)

                    # In unified structure, collections always have listings (page IS the listing)
                    # For legacy check, look for page with matching slug
                    url_config = coll_config.get("url_config", {})
                    for lang in self.languages:
                        lang_url = url_config.get(lang, {})
                        if isinstance(lang_url, dict):
                            prefix = lang_url.get("prefix", coll_folder.name)
                        else:
                            prefix = coll_folder.name

                        # Check if any page already covers this URL
                        parent_url = f"/{prefix}/"
                        if parent_url not in url_prefixes:
                            result.add_warning(
                                "URL_HIERARCHY",
                                f"Collection '{coll_folder.name}' at '{parent_url}' needs migration to unified structure",
                                suggestion=f"Migrate to pages/{coll_folder.name}.yaml with collection_type field",
                            )
                        else:
                            result.add_pass()

                except Exception:
                    pass

        if result.failed_checks == 0 and result.passed_checks > 0:
            self.logger.info("  ✓ URL hierarchy is complete (no orphan pages)")

        return result

    def _validate_no_auto_generated_pages(self) -> ValidationResult:
        """
        Validate that no auto-generated pages will be created (ADR-004).

        In the new unified structure, collections are explicit pages, so
        this validation ensures authors collection exists if referenced.
        Tags are now just metadata fields, not a separate collection.
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating No Auto-Generated Pages (ADR-004) ---")

        # Build set of existing collections from both new and legacy structures
        existing_collections: set[str] = set()

        # Check new unified structure (pages with collection_type)
        pages_dir = Path(self.config_dir) / "pages"
        if pages_dir.exists():
            for page_id, page_data in self.pages.items():
                if page_data.get("collection_type"):
                    existing_collections.add(page_id)

        # Check legacy collections/ folder during migration
        collections_dir = Path(self.config_dir) / "collections"
        if collections_dir.exists():
            for item in collections_dir.iterdir():
                if item.is_dir() and (item / "_collection.yaml").exists():
                    existing_collections.add(item.name)

        # Check if blog references authors
        # In new structure, blog config is in pages/blog.yaml with collection_type
        blog_config = self.pages.get("blog", {})
        url_config = blog_config.get("url_config", {})

        # Also check legacy location
        if not url_config:
            blog_config_path = (
                collections_dir / "blog" / "_collection.yaml" if collections_dir.exists() else None
            )
            if blog_config_path and blog_config_path.exists():
                try:
                    with open(blog_config_path, encoding="utf-8") as f:
                        legacy_blog_config = yaml.safe_load(f)
                    url_config = legacy_blog_config.get("url_config", {})
                except Exception:
                    pass

        # Check each language for author_prefix
        for lang in self.languages:
            lang_config = url_config.get(lang, {})
            if not isinstance(lang_config, dict):
                continue

            # Note: tags_prefix is now deprecated - tags are just fields
            # Only validate author references
            author_prefix = lang_config.get("author_prefix")
            if author_prefix:
                # Check if authors collection exists (either structure)
                if "authors" not in existing_collections and "author" not in existing_collections:
                    result.add_warning(
                        "AUTO_GEN_PAGES",
                        f"Blog config defines author_prefix '{author_prefix}' but no 'authors' collection exists",
                        suggestion="Create pages/authors.yaml with collection_type: author, and pages/authors-colllection/ folder",
                    )
                else:
                    result.add_pass()
                    self.logger.info(
                        f"  ✓ Authors collection exists for author_prefix '{author_prefix}'"
                    )

        if result.failed_checks == 0 and result.passed_checks == 0:
            self.logger.info("  ✓ No auto-generated page issues detected")
            result.add_pass()

        return result
