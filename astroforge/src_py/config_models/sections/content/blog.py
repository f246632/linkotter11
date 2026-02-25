"""Blog Listing Section Models.

This module provides Pydantic models for blog post listings, author information,
and blog post card displays in the ASTROFORGE static site generation framework.

Blog sections support the universal collection system, where blog posts are stored
in `pages/blog-colllection/` folders and rendered using collection-aware generators.

Module Structure:
    - BlogAuthorModel: Author metadata with image and URL
    - BlogPostCardModel: Individual blog post for listing displays
    - BlogListingSectionContentModel: Section containing multiple blog posts

Schema.org Integration:
    - BlogPosting: Individual blog posts with structured data
    - Blog + ItemList: Blog listing pages with post collections
    - Person: Author information with proper attribution

Collection System Integration:
    This module works with the universal collection handling system (ADR-004).
    Blog posts are:
        1. Defined in `pages/blog.yaml` with `collection_type: "blog"`
        2. Items stored in `pages/blog-colllection/*.yaml` (3 L's)
        3. Processed through `process_collection_items_universal()`
        4. Rendered with pagination, categories, and tag archives

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[BlogPostCardModel], list[str]
    - Comprehensive docstrings with Examples sections
    - Type-safe field definitions

Example:
    Basic blog listing::

        >>> blog_section = BlogListingSectionContentModel(
        ...     title="Latest Posts",
        ...     subtitle="News and updates from our team",
        ...     posts=[
        ...         BlogPostCardModel(
        ...             title="Getting Started with ASTROFORGE",
        ...             slug="getting-started",
        ...             excerpt="Learn the basics...",
        ...             date_published="2024-01-15T10:00:00Z",
        ...             author=BlogAuthorModel(name="Jane Doe", slug="jane-doe")
        ...         )
        ...     ],
        ...     show_pagination=True,
        ...     posts_per_page=12
        ... )

    With categories and tags::

        >>> post = BlogPostCardModel(
        ...     title="Advanced SEO Tips",
        ...     slug="advanced-seo-tips",
        ...     excerpt="Master technical SEO...",
        ...     date_published="2024-02-01T10:00:00Z",
        ...     categories=["SEO", "Marketing"],
        ...     category_url="/category/seo",
        ...     tags=["technical-seo", "on-page"],
        ...     reading_time=8,
        ...     is_featured=True
        ... )

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/UNIVERSAL-COLLECTIONS.md
    - src_py/generator/helpers/collection_pages.py
"""

from pydantic import BaseModel, Field

from ..base import BaseSectionContent


class BlogAuthorModel(BaseModel):
    """Blog post author information.

    Represents author metadata for blog posts, including display information
    and optional profile page linking. Used for proper attribution in blog
    post cards and detail pages.

    This model can be used in two contexts:
        1. Inline author data within blog post YAML files
        2. Referenced author data from an authors collection

    Schema.org Mapping:
        Maps to Schema.org Person type with:
            - name → Person.name
            - image → Person.image
            - url → Person.url

    Attributes:
        name (str): Author's display name (required).
            Example: "Jane Doe" or "Dr. John Smith"
        slug (str): URL-safe identifier for the author (required).
            Used for generating author archive pages and URLs.
            Example: "jane-doe" or "john-smith"
        image (str | None): Path to author's profile photo.
            Should be optimized for web display (typically 200x200px).
            Example: "/images/authors/jane.jpg"
        url (str | None): Explicit author page URL with language prefix.
            If set, overrides auto-generated author archive URL.
            Example: "/en/author/jane-doe" or "https://example.com/team/jane"

    Example:
        Basic author::

            >>> author = BlogAuthorModel(
            ...     name="Jane Doe",
            ...     slug="jane-doe"
            ... )

        Full author with image and custom URL::

            >>> author = BlogAuthorModel(
            ...     name="Dr. Jane Doe",
            ...     slug="jane-doe",
            ...     image="/images/authors/jane.jpg",
            ...     url="/en/author/jane-doe"
            ... )

        External author profile::

            >>> author = BlogAuthorModel(
            ...     name="Guest Writer",
            ...     slug="guest",
            ...     url="https://guestsite.com/about"
            ... )

    Note:
        When using the universal collection system, authors can be defined
        in a separate `authors-colllection/` folder and referenced by slug
        in blog post files.
    """

    name: str
    slug: str
    image: str | None = None
    url: str | None = None


