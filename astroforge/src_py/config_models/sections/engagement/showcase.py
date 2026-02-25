"""Showcase Section Models for Content Presentation.

This module provides Pydantic models for visual content presentation sections
that showcase brand elements, features, and partnerships. These sections build
credibility through social proof and demonstrate product value through visual
storytelling.

The showcase sections support:
    - Introduction sections with text and media
    - Client/partner logo displays (static or animated)
    - Feature demonstrations with alternating layouts
    - Responsive image galleries and carousels
    - Schema.org Organization markup for logos

Visual Storytelling Best Practices:
    - Use high-quality images that tell a story
    - Alternate text/image positions for rhythm
    - Include CTAs at natural break points
    - Maintain consistent visual hierarchy
    - Optimize images for web performance

Python Features:
    - Modern type hints: str | None, list[T], dict[K,V] (Python 3.12+)
    - Comprehensive docstrings with visual design examples
    - Pydantic Field validation for required visual elements
    - F-string formatting in error messages

Example YAML Configuration:
    ```yaml
    # Introduction section
    - type: intro
      title: "About Our Company"
      text: "We've been revolutionizing web development since 2010..."
      image_src: "/images/team-photo.jpg"
      cta:
        text: "Our Story"
        url: "/about"

    # Logo cloud
    - type: logo_cloud
      title: "Trusted By Industry Leaders"
      variant: grid
      grayscale: true
      columns: 5
      logos:
        - name: "Acme Corp"
          src: "/logos/acme.svg"
          url: "https://acme.com"

    # Feature showcase
    - type: feature_showcase
      title: "Features That Matter"
      alternate_layout: true
      features:
        - title: "Lightning Fast"
          description: "Optimized for speed..."
          image_src: "/features/speed.jpg"
    ```

SEO and Schema.org Integration:
    LogoCloudSectionContentModel generates Organization[] markup:
        ```json
        {
          "@type": "Organization",
          "@id": "https://example.com/",
          "name": "Client Name",
          "url": "https://client.com",
          "logo": "https://example.com/logos/client.svg"
        }
        ```

    This markup:
        - Establishes business relationships in Knowledge Graph
        - Can improve brand authority signals
        - Supports entity recognition for partnerships

Conversion Optimization:
    - Logo clouds build immediate trust
    - Feature showcases answer "why choose us?"
    - Intro sections establish brand personality
    - Alternating layouts maintain engagement
    - CTAs should align with user journey stage

Astro Components:
    Rendered by:
        - templates_astro/src/components/sections/Intro.astro
        - templates_astro/src/components/sections/LogoCloud.astro
        - templates_astro/src/components/sections/FeatureShowcase.astro
    Features:
        - Lazy loading for images
        - Intersection Observer animations
        - Responsive image srcsets
        - Smooth scroll to anchors

Sections Included:
    IntroSectionContentModel: Text + media introduction sections
    LogoCloudSectionContentModel: Client/partner logo displays
    FeatureShowcaseSectionContentModel: Alternating feature layouts

See Also:
    - sections.core.hero: Above-the-fold introductions
    - engagement.enterprise: B2B-focused showcase sections
    - sections.content.features: Grid-based feature sections
"""

from pydantic import BaseModel, Field

from ...common import ButtonModel
from ..base import BaseSectionContent

# =============================================================================
# INTRO SECTION MODELS
# =============================================================================


