"""Hero Section Models.

Hero sections are typically the first thing visitors see on a page,
containing the main headline, supporting text, and calls to action.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[ButtonModel], list[str]
    - Comprehensive docstrings with Examples sections

Example:
    >>> hero = HeroSectionContentModel(
    ...     headline="Welcome to ASTROFORGE",
    ...     subheadline="Build static sites with ease",
    ...     variant="gradient"
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/Hero.astro for component
"""

from typing import Literal

from pydantic import Field

from ...common import ButtonModel
from ..base import BaseSectionContent, StrictModel


class HeroStatModel(StrictModel):
    """Individual statistic for hero section stats bar.

    Used to display quantitative metrics in enterprise-style hero sections,
    such as customer count, uptime percentage, or revenue growth.

    Attributes:
        value: The statistic value (number or formatted string).
            Examples: "10,000", "99.9", "500"
        label: Label describing the statistic.
            Examples: "Happy Customers", "Uptime", "Projects Completed"
        prefix: Prefix displayed before value.
            Examples: "$", ">", "~"
        suffix: Suffix displayed after value.
            Examples: "%", "+", "K", "M"

    Example:
        >>> stat = HeroStatModel(
        ...     value="10,000",
        ...     label="Happy Customers",
        ...     prefix=">",
        ...     suffix="+"
        ... )
        >>> # Renders as: ">10,000+ Happy Customers"
    """

    value: str
    label: str
    prefix: str | None = None
    suffix: str | None = None


class HeroSectionContentModel(BaseSectionContent):
    """Hero section content model for main landing sections.

    The hero section is typically the first thing visitors see on a page.
    It contains the main headline, supporting text, and calls to action.

    Visual Layout:
        - Full-width or contained section
        - Large, prominent headline (H1)
        - Supporting subheadline text
        - Primary and secondary CTA buttons
        - Optional background image/video
        - Optional stats bar (enterprise variant)
        - Responsive typography scaling
        - Mobile: stacked layout, reduced padding

    Schema.org mapping: None (structural element)

    Variants:
        - default: Standard centered hero with light gradient background
        - split: Two-column layout with image on one side
        - enterprise: Light background with stats bar (enterprise style)
        - minimal: Reduced padding, smaller text
        - video: Full-width background video with overlay
        - showcase: Product screenshot/mockup showcase with floating image
        - gradient: Gradient text effect on headline
        - dark: Dark themed hero with light text

    Attributes:
        headline: Main headline text (required).
        subheadline: Supporting text below the headline.
        buttons: List of CTA buttons.
        image_src: Background or featured image path.
        image_alt: Alt text for the image (required for accessibility).
        stats: Array of statistics to display (for enterprise variant).
        background_color: CSS color for background.
            Examples: "dark", "gradient", "#1a1a2e"
        layout: Content layout arrangement.
        video_src: Video source URL for video variant (MP4/WebM).
        video_poster: Poster image for video (shown while loading).
        badge_text: Optional badge/tag above headline.
        badge_icon: Icon identifier for the badge.

    Example:
        Standard hero with CTA::

            hero = HeroSectionContentModel(
                headline="Build Static Sites with Ease",
                subheadline="ASTROFORGE powers fast, SEO-friendly websites",
                buttons=[
                    ButtonModel(text="Get Started", url="/docs", style="primary"),
                    ButtonModel(text="View Demo", url="/demo", style="secondary")
                ],
                variant="gradient"
            )

        Enterprise hero with stats::

            hero = HeroSectionContentModel(
                headline="Trusted by Industry Leaders",
                subheadline="Deploy with confidence",
                stats=[
                    HeroStatModel(value="10,000", label="Sites Generated", suffix="+"),
                    HeroStatModel(value="99.9", label="Uptime", suffix="%")
                ],
                layout="enterprise"
            )
    """

    headline: str
    subheadline: str | None = None
    buttons: list[ButtonModel] = Field(default_factory=list)
    image_src: str | None = None
    image_alt: str | None = None

    stats: list[HeroStatModel] = Field(
        default_factory=list,
        description="Statistics to display in hero (for enterprise/stats variant)",
    )

    background_color: str | None = Field(
        default=None, description="Background color theme: 'dark', 'gradient', or CSS color"
    )

    layout: (
        Literal[
            "default", "centered", "split", "enterprise", "video", "showcase", "gradient", "dark"
        ]
        | None
    ) = Field(default="default", description="Content layout arrangement")

    video_src: str | None = Field(
        default=None, description="Video source URL for video variant (MP4/WebM)"
    )

    video_poster: str | None = Field(
        default=None, description="Poster image for video (shown while loading)"
    )

    badge_text: str | None = Field(
        default=None, description="Optional badge/tag text above headline"
    )

    badge_icon: str | None = Field(default=None, description="Icon identifier for the badge")
