"""
MODEL Schema - Complete Pydantic models for framework-agnostic website representation.

This module defines the complete structure of a compiled website MODEL. The MODEL
is a fully-resolved, self-contained data structure that contains everything needed
to generate the final website without any additional processing.

Key Concepts:
    - All references resolved (no "john-doe" strings, full objects)
    - All URLs generated (canonical + hreflang for all languages)
    - All JSON-LD pre-generated (complete Schema.org markup)
    - All translations merged into single structure
    - All navigation resolved per-page

Format Support:
    - MessagePack (production): Binary, fast, small, perfect UTF-8 handling
    - JSON (development): Human-readable for debugging

Architecture Decision:
    Per PHASE-D-SPECIFICATION.md Section D.3.1:
    - Image handling: Reference strategy (not embedded)
    - Serialization: MessagePack primary, JSON fallback
    - References: Fully resolved (no dangling IDs)
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

# ============================================================================
# METADATA MODELS
# ============================================================================


class ModelMeta(BaseModel):
    """
    Metadata about the compiled MODEL.

    Contains generation timestamp, version info, and language configuration.
    This metadata enables MODEL version tracking and compatibility checking.

    Attributes:
        generated_at: UTC timestamp when MODEL was generated
        generator_version: ASTROFORGE version that generated this MODEL
        source_config: Path to source config directory
        model_schema_version: MODEL schema version (semver)
        languages: All languages supported by this website
        default_language: Default/primary language (canonical)
    """

    generated_at: datetime = Field(..., description="UTC timestamp when MODEL was compiled")
    generator_version: str = Field(
        ..., description="ASTROFORGE version (e.g., '2.0.0')", examples=["2.0.0", "2.1.3"]
    )
    source_config: str = Field(
        ...,
        description="Path to source config directory",
        examples=["config/tejl-agency", "config/example-site"],
    )
    model_schema_version: str = Field(
        default="1.0.0",
        description="MODEL schema version for compatibility checking",
        pattern=r"^\d+\.\d+\.\d+$",
    )
    languages: list[str] = Field(
        ...,
        min_length=1,
        description="All site languages (ISO 639-1 codes)",
        examples=[["en"], ["en", "sl"], ["en", "sl", "de"]],
    )
    default_language: str = Field(
        ..., description="Default/canonical language", examples=["en", "sl"]
    )

    @model_validator(mode="after")
    def validate_default_language_in_languages(self) -> ModelMeta:
        """Ensure default_language is in languages list."""
        if self.default_language not in self.languages:
            raise ValueError(
                f"default_language '{self.default_language}' must be in languages list"
            )
        return self


# ============================================================================
# URL RESOLUTION MODELS
# ============================================================================


class ResolvedURL(BaseModel):
    """
    Fully resolved URL with all language variants.

    Contains all URL information needed for multilingual SEO:
    - Path per language (relative URLs)
    - Canonical URL (absolute, default language)
    - Hreflang tags (all language variants)

    Example:
        >>> resolved_url = ResolvedURL(
        ...     path={"en": "/about/", "sl": "/o-nas/"},
        ...     canonical="https://example.com/about/",
        ...     hreflang=[
        ...         {"lang": "en", "url": "https://example.com/about/"},
        ...         {"lang": "sl", "url": "https://example.com/sl/o-nas/"}
        ...     ]
        ... )

    Attributes:
        path: URL path per language (relative, L1 flattened per ADR-005)
        canonical: Canonical URL (absolute, default language)
        hreflang: All language variants for hreflang tags
    """

    path: dict[str, str] = Field(
        ...,
        description="URL path per language (relative, L1 flattened)",
        examples=[
            {"en": "/about/", "sl": "/o-nas/"},
            {"en": "/blog/", "sl": "/blog/"},
            {"en": "/seo-tips/", "sl": "/seo-nasveti/"},
        ],
    )
    canonical: str = Field(
        ...,
        description="Canonical URL (absolute, default language)",
        examples=["https://example.com/about/", "https://tejl.si/o-nas/"],
    )
    hreflang: list[dict[str, str]] = Field(
        ...,
        description="Language alternate URLs for hreflang tags",
        examples=[
            [
                {"lang": "en", "url": "https://example.com/about/"},
                {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
            ]
        ],
    )

    @model_validator(mode="after")
    def validate_hreflang_matches_paths(self) -> ResolvedURL:
        """Ensure hreflang entries match path languages."""
        hreflang_langs = {entry["lang"] for entry in self.hreflang}
        path_langs = set(self.path.keys())

        if hreflang_langs != path_langs:
            raise ValueError(
                f"Hreflang languages {hreflang_langs} must match path languages {path_langs}"
            )
        return self


# ============================================================================
# HEAD TAG MODELS
# ============================================================================


class ResolvedHead(BaseModel):
    """
    Complete head tags for a page.

    Contains all metadata, SEO tags, and structured data needed in <head>.
    Everything is pre-generated and ready to render.

    Attributes:
        title: Page title per language
        meta: All meta tags (description, keywords, etc.)
        jsonld: Complete Schema.org JSON-LD structured data
        canonical: Canonical URL
        hreflang: Language alternate URLs
        og: Open Graph tags per language
        twitter: Twitter Card tags per language
    """

    title: dict[str, str] = Field(
        ...,
        description="Page title per language",
        examples=[{"en": "About Us", "sl": "O nas"}, {"en": "Contact", "sl": "Kontakt"}],
    )
    meta: list[dict[str, str]] = Field(
        default_factory=list,
        description="All meta tags (name, content, etc.)",
        examples=[
            [
                {"name": "description", "content": "About our company", "lang": "en"},
                {"name": "description", "content": "O našem podjetju", "lang": "sl"},
                {"name": "keywords", "content": "SEO, marketing, agency", "lang": "en"},
            ]
        ],
    )
    jsonld: dict[str, Any] = Field(
        ...,
        description="Complete Schema.org JSON-LD structured data",
        examples=[
            {
                "@context": "https://schema.org",
                "@type": "WebPage",
                "name": {"en": "About Us", "sl": "O nas"},
                "url": "https://example.com/about/",
            }
        ],
    )
    canonical: str = Field(
        ..., description="Canonical URL (absolute)", examples=["https://example.com/about/"]
    )
    hreflang: list[dict[str, str]] = Field(
        ...,
        description="Language alternate URLs",
        examples=[
            [
                {"lang": "en", "url": "https://example.com/about/"},
                {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
            ]
        ],
    )
    og: dict[str, dict[str, str]] = Field(
        default_factory=dict,
        description="Open Graph tags per language",
        examples=[
            {
                "en": {
                    "og:title": "About Us",
                    "og:description": "Learn about our company",
                    "og:url": "/about/",
                    "og:type": "website",
                    "og:image": "/assets/images/og-about.jpg",
                },
                "sl": {
                    "og:title": "O nas",
                    "og:description": "Spoznajte naše podjetje",
                    "og:url": "/sl/o-nas/",
                    "og:type": "website",
                    "og:image": "/assets/images/og-about.jpg",
                },
            }
        ],
    )
    twitter: dict[str, dict[str, str]] = Field(
        default_factory=dict,
        description="Twitter Card tags per language",
        examples=[
            {
                "en": {
                    "twitter:card": "summary_large_image",
                    "twitter:title": "About Us",
                    "twitter:description": "Learn about our company",
                    "twitter:image": "/assets/images/twitter-about.jpg",
                }
            }
        ],
    )


# ============================================================================
# CONTENT MODELS
# ============================================================================


class ResolvedSection(BaseModel):
    """
    Fully resolved section with all data.

    Contains complete section data with:
    - All references resolved (author objects, not IDs)
    - All translations present
    - Optional section-specific JSON-LD

    Example:
        >>> section = ResolvedSection(
        ...     type="features",
        ...     data={
        ...         "title": {"en": "Our Services", "sl": "Naše storitve"},
        ...         "items": [
        ...             {
        ...                 "title": {"en": "SEO", "sl": "SEO"},
        ...                 "author": {  # RESOLVED (not just "john-doe")
        ...                     "name": "John Doe",
        ...                     "bio": "SEO expert",
        ...                     "avatar": "/assets/images/john-doe.jpg"
        ...                 }
        ...             }
        ...         ]
        ...     },
        ...     schema_jsonld={"@type": "ItemList", ...}
        ... )

    Attributes:
        type: Section type identifier (hero, features, pricing, etc.)
        data: Complete section data (all references resolved, all translations present)
        schema_jsonld: Optional section-specific Schema.org JSON-LD
    """

    type: str = Field(
        ...,
        description="Section type identifier",
        examples=["hero", "features", "pricing", "testimonials", "faq"],
    )
    data: dict[str, Any] = Field(
        ...,
        description="Complete section data (all resolved)",
    )
    schema_jsonld: dict[str, Any] | None = Field(
        default=None, description="Optional section-specific Schema.org JSON-LD"
    )


class ResolvedPage(BaseModel):
    """
    Fully resolved page in MODEL.

    Contains everything needed to render a complete page:
    - URL variants for all languages
    - Complete head tags
    - All sections with resolved data
    - Breadcrumb trail
    - Page-specific navigation
    - Collection items (if collection page)

    This is the core unit of the MODEL - each page is completely self-contained.

    Attributes:
        id: Unique page identifier (page_id from config)
        type: Page type (regular or collection)
        url: All URL variants (paths, canonical, hreflang)
        head: Complete head tags and metadata
        sections: All page sections with resolved data
        breadcrumbs: Breadcrumb trail for navigation
        navigation: Resolved navigation for this page
        collection_items: If collection, all items (fully resolved)
        collection_metadata: Collection-specific metadata
    """

    id: str = Field(
        ...,
        description="Unique page identifier (page_id)",
        examples=["home", "about", "blog", "contact"],
    )
    type: Literal["regular", "collection"] = Field(
        ..., description="Page type", examples=["regular", "collection"]
    )
    url: ResolvedURL = Field(..., description="All URL variants (paths, canonical, hreflang)")
    head: ResolvedHead = Field(..., description="Complete head tags and metadata")
    sections: list[ResolvedSection] = Field(
        default_factory=list, description="All page sections with resolved data"
    )
    breadcrumbs: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Breadcrumb trail (label per language + URL)",
        examples=[
            [
                {"label": {"en": "Home", "sl": "Domov"}, "url": "/"},
                {"label": {"en": "Blog", "sl": "Blog"}, "url": "/blog/"},
                {"label": {"en": "SEO Tips", "sl": "SEO nasveti"}, "url": None},
            ]
        ],
    )
    navigation: dict[str, Any] = Field(
        default_factory=dict,
        description="Resolved navigation for this page (per D.2.3 navigation resolution)",
    )

    # Collection-specific fields
    collection_items: list[ResolvedPage] | None = Field(
        default=None, description="If collection, all items (fully resolved pages)"
    )
    collection_metadata: dict[str, Any] | None = Field(
        default=None, description="Collection-specific metadata (pagination, categories, etc.)"
    )

    @model_validator(mode="after")
    def validate_collection_fields(self) -> ResolvedPage:
        """Ensure collection pages have collection_items."""
        if self.type == "collection" and self.collection_items is None:
            raise ValueError("Collection pages must have collection_items")
        if self.type == "regular" and self.collection_items is not None:
            raise ValueError("Regular pages cannot have collection_items")
        return self


# ============================================================================
# ASSET MODELS
# ============================================================================


class AssetManifest(BaseModel):
    """
    Asset registry for all site assets.

    Lists all images, fonts, videos, and documents referenced in the site.
    Uses reference strategy (not embedded) - assets stored separately.

    Each asset entry contains:
    - path: Relative path to asset
    - type: Asset type/MIME
    - size: File size in bytes (optional)
    - used_by: Pages that reference this asset (optional)

    Attributes:
        images: All image assets
        fonts: All font assets
        videos: All video assets
        documents: All document assets (PDFs, etc.)
    """

    images: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Image assets",
        examples=[
            [
                {
                    "path": "/assets/images/hero-bg.jpg",
                    "type": "image/jpeg",
                    "width": 1920,
                    "height": 1080,
                    "size": 245678,
                    "alt": {"en": "Hero background", "sl": "Ozadje"},
                }
            ]
        ],
    )
    fonts: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Font assets",
        examples=[
            [
                {
                    "path": "/assets/fonts/inter.woff2",
                    "type": "font/woff2",
                    "family": "Inter",
                    "weight": 400,
                }
            ]
        ],
    )
    videos: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Video assets",
        examples=[
            [
                {
                    "path": "/assets/videos/demo.mp4",
                    "type": "video/mp4",
                    "duration": 120,
                    "size": 5242880,
                }
            ]
        ],
    )
    documents: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Document assets (PDFs, etc.)",
        examples=[
            [
                {
                    "path": "/assets/docs/whitepaper.pdf",
                    "type": "application/pdf",
                    "size": 1048576,
                    "title": {"en": "Whitepaper", "sl": "Bela knjiga"},
                }
            ]
        ],
    )


# ============================================================================
# COMPLETE MODEL
# ============================================================================


class WebsiteModel(BaseModel):
    """
    Complete website MODEL.

    This is the top-level structure representing the entire compiled website.
    It contains everything needed to generate the final site without any
    additional processing or reference resolution.

    Framework adapters (Astro, Next.js, Hugo) consume this MODEL and generate
    their respective website implementations.

    Structure:
        - Metadata about generation
        - Site-level configuration
        - All pages (fully resolved)
        - Asset manifest
        - Sitemaps per language
        - Default navigation

    Serialization:
        - Production: MessagePack (model.to_messagepack())
        - Development: JSON (model.model_dump_json())

    Attributes:
        meta: MODEL metadata (generation info, versions)
        site: Site-level configuration (brand, contact, etc.)
        pages: All pages fully resolved
        assets: Asset manifest (images, fonts, etc.)
        sitemaps: Sitemap URLs per language
        navigation: Default navigation configuration
    """

    meta: ModelMeta = Field(..., description="MODEL metadata and generation info")
    site: dict[str, Any] = Field(
        ..., description="Site-level config (brand, contact, social, etc.)"
    )
    pages: list[ResolvedPage] = Field(..., min_length=1, description="All pages fully resolved")
    assets: AssetManifest = Field(
        default_factory=AssetManifest, description="Asset manifest (images, fonts, videos, docs)"
    )
    sitemaps: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Sitemap URLs per language",
        examples=[
            {"en": ["/", "/about/", "/contact/"], "sl": ["/sl/", "/sl/o-nas/", "/sl/kontakt/"]}
        ],
    )
    navigation: dict[str, Any] = Field(
        default_factory=dict, description="Default navigation configuration"
    )

    def to_messagepack(self) -> bytes:
        """
        Serialize MODEL to MessagePack format (production).

        MessagePack is a binary format that:
        - Handles UTF-8 and special characters perfectly
        - Handles markdown content without escaping issues
        - Is significantly smaller than JSON
        - Is faster to parse than JSON
        - Supports all Python types

        Returns:
            Serialized MODEL as bytes

        Raises:
            ImportError: If msgpack not installed
        """
        try:
            import msgpack
        except ImportError as e:
            raise ImportError(
                "msgpack-python is required for MessagePack serialization. "
                "Install with: poetry add msgpack"
            ) from e

        # Use mode='json' to convert datetime to ISO strings
        packed: bytes = msgpack.packb(self.model_dump(mode="json"), use_bin_type=True)
        return packed

    @classmethod
    def from_messagepack(cls, data: bytes) -> WebsiteModel:
        """
        Deserialize MODEL from MessagePack format.

        Args:
            data: Serialized MODEL bytes

        Returns:
            Deserialized WebsiteModel instance

        Raises:
            ImportError: If msgpack not installed
            ValueError: If data is invalid
        """
        try:
            import msgpack
        except ImportError as e:
            raise ImportError(
                "msgpack-python is required for MessagePack deserialization. "
                "Install with: poetry add msgpack"
            ) from e

        return cls(**msgpack.unpackb(data, raw=False))

    def to_json(self, indent: int = 2) -> str:
        """
        Serialize MODEL to JSON format (development/debugging).

        JSON is human-readable but:
        - Larger file size than MessagePack
        - Slower to parse than MessagePack
        - Requires careful escaping of special characters

        Use for debugging and development only.

        Args:
            indent: JSON indentation (default: 2)

        Returns:
            Serialized MODEL as JSON string
        """
        return self.model_dump_json(indent=indent)

    @classmethod
    def from_json(cls, json_str: str) -> WebsiteModel:
        """
        Deserialize MODEL from JSON format.

        Args:
            json_str: JSON string

        Returns:
            Deserialized WebsiteModel instance

        Raises:
            ValueError: If JSON is invalid
        """
        return cls.model_validate_json(json_str)

    @model_validator(mode="after")
    def validate_pages_have_unique_ids(self) -> WebsiteModel:
        """Ensure all pages have unique IDs."""
        page_ids = [page.id for page in self.pages]
        if len(page_ids) != len(set(page_ids)):
            duplicates = [pid for pid in page_ids if page_ids.count(pid) > 1]
            raise ValueError(f"Duplicate page IDs found: {set(duplicates)}")
        return self

    @model_validator(mode="after")
    def validate_sitemaps_match_languages(self) -> WebsiteModel:
        """Ensure sitemaps exist for all languages."""
        if self.sitemaps:
            sitemap_langs = set(self.sitemaps.keys())
            model_langs = set(self.meta.languages)
            if sitemap_langs != model_langs:
                raise ValueError(
                    f"Sitemap languages {sitemap_langs} must match model languages {model_langs}"
                )
        return self