class IntroSectionContentModel(BaseSectionContent):
    """Introduction section with text and optional media.

    A versatile content section combining headline, body text, and optional visual
    media (image or video). Perfect for about sections, service descriptions, or
    any narrative content that benefits from visual support.

    Intro sections work best when:
        - Text tells a compelling story
        - Media reinforces the message visually
        - CTA provides natural next step
        - Content is scannable (paragraphs, lists)
        - Mobile layout stacks cleanly

    Common Use Cases:
        - About Us sections
        - Service/product introductions
        - Company mission statements
        - Team presentations
        - Process explanations
        - Landing page supporting content

    Args:
        title: Optional headline for the section. Should be clear and descriptive.
            Examples: "About Our Company", "How It Works", "Meet The Team"
        subtitle: Optional supporting headline or tagline. Provides context for title.
        text: Main content body. Required. Supports markdown formatting (paragraphs,
            lists, bold, italic). Keep paragraphs short for readability. Use lists
            for key points.
        image_src: Path to section image. Works with absolute or relative URLs.
            Displays alongside text in desktop layouts, above text on mobile.
        image_alt: Descriptive alt text for accessibility and SEO. Required if
            image_src provided. Should describe image content, not repeat title.
        video_url: Video URL as alternative to static image. Supports:
            - YouTube URLs (embedded automatically)
            - Vimeo URLs (embedded automatically)
            - Direct video files (.mp4, .webm)
            Note: video_url and image_src are mutually exclusive - prefer video
            for demonstrations, image for static scenes.
        cta: Optional ButtonModel call-to-action. Provides next step after reading.
            Examples: "Learn More", "See Our Work", "Contact Us", "Get Started"

    Example:
        Basic intro with image::

            ```yaml
            type: intro
            title: "About Our Company"
            text: |
              We've been serving the community since 2010, helping businesses
              grow through innovative web solutions.

              Our mission is to make world-class design accessible to everyone.
            image_src: "/images/team-photo.jpg"
            image_alt: "Our team collaborating in the office"
            cta:
              text: "Our Story"
              url: "/about"
            ```

        Video introduction::

            ```yaml
            type: intro
            title: "See How It Works"
            subtitle: "A quick 2-minute overview"
            text: |
              Watch this short video to understand how our platform helps you
              achieve your goals faster.
            video_url: "https://youtube.com/watch?v=example"
            ```

        Multi-paragraph with markdown::

            ```yaml
            type: intro
            title: "Our Approach"
            text: |
              ## Strategy First

              We start every project with deep discovery:

              - Understand your goals
              - Research your audience
              - Analyze competitors
              - Define success metrics

              **Then** we design and build solutions that work.
            image_src: "/images/strategy-board.jpg"
            image_alt: "Strategy planning session"
            ```

    Layout Behavior:
        Desktop (>768px):
            - Text and media side-by-side (50/50 split)
            - Media position alternates if multiple intros on page
            - CTA button appears below text

        Mobile (<768px):
            - Media stacks above text
            - Full-width display
            - Increased padding for readability

    Markdown Support:
        The text field supports CommonMark markdown:
            - **bold**, *italic*, ***bold italic***
            - ## Headings (h2-h6)
            - - Unordered lists
            - 1. Ordered lists
            - [Links](url)
            - `inline code`

        Not supported: Tables, images (use image_src instead)

    Media Best Practices:
        Images:
            - Use high-quality, professional photos
            - Recommended size: 1200x800px (3:2 ratio)
            - File format: WebP preferred, fallback to JPG
            - Optimize file size (<200KB for fast loading)
            - Ensure proper licensing/attribution

        Videos:
            - Keep under 3 minutes for engagement
            - Add captions for accessibility
            - Provide transcript link in text
            - Test autoplay behavior (often blocked)
            - Consider poster image for slow connections

    Astro Component:
        Rendered by: templates_astro/src/components/sections/Intro.astro
        Features:
            - Responsive image srcset generation
            - YouTube/Vimeo embed optimization
            - Markdown rendering with syntax highlighting
            - Lazy loading for media
            - Smooth scroll for anchor links

    SEO Considerations:
        - No specific Schema.org markup
        - text content fully crawlable
        - image_alt important for image SEO
        - Use semantic HTML (section, article tags)
        - Internal links in text pass PageRank

    Accessibility:
        - Semantic HTML structure
        - Descriptive image alt text required
        - Video captions/transcripts recommended
        - Sufficient color contrast for text
        - Keyboard-accessible CTA buttons

    Notes:
        - text is required (minimum content for section)
        - Either image_src OR video_url, not both
        - image_alt required when image_src provided
        - CTA optional but recommended for conversion
        - Test markdown rendering before deployment
    """

    title: str | None = None
    subtitle: str | None = None
    text: str
    image_src: str | None = None
    image_alt: str | None = None
    video_url: str | None = None
    cta: ButtonModel | None = None


# =============================================================================
# LOGO CLOUD MODELS
# =============================================================================


