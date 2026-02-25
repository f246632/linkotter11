"""Resolution Engine - Transform configs into fully-resolved MODEL pages.

This module implements the core resolution logic that transforms raw PageConfig
objects into complete ResolvedPage objects. It handles:

- URL generation (all language variants, canonical, hreflang)
- Reference resolution (e.g., "john-doe" → full author object)
- JSON-LD generation (complete Schema.org structured data)
- Head tag generation (meta, OG, Twitter)
- Breadcrumb generation (virtual hierarchy per ADR-005)
- Navigation resolution (per-page navigation)
- Collection item resolution (recursive)
- Section data resolution (deep reference expansion)

Architecture Decision:
    Per PHASE-D-SPECIFICATION.md Section D.3.2:
    - All references must be resolved (no dangling string IDs)
    - All URLs must be generated (multilingual + hreflang)
    - All JSON-LD must be pre-generated
    - Output MODEL is 100% ready for framework adapters

Performance:
    - Page indexing for O(1) lookups
    - URL caching to avoid regeneration
    - JSON-LD caching for repeated patterns
    - Target: <100ms per page (cached)

Related:
    - model_schema.py: Defines ResolvedPage structure
    - config_models/: Input PageConfigFileStructure
    - ADR-005: URL flattening with virtual breadcrumbs
"""

from __future__ import annotations

import logging
from typing import Any

from src_py.config_models import PageConfigFileStructure, SiteConfigModel
from src_py.model_builder.model_schema import (
    ResolvedHead,
    ResolvedPage,
    ResolvedSection,
    ResolvedURL,
)

logger = logging.getLogger(__name__)

# Reference field names that should be resolved to full objects
REFERENCE_FIELDS = {
    "author",
    "category",
    "related",
    "parent",
    "related_posts",
    "related_pages",
}


