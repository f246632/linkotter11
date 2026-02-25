"""Navigation Section Models.

This module defines section content models for site navigation elements
including headers, footers, breadcrumbs, social links, and contextual
navigation components.

Navigation sections provide the structural navigation elements that help
users and search engines understand site hierarchy and discover content.
All models support SEO-relevant Schema.org structured data types.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[T], dict[K,V]
    - Comprehensive docstrings with Google-style format
    - Type-safe model definitions

Section Models:
    BreadcrumbsSectionContentModel: Hierarchical breadcrumb trail navigation
    HeaderSectionContentModel: Main site header with logo, menu, and CTA
    FooterSectionContentModel: Site footer with links, social, and branding
    SocialLinksSectionContentModel: Standalone social media link showcase
    AnchorNavigationSectionContentModel: In-page anchor navigation (sticky tabs)
    SubNavigationSectionContentModel: Secondary contextual navigation

Schema.org Structured Data:
    - BreadcrumbList: Hierarchical page navigation trail
    - WPHeader: Site header identification for search engines
    - SiteNavigationElement: Navigation menus and link structures
    - WPFooter: Site footer identification

Navigation Hierarchy:
    1. **Header** (HeaderSectionContentModel): Global navigation across all pages
       - Logo and branding
       - Main navigation menu with dropdowns
       - Language switcher and search
       - Primary CTA button

    2. **Sub-Navigation** (SubNavigationSectionContentModel): Section-specific
       - Contextual navigation within a section (e.g., product categories)
       - Back link to parent page
       - Sticky positioning option

    3. **Breadcrumbs** (BreadcrumbsSectionContentModel): Path navigation
       - Shows current page location in site hierarchy
       - SEO-critical for Google Search Console
       - Enables breadcrumb rich results

    4. **Anchor Navigation** (AnchorNavigationSectionContentModel): In-page
       - Links to sections within the same page
       - Sticky tabs that highlight current section
       - Smooth scrolling behavior

    5. **Footer** (FooterSectionContentModel): Global footer across all pages
       - Link columns by category
       - Social media links
       - Newsletter signup
       - Copyright and legal links

    6. **Social Links** (SocialLinksSectionContentModel): Standalone social
       - Prominent social media showcase
       - Used in page content, not just footer
       - Platform-specific icons and labels

Usage Patterns:
    Header and Footer are typically defined once in site_config.yaml as
    shared_sections that appear on all pages. Other navigation types are
    added per-page as needed.

Example:
    Complete navigation setup::

        # config/project/site_config.yaml
        shared_sections:
          header:
            type: header
            id: site-header
            content:
              logo_src: "/logo.svg"
              logo_alt: "Company Logo"
              nav_items:
                - label: "Products"
                  url: "/products/"
                  children:
                    - label: "Cameras"
                      url: "/products/cameras/"
                - label: "About"
                  url: "/about/"
              cta_button:
                text: "Contact Us"
                url: "/contact/"

          footer:
            type: footer
            id: site-footer
            content:
              logo_text: "Company"
              copyright_text: "© 2026 Company. All rights reserved."
              link_groups:
                - title: "Company"
                  links:
                    - text: "About"
                      url: "/about/"

        # config/project/pages/products.yaml
        sections:
          - type: breadcrumbs
            id: page-breadcrumbs
            content:
              items:
                - label: "Home"
                  url: "/"
                - label: "Products"

          - type: sub_navigation
            id: product-nav
            content:
              sticky: true
              items:
                - label: "Cameras"
                  url: "/products/cameras/"
                - label: "Lenses"
                  url: "/products/lenses/"

See Also:
    - src_py/config_models/sections/base.py for BaseSectionContent
    - src_py/config_models/common.py for ButtonModel, NavItemModel
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for configuration examples
"""

from pydantic import BaseModel, Field

from ..common import ButtonModel
from .base import BaseSectionContent

# =============================================================================
# BREADCRUMBS MODELS
# =============================================================================


class BreadcrumbItemModel(BaseModel):
    """Individual breadcrumb item in navigation trail.

    Represents a single crumb in the breadcrumb navigation hierarchy.
    The last item (current page) typically has url=None to indicate
    it's not clickable.

    Attributes:
        label (str): Display text for the breadcrumb link. Should be concise
            and descriptive of the page/section it represents.

        url (str | None): Target URL for the breadcrumb link. Set to None for
            the current page (last item) to render as text instead of link.

    Example:
        Complete breadcrumb trail::

            breadcrumb_items:
              - label: "Home"
                url: "/"
              - label: "Products"
                url: "/products/"
              - label: "Cameras"
                url: "/products/cameras/"
              - label: "DSLR Cameras"
                url: null  # Current page, not clickable

    Schema.org Mapping:
        Each item becomes a ListItem in BreadcrumbList with:
        - position: Sequential position (1-indexed)
        - name: From label field
        - item: From url field (if present)
    """

    label: str
    url: str | None = None


