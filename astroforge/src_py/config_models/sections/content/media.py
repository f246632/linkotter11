"""Media Display Section Models.

This module provides Pydantic models for displaying visual and multimedia content
in the ASTROFORGE static site generation framework.

Media sections enable rich visual storytelling through:
    - Portfolio grids with filterable project showcases
    - Image galleries with lightbox functionality
    - Video embeds supporting YouTube, Vimeo, and direct video files

Module Structure:
    Portfolio Models:
        - PortfolioProjectModel: Individual portfolio project/case study
        - PortfolioGridSectionContentModel: Grid of filterable portfolio items

    Gallery Models:
        - GalleryImageModel: Individual gallery image with caption
        - ImageGallerySectionContentModel: Image gallery with lightbox support

    Video Models:
        - VideoEmbedSectionContentModel: Embedded video player section

Schema.org Integration:
    - CreativeWork: Portfolio projects and media items
    - ImageGallery: Image gallery collections
    - VideoObject: Video embeds with metadata
    - ItemList: Collections of portfolio projects or images

Collection System Integration:
    Portfolio sections can work with the universal collection system:
        1. Define portfolio collection in `pages/portfolio.yaml`
        2. Store projects in `pages/portfolio-colllection/*.yaml`
        3. Generator automatically creates project detail pages and listings

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[PortfolioProjectModel], list[GalleryImageModel]
    - Comprehensive docstrings with Examples sections
    - Type-safe field definitions

Example:
    Portfolio grid with filtering::

        >>> portfolio = PortfolioGridSectionContentModel(
        ...     title="Our Work",
        ...     subtitle="Recent projects we're proud of",
        ...     categories=["Web Design", "Branding", "Mobile Apps"],
        ...     projects=[
        ...         PortfolioProjectModel(
        ...             title="E-commerce Redesign",
        ...             slug="ecommerce-redesign",
        ...             category="Web Design",
        ...             thumbnail_src="/images/portfolio/ecommerce.jpg",
        ...             thumbnail_alt="E-commerce platform screenshot"
        ...         )
        ...     ],
        ...     show_filter=True
        ... )

    Image gallery with captions::

        >>> gallery = ImageGallerySectionContentModel(
        ...     title="Photo Gallery",
        ...     images=[
        ...         GalleryImageModel(
        ...             src="/images/gallery/photo1.jpg",
        ...             alt="Sunset over mountains",
        ...             caption="Mount Rainier, WA"
        ...         )
        ...     ]
        ... )

    YouTube video embed::

        >>> video = VideoEmbedSectionContentModel(
        ...     title="Product Demo",
        ...     video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        ...     video_type="youtube",
        ...     aspect_ratio="16:9"
        ... )

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/UNIVERSAL-COLLECTIONS.md
    - templates_astro/src/components/sections/PortfolioGrid.astro
    - templates_astro/src/components/sections/ImageGallery.astro
    - templates_astro/src/components/sections/VideoEmbed.astro
"""

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# PORTFOLIO GRID MODELS
# =============================================================================


