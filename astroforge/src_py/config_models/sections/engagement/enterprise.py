"""Enterprise Engagement Section Models.

This module provides Pydantic models for B2B and enterprise-focused engagement
sections. These sections build credibility through industry expertise, certifications,
and professional tool showcases specifically designed for technical audiences.

The enterprise engagement sections support:
    - Industry vertical categorization (healthcare, finance, etc.)
    - Trust signals (certifications, compliance badges, awards)
    - Developer tool showcases (IDEs, plugins, frameworks)
    - Enterprise credibility building
    - B2B conversion optimization

Enterprise sections differ from consumer sections by:
    - Emphasizing compliance and security
    - Showcasing technical capabilities
    - Building institutional trust
    - Addressing procurement concerns
    - Supporting longer sales cycles

Python Features:
    - Modern type hints: str | None, list[T], dict[K,V] (Python 3.12+)
    - Comprehensive docstrings with B2B conversion focus
    - Pydantic Field validation for enterprise requirements
    - F-string formatting in error messages

Example YAML Configuration:
    ```yaml
    # Industry verticals
    - type: industry_grid
      title: "Industries We Serve"
      columns: 3
      industries:
        - name: "Healthcare"
          icon: "heart-pulse"
          description: "HIPAA-compliant solutions"
          url: "/industries/healthcare"

    # Trust badges
    - type: trust_badges
      title: "Security & Compliance"
      badges:
        - name: "SOC 2 Type II"
          image_src: "/badges/soc2.png"
          url: "/security/soc2"

    # Developer tools
    - type: tool_showcase
      title: "Development Tools"
      columns: 3
      show_platforms: true
      tools:
        - name: "VS Code Extension"
          description: "IntelliSense and debugging"
          platforms: ["Windows", "macOS", "Linux"]
    ```

SEO and Schema.org:
    IndustryGridSectionContentModel → ItemList
        - Organizes service offerings by vertical
        - Supports local SEO with industry+location keywords

    TrustBadgesSectionContentModel → No direct Schema.org
        - Builds E-A-T signals through certifications
        - Supports conversion through trust building

    ToolShowcaseSectionContentModel → SoftwareApplication collection
        - Rich snippets for developer tools
        - App marketplace visibility

B2B Conversion Factors:
    - Compliance certifications reduce procurement friction
    - Industry-specific messaging increases relevance
    - Technical tool showcases demonstrate capability
    - Trust badges address security concerns
    - Platform compatibility signals professionalism

Enterprise Sales Cycle:
    These sections support different buying stages:
        1. Awareness: Industry grid shows relevance
        2. Consideration: Tool showcase demonstrates capabilities
        3. Decision: Trust badges reduce risk perception
        4. Purchase: Compliance badges enable procurement

Astro Components:
    Rendered by:
        - templates_astro/src/components/sections/IndustryGrid.astro
        - templates_astro/src/components/sections/TrustBadges.astro
        - templates_astro/src/components/sections/ToolShowcase.astro
    Features:
        - Responsive grid layouts
        - Hover effects for interactivity
        - Modal popups for badge details
        - Filter controls for tool showcase

Sections Included:
    IndustryGridSectionContentModel: Industry/vertical categorization
    TrustBadgesSectionContentModel: Certifications and compliance badges
    ToolShowcaseSectionContentModel: Development tools and plugins

See Also:
    - engagement.showcase: Logo clouds and client showcases
    - sections.core.testimonials: Client testimonials and case studies
    - schema_rich.content_jobs: Job postings for recruitment
"""

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# INDUSTRY GRID MODELS (Enterprise vertical showcase)
# =============================================================================


class IndustryItemModel(BaseModel):
    """Individual industry vertical or market segment.

    Represents a single industry category that your product/service targets.
    Used in B2B contexts to demonstrate domain expertise and vertical-specific
    capabilities.

    Args:
        name: Industry/vertical name. Required. Examples: "Healthcare", "Financial
            Services", "Manufacturing", "Education", "Retail"
        description: Brief explanation of industry-specific value proposition or
            compliance capabilities. Examples: "HIPAA-compliant healthcare solutions",
            "PCI-DSS certified payment processing"
        icon: Icon identifier for visual representation. Examples: "heart-pulse"
            (healthcare), "building" (finance), "graduation-cap" (education)
        image_src: Hero image representing the industry. Optional. Use professional
            photography relevant to the vertical.
        image_alt: Descriptive alt text for image accessibility.
        url: Link to dedicated industry landing page with detailed solutions.

    Example:
        ```yaml
        - name: "Healthcare"
          description: "HIPAA-compliant medical record management"
          icon: "heart-pulse"
          image_src: "/images/healthcare-hero.jpg"
          image_alt: "Healthcare professionals using digital system"
          url: "/industries/healthcare"
        ```

    Notes:
        - name is required
        - description should focus on compliance or unique value
        - url recommended for SEO and deeper engagement
    """

    name: str
    description: str | None = None
    icon: str | None = None
    image_src: str | None = None
    image_alt: str | None = None
    url: str | None = None


