"""Recommendation and Content Discovery Section Models.

This module defines section content models for intelligent content recommendations,
cross-linking, and tag-based discovery. These sections enable automated content
relationships based on tags, collections, and semantic connections.

Recommendation sections enhance user engagement, reduce bounce rates, and improve
SEO through internal linking strategies. They work with the precompiler's
opportunity detection system to suggest relevant content automatically.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[T], dict[K,V]
    - Comprehensive Google-style docstrings
    - Type-safe model definitions

Section Models:
    CollectionTagsDisplaySectionContentModel: Display tags on collection item pages
    RelatedContentSectionContentModel: Related items from same collection
    RelatedPagesSectionContentModel: Related pages across entire site

Recommendation Strategy:
    The framework provides three levels of content discovery:

    1. **Collection Tags** (CollectionTagsDisplaySectionContentModel):
       - Displays visible tags on collection item pages
       - Links to tag archive pages when available
       - Helps users discover related content by topic
       - Example: Blog post shows tags "SEO", "Marketing", "Tips"

    2. **Related Content** (RelatedContentSectionContentModel):
       - Shows related items from SAME collection type
       - Based on shared collection_tags (internal metadata)
       - Keeps users engaged within a content type
       - Example: Blog post shows 3 related blog posts

    3. **Related Pages** (RelatedPagesSectionContentModel):
       - Shows related pages from ACROSS the site
       - Based on page-level tags and funnel stage matching
       - Enables cross-collection discovery
       - Example: Blog post shows related service pages, case studies

Auto-Discovery vs Manual:
    All recommendation sections support both approaches:

    - **Automatic**: Set auto_by_tags=true or auto_by_collection_tags=true
      Precompiler finds related content based on tag matching

    - **Manual**: Explicitly list items/pages to display
      Full control over recommendations

    - **Hybrid**: Specify some items manually, auto-fill remaining slots
      Best of both worlds

Tag Types Explained:
    - **collection_tags**: Internal metadata on collection items (blog posts, etc.)
      Used by RelatedContentSectionContentModel for same-collection recommendations

    - **tags**: Page-level tags on any page
      Used by RelatedPagesSectionContentModel for cross-site recommendations

    - **display_tags**: Visible tags shown to users on collection pages
      Used by CollectionTagsDisplaySectionContentModel for user navigation

Example:
    Complete recommendation setup on blog post page::

        # config/project/pages/blog-colllection/seo-tips.yaml
        page_id: seo-tips
        title: "10 Essential SEO Tips"
        tags: ["seo", "marketing"]  # Page-level tags for cross-site discovery
        collection_tags: ["seo", "technical-seo"]  # Internal tags for related posts

        sections:
          # 1. Display visible tags
          - type: collection_tags_display
            id: post-tags
            content:
              title: "Topics"
              auto_from_collection: true  # Auto-populate from display_tags
              show_count: true
              variant: "chips"

          # 2. Related blog posts (same collection)
          - type: related_content
            id: related-posts
            content:
              title: "Related Articles"
              auto_by_collection_tags: true  # Find posts with shared tags
              source_collection: "blog"
              max_items: 3
              show_excerpt: true
              show_image: true

          # 3. Related pages (cross-site)
          - type: related_pages
            id: related-pages
            content:
              title: "You Might Also Like"
              auto_by_tags: true  # Find pages with matching page tags
              filter_collections: ["services", "case-studies"]
              max_items: 4
              show_collection_badge: true

Sales Funnel Integration:
    Recommendations respect sales funnel stages for intelligent suggestions:

    - **Awareness (L3)** content suggests consideration (L2) content
    - **Consideration (L2)** content suggests decision (L1) content
    - Pages with matching salesFunnelId are prioritized

    Example: Blog post about "SEO" (L3, awareness) suggests SEO service page (L1, decision)

Schema.org Mapping:
    - ItemList: For related content/pages listings
    - Typed items maintain their original schema types (Article, Service, etc.)

SEO Benefits:
    - Internal linking improves crawlability
    - Reduces bounce rate through engagement
    - Distributes page authority across site
    - Improves dwell time and session duration
    - Creates semantic topic clusters

Best Practices:
    1. Use collection tags for same-type recommendations
    2. Use page tags for cross-site discovery
    3. Limit related items to 3-6 for optimal engagement
    4. Place related content at end of page
    5. Show images for better click-through
    6. Use descriptive section titles
    7. Test different variants for conversion

See Also:
    - src_py/config_models/sections/base.py for salesFunnelLevel fields
    - src_py/precompiler/ for tag matching and auto-discovery logic
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
"""

