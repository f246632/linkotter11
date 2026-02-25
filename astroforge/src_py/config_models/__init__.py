"""Configuration Models Package - Type-Safe ASTROFORGE Data Validation.

This package provides 100+ Pydantic models that enforce strict validation on all
ASTROFORGE configuration files. It is the foundation of the entire framework,
ensuring that configuration errors are caught at validation time rather than
during rendering.

Core Philosophy
===============

ASTROFORGE uses type-safe configuration models to:

1. **Validate Early**: All YAML is validated against Pydantic models before
   processing. Invalid configs fail fast with clear error messages.

2. **Enable IDE Support**: Models provide full autocomplete and type hints in
   supported editors, preventing typos and mistakes.

3. **Document Structure**: Each model is a living document of what configuration
   fields are valid, their types, and their purposes.

4. **Enforce Consistency**: With extra='forbid', typos and unknown fields are
   caught immediately.

Package Organization
====================

common: Shared Data Structures
    Models used across multiple configuration layers:
    - LanguageModel: Multilingual string dict (en, es, fr, etc.)
    - ButtonModel: CTA button with text, URL, and styling
    - FAQItemModel: FAQ question/answer pair
    - UsedForAnalyticsModel: Tracking configuration
    - HTMLAttributesModel: Custom HTML attributes

site: Site-Wide Configuration
    All models for global site settings:
    - SiteConfigModel: Root configuration aggregating all sub-models
    - GlobalNavbarCTAConfig: Global CTA button with per-page overrides
    - Navigation models (NavLinkItemConfig, etc.)
    - Social media profiles and Schema.org identity
    - Footer and newsletter configuration
    - Astro build defaults

page: Page Configuration
    Models for individual page settings:
    - PageConfigFileStructure: Single page YAML schema
    - PageLangContentModel: Multilingual page content
    - Section array with discriminated union validation
    - SEO, canonical URL, and metadata fields

sections: Page Section Models (Core Architecture)
    50+ specialized section types organized by category:

    Core Sections (7 essentials):
        - HeroSectionContentModel: Hero banner with CTA
        - FeatureGridSectionContentModel: Feature showcase
        - TestimonialSliderSectionContentModel: Social proof
        - CallToActionBannerSectionContentModel: CTA banner
        - PageHeaderSectionContentModel: Page title/intro
        - RichTextContentSectionContentModel: Article content
        - FAQSectionContentModel: FAQ with Schema.org support

    Commerce Sections (4 types):
        - PricingTableSectionContentModel: Pricing plans
        - PricingSectionContentModel: Simple pricing
        - ServiceGridSectionContentModel: Service offerings
        - ProductShowcaseSectionContentModel: Product display

    Content Sections (7 types):
        - BlogListingSectionContentModel: Blog posts
        - PortfolioGridSectionContentModel: Portfolio items
        - ImageGallerySectionContentModel: Image galleries
        - VideoEmbedSectionContentModel: Video embeds
        - TimelineSectionContentModel: Timeline display
        - AccordionSectionContentModel: Collapsible content
        - TabsSectionContentModel: Tab navigation

    Navigation Sections (7 types):
        - BreadcrumbsSectionContentModel: Breadcrumb trails
        - HeaderSectionContentModel: Site header
        - FooterSectionContentModel: Site footer
        - SocialLinksSectionContentModel: Social profiles
        - AnchorNavigationSectionContentModel: Page anchors
        - SubNavigationSectionContentModel: Sub-menus

    Venue Sections (3 types):
        - MenuDisplaySectionContentModel: Restaurant menus
        - ClassScheduleSectionContentModel: Class schedules
        - HoursDisplaySectionContentModel: Business hours

    Schema.org Rich Sections (6 types):
        - CourseListingSectionContentModel: Courses
        - BookShowcaseSectionContentModel: Books
        - EventListingSectionContentModel: Events
        - SoftwareShowcaseSectionContentModel: Software
        - RecipeShowcaseSectionContentModel: Recipes
        - JobListingSectionContentModel: Job postings

    Engagement Sections (8 types):
        - StatsCounterSectionContentModel: Statistics
        - LogoCloudSectionContentModel: Logo display
        - NewsletterSignupSectionContentModel: Newsletter
        - LeadMagnetSectionContentModel: Lead capture
        - AnnouncementBannerSectionContentModel: Announcements
        - FeatureShowcaseSectionContentModel: Features
        - TrustBadgesSectionContentModel: Trust badges
        - ToolShowcaseSectionContentModel: Tool listings

    Recommendation Sections (3 types):
        - CollectionTagsDisplaySectionContentModel: Tag cloud
        - RelatedContentSectionContentModel: Related posts
        - RelatedPagesSectionContentModel: Related pages

    Main Section System:
        - SectionModel: Wrapper with type discrimination
        - SectionContentType: Union of all 50+ section types
        - BaseSectionContent: Base class for all sections
        - TYPE_TO_CONTENT_MODEL_MAP: Type string → model mapping

collections: Collection and Blog Models
    Models for content collections:
    - CollectionConfigModel: Collection page configuration
    - BlogPostModel: Blog post with metadata
    - BlogPostLangContentModel: Multilingual blog post
    - AuthorModel: Author profile
    - AuthorLangContentModel: Multilingual author

Key Features
============

1. **Type Safety**
   - Pydantic v2 with field-level validation
   - Python 3.14.2 modern syntax
   - Discriminated unions for section types
   - Strict validation (extra='forbid')

2. **Multilingual Support**
   - LanguageModel: dict[str, str] for all text fields
   - Automatic hreflang generation
   - Per-page language overrides

3. **Schema.org Integration**
   - Built-in structured data for 20+ section types
   - Automatic JSON-LD generation
   - Google rich results enabled

4. **Comprehensive Documentation**
   - Every model has a detailed docstring
   - Examples in most major models
   - Field descriptions via Pydantic Field()

5. **IDE Support**
   - Full autocomplete in VS Code, PyCharm, etc.
   - Type hints for all fields
   - Hover documentation

Usage Patterns
==============

Import all models::

    from src_py.config_models import *

Import specific model categories::

    from src_py.config_models.site import SiteConfigModel
    from src_py.config_models.page import PageConfigFileStructure
    from src_py.config_models.sections import SectionModel
    from src_py.config_models.collections import BlogPostModel

Validate YAML configuration::

    import yaml
    from src_py.config_models.site import SiteConfigModel

    with open('config/my-site/site_config.yaml') as f:
        data = yaml.safe_load(f)
        config = SiteConfigModel.model_validate(data)
        # Fully typed config object ready to use

Create configuration programmatically::

    from src_py.config_models.sections import (
        SectionModel,
        HeroSectionContentModel,
    )
    from src_py.config_models.common import ButtonModel

    section = SectionModel(
        type='hero',
        id='main-hero',
        content=HeroSectionContentModel(
            headline='Welcome to ASTROFORGE',
            buttons=[
                ButtonModel(
                    text='Get Started',
                    url='/docs',
                    style='primary'
                )
            ]
        )
    )
    print(section.model_dump_json(indent=2))

Handle validation errors::

    from pydantic import ValidationError
    from src_py.config_models.site import SiteConfigModel

    try:
        config = SiteConfigModel.model_validate(invalid_data)
    except ValidationError as e:
        # e.errors() contains detailed field-level errors
        for error in e.errors():
            print(f"Field: {error['loc']}")
            print(f"Error: {error['msg']}")

Architecture Decision Records
=============================

Related ADRs explaining design decisions:

- ADR-003-typed-sections.md: Why discriminated unions for sections
- ADR-004-universal-collection-handling.md: Collection configuration
- ADR-005-url-flattening.md: URL structure and slug management

Examples and Documentation
===========================

Configuration creation guides:
- PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/

Development standards:
- PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md

Best practices:
- PROJECT-INTERNAL/GUIDES/PATTERNS.md

Validation Testing
==================

Test that your YAML validates::

    just test-pydantic-sync       # Test config/model field sync
    just test-all-configs         # Combined validation tests
    just validate <project>       # Validate specific project

Module Exports
==============

All models are exported from this module for convenient importing.
See __all__ list below for complete list of 100+ exported models.

Python Version
==============

Requires Python 3.14.2+ for:
- Modern type hints without quotes (PEP 649)
- Union syntax with | operator
- Generic syntax without string literals

See Also
========

- src_py/generator/ for site generation logic
- src_py/mcp_server/ for MCP server exposing models
- templates_astro/src/components/sections/ for Astro components
- config/ for example YAML configurations
"""

