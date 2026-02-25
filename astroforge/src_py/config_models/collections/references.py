"""Related page reference models for ASTROFORGE framework.

This module defines models for cross-linking and related content:
- Related page references for manual content curation
- Related pages section with auto-discovery options

These models enable content relationships across collections and pages
for improved user navigation and SEO internal linking.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]
"""

from pydantic import BaseModel, Field


class RelatedPageRefModel(BaseModel):
    """Reference to a related page for cross-linking and content curation.

    Used in related_pages sections to create manual links between content items.
    Supports both automatic metadata population from referenced pages and
    manual overrides for custom presentation.

    This model enables sophisticated internal linking strategies for:
    - SEO (internal link equity distribution)
    - User engagement (content discovery)
    - Content funnel guidance (awareness → consideration → decision)

    Attributes:
        page_id: Internal page identifier matching a page's page_id field.
            Must reference an existing page or collection item. The generator
            will look up this page to auto-populate metadata.
        lang: Language code for the reference. Determines which language version
            of the referenced page to use (e.g., 'en', 'hr', 'de'). Must match
            one of the site's configured languages. Default is 'en'.
        title: Optional title override. If not provided, automatically populated
            from the referenced page's SEO title or main title. Use override for
            custom wording in specific contexts.
        excerpt: Optional excerpt override. If not provided, automatically
            populated from the referenced page's meta description or excerpt.
            Use override for custom teaser text.
        image: Optional image override. If not provided, automatically populated
            from the referenced page's featured image or OG image. Use override
            for custom thumbnail in specific contexts.
        url: Optional URL override. If not provided, automatically constructed
            from the referenced page's slug and language. Rarely needed - mainly
            for external references or special routing.
        schema_type: Schema.org type for structured data (e.g., 'BlogPosting',
            'Article', 'Product', 'Event'). If provided, affects the JSON-LD
            itemListElement schema in the related pages section.

    Auto-Population:
        When only page_id and lang are provided, the generator automatically
        fills in title, excerpt, image, and url from the referenced page's
        configuration. This ensures consistency and reduces maintenance.

    Examples:
        >>> # Minimal reference (auto-populated metadata)
        >>> ref = RelatedPageRefModel(
        ...     page_id='seo-guide',
        ...     lang='en'
        ... )

        >>> # Reference with custom presentation
        >>> ref_custom = RelatedPageRefModel(
        ...     page_id='seo-guide',
        ...     lang='en',
        ...     title='Learn SEO Fundamentals',  # Override default title
        ...     excerpt='Master the basics in 10 minutes',  # Custom excerpt
        ...     schema_type='HowTo'
        ... )

        >>> # Multilingual reference
        >>> ref_hr = RelatedPageRefModel(
        ...     page_id='seo-guide',
        ...     lang='hr',  # Croatian version
        ...     schema_type='Article'
        ... )

        >>> # Reference with custom image
        >>> ref_with_image = RelatedPageRefModel(
        ...     page_id='product-launch',
        ...     lang='en',
        ...     image='/images/custom-thumbnail.jpg'  # Custom thumbnail
        ... )

    See Also:
        - RelatedPagesSectionContentModel: Section containing related page references
        - PageConfigFileStructure: Page model containing page_id field
    """

    page_id: str = Field(..., description="Internal page identifier")
    lang: str = Field(default="en", description="Language code for the reference")
    # These can be overridden or auto-filled from the referenced page
    title: str | None = Field(None, description="Title override (auto-filled from page if not set)")
    excerpt: str | None = Field(
        None, description="Excerpt override (auto-filled from page if not set)"
    )
    image: str | None = Field(None, description="Image override (auto-filled from page if not set)")
    url: str | None = Field(None, description="URL override (auto-filled from page if not set)")
    # Schema type for structured data
    schema_type: str | None = Field(
        None, description="Schema.org type (e.g., 'BlogPosting', 'Product', 'Event')"
    )