class BreadcrumbsSectionContentModel(BaseSectionContent):
    """Breadcrumb navigation section showing page hierarchy trail.

    Displays a hierarchical breadcrumb trail from site root to current page.
    Critical for SEO and user navigation, breadcrumbs help search engines
    understand site structure and enable breadcrumb rich results in SERPs.

    Schema.org Mapping:
        Generates BreadcrumbList structured data with sequential ListItem
        entries. This enables Google to display breadcrumb paths directly
        in search results, improving click-through rates.

    Attributes:
        items (list[BreadcrumbItemModel]): Ordered list of breadcrumb items
            from root (Home) to current page. Last item typically has url=None
            to indicate current page. Minimum 2 items recommended for SEO.

    Example:
        Basic breadcrumb configuration::

            # config/project/pages/products/cameras.yaml
            sections:
              - type: breadcrumbs
                id: page-breadcrumbs
                content:
                  items:
                    - label: "Home"
                      url: "/"
                    - label: "Products"
                      url: "/products/"
                    - label: "Cameras"
                      url: null  # Current page

    Example:
        Deep hierarchy with categories::

            sections:
              - type: breadcrumbs
                id: product-breadcrumbs
                content:
                  items:
                    - label: "Home"
                      url: "/"
                    - label: "Shop"
                      url: "/shop/"
                    - label: "Electronics"
                      url: "/shop/electronics/"
                    - label: "Cameras"
                      url: "/shop/electronics/cameras/"
                    - label: "DSLR"
                      url: null

    SEO Benefits:
        - Breadcrumb rich results in Google Search
        - Improved crawlability and indexing
        - Clear site hierarchy for search engines
        - Better user navigation experience

    Best Practices:
        1. Always start with "Home" as first item
        2. Keep labels concise (2-3 words max)
        3. Set url=None for current page (last item)
        4. Use logical hierarchy (category → subcategory → page)
        5. Include breadcrumbs on all non-homepage pages

    See Also:
        - BreadcrumbItemModel for individual item structure
        - Google breadcrumb guidelines: https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
    """

    items: list[BreadcrumbItemModel] = Field(default_factory=list)


# =============================================================================
# HEADER (SITE NAVIGATION) MODELS
# =============================================================================


class NavItemModel(BaseModel):
    """Navigation menu item with optional dropdown support.

    Represents a single item in a navigation menu. Supports nested children
    for dropdown menus and can be styled as a call-to-action button for
    emphasis.

    Attributes:
        label (str): Display text for the navigation link. Should be concise
            and action-oriented. Examples: "Products", "About Us", "Get Started"

        url (str): Target URL for the navigation link. Can be absolute
            (/products/) or include anchor (#pricing). Required even if item
            has children (parent item should be clickable).

        is_cta (bool): Whether to style this item as a call-to-action button
            with prominent styling. Typically used for "Sign Up", "Contact",
            or primary conversion actions. Default: False.

        children (list[NavItemModel]): Nested navigation items for dropdown
            menus. Recursively supports multi-level menus, though 2 levels
            (parent → children) is recommended for usability.

    Example:
        Simple navigation items::

            nav_items:
              - label: "Home"
                url: "/"
              - label: "About"
                url: "/about/"
              - label: "Contact"
                url: "/contact/"
                is_cta: true

    Example:
        Dropdown menu with children::

            nav_items:
              - label: "Products"
                url: "/products/"
                children:
                  - label: "Cameras"
                    url: "/products/cameras/"
                  - label: "Lenses"
                    url: "/products/lenses/"
                  - label: "Accessories"
                    url: "/products/accessories/"
              - label: "Resources"
                url: "/resources/"
                children:
                  - label: "Blog"
                    url: "/blog/"
                  - label: "Docs"
                    url: "/docs/"

    UI Behavior:
        - Simple items render as text links
        - Items with children render dropdown on hover/click
        - is_cta items render as button-style links
        - Parent items remain clickable even with children

    Accessibility:
        - Dropdown menus use proper ARIA attributes
        - Keyboard navigation supported (Tab, Arrow keys)
        - Mobile-friendly touch interactions

    See Also:
        - HeaderSectionContentModel for header navigation usage
        - SubNavigationSectionContentModel for secondary nav usage
    """

    label: str
    url: str
    is_cta: bool = False
    children: list["NavItemModel"] = Field(default_factory=list)


