"""Interactive Content Section Models.

This module provides Pydantic models for interactive UI components that enable
rich user experiences without requiring custom JavaScript development.

Interactive sections include:
    - Timelines: Chronological event displays with visual progression
    - Accordions: Collapsible content panels for FAQs and step-by-step guides
    - Tabs: Tabbed content organization with content and navigation modes

Module Structure:
    Timeline Models:
        - TimelineItemModel: Individual timeline event with date and metadata
        - TimelineSectionContentModel: Vertical timeline with multiple events

    Accordion Models:
        - AccordionItemModel: Collapsible content panel
        - AccordionSectionContentModel: Multi-panel accordion with toggle options

    Tab Models:
        - TabItemModel: Individual tab with content or navigation link
        - TabsSectionContentModel: Tabbed interface with content/navigation modes

Interactive Features:
    - Client-side interactivity with progressive enhancement
    - Keyboard navigation support (arrow keys, tab, enter)
    - ARIA attributes for screen reader accessibility
    - Smooth animations and transitions
    - Mobile-friendly touch interactions
    - No JavaScript frameworks required (vanilla JS)

Schema.org Integration:
    - ItemList: For structured timeline and accordion content
    - FAQPage: For FAQ-style accordions
    - HowTo: For step-by-step accordions
    - BreadcrumbList: For navigation tabs

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[TimelineItemModel], list[AccordionItemModel]
    - Comprehensive docstrings with Examples sections
    - Type-safe field definitions

Example:
    Company timeline::

        >>> timeline = TimelineSectionContentModel(
        ...     title="Our Journey",
        ...     subtitle="Key milestones in our history",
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

    Product feature tabs::

        >>> tabs = TabsSectionContentModel(
        ...     title="Product Features",
        ...     items=[
        ...         TabItemModel(
        ...             label="Overview",
        ...             content="General information...",
        ...             icon="info"
        ...         )
        ...     ],
        ...     mode="content"
        ... )

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-006-tab-navigation-mode.md
    - templates_astro/src/components/sections/Timeline.astro
    - templates_astro/src/components/sections/Accordion.astro
    - templates_astro/src/components/sections/Tabs.astro
"""

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# TIMELINE MODELS
# =============================================================================


class TimelineItemModel(BaseModel):
    """Individual event in a chronological timeline.

    Represents a single point in time with associated content, typically used
    for company history, project milestones, product roadmaps, or historical
    narratives.

    Timeline events are displayed vertically with visual connectors between
    items, creating a clear chronological flow.

    Visual Elements:
        - Date marker (positioned on timeline line)
        - Optional icon or image
        - Title and description
        - Visual connector to next event

    Schema.org Mapping:
        Maps to Schema.org Event (as part of ItemList) with:
            - title → Event.name
            - date → Event.startDate
            - description → Event.description
            - image_src → Event.image

    Attributes:
        title (str): Event title (required).
            Should be concise and descriptive.
            Examples: "Company Founded", "Version 2.0 Released", "Reached 1M Users"
        date (str | None): Event date or time period.
            Flexible format: YYYY-MM-DD, YYYY-MM, YYYY, or "Q1 2024"
            Used for chronological sorting and display.
            Examples: "2020-01-15", "2021-03", "2022", "Q2 2024"
        description (str | None): Event description or details.
            Can include markdown formatting for rich text.
            Examples: "Started with a vision to revolutionize static sites"
        icon (str | None): Icon identifier for the event marker.
            Icon library depends on project configuration.
            Examples: "rocket", "star", "check", "flag", "trophy"
        image_src (str | None): Path to event image.
            Optional visual representation of the event.
            Example: "/images/timeline/founding.jpg"
        image_alt (str | None): Alt text for event image.
            Required if image_src is provided.
            Example: "Team photo at company founding"
        tags (list[str]): Tags for categorizing or filtering events.
            Can be used for client-side filtering or styling.
            Examples: ["milestone", "founding"], ["product", "launch"]
            Default: []

    Example:
        Basic timeline event::

            >>> event = TimelineItemModel(
            ...     title="Company Founded",
            ...     date="2020-01-15"
            ... )

        Timeline event with icon and description::

            >>> event = TimelineItemModel(
            ...     title="Company Founded",
            ...     date="2020-01-15",
            ...     description="Started with a vision to revolutionize static site generation",
            ...     icon="rocket",
            ...     tags=["milestone", "founding"]
            ... )

        Timeline event with image::

            >>> event = TimelineItemModel(
            ...     title="First Office Opening",
            ...     date="2021-06",
            ...     description="Opened our first dedicated office space in Seattle",
            ...     icon="building",
            ...     image_src="/images/timeline/office-opening.jpg",
            ...     image_alt="Team celebrating in new office",
            ...     tags=["milestone", "growth"]
            ... )

        Product roadmap event::

            >>> event = TimelineItemModel(
            ...     title="Version 3.0 Launch",
            ...     date="Q3 2024",
            ...     description="Major release with AI-powered features and performance improvements",
            ...     icon="star",
            ...     tags=["product", "release"]
            ... )

        Historical event (flexible date format)::

            >>> event = TimelineItemModel(
            ...     title="Reached 10,000 Users",
            ...     date="March 2022",
            ...     description="Celebrated our 10,000th registered user",
            ...     icon="trophy",
            ...     tags=["milestone", "growth"]
            ... )

    Note:
        Timeline items are typically sorted by date in the component.
        Use consistent date formats within a timeline for proper sorting.
    """

    title: str
    date: str | None = None
    description: str | None = None
    icon: str | None = None
    image_src: str | None = None
    image_alt: str | None = None
    tags: list[str] = Field(default_factory=list, description="Tags for this timeline event")


