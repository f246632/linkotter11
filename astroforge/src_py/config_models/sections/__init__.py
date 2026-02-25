"""Section Models Package - Type-Safe Section Content System.

This package implements the complete section content model architecture for the
ASTROFORGE static site generation framework. It provides 50+ specialized section
types organized into logical categories with full Schema.org structured data support.

Architecture Overview
=====================

The section system is built on three foundational principles:

1. **Type Safety**: Every section has a dedicated Pydantic model ensuring YAML
   configuration errors are caught at validation time, not runtime.

2. **Discriminated Union**: The SectionModel uses type-based discrimination to
   automatically resolve and validate the correct content model based on the
   'type' field in configurations.

3. **Schema.org Mapping**: All sections map to appropriate Schema.org types for
   rich search results and enhanced SEO.

Package Structure
=================

The package is organized into specialized submodules by functionality:

Base Infrastructure:
    base.py: Foundation classes (StrictModel, BaseSectionContent)
        - Strict validation with extra='forbid'
        - Common fields: variant, style_config, tags, salesFunnelLevel
        - Base for all 50+ section types

Core Content Sections:
    core.py: Essential content sections
        - Hero, Feature Grid, Testimonials, CTA Banner
        - Page Header, Rich Text, Team Showcase
        - Contact Form/Details, Map Embed, FAQ
        - Used on virtually every site

Commerce Sections:
    commerce.py: E-commerce and service offerings
        - Pricing Tables, Service Grids, Product Showcases
        - Schema.org Product, Offer, Service types
        - Conversion-optimized layouts

Content Display Sections:
    content.py: Dynamic content presentation
        - Blog/Portfolio Listings and Grids
        - Image Galleries, Video Embeds
        - Timelines, Accordions, Tabs
        - Supports collection integration

Navigation Sections:
    navigation.py: Site navigation elements
        - Header, Footer, Breadcrumbs
        - Anchor Navigation, Sub-Navigation
        - Social Links, Navigation Items
        - Schema.org SiteNavigationElement

Venue-Specific Sections:
    venue.py: Industry-specific sections
        - Restaurant Menus (Menu, MenuItem)
        - Class Schedules (fitness, yoga)
        - Business Hours Display
        - Schema.org LocalBusiness types

Schema.org Rich Types:
    schema_rich.py: Specialized structured data sections
        - Courses, Books, Events, Software
        - Recipes, Job Postings
        - Full Schema.org type support
        - Google rich results enabled

Engagement Sections:
    engagement.py: Conversion and engagement
        - Stats Counters, Logo Clouds
        - Newsletter Signup, Lead Magnets
        - Announcement Banners, Trust Badges
        - Feature Showcases, Tool Displays

Recommendation Sections:
    recommendations.py: Content discovery
        - Collection Tags Display
        - Related Content (same collection)
        - Related Pages (cross-site)
        - Tag-based auto-discovery

Main Section Model:
    section.py: Core discriminated union system
        - SectionModel: Main wrapper with type resolution
        - SectionContentType: Union of all content types
        - TYPE_TO_CONTENT_MODEL_MAP: Type string → model class mapping
        - Automatic validation and schema assignment

Section Type System
===================

The discriminated union pattern enables type-safe, flexible section handling:

1. YAML Configuration:
   ```yaml
   sections:
     - type: hero              # Discriminator field
       id: main-hero           # Required HTML ID
       content:                # Type-specific content
         headline: "Welcome"
         buttons: [...]
   ```

2. Type Resolution:
   - SectionModel reads 'type' field
   - Looks up HeroSectionContentModel in TYPE_TO_CONTENT_MODEL_MAP
   - Validates 'content' dict against HeroSectionContentModel
   - Returns fully typed SectionModel instance

3. IDE Support:
   - Full autocomplete for all section fields
   - Type checking catches errors before deployment
   - Hover documentation in supported editors

Adding New Section Types
========================

To add a new section type:

1. Create model class inheriting from BaseSectionContent:
   ```python
   class CustomSectionContentModel(BaseSectionContent):
       \"\"\"My custom section.\"\"\"
       headline: str
       items: list[ItemModel]
   ```

2. Add to appropriate submodule (or create new one)

3. Import in section.py and add to:
   - SectionContentType union
   - TYPE_TO_CONTENT_MODEL_MAP dictionary

4. Create corresponding Astro component in templates_astro/

5. Update documentation

Common Fields (Inherited)
=========================

All sections inherit these fields from BaseSectionContent:

- variant (str | None): CSS variant for layout variations
- style_config (dict): Fine-grained style overrides
- tags (list[str]): Hidden tags for recommendations
- salesFunnelLevel (1|2|3): Awareness/Consideration/Decision
- salesFunnelId (str): Funnel chain identifier

Schema.org Integration
======================

Sections automatically generate structured data:

- FAQ sections → FAQPage with questions
- Product sections → Product with Offer
- Recipe sections → Recipe with steps
- Event sections → Event with location
- Menu sections → Menu with MenuItem

See SectionModel.assign_relevant_schemas_after_parsing() for implementation.

Python 3.14.2 Features
======================

This package leverages modern Python features:

- Modern union syntax: str | None instead of Optional[str]
- Generic syntax: list[T], dict[K, V]
- Type-safe discriminated unions with Literal types
- Comprehensive Google-style docstrings
- Field validators with decorator syntax

Usage Examples
==============

Basic import and usage::

    from src_py.config_models.sections import (
        SectionModel,
        HeroSectionContentModel,
        FAQSectionContentModel,
    )

    # Parse section from YAML
    section_data = {
        "type": "hero",
        "id": "main-hero",
        "content": {
            "headline": "Welcome",
            "subheadline": "Build amazing sites"
        }
    }
    section = SectionModel.model_validate(section_data)

    # Access typed content
    if isinstance(section.content, HeroSectionContentModel):
        print(section.content.headline)  # Type-safe access

Validation example::

    try:
        section = SectionModel.model_validate(yaml_data)
    except ValidationError as e:
        # Detailed field-level errors
        print(e.errors())

Best Practices
==============

1. **Validation First**: Always validate YAML configs with Pydantic before
   generation to catch errors early.

2. **Type Guards**: Use isinstance() checks when accessing discriminated union
   content for type safety.

3. **Schema.org**: Leverage structured data by using appropriate section types
   (FAQ for questions, Product for offerings, etc.).

4. **Variants**: Use variant field for layout variations before creating new
   section types.

5. **Inheritance**: Extend BaseSectionContent to gain common functionality
   automatically.

See Also
========

- PROJECT-INTERNAL/ARCHITECTURE/ADR-003-typed-sections.md
- PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for configuration guides
- src_py/generator/ for section rendering logic
- templates_astro/src/components/sections/ for Astro components

Module Exports
==============

All section models and types are exported from this module for convenient
importing. Use the __all__ list below for available exports.
"""

