"""Core Section Models Package.

Most commonly used section content models that form the foundation of
most website pages in the ASTROFORGE static site generation framework.

This package contains 7 essential section types covering the majority
of common website needs: landing pages, about pages, contact pages,
team pages, and content pages.

Architecture:
    Each section model:
    - Inherits from BaseSectionContent
    - Includes variant support for different visual styles
    - Has proper Schema.org mappings for SEO
    - Contains comprehensive docstrings with examples
    - Uses Python 3.14+ modern syntax

Submodules:
    - hero: Hero/banner sections for page headers with CTAs
    - features: Feature grid sections displaying product/service benefits
    - testimonials: Testimonial slider sections for social proof
    - cta: Call-to-action banner sections for conversions
    - page_content: Page headers, rich text content, FAQ sections
    - team: Team showcase sections with member profiles
    - contact: Contact forms, details display, and map embeds

Section Type Selection Guide:
    | Page Type | Recommended Sections |
    |-----------|---------------------|
    | Homepage | Hero → Features → Testimonials → CTA |
    | About | PageHeader → RichTextContent → Team → CTA |
    | Contact | PageHeader → ContactForm → ContactDetails → MapEmbed |
    | Service | Hero → Features → FAQ → CTA |
    | Team | PageHeader → TeamShowcase |
    | Blog Post | PageHeader → RichTextContent → CTA |

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[ButtonModel], list[str]
    - Comprehensive docstrings with Examples sections
    - Type-safe Literal usage for variant validation
    - Field descriptions with Pydantic Field()

Common Patterns:
    All section models support:
    - variant: Visual style variation (default, minimal, etc.)
    - Schema.org structured data where applicable
    - Responsive design considerations
    - Accessibility attributes

Example:
    Building a homepage configuration::

        from src_py.config_models.sections.core import (
            HeroSectionContentModel,
            FeatureGridSectionContentModel,
            TestimonialSliderSectionContentModel,
            CallToActionBannerSectionContentModel,
        )
        from src_py.config_models.common import ButtonModel

        # Hero section
        hero = HeroSectionContentModel(
            headline="Welcome to ASTROFORGE",
            subheadline="Build static sites with ease",
            buttons=[
                ButtonModel(text="Get Started", url="/docs", style="primary"),
                ButtonModel(text="View Demo", url="/demo", style="secondary")
            ],
            variant="gradient"
        )

        # Features section
        features = FeatureGridSectionContentModel(
            title="Powerful Features",
            features=[
                FeatureModel(
                    name="Lightning Fast",
                    description="Sub-second page loads",
                    icon="zap"
                ),
                FeatureModel(
                    name="SEO Optimized",
                    description="Built-in best practices",
                    icon="search"
                )
            ],
            columns=3
        )

        # Testimonials section
        testimonials = TestimonialSliderSectionContentModel(
            title="What Our Customers Say",
            testimonials=[
                TestimonialModel(
                    quote="Amazing product!",
                    author_name="John Smith",
                    author_title="CEO"
                )
            ]
        )

        # CTA section
        cta = CallToActionBannerSectionContentModel(
            headline="Ready to Get Started?",
            button=ButtonModel(text="Sign Up Free", url="/signup"),
            variant="gradient"
        )

Schema.org Coverage:
    Sections with structured data support:
    - HeroSectionContentModel: None (structural)
    - FeatureGridSectionContentModel: ItemList of Thing
    - TestimonialSliderSectionContentModel: Review aggregate
    - CallToActionBannerSectionContentModel: None (promotional)
    - PageHeaderSectionContentModel: None (navigational)
    - RichTextContentSectionContentModel: Article/WebPageElement
    - FAQSectionContentModel: FAQPage (enables rich snippets)
    - TeamShowcaseSectionContentModel: Organization with Person array
    - ContactFormSectionContentModel: ContactPage
    - ContactDetailsSectionContentModel: ContactPoint
    - MapEmbedSectionContentModel: Place with GeoCoordinates

Astro Component Mapping:
    Each model maps to a component in templates_astro/src/components/sections/:
    - HeroSectionContentModel → Hero.astro
    - FeatureGridSectionContentModel → FeatureGrid.astro
    - TestimonialSliderSectionContentModel → TestimonialSlider.astro
    - CallToActionBannerSectionContentModel → CallToActionBanner.astro
    - PageHeaderSectionContentModel → PageHeader.astro
    - RichTextContentSectionContentModel → RichTextContent.astro
    - FAQSectionContentModel → FAQ.astro
    - TeamShowcaseSectionContentModel → TeamShowcase.astro
    - ContactFormSectionContentModel → ContactForm.astro
    - ContactDetailsSectionContentModel → ContactDetails.astro
    - MapEmbedSectionContentModel → MapEmbed.astro

Module Exports
==============

All core section models are exported from this module for convenient importing.
The __all__ list below includes all 17+ exported models organized by category.

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md for development
    - templates_astro/src/components/sections/ for component implementations
    - src_py/config_models/sections/base.py for BaseSectionContent
    - src_py/config_models/common.py for shared models (ButtonModel, etc.)
"""

# Hero sections
# Contact sections
from .contact import (
    ContactDetailsSectionContentModel,
    ContactFormSectionContentModel,
    MapEmbedSectionContentModel,
)

# CTA sections
from .cta import (
    CallToActionBannerSectionContentModel,
)

# Feature sections
from .features import (
    FeatureGridSectionContentModel,
    FeatureModel,
)
from .hero import (
    HeroSectionContentModel,
    HeroStatModel,
)

# Page content sections
from .page_content import (
    FAQSectionContentModel,
    PageHeaderSectionContentModel,
    RichTextContentSectionContentModel,
)

# Team sections
from .team import (
    TeamMemberModel,
    TeamMemberSocialLinkModel,
    TeamShowcaseSectionContentModel,
)

# Testimonial sections
from .testimonials import (
    TestimonialModel,
    TestimonialSliderSectionContentModel,
)

__all__ = [
    # Hero
    "HeroStatModel",
    "HeroSectionContentModel",
    # Features
    "FeatureModel",
    "FeatureGridSectionContentModel",
    # Testimonials
    "TestimonialModel",
    "TestimonialSliderSectionContentModel",
    # CTA
    "CallToActionBannerSectionContentModel",
    # Page content
    "PageHeaderSectionContentModel",
    "RichTextContentSectionContentModel",
    "FAQSectionContentModel",
    # Team
    "TeamMemberSocialLinkModel",
    "TeamMemberModel",
    "TeamShowcaseSectionContentModel",
    # Contact
    "ContactFormSectionContentModel",
    "ContactDetailsSectionContentModel",
    "MapEmbedSectionContentModel",
]