from pydantic import BaseModel, Field

from .base import BaseSectionContent

# =============================================================================
# COLLECTION TAGS DISPLAY MODELS
# =============================================================================


class CollectionTagModel(BaseModel):
    """Individual tag for display with optional linking.

    Represents a visible tag on a collection item page (blog post, portfolio
    item, etc.). Can link to a tag archive page if one exists for this tag.

    Attributes:
        tag (str): Tag identifier/slug used internally. Should be kebab-case
            and match a tag that exists in the collection's tag system.
            Examples: "seo-tips", "web-development", "case-study"

        label (str | None): Human-readable display label. If not provided,
            automatically generated from tag slug (kebab-case → Title Case).
            Examples: "SEO Tips", "Web Development", "Case Study"

        url (str | None): URL to tag archive page showing all items with this
            tag. Auto-generated during precompilation if tag page exists.
            Example: "/blog/tags/seo-tips/" or "/seo-tips/" (if flattened)

        count (int | None): Number of items tagged with this tag. Useful for
            showing tag popularity. Auto-populated during precompilation.
            Example: 12 (meaning 12 blog posts have this tag)

    Example:
        Tag display configuration::

            display_tags:
              - tag: "seo-tips"
                label: "SEO Tips"
                url: "/blog/tags/seo-tips/"
                count: 8
              - tag: "web-development"
                label: "Web Development"
                url: "/blog/tags/web-development/"
                count: 15
              - tag: "tutorial"
                # Label and URL auto-generated
                count: 23

    Automatic Population:
        When auto_from_collection=true in parent section, tags are automatically
        extracted from collection item's display_tags or tags fields.

    See Also:
        - CollectionTagsDisplaySectionContentModel for complete tag section
    """

    tag: str
    label: str | None = None
    url: str | None = None
    count: int | None = None


