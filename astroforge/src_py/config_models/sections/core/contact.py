"""Contact Section Models.

Contact sections for forms, contact details, and map embeds
to help users get in touch.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Comprehensive docstrings with Examples sections

Example:
    >>> form = ContactFormSectionContentModel(
    ...     form_title="Get in Touch",
    ...     success_message="Thank you!",
    ...     error_message="Oops!",
    ...     submit_button_text="Send"
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/ for components
"""

from ..base import BaseSectionContent


class ContactFormSectionContentModel(BaseSectionContent):
    """Contact form section for user inquiries and lead generation.

    Configures the contact form display, validation messages, and user experience.
    Forms are typically client-side rendered with progressive enhancement.

    Visual Layout:
        - Full-width or contained form
        - Standard fields: name, email, subject, message
        - Inline validation feedback
        - Loading states during submission
        - Success/error message overlays

    Schema.org mapping: ContactPage (when used on contact page)

    Variants:
        - default: Standard vertical form layout
        - compact: Reduced spacing, smaller fields
        - split: Form on left, contact details on right
        - modal: Can be used in modal/popup overlays

    Common Use Cases:
        - General contact/inquiry forms
        - Support request forms
        - Sales lead capture
        - Quote request forms
        - Partnership inquiries

    Attributes:
        form_title: Title above the form.
            Example: "Get in Touch", "Contact Our Team"
        form_subtitle: Subtitle/instructions to guide users.
            Example: "We'll respond within 24 hours"
        success_message: Message shown on successful submission (required).
            Should be encouraging and set expectations.
        error_message: Message shown on submission error (required).
            Should be helpful and suggest retry.
        submit_button_text: Text for the submit button (required).
            Examples: "Send Message", "Submit", "Contact Us"
        privacy_notice: Privacy policy notice text.
            Required for GDPR/privacy compliance.

    Example:
        Standard contact form::

            form = ContactFormSectionContentModel(
                form_title="Get in Touch",
                form_subtitle="We'll respond within 24 hours",
                success_message="Thank you! We'll be in touch soon.",
                error_message="Oops! Something went wrong. Please try again.",
                submit_button_text="Send Message",
                privacy_notice="We respect your privacy. See our privacy policy."
            )

        Sales inquiry form::

            form = ContactFormSectionContentModel(
                form_title="Request a Quote",
                form_subtitle="Tell us about your project",
                success_message="Quote request received! Our team will contact you within 2 business days.",
                error_message="Unable to submit. Please check your connection and try again.",
                submit_button_text="Request Quote",
                privacy_notice="Your information is secure and will only be used to contact you about your inquiry.",
                variant="split"
            )

    See Also:
        - ContactDetailsSectionContentModel for displaying contact info
        - templates_astro/src/components/sections/ContactForm.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for form configuration
    """

    form_title: str | None = None
    form_subtitle: str | None = None
    success_message: str
    error_message: str
    submit_button_text: str
    privacy_notice: str | None = None


class ContactDetailsSectionContentModel(BaseSectionContent):
    """Contact details section for displaying business contact information.

    Displays structured contact information with proper semantic markup
    and Schema.org structured data for SEO and local search optimization.

    Visual Layout:
        - Icon + text pairs for each contact method
        - Clickable links (mailto:, tel:, maps)
        - Responsive stacking on mobile
        - Optional icons for visual hierarchy

    Schema.org mapping: ContactPoint (for SEO and knowledge panels)

    Variants:
        - default: Vertical list with icons
        - horizontal: Horizontal row (footer style)
        - cards: Each contact method as a card
        - minimal: Text only, no icons

    Common Use Cases:
        - Contact page information display
        - Footer contact sections
        - Sidebar contact widgets
        - "Get in touch" sections

    Attributes:
        title: Section title.
            Examples: "Contact Information", "Reach Us", "Get in Touch"
        email: Contact email address (generates mailto: link).
            Example: "hello@example.com"
        phone: Contact phone number (generates tel: link).
            Example: "+1 (555) 123-4567"
        address: Physical address (generates maps link).
            Example: "123 Main St, San Francisco, CA 94102"

    Example:
        Basic contact details::

            details = ContactDetailsSectionContentModel(
                title="Contact Information",
                email="hello@example.com",
                phone="+1 (555) 123-4567",
                address="123 Main St, San Francisco, CA 94102"
            )

        Minimal contact details (sidebar)::

            details = ContactDetailsSectionContentModel(
                email="support@company.com",
                phone="+1 (555) 987-6543",
                variant="minimal"
            )

    See Also:
        - ContactFormSectionContentModel for contact forms
        - MapEmbedSectionContentModel for map integration
        - templates_astro/src/components/sections/ContactDetails.astro
    """

    title: str | None = None
    email: str | None = None
    phone: str | None = None
    address: str | None = None


class MapEmbedSectionContentModel(BaseSectionContent):
    """Map embed section for displaying interactive location maps.

    Embeds an interactive map showing a physical location with proper
    accessibility support and structured data for local SEO.

    Visual Layout:
        - Full-width or contained map embed
        - Interactive zoom, pan controls
        - Custom marker with business info
        - Mobile-friendly touch controls
        - Optional overlay with address/directions

    Schema.org mapping: Place with GeoCoordinates (for local SEO)

    Variants:
        - default: Standard embedded map
        - fullwidth: Edge-to-edge map
        - framed: Map with visible border/shadow
        - minimal: No chrome, map only

    Common Use Cases:
        - Office/store location pages
        - Event venue information
        - Service area visualization
        - Multi-location business pages

    Attributes:
        title: Section title.
            Examples: "Visit Our Office", "Find Us", "Location"
        map_description: Description for accessibility (screen readers).
            Default: "Location map will be displayed here."
        address: Physical address to display.
            Example: "123 Main St, San Francisco, CA 94102"
        latitude: GPS latitude coordinate.
            Example: 37.7749 (San Francisco)
        longitude: GPS longitude coordinate.
            Example: -122.4194 (San Francisco)
        zoom: Map zoom level (1-20).
            Examples: 10 (city), 15 (neighborhood), 18 (building)
        marker_title: Title for the map marker popup.
            Example: "Our Office", "Main Location"

    Example:
        Office location map::

            map_embed = MapEmbedSectionContentModel(
                title="Visit Our Office",
                address="123 Main St, San Francisco, CA 94102",
                latitude=37.7749,
                longitude=-122.4194,
                zoom=15,
                marker_title="ACME Corp Headquarters",
                map_description="Interactive map showing our office location in downtown San Francisco"
            )

        Event venue map (high zoom)::

            map_embed = MapEmbedSectionContentModel(
                title="Event Venue",
                address="Convention Center, Hall A",
                latitude=37.7849,
                longitude=-122.4020,
                zoom=18,
                marker_title="Tech Conference 2026",
                variant="fullwidth"
            )

    See Also:
        - ContactDetailsSectionContentModel for contact info
        - templates_astro/src/components/sections/MapEmbed.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for map provider setup
    """

    title: str | None = None
    map_description: str | None = "Location map will be displayed here."
    address: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    zoom: int | None = None
    marker_title: str | None = None