class IndustryGridSectionContentModel(BaseSectionContent):
    """Industry vertical showcase grid section.

    Displays industry categories or market verticals that your business serves,
    organized in a responsive grid layout. Critical for B2B websites to demonstrate
    domain expertise and attract vertical-specific prospects.

    Industry grids build credibility by:
        - Demonstrating broad market coverage
        - Showing vertical-specific expertise
        - Addressing compliance concerns upfront
        - Enabling industry-specific user journeys
        - Supporting ABM (account-based marketing) strategies

    Args:
        title: Section headline. Examples: "Industries We Serve", "Vertical Expertise",
            "Trusted Across Industries", "Solutions By Sector"
        subtitle: Supporting text. Examples: "Compliance-ready solutions for regulated
            industries", "Deep expertise across 12+ verticals"
        industries: List of IndustryItemModel objects. Typically 3-12 industries.
        columns: Grid columns (default 4). Responsive breakpoints adjust automatically.

    Example:
        ```yaml
        type: industry_grid
        title: "Industries We Serve"
        subtitle: "Compliance-ready solutions for regulated sectors"
        columns: 3
        industries:
          - name: "Healthcare"
            description: "HIPAA-compliant medical solutions"
            icon: "heart-pulse"
            url: "/industries/healthcare"
          - name: "Financial Services"
            description: "SOC 2 certified banking platforms"
            icon: "building-columns"
            url: "/industries/finance"
          - name: "Education"
            description: "FERPA-compliant student systems"
            icon: "graduation-cap"
            url: "/industries/education"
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
                  "name": "Healthcare",
                  "url": "https://example.com/industries/healthcare"
                }
              ]
            }
            ```

    SEO Benefits:
        - Supports vertical-specific keyword targeting
        - Creates internal link structure by industry
        - Enables industry+location SEO strategies
        - Improves topical authority signals

    B2B Conversion Impact:
        - Reduces time-to-qualification (prospects self-identify)
        - Increases relevance perception
        - Addresses "do they understand my industry?" objection
        - Supports industry-specific landing page strategies

    Notes:
        - Link each industry to dedicated landing page
        - Mention compliance standards in descriptions
        - Use industry-standard terminology
        - Order by importance to your business
    """

    title: str | None = None
    subtitle: str | None = None
    industries: list[IndustryItemModel] = Field(default_factory=list)
    columns: int = 4


# =============================================================================
# TRUST BADGES MODELS (Enterprise credibility)
# =============================================================================


class TrustBadgeModel(BaseModel):
    """Individual trust badge, certification, or compliance credential.

    Represents security certifications, industry compliance, awards, or other
    trust signals that reduce buyer risk and enable enterprise procurement.

    Args:
        name: Certification or badge name. Required. Examples: "SOC 2 Type II",
            "ISO 27001", "GDPR Compliant", "HIPAA Ready", "PCI DSS Level 1"
        image_src: Official badge image from certifying body. Use high-resolution
            logos provided by certification authorities.
        image_alt: Alt text describing the badge. Include certification name.
        url: Link to compliance documentation, audit report, or certification details.
            Transparency builds trust.
        description: Brief explanation of what the badge means and why it matters
            to customers. Examples: "Audited security controls protecting your data",
            "Rigorous quality management processes"

    Example:
        ```yaml
        - name: "SOC 2 Type II"
          image_src: "/badges/soc2-type2.png"
          image_alt: "SOC 2 Type II Certified"
          url: "/security/compliance/soc2"
          description: "Independent audit of security, availability, and confidentiality controls"
        ```

    Common Trust Badges:
        Security: SOC 2, ISO 27001, CSA STAR
        Privacy: GDPR, CCPA, Privacy Shield
        Healthcare: HIPAA, HITRUST
        Payment: PCI DSS
        Quality: ISO 9001
        Industry-specific: FedRAMP, FISMA, etc.

    Notes:
        - Only display badges you actually possess
        - Link to proof (audit reports, certificates)
        - Keep badge images current (check expiration dates)
        - Order by relevance to target audience
    """

    name: str
    image_src: str | None = None
    image_alt: str | None = None
    url: str | None = None
    description: str | None = None