class TimelineSectionContentModel(BaseSectionContent):
    """Vertical timeline section for chronological event displays.

    Displays events in a vertical timeline layout with visual connectors,
    creating a clear narrative of chronological progression. Perfect for
    company history, project milestones, roadmaps, or any time-based narrative.

    Visual Layout:
        - Vertical line connecting all events
        - Date markers positioned on the line
        - Alternating left/right content (desktop) or single column (mobile)
        - Icons or images at each event marker
        - Smooth scroll animations as events enter viewport

    Use Cases:
        - Company history and milestones
        - Product development roadmap
        - Project timeline and phases
        - Historical narratives
        - Event sequences and processes
        - Career progression or biography

    Schema.org Mapping:
        Maps to Schema.org ItemList with Event items:
            - @type: "ItemList"
            - itemListElement → array of Event objects with position
            - Each event includes startDate, name, description

    Component Variants:
        The Astro component supports multiple layouts:
            - vertical: Standard vertical timeline (default)
            - centered: Center line with alternating sides
            - left: All content on right side of line
            - compact: Minimal spacing for dense timelines

    Attributes:
        title (str | None): Section title.
            Describes the timeline's theme.
            Examples: "Our Journey", "Product Roadmap", "Company History"
        subtitle (str | None): Section subtitle or description.
            Provides context about the timeline.
            Examples: "Key milestones in our history" or "From startup to industry leader"
        items (list[TimelineItemModel]): List of timeline events.
            Events should be ordered chronologically (earliest to latest).
            The component may auto-sort by date if dates are provided.
            Default: []

    Example:
        Company history timeline::

            >>> timeline = TimelineSectionContentModel(
            ...     title="Our Journey",
            ...     subtitle="Key milestones in our history",
            ...     items=[
            ...         TimelineItemModel(
            ...             title="Company Founded",
            ...             date="2020-01",
            ...             description="Started in a garage with big dreams",
            ...             icon="rocket"
            ...         ),
            ...         TimelineItemModel(
            ...             title="First Product Launch",
            ...             date="2021-06",
            ...             description="Released our flagship product",
            ...             icon="star"
            ...         ),
            ...         TimelineItemModel(
            ...             title="Series A Funding",
            ...             date="2022-03",
            ...             description="Raised $5M to accelerate growth",
            ...             icon="trending-up"
            ...         ),
            ...         TimelineItemModel(
            ...             title="Reached 10,000 Users",
            ...             date="2023-01",
            ...             description="Celebrated our 10,000th user",
            ...             icon="users"
            ...         )
            ...     ]
            ... )

        Product roadmap::

            >>> roadmap = TimelineSectionContentModel(
            ...     title="Product Roadmap",
            ...     subtitle="What's coming next",
            ...     items=[
            ...         TimelineItemModel(
            ...             title="Version 2.5",
            ...             date="Q1 2024",
            ...             description="Performance improvements and bug fixes",
            ...             icon="check"
            ...         ),
            ...         TimelineItemModel(
            ...             title="Version 3.0",
            ...             date="Q3 2024",
            ...             description="Major release with AI features",
            ...             icon="star"
            ...         ),
            ...         TimelineItemModel(
            ...             title="Mobile App Launch",
            ...             date="Q4 2024",
            ...             description="Native iOS and Android apps",
            ...             icon="smartphone"
            ...         )
            ...     ]
            ... )

        Project timeline with images::

            >>> project = TimelineSectionContentModel(
            ...     title="Project Timeline",
            ...     subtitle="Website redesign phases",
            ...     items=[
            ...         TimelineItemModel(
            ...             title="Discovery & Research",
            ...             date="Week 1-2",
            ...             description="User research and competitive analysis",
            ...             icon="search",
            ...             image_src="/images/project/discovery.jpg",
            ...             image_alt="Research phase whiteboard"
            ...         ),
            ...         TimelineItemModel(
            ...             title="Design Phase",
            ...             date="Week 3-5",
            ...             description="Wireframes, mockups, and prototypes",
            ...             icon="palette",
            ...             image_src="/images/project/design.jpg",
            ...             image_alt="Design mockups"
            ...         ),
            ...         TimelineItemModel(
            ...             title="Development",
            ...             date="Week 6-10",
            ...             description="Frontend and backend implementation",
            ...             icon="code"
            ...         )
            ...     ]
            ... )

    Accessibility:
        - Semantic HTML with proper heading hierarchy
        - ARIA labels for timeline structure
        - Keyboard navigation support
        - Screen reader announcements for dates

    See Also:
        - templates_astro/src/components/sections/Timeline.astro
        - PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md (Timeline styling)
    """

    title: str | None = None
    subtitle: str | None = None
    items: list[TimelineItemModel] = Field(default_factory=list)


