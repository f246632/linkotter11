"""Section Model Definition and Type System.

This module implements the discriminated union system for section content models
in the ASTROFORGE static site generation framework.

The section type system uses Pydantic's model_validator to automatically resolve
and validate the correct content model based on the 'type' discriminator field
in YAML configurations.

Architecture Overview:
    The section system is built on three key components:

    1. **SectionContentType Union**: A discriminated union of all section content
       models. This enables type-safe handling of diverse section types while
       maintaining a unified interface.

    2. **TYPE_TO_CONTENT_MODEL_MAP**: A mapping from section type strings (e.g.,
       "hero", "faq") to their corresponding Pydantic model classes. This enables
       runtime type resolution from YAML configs.

    3. **SectionModel**: The main wrapper class that uses the discriminator pattern
       to automatically select and validate the appropriate content model based on
       the 'type' field.

Type Resolution Flow:
    1. YAML is parsed into raw dict with 'type' and 'content' fields
    2. SectionModel.parse_typed_content_based_on_type() validator runs
    3. Looks up section type in TYPE_TO_CONTENT_MODEL_MAP
    4. Validates 'content' dict against the resolved model class
    5. Returns validated SectionModel with typed content

Python 3.14.2 Features:
    - Modern union syntax: Union[...] for discriminated unions
    - Generic syntax: Dict[str, type[BaseModel]]
    - Type-safe model validation with model_validator
    - Pattern matching support for section type detection

Classes:
    SectionModel: Main section wrapper with discriminated union content field

Type Unions:
    SectionContentType: Union of all 50+ section content model types

Constants:
    TYPE_TO_CONTENT_MODEL_MAP: Section type string → model class mapping

Example:
    YAML configuration with automatic type resolution::

        # config/project/pages/home.yaml
        sections:
          - type: hero
            id: main-hero
            content:
              headline: "Welcome"
              subheadline: "Build amazing sites"
              buttons:
                - text: "Get Started"
                  url: "/start/"

    The 'type: hero' discriminator causes SectionModel to automatically
    validate the content against HeroSectionContentModel.

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-003-typed-sections.md
    - src_py/config_models/sections/base.py for base classes
    - src_py/config_models/sections/ for all section implementations
"""

from typing import Any, Union

from pydantic import BaseModel, Field, model_validator

# Import all section content models from submodules
from .commerce import (
    PricingSectionContentModel,
    PricingTableSectionContentModel,
    ProductShowcaseSectionContentModel,
    ServiceGridSectionContentModel,
)
from .content import (
    AccordionSectionContentModel,
    BlogListingSectionContentModel,
    ImageGallerySectionContentModel,
    PortfolioGridSectionContentModel,
    TabsSectionContentModel,
    TimelineSectionContentModel,
    VideoEmbedSectionContentModel,
)
from .core import (
    CallToActionBannerSectionContentModel,
    ContactDetailsSectionContentModel,
    ContactFormSectionContentModel,
    FAQSectionContentModel,
    FeatureGridSectionContentModel,
    HeroSectionContentModel,
    MapEmbedSectionContentModel,
    PageHeaderSectionContentModel,
    RichTextContentSectionContentModel,
    TeamShowcaseSectionContentModel,
    TestimonialSliderSectionContentModel,
)
from .engagement import (
    AnnouncementBannerSectionContentModel,
    FeatureShowcaseSectionContentModel,
    IndustryGridSectionContentModel,
    IntroSectionContentModel,
    LeadMagnetSectionContentModel,
    LogoCloudSectionContentModel,
    NewsletterSignupSectionContentModel,
    StatsCounterSectionContentModel,
    ToolShowcaseSectionContentModel,
    TrustBadgesSectionContentModel,
)
from .navigation import (
    AnchorNavigationSectionContentModel,
    BreadcrumbsSectionContentModel,
    FooterSectionContentModel,
    HeaderSectionContentModel,
    SocialLinksSectionContentModel,
    SubNavigationSectionContentModel,
)
from .recommendations import (
    CollectionTagsDisplaySectionContentModel,
    RelatedContentSectionContentModel,
    RelatedPagesSectionContentModel,
)
from .schema_rich import (
    BookShowcaseSectionContentModel,
    CourseListingSectionContentModel,
    EventListingSectionContentModel,
    JobListingSectionContentModel,
    RecipeShowcaseSectionContentModel,
    SoftwareShowcaseSectionContentModel,
)
from .venue import (
    ClassScheduleSectionContentModel,
    HoursDisplaySectionContentModel,
    MenuDisplaySectionContentModel,
)