class PortfolioProjectModel(BaseModel):
    """Individual portfolio project or case study.

    Represents a single portfolio item displayed in grid layouts. Portfolio
    projects showcase completed work, case studies, or creative projects with
    visual previews and metadata.

    Can be used in two contexts:
        1. Inline data in page YAML (for small portfolios)
        2. Collection items in `portfolio-colllection/` (for large portfolios)

    Schema.org Mapping:
        Maps to Schema.org CreativeWork with:
            - title → CreativeWork.name
            - description → CreativeWork.description
            - thumbnail_src → CreativeWork.image
            - date → CreativeWork.dateCreated
            - category → CreativeWork.genre
            - client → CreativeWork.creator (Organization)
            - url → CreativeWork.url

    Attributes:
        title (str): Project title (required).
            Should be descriptive and highlight the work.
            Example: "E-commerce Platform Redesign" or "Rebranding for TechCorp"
        slug (str): URL-safe identifier (required).
            Used for generating detail page URLs and filtering.
            Example: "ecommerce-redesign" or "techcorp-rebrand"
        description (str | None): Project description or summary.
            Brief overview of the project scope and outcomes.
            Example: "Modern, responsive design for online retail platform"
        category (str): Project category (required).
            Used for filtering and organization. Must match filter categories.
            Examples: "Web Design", "Mobile Apps", "Branding", "UI/UX"
        thumbnail_src (str): Path to project thumbnail image (required).
            Should be optimized for web display (typically 800x600px).
            Example: "/images/portfolio/ecommerce.jpg"
        thumbnail_alt (str): Alt text for thumbnail image (required).
            Required for accessibility. Describe the visual content.
            Example: "E-commerce platform dashboard showing product listings"
        client (str | None): Client or organization name.
            The entity for whom the work was completed.
            Example: "ShopCo Inc." or "Confidential Client"
        date (str | None): Project completion date.
            Format: YYYY-MM or YYYY. Used for sorting and display.
            Examples: "2024-01" or "2024"
        url (str | None): Link to project detail page or external case study.
            Can be internal (detail page) or external (live project).
            Examples: "/portfolio/ecommerce-redesign" or "https://example.com"

    Example:
        Basic portfolio project::

            >>> project = PortfolioProjectModel(
            ...     title="E-commerce Platform",
            ...     slug="ecommerce-platform",
            ...     category="Web Design",
            ...     thumbnail_src="/images/portfolio/ecommerce.jpg",
            ...     thumbnail_alt="E-commerce dashboard"
            ... )

        Full portfolio project with all metadata::

            >>> project = PortfolioProjectModel(
            ...     title="E-commerce Platform Redesign",
            ...     slug="ecommerce-redesign",
            ...     description="Complete redesign of online retail platform with modern UI and improved conversion rates",
            ...     category="Web Design",
            ...     thumbnail_src="/images/portfolio/ecommerce.jpg",
            ...     thumbnail_alt="E-commerce platform showing product grid and shopping cart",
            ...     client="ShopCo Inc.",
            ...     date="2024-01",
            ...     url="/portfolio/ecommerce-redesign"
            ... )

        Project linking to external site::

            >>> project = PortfolioProjectModel(
            ...     title="TechCorp Rebranding",
            ...     slug="techcorp-rebrand",
            ...     description="Complete brand identity overhaul",
            ...     category="Branding",
            ...     thumbnail_src="/images/portfolio/techcorp.jpg",
            ...     thumbnail_alt="TechCorp brand identity showcase",
            ...     client="TechCorp",
            ...     date="2023",
            ...     url="https://techcorp.com"
            ... )

    Note:
        When using as a collection, projects are stored in
        `pages/portfolio-colllection/*.yaml` and processed through
        the universal collection system (ADR-004).
    """

    title: str
    slug: str
    description: str | None = None
    category: str
    thumbnail_src: str
    thumbnail_alt: str
    client: str | None = None
    date: str | None = None
    url: str | None = None