class RelatedPagesSectionContentModel(BaseModel):
    """Content model for related_pages section.

    Enables manual curation or automatic discovery of related content for
    improved user engagement, content discovery, and internal linking SEO.

    Supports three modes:
    1. Manual curation: Explicitly list related pages
    2. Tag-based discovery: Automatically find pages with matching tags
    3. Collection-based: Show recent/featured items from a collection

    This section is commonly used at the end of blog posts, product pages,
    or landing pages to guide users to additional relevant content.

    Attributes:
        title: Section heading displayed above related pages (e.g., 'Related
            Articles', 'You May Also Like', 'Continue Reading'). If None,
            section may render without a title.
        subtitle: Optional section subtitle for additional context (e.g.,
            'Hand-picked articles on similar topics'). Displayed below title.
        pages: Manual list of related page references. Each reference can use
            auto-populated metadata or manual overrides. Takes precedence over
            automatic discovery methods.
        auto_by_tags: Enable automatic discovery by tag matching. When True,
            the generator finds pages with overlapping tags to the current page,
            ranked by relevance (number of matching tags). Useful for blog posts
            with consistent tagging strategies.
        auto_by_collection: Show items from a specific collection (e.g., 'blog',
            'portfolio', 'products'). When set, displays recent or featured items
            from that collection. Useful for "Latest Articles" or "Featured Work"
            sections. Cannot combine with auto_by_tags.
        max_items: Maximum number of related items to display. Applies to both
            manual pages list (truncates if too many) and automatic discovery
            (limits results). Common values: 3, 4, 6, 8 (grid-friendly).
        exclude_current: When using automatic discovery, exclude the current page
            from results. Almost always True to avoid self-referencing.
        show_excerpt: Display page excerpt/description in related page cards.
            When True, shows richer preview content. When False, shows title only.
        show_image: Display featured/thumbnail image in related page cards. When
            True, creates more visually engaging cards. When False, text-only cards.
        show_date: Display publication date in related page cards. Useful for
            time-sensitive content like news articles or blog posts.
        show_author: Display author name/avatar in related page cards. Useful
            when content authorship is important for credibility (blogs, articles).

    Discovery Priority:
        1. If pages list is not empty: Use manual pages
        2. Else if auto_by_tags=True: Find by tag matching
        3. Else if auto_by_collection is set: Show collection items
        4. Else: Section is empty (may not render)

    Examples:
        >>> # Manual curation (full control)
        >>> related_manual = RelatedPagesSectionContentModel(
        ...     title='Related Articles',
        ...     subtitle='Hand-picked content on similar topics',
        ...     pages=[
        ...         RelatedPageRefModel(page_id='seo-basics', lang='en'),
        ...         RelatedPageRefModel(page_id='content-strategy', lang='en'),
        ...         RelatedPageRefModel(page_id='link-building', lang='en')
        ...     ],
        ...     show_excerpt=True,
        ...     show_image=True,
        ...     show_date=True
        ... )

        >>> # Automatic tag-based discovery
        >>> related_auto = RelatedPagesSectionContentModel(
        ...     title='You May Also Like',
        ...     auto_by_tags=True,
        ...     max_items=4,
        ...     exclude_current=True,
        ...     show_excerpt=True,
        ...     show_image=True,
        ...     show_date=False,
        ...     show_author=False
        ... )

        >>> # Collection showcase (latest blog posts)
        >>> related_collection = RelatedPagesSectionContentModel(
        ...     title='Latest Articles',
        ...     auto_by_collection='blog',
        ...     max_items=6,
        ...     show_excerpt=True,
        ...     show_image=True,
        ...     show_date=True,
        ...     show_author=True
        ... )

        >>> # Minimal configuration (manual pages, defaults)
        >>> related_minimal = RelatedPagesSectionContentModel(
        ...     title='Continue Reading',
        ...     pages=[
        ...         RelatedPageRefModel(page_id='next-article', lang='en')
        ...     ]
        ... )

        >>> # Text-only related links (no images/excerpts)
        >>> related_text = RelatedPagesSectionContentModel(
        ...     title='Related Resources',
        ...     auto_by_tags=True,
        ...     max_items=5,
        ...     show_excerpt=False,
        ...     show_image=False,
        ...     show_date=False
        ... )

    Use Cases:
        - Blog post: Related articles by tags (auto_by_tags=True)
        - Product page: Related products by category (auto_by_collection='products')
        - Landing page: Curated content funnel (manual pages list)
        - Author page: Recent posts by author (auto_by_collection='blog')
        - Category page: Featured posts in category (manual pages list)

    See Also:
        - RelatedPageRefModel: Individual page reference model
        - SectionModel: Parent section model containing this content
        - PageConfigFileStructure.tags: Page tags used for auto_by_tags
    """

    title: str | None = Field(None, description="Section title")
    subtitle: str | None = Field(None, description="Section subtitle")

    # Manual page references
    pages: list[RelatedPageRefModel] = Field(
        default_factory=list, description="Manual list of related page references"
    )

    # Auto-discovery options
    auto_by_tags: bool = Field(
        default=False, description="Automatically find related pages by matching tags"
    )
    auto_by_collection: str | None = Field(
        None, description="Show items from a specific collection (e.g., 'blog')"
    )

    max_items: int = Field(default=4, description="Maximum number of items to show")
    exclude_current: bool = Field(
        default=True, description="Don't show current page in related items"
    )

    # Display options
    show_excerpt: bool = Field(default=True, description="Display excerpt in cards")
    show_image: bool = Field(default=True, description="Display image in cards")
    show_date: bool = Field(default=False, description="Display publication date")
    show_author: bool = Field(default=False, description="Display author information")