class HeaderSectionContentModel(BaseSectionContent):
    """Site header section with logo, navigation, and utilities.

    Defines the main site header (navbar) that appears across all pages.
    Typically configured once in site_config.yaml as a shared section.

    The header combines branding (logo), primary navigation menu, utility
    features (language switcher, search), and a call-to-action button for
    conversions.

    Schema.org Mapping:
        - WPHeader: Identifies the header element for search engines
        - SiteNavigationElement: Navigation menu structure

    Attributes:
        logo_src (str | None): Path to logo image file. Can be SVG, PNG, or
            WebP. Recommended: SVG for scalability and small file size.
            Example: "/images/logo.svg"

        logo_alt (str | None): Alt text for logo image. Required for
            accessibility when logo_src is used. Should describe the brand,
            not just say "logo". Example: "Acme Corporation Logo"

        logo_text (str | None): Text-based logo fallback displayed if logo_src
            is not provided, or alongside the image. Used for text-only contexts
            and accessibility. Example: "Acme Corp"

        nav_items (list[NavItemModel]): List of primary navigation menu items.
            Supports nested children for dropdown menus. Typically 3-7 top-level
            items for optimal usability.

        show_language_switcher (bool): Whether to display language/locale
            switcher in header. Automatically populated with available languages
            from site_config. Default: True for multilingual sites.

        show_search (bool): Whether to display search input in header.
            Requires search functionality to be enabled. Default: False.

        cta_button (ButtonModel | None): Primary call-to-action button in
            header (typically right-aligned). Used for key conversion actions
            like "Sign Up", "Get Started", "Contact Us". Should stand out
            visually from nav items.

    Example:
        Complete header configuration::

            # config/project/site_config.yaml
            shared_sections:
              header:
                type: header
                id: site-header
                content:
                  logo_src: "/images/logo.svg"
                  logo_alt: "Acme Corporation Logo"
                  logo_text: "Acme Corp"
                  show_language_switcher: true
                  show_search: false
                  nav_items:
                    - label: "Products"
                      url: "/products/"
                      children:
                        - label: "Software"
                          url: "/products/software/"
                        - label: "Hardware"
                          url: "/products/hardware/"
                    - label: "Solutions"
                      url: "/solutions/"
                    - label: "Pricing"
                      url: "/pricing/"
                    - label: "About"
                      url: "/about/"
                  cta_button:
                    text: "Get Started"
                    url: "/signup/"
                    type: "primary"

    Example:
        Minimal header with text logo::

            content:
              logo_text: "My Startup"
              nav_items:
                - label: "Home"
                  url: "/"
                - label: "About"
                  url: "/about/"
                - label: "Contact"
                  url: "/contact/"
                  is_cta: true

    Responsive Behavior:
        - Desktop: Horizontal navigation with dropdowns
        - Mobile: Hamburger menu with collapsible navigation
        - Sticky/fixed positioning option via variant or style_config

    Best Practices:
        1. Keep navigation items to 5-7 for optimal usability
        2. Use clear, action-oriented labels
        3. Place CTA button for maximum visibility
        4. Ensure logo links to homepage
        5. Use SVG logos for best quality and performance
        6. Test mobile menu carefully

    See Also:
        - NavItemModel for navigation item structure
        - ButtonModel for CTA button configuration
        - FooterSectionContentModel for footer navigation
    """

    logo_src: str | None = None
    logo_alt: str | None = None
    logo_text: str | None = None
    nav_items: list[NavItemModel] = Field(default_factory=list)
    show_language_switcher: bool = True
    show_search: bool = False
    cta_button: ButtonModel | None = None


# =============================================================================
# FOOTER MODELS
# =============================================================================


class FooterLinkModel(BaseModel):
    """Simple text link for footer navigation.

    Represents a basic text link without styling variations. Used for
    footer navigation columns and legal links (Privacy, Terms, etc.).

    Attributes:
        text (str): Display text for the link. Should be clear and concise.
            Examples: "Privacy Policy", "Terms of Service", "Contact Us"

        url (str): Target URL for the link. Can be absolute (/privacy/) or
            relative. External links automatically open in new tab.

    Example:
        Footer links configuration::

            links:
              - text: "Privacy Policy"
                url: "/privacy/"
              - text: "Terms of Service"
                url: "/terms/"
              - text: "Cookie Policy"
                url: "/cookies/"

    See Also:
        - FooterLinkGroupModel for organizing links into columns
        - FooterSectionContentModel for complete footer structure
    """

    text: str
    url: str


