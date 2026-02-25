"""Engagement Section Models Package.

This package provides Pydantic models for user engagement and conversion-focused
website sections. These sections are designed to build trust, capture leads,
and showcase social proof through statistics, testimonials, and credibility signals.

The engagement sections support:
    - Lead capture (newsletter signups, lead magnets)
    - Social proof (statistics, logos, trust badges)
    - Enterprise credibility (industry verticals, certifications)
    - Feature showcasing (alternating layouts, visual demonstrations)

All models generate SEO-optimized markup and can include Schema.org structured
data where applicable (Organization, ItemList types).

Submodules:
    stats: Key performance indicators and metrics displays
        - StatsCounterSectionContentModel: Animated statistics with icons
        - Supports multiple layout variants (inline, grid, cards, compact)

    social: User interaction and lead generation elements
        - NewsletterSignupSectionContentModel: Email capture forms
        - LeadMagnetSectionContentModel: Content offers and downloads
        - AnnouncementBannerSectionContentModel: Dismissible top notifications

    showcase: Visual content presentation sections
        - IntroSectionContentModel: Introduction text with media
        - LogoCloudSectionContentModel: Client/partner logo grids
        - FeatureShowcaseSectionContentModel: Alternating feature layouts

    enterprise: B2B credibility and product showcases
        - IndustryGridSectionContentModel: Vertical market categories
        - TrustBadgesSectionContentModel: Certifications and awards
        - ToolShowcaseSectionContentModel: Development tools with features

Example:
    Import engagement section models for use in page configurations::

        from config_models.sections.engagement import (
            NewsletterSignupSectionContentModel,
            StatsCounterSectionContentModel,
            LogoCloudSectionContentModel,
        )

        # Define a newsletter section
        newsletter = NewsletterSignupSectionContentModel(
            title="Stay Updated",
            subtitle="Get weekly insights delivered to your inbox",
            button_text="Subscribe Now"
        )

Schema.org Integration:
    Some engagement sections generate structured data:
        - LogoCloudSectionContentModel → Organization[] (when URLs provided)
        - IndustryGridSectionContentModel → ItemList
        - ToolShowcaseSectionContentModel → SoftwareApplication collection

Python Version:
    Requires Python 3.14.2+ for modern type hints (str | None, list[T])
    Uses Literal types for variant and layout options

Engagement Strategy Integration
================================

The engagement sections support the sales funnel model (see BaseSectionContent):

| Funnel Level | Sections | Purpose |
|--------------|----------|---------|
| **Awareness** | Stats, LogoCloud, Intro | Build brand recognition |
| **Consideration** | Features, FeatureShowcase, Industry | Demonstrate value |
| **Decision** | Newsletter, LeadMagnet, TrustBadges | Capture leads/action |

Each section can be tagged with salesFunnelLevel (1, 2, or 3) and linked
to other funnel steps via salesFunnelId for tracking conversion paths.

Layout and Variant Options
===========================

Most engagement sections support multiple layout variants:

Stats Counter Variants:
    - inline: Horizontal stats in a row
    - grid: 2x2 or 3x3 grid layout
    - cards: Individual stat cards with shadows
    - compact: Minimal styling, text-only

Logo Cloud Variants:
    - grid: Standard grid layout
    - carousel: Scrolling carousel (with controls)
    - minimal: Simple horizontal list

Feature Showcase Variants:
    - alternating: Image-text, alternating sides
    - card-based: Individual feature cards
    - timeline: Vertical timeline progression

Conversion Optimization
========================

Engagement sections are designed to maximize conversions:

Lead Capture:
    - Newsletter signup with single-field (email)
    - Lead magnet with gated content offers
    - Multiple CTA options for A/B testing

Social Proof:
    - Stats demonstrating scale/popularity
    - Logo clouds showing trusted clients
    - Trust badges showing certifications
    - Feature showcases highlighting benefits

Mobile Optimization:
    - Responsive grid layouts
    - Touch-friendly interactions
    - Fast-loading images and optimized assets
    - Readable text on all screen sizes

Schema.org and Accessibility
=============================

Engagement sections prioritize:
    - Semantic HTML structure
    - ARIA labels for interactive elements
    - Keyboard navigation support
    - Screen reader compatibility
    - Structured data where applicable (Organization, ItemList)

Module Substructure
====================

stats.py: Performance indicators and metrics
    - StatItemModel: Single stat with icon, label, value
    - StatsCounterSectionContentModel: Collection of metrics

social.py: User interaction and lead capture
    - NewsletterSignupSectionContentModel: Email subscription
    - LeadMagnetSectionContentModel: Content offer/download
    - AnnouncementBannerSectionContentModel: Dismissible notification

showcase.py: Visual content presentation
    - IntroSectionContentModel: Hero-like intro with media
    - LogoItemModel: Individual partner/client logo
    - LogoCloudSectionContentModel: Grid of logos
    - FeatureShowcaseItemModel: Single feature with image
    - FeatureShowcaseSectionContentModel: Multiple features

enterprise.py: B2B credibility
    - IndustryItemModel: Industry vertical/category
    - IndustryGridSectionContentModel: Industry selector
    - TrustBadgeModel: Certification/award badge
    - TrustBadgesSectionContentModel: Badge collection
    - ToolItemModel: Development tool or platform
    - ToolShowcaseSectionContentModel: Tool/platform grid

Module Exports
==============

All engagement models are exported from this module for convenient importing.
The __all__ list below includes 12+ models organized by category:
- Stats models (2)
- Social/lead capture models (3)
- Showcase models (5)
- Enterprise/B2B models (6)

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ - Creating engagement sections
    - src_py/config_models/sections/core/ - Hero, CTA, and contact sections
    - src_py/config_models/sections/schema_rich/ - Sections with comprehensive Schema.org
    - src_py/config_models/sections/content/ - Article, blog, and editorial sections
    - templates_astro/src/components/sections/ - Engagement component implementations
"""

from .enterprise import (
    IndustryGridSectionContentModel,
    IndustryItemModel,
    ToolItemModel,
    ToolShowcaseSectionContentModel,
    TrustBadgeModel,
    TrustBadgesSectionContentModel,
)
from .showcase import (
    FeatureShowcaseItemModel,
    FeatureShowcaseSectionContentModel,
    IntroSectionContentModel,
    LogoCloudSectionContentModel,
    LogoItemModel,
)
from .social import (
    AnnouncementBannerSectionContentModel,
    LeadMagnetSectionContentModel,
    NewsletterSignupSectionContentModel,
)
from .stats import (
    StatItemModel,
    StatsCounterSectionContentModel,
)

__all__ = [
    # Stats
    "StatItemModel",
    "StatsCounterSectionContentModel",
    # Social
    "NewsletterSignupSectionContentModel",
    "LeadMagnetSectionContentModel",
    "AnnouncementBannerSectionContentModel",
    # Showcase
    "IntroSectionContentModel",
    "LogoItemModel",
    "LogoCloudSectionContentModel",
    "FeatureShowcaseItemModel",
    "FeatureShowcaseSectionContentModel",
    # Enterprise
    "IndustryItemModel",
    "IndustryGridSectionContentModel",
    "TrustBadgeModel",
    "TrustBadgesSectionContentModel",
    "ToolItemModel",
    "ToolShowcaseSectionContentModel",
]