class BlogPostCardModel(BaseModel):
    """Individual blog post card for listing pages.

    Represents a single blog post in listing pages (blog homepage, category
    archives, tag archives, search results). Contains all display metadata
    needed to render a blog post preview card.

    This model is typically populated by the collection generator from YAML
    files in `pages/blog-colllection/*.yaml` and rendered in listing sections.

    URL Structure (ADR-005):
        Blog post URLs are FLATTENED to L1 (root level):
            - URL: /post-slug/ (flat)
            - Breadcrumbs: Home > Blog > Category > Post Title (hierarchical)

    Schema.org Mapping:
        Maps to Schema.org BlogPosting with:
            - title → BlogPosting.headline
            - excerpt → BlogPosting.description
            - featured_image_src → BlogPosting.image
            - author → BlogPosting.author (Person)
            - date_published → BlogPosting.datePublished
            - url → BlogPosting.url

    Attributes:
        title (str): Post title (required).
            Should be compelling and SEO-optimized.
            Example: "10 Advanced SEO Tips for 2024"
        slug (str): URL-safe identifier (required).
            Used for generating the post URL.
            Example: "advanced-seo-tips-2024"
        excerpt (str): Post excerpt or summary (required).
            Typically 150-200 characters for optimal display.
            Example: "Learn cutting-edge SEO techniques that will boost..."
        featured_image_src (str | None): Path to featured/hero image.
            Should be optimized for web (typically 1200x630px for social sharing).
            Example: "/images/blog/seo-tips.jpg"
        featured_image_alt (str | None): Alt text for featured image.
            Required for accessibility when image is present.
            Example: "Dashboard showing SEO metrics and analytics"
        author (BlogAuthorModel | None): Author information.
            Can be inline or referenced from authors collection.
        date_published (str): Publication date in ISO 8601 format (required).
            Used for sorting and display. Format: YYYY-MM-DDTHH:MM:SSZ
            Example: "2024-01-15T10:00:00Z"
        categories (list[str]): Category names for display.
            Used for categorization and filtering. First category used for breadcrumbs.
            Example: ["SEO", "Marketing"]
        category_url (str | None): URL to the primary category archive page.
            Auto-generated if not provided. Example: "/category/seo"
        tags (list[str]): Tag slugs for filtering and related content.
            Used for tag archives and related post discovery.
            Example: ["technical-seo", "on-page", "2024"]
        reading_time (int | None): Estimated reading time in minutes.
            Calculated from word count (typically 200-250 words per minute).
            Example: 8
        url (str | None): Full URL to the post detail page.
            Auto-generated if not provided. Example: "/my-blog-post"
        is_featured (bool): Whether to highlight this post.
            Featured posts may appear larger or in special positions.
            Default: False

    Example:
        Basic blog post::

            >>> post = BlogPostCardModel(
            ...     title="Getting Started with ASTROFORGE",
            ...     slug="getting-started",
            ...     excerpt="Learn how to build your first static site...",
            ...     date_published="2024-01-15T10:00:00Z"
            ... )

        Full blog post with all metadata::

            >>> post = BlogPostCardModel(
            ...     title="Advanced SEO Tips for E-commerce",
            ...     slug="advanced-seo-ecommerce",
            ...     excerpt="Master technical SEO for online stores...",
            ...     featured_image_src="/images/blog/seo-ecommerce.jpg",
            ...     featured_image_alt="E-commerce SEO dashboard",
            ...     author=BlogAuthorModel(
            ...         name="Jane Smith",
            ...         slug="jane-smith",
            ...         image="/images/authors/jane.jpg"
            ...     ),
            ...     date_published="2024-02-01T10:00:00Z",
            ...     categories=["SEO", "E-commerce"],
            ...     category_url="/category/seo",
            ...     tags=["technical-seo", "ecommerce", "conversion"],
            ...     reading_time=8,
            ...     url="/advanced-seo-ecommerce",
            ...     is_featured=True
            ... )

        Featured post for homepage::

            >>> featured = BlogPostCardModel(
            ...     title="Year in Review: 2024",
            ...     slug="year-review-2024",
            ...     excerpt="Our biggest achievements this year...",
            ...     date_published="2024-12-31T10:00:00Z",
            ...     is_featured=True
            ... )

    Note:
        Blog posts are processed in PHASE 1 of collection generation using
        `process_collection_items_universal()`. The generator auto-populates
        fields like `url` and `category_url` if not explicitly set.
    """

    title: str
    slug: str
    excerpt: str
    featured_image_src: str | None = None
    featured_image_alt: str | None = None
    author: BlogAuthorModel | None = None
    date_published: str
    categories: list[str] = Field(default_factory=list)
    category_url: str | None = None
    tags: list[str] = Field(default_factory=list)
    reading_time: int | None = None
    url: str | None = None
    is_featured: bool = False