class FooterLinkGroupModel(BaseModel):
    """Footer link column with title and links.

    Organizes footer links into logical groups/columns. Typical footer layouts
    have 3-5 link groups for different categories (Company, Products, Resources,
    Support, Legal).

    Attributes:
        title (str): Column heading displayed above the links. Should be a
            clear category label. Examples: "Company", "Products", "Resources",
            "Support", "Legal"

        links (list[FooterLinkModel]): List of links in this column. Typically
            3-7 links per column for optimal readability and layout balance.

    Example:
        Footer link groups configuration::

            link_groups:
              - title: "Company"
                links:
                  - text: "About Us"
                    url: "/about/"
                  - text: "Careers"
                    url: "/careers/"
                  - text: "Press"
                    url: "/press/"

              - title: "Products"
                links:
                  - text: "Features"
                    url: "/features/"
                  - text: "Pricing"
                    url: "/pricing/"
                  - text: "Enterprise"
                    url: "/enterprise/"

              - title: "Resources"
                links:
                  - text: "Blog"
                    url: "/blog/"
                  - text: "Documentation"
                    url: "/docs/"
                  - text: "Tutorials"
                    url: "/tutorials/"

              - title: "Support"
                links:
                  - text: "Help Center"
                    url: "/help/"
                  - text: "Contact"
                    url: "/contact/"
                  - text: "Status"
                    url: "https://status.example.com"

    Layout:
        Link groups typically render as columns in multi-column footer layout:
        - Desktop: Horizontal columns (3-5 groups side-by-side)
        - Tablet: 2-3 columns with wrapping
        - Mobile: Single column with all groups stacked

    Best Practices:
        1. Keep column titles to 1-2 words
        2. Use consistent number of links per column (3-7)
        3. Order groups by importance (Company, Products, Support, Legal)
        4. Group related links logically

    See Also:
        - FooterLinkModel for individual link structure
        - FooterSectionContentModel for complete footer configuration
    """

    title: str
    links: list[FooterLinkModel] = Field(default_factory=list)


class SocialLinkModel(BaseModel):
    """Social media profile link with platform identification.

    Represents a link to a social media profile or page. Platform-specific
    icons are automatically rendered based on the platform identifier.

    Attributes:
        platform (str): Social media platform identifier. Determines which icon
            to display. Supported platforms: "facebook", "twitter", "x",
            "instagram", "linkedin", "youtube", "github", "tiktok", "pinterest",
            "reddit", "discord", "whatsapp", "telegram", "medium", "behance",
            "dribbble", "twitch"

        url (str): Full URL to the social media profile or page. Must be
            complete URL including protocol (https://). Example:
            "https://twitter.com/mycompany"

        label (str | None): Accessibility label for screen readers. If not
            provided, automatically generated as "Follow us on {Platform}".
            Example: "Follow us on Twitter"

    Example:
        Social links configuration::

            social_links:
              - platform: "twitter"
                url: "https://twitter.com/mycompany"
                label: "Follow us on Twitter"
              - platform: "linkedin"
                url: "https://linkedin.com/company/mycompany"
                label: "Connect on LinkedIn"
              - platform: "github"
                url: "https://github.com/mycompany"
              - platform: "youtube"
                url: "https://youtube.com/@mycompany"

    Example:
        Minimal configuration (auto-generated labels)::

            social_links:
              - platform: "facebook"
                url: "https://facebook.com/mypage"
              - platform: "instagram"
                url: "https://instagram.com/mycompany"

    Platform Icons:
        Icons are rendered from icon library based on platform name.
        If custom icons are needed, use style_config at section level.

    Accessibility:
        - ARIA labels ensure screen reader compatibility
        - Links open in new tab with rel="noopener noreferrer"
        - Icons have descriptive text alternatives

    See Also:
        - FooterSectionContentModel for footer social links
        - SocialLinksSectionContentModel for standalone social section
    """

    platform: str
    url: str
    label: str | None = None