class TrustBadgesSectionContentModel(BaseSectionContent):
    """Trust badges and certifications showcase section.

    Displays security certifications, compliance badges, industry awards, and
    other trust signals that reduce perceived risk in B2B buying decisions.
    Critical for enterprise sales and procurement processes.

    Trust badges address common enterprise objections:
        - "Is this vendor secure?" → Security certifications
        - "Are they compliant?" → Regulatory badges
        - "Are they reputable?" → Industry awards
        - "Can we trust them with sensitive data?" → Privacy certifications
        - "Will they pass our vendor assessment?" → Comprehensive badge display

    Args:
        title: Section headline. Examples: "Security & Compliance", "Our Certifications",
            "Enterprise-Grade Security", "Trusted & Certified"
        subtitle: Supporting context. Examples: "Independently audited and certified",
            "Meeting the highest industry standards"
        badges: List of TrustBadgeModel objects. Display 3-8 badges for credibility
            without overwhelming.

    Example:
        ```yaml
        type: trust_badges
        title: "Security & Compliance"
        subtitle: "Independently audited and certified to protect your data"
        badges:
          - name: "SOC 2 Type II"
            image_src: "/badges/soc2.png"
            url: "/security/soc2"
            description: "Annual security audit by independent third party"
          - name: "ISO 27001"
            image_src: "/badges/iso27001.png"
            url: "/security/iso27001"
          - name: "GDPR Compliant"
            image_src: "/badges/gdpr.png"
            url: "/privacy/gdpr"
          - name: "HIPAA Ready"
            image_src: "/badges/hipaa.png"
            url: "/compliance/hipaa"
        ```

    Conversion Impact:
        Studies show trust badges can:
            - Increase B2B conversion rates by 20-40%
            - Reduce sales cycle length (faster procurement approval)
            - Decrease bounce rates on pricing pages
            - Enable access to regulated industries
            - Pass vendor risk assessments

    Badge Selection Strategy:
        Display badges in this priority order:
            1. Security certifications (SOC 2, ISO 27001)
            2. Industry-specific compliance (HIPAA, PCI DSS)
            3. Privacy standards (GDPR, CCPA)
            4. Quality standards (ISO 9001)
            5. Industry awards and recognitions

    Legal and Ethical Considerations:
        - Only display badges you legally possess
        - Keep certifications current (check expiration dates)
        - Link to verification proof (audit reports, certificates)
        - Don't misrepresent scope of certification
        - Update immediately upon expiration or revocation

    Placement Strategy:
        High-priority pages for trust badges:
            - Pricing page (addresses purchase anxiety)
            - Security/compliance page (detailed information)
            - Homepage footer (global trust signal)
            - Contact/demo request forms (reduces form anxiety)
            - Industry landing pages (vertical-specific badges)

    Astro Component:
        Rendered by: templates_astro/src/components/sections/TrustBadges.astro
        Features:
            - Grid layout with consistent badge sizing
            - Hover effects with descriptions
            - Modal popups for detailed certification info
            - Lazy loading for badge images
            - Responsive adjustments for mobile

    Accessibility:
        - Each badge has descriptive alt text
        - Links are keyboard accessible
        - Sufficient contrast for badge visibility
        - Screen readers announce badge names

    SEO Notes:
        - No direct Schema.org markup for badges
        - However, they contribute to E-A-T signals
        - Link to dedicated compliance pages for SEO value
        - Use descriptive alt text with certification names

    Notes:
        - Quality over quantity (3-8 badges ideal)
        - Keep badge images high-resolution and official
        - Update annually to ensure current status
        - Link to proof documentation for transparency
    """

    title: str | None = None
    subtitle: str | None = None
    badges: list[TrustBadgeModel] = Field(default_factory=list)


# =============================================================================
# TOOL SHOWCASE MODELS (Enterprise Development Tools)
# =============================================================================


