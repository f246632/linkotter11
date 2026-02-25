"""Collection Configuration Models Package - Universal Content Management.

This package provides comprehensive Pydantic models for managing content collections
in the ASTROFORGE static site generation framework. Collections enable flexible,
scalable content management for any collection type (blog, portfolio, products,
team members, events, etc.) through the universal collection handling system
(ADR-004).

Core Philosophy
===============

The collection system is built on the principle of **universal collection handling**:

1. **Any Collection Type**: Define collections using generic `collection_type` field
   in `pages/<name>.yaml`. Works with blog, portfolio, products, team, events, etc.

2. **Standardized Folder Structure**: Collection items live in `pages/<name>-colllection/`
   folders (3 L's, not 2) with automatic discovery and processing.

3. **Separation of Concerns**: Configuration (collection-level settings) is separate
   from content (individual items), enabling efficient bulk operations.

4. **Type-Safe Validation**: All collection items are validated against their
   corresponding models before processing.

5. **Multilingual Support**: Collections support per-language content, URLs, and
   pagination through LanguageModel.

Package Organization
====================

authors.py: Author Profile Models
    Models for author/creator profiles used across collections:
    - AuthorModel: Complete author with bio, credentials, social links
    - AuthorLangContentModel: Multilingual author content
    - AuthorCredentialModel: Educational/professional credentials
    - AuthorSocialModel: Social media profile links
    - AuthorEmployerModel: Employment history and organization

blog_posts.py: Blog Post Content Models
    Comprehensive models for blog content management:
    - BlogPostModel: Complete blog post with all metadata
    - BlogPostLangContentModel: Multilingual blog post content
    - BlogPostAuthorRefModel: Author reference with name and slug
    - BlogPostEventModel: Event mention within blog post
    - BlogPostProductRefModel: Product mention/reference
    - BlogPostMentionModel: Generic mention of external entity
    - BlogPostCtaSectionModel: Call-to-action for blog posts
    - LeadMagnetSectionModel: Lead capture offer

config.py: Collection Configuration Models
    Configuration for managing collections at the site level:
    - CollectionConfigModel: Root collection configuration
    - CategoryConfigModel: Category taxonomy for filtering
    - CategoryLangContentModel: Multilingual category content
    - PaginationConfigModel: Pagination settings and behavior
    - UrlConfigLangModel: Per-language URL configuration
    - BreadcrumbLabelsLangModel: Breadcrumb labels in multiple languages

references.py: Cross-Collection Reference Models
    Models for linking between collections and pages:
    - RelatedPageRefModel: Reference to a related page
    - RelatedPagesSectionContentModel: Section showing related content

Key Features
============

1. **Universal Collection System (ADR-004)**
   - Define ANY collection type in `pages/<name>.yaml` with `collection_type` field
   - Collection items stored in `pages/<name>-colllection/` folders
   - No hardcoded collection names - works with dynamic collection types
   - Automatic item discovery and processing

2. **Multilingual Support**
   - Per-collection language configuration
   - Language-specific URLs and slugs
   - Translated category names and labels
   - Automatic hreflang generation

3. **Taxonomy and Filtering**
   - Flexible category system for content organization
   - Tag support for cross-collection discovery
   - Category archive page generation (Phase 2)
   - Tag archive page generation (Phase 4)

4. **Pagination**
   - Configurable items per page
   - Per-language pagination
   - Automatic pagination page generation (Phase 3)
   - URL structure customization

5. **Author Management**
   - Author profiles with credentials
   - Employment history tracking
   - Social media integration
   - Author biography and images

6. **Schema.org Integration**
   - BlogPosting schema for blog items
   - Person schema for authors
   - Organization schema for employers
   - ItemList schema for collections

7. **Related Content**
   - Cross-collection references
   - Related posts discovery
   - Related pages recommendations
   - Internal linking for SEO

Collection Processing Phases
============================

All collections go through 4 standard processing phases:

| Phase | What Happens | Generator Method |
|-------|--------------|------------------|
| PHASE 1 | Item pages generated | process_collection_items_universal() |
| PHASE 2 | Category archives | process_categories() |
| PHASE 3 | Paginated listings | process_pagination() |
| PHASE 4 | Tag archives | process_tags() |

Folder Structure
================

```
config/<project>/pages/
├── home.yaml                    # Regular page
├── blog.yaml                    # Collection page (with collection_type)
├── blog-colllection/            # 3 L's - collection items folder
│   ├── post-1.yaml              # BlogPostModel
│   ├── post-2.yaml
│   └── post-3.yaml
├── team.yaml                    # Another collection
└── team-colllection/            # 3 L's
    ├── alice.yaml
    └── bob.yaml
```

URL Structure (ADR-005: URL Flattening)
========================================

Collection items and category archives are flattened to L1 (root level):

```
URL Structure:
/blog/                          # Collection listing (unchanged)
├── /my-post-slug/              # Collection item (FLATTENED)
├── /category-slug/             # Category archive (FLATTENED)
└── /blog/page/2/               # Pagination (L2)

Virtual Hierarchy for Breadcrumbs:
/my-post-slug/  →  Home > Blog > Category > My Post
```

Usage Examples
==============

Creating a blog post collection::

    from src_py.config_models.collections import (
        BlogPostModel,
        BlogPostLangContentModel,
        BlogPostAuthorRefModel,
    )

    blog_post = BlogPostModel(
        title="Getting Started with ASTROFORGE",
        slug="getting-started",
        excerpt="Learn the basics of ASTROFORGE",
        lang_content=BlogPostLangContentModel(
            en={
                'title': 'Getting Started with ASTROFORGE',
                'excerpt': 'Learn the basics',
                'body_html': '<p>Content here</p>'
            }
        ),
        author=BlogPostAuthorRefModel(name="Jane Doe", slug="jane-doe"),
        date_published="2024-01-15T10:00:00Z",
        categories=["tutorial"],
        tags=["beginner", "astroforge"]
    )

Configuring a collection::

    from src_py.config_models.collections import CollectionConfigModel

    collection = CollectionConfigModel(
        collection_type="blog",
        schema_type="BlogPosting",
        item_template="blog-post",
        pagination=PaginationConfigModel(
            enabled=True,
            posts_per_page=12
        ),
        categories=[
            CategoryConfigModel(name="Tutorial", slug="tutorial"),
            CategoryConfigModel(name="News", slug="news")
        ]
    )

Querying related content::

    from src_py.config_models.collections import RelatedPageRefModel

    related = RelatedPageRefModel(
        title="Related: Advanced Python Tips",
        url="/advanced-python-tips",
        thumbnail="/images/python-tips.jpg"
    )

Best Practices
==============

1. **Consistent Slugs**: Use lowercase, hyphenated slugs for all content items
2. **Rich Metadata**: Include author, date, and categories for better filtering
3. **SEO Optimization**: Write compelling excerpts and add relevant tags
4. **Author Profiles**: Complete author bios increase credibility
5. **Category Limits**: Keep 3-8 categories to avoid overwhelming users
6. **Pagination**: 12-20 items per page works well for most sites
7. **Related Content**: Link related posts to increase engagement

Architecture Decision Records
=============================

Related ADRs explaining design decisions:

- ADR-004-universal-collection-handling.md: Why generic collections work
- ADR-005-url-flattening.md: Why collection items use L1 URLs
- ADR-006-tab-navigation-mode.md: Tab navigation vs content tabs

Integration Points
==================

- Generator: src_py/generator/helpers/collection_pages.py
- Validation: src_py/config_models/validation/
- Type Registry: src_py/config_models/registry.py
- MCP Server: src_py/mcp_server/

Documentation References
=========================

- PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/UNIVERSAL-COLLECTIONS.md
- PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
- PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md

Python Version
==============

Requires Python 3.14.2+ for:
- Modern type hints without quotes (PEP 649)
- Union syntax with | operator
- Generic syntax: list[T], dict[K, V]

See Also
========

- src_py/config_models/page.py for page configuration
- src_py/config_models/sections/ for section models
- src_py/generator/ for site generation logic
- templates_astro/src/components/sections/ for component implementations

Module Exports
==============

All collection models are exported from this module for convenient importing.
See __all__ list below for complete list of exported models.
"""