class FooterSectionContentModel(BaseSectionContent):
    """Site footer section with branding, links, and utilities.

    Comprehensive footer section supporting multiple layouts from minimal to
    enterprise-grade. Typically configured once in site_config.yaml as a
    shared section that appears across all pages.

    The footer combines branding (logo, tagline, description), navigation
    (link columns), social media links, newsletter signup, and legal information
    (copyright, legal links).

    Schema.org Mapping:
        WPFooter: Identifies the footer element for search engines, helping
        with page structure understanding.

    Attributes:
        logo_src (str | None): Path to footer logo image. Often a white/light
            version for dark footer backgrounds. Example: "/images/logo-white.svg"

        logo_alt (str | None): Alt text for footer logo. Required when logo_src
            is used. Example: "Acme Corporation Logo"

        logo_text (str | None): Text-based logo/brand name displayed if logo_src
            is not provided, or alongside the image. Example: "Acme Corp"

        tagline (str | None): Short brand tagline displayed under logo. Should
            be concise and memorable. Example: "Building the future of work"

        brand_description (str | None): Extended brand description for
            enterprise-style footers. Provides more context about the company.
            Example: "We help businesses grow through innovative solutions and
            cutting-edge technology."

        link_groups (list[FooterLinkGroupModel]): Navigation link columns
            organized by category. Typically 3-5 groups. Examples: Company,
            Products, Resources, Support, Legal.

        social_links (list[SocialLinkModel]): Social media profile links with
            platform icons. Typically displayed as horizontal icon row.

        copyright_text (str | None): Copyright notice displayed at bottom of
            footer. Example: "© 2026 Acme Corporation. All rights reserved."

        copyright (str | None): Alias for copyright_text. Shorter field name
            for convenience. If both provided, copyright_text takes precedence.

        bottom_links (list[FooterLinkModel]): Legal and compliance links
            displayed at bottom of footer. Typically Privacy Policy, Terms of
            Service, Cookie Policy, Accessibility Statement.

        show_newsletter (bool): Whether to display newsletter signup form in
            footer. Useful for building email lists. Default: False.

        newsletter_title (str | None): Heading for newsletter section.
            Example: "Stay Updated", "Subscribe to Our Newsletter"

        newsletter_placeholder (str | None): Placeholder text for email input.
            Example: "Enter your email", "you@example.com"

    Example:
        Complete enterprise footer::

            # config/project/site_config.yaml
            shared_sections:
              footer:
                type: footer
                id: site-footer
                content:
                  logo_src: "/images/logo-white.svg"
                  logo_alt: "Acme Corporation Logo"
                  logo_text: "Acme Corp"
                  tagline: "Building the future of work"
                  brand_description: "We help businesses grow through innovative solutions and cutting-edge technology."
                  show_newsletter: true
                  newsletter_title: "Stay Updated"
                  newsletter_placeholder: "Enter your email"
                  link_groups:
                    - title: "Company"
                      links:
                        - text: "About Us"
                          url: "/about/"
                        - text: "Careers"
                          url: "/careers/"
                        - text: "Press"
                          url: "/press/"
                    - title: "Products"
                      links:
                        - text: "Features"
                          url: "/features/"
                        - text: "Pricing"
                          url: "/pricing/"
                    - title: "Resources"
                      links:
                        - text: "Blog"
                          url: "/blog/"
                        - text: "Documentation"
                          url: "/docs/"
                    - title: "Support"
                      links:
                        - text: "Help Center"
                          url: "/help/"
                        - text: "Contact"
                          url: "/contact/"
                  social_links:
                    - platform: "twitter"
                      url: "https://twitter.com/acmecorp"
                    - platform: "linkedin"
                      url: "https://linkedin.com/company/acmecorp"
                    - platform: "github"
                      url: "https://github.com/acmecorp"
                  copyright_text: "© 2026 Acme Corporation. All rights reserved."
                  bottom_links:
                    - text: "Privacy Policy"
                      url: "/privacy/"
                    - text: "Terms of Service"
                      url: "/terms/"
                    - text: "Cookie Policy"
                      url: "/cookies/"

    Example:
        Minimal footer::

            content:
              logo_text: "My Startup"
              tagline: "Making work easier"
              link_groups:
                - title: "Legal"
                  links:
                    - text: "Privacy"
                      url: "/privacy/"
                    - text: "Terms"
                      url: "/terms/"
              copyright: "© 2026 My Startup"

    Layout Variants:
        - **Minimal**: Logo, copyright, bottom links only
        - **Standard**: Logo, 3-4 link columns, social links, copyright
        - **Enterprise**: All features including brand description, newsletter

    Responsive Behavior:
        - Desktop: Multi-column layout with link groups side-by-side
        - Tablet: 2-3 columns with responsive wrapping
        - Mobile: Single column with all sections stacked

    Best Practices:
        1. Use consistent footer across all pages (shared section)
        2. Include essential legal links (Privacy, Terms)
        3. Keep link groups balanced (3-7 links each)
        4. Use light logo for dark footer backgrounds
        5. Place newsletter signup prominently if enabled
        6. Ensure copyright year is current

    See Also:
        - FooterLinkGroupModel for link column structure
        - SocialLinkModel for social media links
        - HeaderSectionContentModel for header navigation
    """

    logo_src: str | None = None
    logo_alt: str | None = None
    logo_text: str | None = None
    tagline: str | None = None
    brand_description: str | None = Field(
        default=None, description="Extended brand description for enterprise-style footers"
    )
    link_groups: list[FooterLinkGroupModel] = Field(default_factory=list)
    social_links: list[SocialLinkModel] = Field(default_factory=list)
    copyright_text: str | None = None
    copyright: str | None = Field(default=None, description="Alias for copyright_text")
    bottom_links: list[FooterLinkModel] = Field(default_factory=list)
    show_newsletter: bool = False
    newsletter_title: str | None = None
    newsletter_placeholder: str | None = None