class ToolItemModel(BaseModel):
    """Individual development tool, plugin, or software item.

    Represents a single tool in a developer-focused showcase. Can be IDE extensions,
    design tools, CLI utilities, or any software targeting technical users.

    Args:
        name: Tool name. Required. Examples: "VS Code Extension", "Figma Plugin",
            "CLI Tool", "API Client"
        description: Concise tool description focusing on main value proposition.
            Required. Keep to 1-2 sentences. Examples: "IntelliSense and debugging
            for our API", "Design tokens sync for Figma"
        icon: Icon identifier for visual representation. Examples: "code", "palette",
            "terminal", "plug", "wrench"
        image_src: Screenshot or logo of the tool. Shows UI or functionality.
            Recommended for featured tools.
        image_alt: Descriptive alt text for image.
        url: Link to tool detail page, documentation, or marketplace listing.
        cta_text: Button text for primary action. Examples: "Install Extension",
            "Download", "View Docs", "Try Now"
        cta_url: URL for primary action (install link, download page, etc.)
        badge: Status badge text. Examples: "New", "Popular", "Beta", "Free",
            "Premium", "Open Source"
        features: Key feature list (typically 3-5 items). Highlights main capabilities.
        tags: Tags for categorization and filtering. Examples: ["productivity", "debugging"],
            ["design", "collaboration"]
        platforms: Supported platform list. Examples: ["Windows", "macOS", "Linux"],
            ["Web", "Desktop"], ["Chrome", "Firefox", "Safari"]

    Example:
        ```yaml
        - name: "VS Code Extension"
          description: "IntelliSense, debugging, and API exploration for VS Code"
          icon: "code"
          image_src: "/tools/vscode-extension.png"
          image_alt: "VS Code extension interface"
          url: "/tools/vscode"
          cta_text: "Install Extension"
          cta_url: "vscode:extension/publisher.extension"
          badge: "Popular"
          features:
            - "Auto-completion for API calls"
            - "Inline documentation"
            - "One-click debugging"
          platforms: ["Windows", "macOS", "Linux"]
          tags: ["ide", "productivity"]
        ```

    Notes:
        - name and description are required
        - platforms list helps users quickly identify compatibility
        - features should focus on unique selling points
        - badge draws attention to status or value
    """

    name: str
    description: str
    icon: str | None = None
    image_src: str | None = None
    image_alt: str | None = None
    url: str | None = None
    cta_text: str | None = None
    cta_url: str | None = None
    badge: str | None = None
    features: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    platforms: list[str] = Field(default_factory=list)