# =============================================================================
# ACCORDION MODELS
# =============================================================================


class AccordionItemModel(BaseModel):
    """Individual collapsible panel in an accordion component.

    Represents a single expandable/collapsible content panel, typically used
    for FAQs, documentation, step-by-step guides, or any content that benefits
    from progressive disclosure.

    Interaction Behavior:
        - Click header to toggle open/closed state
        - Smooth animation when expanding/collapsing
        - Only one panel open at a time (if allow_multiple=False in parent)
        - Keyboard navigation: Tab to focus, Enter/Space to toggle
        - ARIA attributes for screen reader support

    Content Formatting:
        The `content` field supports markdown formatting:
            - **bold**, *italic*
            - Links: [text](url)
            - Lists: - item or 1. item
            - Code: `inline` or ```block```
            - Paragraphs separated by blank lines

    Schema.org Mapping (FAQ context):
        Maps to Schema.org Question (within FAQPage) with:
            - title → Question.name
            - content → Question.acceptedAnswer.text
            - is_open → suggested answer visibility

    Attributes:
        title (str): Panel header text (required).
            Displayed in the clickable header bar.
            Should be phrased as a question for FAQs.
            Examples: "How do I get started?", "Step 1: Installation"
        content (str): Panel body content (required).
            Can include markdown or HTML formatting.
            Displayed when panel is expanded.
            Example: "First, install dependencies with `npm install`..."
        is_open (bool): Whether panel is initially expanded.
            If True, panel starts in open state on page load.
            Useful for highlighting the first or most important item.
            Default: False
        tags (list[str]): Tags for categorizing or filtering panels.
            Can be used for filtering or conditional display.
            Examples: ["getting-started", "beginner"], ["advanced", "configuration"]
            Default: []

    Example:
        Basic FAQ item::

            >>> item = AccordionItemModel(
            ...     title="How do I get started?",
            ...     content="First, install the dependencies with `npm install`, then run `npm run dev`."
            ... )

        FAQ item with initial open state::

            >>> item = AccordionItemModel(
            ...     title="What is ASTROFORGE?",
            ...     content="ASTROFORGE is a static site generation framework that combines Python configuration with Astro templates.",
            ...     is_open=True
            ... )

        Step-by-step guide item with markdown::

            >>> item = AccordionItemModel(
            ...     title="Step 1: Installation",
            ...     content='''## Installing ASTROFORGE
            ...
            ...     1. Clone the repository
            ...     2. Run `poetry install`
            ...     3. Configure your site in `config/`
            ...
            ...     **Note:** Requires Python 3.14+
            ...     ''',
            ...     tags=["setup", "beginner"]
            ... )

        Technical FAQ with code example::

            >>> item = AccordionItemModel(
            ...     title="How do I add a new section type?",
            ...     content='''Create a new Pydantic model in `src_py/config_models/sections/`:
            ...
            ...     ```python
            ...     class MyCustomSectionContentModel(BaseSectionContent):
            ...         title: str
            ...         items: list[str] = Field(default_factory=list)
            ...     ```
            ...
            ...     Then register it in the section registry.
            ...     ''',
            ...     tags=["advanced", "development"]
            ... )

        Privacy policy item::

            >>> item = AccordionItemModel(
            ...     title="What data do we collect?",
            ...     content="We collect the following information:\\n"
            ...             "- Email address (required for account creation)\\n"
            ...             "- Usage analytics (anonymized)\\n"
            ...             "- Browser and device information\\n\\n"
            ...             "We **never** sell your data to third parties.",
            ...     is_open=True
            ... )

    Note:
        When used in an AccordionSectionContentModel with allow_multiple=False,
        only one panel can be open at a time (opening one closes others).
    """

    title: str
    content: str
    is_open: bool = False
    tags: list[str] = Field(default_factory=list, description="Tags for this accordion item")