# =============================================================================
# SOCIAL LINKS SECTION MODELS
# =============================================================================


class SocialLinksSectionContentModel(BaseSectionContent):
    """Standalone social media links section for prominent display.

    Displays social media profile links as a dedicated content section rather
    than just in header/footer. Useful for contact pages, about pages, or
    anywhere social presence should be highlighted.

    Unlike social links in header/footer which are typically small icons, this
    section can use larger buttons or cards with platform names and follower
    counts.

    Attributes:
        title (str | None): Section heading displayed above social links.
            Examples: "Follow Us", "Connect With Us", "Join Our Community"

        links (list[SocialLinkModel]): List of social media profile links with
            platform identification. Each link renders with platform-specific
            icon and styling.

    Example:
        Contact page social section::

            # config/project/pages/contact.yaml
            sections:
              - type: social_links
                id: social-section
                content:
                  title: "Connect With Us"
                  links:
                    - platform: "twitter"
                      url: "https://twitter.com/acmecorp"
                      label: "Follow us on Twitter for updates"
                    - platform: "linkedin"
                      url: "https://linkedin.com/company/acmecorp"
                      label: "Connect on LinkedIn"
                    - platform: "github"
                      url: "https://github.com/acmecorp"
                      label: "Star us on GitHub"
                    - platform: "youtube"
                      url: "https://youtube.com/@acmecorp"
                      label: "Subscribe to our channel"

    Example:
        About page social section with variant::

            sections:
              - type: social_links
                id: team-social
                variant: large
                content:
                  title: "Follow Our Journey"
                  links:
                    - platform: "instagram"
                      url: "https://instagram.com/acmecorp"
                    - platform: "facebook"
                      url: "https://facebook.com/acmecorp"

    Variants:
        - **default**: Icon buttons with labels
        - **large**: Large cards with platform names
        - **minimal**: Icon-only minimal style
        - **badges**: Badge/pill style buttons

    Use Cases:
        - Contact pages to encourage social engagement
        - About pages to showcase company presence
        - Team pages to display team member profiles
        - Landing pages to build social following

    Best Practices:
        1. Use descriptive labels for accessibility
        2. Limit to 4-6 most important platforms
        3. Order by importance or audience size
        4. Consider variant based on page context
        5. Place strategically for maximum visibility

    See Also:
        - SocialLinkModel for individual link structure
        - FooterSectionContentModel for footer social links
        - HeaderSectionContentModel for header utilities
    """

    title: str | None = None
    links: list[SocialLinkModel] = Field(default_factory=list)


# =============================================================================
# ANCHOR NAVIGATION SECTION MODELS
# =============================================================================


class AnchorNavItemModel(BaseModel):
    """Individual anchor navigation item for in-page linking.

    Represents a link to a section on the same page via anchor/fragment
    identifier. Used in anchor navigation bars for quick jumping between
    page sections.

    Attributes:
        label (str): Display text for the navigation item. Should be concise
            and descriptive of the target section. Examples: "Overview",
            "Features", "Pricing", "FAQ"

        target (str): Anchor target identifier. Can be:
            - With hash: "#section-id" (preferred for clarity)
            - Without hash: "section-id" (hash will be added automatically)
            Must match the 'id' field of a target section on the page.

        icon (str | None): Optional icon identifier to display alongside label.
            Icons enhance visual scanning and section identification.
            Examples: "eye", "star", "settings", "help-circle"

    Example:
        Anchor navigation items::

            items:
              - label: "Overview"
                target: "#overview"
                icon: "eye"
              - label: "Features"
                target: "#features"
                icon: "star"
              - label: "Pricing"
                target: "#pricing"
                icon: "dollar-sign"
              - label: "FAQ"
                target: "#faq"
                icon: "help-circle"

    Example:
        Minimal items without icons::

            items:
              - label: "Introduction"
                target: "intro"
              - label: "Getting Started"
                target: "getting-started"
              - label: "Advanced"
                target: "advanced"

    Behavior:
        - Click scrolls smoothly to target section
        - Current section highlighted based on scroll position
        - Keyboard navigation supported (Tab, Arrow keys)

    See Also:
        - AnchorNavigationSectionContentModel for complete anchor nav section
        - Section 'id' field must match anchor target
    """

    label: str
    target: str
    icon: str | None = None