class LogoItemModel(BaseModel):
    """Individual client/partner logo item.

    Represents a single organization logo within a logo cloud. Each logo can
    link to the organization's website and contributes to Schema.org Organization
    markup when URLs are provided.

    Args:
        name: Organization name. Required for accessibility and Schema.org markup.
            Used in alt text if alt not provided. Examples: "Acme Corp", "TechStart Inc"
        src: Logo image file path. Required. Supports:
            - SVG (preferred for scalability): "/logos/acme.svg"
            - PNG (with transparency): "/logos/acme.png"
            - WebP (modern format): "/logos/acme.webp"
            Recommendation: Use SVG for crisp rendering at any size
        alt: Logo alt text for screen readers. Defaults to name if not provided.
            Best practice: Include company name in alt (e.g., "Acme Corp logo")
        url: Link to organization website. Optional but recommended for SEO.
            Generates Schema.org Organization markup when provided. Must be absolute
            URL (e.g., "https://acme.com")

    Example:
        Basic logo::

            ```yaml
            - name: "Acme Corp"
              src: "/logos/acme.svg"
              alt: "Acme Corporation"
              url: "https://example.com"
            ```

        Logo without link::

            ```yaml
            - name: "Partner Name"
              src: "/logos/partner.svg"
            ```

    Schema.org Integration:
        When url is provided, generates Organization markup::

            ```json
            {
              "@type": "Organization",
              "name": "Acme Corp",
              "url": "https://example.com",
              "logo": "https://yourdomain.com/logos/acme.svg"
            }
            ```

    Notes:
        - name and src are required
        - alt defaults to name if not provided
        - URL should be organization's official website
        - SVG logos scale perfectly across devices
    """

    name: str
    src: str
    alt: str | None = None
    url: str | None = None