class PortfolioGridSectionContentModel(BaseSectionContent):
    """Portfolio grid section for displaying filterable project showcases.

    This section displays portfolio projects in a responsive grid layout with
    optional category-based filtering. Ideal for agencies, freelancers, and
    creative professionals to showcase their work.

    Features:
        - Responsive grid layout (2-4 columns depending on viewport)
        - Client-side category filtering (no page reload)
        - Hover effects and image overlays
        - Smooth transitions when filtering
        - Optional lightbox for project previews

    Filter Behavior:
        When `show_filter = true`, displays category buttons above the grid.
        Clicking a category filters projects client-side using JavaScript.
        All projects are included in initial HTML (SEO-friendly).

    Schema.org Mapping:
        Maps to ItemList of CreativeWork:
            - @type: "ItemList"
            - itemListElement → array of CreativeWork items with position
            - Each project includes full CreativeWork metadata

    Component Variants:
        The corresponding Astro component supports multiple layouts:
            - grid: Standard masonry-style grid (default)
            - cards: Card-based layout with borders and shadows
            - minimal: Clean minimal design with hover overlays
            - showcase: Large featured projects with smaller thumbnails

    Attributes:
        title (str | None): Section title.
            Describes the portfolio collection.
            Examples: "Our Work", "Featured Projects", "Case Studies"
        subtitle (str | None): Section subtitle or description.
            Provides additional context about the portfolio.
            Example: "Recent projects we're proud of"
        categories (list[str]): List of category names for filtering.
            These become clickable filter buttons. Order determines display order.
            Examples: ["Web Design", "Mobile Apps", "Branding", "UI/UX"]
            Default: []
        filter_categories (list[str]): Alternative field name for categories.
            Alias for `categories` for backward compatibility.
            Default: []
        projects (list[PortfolioProjectModel]): Portfolio projects to display.
            Can be inline data or populated from collection generator.
            Default: []
        show_filter (bool): Whether to show category filter controls.
            If True, displays filter buttons. If False, shows all projects without filtering UI.
            Default: True
        show_filters (bool): Alias for show_filter.
            Alternative field name for backward compatibility.
            Default: True

    Example:
        Basic portfolio grid::

            >>> portfolio = PortfolioGridSectionContentModel(
            ...     title="Our Work",
            ...     projects=[
            ...         PortfolioProjectModel(
            ...             title="Project 1",
            ...             slug="project-1",
            ...             category="Web Design",
            ...             thumbnail_src="/images/p1.jpg",
            ...             thumbnail_alt="Project 1"
            ...         )
            ...     ]
            ... )

        Portfolio with filtering::

            >>> portfolio = PortfolioGridSectionContentModel(
            ...     title="Featured Projects",
            ...     subtitle="Showcasing our best work across multiple disciplines",
            ...     categories=["Web Design", "Mobile Apps", "Branding"],
            ...     projects=[...],
            ...     show_filter=True
            ... )

        Portfolio without filters (all visible)::

            >>> portfolio = PortfolioGridSectionContentModel(
            ...     title="Recent Work",
            ...     projects=[...],
            ...     show_filter=False
            ... )

        Multi-category project setup::

            >>> portfolio = PortfolioGridSectionContentModel(
            ...     title="Portfolio",
            ...     categories=["Web Design", "Branding", "Print", "UI/UX", "Development"],
            ...     filter_categories=["All", "Featured"],  # Additional meta-filters
            ...     projects=[
            ...         PortfolioProjectModel(
            ...             title="Corporate Website",
            ...             slug="corporate-site",
            ...             category="Web Design",
            ...             thumbnail_src="/images/portfolio/corp.jpg",
            ...             thumbnail_alt="Corporate website homepage"
            ...         ),
            ...         PortfolioProjectModel(
            ...             title="Brand Identity",
            ...             slug="brand-identity",
            ...             category="Branding",
            ...             thumbnail_src="/images/portfolio/brand.jpg",
            ...             thumbnail_alt="Brand identity showcase"
            ...         )
            ...     ],
            ...     show_filter=True
            ... )

    Collection System Integration:
        For large portfolios, use the collection system:

        1. Define in `pages/portfolio.yaml`::

            page_id: portfolio
            collection_type: "portfolio"
            schema_type: "CreativeWork"
            item_template: "portfolio-item"

        2. Add projects in `pages/portfolio-colllection/*.yaml`

        3. Generator auto-creates project detail pages and populates listings

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
        - templates_astro/src/components/sections/PortfolioGrid.astro
        - src_py/generator/helpers/collection_pages.py
    """

    title: str | None = None
    subtitle: str | None = None
    categories: list[str] = Field(default_factory=list)
    filter_categories: list[str] = Field(default_factory=list)
    projects: list[PortfolioProjectModel] = Field(default_factory=list)
    show_filter: bool = True
    show_filters: bool = True


# =============================================================================
# IMAGE GALLERY MODELS
# =============================================================================