class AccordionSectionContentModel(BaseSectionContent):
    """Accordion section with multiple expandable/collapsible panels.

    Displays a vertical stack of collapsible panels, perfect for organizing
    large amounts of content in a compact, scannable format. Commonly used
    for FAQs, documentation, step-by-step guides, and policy pages.

    Interaction Modes:
        - allow_multiple=False: Only one panel open at a time (traditional accordion)
        - allow_multiple=True: Multiple panels can be open simultaneously

    Use Cases:
        - FAQs (Frequently Asked Questions)
        - Step-by-step tutorials or guides
        - Terms of service / Privacy policy sections
        - Product specifications organized by category
        - Documentation with multiple topics
        - Troubleshooting guides

    Schema.org Mapping:
        For FAQ context, maps to Schema.org FAQPage with:
            - @type: "FAQPage"
            - mainEntity → array of Question objects
            - Each question includes acceptedAnswer with text

        For HowTo context, maps to Schema.org HowTo with:
            - @type: "HowTo"
            - step → array of HowToStep objects

    Component Features:
        - Smooth expand/collapse animations
        - Keyboard navigation (Tab, Enter, Space, Arrow keys)
        - ARIA attributes for accessibility
        - Persistent state (optional - remembers open panels)
        - Deep linking to specific panels via URL hash
        - Search/filter functionality (optional)

    Accessibility:
        - ARIA expanded/collapsed states
        - Keyboard navigation support
        - Focus management
        - Screen reader announcements

    Attributes:
        title (str | None): Section title.
            Describes the accordion's purpose.
            Examples: "Frequently Asked Questions", "How It Works", "Installation Guide"
        subtitle (str | None): Section subtitle or description.
            Provides additional context.
            Examples: "Find answers to common questions" or "Everything you need to know"
        items (list[AccordionItemModel]): List of accordion panels.
            Order determines display sequence.
            Default: []
        allow_multiple (bool): Allow multiple panels open simultaneously.
            If False, opening one panel closes others (traditional accordion behavior).
            If True, users can expand multiple panels at once (independent toggles).
            Default: False

    Example:
        Basic FAQ accordion::

            >>> faq = AccordionSectionContentModel(
            ...     title="Frequently Asked Questions",
            ...     items=[
            ...         AccordionItemModel(
            ...             title="How do I get started?",
            ...             content="First, install the dependencies...",
            ...             is_open=True
            ...         ),
            ...         AccordionItemModel(
            ...             title="What are the system requirements?",
            ...             content="Python 3.14+ and Node.js 18+"
            ...         )
            ...     ],
            ...     allow_multiple=False
            ... )

        Step-by-step guide::

            >>> guide = AccordionSectionContentModel(
            ...     title="Installation Guide",
            ...     subtitle="Follow these steps to set up ASTROFORGE",
            ...     items=[
            ...         AccordionItemModel(
            ...             title="Step 1: Prerequisites",
            ...             content="Ensure you have Python 3.14+ installed...",
            ...             is_open=True
            ...         ),
            ...         AccordionItemModel(
            ...             title="Step 2: Install Dependencies",
            ...             content="Run `poetry install` to install..."
            ...         ),
            ...         AccordionItemModel(
            ...             title="Step 3: Configuration",
            ...             content="Create your site config in `config/`..."
            ...         )
            ...     ],
            ...     allow_multiple=True
            ... )

        Product specifications::

            >>> specs = AccordionSectionContentModel(
            ...     title="Technical Specifications",
            ...     items=[
            ...         AccordionItemModel(
            ...             title="Performance",
            ...             content="- Build time: <1s for 100 pages\n- Bundle size: <50KB"
            ...         ),
            ...         AccordionItemModel(
            ...             title="Browser Support",
            ...             content="- Chrome 90+\n- Firefox 88+\n- Safari 14+"
            ...         ),
            ...         AccordionItemModel(
            ...             title="Hosting Requirements",
            ...             content="Any static hosting provider (Netlify, Vercel, etc.)"
            ...         )
            ...     ],
            ...     allow_multiple=True
            ... )

        Privacy policy sections::

            >>> privacy = AccordionSectionContentModel(
            ...     title="Privacy Policy",
            ...     subtitle="How we handle your data",
            ...     items=[
            ...         AccordionItemModel(
            ...             title="1. Information We Collect",
            ...             content="We collect the following types of information...",
            ...             is_open=True
            ...         ),
            ...         AccordionItemModel(
            ...             title="2. How We Use Your Information",
            ...             content="Your information is used to..."
            ...         ),
            ...         AccordionItemModel(
            ...             title="3. Data Sharing and Disclosure",
            ...             content="We do not sell your personal information..."
            ...         )
            ...     ],
            ...     allow_multiple=True
            ... )

        Troubleshooting guide::

            >>> troubleshooting = AccordionSectionContentModel(
            ...     title="Troubleshooting",
            ...     subtitle="Common issues and solutions",
            ...     items=[
            ...         AccordionItemModel(
            ...             title="Build fails with import error",
            ...             content="Run `poetry install` to ensure all dependencies...",
            ...             tags=["build", "error"]
            ...         ),
            ...         AccordionItemModel(
            ...             title="Styles not applying",
            ...             content="Check that master.css is properly linked...",
            ...             tags=["styles", "css"]
            ...         )
            ...     ],
            ...     allow_multiple=False
            ... )

    SEO Benefits:
        - All content in HTML (no JavaScript-only content)
        - Proper heading hierarchy for crawlers
        - FAQPage schema for rich results in Google
        - Improved content organization and scannability

    See Also:
        - templates_astro/src/components/sections/Accordion.astro
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-006-tab-navigation-mode.md
        - PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md (Interactive components)
    """

    title: str | None = None
    subtitle: str | None = None
    items: list[AccordionItemModel] = Field(default_factory=list)
    allow_multiple: bool = False