class CollectionTagsDisplaySectionContentModel(BaseSectionContent):
    """Visible tag display section for collection item pages.

    Displays tags on collection item pages (blog posts, portfolio items, etc.)
    as clickable chips or badges. Tags can link to tag archive pages showing
    all items with that tag, enabling topic-based content discovery.

    This section shows VISIBLE tags meant for user navigation, distinct from
    internal collection_tags used for algorithmic recommendations.

    Attributes:
        title (str | None): Section heading displayed above tags.
            Examples: "Topics", "Tags", "Categories", "Related Topics"
            Can be omitted for minimal styling.

        display_tags (list[CollectionTagModel]): List of tags to display.
            Can be manually specified or auto-populated from collection item
            metadata when auto_from_collection=true.

        auto_from_collection (bool): Whether to automatically populate tags
            from the collection item's display_tags or tags field. When true,
            precompiler extracts tags from item metadata. Default: True.

        show_count (bool): Whether to display item count badge next to each
            tag showing how many items share this tag. Useful for indicating
            tag popularity. Default: False.

        variant (str | None): Visual style for tag display:
            - "chips": Material Design chip style (default)
            - "pills": Rounded pill/badge style
            - "links": Simple text links
            - "badges": Badge/label style with background color

    Example:
        Auto-populated tags from collection item::

            # config/project/pages/blog-colllection/post-1.yaml
            page_id: seo-tips-2026
            title: "SEO Tips for 2026"
            display_tags: ["seo", "marketing", "tips"]  # These tags appear

            sections:
              - type: collection_tags_display
                id: post-tags
                content:
                  title: "Topics Covered"
                  auto_from_collection: true  # Uses display_tags above
                  show_count: true
                  variant: "chips"

    Example:
        Manually specified tags::

            sections:
              - type: collection_tags_display
                id: article-topics
                content:
                  title: "Related Topics"
                  auto_from_collection: false
                  display_tags:
                    - tag: "web-development"
                      label: "Web Development"
                      url: "/topics/web-development/"
                      count: 15
                    - tag: "javascript"
                      label: "JavaScript"
                      url: "/topics/javascript/"
                      count: 23
                  show_count: true
                  variant: "pills"

    Example:
        Minimal tag display without title::

            content:
              auto_from_collection: true
              show_count: false
              variant: "links"

    Tag Linking:
        - If tag archive pages exist, tags automatically link to them
        - URLs follow ADR-005 URL flattening (e.g., /tag-name/ not /blog/tags/tag-name/)
        - Non-linking tags render as plain text with styling

    Placement:
        Typically placed:
        - Below article/post content as metadata
        - In page header alongside author/date
        - In sidebar for secondary visibility

    Responsive Behavior:
        - Desktop: Horizontal row with wrapping
        - Mobile: Wraps to multiple rows maintaining readability

    Accessibility:
        - Semantic list markup (ul/li)
        - Clear link text for screen readers
        - Keyboard navigation support
        - Focus indicators on interactive tags

    Best Practices:
        1. Limit to 3-8 tags per item for clarity
        2. Use consistent tag naming across collection
        3. Show count to indicate tag popularity
        4. Choose variant that matches site design
        5. Ensure tag URLs exist before linking
        6. Use kebab-case for tag identifiers

    See Also:
        - CollectionTagModel for individual tag structure
        - RelatedContentSectionContentModel for tag-based recommendations
        - ADR-004 for collection tag system architecture
    """

    title: str | None = None
    display_tags: list[CollectionTagModel] = Field(default_factory=list)
    auto_from_collection: bool = True
    show_count: bool = False
    variant: str | None = None


# =============================================================================
# RELATED CONTENT MODELS (Same Collection)
# =============================================================================


class RelatedContentItemModel(BaseModel):
    """Reference to a related item within the same collection.

    Used to manually specify or represent a related collection item (blog post,
    portfolio item, etc.) for display in related content sections. Most fields
    are auto-populated from the referenced item during precompilation.

    Attributes:
        collection (str): Collection type identifier. Must match a collection
            defined in the site. Examples: "blog", "portfolio", "case-studies",
            "products", "team-members"

        item_id (str): Unique identifier of the item within the collection.
            Matches the item's page_id or filename without extension.
            Examples: "seo-tips-2026", "project-alpha", "john-smith"

        lang (str): Language code for the item. Used in multilingual sites
            to reference items in specific languages. Default: "en"
            Examples: "en", "de", "fr", "es"

        title (str | None): Display title override. If not provided, automatically
            populated from the referenced item's title field during precompilation.
            Use to customize display title without changing source item.

        excerpt (str | None): Excerpt/description override. Auto-populated from
            item's excerpt or description field if not provided. Use to customize
            the teaser text shown in the related content card.

        image (str | None): Image path override. Auto-populated from item's
            featured_image or image field if not provided. Use to show different
            image than item's default.

        url (str | None): URL override. Auto-populated from item's generated URL
            during precompilation. Rarely needs manual override unless using
            custom routing.

        schema_type (str | None): Schema.org type for structured data. Auto-
            determined from collection's schema configuration if not provided.
            Examples: "BlogPosting", "Article", "Product", "Person"

    Example:
        Manual related items specification::

            items:
              - collection: "blog"
                item_id: "advanced-seo-guide"
                lang: "en"
                # title, excerpt, image, url auto-filled

              - collection: "blog"
                item_id: "technical-seo-tips"
                lang: "en"
                title: "Technical SEO Made Simple"  # Custom title
                excerpt: "Learn the basics of technical SEO"  # Custom excerpt

              - collection: "case-studies"
                item_id: "ecommerce-success"
                # Cross-referencing different collection

    Auto-Population:
        During precompilation, the framework:
        1. Looks up the referenced item by collection + item_id + lang
        2. Extracts title, excerpt, image, url from item metadata
        3. Populates empty fields with extracted values
        4. Validates that referenced item exists (warning if missing)

    404 Buffer:
        Missing item references generate warnings but don't fail generation,
        allowing graceful degradation and staged content development.

    See Also:
        - RelatedContentSectionContentModel for complete related section
        - ADR-004 for collection architecture
    """

    collection: str
    item_id: str
    lang: str = "en"
    title: str | None = None
    excerpt: str | None = None
    image: str | None = None
    url: str | None = None
    schema_type: str | None = None