class AnchorNavigationSectionContentModel(BaseSectionContent):
    """In-page anchor navigation section for long-form content.

    Provides a horizontal navigation bar with links to sections on the same page
    via anchor/fragment identifiers. Essential for long pages with multiple
    sections, enabling quick navigation without full page loads.

    Common use cases include:
    - Product pages with Overview, Features, Specs, Reviews sections
    - Documentation pages with table of contents
    - Landing pages with multiple content sections
    - Service pages with detailed descriptions

    The navigation automatically highlights the current section based on scroll
    position and can stick to the top of the viewport for persistent access.

    Schema.org Mapping:
        SiteNavigationElement: Identifies the navigation structure for search
        engines, helping with page organization understanding.

    Attributes:
        items (list[AnchorNavItemModel]): List of anchor navigation items
            linking to sections on the page. Each item must have a target that
            matches a section's 'id' field. Typically 3-8 items for optimal UX.

        sticky (bool): Whether to stick navigation to top of viewport on scroll.
            When True, navigation remains visible as user scrolls down page,
            providing constant access to section links. Default: True.

        style (str | None): Visual style variant for navigation buttons:
            - "tabs": Tab-style buttons with bottom border indicator
            - "pills": Pill/capsule style buttons with rounded edges
            - "underline": Minimal style with underline indicator
            - "buttons": Full button style with backgrounds
            Default: "tabs"

        highlight_current (bool): Whether to highlight the currently visible
            section in the navigation. Uses Intersection Observer API to detect
            which section is in viewport and applies active styling to
            corresponding nav item. Default: True.

    Example:
        Product page anchor navigation::

            # config/project/pages/products/camera-pro.yaml
            sections:
              - type: anchor_navigation
                id: product-nav
                content:
                  sticky: true
                  style: "tabs"
                  highlight_current: true
                  items:
                    - label: "Overview"
                      target: "#overview"
                      icon: "eye"
                    - label: "Features"
                      target: "#features"
                      icon: "star"
                    - label: "Specifications"
                      target: "#specs"
                      icon: "list"
                    - label: "Reviews"
                      target: "#reviews"
                      icon: "message-square"

              - type: page_header
                id: overview
                content:
                  title: "Camera Pro - Overview"

              - type: feature_grid
                id: features
                content:
                  title: "Key Features"

    Example:
        Documentation page with pills style::

            sections:
              - type: anchor_navigation
                id: doc-nav
                variant: pills
                content:
                  sticky: true
                  style: "pills"
                  highlight_current: true
                  items:
                    - label: "Introduction"
                      target: "#intro"
                    - label: "Installation"
                      target: "#install"
                    - label: "Configuration"
                      target: "#config"
                    - label: "API Reference"
                      target: "#api"
                    - label: "Examples"
                      target: "#examples"

    Variants (via variant field):
        - **default**: Standard tab navigation
        - **tabs**: Explicit tab-style with border
        - **pills**: Rounded pill buttons
        - **underline**: Minimal underline indicator
        - **buttons**: Full button styling

    JavaScript Behavior:
        - Smooth scroll to target section on click
        - Intersection Observer detects visible section
        - Active class applied to current section's nav item
        - Keyboard navigation (Tab, Arrow keys, Enter)
        - URL hash updates on section change (optional)

    Responsive Behavior:
        - Desktop: Horizontal navigation bar
        - Mobile: Horizontal scroll with touch gestures OR dropdown menu

    Best Practices:
        1. Place anchor nav near top of page after hero
        2. Use sticky=true for pages with 4+ sections
        3. Keep labels concise (1-2 words)
        4. Ensure target IDs match section IDs exactly
        5. Order items logically (overview → details → actions)
        6. Use icons for better visual scanning
        7. Test smooth scrolling on all devices

    Accessibility:
        - Semantic nav element with aria-label
        - Keyboard navigation fully supported
        - Focus indicators on active item
        - Screen reader announces current section

    See Also:
        - AnchorNavItemModel for item structure
        - SubNavigationSectionContentModel for cross-page secondary nav
        - Section 'id' field must match anchor targets
    """

    items: list[AnchorNavItemModel] = Field(default_factory=list)
    sticky: bool = Field(default=True, description="Stick navigation to top on scroll")
    style: str | None = Field(
        default="tabs", description="Visual style: 'tabs', 'pills', 'underline'"
    )
    highlight_current: bool = Field(
        default=True, description="Highlight current section based on scroll position"
    )


# =============================================================================
# SUB-NAVIGATION SECTION MODELS
# =============================================================================


