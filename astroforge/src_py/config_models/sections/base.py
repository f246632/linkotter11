"""Base Section Models.

Foundational base classes for all section content models in the ASTROFORGE
static site generation framework.

All section models inherit from BaseSectionContent to ensure consistent behavior
and validation across the framework.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[str], dict[str, Any]
    - Comprehensive docstrings with Examples sections
    - Type-safe ConfigDict usage

Classes:
    StrictModel: Base Pydantic model with extra='forbid' for strict validation
    BaseSectionContent: Base class for all section content with common fields

Example:
    >>> class CustomSection(BaseSectionContent):
    ...     headline: str
    ...     subtext: str | None = None
    ...     variant: str | None = "default"

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-003-typed-sections.md
    - src_py/config_models/sections/core.py for standard sections
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

# =============================================================================
# BASE MODELS
# =============================================================================


class StrictModel(BaseModel):
    """Base model with extra='forbid' to catch configuration typos.

    This ensures that any unknown fields in YAML configs will cause validation
    to fail immediately, catching configuration errors early in the development
    process rather than at runtime.

    By forbidding extra fields, we enforce that every property in the YAML
    config matches an expected field in the Pydantic model.

    Example:
        A YAML with 'tittle' instead of 'title' would fail validation::

            # config/project/pages/home.yaml
            sections:
              - type: hero
                content:
                  tittle: "Hello"  # ❌ Fails - unknown field 'tittle'

        The error helps developers catch typos immediately rather than
        at runtime when the field is accessed.

    Attributes:
        model_config: Pydantic configuration with extra='forbid'
    """

    model_config = ConfigDict(extra="forbid")


class BaseSectionContent(StrictModel):
    """Base class for all section content models.

    Uses extra='forbid' to catch typos and wrong property names in YAML configs.
    This ensures validation fails early when using 'plans' instead of 'tiers', etc.

    All sections in the ASTROFORGE framework inherit from this class to gain
    common functionality like variants, styling, tags, and sales funnel tracking.

    Attributes:
        variant: CSS class variant suffix or data-attribute value for layout variants.
            Examples: "split", "centered", "hero-video", "dark", "gradient"
        style_config: Detailed style overrides per section.
            Example: {"bg_color": "blue-900", "text_color": "white"}
        tags: Section-level tags for opportunity detection and recommendations.
            Hidden from display, used for internal linking and analytics.
        salesFunnelLevel: Position in sales funnel.
            3=awareness, 2=consideration, 1=decision.
            All components inside this section inherit this level unless they
            override it with their own salesFunnelLevel.
        salesFunnelId: Identifier linking funnel stages together.
            Examples: "web", "seo", "enterprise".
            If not set, derived from first tag. Used to connect L3 → L2 → L1.

    Example:
        Creating a custom section model::

            from src_py.config_models.sections.base import BaseSectionContent

            class CustomHeroSection(BaseSectionContent):
                headline: str
                subheadline: str | None = None
                cta_text: str
                cta_url: str

        Using variants in YAML::

            # config/project/pages/home.yaml
            sections:
              - type: hero
                variant: split
                content:
                  headline: "Welcome"
                  variant: dark  # overrides section variant

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-003-typed-sections.md
        - src_py/config_models/sections/core.py for standard sections
    """

    model_config = ConfigDict(extra="forbid")

    variant: str | None = Field(
        default=None, description="CSS class variant suffix or data-attribute value."
    )

    style_config: dict[str, Any] | None = Field(
        default=None, description="Detailed style overrides for this section."
    )

    tags: list[str] = Field(
        default_factory=list,
        description="Tags for this entire section (hidden, for opportunity detection)",
    )

    salesFunnelLevel: Literal[1, 2, 3] | None = Field(
        default=None,
        description="Sales funnel level: 3=awareness, 2=consideration, 1=decision. "
        "Components inside inherit this unless they define their own.",
    )

    salesFunnelId: str | None = Field(
        default=None,
        description="Funnel chain identifier (e.g., 'web', 'seo'). Links L3→L2→L1 stages. "
        "If not set, derived from first tag during precompilation.",
    )