# =============================================================================
# SECTION CONTENT TYPE UNION
# =============================================================================

SectionContentType = Union[  # noqa: UP007  # Union is more readable for 40+ types
    # Core sections
    HeroSectionContentModel,
    FeatureGridSectionContentModel,
    TestimonialSliderSectionContentModel,
    CallToActionBannerSectionContentModel,
    PageHeaderSectionContentModel,
    RichTextContentSectionContentModel,
    TeamShowcaseSectionContentModel,
    ContactFormSectionContentModel,
    ContactDetailsSectionContentModel,
    MapEmbedSectionContentModel,
    FAQSectionContentModel,
    # Commerce sections
    PricingTableSectionContentModel,
    PricingSectionContentModel,
    ServiceGridSectionContentModel,
    ProductShowcaseSectionContentModel,
    # Content display sections
    BlogListingSectionContentModel,
    PortfolioGridSectionContentModel,
    ImageGallerySectionContentModel,
    VideoEmbedSectionContentModel,
    TimelineSectionContentModel,
    AccordionSectionContentModel,
    TabsSectionContentModel,
    # Navigation sections
    BreadcrumbsSectionContentModel,
    HeaderSectionContentModel,
    FooterSectionContentModel,
    SocialLinksSectionContentModel,
    AnchorNavigationSectionContentModel,
    SubNavigationSectionContentModel,
    # Venue sections
    MenuDisplaySectionContentModel,
    ClassScheduleSectionContentModel,
    HoursDisplaySectionContentModel,
    # Schema.org rich type sections
    CourseListingSectionContentModel,
    BookShowcaseSectionContentModel,
    EventListingSectionContentModel,
    SoftwareShowcaseSectionContentModel,
    RecipeShowcaseSectionContentModel,
    JobListingSectionContentModel,
    # Engagement sections
    StatsCounterSectionContentModel,
    IntroSectionContentModel,
    LogoCloudSectionContentModel,
    NewsletterSignupSectionContentModel,
    LeadMagnetSectionContentModel,
    AnnouncementBannerSectionContentModel,
    FeatureShowcaseSectionContentModel,
    IndustryGridSectionContentModel,
    TrustBadgesSectionContentModel,
    ToolShowcaseSectionContentModel,
    # Recommendation sections
    CollectionTagsDisplaySectionContentModel,
    RelatedContentSectionContentModel,
    RelatedPagesSectionContentModel,
    # Fallback for unknown types
    dict[str, Any],
]


# =============================================================================
# TYPE TO CONTENT MODEL MAPPING
# =============================================================================

# Maps section type strings to their corresponding content model classes.
# This is used by SectionModel to automatically select the correct
# content model based on the 'type' field in YAML configs.
#
# Usage:
#     When a YAML section has 'type: hero', the mapping returns
#     HeroSectionContentModel for validation.
#
# Maintenance:
#     When adding a new section type:
#     1. Create the model class in appropriate submodule
#     2. Import it at the top of this file
#     3. Add to SectionContentType union
#     4. Add mapping entry here
#     5. Optionally add alias (e.g., 'cta' → CallToActionBannerSectionContentModel)
#
# Type Safety:
#     The Dict[str, type[BaseModel]] signature ensures all mapped classes
#     are valid Pydantic models that can perform validation.