class GalleryImageModel(BaseModel):
    """Individual image in a gallery collection.

    Represents a single image within a gallery, including source paths,
    accessibility text, and optional captions for context.

    Lightbox Integration:
        When displayed in ImageGallerySectionContentModel, these images
        support lightbox/modal viewing:
            - Thumbnail displayed in grid (thumbnail_src or src)
            - Full-size image shown in lightbox overlay (src)
            - Caption displayed below image in lightbox

    Schema.org Mapping:
        Maps to Schema.org ImageObject with:
            - src → ImageObject.contentUrl
            - alt → ImageObject.description
            - caption → ImageObject.caption
            - thumbnail_src → ImageObject.thumbnail

    Attributes:
        src (str): Full-size image source path (required).
            Path to the main high-resolution image shown in lightbox.
            Should be optimized for web but maintain quality.
            Examples: "/images/gallery/sunset.jpg" or "/photos/2024/event-photo.jpg"
        alt (str): Image alt text for accessibility (required).
            Describes the image content for screen readers and SEO.
            Should be descriptive but concise.
            Example: "Sunset over Mount Rainier with pink and orange clouds"
        caption (str | None): Optional caption displayed with the image.
            Provides context, attribution, or additional information.
            Shown below the image in lightbox view.
            Examples: "Taken at Mount Rainier, WA - July 2024" or "Photo by Jane Doe"
        thumbnail_src (str | None): Thumbnail image for grid display.
            Smaller, optimized version for gallery grid (typically 400x400px).
            If not provided, `src` is used for both grid and lightbox.
            Example: "/images/gallery/thumbs/sunset.jpg"

    Example:
        Basic gallery image::

            >>> image = GalleryImageModel(
            ...     src="/images/gallery/sunset.jpg",
            ...     alt="Sunset over mountains"
            ... )

        Gallery image with caption::

            >>> image = GalleryImageModel(
            ...     src="/images/gallery/sunset.jpg",
            ...     alt="Beautiful sunset over mountains with dramatic clouds",
            ...     caption="Taken at Mount Rainier, WA - July 2024"
            ... )

        Gallery image with separate thumbnail::

            >>> image = GalleryImageModel(
            ...     src="/images/gallery/high-res/sunset.jpg",
            ...     alt="Sunset over mountains",
            ...     caption="Mount Rainier National Park",
            ...     thumbnail_src="/images/gallery/thumbs/sunset.jpg"
            ... )

        Event photography with attribution::

            >>> image = GalleryImageModel(
            ...     src="/images/events/conference-2024.jpg",
            ...     alt="Conference attendees networking in main hall",
            ...     caption="TechConf 2024 - Photo by Jane Smith"
            ... )

    Note:
        For optimal performance, use separate thumbnails (thumbnail_src)
        for large galleries. Thumbnails should be optimized for grid display
        while full images maintain quality for lightbox viewing.
    """

    src: str
    alt: str
    caption: str | None = None
    thumbnail_src: str | None = None