# Base classes
from .base import (
    BaseSectionContent,
    StrictModel,
)

# Commerce sections
from .commerce import (
    BillingToggleModel,
    PricingFeatureModel,
    PricingSectionContentModel,
    PricingTableSectionContentModel,
    PricingTierModel,
    ProductModel,
    ProductOfferModel,
    ProductReviewModel,
    ProductShowcaseSectionContentModel,
    ServiceGridSectionContentModel,
    ServiceItemModel,
    ServicePriceModel,
    SimplePlanCtaModel,
    SimplePlanModel,
)

# Content display sections
from .content import (
    AccordionItemModel,
    AccordionSectionContentModel,
    BlogAuthorModel,
    BlogListingSectionContentModel,
    BlogPostCardModel,
    GalleryImageModel,
    ImageGallerySectionContentModel,
    PortfolioGridSectionContentModel,
    PortfolioProjectModel,
    TabItemModel,
    TabsSectionContentModel,
    TimelineItemModel,
    TimelineSectionContentModel,
    VideoEmbedSectionContentModel,
)

# Core sections (now a subpackage)
from .core import (
    CallToActionBannerSectionContentModel,
    ContactDetailsSectionContentModel,
    ContactFormSectionContentModel,
    FAQSectionContentModel,
    FeatureGridSectionContentModel,
    FeatureModel,
    HeroSectionContentModel,
    HeroStatModel,
    MapEmbedSectionContentModel,
    PageHeaderSectionContentModel,
    RichTextContentSectionContentModel,
    TeamMemberModel,
    TeamMemberSocialLinkModel,
    TeamShowcaseSectionContentModel,
    TestimonialModel,
    TestimonialSliderSectionContentModel,
)