class LogoCloudSectionContentModel(BaseSectionContent):
    """Client and partner logo showcase section.

    Displays organization logos in a grid or scrolling carousel to build credibility
    through social proof. Logo clouds are one of the most effective trust signals,
    especially when featuring recognizable brand names.

    Logo clouds work best when:
        - Brands are recognizable to target audience
        - Logos are visually consistent (similar styles)
        - Grayscale option creates unified appearance
        - Mobile layout remains clear and readable
        - Links provide additional validation

    Social Proof Psychology:
        - Featuring well-known brands transfers credibility
        - "As seen on" sections increase conversion rates
        - Industry leader logos reduce perceived risk
        - Partner showcases build authority
        - Client lists validate product-market fit

    Args:
        title: Optional section headline. Examples: "Trusted By Industry Leaders",
            "Our Clients", "Featured In", "Partners", "As Seen On"
        subtitle: Optional supporting text providing context. Examples: "Join 500+
            companies that trust our platform"
        logos: List of LogoItemModel objects representing organizations. Typically
            4-12 logos for optimal visual balance.
        columns: Number of columns in grid layout (3-8). Ignored for scroll variant.
            Recommended: 4-5 for desktop. Auto-responsive on smaller screens.
        logo_size: Visual size of logos. Options: "small", "medium", "large".
            Defaults to "medium". Affects padding and height constraints.
        grayscale: Boolean flag for grayscale logos with color on hover. When true,
            logos display in grayscale, revealing full color on hover. Creates
            unified appearance across different brand colors. Defaults to False.

    Variants (via variant field from BaseSectionContent):
        grid: Static grid layout (default)
            - Logos arranged in responsive grid
            - Configurable column count
            - Best for: 4-12 logos
            - Maintains aspect ratios

        scroll: Infinite horizontal scroll/carousel
            - Logos scroll continuously
            - Duplicates logos for seamless loop
            - Best for: 6+ logos or limited vertical space
            - Auto-pauses on hover

    Example:
        Grid layout with grayscale::

            ```yaml
            type: logo_cloud
            variant: grid
            title: "Trusted By Industry Leaders"
            subtitle: "Join 500+ companies worldwide"
            columns: 5
            grayscale: true
            logo_size: medium
            logos:
              - name: "Acme Corp"
                src: "/logos/acme.svg"
                url: "https://acme.com"
              - name: "TechStart Inc"
                src: "/logos/techstart.svg"
                url: "https://techstart.com"
              - name: "Global Solutions"
                src: "/logos/global.svg"
              - name: "Innovation Labs"
                src: "/logos/innov.svg"
            ```

        Scrolling carousel::

            ```yaml
            type: logo_cloud
            variant: scroll
            title: "As Featured In"
            logos:
              - name: "TechCrunch"
                src: "/logos/techcrunch.svg"
                url: "https://techcrunch.com/article"
              - name: "Forbes"
                src: "/logos/forbes.svg"
              - name: "Wired"
                src: "/logos/wired.svg"
            ```

        Simple client list::

            ```yaml
            type: logo_cloud
            title: "Our Clients"
            columns: 4
            logos:
              - name: "Client 1"
                src: "/logos/client1.svg"
              - name: "Client 2"
                src: "/logos/client2.svg"
            ```

    Logo Preparation:
        File formats:
            - SVG: Preferred (scales infinitely, small file size)
            - PNG: Acceptable (ensure high resolution, transparent background)
            - WebP: Modern alternative to PNG

        Design guidelines:
            - Consistent aspect ratios across logos
            - Transparent backgrounds
            - Single color or simple designs work best in grayscale
            - Adequate padding within logo SVG
            - Test at actual display size

        File optimization:
            - Compress SVGs (remove unnecessary metadata)
            - PNG logos <50KB each
            - Use consistent dimensions (e.g., all 200px height)

    Schema.org Markup:
        Generates Organization[] structured data for each logo with URL::

            ```json
            {
              "@context": "https://schema.org",
              "@type": "ItemList",
              "itemListElement": [
                {
                  "@type": "Organization",
                  "name": "Acme Corp",
                  "url": "https://acme.com",
                  "logo": "https://yourdomain.com/logos/acme.svg"
                }
              ]
            }
            ```

        SEO Benefits:
            - Establishes business relationships in Knowledge Graph
            - Builds entity associations
            - Supports brand authority signals
            - Validates partnerships for search engines

    Conversion Impact:
        Studies show logo clouds can:
            - Increase conversion rates by 15-30%
            - Reduce bounce rates through trust building
            - Improve perceived legitimacy
            - Validate product quality through association

    Layout Behavior:
        Desktop (>1024px):
            - Grid: Full column count displayed
            - Scroll: 5-6 logos visible at once

        Tablet (768-1024px):
            - Grid: Reduces to 3-4 columns
            - Scroll: 3-4 logos visible

        Mobile (<768px):
            - Grid: 2 columns maximum
            - Scroll: 2-3 logos visible

    Grayscale Implementation:
        CSS filter approach:
            - Logos converted to grayscale(100%)
            - Hover/focus reveals color (grayscale(0%))
            - Smooth 0.3s transition
            - Maintains accessibility (contrast preserved)

    Astro Component:
        Rendered by: templates_astro/src/components/sections/LogoCloud.astro
        Features:
            - CSS Grid for responsive layout
            - Intersection Observer for scroll animation
            - Lazy loading for logo images
            - Smooth infinite scroll (requestAnimationFrame)
            - Keyboard accessible links

    Accessibility:
        - Each logo has descriptive alt text
        - Links have focus indicators
        - Scroll animation pauses on focus/hover
        - Sufficient contrast in grayscale mode
        - Screen readers announce logo names

    Best Practices:
        - Use 4-12 logos (too few lacks impact, too many dilutes message)
        - Feature recognizable brands first
        - Update regularly to stay current
        - Get permission to use brand logos
        - Link to case studies or testimonials if available
        - Consider geographic relevance to audience

    Common Mistakes to Avoid:
        - Inconsistent logo sizes or styles
        - Poor quality or pixelated logos
        - Too many logos (analysis paralysis)
        - Using competitors' logos
        - Outdated or irrelevant brands
        - Broken links to organization sites

    Notes:
        - columns applies only to grid variant
        - grayscale works best with colorful, diverse logos
        - Scroll variant requires 6+ logos for effective loop
        - Test logo visibility on both light/dark backgrounds
        - Consider A/B testing logo order for impact
    """

    title: str | None = None
    subtitle: str | None = None
    logos: list[LogoItemModel] = Field(default_factory=list)
    columns: int | None = Field(
        default=None, ge=3, le=8, description="Number of columns in grid (3-8)"
    )
    logo_size: str | None = Field(
        default="medium", description="Logo size: 'small', 'medium', 'large'"
    )
    grayscale: bool | None = Field(
        default=False, description="Show logos in grayscale (hover reveals color)"
    )


# =============================================================================
# FEATURE SHOWCASE MODELS (Enterprise alternating layout)
# =============================================================================


