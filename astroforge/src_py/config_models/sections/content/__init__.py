"""Content Display Section Models Package.

This package provides comprehensive Pydantic models for displaying various types
of editorial and media content in the ASTROFORGE static site generation framework.

The content sections enable rich, interactive content experiences including blog
posts, portfolios, galleries, videos, timelines, accordions, and tabbed interfaces.
All models integrate with Schema.org structured data for optimal SEO.

Package Organization:
    blog.py:
        - BlogAuthorModel: Author metadata with image and profile links
        - BlogPostCardModel: Individual blog post for listing pages
        - BlogListingSectionContentModel: Paginated blog post listings

    media.py:
        - PortfolioProjectModel: Portfolio project/case study cards
        - PortfolioGridSectionContentModel: Filterable portfolio grid
        - GalleryImageModel: Individual gallery image with caption
        - ImageGallerySectionContentModel: Image gallery with lightbox
        - VideoEmbedSectionContentModel: Video embeds (YouTube, Vimeo, direct)

    interactive.py:
        - TimelineItemModel: Chronological timeline events
        - TimelineSectionContentModel: Vertical timeline display
        - AccordionItemModel: Collapsible content panels
        - AccordionSectionContentModel: Multi-panel accordion
        - TabItemModel: Individual tabs (content or navigation)
        - TabsSectionContentModel: Tabbed interface

Key Features:
    1. **Universal Collection Integration**:
       Blog and portfolio sections work seamlessly with the universal collection
       system (ADR-004). Collections are defined in `pages/<name>.yaml` with
       items in `pages/<name>-colllection/` folders (3 L's).

    2. **Schema.org Structured Data**:
       All content sections map to appropriate Schema.org types:
       - BlogPosting: Individual blog posts
       - Blog + ItemList: Blog listings
       - CreativeWork: Portfolio projects
       - ImageGallery: Image galleries
       - VideoObject: Video embeds
       - FAQPage: FAQ accordions
       - HowTo: Step-by-step accordions

    3. **Accessibility First**:
       - Semantic HTML with proper ARIA attributes
       - Keyboard navigation support
       - Screen reader compatibility
       - Focus management

    4. **SEO Optimization**:
       - Server-side rendering (all content in HTML)
       - Structured data for rich results
       - Proper meta tags and Open Graph
       - Mobile-friendly responsive design

    5. **Progressive Enhancement**:
       - Core functionality works without JavaScript
       - JavaScript adds interactivity (filters, lightbox, tabs)
       - Graceful degradation for older browsers

Content Section Hierarchy:
    Editorial Content:
        - Blog posts and articles (BlogListingSectionContentModel)
        - Portfolio/case studies (PortfolioGridSectionContentModel)

    Media Content:
        - Image galleries (ImageGallerySectionContentModel)
        - Video embeds (VideoEmbedSectionContentModel)

    Interactive Content:
        - Chronological timelines (TimelineSectionContentModel)
        - Collapsible accordions (AccordionSectionContentModel)
        - Tabbed interfaces (TabsSectionContentModel)

Collection System Integration:
    Blog and portfolio sections support the universal collection handling system:

    1. **Define Collection** in `pages/blog.yaml`::

        page_id: blog
        collection_type: "blog"
        schema_type: "BlogPosting"
        item_template: "blog-post"
        pagination:
          enabled: true
          posts_per_page: 12
        categories:
          - SEO
          - Development

    2. **Add Collection Items** in `pages/blog-colllection/*.yaml`::

        title: "My Blog Post"
        slug: "my-blog-post"
        excerpt: "Post summary..."
        date_published: "2024-01-15T10:00:00Z"
        categories: ["SEO"]
        tags: ["technical-seo"]

    3. **Generator Creates**:
       - Item pages: /post-slug/ (PHASE 1)
       - Category archives: /category-slug/ (PHASE 2)
       - Paginated listings: /blog/, /blog/page/2/ (PHASE 3)
       - Tag archives: /tag/tag-slug/ (PHASE 4)

URL Flattening (ADR-005):
    Collection items and category archives are flattened to L1 (root level):
        - Item URL: /post-slug/ (not /blog/post-slug/)
        - Category URL: /category-slug/ (not /blog/category-slug/)
        - Breadcrumbs show virtual hierarchy: Home > Blog > Category > Post

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[BlogPostCardModel], list[str]
    - Comprehensive docstrings with Google-style formatting
    - Type-safe field definitions with Pydantic validation
    - No legacy Optional[] or List[] imports needed

Usage Examples:
    Blog listing with pagination::

        >>> blog_section = BlogListingSectionContentModel(
        ...     title="Latest Articles",
        ...     subtitle="Expert insights on web development",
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

    Portfolio grid with filtering::

        >>> portfolio = PortfolioGridSectionContentModel(
        ...     title="Our Work",
        ...     categories=["Web Design", "Mobile Apps", "Branding"],
        ...     projects=[
        ...         PortfolioProjectModel(
        ...             title="E-commerce Platform",
        ...             slug="ecommerce-platform",
        ...             category="Web Design",
        ...             thumbnail_src="/images/portfolio/ecommerce.jpg",
        ...             thumbnail_alt="E-commerce platform"
        ...         )
        ...     ],
        ...     show_filter=True
        ... )

    Image gallery with lightbox::

        >>> gallery = ImageGallerySectionContentModel(
        ...     title="Photo Gallery",
        ...     images=[
        ...         GalleryImageModel(
        ...             src="/images/gallery/photo1.jpg",
        ...             alt="Beautiful sunset",
        ...             caption="Mount Rainier, WA"
        ...         )
        ...     ]
        ... )

    Video embed (YouTube)::

        >>> video = VideoEmbedSectionContentModel(
        ...     title="Product Demo",
        ...     video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        ...     video_type="youtube",
        ...     aspect_ratio="16:9"
        ... )

    Timeline (company history)::

        >>> timeline = TimelineSectionContentModel(
        ...     title="Our Journey",
        ...     items=[
        ...         TimelineItemModel(
        ...             title="Company Founded",
        ...             date="2020-01",
        ...             description="Started with a vision...",
        ...             icon="rocket"
        ...         )
        ...     ]
        ... )

    FAQ accordion::

        >>> faq = AccordionSectionContentModel(
        ...     title="Frequently Asked Questions",
        ...     items=[
        ...         AccordionItemModel(
        ...             title="How do I get started?",
        ...             content="First, install dependencies...",
        ...             is_open=True
        ...         )
        ...     ],
        ...     allow_multiple=False
        ... )

    Tabbed content::

        >>> tabs = TabsSectionContentModel(
        ...     title="Product Features",
        ...     items=[
        ...         TabItemModel(label="Overview", content="General info..."),
        ...         TabItemModel(label="Technical", content="Tech specs...")
        ...     ],
        ...     mode="content"
        ... )

    Navigation tabs (ADR-006)::

        >>> nav_tabs = TabsSectionContentModel(
        ...     title="Our Services",
        ...     items=[
        ...         TabItemModel(label="Web Dev", url="/services/web", is_active=True),
        ...         TabItemModel(label="SEO", url="/services/seo")
        ...     ],
        ...     mode="navigation"
        ... )

Integration Points:
    - Generator: src_py/generator/helpers/collection_pages.py
    - Components: templates_astro/src/components/sections/
    - Validation: src_py/config_models/validation/
    - Type Registry: src_py/config_models/registry.py

Module Exports
==============

All content display models are exported from this module for convenient importing.
The __all__ list below includes 12+ models organized by content category:
- Blog models (3)
- Media models (5)
- Interactive models (6)

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-006-tab-navigation-mode.md
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/UNIVERSAL-COLLECTIONS.md
    - src_py/generator/helpers/collection_pages.py
    - templates_astro/src/components/sections/
"""

from .blog import (
    BlogAuthorModel,
    BlogListingSectionContentModel,
    BlogPostCardModel,
)
from .interactive import (
    AccordionItemModel,
    AccordionSectionContentModel,
    TabItemModel,
    TabsSectionContentModel,
    TimelineItemModel,
    TimelineSectionContentModel,
)
from .media import (
    GalleryImageModel,
    ImageGallerySectionContentModel,
    PortfolioGridSectionContentModel,
    PortfolioProjectModel,
    VideoEmbedSectionContentModel,
)

__all__ = [
    # Blog models
    "BlogAuthorModel",
    "BlogPostCardModel",
    "BlogListingSectionContentModel",
    # Media models
    "PortfolioProjectModel",
    "PortfolioGridSectionContentModel",
    "GalleryImageModel",
    "ImageGallerySectionContentModel",
    "VideoEmbedSectionContentModel",
    # Interactive models
    "TimelineItemModel",
    "TimelineSectionContentModel",
    "AccordionItemModel",
    "AccordionSectionContentModel",
    "TabItemModel",
    "TabsSectionContentModel",
]
