"""Page configuration models for ASTROFORGE framework.

This module defines the schema for page-level configuration including:
- SEO metadata (title, description, keywords)
- Open Graph and Twitter Card social sharing configuration
- Structured data (Schema.org JSON-LD) extensions
- Image auto-generation with override capabilities
- Multilingual page content with section composition
- Page classification (conversion pages, sales funnel levels)

All models support the multi-language architecture where each page
has language-specific content keyed by ISO language codes.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]
- F-string enhancements for error messages
- Enhanced validator decorators with return type hints
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from src_py.exceptions import ConfigValidationError

from .collections import (
    BreadcrumbLabelsLangModel,
    CategoryConfigModel,
    PaginationConfigModel,
    UrlConfigLangModel,
)
from .common import OpenGraphImageModel, TwitterImageModel
from .navigation import NavigationConfig, NavigationOverride
from .sections import SectionModel

# =============================================================================
# VALIDATION UTILITIES
# =============================================================================


def normalize_empty_slug_to_none(value: str | None) -> str | None:
    """Normalize empty string slugs to None for consistent handling.

    Args:
        value: Slug value to normalize

    Returns:
        None if value is empty string, otherwise original value

    Examples:
        >>> normalize_empty_slug_to_none("")
        None

        >>> normalize_empty_slug_to_none("about-us")
        'about-us'
    """
    if value == "":
        return None
    return value


# =============================================================================
# SEO METADATA MODELS
# =============================================================================


class SeoMetadataModel(BaseModel):
    """Complete SEO metadata configuration for a page.

    Provides comprehensive metadata for search engines and social sharing
    including Open Graph (Facebook/LinkedIn), Twitter Cards, and structured data.

    Attributes:
        title: Primary SEO title for <title> tag (required)
        meta_description: Meta description for search results (max 320 chars)
        keywords: Optional keyword list (use sparingly, modern SEO relies on content)
        og_type: Open Graph type (e.g., 'website', 'article', 'product')
        og_title: OG-specific title (falls back to title if not set)
        og_description: OG-specific description (falls back to meta_description if not set)
        twitter_card: Twitter Card type ('summary' or 'summary_large_image')
        twitter_title: Twitter-specific title (falls back to og_title then title)
        twitter_description: Twitter-specific description (falls back to og_description then meta_description)
        twitter_creator_username: Twitter @username of content creator/author
        structured_data_extra: Raw JSON-LD objects to append to page schema graph
        has_og_image: Generate standard Open Graph image URL (default True)
        has_twitter_large_image: Generate standard Twitter large card image (default True)
        has_twitter_summary_image: Generate standard Twitter summary card square image (default True)
        image_file_extension: Extension for auto-generated images (jpg, png, webp)
        og_images_override: List of specific OG images instead of/in addition to auto-generated
        twitter_images_override: List of specific Twitter images (rarely needed)

    Examples:
        >>> seo = SeoMetadataModel(
        ...     title='About Us - ACME Corp',
        ...     meta_description='Learn about ACME\'s mission and team',
        ...     keywords=['about', 'company', 'team'],
        ...     og_type='website',
        ...     twitter_card='summary_large_image'
        ... )

        >>> # With custom structured data
        >>> seo_with_schema = SeoMetadataModel(
        ...     title='Premium Course - Web Development',
        ...     meta_description='Learn modern web development',
        ...     structured_data_extra=[
        ...         {
        ...             '@type': 'Course',
        ...             'name': 'Web Development Bootcamp',
        ...             'provider': {'@type': 'Organization', 'name': 'ACME Academy'}
        ...         }
        ...     ]
        ... )
    """

    # Core SEO
    title: str = Field(..., min_length=1, description="Primary SEO title for <title> tag")
    meta_description: str = Field(
        ...,
        min_length=1,
        max_length=320,
        description="Meta description for search results (max 320 characters)",
    )
    keywords: list[str] | None = Field(
        default=None, description="Optional keyword list (use sparingly for modern SEO)"
    )

    # Open Graph (Facebook, LinkedIn, etc.)
    og_type: str = Field(
        default="website", description="Open Graph type (e.g., 'website', 'article', 'product')"
    )
    og_title: str | None = Field(
        None, description="OG-specific title (falls back to title if not set)"
    )
    og_description: str | None = Field(
        None, description="OG-specific description (falls back to meta_description if not set)"
    )

    # Twitter Card
    twitter_card: Literal["summary", "summary_large_image"] = Field(
        default="summary_large_image", description="Twitter Card type"
    )
    twitter_title: str | None = Field(
        None, description="Twitter-specific title (falls back to og_title then title)"
    )
    twitter_description: str | None = Field(
        None,
        description="Twitter-specific description (falls back to og_description then meta_description)",
    )
    twitter_creator_username: str | None = Field(
        None, description="Twitter @username of content creator/author for this page"
    )

    # Structured Data (Schema.org) Overrides
    structured_data_extra: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Raw JSON-LD objects to append to page schema graph (e.g., Product, Service, Article)",
    )

    # Image Auto-Generation Flags & Overrides
    has_og_image: bool = Field(default=True, description="Generate standard Open Graph image URL")
    has_twitter_large_image: bool = Field(
        default=True, description="Generate standard Twitter large card image URL"
    )
    has_twitter_summary_image: bool = Field(
        default=True, description="Generate standard Twitter summary card (square) image URL"
    )
    image_file_extension: str = Field(
        default="jpg", description="Default extension for auto-generated images (jpg, png, webp)"
    )

    # Optional specific images that don't follow convention
    og_images_override: list[OpenGraphImageModel] = Field(
        default_factory=list,
        description="Specific Open Graph images to use instead of/in addition to auto-generated",
    )
    twitter_images_override: list[TwitterImageModel] = Field(
        default_factory=list,
        description="Specific Twitter images (rarely needed if og:image is primary)",
    )


# =============================================================================
# PAGE CONTENT MODELS
# =============================================================================


class PageLangContentModel(BaseModel):
    """Language-specific page content including SEO and sections.

    Represents the complete content for a page in a single language.
    Each page YAML file contains multiple instances of this model,
    keyed by language code (e.g., 'en', 'hr').

    Attributes:
        seo: All SEO-related metadata grouped together
        slug: URL slug for this language (None or empty string for homepage)
        sections: List of content sections that compose the page

    Examples:
        >>> en_content = PageLangContentModel(
        ...     seo=SeoMetadataModel(
        ...         title='Home Page',
        ...         meta_description='Welcome to our site'
        ...     ),
        ...     slug='',  # Homepage
        ...     sections=[...]
        ... )

        >>> hr_content = PageLangContentModel(
        ...     seo=SeoMetadataModel(
        ...         title='Početna Stranica',
        ...         meta_description='Dobrodošli na našu stranicu'
        ...     ),
        ...     slug='',
        ...     sections=[...]
        ... )
    """

    seo: SeoMetadataModel = Field(..., description="All SEO-related metadata for this language")
    slug: str | None = Field(
        None,
        pattern=r"^(|[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)*)$",
        description="URL slug for this language (None or empty for homepage)",
    )
    sections: list[SectionModel] = Field(
        default_factory=list, description="Content sections that compose the page"
    )

    @field_validator("slug", mode="before")
    @classmethod
    def normalize_empty_slug(cls, value: str | None) -> str | None:
        """Normalize empty string slugs to None for homepage handling.

        Args:
            value: Slug value to validate

        Returns:
            None if empty string, otherwise original value
        """
        return normalize_empty_slug_to_none(value)


# =============================================================================
# PAGE CONFIGURATION FILE STRUCTURE
# =============================================================================


class PageConfigFileStructure(BaseModel):
    """Top-level page configuration file structure.

    Represents the complete page YAML file structure with language-specific
    content and page-level metadata that applies to all languages.

    Per ADR-004 (Config Unification, 2026-01-29), this model now supports both
    regular pages AND collection pages. When collection_type is set, the page
    becomes a collection listing page with associated collection items.

    The model uses extra='allow' to permit language code keys (e.g., 'en', 'hr')
    as dynamic fields containing PageLangContentModel instances.

    Attributes:
        page_id: Unique page identifier (lowercase alphanumeric and underscores only).
            Must NOT end with '-colllection' (3 L's) - that suffix is reserved for
            collection item folders.
        is_conversion_page: Mark page as conversion/goal endpoint for analytics
            tracking (e.g., thank-you pages, order confirmations).
        no_index: If True, page marked noindex and excluded from sitemap. Useful
            for thank-you pages, draft content, or private pages.
        tags: Page-level tags for cross-page recommendations and opportunity
            detection. These tags are metadata only and hidden in output.
        salesFunnelLevel: Sales funnel position:
            - 3 = Awareness (top of funnel - educational content)
            - 2 = Consideration (middle - comparison, evaluation)
            - 1 = Decision (bottom - pricing, testimonials, CTAs)
            Inherited by all sections unless overridden.
        salesFunnelId: Funnel chain identifier. When set on is_conversion_page=true,
            this page becomes the conversion endpoint for this funnel, enabling
            funnel analytics and conversion tracking.

    Collection Attributes (Optional - Present only when page is a collection):
        collection_type: Collection type identifier (e.g., 'blog', 'portfolio',
            'products', 'events'). When present, this page becomes a collection
            listing page. Collection items are stored in
            pages/<collection_type>-colllection/ (note: 3 L's).
        schema_type: Default Schema.org structured data type for collection items
            (e.g., 'BlogPosting', 'Article', 'Product', 'Event', 'CreativeWork').
        url_config: Per-language URL configuration for collection routes. Maps
            language codes to UrlConfigLangModel instances containing translated
            URL segments (prefix, tags_prefix, author_prefix, category_slugs).
        categories: List of category definitions with multilingual translations.
            Each category generates a dedicated archive page per ADR-004.
        pagination: Pagination configuration for listing pages. When enabled,
            splits collection items across multiple pages (e.g., /blog/page/2/).
        item_layout: Astro layout template name for individual collection items
            (e.g., 'blog-post', 'portfolio-item', 'product-detail').
        listing_layout: Astro layout template name for listing pages showing all
            collection items (e.g., 'blog-listing', 'portfolio-grid').
        category_layout: Astro layout template name for category archive pages
            (e.g., 'blog-category', 'portfolio-category').
        default_author: Default author slug applied to all collection items that
            don't specify their own author. Useful for single-author blogs.
        breadcrumb_labels: Breadcrumb translations per language. Maps language
            codes to BreadcrumbLabelsLangModel instances.

    Collection Item Storage (ADR-004):
        Collection items are stored in a parallel folder structure:
        - Collection page: pages/blog.yaml (defines collection)
        - Collection items: pages/blog-colllection/ (3 L's - contains item YAML files)

        This structure enables:
        - Unified configuration (page + collection in one file)
        - Clear separation (items in dedicated folder)
        - Universal collection handling (works with any collection type)

    URL Structure (ADR-005: URL Flattening):
        - Collection listing: /blog/ (L1)
        - Collection items: /my-post/ (L1, flattened from /blog/my-post/)
        - Category archives: /tutorials/ (L1, flattened from /blog/tutorials/)
        - Pagination: /blog/page/2/ (L2, not flattened)

    Examples:
        >>> # Regular page (non-collection)
        >>> page = PageConfigFileStructure(
        ...     page_id='about',
        ...     is_conversion_page=False,
        ...     no_index=False,
        ...     tags=['company', 'team', 'mission'],
        ...     salesFunnelLevel=3,
        ...     salesFunnelId='main-funnel'
        ... )
        >>> # Language-specific content added dynamically:
        >>> # page.en = PageLangContentModel(...)
        >>> # page.hr = PageLangContentModel(...)

        >>> # Conversion page example
        >>> contact_page = PageConfigFileStructure(
        ...     page_id='contact_success',
        ...     is_conversion_page=True,
        ...     salesFunnelLevel=1,
        ...     salesFunnelId='main-funnel',
        ...     no_index=True  # Don't index thank-you pages
        ... )

        >>> # Collection page (blog)
        >>> blog_page = PageConfigFileStructure(
        ...     page_id='blog',
        ...     collection_type='blog',
        ...     schema_type='BlogPosting',
        ...     pagination=PaginationConfigModel(
        ...         enabled=True,
        ...         items_per_page=9
        ...     ),
        ...     categories=[
        ...         CategoryConfigModel(id='tutorials', schema_type='HowTo'),
        ...         CategoryConfigModel(id='news', schema_type='NewsArticle')
        ...     ]
        ... )
        >>> blog_page.en = PageLangContentModel(
        ...     seo=SeoMetadataModel(title='Blog', meta_description='Read our articles'),
        ...     slug='blog'
        ... )
        >>> blog_page.is_collection  # Property check
        True

        >>> # Portfolio collection
        >>> portfolio_page = PageConfigFileStructure(
        ...     page_id='portfolio',
        ...     collection_type='portfolio',
        ...     schema_type='CreativeWork',
        ...     item_layout='portfolio-item',
        ...     listing_layout='portfolio-grid',
        ...     pagination=PaginationConfigModel(enabled=False)
        ... )

    File Structure Example:
        ```
        config/myproject/pages/
        ├── home.yaml                    # Regular page
        ├── about.yaml                   # Regular page
        ├── blog.yaml                    # Collection page (has collection_type)
        ├── blog-colllection/            # 3 L's - collection items
        │   ├── post-1.yaml
        │   ├── post-2.yaml
        │   └── post-3.yaml
        ├── portfolio.yaml               # Another collection
        └── portfolio-colllection/       # 3 L's - portfolio items
            ├── project-1.yaml
            └── project-2.yaml
        ```

    See Also:
        - PageLangContentModel: Language-specific page content
        - CollectionConfigModel: Legacy collection configuration (deprecated)
        - PaginationConfigModel: Pagination settings
        - CategoryConfigModel: Category definitions
        - UrlConfigLangModel: URL configuration per language
        - BreadcrumbLabelsLangModel: Breadcrumb translations
        - ADR-004: Universal Collection Handling (Config Unification)
        - ADR-005: URL Flattening
    """

    page_id: str = Field(
        ...,
        pattern=r"^[a-z0-9_]+$",
        description="Unique page identifier (lowercase alphanumeric and underscores)",
    )
    is_conversion_page: bool = Field(
        default=False, description="Mark page as conversion/goal endpoint for analytics tracking"
    )
    no_index: bool = Field(
        default=False, description="If True, page marked noindex and excluded from sitemap"
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Page-level tags for cross-page recommendations and opportunity detection (hidden in output)",
    )
    salesFunnelLevel: Literal[1, 2, 3] | None = Field(
        default=None,
        description="Sales funnel position: 3=awareness (top), 2=consideration (middle), 1=decision (bottom). Inherited by all sections unless overridden.",
    )
    salesFunnelId: str | None = Field(
        default=None,
        description="Funnel chain identifier. When set on is_conversion_page=true, this page becomes the conversion endpoint for this funnel.",
    )

    # NEW: Collection fields (optional - present = this is a collection page)
    collection_type: str | None = Field(
        None,
        description="Collection type identifier. If present, this page is a collection listing.",
    )
    schema_type: str = Field(
        default="BlogPosting", description="Default Schema.org type for collection items"
    )
    url_config: dict[str, UrlConfigLangModel] | None = Field(
        None, description="Per-language URL configuration for collection"
    )
    categories: list[CategoryConfigModel] = Field(
        default_factory=list, description="Category definitions with translations"
    )
    pagination: PaginationConfigModel | None = Field(
        None, description="Pagination configuration for listing pages"
    )
    item_layout: str = Field(default="blog-post", description="Astro layout for individual items")
    listing_layout: str = Field(
        default="blog-listing", description="Astro layout for listing pages"
    )
    category_layout: str = Field(
        default="blog-category", description="Astro layout for category archive pages"
    )
    default_author: str | None = Field(
        None, description="Default author slug for all posts in collection"
    )
    breadcrumb_labels: dict[str, BreadcrumbLabelsLangModel] | None = Field(
        None, description="Breadcrumb label translations per language"
    )

    # NEW: Navigation fields (Phase D.2.3 - ADR-012)
    navigation: NavigationConfig | None = Field(
        None,
        description="Page-level navigation configuration (typically set in home.yaml for site-wide nav)",
    )
    navigation_override: NavigationOverride | None = Field(
        None,
        description="Per-route navigation override (e.g., different nav for /blog/* routes)",
    )

    @property
    def is_collection(self) -> bool:
        """Check if this page is a collection page.

        A page is considered a collection page when the collection_type field
        is set. Collection pages have associated items stored in
        pages/<collection_type>-colllection/ folders.

        Returns:
            True if this is a collection page (collection_type is set),
            False if this is a regular page.

        Examples:
            >>> # Regular page
            >>> page = PageConfigFileStructure(page_id='about')
            >>> page.is_collection
            False

            >>> # Collection page
            >>> blog = PageConfigFileStructure(
            ...     page_id='blog',
            ...     collection_type='blog'
            ... )
            >>> blog.is_collection
            True

        See Also:
            - collection_type: Collection type identifier field
            - ADR-004: Universal Collection Handling (Config Unification)
        """
        return self.collection_type is not None

    @field_validator("page_id", mode="before")
    @classmethod
    def validate_page_id_not_colllection_suffix(cls, value: str) -> str:
        """Prevent page_id from using reserved -colllection suffix.

        Args:
            value: page_id value to validate

        Returns:
            Original value if valid

        Raises:
            ConfigValidationError: If page_id ends with -colllection (3 L's)
        """
        if value.endswith("-colllection"):
            raise ConfigValidationError(
                f"page_id cannot end with '-colllection' (3 L's - reserved for item folders): {value}"
            )
        return value

    model_config = ConfigDict(
        extra="allow"
    )  # Allows language code keys ('en', 'hr', etc.) as top-level fields

    @model_validator(mode="after")
    def validate_language_content_fields(self) -> "PageConfigFileStructure":
        """Convert language code dict fields to PageLangContentModel objects.

        The model_config allows extra fields for language codes (en, hr, etc.),
        but they need to be validated as PageLangContentModel objects.
        This validator converts raw dicts to proper Pydantic models.

        Returns:
            Self with language fields converted to PageLangContentModel objects
        """
        # In Pydantic v2, extra fields are stored in __pydantic_extra__
        if hasattr(self, "__pydantic_extra__") and self.__pydantic_extra__:
            for attr_name, attr_value in list(self.__pydantic_extra__.items()):
                # If it's a dict, assume it's language content and validate it
                if isinstance(attr_value, dict):
                    try:
                        lang_content = PageLangContentModel.model_validate(attr_value)
                        self.__pydantic_extra__[attr_name] = lang_content
                    except Exception:  # nosec
                        # If validation fails, it might not be language content
                        # (could be other extra fields), so skip it
                        pass

        return self