class FeatureShowcaseItemModel(BaseModel):
    """Individual feature item with alternating image/text layout.

    Represents a single feature or benefit with visual demonstration. Designed
    for alternating left/right layouts that create visual rhythm and maintain
    user engagement through the page.

    Args:
        title: Feature headline. Should be concise and benefit-focused. Required.
            Examples: "Advanced Analytics", "Lightning Fast Performance", "Enterprise Security"
        description: Detailed explanation of the feature and its benefits. Required.
            Should focus on outcomes, not just functionality. Typically 2-4 sentences.
        image_src: Path to feature screenshot, diagram, or illustration. Shows
            visual proof of the feature. Recommended size: 800x600px or larger.
        image_alt: Descriptive alt text for image. Should describe what's shown,
            not just repeat the title. Important for accessibility and image SEO.
        cta: Optional ButtonModel for feature-specific action. Examples: "Try It Now",
            "Learn More", "See Demo", "Watch Video"
        tags: List of tags for categorization or filtering. Can be used for:
            - Feature filtering in UI
            - Analytics grouping
            - SEO keyword opportunities
            Examples: ["analytics", "reporting"], ["security", "enterprise"]
        icon: Optional icon identifier for visual accent. Examples: "chart-bar",
            "lock", "zap", "users". Displayed alongside title on mobile layouts.

    Example:
        Feature with image::

            ```yaml
            - title: "Advanced Analytics"
              description: "Real-time insights into your data with customizable dashboards and automated reports"
              image_src: "/images/analytics-dashboard.png"
              image_alt: "Analytics dashboard showing real-time metrics"
              icon: "chart-bar"
              tags: ["analytics", "data"]
            ```

        Feature with CTA::

            ```yaml
            - title: "AI-Powered Search"
              description: "Natural language queries return exactly what you need in milliseconds"
              image_src: "/images/search-demo.jpg"
              image_alt: "Search interface with natural language query"
              cta:
                text: "Try Search Demo"
                url: "/demo/search"
              tags: ["ai", "search"]
            ```

    Layout Pattern:
        Features alternate image position automatically:
            - Feature 1: Image left, text right
            - Feature 2: Image right, text left
            - Feature 3: Image left, text right
            - And so on...

    Notes:
        - title and description are required
        - image_src highly recommended for visual proof
        - tags are optional but useful for organization
        - icon appears on mobile when space is limited
    """

    title: str
    description: str
    image_src: str | None = None
    image_alt: str | None = None
    cta: ButtonModel | None = None
    tags: list[str] = Field(default_factory=list)
    icon: str | None = None


