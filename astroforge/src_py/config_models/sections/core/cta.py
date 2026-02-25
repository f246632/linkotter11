"""Call-to-Action Banner Section Models.

CTA banners are prominent sections encouraging users to take action,
typically placed at strategic points throughout pages.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[ButtonModel]
    - Comprehensive docstrings with Examples sections

Example:
    >>> cta = CallToActionBannerSectionContentModel(
    ...     headline="Ready to Get Started?",
    ...     button=ButtonModel(text="Sign Up", url="/signup", style="primary")
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/CallToActionBanner.astro for component
"""

from pydantic import Field

from ...common import ButtonModel
from ..base import BaseSectionContent


class CallToActionBannerSectionContentModel(BaseSectionContent):
    """Call-to-action banner section for conversion-focused messaging.

    A prominent banner section designed to encourage users to take a specific action.
    Typically placed at strategic points throughout pages (between sections, at page end).

    Visual Layout:
        - Full-width banner with padding
        - Centered or split layout options
        - Single or dual CTA buttons
        - Optional decorative icon
        - Responsive stacking on mobile

    Schema.org mapping: None (promotional/structural element)

    Variants:
        - default: Standard CTA banner with light background
        - gradient: Gradient background (ideal for premium/enterprise positioning)
        - dark: Dark background with light text (high contrast)
        - centered: Centered text with full-width background
        - split: Two-column layout with text left, image/visual right
        - minimal: Reduced padding, compact design

    Common Use Cases:
        - Newsletter signup prompts
        - Free trial conversions
        - Product demo requests
        - Contact sales buttons
        - Download/resource offers
        - Event registration

    Attributes:
        title: Banner title (primary message).
        headline: Alias for title (either can be used).
        text: Supporting text/description explaining the offer or benefit.
        button: Single CTA button.
        buttons: Alternative: list of CTA buttons (primary + secondary actions).
        background_color: Background color theme.
            Examples: 'gradient', 'dark', '#1a1a2e', 'rgba(26,26,46,0.95)'
        icon: Optional icon to display.
            Examples: 'rocket', 'star', 'gift', 'bell'

    Example:
        Simple CTA banner with gradient::

            cta = CallToActionBannerSectionContentModel(
                headline="Ready to Get Started?",
                text="Join thousands of happy customers today",
                button=ButtonModel(text="Sign Up Free", url="/signup", style="primary"),
                variant="gradient"
            )

        Multi-button CTA with dark background::

            cta = CallToActionBannerSectionContentModel(
                title="Transform Your Workflow",
                text="Automate repetitive tasks and focus on what matters",
                buttons=[
                    ButtonModel(text="Start Trial", url="/trial", style="primary"),
                    ButtonModel(text="See Pricing", url="/pricing", style="secondary")
                ],
                background_color="dark",
                variant="dark"
            )

        Newsletter signup CTA::

            cta = CallToActionBannerSectionContentModel(
                headline="Stay Updated",
                text="Get weekly tips and insights delivered to your inbox",
                button=ButtonModel(text="Subscribe", url="/newsletter", style="primary"),
                icon="mail",
                variant="minimal"
            )

    See Also:
        - ButtonModel in common.py for button configuration
        - templates_astro/src/components/sections/CallToActionBanner.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for placement strategies
    """

    title: str | None = None
    headline: str | None = None
    text: str | None = None
    button: ButtonModel | None = None
    buttons: list[ButtonModel] | None = None

    background_color: str | None = Field(
        default=None, description="Background color: 'gradient', 'dark', or CSS color"
    )

    icon: str | None = Field(default=None, description="Icon identifier to display with CTA")
