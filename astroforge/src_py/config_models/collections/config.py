"""Collection configuration models for ASTROFORGE framework.

This module defines collection-level configuration models:
- Pagination settings for listing pages
- URL configuration per language
- Category definitions with translations
- Breadcrumb label translations
- Top-level collection configuration

Collections enable bulk content management in dedicated folders with support
for any collection type (blog, portfolio, products, events, etc.) through
ADR-004 universal collection handling.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PaginationConfigModel(BaseModel):
    """Pagination settings for collection listings.

    Controls how collection items are paginated on listing pages. When enabled,
    the generator creates paginated listing pages at URLs like /blog/page/2/.

    Per ADR-004 (Universal Collection Handling), pagination defaults to False
    to require explicit configuration and prevent accidental page generation.

    Attributes:
        enabled: Enable pagination for this collection. When False, all items
            appear on a single listing page. When True, items are split across
            multiple pages according to items_per_page.
        items_per_page: Number of items to display per page. Default is 9 items,
            which works well for 3-column grid layouts (3x3).
        slug_pattern: URL pattern for pagination pages. Use {n} as placeholder
            for page number. Can be:
            - String: Same pattern for all languages (e.g., 'page/{n}/')
            - Dict: Language-specific patterns (e.g., {'en': 'page/{n}/', 'hr': 'stranica/{n}/'})

            The first page (page 1) is always the main listing page without the
            pagination slug (e.g., /blog/, not /blog/page/1/).

    URL Structure:
        With enabled=True and slug_pattern='page/{n}/':
        - /blog/ → Page 1 (items 1-9)
        - /blog/page/2/ → Page 2 (items 10-18)
        - /blog/page/3/ → Page 3 (items 19-27)

    Examples:
        >>> # Simple pagination for all languages
        >>> pagination = PaginationConfigModel(
        ...     enabled=True,
        ...     items_per_page=9,
        ...     slug_pattern='page/{n}/'
        ... )

        >>> # Multilingual pagination with translated slugs
        >>> pagination_i18n = PaginationConfigModel(
        ...     enabled=True,
        ...     items_per_page=12,
        ...     slug_pattern={
        ...         'en': 'page/{n}/',
        ...         'hr': 'stranica/{n}/',
        ...         'de': 'seite/{n}/'
        ...     }
        ... )

        >>> # Disabled pagination (all items on one page)
        >>> no_pagination = PaginationConfigModel(enabled=False)

    See Also:
        - ADR-004: Universal Collection Handling
        - CollectionConfigModel: Top-level collection configuration
    """

    # ADR-004: Default to False to require explicit configuration
    enabled: bool = Field(default=False, description="Enable pagination for this collection")
    items_per_page: int = Field(default=9, description="Number of items per page")
    # slug_pattern can be a string (for all langs) or dict per language
    slug_pattern: str | dict[str, str] = Field(
        default="page/{n}/",
        description="URL pattern for pagination pages (use {n} for page number)",
    )


class UrlConfigLangModel(BaseModel):
    """Language-specific URL configuration for a collection.

    Provides translated URL segments for collection pages, enabling proper
    multilingual routing with localized URLs. Each language can have its own
    URL structure while maintaining the same underlying content.

    Per ADR-005 (URL Flattening), collection items and category archives are
    flattened to L1 (root level), but this configuration still controls the
    logical URL structure shown in breadcrumbs and internal references.

    Attributes:
        prefix: Main collection prefix used in breadcrumbs and logical hierarchy.
            For example, 'blog' in English, 'blog' in Croatian, 'artikel' in German.
            Note: Due to ADR-005, item URLs are flat (e.g., /my-post/), but
            breadcrumbs show the hierarchy (Home > Blog > My Post).
        tags_prefix: Tags archive URL prefix. Controls the URL segment for tag
            pages (e.g., 'tags', 'oznake', 'schlagworte'). Tag pages list all
            posts with a specific tag.
        author_prefix: Author archive URL prefix. Controls the URL segment for
            author pages (e.g., 'author', 'autor', 'autoren'). Author pages list
            all posts by a specific author.
        category_slugs: Category slug translations mapping category IDs to
            language-specific URL slugs. Keys are category IDs (defined in
            CategoryConfigModel), values are translated slugs.

    URL Examples:
        English (en):
            prefix='blog', tags_prefix='tags', author_prefix='author'
            - /my-post/ → Blog post (flat per ADR-005)
            - /seo/ → Category archive (flat per ADR-005)
            - Breadcrumbs: Home > Blog > SEO > My Post (hierarchical)

        Croatian (hr):
            prefix='blog', tags_prefix='oznake', author_prefix='autor'
            - /moj-clanak/ → Blog post (flat per ADR-005)
            - /seo/ → Category archive (flat per ADR-005)
            - Breadcrumbs: Početna > Blog > SEO > Moj članak (hierarchical)

    Examples:
        >>> # English URL configuration
        >>> url_config_en = UrlConfigLangModel(
        ...     prefix='blog',
        ...     tags_prefix='tags',
        ...     author_prefix='author',
        ...     category_slugs={
        ...         'news': 'news',
        ...         'tutorials': 'tutorials',
        ...         'reviews': 'reviews'
        ...     }
        ... )

        >>> # Croatian URL configuration (translated)
        >>> url_config_hr = UrlConfigLangModel(
        ...     prefix='blog',
        ...     tags_prefix='oznake',
        ...     author_prefix='autor',
        ...     category_slugs={
        ...         'news': 'vijesti',
        ...         'tutorials': 'vodiči',
        ...         'reviews': 'recenzije'
        ...     }
        ... )

        >>> # Minimal configuration (defaults)
        >>> url_config_minimal = UrlConfigLangModel(prefix='portfolio')

    See Also:
        - ADR-004: Universal Collection Handling
        - ADR-005: URL Flattening
        - CategoryConfigModel: Category definitions with translations
        - CollectionConfigModel.get_url_prefix(): Get prefix for a language
    """

    prefix: str = Field(..., description="Main collection prefix (e.g., 'blog', 'portfolio')")
    tags_prefix: str = Field(
        default="tags", description="Tags URL prefix (translated per language)"
    )
    author_prefix: str = Field(
        default="author", description="Author URL prefix (translated per language)"
    )
    category_slugs: dict[str, str] = Field(
        default_factory=dict,
        description="Category slug translations {category_id: translated_slug}",
    )


class CategoryLangContentModel(BaseModel):
    """Language-specific content for a category.

    Represents category information in a single language. Used for category
    archive pages that list all posts within a specific category.

    Each category can have different names, slugs, and descriptions per language,
    enabling fully localized category systems.

    Attributes:
        name: Category display name shown in navigation, breadcrumbs, and
            category archive page headers. Should be human-readable and properly
            capitalized (e.g., 'Tutorials', 'Product Reviews', 'Case Studies').
        slug: URL-safe category slug used in URLs. Must be lowercase with hyphens
            only (e.g., 'tutorials', 'product-reviews', 'case-studies').
            Per ADR-005 (URL Flattening), category archives appear at L1:
            /tutorials/ not /blog/tutorials/.
        description: Optional category description text displayed on category
            archive pages. Can include HTML for formatting. Used for SEO meta
            descriptions and page introductions.

    Usage:
        Category content is stored as dynamic fields on CategoryConfigModel,
        keyed by language code. For example, a category with id='tutorials'
        might have:
        - category.en = CategoryLangContentModel(name='Tutorials', slug='tutorials')
        - category.hr = CategoryLangContentModel(name='Vodiči', slug='vodici')

    Examples:
        >>> # English category content
        >>> category_en = CategoryLangContentModel(
        ...     name='Tutorials',
        ...     slug='tutorials',
        ...     description='Step-by-step guides and comprehensive how-tos for all skill levels'
        ... )

        >>> # Croatian category content (translated)
        >>> category_hr = CategoryLangContentModel(
        ...     name='Vodiči',
        ...     slug='vodici',
        ...     description='Detaljni vodiči korak po korak za sve razine znanja'
        ... )

        >>> # Category without description (minimal)
        >>> category_minimal = CategoryLangContentModel(
        ...     name='News',
        ...     slug='news'
        ... )

    See Also:
        - CategoryConfigModel: Parent model containing language-specific content
        - UrlConfigLangModel.category_slugs: Alternative slug mapping
        - ADR-005: URL Flattening (categories at L1)
    """

    name: str = Field(..., description="Category display name")
    slug: str = Field(..., description="URL-safe category slug")
    description: str | None = Field(None, description="Category description for archive pages")


class CategoryConfigModel(BaseModel):
    """Category definition for a collection.

    Defines a category with multilingual translations and Schema.org structured
    data configuration. Categories organize collection items into logical groups
    and generate dedicated archive pages per ADR-004 (Universal Collection Handling).

    Language-specific content (name, slug, description) is stored as dynamic
    fields keyed by language code, allowing full internationalization of the
    category system.

    Attributes:
        id: Unique category identifier used as a reference key. Must be lowercase
            alphanumeric with hyphens (e.g., 'tutorials', 'product-reviews').
            This ID is used in blog post YAML files to assign posts to categories:
            ```yaml
            categories: ['tutorials', 'seo']
            ```
            The ID is language-agnostic; actual displayed names and URLs come
            from language-specific content.
        schema_type: Schema.org structured data type for posts in this category.
            Different categories can have different schemas:
            - 'BlogPosting': Standard blog articles (default)
            - 'HowTo': Tutorial and guide content
            - 'NewsArticle': Time-sensitive news content
            - 'Review': Product/service reviews
            - 'Article': General articles
            This affects the JSON-LD structured data generated for posts in
            this category.

    Dynamic Fields (Language-Specific):
        After instantiation, you add language-specific content as dynamic fields:
        ```python
        category.en = CategoryLangContentModel(name='Tutorials', slug='tutorials')
        category.hr = CategoryLangContentModel(name='Vodiči', slug='vodici')
        ```

    URL Structure (ADR-005: URL Flattening):
        Category archives appear at L1 (root level):
        - /tutorials/ → English category archive
        - /vodici/ → Croatian category archive
        NOT /blog/tutorials/ (category prefix is for breadcrumbs only)

    Examples:
        >>> # Standard blog category
        >>> category_news = CategoryConfigModel(
        ...     id='news',
        ...     schema_type='BlogPosting'
        ... )
        >>> category_news.en = CategoryLangContentModel(
        ...     name='News',
        ...     slug='news',
        ...     description='Latest news and updates'
        ... )
        >>> category_news.hr = CategoryLangContentModel(
        ...     name='Vijesti',
        ...     slug='vijesti',
        ...     description='Najnovije vijesti i ažuriranja'
        ... )

        >>> # Tutorial category with HowTo schema
        >>> category_tutorials = CategoryConfigModel(
        ...     id='tutorials',
        ...     schema_type='HowTo'
        ... )
        >>> category_tutorials.en = CategoryLangContentModel(
        ...     name='Tutorials',
        ...     slug='tutorials',
        ...     description='Step-by-step guides for all skill levels'
        ... )

        >>> # Review category
        >>> category_reviews = CategoryConfigModel(
        ...     id='reviews',
        ...     schema_type='Review'
        ... )
        >>> category_reviews.en = CategoryLangContentModel(
        ...     name='Product Reviews',
        ...     slug='reviews'
        ... )

    Usage in Collection Configuration:
        Categories are defined in the collection configuration:
        ```yaml
        # pages/blog.yaml
        collection_type: blog
        categories:
          - id: tutorials
            schema_type: HowTo
            en:
              name: Tutorials
              slug: tutorials
          - id: news
            schema_type: BlogPosting
            en:
              name: News
              slug: news
        ```

    See Also:
        - CategoryLangContentModel: Language-specific category content
        - CollectionConfigModel.categories: List of category definitions
        - CollectionConfigModel.get_category_info(): Retrieve category data
        - ADR-004: Universal Collection Handling
        - ADR-005: URL Flattening
    """

    id: str = Field(..., description="Unique category identifier")
    schema_type: str = Field(
        default="BlogPosting", description="Schema.org type for posts in this category"
    )

    model_config = ConfigDict(extra="allow")  # Allows language codes as keys (en, hr, etc.)


class BreadcrumbLabelsLangModel(BaseModel):
    """Language-specific breadcrumb labels.

    Provides translated labels for breadcrumb navigation elements. Breadcrumbs
    show the hierarchical path to the current page, even when URLs are flattened
    per ADR-005 (URL Flattening).

    The model uses extra='allow' to permit custom breadcrumb labels beyond the
    standard 'home' and 'blog' fields. This enables collection-specific labels
    like 'portfolio', 'products', 'events', etc.

    Attributes:
        home: Home page breadcrumb label. Typically the first element in every
            breadcrumb trail (e.g., 'Home', 'Početna', 'Accueil').
        blog: Collection root breadcrumb label. The name of the collection shown
            in breadcrumbs (e.g., 'Blog', 'Portfolio', 'Resources'). This should
            match the collection_type but be properly capitalized and translated.

    Dynamic Fields:
        Additional collection-specific labels can be added:
        ```python
        labels.portfolio = 'Portfolio'
        labels.events = 'Events'
        labels.products = 'Products'
        ```

    Breadcrumb Structure:
        Even with flat URLs (ADR-005), breadcrumbs show logical hierarchy:
        - URL: /my-seo-tips/ (flat at L1)
        - Breadcrumbs: Home > Blog > SEO > My SEO Tips (hierarchical)

    Examples:
        >>> # English breadcrumbs
        >>> breadcrumbs_en = BreadcrumbLabelsLangModel(
        ...     home='Home',
        ...     blog='Blog'
        ... )

        >>> # Croatian breadcrumbs (translated)
        >>> breadcrumbs_hr = BreadcrumbLabelsLangModel(
        ...     home='Početna',
        ...     blog='Blog'
        ... )

        >>> # Portfolio collection with custom label
        >>> breadcrumbs_portfolio = BreadcrumbLabelsLangModel(
        ...     home='Home',
        ...     blog='Portfolio'  # Using 'blog' field for collection root
        ... )

        >>> # Extended with custom fields
        >>> breadcrumbs_extended = BreadcrumbLabelsLangModel(
        ...     home='Home',
        ...     blog='Blog'
        ... )
        >>> breadcrumbs_extended.portfolio = 'Portfolio'
        >>> breadcrumbs_extended.products = 'Products'

    Usage in Configuration:
        Defined per language in collection configuration:
        ```yaml
        # pages/blog.yaml
        breadcrumb_labels:
          en:
            home: Home
            blog: Blog
          hr:
            home: Početna
            blog: Blog
        ```

    See Also:
        - CollectionConfigModel.get_breadcrumb_labels(): Retrieve breadcrumb labels
        - ADR-005: URL Flattening (flat URLs, hierarchical breadcrumbs)
        - UrlConfigLangModel: URL structure configuration
    """

    home: str = Field(default="Home", description="Home page breadcrumb label")
    blog: str = Field(default="Blog", description="Collection root breadcrumb label")

    model_config = ConfigDict(extra="allow")  # Allow collection-specific breadcrumb labels


class CollectionConfigModel(BaseModel):
    """Configuration for a collection (_collection.yaml).

    NOTE: As of the 2026-01-29 config unification refactor, this model is
    DEPRECATED for new collections. Collections are now defined as pages with
    collection fields in pages/<name>.yaml (see PageConfigFileStructure).

    This model is maintained for backward compatibility with legacy collection
    configurations and will be removed in a future version.

    For new collections, use PageConfigFileStructure with collection_type field:
    ```yaml
    # pages/blog.yaml (NEW WAY)
    page_id: blog
    collection_type: blog
    schema_type: BlogPosting
    pagination:
      enabled: true
      items_per_page: 9
    ```

    Defines collection-level settings for universal collection handling per
    ADR-004. Supports any collection type dynamically (blog, portfolio, products,
    events, etc.) without hardcoding collection names in the framework.

    Attributes:
        collection_type: Collection type identifier. Can be any string (e.g.,
            'blog', 'portfolio', 'products', 'events', 'testimonials'). This
            identifier determines the collection item folder name:
            pages/<collection_type>-colllection/ (note: 3 L's).
        schema_type: Default Schema.org type for collection items. Used in
            JSON-LD structured data generation. Common values:
            - 'BlogPosting': Blog posts and articles
            - 'Article': General articles
            - 'Product': Products
            - 'Event': Events
            - 'CreativeWork': Generic creative content
        slug_prefix: DEPRECATED. Legacy URL prefix for backward compatibility.
            Use url_config instead for proper multilingual support.
        url_config: Per-language URL configuration (preferred method). Maps
            language codes to UrlConfigLangModel instances containing translated
            URL segments (prefix, tags_prefix, author_prefix, category_slugs).
        categories: List of category definitions. Each category can have
            different Schema.org types and multilingual names/slugs. Categories
            generate archive pages per ADR-004.
        pagination: Pagination configuration controlling how listing pages are
            split across multiple pages. See PaginationConfigModel for details.
        item_layout: Astro layout template name for individual collection items
            (e.g., 'blog-post', 'portfolio-item', 'product-detail'). Must match
            a layout file in templates_astro/src/layouts/.
        listing_layout: Astro layout template name for listing pages showing all
            collection items (e.g., 'blog-listing', 'portfolio-grid'). Used for
            the main collection page and paginated pages.
        category_layout: Astro layout template name for category archive pages
            (e.g., 'blog-category', 'portfolio-category'). These pages list items
            filtered by a specific category.
        default_author: Default author slug applied to all collection items if
            they don't specify their own author. Useful for single-author blogs
            or organizational content.
        breadcrumb_labels: Breadcrumb translations per language. Maps language
            codes to BreadcrumbLabelsLangModel instances. Controls the text
            shown in breadcrumb navigation.

    Collection Processing Phases (ADR-004):
        Collections are processed in 4 universal phases:
        1. PHASE 1 - Item Pages: Generate individual item pages
        2. PHASE 2 - Category Pages: Generate category archive pages
        3. PHASE 3 - Listing Pages: Generate paginated listing pages
        4. PHASE 4 - Tag Pages: Generate tag archive pages (if items have tags)

    URL Structure (ADR-005: URL Flattening):
        - Collection listing: /blog/ (L1)
        - Collection items: /my-post-slug/ (L1, flattened from /blog/my-post-slug/)
        - Category archives: /tutorials/ (L1, flattened from /blog/tutorials/)
        - Pagination: /blog/page/2/ (L2, not flattened)
        - Breadcrumbs: Show logical hierarchy even with flat URLs

    Examples:
        >>> # Blog collection with pagination
        >>> config = CollectionConfigModel(
        ...     collection_type='blog',
        ...     schema_type='BlogPosting',
        ...     pagination=PaginationConfigModel(
        ...         enabled=True,
        ...         items_per_page=9,
        ...         slug_pattern='page/{n}/'
        ...     ),
        ...     categories=[
        ...         CategoryConfigModel(id='tutorials', schema_type='HowTo'),
        ...         CategoryConfigModel(id='news', schema_type='NewsArticle')
        ...     ]
        ... )

        >>> # Portfolio collection with multilingual URLs
        >>> config_portfolio = CollectionConfigModel(
        ...     collection_type='portfolio',
        ...     schema_type='CreativeWork',
        ...     url_config={
        ...         'en': UrlConfigLangModel(prefix='portfolio'),
        ...         'hr': UrlConfigLangModel(prefix='portfolio')
        ...     },
        ...     item_layout='portfolio-item',
        ...     listing_layout='portfolio-grid',
        ...     pagination=PaginationConfigModel(enabled=False)
        ... )

        >>> # Product collection with categories
        >>> config_products = CollectionConfigModel(
        ...     collection_type='products',
        ...     schema_type='Product',
        ...     categories=[
        ...         CategoryConfigModel(id='software', schema_type='SoftwareApplication'),
        ...         CategoryConfigModel(id='hardware', schema_type='Product')
        ...     ],
        ...     item_layout='product-detail',
        ...     listing_layout='product-catalog'
        ... )

    Migration to New Structure:
        Old (collections/<name>/_collection.yaml):
        ```yaml
        collection_type: blog
        schema_type: BlogPosting
        pagination:
          enabled: true
        ```

        New (pages/blog.yaml):
        ```yaml
        page_id: blog
        collection_type: blog
        schema_type: BlogPosting
        pagination:
          enabled: true
        en:
          seo:
            title: Blog
            meta_description: Read our latest articles
          slug: blog
        ```

    See Also:
        - PageConfigFileStructure: New unified configuration model
        - ADR-004: Universal Collection Handling
        - ADR-005: URL Flattening
        - PaginationConfigModel: Pagination configuration
        - CategoryConfigModel: Category definitions
        - UrlConfigLangModel: Per-language URL configuration
    """

    # ADR-004: Dynamic collection type - any string value allowed
    collection_type: str = Field(
        ..., description="Collection type identifier (e.g., 'blog', 'portfolio', 'products')"
    )
    schema_type: str = Field(
        default="BlogPosting", description="Default Schema.org type for collection items"
    )

    # LEGACY: Simple slug prefix (for backwards compatibility)
    slug_prefix: str | None = Field(
        None, description="Legacy URL prefix (deprecated, use url_config instead)"
    )

    # NEW: Per-language URL configuration (takes precedence over slug_prefix)
    url_config: dict[str, UrlConfigLangModel] | None = Field(
        None, description="Per-language URL configuration (preferred method)"
    )

    # Categories with per-language names and slugs
    categories: list[CategoryConfigModel] = Field(
        default_factory=list, description="Category definitions with translations"
    )

    # Listing page generation removed - collections MUST have listings now
    # (see config-unification-refactor plan)

    # Pagination
    pagination: PaginationConfigModel = Field(
        default_factory=PaginationConfigModel,
        description="Pagination configuration for listing pages",
    )

    # Layout templates
    item_layout: str = Field(default="blog-post", description="Astro layout for individual items")
    listing_layout: str = Field(
        default="blog-listing", description="Astro layout for listing pages"
    )
    category_layout: str = Field(
        default="blog-category", description="Astro layout for category archive pages"
    )

    # Default author for all posts in this collection
    default_author: str | None = Field(
        None, description="Default author slug for all posts in collection"
    )

    # Breadcrumb labels per language
    breadcrumb_labels: dict[str, BreadcrumbLabelsLangModel] | None = Field(
        None, description="Breadcrumb label translations per language"
    )

    def get_url_prefix(self, lang_code: str) -> str:
        """Get URL prefix for a specific language.

        Retrieves the collection prefix for a given language, checking url_config
        first (preferred) and falling back to slug_prefix (legacy) if not found.

        Per ADR-005 (URL Flattening), this prefix is used in breadcrumbs and
        logical hierarchy, not in actual item URLs (items are flat at L1).

        Args:
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            URL prefix string for the specified language. Falls back to 'blog'
            if neither url_config nor slug_prefix is configured.

        Examples:
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     url_config={
            ...         'en': UrlConfigLangModel(prefix='blog'),
            ...         'hr': UrlConfigLangModel(prefix='blog')
            ...     }
            ... )
            >>> config.get_url_prefix('en')
            'blog'
            >>> config.get_url_prefix('hr')
            'blog'

            >>> # Fallback to slug_prefix (legacy)
            >>> config_legacy = CollectionConfigModel(
            ...     collection_type='blog',
            ...     slug_prefix='articles'
            ... )
            >>> config_legacy.get_url_prefix('en')
            'articles'

        See Also:
            - UrlConfigLangModel: Contains the prefix field
            - get_tags_prefix(): Get tags prefix for a language
            - get_author_prefix(): Get author prefix for a language
        """
        if self.url_config and lang_code in self.url_config:
            return self.url_config[lang_code].prefix
        return self.slug_prefix or "blog"

    def get_tags_prefix(self, lang_code: str) -> str:
        """Get tags URL prefix for a specific language.

        Retrieves the tags archive prefix for a given language from url_config.
        Falls back to 'tags' if not configured. This prefix is used for tag
        archive pages that list all items with a specific tag.

        Args:
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            Tags URL prefix string for the specified language. Default is 'tags'.

        URL Examples:
            With tags_prefix='tags':
            - /tags/ → Tag index page (if generated)
            - /tags/seo/ → Archive of posts tagged 'seo'

            With tags_prefix='oznake' (Croatian):
            - /oznake/ → Tag index page
            - /oznake/seo/ → Archive of posts tagged 'seo'

        Examples:
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     url_config={
            ...         'en': UrlConfigLangModel(
            ...             prefix='blog',
            ...             tags_prefix='tags'
            ...         ),
            ...         'hr': UrlConfigLangModel(
            ...             prefix='blog',
            ...             tags_prefix='oznake'
            ...         )
            ...     }
            ... )
            >>> config.get_tags_prefix('en')
            'tags'
            >>> config.get_tags_prefix('hr')
            'oznake'

            >>> # Default fallback when not configured
            >>> config_minimal = CollectionConfigModel(collection_type='blog')
            >>> config_minimal.get_tags_prefix('en')
            'tags'

        See Also:
            - UrlConfigLangModel.tags_prefix: Tags prefix configuration
            - get_url_prefix(): Get collection prefix
            - get_author_prefix(): Get author prefix
        """
        if self.url_config and lang_code in self.url_config:
            return self.url_config[lang_code].tags_prefix
        return "tags"

    def get_author_prefix(self, lang_code: str) -> str:
        """Get author URL prefix for a specific language.

        Retrieves the author archive prefix for a given language from url_config.
        Falls back to 'author' if not configured. This prefix is used for author
        profile and archive pages that list all items by a specific author.

        Args:
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            Author URL prefix string for the specified language. Default is 'author'.

        URL Examples:
            With author_prefix='author':
            - /author/john-doe/ → John Doe's profile and post archive

            With author_prefix='autor' (Croatian):
            - /autor/john-doe/ → John Doe's profile and post archive

        Examples:
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     url_config={
            ...         'en': UrlConfigLangModel(
            ...             prefix='blog',
            ...             author_prefix='author'
            ...         ),
            ...         'hr': UrlConfigLangModel(
            ...             prefix='blog',
            ...             author_prefix='autor'
            ...         )
            ...     }
            ... )
            >>> config.get_author_prefix('en')
            'author'
            >>> config.get_author_prefix('hr')
            'autor'

            >>> # Default fallback when not configured
            >>> config_minimal = CollectionConfigModel(collection_type='blog')
            >>> config_minimal.get_author_prefix('en')
            'author'

        See Also:
            - UrlConfigLangModel.author_prefix: Author prefix configuration
            - AuthorModel: Author profile model
            - get_url_prefix(): Get collection prefix
            - get_tags_prefix(): Get tags prefix
        """
        if self.url_config and lang_code in self.url_config:
            return self.url_config[lang_code].author_prefix
        return "author"

    def get_category_slug(self, category_id: str, lang_code: str) -> str:
        """Get translated category slug for a specific language.

        Retrieves the URL slug for a category in a specific language. Checks
        multiple sources in priority order:
        1. url_config[lang_code].category_slugs mapping
        2. Category definition's language-specific content
        3. Falls back to category_id if no translation found

        This enables fully localized category URLs while maintaining consistent
        category identifiers across languages.

        Args:
            category_id: Category identifier as defined in CategoryConfigModel.id
                (e.g., 'tutorials', 'news', 'reviews').
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            Translated category slug for URLs. Falls back to category_id if no
            translation is found.

        URL Structure:
            Per ADR-005 (URL Flattening), category slugs appear at L1:
            - /tutorials/ (English)
            - /vodici/ (Croatian translation)
            NOT /blog/tutorials/ (prefix omitted in URLs)

        Examples:
            >>> # Category defined in url_config.category_slugs
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     url_config={
            ...         'en': UrlConfigLangModel(
            ...             prefix='blog',
            ...             category_slugs={'tutorials': 'tutorials', 'news': 'news'}
            ...         ),
            ...         'hr': UrlConfigLangModel(
            ...             prefix='blog',
            ...             category_slugs={'tutorials': 'vodici', 'news': 'vijesti'}
            ...         )
            ...     }
            ... )
            >>> config.get_category_slug('tutorials', 'en')
            'tutorials'
            >>> config.get_category_slug('tutorials', 'hr')
            'vodici'

            >>> # Category defined in CategoryConfigModel
            >>> category = CategoryConfigModel(id='tutorials')
            >>> category.en = CategoryLangContentModel(name='Tutorials', slug='tutorials')
            >>> category.hr = CategoryLangContentModel(name='Vodiči', slug='vodici')
            >>> config2 = CollectionConfigModel(
            ...     collection_type='blog',
            ...     categories=[category]
            ... )
            >>> config2.get_category_slug('tutorials', 'en')
            'tutorials'
            >>> config2.get_category_slug('tutorials', 'hr')
            'vodici'

            >>> # Fallback to category_id when not translated
            >>> config2.get_category_slug('unknown-category', 'en')
            'unknown-category'

        See Also:
            - CategoryConfigModel: Category definition with translations
            - CategoryLangContentModel: Language-specific category content
            - UrlConfigLangModel.category_slugs: Category slug mapping
            - get_category_info(): Get full category information
        """
        # First check url_config.category_slugs
        if self.url_config and lang_code in self.url_config:
            category_slugs = self.url_config[lang_code].category_slugs
            if category_id in category_slugs:
                return category_slugs[category_id]

        # Then check the category definition itself
        for category in self.categories:
            if category.id == category_id:
                category_dict = category.model_dump()
                lang_content = category_dict.get(lang_code)
                if lang_content and isinstance(lang_content, dict) and "slug" in lang_content:
                    slug = lang_content["slug"]
                    return str(slug) if slug is not None else category_id

        # Fallback to category_id if not found
        return category_id

    def get_category_info(self, category_id: str, lang_code: str) -> dict[str, Any] | None:
        """Get complete category information for a specific language.

        Retrieves all category data (name, slug, description, schema_type) for
        a given category and language. This is the primary method for accessing
        category information when generating category archive pages.

        The method searches through the categories list for a matching ID, then
        extracts language-specific content. Falls back to the first available
        language if the requested language is not found.

        Args:
            category_id: Category identifier as defined in CategoryConfigModel.id
                (e.g., 'tutorials', 'news', 'reviews').
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            Dictionary containing category information with keys:
            - 'id': Category identifier (str)
            - 'schema_type': Schema.org type (str)
            - 'name': Display name (str)
            - 'slug': URL slug (str)
            - 'description': Description text (str | None)

            Returns None if category_id is not found in categories list.

        Usage:
            Used by the generator when creating category archive pages to populate
            page metadata, breadcrumbs, and structured data.

        Examples:
            >>> category = CategoryConfigModel(
            ...     id='tutorials',
            ...     schema_type='HowTo'
            ... )
            >>> category.en = CategoryLangContentModel(
            ...     name='Tutorials',
            ...     slug='tutorials',
            ...     description='Step-by-step guides'
            ... )
            >>> category.hr = CategoryLangContentModel(
            ...     name='Vodiči',
            ...     slug='vodici',
            ...     description='Vodiči korak po korak'
            ... )
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     categories=[category]
            ... )
            >>> info_en = config.get_category_info('tutorials', 'en')
            >>> info_en
            {'id': 'tutorials', 'schema_type': 'HowTo', 'name': 'Tutorials', 'slug': 'tutorials', 'description': 'Step-by-step guides'}

            >>> info_hr = config.get_category_info('tutorials', 'hr')
            >>> info_hr
            {'id': 'tutorials', 'schema_type': 'HowTo', 'name': 'Vodiči', 'slug': 'vodici', 'description': 'Vodiči korak po korak'}

            >>> # Category not found
            >>> config.get_category_info('nonexistent', 'en')
            None

            >>> # Language not found, falls back to first available
            >>> info_fallback = config.get_category_info('tutorials', 'de')
            >>> info_fallback['name']  # Will be 'Tutorials' (from 'en')
            'Tutorials'

        See Also:
            - CategoryConfigModel: Category definition model
            - CategoryLangContentModel: Language-specific category content
            - get_category_slug(): Get only the slug for a category
        """
        for category in self.categories:
            if category.id == category_id:
                # Get language-specific content
                category_dict = category.model_dump()
                lang_content = category_dict.get(lang_code)
                if lang_content:
                    return {"id": category_id, "schema_type": category.schema_type, **lang_content}
                # Fallback to first available language
                for key, value in category_dict.items():
                    if isinstance(value, dict) and "name" in value:
                        return {"id": category_id, "schema_type": category.schema_type, **value}
        return None

    def get_pagination_slug(self, lang_code: str) -> str:
        """Get pagination slug pattern for a specific language.

        Retrieves the pagination URL pattern for a given language. The pattern
        includes a {n} placeholder that will be replaced with the actual page
        number during generation.

        If pagination.slug_pattern is a dictionary, returns the language-specific
        pattern. If it's a string, returns that pattern for all languages.

        Args:
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            Pagination slug pattern with {n} placeholder for page number.
            Default is 'page/{n}/' if language not found in dictionary.

        URL Examples:
            With slug_pattern='page/{n}/':
            - /blog/ → Page 1 (no pagination suffix)
            - /blog/page/2/ → Page 2
            - /blog/page/3/ → Page 3

            With slug_pattern={'en': 'page/{n}/', 'hr': 'stranica/{n}/'}:
            - /blog/ → Page 1 (English)
            - /blog/page/2/ → Page 2 (English)
            - /blog/stranica/2/ → Page 2 (Croatian)

        Examples:
            >>> # String pattern (same for all languages)
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     pagination=PaginationConfigModel(
            ...         enabled=True,
            ...         slug_pattern='page/{n}/'
            ...     )
            ... )
            >>> config.get_pagination_slug('en')
            'page/{n}/'
            >>> config.get_pagination_slug('hr')
            'page/{n}/'

            >>> # Dictionary pattern (per-language)
            >>> config_i18n = CollectionConfigModel(
            ...     collection_type='blog',
            ...     pagination=PaginationConfigModel(
            ...         enabled=True,
            ...         slug_pattern={
            ...             'en': 'page/{n}/',
            ...             'hr': 'stranica/{n}/',
            ...             'de': 'seite/{n}/'
            ...         }
            ...     )
            ... )
            >>> config_i18n.get_pagination_slug('en')
            'page/{n}/'
            >>> config_i18n.get_pagination_slug('hr')
            'stranica/{n}/'
            >>> config_i18n.get_pagination_slug('de')
            'seite/{n}/'

            >>> # Language not in dictionary, falls back to default
            >>> config_i18n.get_pagination_slug('fr')
            'page/{n}/'

        See Also:
            - PaginationConfigModel: Pagination configuration
            - PaginationConfigModel.slug_pattern: Pattern configuration
        """
        if isinstance(self.pagination.slug_pattern, dict):
            return self.pagination.slug_pattern.get(lang_code, "page/{n}/")
        return self.pagination.slug_pattern

    def get_breadcrumb_labels(self, lang_code: str) -> dict[str, str]:
        """Get breadcrumb labels for a specific language.

        Retrieves all breadcrumb label translations for a given language. These
        labels are used in breadcrumb navigation to show the hierarchical path
        to the current page.

        Per ADR-005 (URL Flattening), breadcrumbs show logical hierarchy even
        when URLs are flat. For example, a blog post at /my-post/ (flat URL)
        shows breadcrumbs like "Home > Blog > Category > My Post".

        Args:
            lang_code: ISO 639-1 language code (e.g., 'en', 'hr', 'de').

        Returns:
            Dictionary of breadcrumb labels with standard keys:
            - 'home': Home page label (e.g., 'Home', 'Početna')
            - 'blog': Collection root label (e.g., 'Blog', 'Portfolio')

            Additional collection-specific keys may be present if defined in
            BreadcrumbLabelsLangModel.

            Falls back to {'home': 'Home', 'blog': 'Blog'} if language not found.

        Breadcrumb Structure:
            Standard blog post breadcrumbs:
            Home > Blog > Category > Post Title

            Where:
            - "Home" comes from labels['home']
            - "Blog" comes from labels['blog']
            - "Category" comes from category name
            - "Post Title" is the post title

        Examples:
            >>> config = CollectionConfigModel(
            ...     collection_type='blog',
            ...     breadcrumb_labels={
            ...         'en': BreadcrumbLabelsLangModel(
            ...             home='Home',
            ...             blog='Blog'
            ...         ),
            ...         'hr': BreadcrumbLabelsLangModel(
            ...             home='Početna',
            ...             blog='Blog'
            ...         )
            ...     }
            ... )
            >>> config.get_breadcrumb_labels('en')
            {'home': 'Home', 'blog': 'Blog'}
            >>> config.get_breadcrumb_labels('hr')
            {'home': 'Početna', 'blog': 'Blog'}

            >>> # Language not configured, falls back to defaults
            >>> config.get_breadcrumb_labels('de')
            {'home': 'Home', 'blog': 'Blog'}

            >>> # Portfolio collection with custom labels
            >>> config_portfolio = CollectionConfigModel(
            ...     collection_type='portfolio',
            ...     breadcrumb_labels={
            ...         'en': BreadcrumbLabelsLangModel(
            ...             home='Home',
            ...             blog='Portfolio'  # Using 'blog' field for collection
            ...         )
            ...     }
            ... )
            >>> config_portfolio.get_breadcrumb_labels('en')
            {'home': 'Home', 'blog': 'Portfolio'}

        See Also:
            - BreadcrumbLabelsLangModel: Breadcrumb label configuration
            - ADR-005: URL Flattening (flat URLs, hierarchical breadcrumbs)
        """
        if self.breadcrumb_labels and lang_code in self.breadcrumb_labels:
            return self.breadcrumb_labels[lang_code].model_dump()
        return {"home": "Home", "blog": "Blog"}