# =============================================================================
# TABS MODELS
# =============================================================================


class TabItemModel(BaseModel):
    """Individual tab in a tabbed interface.

    Represents a single tab with either content (for in-page display) or a URL
    (for navigation between pages). Supports multiple presentation variants
    including text-only, icon tabs, and rich showcase tabs with images and CTAs.

    Tab Modes (ADR-006):
        1. Content Mode (default): Tab displays content panel on same page
           - Clicking switches visible content panel
           - All content pre-rendered in HTML
           - JavaScript handles show/hide logic

        2. Navigation Mode: Tab is a link to another page
           - Clicking navigates to different URL
           - No JavaScript required
           - SEO-friendly static routes
           - One tab marked as active (current page)

    Visual Variants:
        - default: Simple text labels with underline indicator
        - pills: Rounded pill-shaped buttons
        - underline: Minimal style with bottom border (enterprise)
        - vertical: Vertical tab bar on left/right
        - showcase: 50/50 split with image and content

    Schema.org Mapping:
        Content mode tabs don't map to Schema.org (UI component).
        Navigation mode tabs map to BreadcrumbList or SiteNavigationElement.

    Attributes:
        label (str): Tab label text (required).
            Displayed on the tab button.
            Should be concise (1-3 words).
            Examples: "Overview", "Features", "Pricing", "Web Development"
        content (str | None): Tab panel content for content mode.
            Required when mode="content". Can include markdown/HTML.
            Displayed when tab is active.
            Example: "## Key Features\n- Fast performance\n- Easy to use"
        url (str | None): Navigation URL for navigation mode.
            Required when mode="navigation". Link target when tab is clicked.
            Should be absolute path with language prefix.
            Examples: "/en/services/web-development", "/about/team"
        is_active (bool | None): Whether this tab is currently active.
            Used in navigation mode to highlight current page.
            Only one tab should have is_active=True.
            Default: False
        icon (str | None): Icon identifier for the tab label.
            Icon appears before label text.
            Examples: "star", "code", "chart", "settings"
        image_src (str | None): Image for showcase variant.
            Displayed alongside content in 50/50 layout.
            Recommended: 800x600px or larger.
            Example: "/images/features/analytics.jpg"
        image_alt (str | None): Alt text for showcase image.
            Required if image_src is provided.
            Example: "Analytics dashboard showing key metrics"
        cta_text (str | None): Call-to-action button text.
            Displayed in showcase variant below content.
            Examples: "Learn More", "Get Started", "Contact Sales"
        cta_url (str | None): Call-to-action button URL.
            Required if cta_text is provided.
            Examples: "/contact", "/signup", "/demo"

    Example:
        Basic content tab::

            >>> tab = TabItemModel(
            ...     label="Features",
            ...     content="## Key Features\n- Fast\n- Reliable\n- Secure"
            ... )

        Content tab with icon::

            >>> tab = TabItemModel(
            ...     label="Overview",
            ...     content="General information about our product...",
            ...     icon="info"
            ... )

        Navigation tab (ADR-006)::

            >>> tab = TabItemModel(
            ...     label="Web Development",
            ...     url="/services/web-development",
            ...     is_active=True
            ... )

        Showcase tab with image and CTA::

            >>> tab = TabItemModel(
            ...     label="Enterprise",
            ...     content="Advanced features for large teams and organizations",
            ...     image_src="/images/enterprise-dashboard.jpg",
            ...     image_alt="Enterprise dashboard interface",
            ...     cta_text="Contact Sales",
            ...     cta_url="/contact"
            ... )

        Service navigation tab with icon::

            >>> tab = TabItemModel(
            ...     label="SEO Services",
            ...     url="/services/seo",
            ...     icon="search",
            ...     is_active=False
            ... )

        Product feature tab::

            >>> tab = TabItemModel(
            ...     label="Analytics",
            ...     content="Track your performance with detailed analytics:\\n"
            ...             "- Real-time visitor tracking\\n"
            ...             "- Conversion funnel analysis\\n"
            ...             "- Custom dashboards",
            ...     icon="chart",
            ...     image_src="/images/features/analytics.jpg",
            ...     image_alt="Analytics dashboard"
            ... )

        Pricing tier showcase tab::

            >>> tab = TabItemModel(
            ...     label="Professional Plan",
            ...     content="Perfect for growing businesses with advanced needs",
            ...     image_src="/images/pricing/pro-features.jpg",
            ...     image_alt="Professional plan features",
            ...     cta_text="Start Free Trial",
            ...     cta_url="/signup?plan=pro"
            ... )

    Validation:
        - Content mode requires `content` field
        - Navigation mode requires `url` field
        - If `image_src` provided, `image_alt` should be provided
        - If `cta_text` provided, `cta_url` must be provided

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-006-tab-navigation-mode.md
        - TabsSectionContentModel (parent container)
    """

    label: str
    content: str | None = None

    url: str | None = Field(
        default=None, description="URL for navigation mode - renders as link instead of JS tab"
    )

    is_active: bool | None = Field(
        default=False, description="Whether this tab is currently active (for navigation mode)"
    )

    icon: str | None = None

    image_src: str | None = Field(default=None, description="Image source for showcase variant")

    image_alt: str | None = Field(default=None, description="Alt text for image")

    cta_text: str | None = Field(default=None, description="Call-to-action button text")

    cta_url: str | None = Field(default=None, description="Call-to-action button URL")