TYPE_TO_CONTENT_MODEL_MAP: dict[str, type[BaseModel]] = {
    # Core sections
    "hero": HeroSectionContentModel,
    "faq": FAQSectionContentModel,
    "feature_grid": FeatureGridSectionContentModel,
    "testimonial_slider": TestimonialSliderSectionContentModel,
    "call_to_action_banner": CallToActionBannerSectionContentModel,
    "page_header": PageHeaderSectionContentModel,
    "rich_text_content": RichTextContentSectionContentModel,
    "team_showcase": TeamShowcaseSectionContentModel,
    "contact_form": ContactFormSectionContentModel,
    "contact_details": ContactDetailsSectionContentModel,
    "map_embed": MapEmbedSectionContentModel,
    # Commerce sections
    "pricing_table": PricingTableSectionContentModel,
    "pricing": PricingSectionContentModel,
    "service_grid": ServiceGridSectionContentModel,
    "product_showcase": ProductShowcaseSectionContentModel,
    # Content display sections
    "blog_listing": BlogListingSectionContentModel,
    "portfolio_grid": PortfolioGridSectionContentModel,
    "image_gallery": ImageGallerySectionContentModel,
    "video_embed": VideoEmbedSectionContentModel,
    "timeline": TimelineSectionContentModel,
    "accordion": AccordionSectionContentModel,
    "tabs": TabsSectionContentModel,
    # Navigation sections
    "breadcrumbs": BreadcrumbsSectionContentModel,
    "header": HeaderSectionContentModel,
    "footer": FooterSectionContentModel,
    "social_links": SocialLinksSectionContentModel,
    "anchor_navigation": AnchorNavigationSectionContentModel,
    "sub_navigation": SubNavigationSectionContentModel,
    # Venue sections
    "menu_display": MenuDisplaySectionContentModel,
    "class_schedule": ClassScheduleSectionContentModel,
    "hours_display": HoursDisplaySectionContentModel,
    # Schema.org rich type sections
    "course_listing": CourseListingSectionContentModel,
    "book_showcase": BookShowcaseSectionContentModel,
    "event_listing": EventListingSectionContentModel,
    "software_showcase": SoftwareShowcaseSectionContentModel,
    "recipe_showcase": RecipeShowcaseSectionContentModel,
    "job_listing": JobListingSectionContentModel,
    # Engagement sections
    "stats_counter": StatsCounterSectionContentModel,
    "intro_section": IntroSectionContentModel,
    "logo_cloud": LogoCloudSectionContentModel,
    "newsletter_signup": NewsletterSignupSectionContentModel,
    "lead_magnet": LeadMagnetSectionContentModel,
    "announcement_banner": AnnouncementBannerSectionContentModel,
    "feature_showcase": FeatureShowcaseSectionContentModel,
    "industry_grid": IndustryGridSectionContentModel,
    "trust_badges": TrustBadgesSectionContentModel,
    "tool_showcase": ToolShowcaseSectionContentModel,
    # Recommendation sections
    "collection_tags_display": CollectionTagsDisplaySectionContentModel,
    "related_content": RelatedContentSectionContentModel,
    "related_pages": RelatedPagesSectionContentModel,
    # Alternative names (short names for convenience)
    "cta": CallToActionBannerSectionContentModel,
}


# =============================================================================
# SECTION MODEL
# =============================================================================


