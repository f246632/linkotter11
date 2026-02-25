"""Schema.org structured data models for site configuration.

This module defines Schema.org identity and WebSite schema configuration
for enhanced search features and structured data.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
"""

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

# =============================================================================
# SCHEMA.ORG STRUCTURED DATA
# =============================================================================


class SchemaOrgIdentityModel(BaseModel):
    """Universal Schema.org identity configuration for structured data.

    Defines the global main entity of the website for Schema.org JSON-LD markup.
    Supports any business type: Law Firm, SaaS, Restaurant, Medical Clinic, etc.

    This model allows arbitrary additional fields via extra='allow' to support
    type-specific properties (e.g., 'servesCuisine' for Restaurant, 'medicalSpecialty' for Clinic).

    Attributes:
        type: Schema.org type (e.g., 'Organization', 'Corporation', 'ProfessionalService', 'Restaurant')
        name: Organization name (falls back to site_name if not provided)
        logo_url: URL to organization logo
        description: Organization description
        founding_date: ISO 8601 date when organization was founded (e.g., '2020-01-15')
        address: Physical address as dict with Schema.org PostalAddress fields
        contact_point: Contact information as dict with Schema.org ContactPoint fields
        price_range: Price range indicator for local businesses (e.g., '$', '$$', '$$$')
        same_as: List of social media URLs for this organization

    Examples:
        >>> # SaaS company
        >>> identity = SchemaOrgIdentityModel(
        ...     type='Corporation',
        ...     name='ACME Software Inc.',
        ...     description='Cloud-based project management',
        ...     founding_date='2018-03-15'
        ... )

        >>> # Restaurant with type-specific fields
        >>> restaurant = SchemaOrgIdentityModel(
        ...     type='Restaurant',
        ...     name='Bella Italia',
        ...     price_range='$$',
        ...     address={
        ...         'streetAddress': '123 Main St',
        ...         'addressLocality': 'New York',
        ...         'postalCode': '10001'
        ...     },
        ...     servesCuisine='Italian'  # Custom field allowed via extra='allow'
        ... )
    """

    type: str = Field(
        ...,
        description="Schema.org type (e.g., 'Organization', 'Restaurant', 'ProfessionalService')",
    )
    name: str | None = Field(
        None, description="Organization name (falls back to site_name if not provided)"
    )
    logo_url: str | None = Field(None, description="URL to organization logo")
    description: str | None = Field(None, description="Organization description")
    founding_date: str | None = Field(
        None, description="ISO 8601 founding date (e.g., '2020-01-15')"
    )
    address: dict[str, str] | None = Field(
        None, description="Physical address with Schema.org PostalAddress fields"
    )
    contact_point: dict[str, str] | None = Field(
        None, description="Contact information with Schema.org ContactPoint fields"
    )
    price_range: str | None = Field(
        None, description="Price range for local businesses (e.g., '$', '$$', '$$$')"
    )
    same_as: list[str] = Field(
        default_factory=list, description="List of social media URLs for this organization"
    )

    # Allows arbitrary additional fields to support type-specific Schema.org properties.
    # For example, Restaurant types can include 'servesCuisine', Medical types can
    # include 'medicalSpecialty', etc.
    model_config = ConfigDict(
        extra="allow"
    )  # Allow type-specific fields like 'servesCuisine', 'medicalSpecialty'


class WebSiteSchemaConfigModel(BaseModel):
    """WebSite JSON-LD schema configuration for enhanced search features.

    Optional configuration that enables Google Sitelinks Search Box and
    other WebSite schema features in structured data.

    Attributes:
        search_url_template: URL template for site search with {search_term_string} placeholder
        alternate_name: Alternate or short name for the site (e.g., acronym)

    Examples:
        >>> schema = WebSiteSchemaConfigModel(
        ...     search_url_template='/search?q={search_term_string}',
        ...     alternate_name='AF'
        ... )
    """

    search_url_template: str | None = Field(
        default=None, description="URL template for search (e.g., '/search?q={search_term_string}')"
    )
    alternate_name: str | None = Field(
        default=None, description="Alternate/short name for the site (e.g., acronym)"
    )