class SubNavigationSectionContentModel(BaseSectionContent):
    """Secondary contextual navigation for section/department pages.

    Provides a secondary navigation bar that appears below the main header,
    offering contextual navigation within a specific section or department
    of the site. Useful for organizing subsections when the main header
    navigation becomes too crowded.

    Common use cases:
    - Product category navigation (/products/cameras → Bodies, Lenses, Accessories)
    - Documentation sections (/docs/api → Getting Started, Reference, Examples)
    - Department pages (/company → About, Team, Careers, Press)
    - Service category navigation (/services → Consulting, Development, Support)

    Unlike AnchorNavigationSectionContentModel which links within the same page,
    SubNavigationSectionContentModel links to different pages within the same
    section hierarchy.

    Attributes:
        items (list[NavItemModel]): List of secondary navigation items linking
            to related pages. Each item can have children for additional
            nesting levels. Typically 3-7 items for optimal readability.

        sticky (bool): Whether to stick navigation below main header on scroll.
            When True, sub-navigation remains visible below the sticky header
            as user scrolls down, providing constant access to section pages.
            Default: False (unlike anchor nav which defaults to True).

        show_back_link (bool): Whether to display a back link to the parent
            page. Useful for indicating hierarchy and providing easy navigation
            back to parent section. Default: False.

        back_link_text (str | None): Display text for the back link button.
            Should clearly indicate where the link goes.
            Examples: "← Back to Products", "All Services", "← Documentation"

        back_link_url (str | None): Target URL for the back link. Should point
            to the parent page in the hierarchy.
            Examples: "/products/", "/services/", "/docs/"

    Example:
        Product category sub-navigation::

            # config/project/pages/products/cameras.yaml
            sections:
              - type: sub_navigation
                id: camera-nav
                content:
                  sticky: true
                  show_back_link: true
                  back_link_text: "← All Products"
                  back_link_url: "/products/"
                  items:
                    - label: "Camera Bodies"
                      url: "/products/cameras/bodies/"
                    - label: "Lenses"
                      url: "/products/cameras/lenses/"
                    - label: "Accessories"
                      url: "/products/cameras/accessories/"
                    - label: "Bundles"
                      url: "/products/cameras/bundles/"

    Example:
        Documentation sub-navigation with nested items::

            sections:
              - type: sub_navigation
                id: docs-nav
                content:
                  sticky: true
                  show_back_link: true
                  back_link_text: "← Documentation Home"
                  back_link_url: "/docs/"
                  items:
                    - label: "Getting Started"
                      url: "/docs/getting-started/"
                      children:
                        - label: "Installation"
                          url: "/docs/getting-started/installation/"
                        - label: "Quickstart"
                          url: "/docs/getting-started/quickstart/"
                    - label: "API Reference"
                      url: "/docs/api/"
                    - label: "Examples"
                      url: "/docs/examples/"
                    - label: "FAQ"
                      url: "/docs/faq/"

    Example:
        Minimal sub-navigation without back link::

            content:
              items:
                - label: "About"
                  url: "/company/about/"
                - label: "Team"
                  url: "/company/team/"
                - label: "Careers"
                  url: "/company/careers/"

    Visual Layout:
        - Appears below main header, above page content
        - Back link (if enabled) typically left-aligned
        - Navigation items centered or left-aligned
        - Active page item highlighted with different styling

    Sticky Behavior:
        When sticky=true:
        - Sticks below the main header when scrolling
        - Z-index ensures it layers correctly below header but above content
        - Smooth transition animation on scroll

    Best Practices:
        1. Use for section-specific navigation (3+ related pages)
        2. Enable sticky for long pages with frequent navigation
        3. Include back link for clear hierarchy indication
        4. Keep item labels concise (1-3 words)
        5. Highlight current page in navigation
        6. Order items logically (overview → details → specialized)
        7. Consider mobile collapsing for many items

    Accessibility:
        - Semantic nav element with descriptive aria-label
        - Current page indicated with aria-current="page"
        - Keyboard navigation fully supported
        - Focus visible on all interactive elements

    Responsive Behavior:
        - Desktop: Horizontal navigation bar
        - Tablet: May wrap to multiple rows
        - Mobile: Typically collapses to dropdown or hamburger menu

    See Also:
        - NavItemModel for navigation item structure
        - HeaderSectionContentModel for main site navigation
        - AnchorNavigationSectionContentModel for in-page navigation
    """

    items: list[NavItemModel] = Field(default_factory=list)
    sticky: bool = Field(default=False, description="Stick below header on scroll")
    show_back_link: bool = Field(default=False, description="Show a back link to parent page")
    back_link_text: str | None = None
    back_link_url: str | None = None
