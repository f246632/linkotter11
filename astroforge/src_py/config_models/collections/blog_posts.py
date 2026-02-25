"""Blog post models for ASTROFORGE collection framework.

This module defines blog post-related models for content management:
- Author references (slug-based or inline)
- Event announcements with Schema.org Event data
- Product references for product announcement posts
- Mentions for entity recognition (Person/Organization)
- Lead magnet and CTA sections
- Language-specific post content
- Top-level post configuration

Blog posts support multiple post types (article, news, how-to, review,
product_announcement, event_announcement) with appropriate Schema.org
structured data for each type.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class BlogPostAuthorRefModel(BaseModel):
    """Reference to an author - can be slug or inline definition.

    Supports two modes:
    1. Reference mode: Use slug to link to author in authors collection
    2. Inline mode: Provide name/image/url directly for simple attribution

    Attributes:
        slug: Reference to author slug in authors collection
        name: Inline author name (for simple cases)
        image: Inline author image URL
        url: External author page URL

    Examples:
        >>> # Reference mode (preferred)
        >>> author_ref = BlogPostAuthorRefModel(slug='john-doe')

        >>> # Inline mode (for guest authors)
        >>> guest_author = BlogPostAuthorRefModel(
        ...     name='Jane Smith',
        ...     image='/images/jane.jpg',
        ...     url='https://janesmith.com'
        ... )
    """

    slug: str | None = Field(None, description="Reference to author slug in authors collection")
    # Or inline (for simple cases without author pages)
    name: str | None = Field(None, description="Inline author name (alternative to slug)")
    image: str | None = Field(None, description="Inline author image URL")
    url: str | None = Field(None, description="External author page URL")


class BlogPostEventModel(BaseModel):
    """Event details for event announcement blog posts.

    Used when post_type='event_announcement' to add Event schema.

    Attributes:
        name: Event name
        start_date: Event start date (YYYY-MM-DD or ISO datetime)
        end_date: Event end date (YYYY-MM-DD or ISO datetime)
        location: Human-readable location string
        location_address: Structured PostalAddress for Schema.org
        url: Event registration or information page URL
        description: Event description
        offers: Ticket pricing information for Schema.org Offer

    Examples:
        >>> event = BlogPostEventModel(
        ...     name='Web Development Workshop',
        ...     start_date='2026-03-15T09:00:00',
        ...     end_date='2026-03-15T17:00:00',
        ...     location='San Francisco, CA',
        ...     url='https://example.com/events/workshop'
        ... )
    """

    name: str = Field(..., description="Event name")
    start_date: str = Field(..., description="Event start date (YYYY-MM-DD or ISO datetime)")
    end_date: str | None = Field(None, description="Event end date (YYYY-MM-DD or ISO datetime)")
    location: str | None = Field(None, description="Human-readable location string")
    location_address: dict[str, str] | None = Field(
        None, description="Structured PostalAddress for Schema.org"
    )
    url: str | None = Field(None, description="Event registration or information page URL")
    description: str | None = Field(None, description="Event description")
    offers: dict[str, Any] | None = Field(
        None, description="Ticket pricing information for Schema.org Offer"
    )


class BlogPostProductRefModel(BaseModel):
    """Reference to product/service for announcement posts.

    Used when post_type='product_announcement' to link to product page.

    Attributes:
        page_id: Internal page ID for product page
        anchor: URL fragment for specific section (e.g., '#pricing')
        url: Direct URL if not using page_id
        name: Product name for display
        price: Product price for display

    Examples:
        >>> product = BlogPostProductRefModel(
        ...     page_id='online-coaching',
        ...     anchor='#premium',
        ...     name='Premium Coaching Package',
        ...     price='$999'
        ... )
    """

    page_id: str | None = Field(None, description="Internal page ID for product page")
    anchor: str | None = Field(
        None, description="URL fragment for specific section (e.g., '#pricing')"
    )
    url: str | None = Field(None, description="Direct URL if not using page_id")
    name: str | None = Field(None, description="Product name for display")
    price: str | None = Field(None, description="Product price for display")


class BlogPostMentionModel(BaseModel):
    """Reference to person/organization mentioned in post.

    Used for Schema.org mentions property for entity recognition.

    Attributes:
        type: Schema.org type (Person or Organization)
        name: Entity name
        url: Primary URL for entity
        same_as: List of additional URLs (social profiles, etc.)

    Examples:
        >>> mention = BlogPostMentionModel(
        ...     type='Person',
        ...     name='Tim Berners-Lee',
        ...     url='https://www.w3.org/People/Berners-Lee/',
        ...     same_as=['https://twitter.com/timberners_lee']
        ... )
    """

    type: Literal["Person", "Organization"] = Field(default="Person", description="Schema.org type")
    name: str = Field(..., description="Entity name")
    url: str | None = Field(None, description="Primary URL for entity")
    same_as: list[str] = Field(
        default_factory=list,
        description="List of additional URLs (social profiles, Wikipedia, etc.)",
    )


class LeadMagnetSectionModel(BaseModel):
    """Lead magnet CTA section for blog posts.

    Inline content upgrade or lead magnet offer within blog post.

    Attributes:
        title: Lead magnet section title
        description: Description of what user gets
        image: Lead magnet preview image
        button_text: CTA button text
        button_url: CTA destination URL
        form_embed: HTML embed code for inline form
        is_draft: If True, link redirects to homepage (ADR-005)

    Examples:
        >>> lead_magnet = LeadMagnetSectionModel(
        ...     title='Free SEO Checklist',
        ...     description='Download our comprehensive SEO checklist',
        ...     button_text='Download Now',
        ...     button_url='/downloads/seo-checklist',
        ...     is_draft=False
        ... )
    """

    title: str = Field(..., description="Lead magnet section title")
    description: str | None = Field(None, description="Description of what user gets")
    image: str | None = Field(None, description="Lead magnet preview image")
    button_text: str = Field(..., description="CTA button text")
    button_url: str = Field(..., description="CTA destination URL")
    form_embed: str | None = Field(None, description="HTML embed code for inline form")
    # ADR-005: Draft links - when True, link redirects to homepage
    is_draft: bool = Field(
        default=False, description="If True, link redirects to homepage (draft content)"
    )


class BlogPostCtaSectionModel(BaseModel):
    """Generic CTA section for blog posts.

    Call-to-action block at end of post for conversions.

    Attributes:
        title: CTA section title
        text: CTA description text
        button_text: Button label
        button_url: Button destination URL
        variant: Visual style variant
        is_draft: If True, link redirects to homepage (ADR-005)

    Examples:
        >>> cta = BlogPostCtaSectionModel(
        ...     title='Ready to Get Started?',
        ...     text='Join thousands of satisfied customers',
        ...     button_text='Start Free Trial',
        ...     button_url='/signup',
        ...     variant='highlight'
        ... )
    """

    title: str = Field(..., description="CTA section title")
    text: str | None = Field(None, description="CTA description text")
    button_text: str = Field(..., description="Button label")
    button_url: str = Field(..., description="Button destination URL")
    variant: Literal["default", "highlight", "minimal"] = Field(
        default="default", description="Visual style variant"
    )
    # ADR-005: Draft links - when True, link redirects to homepage
    is_draft: bool = Field(
        default=False, description="If True, link redirects to homepage (draft content)"
    )


class BlogPostLangContentModel(BaseModel):
    """Language-specific content for a blog post.

    Represents complete blog post content in a single language.

    Attributes:
        title: Post title
        excerpt: Short excerpt for listings (1-2 sentences)
        content: Full post content in Markdown
        featured_image: Featured image URL or path
        featured_image_alt: Alt text for featured image
        author: Author reference (slug string or AuthorRefModel)
        tags: List of tag identifiers
        categories: List of category identifiers
        lead_magnet: Optional inline lead magnet CTA
        cta_section: Optional bottom CTA section
        related_product: Product reference for product_announcement posts
        event: Event details for event_announcement posts
        mentions: List of people/organizations mentioned
        seo_title: Custom SEO title (falls back to title)
        seo_description: Custom meta description (falls back to excerpt)
        reading_time: Reading time in minutes (auto-calculated if not provided)

    Examples:
        >>> post = BlogPostLangContentModel(
        ...     title='10 Tips for Better SEO',
        ...     excerpt='Learn proven strategies to improve your search rankings',
        ...     content='# Introduction\\n\\nSEO is crucial...',
        ...     author='john-doe',
        ...     tags=['seo', 'marketing'],
        ...     categories=['tutorials']
        ... )
    """

    title: str = Field(..., description="Post title")
    excerpt: str = Field(..., description="Short excerpt for listings (1-2 sentences)")
    content: str = Field(..., description="Full post content in Markdown")
    featured_image: str | None = Field(None, description="Featured image URL or path")
    featured_image_alt: str | None = Field(
        None, description="Alt text for featured image (important for accessibility)"
    )

    # Author reference (slug from authors collection or inline)
    author: str | BlogPostAuthorRefModel = Field(
        ..., description="Author reference (slug string or BlogPostAuthorRefModel)"
    )

    # Categorization
    tags: list[str] = Field(default_factory=list, description="List of tag identifiers")
    categories: list[str] = Field(default_factory=list, description="List of category identifiers")

    # Optional sections
    lead_magnet: LeadMagnetSectionModel | None = Field(
        None, description="Inline lead magnet CTA section"
    )
    cta_section: BlogPostCtaSectionModel | None = Field(None, description="Bottom CTA section")

    # For product announcement posts
    related_product: BlogPostProductRefModel | None = Field(
        None, description="Product reference for product_announcement posts"
    )

    # For event announcement posts
    event: BlogPostEventModel | None = Field(
        None, description="Event details for event_announcement posts"
    )

    # For posts mentioning people/organizations
    mentions: list[BlogPostMentionModel] = Field(
        default_factory=list, description="List of people/organizations mentioned in post"
    )

    # SEO overrides
    seo_title: str | None = Field(None, description="Custom SEO title (falls back to title)")
    seo_description: str | None = Field(
        None, description="Custom meta description (falls back to excerpt)"
    )

    # Reading time (auto-calculated if not provided)
    reading_time: int | None = Field(
        None, description="Reading time in minutes (auto-calculated if not provided)"
    )


class BlogPostModel(BaseModel):
    """Complete blog post definition for a collection item.

    Top-level model for blog post YAML files. Language-specific content
    is stored as dynamic fields keyed by language code.

    Attributes:
        slug: URL-safe slug for post
        date_published: Publication date (YYYY-MM-DD)
        date_modified: Last modified date (YYYY-MM-DD)
        post_type: Post type affecting structured data schema
        is_featured: Show prominently in listings
        is_draft: Draft/unpublished status

    Examples:
        >>> post = BlogPostModel(
        ...     slug='10-seo-tips',
        ...     date_published='2026-01-27',
        ...     post_type='article',
        ...     is_featured=True
        ... )
        >>> # Language content added dynamically:
        >>> # post.en = BlogPostLangContentModel(...)
        >>> # post.hr = BlogPostLangContentModel(...)
    """

    slug: str = Field(
        ..., pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", description="URL-safe slug for post"
    )
    date_published: str = Field(..., description="Publication date in YYYY-MM-DD format")
    date_modified: str | None = Field(None, description="Last modified date in YYYY-MM-DD format")

    # Post type affects structured data schema
    post_type: Literal[
        "article",  # Standard BlogPosting
        "news",  # NewsArticle
        "product_announcement",  # BlogPosting + Product ref
        "event_announcement",  # BlogPosting + Event
        "how_to",  # HowTo schema
        "review",  # Review schema
    ] = Field(default="article", description="Post type affecting Schema.org structured data")

    # For featured posts (shown prominently in listings)
    is_featured: bool = Field(
        default=False, description="Show prominently in listings as featured content"
    )

    # For draft/unpublished posts
    is_draft: bool = Field(
        default=False, description="Draft/unpublished status (excluded from listings)"
    )

    model_config = ConfigDict(extra="allow")  # Allows language codes as keys