from .authors import (
    AuthorCredentialModel,
    AuthorEmployerModel,
    AuthorLangContentModel,
    AuthorModel,
    AuthorSocialModel,
)
from .blog_posts import (
    BlogPostAuthorRefModel,
    BlogPostCtaSectionModel,
    BlogPostEventModel,
    BlogPostLangContentModel,
    BlogPostMentionModel,
    BlogPostModel,
    BlogPostProductRefModel,
    LeadMagnetSectionModel,
)
from .config import (
    BreadcrumbLabelsLangModel,
    CategoryConfigModel,
    CategoryLangContentModel,
    CollectionConfigModel,
    PaginationConfigModel,
    UrlConfigLangModel,
)
from .references import (
    RelatedPageRefModel,
    RelatedPagesSectionContentModel,
)

__all__ = [
    # Authors
    "AuthorCredentialModel",
    "AuthorSocialModel",
    "AuthorEmployerModel",
    "AuthorLangContentModel",
    "AuthorModel",
    # Blog Posts
    "BlogPostAuthorRefModel",
    "BlogPostEventModel",
    "BlogPostProductRefModel",
    "BlogPostMentionModel",
    "LeadMagnetSectionModel",
    "BlogPostCtaSectionModel",
    "BlogPostLangContentModel",
    "BlogPostModel",
    # Config
    "PaginationConfigModel",
    "UrlConfigLangModel",
    "CategoryLangContentModel",
    "CategoryConfigModel",
    "BreadcrumbLabelsLangModel",
    "CollectionConfigModel",
    # References
    "RelatedPageRefModel",
    "RelatedPagesSectionContentModel",
]
