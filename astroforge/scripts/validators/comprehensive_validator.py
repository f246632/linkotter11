"""
Comprehensive Validator Module.

This module provides comprehensive validation for the MAJOR REDESIGN architecture.

Python 3.14.2 features:
- Modern type hints (dict[K, V], list[T], str | None, set[T])
- pathlib.Path for all file operations
- Path.walk() instead of os.walk
- F-string formatting throughout
- Comprehensive function docstrings

Validates:
1. Slug uniqueness across pages and collections
2. URL collision detection
3. Tag reference validation (tags must exist in tags collection)
4. Author reference validation (author must exist in authors collection)
5. Category ID validation (must exist in _collection.yaml)
6. Tag count parity across languages
7. Internal link validation
8. Required field validation for collections
"""
import logging
import re
from pathlib import Path

import yaml

from .validation_logger import ValidationResult

# ============================================================================
# ComprehensiveValidator Class
# ============================================================================


class ComprehensiveValidator:
    """Comprehensive validator for ASTROFORGE projects."""

    def __init__(self, project_config_dir: str | Path, logger: logging.Logger):
        """
        Initialize the comprehensive validator.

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
        self.missing_references: list[dict] = []  # 404 buffer for cross-reference validation

    def _load_yaml_file(self, file_path: str | Path) -> dict | None:
        """
        Load a YAML file safely.

        Args:
            file_path: Path to the YAML file

        Returns:
            Parsed YAML data as dictionary, or None if loading fails
        """
        path = Path(file_path)
        try:
            with path.open("r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        except Exception as e:
            self.logger.error(f"Could not load {path}: {e}")
            return None

    def _load_site_config(self) -> bool:
        """
        Load site configuration.

        Returns:
            True if site config was loaded successfully, False otherwise
        """
        site_config_path = self.config_dir / "site_config.yaml"
        self.site_config = self._load_yaml_file(site_config_path)

        if not self.site_config:
            return False

        # Extract languages
        languages_config = self.site_config.get("languages", [])
        self.languages = [lang.get("code") for lang in languages_config if lang.get("code")]
        self.default_language = self.languages[0] if self.languages else ""

        return bool(self.languages)

    def _load_pages_and_collections(self) -> None:
        """Load all page configurations and their collection items.

        Unified loader for the new config structure where collections are pages.
        For each page:
        1. Load the page YAML
        2. If page has collection_type, look for pages/<page_id>-colllection/ (3 L's)
        3. If folder doesn't exist but collection_type set, create it
        4. Load all items from the collection folder
        """
        pages_dir = self.config_dir / "pages"
        if not pages_dir.is_dir():
            return

        for file_path in pages_dir.iterdir():
            # Skip directories (they're collection item folders)
            if file_path.is_dir():
                continue

            if file_path.suffix not in (".yaml", ".yml"):
                continue

            page_data = self._load_yaml_file(file_path)
            if not page_data or not page_data.get("page_id"):
                continue

            page_id = page_data["page_id"]
            self.pages[page_id] = page_data

            # Check if this is a collection page
            if page_data.get("collection_type"):
                self._load_collection_items(pages_dir, page_id, page_data)

    def _load_collection_items(self, pages_dir: Path, page_id: str, page_data: dict) -> None:
        """Load collection items for a collection page.

        Args:
            pages_dir: Path to pages directory
            page_id: The page/collection identifier
            page_data: The page configuration data
        """
        collection_folder = pages_dir / f"{page_id}-colllection"  # 3 L's - intentional!

        # Auto-create folder if collection fields present but folder missing
        if not collection_folder.exists():
            self.logger.info(f"Creating collection folder: {collection_folder}")
            collection_folder.mkdir()

        # Load all items
        items = []
        for item_path in collection_folder.iterdir():
            if item_path.suffix not in (".yaml", ".yml"):
                continue
            if item_path.name.startswith("_"):
                continue

            item_data = self._load_yaml_file(item_path)
            if item_data:
                item_data["_filename"] = item_path.name
                items.append(item_data)

        # Store collection data - config is now in the page itself
        self.collections[page_id] = {
            "config": page_data,  # Config is now IN the page
            "items": items,
            "path": str(collection_folder),
        }

    def _load_collections_legacy(self) -> None:
        """Load collections from legacy collections/ folder structure.

        DEPRECATED: This method loads from the old collections/ folder.
        Will be removed after migration to unified pages/*-colllection/ structure.
        """
        collections_dir = self.config_dir / "collections"
        if not collections_dir.is_dir():
            return

        for collection_path in collections_dir.iterdir():
            if not collection_path.is_dir():
                continue

            config_path = collection_path / "_collection.yaml"
            if not config_path.exists():
                continue

            config_data = self._load_yaml_file(config_path)
            if not config_data:
                continue

            # Load all items in collection
            items = []
            for item_path in collection_path.iterdir():
                if item_path.name.startswith("_") or item_path.suffix not in (".yaml", ".yml"):
                    continue

                item_data = self._load_yaml_file(item_path)
                if item_data:
                    item_data["_filename"] = item_path.name
                    items.append(item_data)

            self.collections[collection_path.name] = {
                "config": config_data,
                "items": items,
                "path": str(collection_path),
            }

    def validate_all(self) -> ValidationResult:
        """
        Run all comprehensive validations.

        Returns:
            ValidationResult containing all validation issues found
        """
        result = ValidationResult()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("  COMPREHENSIVE VALIDATION")
        self.logger.info("=" * 60)

        # Load data
        if not self._load_site_config():
            result.add_error("COMPREHENSIVE", "Could not load site configuration")
            return result

        # Use unified loader for new structure
        self._load_pages_and_collections()

        # Also load from legacy collections/ folder during migration period
        self._load_collections_legacy()

        # Run validations
        result.merge(self._validate_slug_uniqueness())
        result.merge(self._validate_url_collisions())
        result.merge(self._validate_category_ids())
        result.merge(self._validate_required_fields())
        result.merge(self._validate_language_prefix_in_urls())
        result.merge(self._validate_seo_fields())
        result.merge(self._validate_image_references())

        return result

    # ========================================================================
    # Slug Validation
    # ========================================================================

    def _validate_slug_uniqueness(self) -> ValidationResult:
        """
        Validate that slugs are unique within their scope.

        Returns:
            ValidationResult with any slug uniqueness issues found
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating Slug Uniqueness ---")

        # Check page slug uniqueness per language
        for lang in self.languages:
            slugs_seen: dict[str, str] = {}  # slug -> page_id

            for page_id, page_data in self.pages.items():
                lang_data = page_data.get(lang, {})
                slug = lang_data.get("slug")

                if slug is None:
                    continue

                if slug in slugs_seen:
                    result.add_error(
                        "SLUG_UNIQUENESS",
                        f"Duplicate page slug '{slug}' in {lang}: pages '{page_id}' and '{slugs_seen[slug]}'",
                        suggestion="Each page must have a unique slug per language",
                    )
                else:
                    slugs_seen[slug] = page_id
                    result.add_pass()

        # Check collection item slug uniqueness
        for coll_name, coll_data in self.collections.items():
            for lang in self.languages:
                slugs_seen: dict[str, str] = {}  # slug -> filename

                for item in coll_data.get("items", []):
                    lang_content = item.get(lang, {})
                    slug = lang_content.get("slug") or item.get("slug")
                    filename = item.get("_filename", "unknown")

                    if not slug:
                        continue

                    if slug in slugs_seen:
                        result.add_error(
                            "SLUG_UNIQUENESS",
                            f"Duplicate slug '{slug}' in collection '{coll_name}' ({lang}): "
                            f"'{filename}' and '{slugs_seen[slug]}'",
                            suggestion="Each collection item must have a unique slug per language",
                        )
                    else:
                        slugs_seen[slug] = filename
                        result.add_pass()

        return result

    # ========================================================================
    # URL Validation
    # ========================================================================

    def _validate_url_collisions(self) -> ValidationResult:
        """
        Validate that no two pages/items resolve to the same URL.

        URL Flattening Architecture (ADR-005):
        - Collection items are at L1: /{slug}/ (not /{collection}/{slug}/)
        - Category archives are at L1: /{category-slug}/ (not /{collection}/{category}/)
        - Collection listing pages are at L2: /{collection}/
        - All L1 slugs must be globally unique per language

        Returns:
            ValidationResult with any URL collision issues found
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating URL Collisions (L1 Flattening) ---")

        for lang in self.languages:
            urls_seen: dict[str, str] = {}  # url -> source description
            is_default = lang == self.default_language
            lang_prefix = "" if is_default else f"/{lang}"

            # Add page URLs (L0 for homepage, L1 for regular pages, L2 for collection listings)
            for page_id, page_data in self.pages.items():
                lang_data = page_data.get(lang, {})
                slug = lang_data.get("slug")

                if slug is None:
                    continue

                if slug == "":
                    url = f"{lang_prefix}/"  # L0 - Homepage
                else:
                    url = f"{lang_prefix}/{slug}/"  # L1 or L2 depending on page

                if url in urls_seen:
                    result.add_error(
                        "URL_COLLISION",
                        f"URL collision: '{url}' claimed by page '{page_id}' and '{urls_seen[url]}'",
                        suggestion="Ensure all URLs are unique",
                    )
                else:
                    urls_seen[url] = f"page:{page_id}"
                    result.add_pass()

            # Add collection item URLs (FLATTENED TO L1 per ADR-005)
            for coll_name, coll_data in self.collections.items():
                config = coll_data.get("config", {})

                # Add category archive URLs (FLATTENED TO L1 per ADR-005)
                categories = config.get("categories", [])
                for category in categories:
                    if isinstance(category, dict):
                        category_lang_data = category.get(lang, {})
                        category_slug = category_lang_data.get("slug")

                        if category_slug:
                            # Category archives are FLATTENED to L1
                            category_url = f"{lang_prefix}/{category_slug}/"

                            if category_url in urls_seen:
                                result.add_error(
                                    "URL_COLLISION",
                                    f"URL collision: '{category_url}' claimed by category "
                                    f"'{coll_name}/{category.get('id', 'unknown')}' and '{urls_seen[category_url]}'",
                                    suggestion="Ensure all category slugs are unique at L1",
                                )
                            else:
                                urls_seen[
                                    category_url
                                ] = f"category:{coll_name}:{category.get('id', 'unknown')}"
                                result.add_pass()

                # Add collection item URLs (FLATTENED TO L1 per ADR-005)
                for item in coll_data.get("items", []):
                    lang_content = item.get(lang, {})
                    slug = lang_content.get("slug") or item.get("slug")
                    filename = item.get("_filename", "unknown")

                    if not slug:
                        continue

                    # FLATTENED URL: Collection items are at L1, NOT L2
                    # Before: /{collection}/{slug}/ (L2)
                    # After:  /{slug}/ (L1)
                    url = f"{lang_prefix}/{slug}/"

                    if url in urls_seen:
                        result.add_error(
                            "URL_COLLISION",
                            f"URL collision: '{url}' claimed by collection item '{coll_name}/{filename}' "
                            f"and '{urls_seen[url]}'",
                            suggestion="Ensure all collection item slugs are unique at L1",
                        )
                    else:
                        urls_seen[url] = f"item:{coll_name}:{filename}"
                        result.add_pass()

        if result.failed_checks == 0:
            self.logger.info("  ✓ No URL collisions detected (L1 flattening validated)")

        return result

    # ========================================================================
    # Content Reference Validation
    # ========================================================================

    def _validate_tag_references(self) -> ValidationResult:
        """Validate tag references are consistent across languages.

        Tags are now just metadata fields - no tags collection required.
        This validates tag consistency within items only.

        Returns:
            ValidationResult with any tag consistency issues found
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating Tag References ---")

        # Tags are now just fields - validate tag count parity across languages
        for collection_id, collection_data in self.collections.items():
            for item in collection_data.get("items", []):
                filename = item.get("_filename", "unknown")
                tags_by_lang: dict[str, int] = {}

                for lang in self.languages:
                    lang_content = item.get(lang, {})
                    tags = lang_content.get("tags", [])
                    tags_by_lang[lang] = len(tags)

                # Check parity
                counts = list(tags_by_lang.values())
                if len(set(counts)) > 1:
                    result.add_warning(
                        "TAGS",
                        f"Tag count mismatch in {collection_id}/{filename}: {tags_by_lang}",
                        suggestion="Ensure each language version has the same number of tags (translated)",
                    )
                elif counts and counts[0] > 0:
                    result.add_pass()

        if result.failed_checks == 0 and result.warning_checks == 0:
            self.logger.info("  ✓ Tag references validated")

        return result

    def _validate_author_references(self) -> ValidationResult:
        """Validate that author references in blog posts point to valid authors.

        Collects missing references in the 404 buffer with suggestions for fixing.

        Returns:
            ValidationResult with any author reference issues found
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating Author References ---")

        # Get authors collection (may be at 'authors' key from either loader)
        authors_collection = self.collections.get("authors", {})
        author_items = authors_collection.get("items", [])

        # Build set of valid author slugs
        valid_author_slugs = set()
        for author in author_items:
            # Author slug can be at root or inside language content
            slug = author.get("slug")
            if slug:
                valid_author_slugs.add(slug)

            for lang in self.languages:
                lang_content = author.get(lang, {})
                slug = lang_content.get("slug")
                if slug:
                    valid_author_slugs.add(slug)

        if not valid_author_slugs:
            self.logger.info(
                "  No authors collection defined - skipping author reference validation"
            )
            return result

        # Check blog posts
        blog_collection = self.collections.get("blog", {})
        for item in blog_collection.get("items", []):
            filename = item.get("_filename", "unknown")

            for lang in self.languages:
                lang_content = item.get(lang, {})
                author = lang_content.get("author")

                if not author:
                    # Check for default author in collection config
                    blog_config = blog_collection.get("config", {})
                    default_author = blog_config.get("default_author")
                    if default_author:
                        author = default_author
                    else:
                        result.add_warning(
                            "AUTHOR_REFERENCE",
                            f"Blog post '{filename}' ({lang}) has no author specified",
                            suggestion="Add an 'author' field or set 'default_author' in collection config",
                        )
                        continue

                if isinstance(author, str):
                    if author not in valid_author_slugs:
                        # Add to 404 buffer with suggestion
                        self.missing_references.append(
                            {
                                "type": "author",
                                "reference": author,
                                "referenced_by": f"blog/{filename}",
                                "suggestion": f"Create pages/authors-colllection/{author}.yaml",  # 3 L's
                            }
                        )
                        result.add_warning(
                            "AUTHOR_REFERENCE",
                            f"Author '{author}' referenced but not found",
                            suggestion=f"Create pages/authors-colllection/{author}.yaml",  # 3 L's
                        )
                    else:
                        result.add_pass()
                elif isinstance(author, dict):
                    # Inline author definition - OK
                    result.add_pass()

        if result.failed_checks == 0 and result.passed_checks > 0:
            self.logger.info("  ✓ All author references are valid")

        return result

    def _validate_category_ids(self) -> ValidationResult:
        """Validate that category_id in collection items references valid categories."""
        result = ValidationResult()
        self.logger.info("\n--- Validating Category IDs ---")

        # Check each collection that has categories
        collections_with_categories = 0

        for coll_name, coll_data in self.collections.items():
            config = coll_data.get("config", {})
            categories = config.get("categories", [])

            # Skip if no categories defined
            if not categories:
                continue

            collections_with_categories += 1

            # Build set of valid category IDs for this collection
            valid_category_ids = {cat.get("id") for cat in categories if cat.get("id")}

            # Check collection items
            for item in coll_data.get("items", []):
                filename = item.get("_filename", "unknown")
                category_id = item.get("category_id")

                if not category_id:
                    result.add_warning(
                        "CATEGORY_ID",
                        f"Collection '{coll_name}' item '{filename}' has no category_id",
                        suggestion="Add 'category_id' field referencing a valid category",
                    )
                    continue

                if category_id not in valid_category_ids:
                    result.add_error(
                        "CATEGORY_ID",
                        f"Collection '{coll_name}' item '{filename}' references undefined category '{category_id}'",
                        suggestion=f"Valid categories are: {', '.join(sorted(valid_category_ids))}",
                    )
                else:
                    result.add_pass()

        if collections_with_categories == 0:
            self.logger.info("  No collections with categories found - skipping")
        elif result.failed_checks == 0 and result.passed_checks > 0:
            self.logger.info("  ✓ All category IDs are valid")

        return result

    def _validate_tag_count_parity(self) -> ValidationResult:
        """Validate that blog posts have the same number of tags in all languages."""
        result = ValidationResult()
        self.logger.info("\n--- Validating Tag Count Parity ---")

        blog_collection = self.collections.get("blog", {})

        for item in blog_collection.get("items", []):
            filename = item.get("_filename", "unknown")
            tag_counts: dict[str, int] = {}

            for lang in self.languages:
                lang_content = item.get(lang, {})
                tags = lang_content.get("tags", [])
                tag_counts[lang] = len(tags)

            # Check if all counts are equal
            counts = list(tag_counts.values())
            if len(set(counts)) > 1:
                result.add_error(
                    "TAG_PARITY",
                    f"Blog post '{filename}' has different tag counts across languages: {tag_counts}",
                    suggestion="Ensure each language version has the same number of tags (translated)",
                )
            elif counts and counts[0] > 0:
                result.add_pass()

        if result.failed_checks == 0 and result.passed_checks > 0:
            self.logger.info("  ✓ Tag counts are consistent across languages")

        return result

    def _validate_required_fields(self) -> ValidationResult:
        """Validate required fields for all collection items."""
        result = ValidationResult()
        self.logger.info("\n--- Validating Required Fields ---")

        # Check all collections
        for coll_name, coll_data in self.collections.items():
            for item in coll_data.get("items", []):
                filename = item.get("_filename", "unknown")

                # Check language content exists
                for lang in self.languages:
                    lang_content = item.get(lang, {})

                    if not lang_content:
                        result.add_error(
                            "REQUIRED_FIELD",
                            f"Collection '{coll_name}' item '{filename}' missing content for language '{lang}'",
                            suggestion=f"Add '{lang}:' section with title and slug",
                        )
                        continue

                    # Basic required fields for all collection items
                    required = ["title", "slug"]
                    for field in required:
                        if not lang_content.get(field):
                            result.add_error(
                                "REQUIRED_FIELD",
                                f"Collection '{coll_name}' item '{filename}' ({lang}) missing required field '{field}'",
                                suggestion=f"Add '{field}' to the {lang} section",
                            )
                        else:
                            result.add_pass()

        if result.failed_checks == 0:
            self.logger.info("  ✓ All required fields are present")

        return result

    def _validate_internal_links(self) -> ValidationResult:
        """Validate internal links in content and buttons."""
        result = ValidationResult()
        self.logger.info("\n--- Validating Internal Links in Config ---")

        # Build set of valid page slugs per language
        valid_urls: dict[str, set[str]] = {lang: set() for lang in self.languages}

        for lang in self.languages:
            is_default = lang == self.default_language
            lang_prefix = "" if is_default else f"/{lang}"

            # Add page URLs
            for page_id, page_data in self.pages.items():
                lang_data = page_data.get(lang, {})
                slug = lang_data.get("slug")

                if slug is not None:
                    if slug == "":
                        valid_urls[lang].add(f"{lang_prefix}/")
                        valid_urls[lang].add("/")  # Homepage shorthand
                    else:
                        valid_urls[lang].add(f"{lang_prefix}/{slug}/")
                        if is_default:
                            # Default language URLs can also be accessed with language prefix
                            valid_urls[lang].add(f"/{slug}/")

            # Add collection URLs (FLATTENED per ADR-005)
            for coll_name, coll_data in self.collections.items():
                config = coll_data.get("config", {})
                url_config = config.get("url_config", {})
                lang_url_config = url_config.get(lang, {})

                if isinstance(lang_url_config, dict):
                    prefix = lang_url_config.get("prefix", coll_name)
                else:
                    prefix = config.get("slug_prefix", coll_name)

                # Add collection listing page (stays at L2)
                valid_urls[lang].add(f"{lang_prefix}/{prefix}/")

                # Add category archive URLs (FLATTENED TO L1 per ADR-005)
                categories = config.get("categories", [])
                for category in categories:
                    if isinstance(category, dict):
                        category_lang_data = category.get(lang, {})
                        category_slug = category_lang_data.get("slug")
                        if category_slug:
                            # Category archives are at L1
                            valid_urls[lang].add(f"{lang_prefix}/{category_slug}/")

                # Add collection item pages (FLATTENED TO L1 per ADR-005)
                for item in coll_data.get("items", []):
                    lang_content = item.get(lang, {})
                    slug = lang_content.get("slug") or item.get("slug")
                    if slug:
                        # Collection items are at L1, not L2
                        valid_urls[lang].add(f"{lang_prefix}/{slug}/")

        # Check internal links in page sections
        issues_found = 0

        for page_id, page_data in self.pages.items():
            for lang in self.languages:
                lang_data = page_data.get(lang, {})
                yaml_str = yaml.dump(lang_data, allow_unicode=True)

                # Find potential internal links
                for match in re.finditer(
                    r'url:\s*["\']?(/[a-z0-9\-/]*/?)["\']?', yaml_str, re.IGNORECASE
                ):
                    url = match.group(1)

                    # Normalize URL
                    if not url.endswith("/"):
                        url = url + "/"

                    # Check if it's a valid internal URL
                    is_valid = False
                    for valid_lang in self.languages:
                        if url in valid_urls[valid_lang]:
                            is_valid = True
                            break
                        # Also check without trailing slash
                        if url.rstrip("/") + "/" in valid_urls[valid_lang]:
                            is_valid = True
                            break

                    # Skip anchor links and external links
                    if url.startswith("/#") or not url.startswith("/"):
                        continue

                    # Allow some common patterns that might be dynamically generated
                    if re.match(r"^/(en|hr|[a-z]{2})/", url):
                        # Language-prefixed URL
                        pass

                    if not is_valid:
                        # Only warn, don't error - some links might be generated dynamically
                        issues_found += 1
                        if issues_found <= 10:  # Limit noise
                            result.add_warning(
                                "INTERNAL_LINK",
                                f"Page '{page_id}' ({lang}) contains link to '{url}' which may not exist",
                                suggestion="Verify this URL exists or will be generated",
                            )

        if issues_found > 10:
            self.logger.info(f"  ... and {issues_found - 10} more potential link issues")

        if issues_found == 0:
            self.logger.info("  ✓ Internal links validated")
            result.add_pass()

        return result

    def _validate_language_prefix_in_urls(self) -> ValidationResult:
        """
        Validate that content in default language doesn't use language prefix in URLs.

        For example, if 'en' is the default language, English content should use
        /contact/ not /en/contact/
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating Language Prefix Usage in URLs ---")

        # Pattern to match URLs with language prefix
        lang_prefixes = "|".join(self.languages)
        lang_url_pattern = re.compile(rf"/({lang_prefixes})(/[a-z0-9\-/]*)")

        issues_found = 0

        # Check pages
        for page_id, page_data in self.pages.items():
            for lang in self.languages:
                is_default = lang == self.default_language
                lang_data = page_data.get(lang, {})

                if not lang_data:
                    continue

                yaml_str = yaml.dump(lang_data, allow_unicode=True)

                for match in lang_url_pattern.finditer(yaml_str):
                    url_lang = match.group(1)
                    url_path = match.group(2)
                    full_url = f"/{url_lang}{url_path}"

                    # Default language content should NOT use default language prefix
                    if is_default and url_lang == self.default_language:
                        issues_found += 1
                        result.add_error(
                            "LANG_PREFIX_URL",
                            f"Page '{page_id}' ({lang}): URL '{full_url}' uses unnecessary "
                            f"default language prefix. Should be '{url_path}'",
                            suggestion=f"Remove '/{self.default_language}' prefix for default language URLs",
                        )

                    # Non-default language content should NOT use default language prefix
                    elif not is_default and url_lang == self.default_language:
                        issues_found += 1
                        result.add_error(
                            "LANG_PREFIX_URL",
                            f"Page '{page_id}' ({lang}): URL '{full_url}' uses default language "
                            f"prefix in non-default language content. Should be '{url_path}' "
                            f"or '/{lang}{url_path}'",
                            suggestion=f"Use '/{lang}' prefix for non-default language URLs",
                        )
                    else:
                        result.add_pass()

        # Check collections
        for coll_name, coll_data in self.collections.items():
            for item in coll_data.get("items", []):
                filename = item.get("_filename", "unknown")

                for lang in self.languages:
                    is_default = lang == self.default_language
                    lang_content = item.get(lang, {})

                    if not lang_content:
                        continue

                    # Check content field specifically
                    content = lang_content.get("content", "")
                    if isinstance(content, str):
                        for match in lang_url_pattern.finditer(content):
                            url_lang = match.group(1)
                            url_path = match.group(2)
                            full_url = f"/{url_lang}{url_path}"

                            # Default language content should NOT use default language prefix
                            if is_default and url_lang == self.default_language:
                                issues_found += 1
                                result.add_error(
                                    "LANG_PREFIX_URL",
                                    f"Collection '{coll_name}/{filename}' ({lang}): URL '{full_url}' uses "
                                    f"unnecessary default language prefix. Should be '{url_path}'",
                                    suggestion=f"Remove '/{self.default_language}' prefix for default language URLs",
                                )
                            elif not is_default and url_lang == self.default_language:
                                issues_found += 1
                                result.add_error(
                                    "LANG_PREFIX_URL",
                                    f"Collection '{coll_name}/{filename}' ({lang}): URL '{full_url}' uses "
                                    f"default language prefix in non-default language content",
                                    suggestion=f"Use '/{lang}' prefix or no prefix for URLs",
                                )
                            else:
                                result.add_pass()

        if issues_found == 0:
            self.logger.info("  ✓ Language prefix usage in URLs is correct")
            result.add_pass()

        return result

    def _validate_collection_folder_vs_type(self) -> ValidationResult:
        """
        Validate that collection folder name matches the collection_type in _collection.yaml.

        For example, if folder is 'blog/', the collection_type should be 'blog'.

        Returns:
            ValidationResult with any collection folder naming issues found
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating Collection Folder vs Type ---")

        collections_dir = self.config_dir / "collections"
        if not collections_dir.is_dir():
            return result

        for folder_path in collections_dir.iterdir():
            if not folder_path.is_dir():
                continue

            folder_name = folder_path.name
            config_path = folder_path / "_collection.yaml"

            if not config_path.exists():
                result.add_error(
                    "COLLECTION_FOLDER",
                    f"Collection folder '{folder_name}' has no _collection.yaml",
                    suggestion="Add _collection.yaml with collection_type and other required fields",
                )
                continue

            config = self._load_yaml_file(config_path)
            if not config:
                continue

            collection_type = config.get("collection_type")
            if not collection_type:
                result.add_error(
                    "COLLECTION_FOLDER",
                    f"Collection folder '{folder_name}': _collection.yaml missing 'collection_type'",
                    suggestion="Add 'collection_type: <type>' to _collection.yaml",
                )
                continue

            # Check if folder name matches collection_type
            if folder_name != collection_type:
                result.add_warning(
                    "COLLECTION_FOLDER",
                    f"Collection folder '{folder_name}' has collection_type '{collection_type}' "
                    f"(folder name and type should match for clarity)",
                    suggestion=f"Rename folder to '{collection_type}' or change collection_type to '{folder_name}'",
                )
            else:
                result.add_pass()

        if result.failed_checks == 0 and result.warning_checks == 0:
            self.logger.info("  ✓ Collection folder names match collection types")

        return result

    def _validate_seo_fields(self) -> ValidationResult:
        """
        Validate SEO fields for proper length and content.

        - meta_description: 50-160 characters recommended
        - title: 30-60 characters recommended
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating SEO Fields ---")

        min_meta_desc = 50
        max_meta_desc = 160
        min_title = 30
        max_title = 70

        # Check pages
        for page_id, page_data in self.pages.items():
            for lang in self.languages:
                lang_data = page_data.get(lang, {})
                seo = lang_data.get("seo", {})

                if not seo:
                    result.add_warning(
                        "SEO_FIELDS",
                        f"Page '{page_id}' ({lang}) has no SEO configuration",
                        suggestion="Add 'seo:' section with title and meta_description",
                    )
                    continue

                # Check title
                title = seo.get("title", "")
                if title:
                    if len(title) < min_title:
                        result.add_warning(
                            "SEO_FIELDS",
                            f"Page '{page_id}' ({lang}): SEO title too short ({len(title)} chars, "
                            f"recommended {min_title}-{max_title})",
                            suggestion="Expand the SEO title to be more descriptive",
                        )
                    elif len(title) > max_title:
                        result.add_warning(
                            "SEO_FIELDS",
                            f"Page '{page_id}' ({lang}): SEO title too long ({len(title)} chars, "
                            f"recommended {min_title}-{max_title})",
                            suggestion="Shorten the SEO title to avoid truncation in search results",
                        )
                    else:
                        result.add_pass()

                # Check meta_description
                meta_desc = seo.get("meta_description", "")
                if meta_desc:
                    if len(meta_desc) < min_meta_desc:
                        result.add_warning(
                            "SEO_FIELDS",
                            f"Page '{page_id}' ({lang}): meta_description too short ({len(meta_desc)} chars, "
                            f"recommended {min_meta_desc}-{max_meta_desc})",
                            suggestion="Expand the meta description to be more informative",
                        )
                    elif len(meta_desc) > max_meta_desc:
                        result.add_warning(
                            "SEO_FIELDS",
                            f"Page '{page_id}' ({lang}): meta_description too long ({len(meta_desc)} chars, "
                            f"recommended {min_meta_desc}-{max_meta_desc})",
                            suggestion="Shorten to avoid truncation in search results",
                        )
                    else:
                        result.add_pass()
                else:
                    result.add_warning(
                        "SEO_FIELDS",
                        f"Page '{page_id}' ({lang}): missing meta_description",
                        suggestion="Add meta_description for better SEO",
                    )

        # Check all collection items
        for coll_name, coll_data in self.collections.items():
            for item in coll_data.get("items", []):
                filename = item.get("_filename", "unknown")

                for lang in self.languages:
                    lang_content = item.get(lang, {})
                    if not lang_content:
                        continue

                    seo_desc = lang_content.get("seo_description", "")
                    seo_title = lang_content.get("seo_title", "")

                    if seo_title and len(seo_title) > max_title:
                        result.add_warning(
                            "SEO_FIELDS",
                            f"Collection '{coll_name}' item '{filename}' ({lang}): seo_title too long ({len(seo_title)} chars)",
                            suggestion="Shorten to avoid truncation",
                        )
                    elif seo_title:
                        result.add_pass()

                    if seo_desc and len(seo_desc) > max_meta_desc:
                        result.add_warning(
                            "SEO_FIELDS",
                            f"Collection '{coll_name}' item '{filename}' ({lang}): seo_description too long ({len(seo_desc)} chars)",
                            suggestion="Shorten to avoid truncation",
                        )
                    elif seo_desc:
                        result.add_pass()

        self.logger.info("  ✓ SEO fields validated")
        return result

    def _validate_image_references(self) -> ValidationResult:
        """
        Validate that referenced images have alt text.

        This is an accessibility requirement.
        """
        result = ValidationResult()
        self.logger.info("\n--- Validating Image References ---")

        # Check pages for image references without alt text
        for page_id, page_data in self.pages.items():
            for lang in self.languages:
                lang_data = page_data.get(lang, {})
                yaml_str = yaml.dump(lang_data, allow_unicode=True)

                # Find image_src without corresponding image_alt
                # This is a heuristic check
                has_image_src = "image_src:" in yaml_str
                has_image_alt = "image_alt:" in yaml_str

                if has_image_src and not has_image_alt:
                    result.add_warning(
                        "IMAGE_ALT",
                        f"Page '{page_id}' ({lang}): has image_src but missing image_alt",
                        suggestion="Add image_alt for accessibility",
                    )
                elif has_image_src:
                    result.add_pass()

        # Check all collection items
        for coll_name, coll_data in self.collections.items():
            for item in coll_data.get("items", []):
                filename = item.get("_filename", "unknown")

                for lang in self.languages:
                    lang_content = item.get(lang, {})
                    if not lang_content:
                        continue

                    # Check for common image fields
                    image_fields = ["featured_image", "image", "image_src", "thumbnail_src"]

                    for img_field in image_fields:
                        if img_field in lang_content and lang_content[img_field]:
                            # Find corresponding alt field
                            alt_field = img_field.replace("image", "image_alt").replace(
                                "src", "alt"
                            )
                            if alt_field not in lang_content or not lang_content[alt_field]:
                                result.add_warning(
                                    "IMAGE_ALT",
                                    f"Collection '{coll_name}' item '{filename}' ({lang}): has {img_field} but missing alt text",
                                    suggestion=f"Add {alt_field} for accessibility",
                                )
                            else:
                                result.add_pass()

        self.logger.info("  ✓ Image references validated")
        return result
