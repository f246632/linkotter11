"""Feature Grid Section Models.

Feature grids display product/service features in responsive grid layouts
with optional icons, images, and calls to action.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[FeatureModel], list[str]
    - Comprehensive docstrings with Examples sections

Example:
    >>> grid = FeatureGridSectionContentModel(
    ...     title="Powerful Features",
    ...     features=[
    ...         FeatureModel(name="Fast", description="Lightning speed", icon="zap")
    ...     ]
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/FeatureGrid.astro for component
"""

from typing import Literal

from pydantic import Field

from ..base import BaseSectionContent, StrictModel


class FeatureModel(StrictModel):
    """Individual feature item for feature grids.

    Represents a single feature/benefit with optional icon, image, and link.
    Can be used in icon-based grids or card-based product showcases.

    Attributes:
        name: Feature name/title (required).
        description: Feature description text (required).
        icon: Icon identifier.
            Examples: "check", "star", "shield", "zap"
        image_src: Optional image for card-style features.
        image_alt: Alt text for image.
        url: Optional URL to link this feature to.
            Example: "/blog/category/web-development"
        cta_text: Call-to-action button text (for card variant).
        cta_url: Call-to-action button URL (for card variant).
        tags: Tags for this feature (for opportunity detection).
        salesFunnelLevel: Override section's funnel level for this specific feature.
            1=decision, 2=consideration, 3=awareness
        salesFunnelId: Funnel identifier.
            Examples: "web", "seo". If not set, uses first tag.
        badge_text: Override badge text (displayed when show_badges=true on grid).

    Example:
        Icon-based feature::

            feature = FeatureModel(
                name="Lightning Fast",
                description="Sub-second page loads with optimized builds",
                icon="zap",
                tags=["performance", "speed"],
                salesFunnelLevel=3
            )

        Card-style feature with CTA::

            feature = FeatureModel(
                name="SEO Optimization",
                description="Built-in SEO best practices",
                image_src="/images/seo-feature.jpg",
                image_alt="SEO dashboard screenshot",
                cta_text="Learn More",
                cta_url="/blog/category/seo",
                salesFunnelId="seo"
            )
    """

    name: str
    description: str
    icon: str | None = None

    image_src: str | None = Field(default=None, description="Image source for card-style features")

    image_alt: str | None = Field(default=None, description="Alt text for feature image")

    url: str | None = Field(
        default=None, description="URL to link this feature to (e.g., related blog category)"
    )

    cta_text: str | None = Field(default=None, description="Call-to-action button text")

    cta_url: str | None = Field(default=None, description="Call-to-action button URL")

    tags: list[str] = Field(
        default_factory=list, description="Tags for this feature (for opportunity detection)"
    )

    salesFunnelLevel: Literal[1, 2, 3] | None = Field(
        default=None,
        description="Override section's funnel level for this feature (1=decision, 2=consideration, 3=awareness)",
    )

    salesFunnelId: str | None = Field(
        default=None, description="Funnel chain identifier. If not set, derived from first tag."
    )

    badge_text: str | None = Field(
        default=None, description="Override badge text (displayed when show_badges=true on grid)"
    )


class FeatureGridSectionContentModel(BaseSectionContent):
    """Feature grid section for displaying product/service features.

    Displays features in a responsive grid layout with optional icons,
    ideal for showcasing product benefits, service offerings, or key features.

    Visual Layout:
        - Responsive grid (2-4 columns on desktop)
        - Icon or image above each feature
        - Feature name as heading
        - Description text below
        - Optional CTA buttons per feature
        - Equal-height cards (when variant=cards)
        - Mobile: single column stack

    Schema.org mapping: ItemList of Thing

    Variants:
        - default: Icon-based feature cards
        - cards: Image-based product/service cards
        - list: Vertical list layout
        - compact: Smaller cards for dense display

    Attributes:
        super_title: Small text above the main title.
        title: Section title (required).
        features: List of features to display.
        columns: Number of columns (2, 3, 4) - auto-responsive if not set.
        show_icons: Whether to show icons (default true for default variant).
        show_badges: Show salesFunnelId/badge_text as visual badges on feature cards.

    Example:
        Icon-based feature grid::

            grid = FeatureGridSectionContentModel(
                super_title="Why Choose Us",
                title="Powerful Features",
                features=[
                    FeatureModel(name="Fast", description="Lightning speed", icon="zap"),
                    FeatureModel(name="Secure", description="Bank-level security", icon="shield"),
                    FeatureModel(name="Scalable", description="Grows with you", icon="trending-up")
                ],
                columns=3,
                variant="default"
            )

        Card-based product grid with badges::

            grid = FeatureGridSectionContentModel(
                title="Our Services",
                features=[
                    FeatureModel(
                        name="Web Development",
                        description="Custom web apps",
                        image_src="/services/web.jpg",
                        salesFunnelId="web",
                        cta_text="Learn More",
                        cta_url="/services/web"
                    )
                ],
                variant="cards",
                show_badges=True
            )
    """

    super_title: str | None = None
    title: str
    features: list[FeatureModel] = Field(default_factory=list)

    columns: Literal[2, 3, 4] | None = Field(
        default=None, description="Number of columns in grid (responsive if not set)"
    )

    show_icons: bool | None = Field(
        default=True, description="Whether to show icons on feature cards"
    )

    show_badges: bool | None = Field(
        default=False, description="Show salesFunnelId/badge_text as visual badges on feature cards"
    )