class SectionModel(BaseModel):
    """Main section model implementing discriminated union pattern.

    This model wraps all section content types and provides automatic type
    resolution based on the 'type' discriminator field. It uses Pydantic's
    model_validator to select and validate the correct content model at
    parse time.

    The discriminated union pattern enables:
    - Type-safe section handling with full IDE autocomplete
    - Automatic validation against the correct schema per section type
    - Centralized section parsing logic
    - Extensibility through simple mapping additions

    Validation Flow:
        1. **Before Validation** (parse_typed_content_based_on_type):
           - Reads 'type' field from raw YAML dict
           - Looks up corresponding model in TYPE_TO_CONTENT_MODEL_MAP
           - Validates 'content' dict against resolved model
           - Replaces raw content dict with validated model instance

        2. **Main Validation**:
           - Validates type, id, and other SectionModel fields
           - Content is already validated from step 1

        3. **After Validation** (assign_relevant_schemas_after_parsing):
           - Analyzes validated content for Schema.org type detection
           - Assigns relevant_schemas list for structured data generation

    Attributes:
        type (str): Section type identifier matching TYPE_TO_CONTENT_MODEL_MAP keys.
            Examples: "hero", "faq", "feature_grid", "pricing_table"

        id (str): Kebab-case HTML ID for the section element. Must match pattern
            ^[a-z0-9]+(?:-[a-z0-9]+)*$ (lowercase alphanumeric with hyphens).
            Used for anchor links and CSS targeting.

        content (SectionContentType): Section-specific content validated against
            the model resolved from 'type'. This is a discriminated union of all
            50+ section content models.

        relevant_schemas (List[str]): Schema.org type URIs relevant to this section.
            Auto-assigned during validation for structured data generation.
            Examples: ["FAQPage"], ["Product", "Offer"], ["Recipe"]
            Excluded from serialization (internal use only).

    Example:
        Basic section configuration::

            # config/project/pages/home.yaml
            sections:
              - type: hero
                id: main-hero
                content:
                  headline: "Welcome to Our Site"
                  subheadline: "We make great things"
                  buttons:
                    - text: "Get Started"
                      url: "/contact/"

        The model_validator automatically:
        1. Detects type="hero"
        2. Looks up HeroSectionContentModel
        3. Validates content against HeroSectionContentModel
        4. Returns SectionModel with typed content

    Example:
        FAQ section with Schema.org detection::

            sections:
              - type: faq
                id: common-questions
                content:
                  title: "Frequently Asked Questions"
                  questions:
                    - question: "What is ASTROFORGE?"
                      answer: "A static site generator..."

        After validation, relevant_schemas = ["FAQPage"] for structured data.

    See Also:
        - TYPE_TO_CONTENT_MODEL_MAP for available section types
        - SectionContentType for the discriminated union definition
        - BaseSectionContent for inherited fields (variant, tags, etc.)
    """

    type: str = Field(..., description="Type of the section (e.g., 'hero', 'faq', 'feature_grid')")

    id: str = Field(
        ..., description="Kebab-case HTML ID for the section", pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
    )

    content: SectionContentType

    relevant_schemas: list[str] = Field(
        default_factory=list,
        exclude=True,
        repr=False,
        description="Schema.org types relevant to this section (auto-assigned)",
    )

    @model_validator(mode="before")
    @classmethod
    def parse_typed_content_based_on_type(cls, data: Any) -> Any:
        """Parse and validate content based on section type discriminator.

        This validator implements the discriminated union pattern by running
        before Pydantic's main validation. It resolves the content model class
        from the 'type' field and validates the 'content' dict against it.

        This enables automatic type-safe parsing from YAML configurations where
        the section type string determines which Pydantic model validates the
        content structure.

        Args:
            data (Any): Raw data from YAML parser, expected to be a dict with
                'type' and 'content' keys.

        Returns:
            Any: Modified data dict with 'content' replaced by validated model
                instance. If type is not recognized or data is invalid, returns
                data unmodified (validation will fail in main validation).

        Validation Logic:
            1. Check if data is a dict (skip if not)
            2. Extract 'type' field value (e.g., "hero")
            3. Extract 'content' field value (raw dict)
            4. Look up model class in TYPE_TO_CONTENT_MODEL_MAP
            5. If found: validate content against model, replace with instance
            6. If not found: return data unmodified (will use Dict[str, Any])

        Example:
            Input data (from YAML)::

                {
                    "type": "hero",
                    "id": "main-hero",
                    "content": {
                        "headline": "Welcome",
                        "buttons": [{"text": "Start", "url": "/go/"}]
                    }
                }

            Processing:
            1. Extracts type="hero"
            2. Looks up HeroSectionContentModel
            3. Validates content dict against HeroSectionContentModel
            4. Replaces content with validated HeroSectionContentModel instance

            Output data::

                {
                    "type": "hero",
                    "id": "main-hero",
                    "content": HeroSectionContentModel(
                        headline="Welcome",
                        buttons=[ButtonModel(...)]
                    )
                }

        Type Safety:
            After this validator runs, the 'content' field is a fully validated
            Pydantic model instance with proper types. IDE autocomplete and type
            checkers work correctly on the content object.

        Error Handling:
            If content validation fails, Pydantic raises ValidationError with
            detailed field-level error messages pointing to the exact issue in
            the YAML configuration.

        See Also:
            - TYPE_TO_CONTENT_MODEL_MAP for available type mappings
            - assign_relevant_schemas_after_parsing() for post-validation logic
        """
        if not isinstance(data, dict):
            return data

        section_type_str = data.get("type")
        content_data = data.get("content", {})

        if isinstance(section_type_str, str):
            SpecificContentModel = TYPE_TO_CONTENT_MODEL_MAP.get(section_type_str)  # noqa: N806  # Type variable convention
            if SpecificContentModel:
                parsed_content = SpecificContentModel.model_validate(content_data)
                data["content"] = parsed_content

        return data

    @model_validator(mode="after")
    def assign_relevant_schemas_after_parsing(self) -> "SectionModel":
        """Assign relevant Schema.org types based on validated section content.

        This validator runs after main validation completes. It analyzes the
        fully validated and typed content to determine which Schema.org types
        are relevant for structured data generation.

        The relevant_schemas list is used by the Astro template layer to generate
        JSON-LD structured data blocks that enhance SEO and enable rich results
        in search engines.

        Args:
            self (SectionModel): The validated SectionModel instance with typed
                content already assigned.

        Returns:
            SectionModel: Self, with relevant_schemas list populated based on
                content analysis.

        Schema Detection Logic:
            Currently implemented detections:

            - **FAQPage**: When type="faq" and content has non-empty questions list.
              Enables FAQ rich results in Google Search.

            Future extensions can add:
            - Product/Offer detection for product_showcase sections
            - Recipe detection for recipe_showcase sections
            - Event detection for event_listing sections
            - Course detection for course_listing sections

        Example:
            FAQ section detection::

                # Input section
                type: faq
                content:
                  title: "Common Questions"
                  questions:
                    - question: "What is X?"
                      answer: "X is..."

                # After validation
                section.relevant_schemas = ["FAQPage"]

                # Generated JSON-LD in HTML
                <script type="application/ld+json">
                {
                  "@context": "https://schema.org",
                  "@type": "FAQPage",
                  "mainEntity": [...]
                }
                </script>

        Extensibility:
            To add new schema detection:

            1. Check section type and content type
            2. Verify content has required data for schema
            3. Append schema type URI to relevant_schemas list

            Example::

                if self.type == "product_showcase":
                    if isinstance(self.content, ProductShowcaseSectionContentModel):
                        if self.content.products:
                            self.relevant_schemas.append("Product")
                            if any(p.offers for p in self.content.products):
                                self.relevant_schemas.append("Offer")

        See Also:
            - templates_astro/src/components/StructuredData.astro for JSON-LD generation
            - Schema.org documentation: https://schema.org/
        """
        if self.type == "faq" and isinstance(self.content, FAQSectionContentModel):
            if self.content.questions:
                self.relevant_schemas.append("FAQPage")

        return self