class ImageGallerySectionContentModel(BaseSectionContent):
    """Image gallery section with responsive grid and lightbox.

    Displays a collection of images in a responsive masonry or grid layout
    with built-in lightbox/modal functionality for full-size viewing.

    Features:
        - Responsive grid layout (2-4 columns)
        - Click to open lightbox with full-size images
        - Keyboard navigation in lightbox (arrow keys, ESC to close)
        - Optional captions displayed in lightbox
        - Lazy loading for performance
        - Touch gestures for mobile (swipe to navigate)

    Lightbox Behavior:
        - Click any image to open in fullscreen overlay
        - Navigate between images with arrow buttons or keyboard
        - Display captions below images
        - Close with X button, ESC key, or click outside image
        - Preserves scroll position when closing

    Schema.org Mapping:
        Maps to Schema.org ImageGallery with:
            - @type: "ImageGallery"
            - name → ImageGallery.name
            - description → ImageGallery.description
            - associatedMedia → array of ImageObject items

    Component Variants:
        The Astro component supports multiple layouts:
            - grid: Standard uniform grid (default)
            - masonry: Pinterest-style masonry layout
            - justified: Justified rows (preserves aspect ratios)
            - slider: Horizontal scrolling carousel

    Attributes:
        title (str | None): Section title.
            Describes the gallery collection.
            Examples: "Photo Gallery", "Event Photos", "Project Images"
        subtitle (str | None): Section subtitle or description.
            Provides context about the gallery contents.
            Examples: "Our latest photography" or "TechConf 2024 Highlights"
        images (list[GalleryImageModel]): List of gallery images to display.
            Order determines display sequence in grid and lightbox navigation.
            Default: []

    Example:
        Basic image gallery::

            >>> gallery = ImageGallerySectionContentModel(
            ...     title="Photo Gallery",
            ...     images=[
            ...         GalleryImageModel(
            ...             src="/images/gallery/photo1.jpg",
            ...             alt="Photo 1"
            ...         ),
            ...         GalleryImageModel(
            ...             src="/images/gallery/photo2.jpg",
            ...             alt="Photo 2"
            ...         )
            ...     ]
            ... )

        Event photography gallery::

            >>> gallery = ImageGallerySectionContentModel(
            ...     title="TechConf 2024",
            ...     subtitle="Highlights from this year's conference",
            ...     images=[
            ...         GalleryImageModel(
            ...             src="/images/events/keynote.jpg",
            ...             alt="Keynote speaker on stage",
            ...             caption="Opening keynote by Dr. Jane Smith"
            ...         ),
            ...         GalleryImageModel(
            ...             src="/images/events/networking.jpg",
            ...             alt="Attendees networking",
            ...             caption="Networking session in the main hall"
            ...         ),
            ...         GalleryImageModel(
            ...             src="/images/events/workshop.jpg",
            ...             alt="Workshop in progress",
            ...             caption="AI workshop with hands-on coding"
            ...         )
            ...     ]
            ... )

        Project showcase gallery::

            >>> gallery = ImageGallerySectionContentModel(
            ...     title="Project Screenshots",
            ...     subtitle="UI/UX design for mobile app",
            ...     images=[
            ...         GalleryImageModel(
            ...             src="/images/projects/app-home.jpg",
            ...             alt="App home screen",
            ...             caption="Home screen with personalized feed",
            ...             thumbnail_src="/images/projects/thumbs/app-home.jpg"
            ...         ),
            ...         GalleryImageModel(
            ...             src="/images/projects/app-profile.jpg",
            ...             alt="User profile screen",
            ...             caption="Profile management interface",
            ...             thumbnail_src="/images/projects/thumbs/app-profile.jpg"
            ...         )
            ...     ]
            ... )

        Photography portfolio::

            >>> gallery = ImageGallerySectionContentModel(
            ...     title="Landscape Photography",
            ...     subtitle="Capturing nature's beauty",
            ...     images=[
            ...         GalleryImageModel(
            ...             src="/images/portfolio/mountain-sunset.jpg",
            ...             alt="Sunset over mountain peaks",
            ...             caption="Mount Rainier - July 2024"
            ...         ),
            ...         GalleryImageModel(
            ...             src="/images/portfolio/forest-fog.jpg",
            ...             alt="Misty forest with sunbeams",
            ...             caption="Olympic National Forest - August 2024"
            ...         )
            ...     ]
            ... )

    Performance Considerations:
        - Use thumbnail_src for faster grid loading
        - Implement lazy loading for images below the fold
        - Optimize images for web (WebP format recommended)
        - Consider progressive JPEG for large images

    See Also:
        - templates_astro/src/components/sections/ImageGallery.astro
        - PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md (Image optimization)
    """

    title: str | None = None
    subtitle: str | None = None
    images: list[GalleryImageModel] = Field(default_factory=list)


# =============================================================================
# VIDEO EMBED MODELS
# =============================================================================