# Engagement sections
from .engagement import (
    AnnouncementBannerSectionContentModel,
    FeatureShowcaseItemModel,
    FeatureShowcaseSectionContentModel,
    IndustryGridSectionContentModel,
    IndustryItemModel,
    IntroSectionContentModel,
    LeadMagnetSectionContentModel,
    LogoCloudSectionContentModel,
    LogoItemModel,
    NewsletterSignupSectionContentModel,
    StatItemModel,
    StatsCounterSectionContentModel,
    ToolItemModel,
    ToolShowcaseSectionContentModel,
    TrustBadgeModel,
    TrustBadgesSectionContentModel,
)

# Navigation sections
from .navigation import (
    AnchorNavigationSectionContentModel,
    AnchorNavItemModel,
    BreadcrumbItemModel,
    BreadcrumbsSectionContentModel,
    FooterLinkGroupModel,
    FooterLinkModel,
    FooterSectionContentModel,
    HeaderSectionContentModel,
    NavItemModel,
    SocialLinkModel,
    SocialLinksSectionContentModel,
    SubNavigationSectionContentModel,
)

# Recommendation sections
from .recommendations import (
    CollectionTagModel,
    CollectionTagsDisplaySectionContentModel,
    RelatedContentItemModel,
    RelatedContentSectionContentModel,
    RelatedPageRefModel,
    RelatedPagesSectionContentModel,
)

# Schema.org rich type sections
from .schema_rich import (
    BookModel,
    BookShowcaseSectionContentModel,
    CourseInstructorModel,
    CourseListingSectionContentModel,
    CourseModel,
    CourseModuleModel,
    EventItemModel,
    EventListingSectionContentModel,
    EventPerformerModel,
    EventSpeakerModel,
    EventTicketModel,
    EventVenueModel,
    EventVirtualLocationModel,
    JobListingSectionContentModel,
    JobPostingModel,
    JobSalaryModel,
    NutritionModel,
    RecipeIngredientModel,
    RecipeModel,
    RecipeShowcaseSectionContentModel,
    RecipeStepModel,
    SoftwareModel,
    SoftwareShowcaseSectionContentModel,
)

# Main section model and type mappings
from .section import (
    TYPE_TO_CONTENT_MODEL_MAP,
    SectionContentType,
    SectionModel,
)

# Venue sections
from .venue import (
    BusinessHoursModel,
    ClassInstructorModel,
    ClassScheduleSectionContentModel,
    HoursDisplaySectionContentModel,
    MenuCategoryModel,
    MenuDisplaySectionContentModel,
    MenuItemModel,
    ScheduledClassModel,
)