class ResolutionEngine:
    """Resolves all references and generates complete MODEL pages.

    The Resolution Engine is the core of the MODEL compilation process. It takes
    validated configuration objects and produces fully-resolved pages ready for
    framework adapters to consume.

    Key Operations:
        - URL Resolution: Generate all language variants with canonical + hreflang
        - Reference Resolution: Expand string IDs to full objects
        - JSON-LD Generation: Create complete Schema.org structured data
        - Head Tag Generation: Generate all meta tags (OG, Twitter, etc.)
        - Breadcrumb Generation: Build navigation trail with virtual hierarchy
        - Navigation Resolution: Resolve page-specific navigation
        - Collection Resolution: Recursively resolve all collection items
        - Section Resolution: Deep resolve all section data

    Performance Optimizations:
        - Page indexing: O(1) page lookups by ID
        - URL caching: Avoid regenerating identical URLs
        - JSON-LD caching: Reuse common structured data patterns

    Example:
        >>> engine = ResolutionEngine(site_config, all_pages)
        >>> resolved_page = engine.resolve_page(page_config)
        >>> resolved_page.url.canonical
        'https://example.com/about/'
        >>> resolved_page.head.jsonld['@type']
        'WebPage'

    Attributes:
        site_config: Site-wide configuration
        pages: All page configurations
        page_index: Fast lookup dict (page_id → page)
        url_cache: Cached URL resolutions
        jsonld_cache: Cached JSON-LD structures
    """

    def __init__(self, site_config: SiteConfigModel, pages: list[PageConfigFileStructure]) -> None:
        """Initialize Resolution Engine with site config and all pages.

        Args:
            site_config: Site-wide configuration (domain, languages, etc.)
            pages: List of all page configurations to be resolved

        Raises:
            ValueError: If pages list is empty
            ValueError: If duplicate page_ids found
        """
        if not pages:
            raise ValueError("Pages list cannot be empty")

        self.site_config = site_config
        self.pages = pages
        self.page_index = self._build_page_index()
        self.url_cache: dict[str, ResolvedURL] = {}
        self.jsonld_cache: dict[str, dict[str, Any]] = {}

        logger.info(
            "ResolutionEngine initialized: %d pages, %d languages",
            len(pages),
            len(site_config.languages),
        )

    def resolve_page(self, page: PageConfigFileStructure) -> ResolvedPage:
        """Fully resolve a single page into complete ResolvedPage.

        This is the main entry point for page resolution. It orchestrates all
        resolution operations and returns a complete ResolvedPage with:
        - All URLs generated
        - All references resolved
        - All JSON-LD generated
        - All meta tags generated
        - Breadcrumbs built
        - Navigation resolved
        - Collection items resolved (if collection)

        Args:
            page: Page configuration to resolve

        Returns:
            Complete ResolvedPage ready for MODEL

        Raises:
            ValueError: If page is invalid or missing required fields
            KeyError: If referenced pages not found (should be caught by precompiler)
        """
        logger.debug("Resolving page: %s", page.page_id)

        # Determine page type
        page_type: str = (
            "collection"
            if hasattr(page, "collection_type") and page.collection_type is not None
            else "regular"
        )

        # Resolve all components
        url = self._resolve_urls(page)
        head = self._resolve_head(page)
        sections = self._resolve_sections(page)
        breadcrumbs = self._generate_breadcrumbs(page)
        navigation = self._resolve_navigation(page)

        # Resolve collection items if collection page
        collection_items = None
        collection_metadata = None
        if page_type == "collection":
            collection_items = self._resolve_collection_items(page)
            collection_metadata = self._resolve_collection_metadata(page)

        resolved = ResolvedPage(
            id=page.page_id,
            type=page_type,  # type: ignore[arg-type]
            url=url,
            head=head,
            sections=sections,
            breadcrumbs=breadcrumbs,
            navigation=navigation,
            collection_items=collection_items,
            collection_metadata=collection_metadata,
        )

        logger.debug("Page resolved successfully: %s", page.page_id)
        return resolved

    # =========================================================================
    # CORE INFRASTRUCTURE
    # =========================================================================

    def _build_page_index(self) -> dict[str, PageConfigFileStructure]:
        """Build page_id → page lookup index for O(1) access.

        Creates a dictionary mapping page IDs to PageConfig objects for fast
        lookups during reference resolution. Also validates for duplicate IDs.

        Returns:
            Dictionary mapping page_id to PageConfigFileStructure

        Raises:
            ValueError: If duplicate page_ids found
        """
        index: dict[str, PageConfigFileStructure] = {}

        for page in self.pages:
            if page.page_id in index:
                raise ValueError(
                    f"Duplicate page_id found: '{page.page_id}'. "
                    f"Each page must have a unique page_id."
                )
            index[page.page_id] = page

        logger.debug("Page index built: %d pages indexed", len(index))
        return index

    def _find_page_by_id(self, page_id: str) -> PageConfigFileStructure | None:
        """Find page by ID using index (O(1) lookup).

        Args:
            page_id: Unique page identifier to find

        Returns:
            PageConfigFileStructure if found, None otherwise
        """
        return self.page_index.get(page_id)

    def _is_reference_field(self, field_name: str) -> bool:
        """Check if field name represents a reference that should be resolved.

        Reference fields contain page IDs as strings that should be expanded
        to full page objects. Common examples: author, category, related, parent.

        Args:
            field_name: Name of the field to check

        Returns:
            True if field is a reference field, False otherwise

        Example:
            >>> engine._is_reference_field("author")
            True
            >>> engine._is_reference_field("title")
            False
        """
        return field_name.lower() in REFERENCE_FIELDS

    def _page_to_dict(self, page: PageConfigFileStructure) -> dict[str, Any]:
        """Convert PageConfigFileStructure to dictionary for reference embedding.

        Extracts relevant fields from a page that are useful when the page
        is referenced from another page (e.g., author pages, related posts).

        Fields extracted:
        - page_id: Unique identifier
        - title: Title per language (from seo.title)
        - slug: Slug per language
        - url: Resolved URL per language
        - collection_type: If page is a collection
        - schema_type: Schema.org type for collection items
        - is_conversion_page: If page is a conversion endpoint

        Args:
            page: Page configuration to convert

        Returns:
            Dictionary with relevant page fields

        Example:
            >>> author_page = engine._find_page_by_id("john_doe")
            >>> author_dict = engine._page_to_dict(author_page)
            >>> author_dict["page_id"]
            'john_doe'
            >>> author_dict["title"]["en"]
            'John Doe'
            >>> author_dict["url"]["en"]
            '/en/john-doe/'
        """
        result: dict[str, Any] = {"page_id": page.page_id}

        # Extract language-specific content
        titles: dict[str, str] = {}
        slugs: dict[str, str | None] = {}

        for lang in self.site_config.languages:
            lang_code = lang.code
            lang_content = getattr(page, lang_code, None)

            if lang_content is None:
                logger.warning(
                    "Page '%s' missing content for language '%s' during reference resolution",
                    page.page_id,
                    lang_code,
                )
                continue

            # Extract title from SEO (handle both dict and object)
            if isinstance(lang_content, dict):
                seo = lang_content.get("seo", {})
                if seo and isinstance(seo, dict):
                    titles[lang_code] = seo.get("title")
                elif hasattr(seo, "title"):
                    titles[lang_code] = seo.title
                slugs[lang_code] = lang_content.get("slug")
            else:
                if hasattr(lang_content, "seo") and lang_content.seo:
                    titles[lang_code] = lang_content.seo.title
                if hasattr(lang_content, "slug"):
                    slugs[lang_code] = lang_content.slug

        result["title"] = titles
        result["slug"] = slugs

        # Resolve URLs for this page
        url_data = self._resolve_urls(page)
        result["url"] = url_data.path

        # Include optional collection fields if present
        if hasattr(page, "collection_type") and page.collection_type:
            result["collection_type"] = page.collection_type

        if hasattr(page, "schema_type") and page.schema_type:
            result["schema_type"] = page.schema_type

        # Include conversion page flag if set
        if hasattr(page, "is_conversion_page") and page.is_conversion_page:
            result["is_conversion_page"] = True

        return result

    # =========================================================================
    # URL RESOLUTION
    # =========================================================================

    def _resolve_urls(self, page: PageConfigFileStructure) -> ResolvedURL:
        """Generate all URL variants for page (with caching).

        Generates URLs following ADR-005 (URL Flattening):
        - Default language: /slug/
        - Other languages: /lang/slug/
        - Collection items: FLATTENED to L1 (/post-slug/ not /blog/post-slug/)
        - Homepage: / (default lang) or /lang/ (other langs)
        - Canonical: Always default language URL
        - Hreflang: All language variants

        Slug Extraction:
            Extracts slug from language-specific page content (page.<lang_code>.slug).
            Handles empty slugs (homepage), None values, and multilingual variations.

        Args:
            page: Page configuration with language-specific content

        Returns:
            ResolvedURL with all variants (paths, canonical, hreflang)

        Raises:
            ValueError: If page missing content for required language

        Example:
            >>> # Regular page
            >>> url = engine._resolve_urls(about_page)
            >>> url.path
            {'en': '/about/', 'sl': '/o-nas/'}
            >>> url.canonical
            'https://example.com/about/'

            >>> # Homepage
            >>> url = engine._resolve_urls(home_page)
            >>> url.path
            {'en': '/', 'sl': '/sl/'}

            >>> # Collection item (flattened per ADR-005)
            >>> url = engine._resolve_urls(blog_post)
            >>> url.path
            {'en': '/my-post/', 'sl': '/moj-post/'}
        """
        # Check cache first
        cache_key = f"url:{page.page_id}"
        if cache_key in self.url_cache:
            return self.url_cache[cache_key]

        paths: dict[str, str] = {}
        hreflang: list[dict[str, str]] = []

        # Default language is first in list (per site config validation)
        default_lang_code = self.site_config.languages[0].code

        # Check if this is homepage
        is_homepage = getattr(page, "is_home", False)

        # Generate path per language
        for lang in self.site_config.languages:
            lang_code = lang.code

            # Get language-specific content
            lang_content = getattr(page, lang_code, None)
            if lang_content is None:
                raise ValueError(
                    f"Page '{page.page_id}' missing content for language '{lang_code}'"
                )

            # Extract slug from language content (handle both dict and object)
            # Note: Some pages may have dict content if validation failed
            if isinstance(lang_content, dict):
                slug = lang_content.get("slug")
            else:
                slug = lang_content.slug

            # Handle homepage (empty slug)
            if is_homepage or slug is None or slug == "":
                if lang_code == default_lang_code:
                    path = "/"
                else:
                    path = f"/{lang_code}/"
            else:
                # Regular page or collection item (ADR-005: flattened to L1)
                slug_clean = slug.strip("/")
                if lang_code == default_lang_code:
                    path = f"/{slug_clean}/"
                else:
                    path = f"/{lang_code}/{slug_clean}/"

            paths[lang_code] = path
            # Construct full URL, avoiding double slashes for homepage
            domain = str(self.site_config.site_domain).rstrip("/")
            full_url = f"{domain}{path}"
            hreflang.append({"lang": lang_code, "url": full_url})

        # Canonical is always default language
        domain = str(self.site_config.site_domain).rstrip("/")
        canonical = f"{domain}{paths[default_lang_code]}"

        resolved_url = ResolvedURL(path=paths, canonical=canonical, hreflang=hreflang)

        # Cache and return
        self.url_cache[cache_key] = resolved_url
        logger.debug("URL resolved for page '%s': canonical=%s", page.page_id, canonical)
        return resolved_url

    # =========================================================================
    # HEAD TAG GENERATION
    # =========================================================================

    def _resolve_head(self, page: PageConfigFileStructure) -> ResolvedHead:
        """Generate complete head tags and metadata.

        Generates all HTML head content:
        - Title tags (per language)
        - Meta tags (description, keywords)
        - Open Graph tags (per language)
        - Twitter Card tags (per language)
        - JSON-LD structured data
        - Canonical URL
        - Hreflang tags

        Args:
            page: Page configuration

        Returns:
            ResolvedHead with all head content

        Example:
            >>> head = engine._resolve_head(about_page)
            >>> head.title["en"]
            'About Us - ACME Corp'
            >>> head.og["en"]["og:title"]
            'About Us'
            >>> head.twitter["en"]["twitter:card"]
            'summary_large_image'
        """
        url_data = self._resolve_urls(page)

        # Extract titles and metadata per language
        titles: dict[str, str] = {}
        meta_tags: list[dict[str, str]] = []
        og_tags: dict[str, dict[str, str]] = {}
        twitter_tags: dict[str, dict[str, str]] = {}

        for lang in self.site_config.languages:
            lang_code = lang.code
            lang_content = getattr(page, lang_code, None)

            # Get SEO content (handle both dict and object)
            seo = None
            if lang_content is None:
                logger.warning(
                    "Page '%s' missing content for language '%s'",
                    page.page_id,
                    lang_code,
                )
                continue
            elif isinstance(lang_content, dict):
                seo = lang_content.get("seo")
            elif hasattr(lang_content, "seo"):
                seo = lang_content.seo

            if seo is None:
                logger.warning(
                    "Page '%s' missing SEO content for language '%s'",
                    page.page_id,
                    lang_code,
                )
                continue

            # Extract title and meta description (handle both dict and object)
            if isinstance(seo, dict):
                title = seo.get("title")
                meta_description = seo.get("meta_description")
                keywords = seo.get("keywords", [])
                og_title = seo.get("og_title", title)
                og_description = seo.get("og_description", meta_description)
            else:
                title = seo.title
                meta_description = seo.meta_description
                keywords = seo.keywords if hasattr(seo, "keywords") else []
                og_title = seo.og_title if hasattr(seo, "og_title") and seo.og_title else title
                og_description = (
                    seo.og_description
                    if hasattr(seo, "og_description") and seo.og_description
                    else meta_description
                )

            titles[lang_code] = title or page.page_id

            # Generate meta description tag
            if meta_description:
                meta_tags.append(
                    {
                        "name": "description",
                        "content": meta_description,
                        "lang": lang_code,
                    }
                )

            # Generate keywords meta tag if present
            if keywords:
                keywords_str = ", ".join(keywords) if isinstance(keywords, list) else keywords
                meta_tags.append(
                    {
                        "name": "keywords",
                        "content": keywords_str,
                        "lang": lang_code,
                    }
                )

            # Generate Open Graph tags
            if isinstance(seo, dict):
                og_type = seo.get("og_type", "website")
                has_og_image = seo.get("has_og_image", False)
                image_file_extension = seo.get("image_file_extension", "jpg")
                og_images_override = seo.get("og_images_override", [])
                twitter_card = seo.get("twitter_card", "summary_large_image")
                twitter_title = seo.get("twitter_title", og_title)
                twitter_description = seo.get("twitter_description", og_description)
                twitter_creator_username = seo.get("twitter_creator_username")
            else:
                og_type = seo.og_type if hasattr(seo, "og_type") else "website"
                has_og_image = seo.has_og_image if hasattr(seo, "has_og_image") else False
                image_file_extension = (
                    seo.image_file_extension if hasattr(seo, "image_file_extension") else "jpg"
                )
                og_images_override = (
                    seo.og_images_override if hasattr(seo, "og_images_override") else []
                )
                twitter_card = (
                    seo.twitter_card if hasattr(seo, "twitter_card") else "summary_large_image"
                )
                twitter_title = (
                    seo.twitter_title
                    if hasattr(seo, "twitter_title") and seo.twitter_title
                    else og_title
                )
                twitter_description = (
                    seo.twitter_description
                    if hasattr(seo, "twitter_description") and seo.twitter_description
                    else og_description
                )
                twitter_creator_username = (
                    seo.twitter_creator_username
                    if hasattr(seo, "twitter_creator_username")
                    else None
                )

            og_tags[lang_code] = {
                "og:title": og_title or page.page_id,
                "og:url": url_data.path[lang_code],
                "og:type": og_type,
            }

            # Only add description if it's not None
            if og_description:
                og_tags[lang_code]["og:description"] = og_description

            # Add og:locale if provided
            if lang.og_locale:
                og_tags[lang_code]["og:locale"] = lang.og_locale

            # Add OG image if configured
            if has_og_image:
                # Use auto-generated image path
                og_tags[lang_code]["og:image"] = (
                    f"/assets/images/og/{page.page_id}-{lang_code}.{image_file_extension}"
                )

            # Add custom OG images if provided
            if og_images_override:
                # Use first override image
                if isinstance(og_images_override[0], dict):
                    url = og_images_override[0].get("url")
                    if url:
                        og_tags[lang_code]["og:image"] = url
                else:
                    og_tags[lang_code]["og:image"] = og_images_override[0].url

            # Generate Twitter Card tags
            twitter_tags[lang_code] = {
                "twitter:card": twitter_card,
                "twitter:title": twitter_title or page.page_id,
            }

            # Only add description if it's not None
            if twitter_description:
                twitter_tags[lang_code]["twitter:description"] = twitter_description

            # Add Twitter creator if provided
            if twitter_creator_username:
                twitter_tags[lang_code]["twitter:creator"] = twitter_creator_username

            # Add Twitter image if configured
            if hasattr(seo, "has_twitter_large_image") and seo.has_twitter_large_image:
                ext = seo.image_file_extension if hasattr(seo, "image_file_extension") else "jpg"
                twitter_tags[lang_code]["twitter:image"] = (
                    f"/assets/images/twitter/{page.page_id}-{lang_code}.{ext}"
                )

            # Add custom Twitter images if provided
            if hasattr(seo, "twitter_images_override") and seo.twitter_images_override:
                twitter_tags[lang_code]["twitter:image"] = seo.twitter_images_override[0].url

        # Generate JSON-LD structured data
        jsonld = self._generate_jsonld(page)

        return ResolvedHead(
            title=titles,
            meta=meta_tags,
            jsonld=jsonld,
            canonical=url_data.canonical,
            hreflang=url_data.hreflang,
            og=og_tags,
            twitter=twitter_tags,
        )

    # =========================================================================
    # JSON-LD GENERATION
    # =========================================================================

    def _generate_jsonld(self, page: PageConfigFileStructure) -> dict[str, Any]:
        """Generate complete Schema.org JSON-LD structured data.

        Generates JSON-LD with:
        - Page type (@type from config or WebPage default)
        - Basic properties (name, url, description)
        - Breadcrumb structured data
        - Page-specific schema properties
        - Publisher/author information

        Args:
            page: Page configuration

        Returns:
            Complete JSON-LD dictionary

        Example:
            >>> jsonld = engine._generate_jsonld(blog_post)
            >>> jsonld["@type"]
            'BlogPosting'
            >>> jsonld["headline"]
            'My Blog Post Title'
            >>> jsonld["publisher"]["name"]
            'ACME Corp'
        """
        url_data = self._resolve_urls(page)

        # Get default language content for title and description
        default_lang_code = self.site_config.languages[0].code
        default_lang_content = getattr(page, default_lang_code, None)

        # Get SEO content (handle both dict and object)
        seo = None
        if default_lang_content is None:
            logger.warning(
                "Page '%s' missing default language content for JSON-LD generation",
                page.page_id,
            )
            # Return minimal schema
            return {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "url": url_data.canonical,
            }
        elif isinstance(default_lang_content, dict):
            seo = default_lang_content.get("seo")
        elif hasattr(default_lang_content, "seo"):
            seo = default_lang_content.seo

        if seo is None:
            logger.warning(
                "Page '%s' missing SEO for JSON-LD generation",
                page.page_id,
            )
            # Return minimal schema
            return {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "url": url_data.canonical,
            }

        # Determine schema type
        # Collection pages (with collection_type) are CollectionPage
        if hasattr(page, "collection_type") and page.collection_type:
            schema_type = "CollectionPage"
        # Check if schema_type was explicitly provided (in model_fields_set)
        elif "schema_type" in page.model_fields_set:
            # Use the explicitly set schema_type
            schema_type = page.schema_type
        # Otherwise default to WebPage for regular pages
        else:
            schema_type = "WebPage"

        # Build base schema
        jsonld: dict[str, Any] = {
            "@context": "https://schema.org",
            "@type": schema_type,
            "url": url_data.canonical,
        }

        # Extract title and description (handle both dict and object)
        if isinstance(seo, dict):
            title = seo.get("title")
            meta_description = seo.get("meta_description")
        else:
            title = seo.title
            meta_description = seo.meta_description

        # Add name/headline (different fields for different types)
        if schema_type in ["BlogPosting", "Article", "NewsArticle", "ScholarlyArticle"]:
            jsonld["headline"] = title
        else:
            jsonld["name"] = title

        # Add description
        jsonld["description"] = meta_description

        # Add inLanguage
        jsonld["inLanguage"] = default_lang_code

        # Add publisher if site_identity is configured
        if hasattr(self.site_config, "site_identity") and self.site_config.site_identity:
            identity = self.site_config.site_identity
            publisher: dict[str, Any] = {
                "@type": identity.type if hasattr(identity, "type") else "Organization",
                "name": identity.name if hasattr(identity, "name") else self.site_config.site_name,
            }

            # Add logo if available
            if hasattr(identity, "logo_url") and identity.logo_url:
                publisher["logo"] = {
                    "@type": "ImageObject",
                    "url": str(identity.logo_url),
                }
            elif hasattr(self.site_config, "logo_url") and self.site_config.logo_url:
                publisher["logo"] = {
                    "@type": "ImageObject",
                    "url": str(self.site_config.logo_url),
                }

            # Add sameAs for social profiles
            if hasattr(identity, "same_as") and identity.same_as:
                publisher["sameAs"] = identity.same_as

            jsonld["publisher"] = publisher

            # For articles, also add author (same as publisher for now)
            if schema_type in ["BlogPosting", "Article", "NewsArticle", "ScholarlyArticle"]:
                jsonld["author"] = publisher

        # Add datePublished and dateModified for articles
        if schema_type in ["BlogPosting", "Article", "NewsArticle", "ScholarlyArticle"]:
            # These would come from page metadata if available
            # For now, we'll add placeholders that can be filled by the precompiler
            if hasattr(page, "date_published"):
                jsonld["datePublished"] = page.date_published
            if hasattr(page, "date_modified"):
                jsonld["dateModified"] = page.date_modified

        # Add breadcrumb schema
        breadcrumbs = self._generate_breadcrumb_schema(page)
        if breadcrumbs:
            jsonld["breadcrumb"] = breadcrumbs

        # Add image if OG image is configured
        if hasattr(seo, "has_og_image") and seo.has_og_image:
            ext = seo.image_file_extension if hasattr(seo, "image_file_extension") else "jpg"
            image_url = f"/assets/images/og/{page.page_id}-{default_lang_code}.{ext}"
            jsonld["image"] = {
                "@type": "ImageObject",
                "url": image_url,
            }
        elif hasattr(seo, "og_images_override") and seo.og_images_override:
            jsonld["image"] = {
                "@type": "ImageObject",
                "url": seo.og_images_override[0].url,
            }

        # Add custom structured data if provided
        if hasattr(seo, "structured_data_extra") and seo.structured_data_extra:
            # Merge custom properties into jsonld
            for extra_prop in seo.structured_data_extra:
                if isinstance(extra_prop, dict):
                    # If it's a complete object with @type, add to @graph
                    if "@type" in extra_prop:
                        if "@graph" not in jsonld:
                            # Convert single object to graph
                            main_obj = jsonld.copy()
                            jsonld = {
                                "@context": "https://schema.org",
                                "@graph": [main_obj, extra_prop],
                            }
                        else:
                            jsonld["@graph"].append(extra_prop)
                    else:
                        # Merge properties into main object
                        jsonld.update(extra_prop)

        return jsonld

    def _generate_breadcrumb_schema(self, page: PageConfigFileStructure) -> dict[str, Any] | None:
        """Generate Schema.org BreadcrumbList structured data.

        Creates breadcrumb schema that matches the breadcrumb trail shown in UI.
        Uses default language for breadcrumb names.

        Args:
            page: Page configuration

        Returns:
            BreadcrumbList schema dict, or None if only one item (no breadcrumbs needed)

        Example:
            >>> breadcrumbs = engine._generate_breadcrumb_schema(blog_post)
            >>> breadcrumbs["@type"]
            'BreadcrumbList'
            >>> len(breadcrumbs["itemListElement"])
            3
        """
        breadcrumbs = self._generate_breadcrumbs(page)

        # Only generate schema if we have more than 1 breadcrumb
        # (1 breadcrumb = just current page, no trail)
        if len(breadcrumbs) <= 1:
            return None

        default_lang_code = self.site_config.languages[0].code

        items: list[dict[str, Any]] = []

        for position, crumb in enumerate(breadcrumbs, start=1):
            # Extract label for default language
            if isinstance(crumb["label"], dict):
                label = crumb["label"].get(default_lang_code, crumb["label"].get("en", ""))
            else:
                label = str(crumb["label"])

            # Build item
            item: dict[str, Any] = {
                "@type": "ListItem",
                "position": position,
                "name": label,
            }

            # Add URL if present (current page has no URL)
            if crumb["url"]:
                # Convert relative URL to absolute
                if crumb["url"].startswith("/"):
                    domain = str(self.site_config.site_domain).rstrip("/")
                    item["item"] = f"{domain}{crumb['url']}"
                else:
                    item["item"] = crumb["url"]

            items.append(item)

        return {
            "@type": "BreadcrumbList",
            "itemListElement": items,
        }

    # =========================================================================
    # SECTION RESOLUTION
    # =========================================================================

    def _resolve_sections(self, page: PageConfigFileStructure) -> list[ResolvedSection]:
        """Resolve all sections on page with deep reference resolution.

        Iterates through all page sections and:
        1. Deep resolves all references in section data
        2. Generates section-specific JSON-LD if applicable
        3. Handles multilingual content

        Args:
            page: Page configuration

        Returns:
            List of ResolvedSection objects

        Example:
            >>> sections = engine._resolve_sections(about_page)
            >>> sections[0].type
            'hero'
            >>> sections[0].data["title"]["en"]
            'About Us'
            >>> sections[0].data["author"]["name"]
            'John Doe'
        """
        resolved_sections: list[ResolvedSection] = []

        # Get sections from default language (they should be consistent across languages)
        default_lang_code = self.site_config.languages[0].code
        default_lang_content = getattr(page, default_lang_code, None)

        # Get sections (handle both dict and object)
        sections = None
        if default_lang_content is None:
            logger.debug("Page '%s' has no content to resolve", page.page_id)
            return []
        elif isinstance(default_lang_content, dict):
            sections = default_lang_content.get("sections", [])
        elif hasattr(default_lang_content, "sections"):
            sections = default_lang_content.sections

        if not sections:
            logger.debug("Page '%s' has no sections to resolve", page.page_id)
            return []

        # Process each section
        for section in sections:
            # Convert section content to dict for processing
            # The content is a Pydantic model, convert to dict
            section_data: dict[str, Any] = {}

            # Extract section attributes (handle both dict and object)
            if isinstance(section, dict):
                section_type = section.get("type")
                section_id = section.get("id")
                section_content = section.get("content", {})
                section_relevant_schemas = section.get("relevant_schemas")
            else:
                section_type = section.type
                section_id = section.id
                section_content = section.content
                section_relevant_schemas = (
                    section.relevant_schemas if hasattr(section, "relevant_schemas") else None
                )

            # Skip sections without type (invalid)
            if not section_type:
                logger.warning("Skipping section without type")
                continue

            # Add section type and id
            section_data["type"] = section_type
            section_data["id"] = section_id

            # Convert content to dict (all section content should be Pydantic models)
            if isinstance(section_content, dict):
                content_dict = section_content
            else:
                content_dict = section_content.model_dump()

            # Resolve all references in section content
            resolved_content = self._resolve_references_in_dict(content_dict)

            # Merge resolved content into section data
            section_data.update(resolved_content)

            # Generate section-specific JSON-LD if applicable
            schema_jsonld = None
            if section_relevant_schemas:
                schema_jsonld = self._generate_section_jsonld(
                    section_type, section_relevant_schemas, resolved_content
                )

            # Create ResolvedSection
            resolved_sections.append(
                ResolvedSection(
                    type=section_type,
                    data=section_data,
                    schema_jsonld=schema_jsonld,
                )
            )

        return resolved_sections

    def _generate_section_jsonld(
        self, section_type: str, relevant_schemas: list[str], content: dict[str, Any]
    ) -> dict[str, Any] | None:
        """Generate section-specific Schema.org JSON-LD.

        Creates structured data for sections that map to Schema.org types.
        For example, FAQ sections generate FAQPage schema.

        Args:
            section_type: Type of section (e.g., 'faq', 'pricing')
            relevant_schemas: List of Schema.org types for this section
            content: Resolved section content

        Returns:
            Schema.org JSON-LD dict, or None if no schema applicable

        Example:
            >>> jsonld = engine._generate_section_jsonld("faq", ["FAQPage"], content)
            >>> jsonld["@type"]
            'FAQPage'
        """
        if not relevant_schemas:
            return None

        # For now, return a basic placeholder
        # In a full implementation, this would generate specific schemas
        # based on section type and content (e.g., FAQPage, HowTo, etc.)

        # Use the first relevant schema as the primary type
        schema_type = relevant_schemas[0]

        return {
            "@context": "https://schema.org",
            "@type": schema_type,
            "name": content.get("title", section_type),
        }

    # =========================================================================
    # REFERENCE RESOLUTION
    # =========================================================================

    def _resolve_references_in_dict(self, data: dict[str, Any]) -> dict[str, Any]:
        """Recursively resolve all references in dictionary.

        Walks through dictionary structure and expands any reference fields
        from string IDs to full page objects. Handles:
        - Simple references: {"author": "john-doe"}
        - Nested references: {"section": {"author": "john-doe"}}
        - Array references: {"related": ["post-1", "post-2"]}

        Args:
            data: Dictionary potentially containing references

        Returns:
            Dictionary with all references resolved to full objects

        Example:
            >>> data = {"author": "john-doe", "title": "My Post"}
            >>> resolved = engine._resolve_references_in_dict(data)
            >>> resolved["author"]["name"]
            'John Doe'
            >>> resolved["title"]
            'My Post'
        """
        resolved: dict[str, Any] = {}

        for key, value in data.items():
            if isinstance(value, dict):
                # Recursively resolve nested dicts
                resolved[key] = self._resolve_references_in_dict(value)
            elif isinstance(value, list):
                # Check if this is an array of references
                if self._is_reference_field(key):
                    # Array of page IDs - resolve each one
                    resolved_items = []
                    for item in value:
                        if isinstance(item, str):
                            target_page = self._find_page_by_id(item)
                            if target_page:
                                resolved_items.append(self._page_to_dict(target_page))
                            else:
                                logger.warning(
                                    "Reference not found in array: %s (field: %s)",
                                    item,
                                    key,
                                )
                                resolved_items.append(
                                    {"_error": f"Reference '{item}' not found", "_ref": item}
                                )
                        elif isinstance(item, dict):
                            resolved_items.append(self._resolve_references_in_dict(item))
                        else:
                            resolved_items.append(item)
                    resolved[key] = resolved_items
                else:
                    # Regular array - recursively resolve dicts only
                    resolved[key] = [
                        self._resolve_references_in_dict(item) if isinstance(item, dict) else item
                        for item in value
                    ]
            elif self._is_reference_field(key) and isinstance(value, str):
                # This is a reference - resolve it
                target_page = self._find_page_by_id(value)
                if target_page:
                    # Convert page to dict with relevant fields
                    resolved[key] = self._page_to_dict(target_page)
                else:
                    # Reference not found (should have been caught by precompiler)
                    resolved[key] = {
                        "_error": f"Reference '{value}' not found",
                        "_ref": value,
                    }
                    logger.warning(
                        "Reference not found: %s (field: %s). "
                        "This should have been caught by precompiler.",
                        value,
                        key,
                    )
            else:
                # Regular value, pass through
                resolved[key] = value

        return resolved

    # =========================================================================
    # BREADCRUMB GENERATION
    # =========================================================================

    def _generate_breadcrumbs(self, page: PageConfigFileStructure) -> list[dict[str, Any]]:
        """Generate breadcrumb trail with virtual hierarchy.

        Per ADR-005, URLs are flat (/post-slug/) but breadcrumbs show
        hierarchical structure (Home > Blog > Category > Post).

        Breadcrumb structure:
        1. Home (always first)
        2. Parent collection (if collection item) - TODO: requires parent metadata
        3. Category (if has category) - TODO: requires category metadata
        4. Current page (no URL - active item)

        Args:
            page: Page configuration

        Returns:
            List of breadcrumb items with labels and URLs

        Example:
            >>> breadcrumbs = engine._generate_breadcrumbs(blog_post)
            >>> breadcrumbs[0]['label']
            {'en': 'Home', 'sl': 'Domov'}
            >>> breadcrumbs[1]['label']
            {'en': 'My Post', 'sl': 'Moja Objava'}
        """
        breadcrumbs: list[dict[str, Any]] = []

        # 1. Always start with Home
        home_page = self._find_home_page()
        if home_page:
            home_labels = self._extract_page_title_per_language(home_page)
            home_url = self._get_home_url()
            breadcrumbs.append({"label": home_labels, "url": home_url})
        else:
            # Fallback if no home page found
            default_lang = self.site_config.languages[0].code
            breadcrumbs.append(
                {
                    "label": {default_lang: "Home"},
                    "url": "/",
                }
            )

        # 2. TODO: Add parent collection if collection item
        # This requires parent_collection metadata to be added to PageConfigFileStructure
        # in a future enhancement. For now, skip this step.

        # 3. TODO: Add category if has category
        # This requires category metadata in collection items
        # in a future enhancement. For now, skip this step.

        # 4. Add current page (no URL - this is the active item)
        current_page_labels = self._extract_page_title_per_language(page)
        breadcrumbs.append({"label": current_page_labels, "url": None})

        return breadcrumbs

    def _find_home_page(self) -> PageConfigFileStructure | None:
        """Find the home page in the page index.

        Looks for a page with page_id='home' or the first page with empty slug
        in the default language.

        Returns:
            Home page configuration, or None if not found
        """
        # First try to find page with page_id='home'
        home_page = self._find_page_by_id("home")
        if home_page:
            return home_page

        # Fallback: find first page with empty slug
        default_lang_code = self.site_config.languages[0].code
        for page in self.pages:
            lang_content = getattr(page, default_lang_code, None)
            if lang_content:
                # Handle both dict and object
                if isinstance(lang_content, dict):
                    slug = lang_content.get("slug")
                else:
                    slug = lang_content.slug if hasattr(lang_content, "slug") else None

                if slug is None or slug == "":
                    return page

        return None

    def _extract_page_title_per_language(self, page: PageConfigFileStructure) -> dict[str, str]:
        """Extract page title for all languages.

        Args:
            page: Page configuration

        Returns:
            Dictionary mapping language codes to page titles
        """
        titles: dict[str, str] = {}

        for lang in self.site_config.languages:
            lang_content = getattr(page, lang.code, None)
            title = None

            # Extract title (handle both dict and object)
            if lang_content:
                if isinstance(lang_content, dict):
                    seo = lang_content.get("seo")
                    if seo:
                        title = (
                            seo.get("title")
                            if isinstance(seo, dict)
                            else (seo.title if hasattr(seo, "title") else None)
                        )
                elif hasattr(lang_content, "seo") and lang_content.seo:
                    title = lang_content.seo.title

            # Fallback to page_id if no title found
            titles[lang.code] = title if title else page.page_id

        return titles

    def _get_home_url(self) -> str:
        """Get the home page URL for the default language.

        Returns:
            Home URL (always "/" for default language)
        """
        return "/"

    # =========================================================================
    # NAVIGATION RESOLUTION
    # =========================================================================

    def _resolve_navigation(self, page: PageConfigFileStructure) -> dict[str, Any]:
        """Resolve navigation for this specific page.

        Phase D.2.3 - Navigation Architecture Overhaul (ADR-012)

        Resolution order:
        1. Check if page has navigation_override matching current route
        2. Check if page has direct navigation field (home.yaml)
        3. Fall back to home.yaml navigation
        4. Fall back to deprecated site_config navigation (with warning)

        Args:
            page: Page configuration

        Returns:
            Resolved navigation structure per language with mega menus

        Example:
            >>> nav = self._resolve_navigation(page)
            >>> nav['en']['main'][0]['label']
            'Home'
            >>> nav['en']['main'][1]['mega_menu_enabled']
            True
        """
        # Get all supported languages
        languages = [lang.code for lang in self.site_config.languages]

        # Resolve navigation for each language
        result: dict[str, Any] = {}

        for lang_code in languages:
            result[lang_code] = self._resolve_navigation_for_page(page, lang_code)

        return result

    def _resolve_navigation_for_page(
        self, page: PageConfigFileStructure, lang_code: str
    ) -> dict[str, Any]:
        """Resolve navigation for a specific page and language.

        Resolution order:
        1. Check if page has navigation_override matching current route
        2. Check if page has direct navigation field (home.yaml)
        3. Fall back to home page navigation
        4. Fall back to deprecated site_config navigation (with warning)

        Args:
            page: Page configuration
            lang_code: ISO 639-1 language code

        Returns:
            Resolved navigation dict with language-specific labels

        Example:
            >>> nav = self._resolve_navigation_for_page(page, 'en')
            >>> nav['main'][0]
            {'label': 'Home', 'href': '/', 'mega_menu_enabled': False}
        """
        # Get page URL for route pattern matching
        page_urls = self._resolve_urls(page)
        page_url = page_urls.path.get(lang_code, "/")

        # 1. Check for navigation override matching this route
        if page.navigation_override:
            pattern = page.navigation_override.route_pattern
            if self._route_matches_pattern(page_url, pattern):
                logger.debug(
                    f"Using navigation override for page {page.page_id} "
                    f"(pattern: {pattern}, url: {page_url})"
                )
                return self._extract_nav_for_language(
                    page.navigation_override.navigation.model_dump(), lang_code
                )

        # 2. Check for direct navigation field (typically home.yaml)
        if page.navigation:
            logger.debug(f"Using direct navigation for page {page.page_id}")
            return self._extract_nav_for_language(page.navigation.model_dump(), lang_code)

        # 3. Fall back to home page navigation
        home_page = self._find_home_page()
        if home_page and home_page.navigation:
            logger.debug(f"Using home page navigation for page {page.page_id}")
            return self._extract_nav_for_language(home_page.navigation.model_dump(), lang_code)

        # 4. Fall back to deprecated site_config navigation (with warning)
        if hasattr(self.site_config, "global_nav_links") and self.site_config.global_nav_links:
            logger.warning(
                f"Using deprecated global_nav_links for page {page.page_id}. "
                "Please migrate to new navigation system (ADR-012)."
            )
            return self._convert_legacy_nav(self.site_config.global_nav_links, lang_code)

        # No navigation found
        logger.info(f"No navigation found for page {page.page_id}, returning empty")
        return {"main": [], "footer": [], "cta_button": None}

    def _extract_nav_for_language(
        self, navigation: dict[str, Any], lang_code: str
    ) -> dict[str, Any]:
        """Extract language-specific navigation labels.

        Transforms multilingual navigation into single-language version
        by extracting labels for the specified language.

        Args:
            navigation: Multilingual navigation dict
            lang_code: Language code to extract

        Returns:
            Single-language navigation dict with 'main', 'footer', and 'cta_button' keys

        Example:
            Input:
                {'main': [{'label': {'en': 'Home', 'sl': 'Domov'}, 'href': '/'}]}
            Output (en):
                {'main': [{'label': 'Home', 'href': '/'}], 'footer': [], 'cta_button': None}
        """
        result: dict[str, Any] = {
            "main": [],
            "footer": [],
            "cta_button": None,
        }

        for section in ["main", "footer", "mobile"]:
            if section in navigation and navigation[section]:
                result[section] = self._extract_nav_items_for_lang(navigation[section], lang_code)
            elif section in ["main", "footer"]:
                # Ensure main and footer always exist (even if empty)
                result[section] = []

        if "cta_button" in navigation and navigation["cta_button"]:
            result["cta_button"] = self._extract_button_for_lang(
                navigation["cta_button"], lang_code
            )

        return result

    def _extract_nav_items_for_lang(
        self, items: list[dict[str, Any]], lang_code: str
    ) -> list[dict[str, Any]]:
        """Recursively extract language-specific labels from nav items.

        Args:
            items: List of navigation items (multilingual)
            lang_code: Language code to extract

        Returns:
            List of nav items with extracted labels

        Example:
            >>> items = [
            ...     {
            ...         'label': {'en': 'Services', 'sl': 'Storitve'},
            ...         'href': '/services/',
            ...         'mega_menu_enabled': True,
            ...         'mega_menu': {...}
            ...     }
            ... ]
            >>> result = self._extract_nav_items_for_lang(items, 'en')
            >>> result[0]['label']
            'Services'
        """
        result = []

        for item in items:
            nav_item: dict[str, Any] = {
                "label": item["label"].get(lang_code, item["label"].get("en", "")),
                "href": item.get("href", "/"),
                "mega_menu_enabled": item.get("mega_menu_enabled", False),
                "keep_as_link": item.get("keep_as_link", True),
                "icon": item.get("icon"),
                "external": item.get("external", False),
            }

            # Extract badge if present
            if "badge" in item and item["badge"]:
                nav_item["badge"] = item["badge"].get(lang_code)

            # Recursively resolve mega menu
            if nav_item["mega_menu_enabled"] and "mega_menu" in item and item["mega_menu"]:
                nav_item["mega_menu"] = self._extract_mega_menu_for_lang(
                    item["mega_menu"], lang_code
                )

            result.append(nav_item)

        return result

    def _extract_mega_menu_for_lang(
        self, mega_menu: dict[str, Any], lang_code: str
    ) -> dict[str, Any]:
        """Extract language-specific mega menu structure.

        Args:
            mega_menu: Multilingual mega menu dict
            lang_code: Language code to extract

        Returns:
            Single-language mega menu dict

        Example:
            >>> mega_menu = {
            ...     'groups': [{
            ...         'title': {'en': 'Services', 'sl': 'Storitve'},
            ...         'items': [...]
            ...     }]
            ... }
            >>> result = self._extract_mega_menu_for_lang(mega_menu, 'en')
            >>> result['groups'][0]['title']
            'Services'
        """
        groups = []

        for group in mega_menu.get("groups", []):
            group_data: dict[str, Any] = {
                "title": group["title"].get(lang_code, group["title"].get("en", "")),
                "items": [],
            }

            # Extract items (with nested dropdowns)
            for item in group.get("items", []):
                item_data: dict[str, Any] = {
                    "label": item["label"].get(lang_code, item["label"].get("en", "")),
                    "href": item.get("href", "/"),
                    "icon": item.get("icon"),
                }

                # Optional description
                if "description" in item and item["description"]:
                    item_data["description"] = item["description"].get(lang_code)

                # Nested dropdown (level 2)
                if "dropdown" in item and item["dropdown"]:
                    item_data["dropdown"] = [
                        {
                            "label": dd_item["label"].get(
                                lang_code, dd_item["label"].get("en", "")
                            ),
                            "href": dd_item.get("href", "/"),
                            "description": dd_item.get("description", {}).get(lang_code)
                            if dd_item.get("description")
                            else None,
                            "icon": dd_item.get("icon"),
                        }
                        for dd_item in item["dropdown"]
                    ]

                group_data["items"].append(item_data)

            # Extract CTA button
            if "button" in group and group["button"]:
                group_data["button"] = self._extract_button_for_lang(group["button"], lang_code)

            groups.append(group_data)

        return {"groups": groups, "layout": mega_menu.get("layout", "columns")}

    def _extract_button_for_lang(
        self, button: dict[str, Any] | None, lang_code: str
    ) -> dict[str, Any] | None:
        """Extract language-specific CTA button.

        Args:
            button: Multilingual button dict (or None)
            lang_code: Language code to extract

        Returns:
            Single-language button dict or None if button is None

        Example:
            >>> button = {
            ...     'text': {'en': 'Get Started', 'sl': 'Začni'},
            ...     'href': '/contact/',
            ...     'type': 'primary'
            ... }
            >>> result = self._extract_button_for_lang(button, 'en')
            >>> result['text']
            'Get Started'
        """
        if button is None:
            return None

        return {
            "text": button["text"].get(lang_code, button["text"].get("en", "")),
            "href": button.get("href", "/"),
            "type": button.get("type", "primary"),
            "icon": button.get("icon"),
        }

    def _route_matches_pattern(self, route: str, pattern: str) -> bool:
        """Check if route matches pattern (supports wildcards).

        Uses fnmatch-style pattern matching with wildcard support.

        Args:
            route: Route path to check (e.g., '/blog/post-1/')
            pattern: Pattern with wildcard (e.g., '/blog/*')

        Returns:
            True if route matches pattern

        Examples:
            >>> self._route_matches_pattern('/blog/post-1/', '/blog/*')
            True
            >>> self._route_matches_pattern('/services/seo/', '/services/*')
            True
            >>> self._route_matches_pattern('/about/', '/blog/*')
            False
        """
        import fnmatch

        return fnmatch.fnmatch(route, pattern)

    def _convert_legacy_nav(
        self, legacy_nav: dict[str, dict[str, Any]], lang_code: str
    ) -> dict[str, Any]:
        """Convert old navigation format to new format (backward compatibility).

        Converts deprecated global_nav_links to new navigation structure
        for backward compatibility during migration period.

        Args:
            legacy_nav: Old global_nav_links dict
            lang_code: Language code to extract

        Returns:
            New navigation format dict

        Example:
            >>> legacy = {
            ...     'en': {'home': 'home', 'about': 'about'}
            ... }
            >>> result = self._convert_legacy_nav(legacy, 'en')
            >>> result['main'][0]
            {'label': 'home', 'href': '/home/', 'mega_menu_enabled': False, ...}
        """
        # Get nav links for this language
        nav_links = legacy_nav.get(lang_code, {})

        main_items = []
        for label, link_data in nav_links.items():
            # Handle both simple string and NavLinkItemConfig format
            if isinstance(link_data, str):
                # Simple format: 'home': 'home'
                main_items.append(
                    {
                        "label": label,
                        "href": f"/{link_data}/",
                        "mega_menu_enabled": False,
                        "keep_as_link": True,
                        "external": False,
                        "icon": None,
                        "badge": None,
                    }
                )
            elif isinstance(link_data, dict):
                # Detailed format with label/text and href/page_id
                # Check for 'label' first (new), then 'text' (old), then fallback to key name
                item_label = link_data.get("label", link_data.get("text", label))
                # Check for 'href' first, then 'page_id'
                item_href = link_data.get("href", f"/{link_data.get('page_id', label)}/")
                main_items.append(
                    {
                        "label": item_label,
                        "href": item_href,
                        "mega_menu_enabled": False,
                        "keep_as_link": True,
                        "external": False,
                        "icon": None,
                        "badge": None,
                    }
                )

        return {"main": main_items, "footer": [], "cta_button": None}

    # =========================================================================
    # COLLECTION RESOLUTION
    # =========================================================================

    def _resolve_collection_items(
        self, collection_page: PageConfigFileStructure
    ) -> list[ResolvedPage]:
        """Resolve all items in collection recursively.

        For collection pages, loads all items from the collection folder
        and recursively resolves each one into a complete ResolvedPage.

        Args:
            collection_page: Collection page configuration

        Returns:
            List of fully resolved collection item pages

        Note:
            Collection items are stored in folders named {page_id}-colllection/
            (with 3 L's, per ADR-004).
        """
        # TODO: Implement collection item resolution
        # TODO: Load items from {page_id}-colllection/ folder
        # TODO: Recursively call resolve_page() for each item
        # TODO: Handle pagination metadata

        return []  # Placeholder

    def _resolve_collection_metadata(
        self, collection_page: PageConfigFileStructure
    ) -> dict[str, Any]:
        """Extract collection-specific metadata.

        Gathers metadata like:
        - Total item count
        - Categories list
        - Tags list
        - Pagination configuration
        - Sort order

        Args:
            collection_page: Collection page configuration

        Returns:
            Collection metadata dictionary
        """
        # TODO: Implement collection metadata extraction
        # TODO: Get total item count
        # TODO: Get categories if defined
        # TODO: Get pagination config
        # TODO: Get sort order

        return {}  # Placeholder