class ToolShowcaseSectionContentModel(BaseSectionContent):
    """Development tools and plugins showcase section.

    Displays development tools, IDE extensions, design plugins, CLI utilities,
    and other software products in a feature-rich grid. Designed specifically
    for developer audiences and technical product showcases.

    Tool showcases excel at:
        - Demonstrating developer ecosystem breadth
        - Supporting developer adoption strategies
        - Showcasing integration capabilities
        - Building technical credibility
        - Enabling self-service tool discovery

    Args:
        title: Section headline. Examples: "Developer Tools", "IDE Extensions",
            "Build Better, Faster", "Our Tool Ecosystem"
        subtitle: Supporting text. Examples: "Integrations for your favorite tools",
            "Everything you need to be productive"
        tools: List of ToolItemModel objects. Typically 3-12 tools.
        columns: Grid columns (2-4). Defaults to 3. Responsive breakpoints adjust.
        show_platforms: Boolean to display platform badges (Windows, macOS, Linux).
            Defaults to True. Helps users identify compatible tools quickly.
        show_features: Boolean to display feature lists in tool cards. Defaults to
            False. Enable for detailed showcases, disable for compact displays.
        featured_tool: Zero-based index of tool to feature prominently. Featured
            tool gets larger card, prime positioning. None means no featured tool.

    Variants (via variant field from BaseSectionContent):
        default: Standard card grid
            - Equal-sized cards in grid
            - Consistent visual hierarchy
            - Best for 3-9 tools

        featured: Hero card + grid
            - One large featured tool
            - Remaining tools in smaller grid
            - Best for highlighting flagship tool

        list: Vertical detailed list
            - Full-width rows with extensive details
            - Shows features inline
            - Best for comprehensive catalogs

        compact: Dense icon grid
            - Icon + name only
            - Maximum information density
            - Best for 12+ tools

    Example:
        Standard grid showcase::

            ```yaml
            type: tool_showcase
            title: "Developer Tools"
            subtitle: "Integrations for your entire workflow"
            columns: 3
            show_platforms: true
            show_features: false
            tools:
              - name: "VS Code Extension"
                description: "IntelliSense and debugging"
                icon: "code"
                platforms: ["Windows", "macOS", "Linux"]
                cta_text: "Install"
                cta_url: "vscode:extension/our-extension"
                badge: "Popular"

              - name: "Figma Plugin"
                description: "Design token sync"
                icon: "palette"
                platforms: ["Web"]
                cta_text: "Add to Figma"
                cta_url: "/tools/figma"
            ```

        Featured tool layout::

            ```yaml
            type: tool_showcase
            variant: featured
            title: "Our Tool Ecosystem"
            columns: 3
            show_platforms: true
            show_features: true
            featured_tool: 0
            tools:
              - name: "Complete IDE"
                description: "Full-featured development environment"
                image_src: "/tools/ide-screenshot.png"
                features:
                  - "Syntax highlighting"
                  - "Integrated debugging"
                  - "Git integration"
                platforms: ["Windows", "macOS", "Linux"]

              - name: "CLI Tool"
                description: "Command-line interface"
                icon: "terminal"
            ```

    Schema.org Markup:
        Generates SoftwareApplication structured data::

            ```json
            {
              "@context": "https://schema.org",
              "@type": "ItemList",
              "itemListElement": [
                {
                  "@type": "SoftwareApplication",
                  "name": "VS Code Extension",
                  "description": "IntelliSense and debugging",
                  "operatingSystem": ["Windows", "macOS", "Linux"],
                  "applicationCategory": "DeveloperApplication"
                }
              ]
            }
            ```

        SEO Benefits:
            - Rich snippets in search results
            - App marketplace visibility
            - Software catalog indexing
            - Feature-based search matching

    Developer Marketing Strategy:
        Tool showcases support:
            - Developer adoption programs
            - Ecosystem building
            - Integration partnerships
            - Technical SEO for tool discovery
            - Community engagement

    Platform Badge Display:
        When show_platforms=true:
            - Icons or text badges for each platform
            - Common platforms: Windows, macOS, Linux, Web, iOS, Android
            - Helps users filter compatible tools visually
            - Reduces support burden (clear compatibility)

    Feature List Display:
        When show_features=true:
            - Bulleted list of key capabilities
            - Typically 3-5 features per tool
            - Increases card height (consider layout)
            - Better for comparison shopping

    Featured Tool Behavior:
        When featured_tool is set:
            - Featured tool occupies 2x space
            - Shows image, features, detailed description
            - Prime above-fold positioning
            - Use for flagship product or newest release

    Astro Component:
        Rendered by: templates_astro/src/components/sections/ToolShowcase.astro
        Features:
            - Responsive grid with CSS Grid
            - Platform badge rendering
            - Feature list toggling
            - Filter controls by tag or platform
            - Install tracking analytics
            - Deep linking to tool details

    CTA Strategies:
        Install links:
            - vscode:extension/... for VS Code
            - marketplace URLs for browser extensions
            - Direct downloads for desktop apps

        Documentation links:
            - API reference pages
            - Getting started guides
            - Video tutorials

    Conversion Optimization:
        - Feature flagship tool prominently
        - Show platform compatibility upfront
        - Include "Popular" or "New" badges
        - Enable filtering for large tool sets
        - Link to detailed documentation
        - Track installation metrics

    Accessibility:
        - Tool cards keyboard navigable
        - Platform badges have aria-labels
        - CTAs are proper button elements
        - Images have descriptive alt text
        - Feature lists properly semantic (<ul>)

    Performance:
        - Lazy load tool images
        - Defer non-critical badges
        - Optimize screenshots (WebP)
        - Consider pagination for 20+ tools

    Common Use Cases:
        - Developer portal tool directories
        - Integration marketplace pages
        - Plugin showcases for platforms
        - CLI utility catalogs
        - SDK and library listings

    Notes:
        - columns validated between 2-4
        - featured_tool is zero-based index
        - show_platforms defaults to True (useful info)
        - show_features defaults to False (reduces clutter)
        - Consider filter controls for 8+ tools
    """

    title: str | None = None
    subtitle: str | None = None
    tools: list[ToolItemModel] = Field(default_factory=list)
    columns: int = Field(default=3, ge=2, le=4, description="Number of columns (2-4)")
    show_platforms: bool = Field(default=True, description="Show supported platform badges")
    show_features: bool = Field(default=False, description="Show feature list for each tool")
    featured_tool: int | None = Field(
        default=None, description="Index of tool to feature prominently (0-based)"
    )