# Provide __all__ for explicit exports
__all__ = [
    # Base
    "StrictModel",
    "BaseSectionContent",
    # Core
    "HeroStatModel",
    "HeroSectionContentModel",
    "FeatureModel",
    "FeatureGridSectionContentModel",
    "TestimonialModel",
    "TestimonialSliderSectionContentModel",
    "CallToActionBannerSectionContentModel",
    "PageHeaderSectionContentModel",
    "RichTextContentSectionContentModel",
    "TeamMemberSocialLinkModel",
    "TeamMemberModel",
    "TeamShowcaseSectionContentModel",
    "ContactFormSectionContentModel",
    "ContactDetailsSectionContentModel",
    "MapEmbedSectionContentModel",
    "FAQSectionContentModel",
    # Commerce
    "PricingFeatureModel",
    "PricingTierModel",
    "BillingToggleModel",
    "PricingTableSectionContentModel",
    "SimplePlanCtaModel",
    "SimplePlanModel",
    "PricingSectionContentModel",
    "ServicePriceModel",
    "ServiceItemModel",
    "ServiceGridSectionContentModel",
    "ProductOfferModel",
    "ProductReviewModel",
    "ProductModel",
    "ProductShowcaseSectionContentModel",
    # Content
    "BlogAuthorModel",
    "BlogPostCardModel",
    "BlogListingSectionContentModel",
    "PortfolioProjectModel",
    "PortfolioGridSectionContentModel",
    "GalleryImageModel",
    "ImageGallerySectionContentModel",
    "VideoEmbedSectionContentModel",
    "TimelineItemModel",
    "TimelineSectionContentModel",
    "AccordionItemModel",
    "AccordionSectionContentModel",
    "TabItemModel",
    "TabsSectionContentModel",
    # Navigation
    "BreadcrumbItemModel",
    "BreadcrumbsSectionContentModel",
    "NavItemModel",
    "HeaderSectionContentModel",
    "FooterLinkModel",
    "FooterLinkGroupModel",
    "SocialLinkModel",
    "FooterSectionContentModel",
    "SocialLinksSectionContentModel",
    "AnchorNavItemModel",
    "AnchorNavigationSectionContentModel",
    "SubNavigationSectionContentModel",
    # Venue
    "MenuItemModel",
    "MenuCategoryModel",
    "MenuDisplaySectionContentModel",
    "ClassInstructorModel",
    "ScheduledClassModel",
    "ClassScheduleSectionContentModel",
    "BusinessHoursModel",
    "HoursDisplaySectionContentModel",
    # Schema.org rich types
    "CourseInstructorModel",
    "CourseModuleModel",
    "CourseModel",
    "CourseListingSectionContentModel",
    "BookModel",
    "BookShowcaseSectionContentModel",
    "EventPerformerModel",
    "EventTicketModel",
    "EventVenueModel",
    "EventVirtualLocationModel",
    "EventSpeakerModel",
    "EventItemModel",
    "EventListingSectionContentModel",
    "SoftwareModel",
    "SoftwareShowcaseSectionContentModel",
    "NutritionModel",
    "RecipeIngredientModel",
    "RecipeStepModel",
    "RecipeModel",
    "RecipeShowcaseSectionContentModel",
    "JobSalaryModel",
    "JobPostingModel",
    "JobListingSectionContentModel",
    # Engagement
    "StatItemModel",
    "StatsCounterSectionContentModel",
    "IntroSectionContentModel",
    "LogoItemModel",
    "LogoCloudSectionContentModel",
    "NewsletterSignupSectionContentModel",
    "LeadMagnetSectionContentModel",
    "AnnouncementBannerSectionContentModel",
    "FeatureShowcaseItemModel",
    "FeatureShowcaseSectionContentModel",
    "IndustryItemModel",
    "IndustryGridSectionContentModel",
    "TrustBadgeModel",
    "TrustBadgesSectionContentModel",
    "ToolItemModel",
    "ToolShowcaseSectionContentModel",
    # Recommendations
    "CollectionTagModel",
    "CollectionTagsDisplaySectionContentModel",
    "RelatedContentItemModel",
    "RelatedContentSectionContentModel",
    "RelatedPageRefModel",
    "RelatedPagesSectionContentModel",
    # Main section
    "SectionContentType",
    "SectionModel",
    "TYPE_TO_CONTENT_MODEL_MAP",
]