class RelatedContentSectionContentModel(BaseSectionContent):
    """Related items section for same-collection recommendations.

    Displays related items from the SAME collection type based on shared
    collection_tags (internal metadata tags). This keeps users engaged within
    a content type by suggesting similar articles, projects, products, etc.

    Differs from RelatedPagesSectionContentModel which shows cross-site
    recommendations from ANY page. This section focuses on collection cohesion.

    Schema.org Mapping:
        ItemList: List of related items with position and item properties

    Attributes:
        title (str | None): Section heading displayed above related items.
            Examples: "Related Articles", "Similar Projects", "You May Also Like",
            "More Posts Like This"

        subtitle (str | None): Section subheading providing context.
            Examples: "Explore similar topics", "Continue reading"

        items (list[RelatedContentItemModel]): Manually specified related items.
            When provided, these items are shown first. Can be combined with
            auto-discovery to fill remaining slots up to max_items.

        auto_by_collection_tags (bool): Whether to automatically discover related
            items based on shared collection_tags. Precompiler finds items in the
            same collection with matching internal tags. Default: True.

        source_collection (str | None): Source collection type to search within.
            If not specified, auto-detected from current page's collection.
            Examples: "blog", "portfolio", "case-studies"

        max_items (int): Maximum number of related items to display. Limits
            both manual and auto-discovered items. Recommended: 3-6 for optimal
            engagement without overwhelming. Default: 3.

        exclude_current (bool): Whether to exclude the current page from results.
            Should always be True to avoid self-referencing. Default: True.

        show_excerpt (bool): Whether to display item excerpt/description in cards.
            Helps users decide which item to click. Default: True.

        show_image (bool): Whether to display featured images in cards. Images
            significantly improve click-through rates. Default: True.

        show_date (bool): Whether to display publication date. Useful for
            time-sensitive content like news or blog posts. Default: True.

        show_tags (bool): Whether to display item tags on cards. Helps users
            understand topic at a glance. Default: False.

    Example:
        Auto-discovery by collection tags::

            # config/project/pages/blog-colllection/seo-guide.yaml
            page_id: seo-guide
            title: "Complete SEO Guide"
            collection_tags: ["seo", "marketing", "technical"]  # Internal tags

            sections:
              - type: related_content
                id: related-posts
                content:
                  title: "Related Articles"
                  subtitle: "Continue learning about SEO"
                  auto_by_collection_tags: true  # Finds posts with matching tags
                  source_collection: "blog"
                  max_items: 3
                  exclude_current: true
                  show_excerpt: true
                  show_image: true
                  show_date: true
                  show_tags: false

    Example:
        Manual items with auto-fill::

            content:
              title: "You May Also Like"
              items:
                # Manually specify 2 high-priority items
                - collection: "blog"
                  item_id: "advanced-seo"
                - collection: "blog"
                  item_id: "link-building-guide"
              auto_by_collection_tags: true  # Auto-fill 3rd slot
              max_items: 3

    Example:
        Portfolio project recommendations::

            # On portfolio item page
            sections:
              - type: related_content
                id: similar-projects
                content:
                  title: "Similar Projects"
                  auto_by_collection_tags: true
                  source_collection: "portfolio"
                  max_items: 4
                  show_excerpt: true
                  show_image: true
                  show_date: false  # Projects don't need dates
                  show_tags: true

    Auto-Discovery Algorithm:
        1. Extract current item's collection_tags
        2. Find other items in same collection with matching tags
        3. Rank by number of shared tags (more shared = higher priority)
        4. Filter out current item if exclude_current=true
        5. Limit to max_items count
        6. Combine with manual items if any specified

    Tag Matching:
        Uses internal collection_tags (not visible display_tags). This allows
        fine-tuned recommendation control separate from user-facing taxonomy.

    Placement:
        - End of article/post content (most common)
        - Sidebar for secondary visibility
        - After main call-to-action

    Responsive Behavior:
        - Desktop: Grid of 2-4 columns
        - Tablet: 2 columns
        - Mobile: Single column with stacked cards

    Best Practices:
        1. Limit to 3-6 items to avoid decision paralysis
        2. Show images for visual appeal and higher CTR
        3. Use descriptive titles that promise value
        4. Place after content to keep users engaged
        5. Test different max_items for optimal conversion
        6. Use collection_tags strategically for better matching

    See Also:
        - RelatedContentItemModel for item reference structure
        - RelatedPagesSectionContentModel for cross-site recommendations
        - CollectionTagsDisplaySectionContentModel for visible tags
        - ADR-004 for collection tag architecture
    """

    title: str | None = None
    subtitle: str | None = None
    items: list[RelatedContentItemModel] = Field(default_factory=list)
    auto_by_collection_tags: bool = True
    source_collection: str | None = None
    max_items: int = 3
    exclude_current: bool = True
    show_excerpt: bool = True
    show_image: bool = True
    show_date: bool = True
    show_tags: bool = False