class VideoEmbedSectionContentModel(BaseSectionContent):
    """Video embed section supporting multiple video platforms.

    Embeds videos from YouTube, Vimeo, or direct video files with responsive
    containers, poster images, and customizable playback options.

    Supported Platforms:
        - YouTube: Standard watch URLs or embed URLs
        - Vimeo: Standard video URLs or embed URLs
        - Direct: MP4, WebM, or OGG video files hosted on your server

    Features:
        - Responsive aspect ratio containers (16:9, 4:3, 21:9, etc.)
        - Optional poster/thumbnail images
        - Autoplay and mute controls
        - Privacy-enhanced YouTube embeds (youtube-nocookie.com)
        - Lazy loading for performance
        - Fullscreen support

    Video URL Formats:
        YouTube:
            - Watch: https://www.youtube.com/watch?v=VIDEO_ID
            - Short: https://youtu.be/VIDEO_ID
            - Embed: https://www.youtube.com/embed/VIDEO_ID

        Vimeo:
            - Standard: https://vimeo.com/VIDEO_ID
            - Embed: https://player.vimeo.com/video/VIDEO_ID

        Direct:
            - Absolute: /videos/demo.mp4
            - Relative: videos/demo.mp4
            - External: https://example.com/video.mp4

    Schema.org Mapping:
        Maps to Schema.org VideoObject with:
            - video_title/title → VideoObject.name
            - caption → VideoObject.description
            - video_url → VideoObject.contentUrl
            - poster_src → VideoObject.thumbnailUrl
            - aspect_ratio → VideoObject.aspectRatio

    Attributes:
        title (str | None): Section title above the video player.
            Examples: "Product Demo", "Watch Our Video", "Tutorial"
        subtitle (str | None): Section subtitle or description.
            Additional context about the video.
            Example: "Learn how to use ASTROFORGE in 5 minutes"
        video_title (str | None): Specific title for the video itself.
            Used in Schema.org VideoObject. Falls back to `title` if not set.
            Example: "ASTROFORGE Quick Start Tutorial"
        video_url (str): Video URL (required).
            YouTube, Vimeo, or direct video file path.
            Examples:
                - "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
                - "https://vimeo.com/123456789"
                - "/videos/demo.mp4"
        video_type (str | None): Platform type for proper embedding.
            Values: "youtube", "vimeo", "direct"
            Auto-detected from URL if not specified.
        poster_src (str | None): Poster/thumbnail image shown before playback.
            Should match video aspect ratio. Recommended: 1280x720px for 16:9.
            Example: "/images/video-posters/demo.jpg"
        poster_alt (str | None): Alt text for poster image.
            Required for accessibility if poster is used.
            Example: "Product demo video showing dashboard interface"
        thumbnail_src (str | None): Alternative field name for poster_src.
            Alias for backward compatibility.
        caption (str | None): Caption or description shown below video.
            Examples: "See ASTROFORGE in action" or "Duration: 5:30"
        aspect_ratio (str | None): Video aspect ratio for responsive container.
            Common values: "16:9" (widescreen), "4:3" (standard), "21:9" (ultrawide)
            Default: "16:9"
        autoplay (bool): Whether to start playing automatically.
            Note: Most browsers require muted=True for autoplay to work.
            Default: False
        muted (bool): Whether to mute audio by default.
            Required for autoplay in most browsers.
            Default: True

    Example:
        YouTube video embed::

            >>> video = VideoEmbedSectionContentModel(
            ...     title="Product Demo",
            ...     video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            ...     video_type="youtube",
            ...     poster_src="/images/video-poster.jpg",
            ...     poster_alt="Product demo preview",
            ...     caption="See ASTROFORGE in action",
            ...     aspect_ratio="16:9"
            ... )

        Vimeo video embed::

            >>> video = VideoEmbedSectionContentModel(
            ...     title="Case Study",
            ...     video_url="https://vimeo.com/123456789",
            ...     video_type="vimeo",
            ...     aspect_ratio="16:9"
            ... )

        Direct video file with autoplay::

            >>> video = VideoEmbedSectionContentModel(
            ...     video_url="/videos/hero-background.mp4",
            ...     video_type="direct",
            ...     autoplay=True,
            ...     muted=True,
            ...     aspect_ratio="21:9"
            ... )

        Tutorial video with full metadata::

            >>> video = VideoEmbedSectionContentModel(
            ...     title="Getting Started Tutorial",
            ...     subtitle="Learn the basics in under 10 minutes",
            ...     video_title="ASTROFORGE Quick Start Guide",
            ...     video_url="https://www.youtube.com/watch?v=abc123",
            ...     video_type="youtube",
            ...     poster_src="/images/tutorials/quickstart-thumb.jpg",
            ...     poster_alt="Tutorial thumbnail showing ASTROFORGE dashboard",
            ...     caption="Duration: 8:45 | Beginner Friendly",
            ...     aspect_ratio="16:9",
            ...     autoplay=False,
            ...     muted=False
            ... )

        Background video (hero section)::

            >>> video = VideoEmbedSectionContentModel(
            ...     video_url="/videos/hero-loop.mp4",
            ...     video_type="direct",
            ...     autoplay=True,
            ...     muted=True,
            ...     aspect_ratio="16:9"
            ... )

    Browser Autoplay Policies:
        Modern browsers restrict autoplay with sound:
            - autoplay=True + muted=True: Usually works
            - autoplay=True + muted=False: Blocked by most browsers
            - User interaction required for unmuted autoplay

    See Also:
        - templates_astro/src/components/sections/VideoEmbed.astro
        - PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md (Video optimization)
    """

    title: str | None = None
    subtitle: str | None = None
    video_title: str | None = None
    video_url: str
    video_type: str | None = None
    poster_src: str | None = None
    poster_alt: str | None = None
    thumbnail_src: str | None = None
    caption: str | None = None
    aspect_ratio: str | None = None
    autoplay: bool = False
    muted: bool = True