class TabsSectionContentModel(BaseSectionContent):
    """Tabbed interface section for organizing content into switchable panels.

    Provides a tabbed interface with two distinct operational modes: content mode
    (JavaScript-based tab switching) and navigation mode (static route links).
    Supports multiple visual variants from simple text tabs to rich showcase layouts.

    Tab Modes (ADR-006):
        1. **Content Mode** (mode="content", default):
           - All tab content pre-rendered in single HTML page
           - JavaScript switches visible content panel
           - SEO-friendly (all content crawlable)
           - No page reload when switching tabs
           - First tab active by default

        2. **Navigation Mode** (mode="navigation"):
           - Each tab links to a separate static page
           - No JavaScript required
           - Each page has same tab bar with current page highlighted
           - Better for truly distinct pages (services, products)
           - One tab marked as is_active=True (current page)

    Visual Variants:
        - **default**: Standard horizontal tabs with bottom border
        - **pills**: Rounded pill-shaped tab buttons
        - **underline**: Minimal style with active tab underline (enterprise)
        - **vertical**: Vertical tab bar (use tab_position="left" or "right")
        - **showcase**: 50/50 image/content layout (product features)

    Use Cases:
        Content Mode:
            - Product feature comparisons
            - Code examples in multiple languages
            - FAQ categories
            - Pricing plan details
            - Multi-step forms or wizards

        Navigation Mode:
            - Service category navigation
            - Product line navigation
            - Documentation sections
            - Team departments
            - Location-based content

    Schema.org Mapping:
        - Content mode: No specific schema (UI component)
        - Navigation mode: Can map to SiteNavigationElement

    Component Features:
        - Responsive design (stacks on mobile)
        - Keyboard navigation (arrow keys, tab, enter)
        - ARIA attributes for accessibility
        - Deep linking via URL hash (content mode)
        - Smooth transitions between tabs
        - Touch-friendly on mobile

    Accessibility:
        - ARIA tabs/tablist/tabpanel roles
        - Keyboard navigation (Left/Right arrows, Home/End)
        - Focus management
        - Screen reader announcements

    Attributes:
        title (str | None): Section title above tabs.
            Examples: "Product Features", "Our Services", "Code Examples"
        subtitle (str | None): Section subtitle or description.
            Provides context about the tabbed content.
            Example: "Explore our comprehensive feature set"
        items (list[TabItemModel]): List of tab items.
            First tab is active by default (content mode) or one marked is_active=True (navigation mode).
            Order determines display sequence.
            Default: []
        mode (str | None): Tab behavior mode.
            Values: "content" (JS-based switching) or "navigation" (static links)
            Default: "content"
        tab_position (str | None): Position of tab bar.
            Values: "top" (default), "left", "right"
            "bottom" not recommended (poor UX)
            Default: "top"

    Example:
        Standard content tabs::

            >>> tabs = TabsSectionContentModel(
            ...     title="Product Features",
            ...     items=[
            ...         TabItemModel(label="Overview", content="General information..."),
            ...         TabItemModel(label="Technical", content="Technical specifications...")
            ...     ],
            ...     mode="content",
            ...     variant="default"
            ... )

        Navigation tabs (ADR-006)::

            >>> tabs = TabsSectionContentModel(
            ...     title="Our Services",
            ...     subtitle="Professional web solutions",
            ...     items=[
            ...         TabItemModel(label="Web Development", url="/services/web-dev", is_active=True),
            ...         TabItemModel(label="SEO Services", url="/services/seo"),
            ...         TabItemModel(label="Content Marketing", url="/services/content")
            ...     ],
            ...     mode="navigation",
            ...     variant="underline"
            ... )

        Code example tabs::

            >>> tabs = TabsSectionContentModel(
            ...     title="API Examples",
            ...     subtitle="Choose your language",
            ...     items=[
            ...         TabItemModel(
            ...             label="Python",
            ...             content="```python\nimport requests\nresponse = requests.get('...')\n```",
            ...             icon="code"
            ...         ),
            ...         TabItemModel(
            ...             label="JavaScript",
            ...             content="```javascript\nfetch('...').then(r => r.json())\n```",
            ...             icon="code"
            ...         )
            ...     ],
            ...     mode="content"
            ... )

        Product showcase tabs::

            >>> tabs = TabsSectionContentModel(
            ...     title="Plans & Pricing",
            ...     variant="showcase",
            ...     items=[
            ...         TabItemModel(
            ...             label="Starter",
            ...             content="Perfect for individuals and small projects",
            ...             image_src="/images/pricing/starter.jpg",
            ...             image_alt="Starter plan features",
            ...             cta_text="Start Free Trial",
            ...             cta_url="/signup?plan=starter"
            ...         ),
            ...         TabItemModel(
            ...             label="Professional",
            ...             content="For growing businesses with advanced needs",
            ...             image_src="/images/pricing/pro.jpg",
            ...             image_alt="Professional plan features",
            ...             cta_text="Get Started",
            ...             cta_url="/signup?plan=pro"
            ...         )
            ...     ],
            ...     mode="content"
            ... )

        Vertical navigation tabs::

            >>> tabs = TabsSectionContentModel(
            ...     title="Documentation",
            ...     items=[
            ...         TabItemModel(label="Getting Started", url="/docs/getting-started", is_active=True),
            ...         TabItemModel(label="Configuration", url="/docs/configuration"),
            ...         TabItemModel(label="Deployment", url="/docs/deployment")
            ...     ],
            ...     mode="navigation",
            ...     tab_position="left"
            ... )

        FAQ category tabs::

            >>> tabs = TabsSectionContentModel(
            ...     title="Frequently Asked Questions",
            ...     items=[
            ...         TabItemModel(
            ...             label="General",
            ...             content="### What is ASTROFORGE?\nASTROFORGE is..."
            ...         ),
            ...         TabItemModel(
            ...             label="Technical",
            ...             content="### System Requirements\nPython 3.14+..."
            ...         ),
            ...         TabItemModel(
            ...             label="Billing",
            ...             content="### Pricing & Plans\nWe offer flexible..."
            ...         )
            ...     ],
            ...     mode="content",
            ...     variant="pills"
            ... )

    SEO Considerations:
        - Content mode: All tab content in HTML (crawlable)
        - Navigation mode: Each page is separate (better for distinct topics)
        - Use semantic HTML (section, article)
        - Proper heading hierarchy within tabs

    Performance:
        - Content mode: Single page load, instant tab switching
        - Navigation mode: Multiple page loads, browser caching
        - Lazy load images in showcase variant
        - Minimize JavaScript for core functionality

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-006-tab-navigation-mode.md
        - templates_astro/src/components/sections/Tabs.astro
        - TabItemModel (individual tab configuration)
    """

    title: str | None = None
    subtitle: str | None = None
    items: list[TabItemModel] = Field(default_factory=list)

    mode: str | None = Field(
        default="content",
        description="Tab mode: 'content' (JS tabs) or 'navigation' (static route links)",
    )

    tab_position: str | None = Field(
        default="top", description="Tab position: 'top', 'left', 'right'"
    )