class FeatureShowcaseSectionContentModel(BaseSectionContent):
    """Feature showcase with alternating image/text layouts.

    Enterprise-grade feature presentation section using alternating 50/50 split
    layouts. Each feature displays with text on one side and visual demonstration
    on the other, automatically alternating positions to create visual rhythm.

    This section excels at:
        - Demonstrating product features with visual proof
        - Creating engaging long-form landing pages
        - Explaining complex functionality clearly
        - Maintaining user attention through variety
        - Converting through benefit-focused messaging

    Design Pattern:
        Uses the "alternating feature" pattern popularized by SaaS companies:
            1. Feature with image left, text right
            2. Feature with text left, image right
            3. Repeat alternating pattern

        This creates:
            - Visual rhythm that guides eye movement
            - Balanced page composition
            - Natural reading flow (Z-pattern)
            - Prevention of layout monotony

    Args:
        title: Optional section headline. Examples: "Why Choose Us", "Features That
            Matter", "Everything You Need", "Built For Your Success"
        subtitle: Optional supporting text setting context. Examples: "Powerful
            features that help you work smarter", "See what makes us different"
        features: List of FeatureShowcaseItemModel objects. Typically 3-6 features
            for optimal page length. More than 8 can overwhelm users.
        alternate_layout: Whether to alternate image position between features.
            Defaults to True. Set to False to keep all images on same side (less
            common, less engaging).

    Example:
        Standard alternating showcase::

            ```yaml
            type: feature_showcase
            title: "Why Choose Us"
            subtitle: "Features that make the difference"
            alternate_layout: true
            features:
              - title: "Lightning Fast Performance"
                description: "Our optimized infrastructure delivers sub-second load times"
                image_src: "/features/performance.jpg"
                image_alt: "Performance metrics showing 0.3s load time"
                icon: "zap"

              - title: "Enterprise-Grade Security"
                description: "Bank-level encryption protects your data 24/7"
                image_src: "/features/security.jpg"
                image_alt: "Security dashboard with encryption status"
                icon: "shield"

              - title: "Seamless Integrations"
                description: "Connect with 100+ tools your team already uses"
                image_src: "/features/integrations.jpg"
                image_alt: "Integration marketplace showing popular apps"
                icon: "plug"
            ```

        With CTAs per feature::

            ```yaml
            type: feature_showcase
            title: "Platform Highlights"
            features:
              - title: "Advanced Analytics"
                description: "Gain insights with real-time dashboards and custom reports"
                image_src: "/features/analytics.png"
                cta:
                  text: "Explore Analytics"
                  url: "/features/analytics"

              - title: "Team Collaboration"
                description: "Work together with comments, mentions, and shared workspaces"
                image_src: "/features/collaboration.png"
                cta:
                  text: "See Collaboration"
                  url: "/features/collaboration"
            ```

    Schema.org Markup:
        Generates ItemList structured data::

            ```json
            {
              "@context": "https://schema.org",
              "@type": "ItemList",
              "itemListElement": [
                {
                  "@type": "ListItem",
                  "position": 1,
                  "name": "Lightning Fast Performance"
                }
              ]
            }
            ```

        Benefits:
            - Helps search engines understand feature hierarchy
            - Can appear in rich results for "features" queries
            - Improves structured data completeness score

    Layout Behavior:
        Desktop (>1024px):
            - 50/50 split (text 50%, image 50%)
            - Alternating sides based on position
            - Vertical padding between features

        Tablet (768-1024px):
            - Maintains 50/50 split
            - Slightly reduced padding
            - Images may scale down proportionally

        Mobile (<768px):
            - Stacks vertically (image above text)
            - Full-width images
            - Larger touch-friendly CTAs

    Visual Hierarchy:
        Each feature block includes:
            1. Optional icon (mobile accent)
            2. Title (H3, 24-32px)
            3. Description (16-18px, 1.6 line height)
            4. Optional CTA button
            5. Full-width or contained image

    Content Strategy:
        Title: Benefit-oriented, not feature names
            - ✅ "Lightning Fast Performance" (benefit)
            - ❌ "Caching System" (feature)

        Description: Focus on outcomes
            - What problem does it solve?
            - How does it help the user?
            - What's the tangible benefit?

        Images: Show, don't tell
            - Actual product screenshots
            - Annotated interface examples
            - Visual metaphors for abstract concepts

    Image Best Practices:
        - Use high-quality, professional images
        - Recommended size: 1000x750px (4:3 ratio)
        - Add subtle shadows for depth
        - Annotate screenshots with highlights
        - Optimize file size (<300KB per image)
        - Consider dark mode variations

    Astro Component:
        Rendered by: templates_astro/src/components/sections/FeatureShowcase.astro
        Features:
            - CSS Grid for flexible layouts
            - Intersection Observer for scroll animations
            - Lazy loading for images
            - Responsive image srcsets
            - Smooth reveal animations (fade + slide)

    Conversion Optimization:
        - Lead with strongest feature
        - Include 3-5 features (sweet spot for engagement)
        - Add CTAs to high-value features
        - Use animated GIFs or videos for complex features
        - A/B test feature order for conversion impact

    Performance Considerations:
        - Lazy load images below fold
        - Use WebP format with fallbacks
        - Implement responsive images (srcset)
        - Minimize feature count for faster load
        - Consider skeleton loaders during image load

    Accessibility:
        - Semantic HTML (section, article tags)
        - Descriptive image alt text (required)
        - Keyboard-accessible CTAs
        - Sufficient color contrast (4.5:1 minimum)
        - Focus indicators for interactive elements
        - Screen reader-friendly heading hierarchy

    Common Use Cases:
        - SaaS product landing pages
        - Feature comparison pages
        - Service descriptions
        - Platform capabilities showcase
        - "Why choose us" sections

    Best Practices:
        - Keep feature count to 3-6 for optimal engagement
        - Alternate layouts (alternate_layout: true)
        - Use real product screenshots, not stock photos
        - Write benefit-focused copy, not feature lists
        - Include CTAs on high-intent features
        - Test on actual mobile devices
        - Ensure fast image loading

    Common Mistakes to Avoid:
        - Too many features (causes scroll fatigue)
        - Generic stock photos (reduces credibility)
        - Feature-focused titles instead of benefits
        - Inconsistent image styles or sizes
        - Missing alt text on images
        - No mobile optimization

    Notes:
        - alternate_layout defaults to True (recommended)
        - Features array typically contains 3-6 items
        - Each feature should have unique, descriptive image
        - Consider video embeds for complex features
        - Test scroll depth analytics to optimize count
    """

    title: str | None = None
    subtitle: str | None = None
    features: list[FeatureShowcaseItemModel] = Field(default_factory=list)
    alternate_layout: bool = True