# =============================================================================
# RELATED PAGES MODELS (Cross-Site)
# =============================================================================


class RelatedPageRefModel(BaseModel):
    """Reference to a related page anywhere on the site.

    Used to manually specify or represent a related page from any part of the
    site (regular pages, collection items, etc.) for display in cross-site
    recommendation sections. Most fields auto-populate during precompilation.

    Attributes:
        page_id (str): Unique identifier of the page. Matches the page's page_id
            field in its YAML configuration. Can reference regular pages or
            collection items. Examples: "about", "contact", "seo-services",
            "blog-post-slug"

        lang (str): Language code for the page. Used in multilingual sites to
            reference pages in specific languages. Default: "en"
            Examples: "en", "de", "fr", "es", "ja"

        title (str | None): Display title override. Auto-populated from the
            referenced page's title field if not provided. Use to customize
            display title in recommendation card.

        excerpt (str | None): Excerpt/description override. Auto-populated from
            page's excerpt, description, or meta_description field if not provided.
            Use to customize teaser text.

        image (str | None): Featured image path override. Auto-populated from
            page's featured_image, image, or og:image field if not provided.
            Use to show custom image for this recommendation.

        url (str | None): URL override. Auto-populated from page's generated URL
            during precompilation. Rarely needs manual override.

        schema_type (str | None): Schema.org type for structured data. Auto-
            determined from page's schema configuration if not provided.
            Examples: "WebPage", "Service", "Article", "Product"

    Example:
        Manual page references::

            pages:
              - page_id: "seo-services"
                lang: "en"
                # All other fields auto-filled from page

              - page_id: "case-study-ecommerce"
                lang: "en"
                title: "How We Grew Sales 300%"  # Custom title
                excerpt: "A success story of SEO transformation"

              - page_id: "contact"
                image: "/images/cta-contact.jpg"  # Custom image

    Auto-Population:
        During precompilation:
        1. Looks up page by page_id + lang
        2. Extracts metadata (title, excerpt, image, URL)
        3. Populates empty fields with extracted values
        4. Validates page exists (warning if missing)

    See Also:
        - RelatedPagesSectionContentModel for complete cross-site section
        - RelatedContentItemModel for same-collection references
    """

    page_id: str
    lang: str = "en"
    title: str | None = None
    excerpt: str | None = None
    image: str | None = None
    url: str | None = None
    schema_type: str | None = None