class BlogListingSectionContentModel(BaseSectionContent):
    """Blog listing section for displaying collections of blog posts.

    This section type is used to display blog posts in various contexts:
        - Blog homepage (all posts)
        - Category archive pages (filtered by category)
        - Tag archive pages (filtered by tag)
        - Author archive pages (filtered by author)
        - Search results pages

    The section is automatically populated by the collection generator during
    PHASE 3 (Listing Pages) when `pagination.enabled = true` in the collection
    page configuration.

    Pagination:
        When `show_pagination = true`, the generator creates multiple pages:
            - /blog/ (page 1)
            - /blog/page/2/
            - /blog/page/3/
            etc.

    Schema.org Mapping:
        Maps to combined Blog + ItemList structure:
            - @type: ["Blog", "ItemList"]
            - Blog.blogPost → array of BlogPosting items
            - ItemList.itemListElement → ordered list with position metadata

    Component Variants:
        The corresponding Astro component supports multiple layouts:
            - grid: Standard card grid (2-3 columns)
            - list: Vertical list with larger previews
            - masonry: Pinterest-style masonry layout
            - featured: Large featured post + grid of others

    Attributes:
        title (str | None): Section title.
            Typically describes the content scope.
            Examples: "Latest Articles", "SEO Blog Posts", "Articles by Jane Doe"
        subtitle (str | None): Section subtitle or description.
            Provides additional context about the listing.
            Example: "Expert insights on web development and SEO"
        posts (list[BlogPostCardModel]): List of blog post cards to display.
            Populated by the collection generator. Posts are pre-filtered and
            sorted according to the page context (category, tag, date, etc.).
            Default: []
        show_pagination (bool): Whether to show pagination controls.
            If True, displays page numbers and next/prev navigation.
            If False, shows all posts on a single page (use for sidebars/widgets).
            Default: False
        posts_per_page (int): Number of posts per page when paginating.
            Recommended: 9 or 12 for grid layouts, 6 for list layouts.
            Default: 9

    Example:
        Blog homepage with pagination::

            >>> blog_home = BlogListingSectionContentModel(
            ...     title="Latest Articles",
            ...     subtitle="Expert insights on web development",
            ...     posts=[...],  # Populated by generator
            ...     show_pagination=True,
            ...     posts_per_page=12
            ... )

        Category archive page::

            >>> category_archive = BlogListingSectionContentModel(
            ...     title="SEO Articles",
            ...     subtitle="Master search engine optimization",
            ...     posts=[...],  # Filtered by category
            ...     show_pagination=True,
            ...     posts_per_page=9
            ... )

        Sidebar widget (no pagination)::

            >>> recent_posts = BlogListingSectionContentModel(
            ...     title="Recent Posts",
            ...     posts=[...],  # Limited to 5 most recent
            ...     show_pagination=False
            ... )

        Featured section on homepage::

            >>> featured_blog = BlogListingSectionContentModel(
            ...     title="Featured Articles",
            ...     subtitle="Our most popular content",
            ...     posts=[...],  # Pre-filtered for is_featured=true
            ...     show_pagination=False
            ... )

    Collection System Integration:
        This section works with the universal collection system:

        1. Define blog collection in `pages/blog.yaml`::

            page_id: blog
            collection_type: "blog"
            schema_type: "BlogPosting"
            item_template: "blog-post"
            pagination:
              enabled: true
              posts_per_page: 12

        2. Add blog posts in `pages/blog-colllection/*.yaml`

        3. Generator automatically creates:
            - Item pages: /post-slug/ (PHASE 1)
            - Category archives: /category-slug/ (PHASE 2)
            - Listing pages: /blog/, /blog/page/2/ (PHASE 3)
            - Tag archives: /tag/tag-slug/ (PHASE 4)

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md
        - src_py/generator/helpers/collection_pages.py (PHASE 3 implementation)
        - templates_astro/src/components/sections/BlogListing.astro
    """

    title: str | None = None
    subtitle: str | None = None
    posts: list[BlogPostCardModel] = Field(default_factory=list)
    show_pagination: bool = False
    posts_per_page: int = 9