from .collections import (
    AuthorLangContentModel,
    AuthorModel,
    BlogPostLangContentModel,
    BlogPostModel,
    CollectionConfigModel,
)
from .common import ButtonModel, FAQItemModel, LanguageModel
from .page import PageConfigFileStructure, PageLangContentModel
from .sections import (
    CallToActionBannerSectionContentModel,
    ContactDetailsSectionContentModel,
    ContactFormSectionContentModel,
    FAQSectionContentModel,
    FeatureGridSectionContentModel,
    FeatureModel,
    HeroSectionContentModel,
    LeadMagnetSectionContentModel,
    MapEmbedSectionContentModel,
    PageHeaderSectionContentModel,
    RelatedPagesSectionContentModel,
    RichTextContentSectionContentModel,
    SectionContentType,
    SectionModel,
    TeamMemberModel,
    TeamShowcaseSectionContentModel,
    TestimonialModel,
    TestimonialSliderSectionContentModel,
)
from .site import (
    AstroConfigDefaultsModel,
    CTAOverrideOption,
    FooterConfigModel,
    GlobalNavbarCTAConfig,
    NavbarCTAOverrideItem,
    NavLinkEntry,
    NavLinkItemConfig,
    NewsletterConfigModel,
    SchemaOrgIdentityModel,
    SiteConfigModel,
    SocialProfilesModel,
    WebSiteSchemaConfigModel,
)

__all__ = [
    "LanguageModel",
    "ButtonModel",
    "FAQItemModel",
    "SectionModel",
    "SectionContentType",
    "HeroSectionContentModel",
    "FeatureGridSectionContentModel",
    "TestimonialSliderSectionContentModel",
    "CallToActionBannerSectionContentModel",
    "PageHeaderSectionContentModel",
    "RichTextContentSectionContentModel",
    "TeamShowcaseSectionContentModel",
    "ContactFormSectionContentModel",
    "ContactDetailsSectionContentModel",
    "MapEmbedSectionContentModel",
    "FAQSectionContentModel",
    "FeatureModel",
    "TestimonialModel",
    "TeamMemberModel",
    "RelatedPagesSectionContentModel",
    "LeadMagnetSectionContentModel",
    "PageLangContentModel",
    "PageConfigFileStructure",
    "SiteConfigModel",
    "GlobalNavbarCTAConfig",
    "NavbarCTAOverrideItem",
    "CTAOverrideOption",
    "NavLinkItemConfig",
    "NavLinkEntry",
    "AstroConfigDefaultsModel",
    "SocialProfilesModel",
    "SchemaOrgIdentityModel",
    "WebSiteSchemaConfigModel",
    "NewsletterConfigModel",
    "FooterConfigModel",
    "CollectionConfigModel",
    "BlogPostModel",
    "BlogPostLangContentModel",
    "AuthorModel",
    "AuthorLangContentModel",
]