class RelatedPagesSectionContentModel(BaseSectionContent):
    """Related pages section for cross-site recommendations.

    Displays related pages from ACROSS the entire site based on page-level tags
    and semantic relationships. Unlike RelatedContentSectionContentModel which
    shows items from the same collection, this section enables cross-collection
    discovery and funnel progression.

    Key use case: Guiding users from awareness content (blog posts) to consideration
    content (service pages) to decision content (contact/pricing).

    Schema.org Mapping:
        ItemList: List of related pages with position and typed item properties.
        Each item maintains its original schema type (Article, Service, etc.)

    Attributes:
        title (str | None): Section heading displayed above related pages.
            Examples: "You Might Also Like", "Related Resources",
            "Explore More", "Continue Your Journey"

        subtitle (str | None): Section subheading providing context.
            Examples: "Discover related content", "Next steps"

        pages (list[RelatedPageRefModel]): Manually specified page references.
            When provided, shown first. Can be combined with auto-discovery.

        auto_by_tags (bool): Whether to automatically discover related pages
            based on matching page-level tags. Precompiler finds pages with
            shared tags across entire site. Default: True.

        auto_by_collection (str | None): Filter auto-discovery to specific
            collection type. Useful for showing only blog posts or only services.
            Examples: "blog", "portfolio", "case-studies", "services"

        filter_collections (list[str]): Filter auto-discovery to multiple
            collection types. More flexible than auto_by_collection.
            Example: ["blog", "portfolio"] shows only these collections.

        exclude_collections (list[str]): Exclude specific collection types from
            auto-discovery. Useful for filtering out unwanted content types.
            Example: ["press-releases", "team-members"]

        filter_tags (list[str]): Only include pages that have ALL of these tags.
            Enables precise topic filtering for highly relevant recommendations.
            Example: ["seo", "technical"] only shows pages tagged with both.

        max_items (int): Maximum number of related pages to display. Recommended
            3-6 for optimal engagement. Default: 4.

        exclude_current (bool): Whether to exclude the current page from results.
            Should always be True. Default: True.

        show_excerpt (bool): Whether to display page excerpt/description.
            Helps users understand what they'll find. Default: True.

        show_image (bool): Whether to display featured images. Significantly
            improves click-through rates. Default: True.

        show_date (bool): Whether to display publication date. Useful for
            time-sensitive content. Default: False (cross-site dates vary).

        show_author (bool): Whether to display author name. Useful for author-
            branded content. Default: False.

        show_collection_badge (bool): Whether to show collection type as badge
            on cards (e.g., "Blog", "Service", "Case Study"). Helps users
            understand content type before clicking. Default: False.

        columns (int | None): Number of columns in grid layout. Must be 2-4.
            If not specified, auto-determined based on max_items. Examples:
            2 columns for 2 items, 3 columns for 3-6 items, 4 for 8+ items.

    Variants (via variant field):
        - **default**: Standard card grid with images and excerpts
        - **compact**: Smaller cards with less spacing
        - **list**: Vertical list layout (good for sidebars)
        - **minimal**: Text-only links without images

    Example:
        Cross-site recommendations with funnel progression::

            # On blog post (L3 awareness content)
            sections:
              - type: related_pages
                id: next-steps
                content:
                  title: "Ready to Take Action?"
                  subtitle: "Explore our services"
                  auto_by_tags: true
                  filter_collections: ["services", "case-studies"]
                  max_items: 4
                  show_excerpt: true
                  show_image: true
                  show_collection_badge: true
                  columns: 2

    Example:
        Service page recommendations::

            # On service page, suggest related services and case studies
            sections:
              - type: related_pages
                id: related-offerings
                content:
                  title: "Related Services"
                  auto_by_tags: true
                  filter_collections: ["services", "case-studies"]
                  exclude_collections: ["blog", "press"]
                  max_items: 3
                  show_image: true
                  show_excerpt: true

    Example:
        Manual page specification with auto-fill::

            content:
              title: "Recommended Reading"
              pages:
                # High-priority manual items
                - page_id: "seo-audit-service"
                - page_id: "case-study-ecommerce"
              auto_by_tags: true  # Auto-fill remaining slots
              filter_collections: ["blog", "case-studies"]
              max_items: 6
              columns: 3

    Example:
        Minimal sidebar recommendations::

            content:
              title: "Related"
              variant: "minimal"
              auto_by_tags: true
              filter_tags: ["seo", "marketing"]
              max_items: 5
              show_excerpt: false
              show_image: false

    Auto-Discovery Algorithm:
        1. Extract current page's tags field
        2. Find pages across site with matching tags
        3. Apply collection filters (filter/exclude)
        4. Apply tag filters (filter_tags)
        5. Rank by tag overlap + salesFunnelId match
        6. Filter out current page if exclude_current=true
        7. Limit to max_items count
        8. Combine with manual pages if specified

    Sales Funnel Integration:
        Auto-discovery prioritizes pages with:
        - Matching salesFunnelId (same topic/campaign)
        - Progressive funnel stages (L3 suggests L2, L2 suggests L1)
        - Higher tag overlap (more shared tags = higher priority)

    Tag Matching:
        Uses page-level tags field (not collection_tags). This enables
        cross-collection discovery based on topic semantics.

    Placement:
        - End of page content (primary)
        - Sidebar (secondary visibility)
        - After conversion CTA
        - Between content sections

    Responsive Behavior:
        - Desktop: Multi-column grid (2-4 columns)
        - Tablet: 2 columns
        - Mobile: Single column stacked

    Best Practices:
        1. Use filter_collections to guide content type
        2. Show collection badges for mixed content types
        3. Limit to 4-6 items for optimal engagement
        4. Use show_image for visual appeal
        5. Place strategically in user journey
        6. Test different filters for conversion
        7. Combine manual + auto for control + flexibility

    SEO Benefits:
        - Internal linking improves crawlability
        - Distributes page authority across site
        - Creates semantic topic clusters
        - Reduces bounce rate through engagement

    Accessibility:
        - Semantic list markup
        - Descriptive link text
        - Keyboard navigation support
        - ARIA labels for collection badges

    See Also:
        - RelatedPageRefModel for page reference structure
        - RelatedContentSectionContentModel for same-collection recommendations
        - BaseSectionContent.salesFunnelLevel for funnel stage fields
        - ADR-004 for tag architecture
    """

    title: str | None = None
    subtitle: str | None = None
    pages: list[RelatedPageRefModel] = Field(default_factory=list)
    auto_by_tags: bool = True
    # Collection filtering
    auto_by_collection: str | None = Field(
        default=None, description="Filter to specific collection type (e.g., 'blog')"
    )
    filter_collections: list[str] = Field(
        default_factory=list,
        description="Filter to multiple collection types (e.g., ['blog', 'portfolio'])",
    )
    exclude_collections: list[str] = Field(
        default_factory=list, description="Exclude specific collection types"
    )
    filter_tags: list[str] = Field(
        default_factory=list, description="Only include pages with ALL of these tags"
    )
    max_items: int = 4
    exclude_current: bool = True
    show_excerpt: bool = True
    show_image: bool = True
    show_date: bool = False
    show_author: bool = False
    show_collection_badge: bool = Field(
        default=False, description="Show collection type as badge on cards"
    )
    columns: int | None = Field(default=None, ge=2, le=4, description="Number of columns (2-4)")
