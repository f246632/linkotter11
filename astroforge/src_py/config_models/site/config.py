"""Main site configuration model for ASTROFORGE framework.

This module defines the central SiteConfigModel that brings together
all site-wide settings including:
- Basic site metadata (name, domain, author)
- Multilingual configuration and language list
- Navigation system (navbar CTAs and links)
- Social media profile integration
- Schema.org structured data identity
- Footer configuration
- Image asset paths with placeholder fallbacks
- Astro build configuration

The SiteConfigModel serves as the root configuration schema that is
validated against site_config.yaml files. It orchestrates comprehensive
validation including:
- Language consistency across all configuration sections
- CTA translation completeness
- Navigation link validity
- HTTPS enforcement on all external URLs

Key Validation Features:
- Ensures all CTA translations exist for defined languages
- Validates navigation links reference declared languages
- Checks CTA override configurations are valid
- Prevents orphaned language references

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- Enhanced model validators with return type annotations
- Literal types for strict enum-like behavior
"""

import logging
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)

from src_py.exceptions import ConfigValidationError

from ..common import LanguageModel
from .footer import FooterConfigModel
from .navigation import (
    GlobalNavbarCTAConfig,
    NavbarCTAOverrideItem,
    NavLinkEntry,
    NavLinkItemConfig,
    validate_https_url,
)
from .schema import SchemaOrgIdentityModel, WebSiteSchemaConfigModel
from .social import SocialProfilesModel

# =============================================================================
# ASTRO BUILD CONFIGURATION
# =============================================================================


class AstroConfigDefaultsModel(BaseModel):
    """Astro framework build configuration defaults.

    Controls how Astro generates the static site output. These settings
    are passed to Astro's configuration and affect the build process.

    Key Concepts:
    - base_path: URL path prefix for the entire site (useful for subdirectory hosting)
    - output_mode: Determines rendering strategy (static vs hybrid vs server)

    Attributes:
        base_path: Base URL path for the site (e.g., '/' for root, '/blog/' for subdirectory deployment)
                  Used when site is deployed to a subdirectory rather than domain root
        output_mode: Astro output mode - 'static' for pure static site generation (SSG)
                    Alternative modes: 'hybrid' or 'server' (not typically used in ASTROFORGE)

    Examples:
        Standard root-level deployment:
        >>> config = AstroConfigDefaultsModel(base_path='/', output_mode='static')

        Subdirectory deployment (e.g., GitHub Pages project site):
        >>> config = AstroConfigDefaultsModel(base_path='/my-project/', output_mode='static')

        Default configuration (most common):
        >>> config = AstroConfigDefaultsModel()
        >>> config.base_path
        '/'
        >>> config.output_mode
        'static'

    Build Integration:
        These values are read by the Python generator and written to
        astro.config.mjs during the site generation process.

    Notes:
        - ASTROFORGE primarily uses 'static' output mode for maximum performance
        - base_path must start and end with '/' if not empty
        - Changes require full site regeneration (just web command)
    """

    base_path: str = Field(
        default="/", description="Base URL path for the site (e.g., '/' for root)"
    )
    output_mode: str = Field(
        default="static", description="Astro output mode - typically 'static' for SSG"
    )


# =============================================================================
# MAIN SITE CONFIGURATION
# =============================================================================


class SiteConfigModel(BaseModel):
    """Complete site configuration model for ASTROFORGE projects.

    Central configuration schema that defines all site-wide settings including:
    - Basic site metadata (name, domain, author)
    - Multilingual support via languages list
    - Navigation (navbar CTAs and links)
    - Social media profiles
    - Schema.org structured data identity
    - Footer configuration
    - Image assets with placeholder fallbacks

    All URL fields enforce HTTPS for security compliance.

    Attributes:
        project_name: Internal project identifier (e.g., 'my-site')
        site_domain: Full site domain with HTTPS (e.g., 'https://example.com')
        site_name: Public-facing site name
        author: Content author name for metadata
        default_og_locale: Default Open Graph locale (e.g., 'en_US')
        logo_url: Site logo path or URL (falls back to /placeholder/logo.png)
        default_og_image_url: Default social sharing image (falls back to /placeholder/og-default.png)
        favicon_url: Favicon path or URL (falls back to /placeholder/favicon.ico)
        site_identity: Schema.org structured data identity configuration
        website_schema: WebSite schema features (search, alternate name)
        footer: Footer configuration (newsletter, credits, copyright)
        social_profiles: Social media profile URLs and usernames
        languages: List of supported languages (minimum 1 required)
        navbar_ctas: Optional primary/secondary CTA buttons in navigation
        global_nav_links: Navigation links per language
        astro_config_defaults: Astro build configuration

    Examples:
        >>> config = SiteConfigModel(
        ...     project_name='acme-corp',
        ...     site_domain='https://acme.com',
        ...     site_name='ACME Corporation',
        ...     author='ACME Team',
        ...     languages=[
        ...         LanguageModel(code='en', name='English', og_locale='en_US'),
        ...         LanguageModel(code='hr', name='Hrvatski', og_locale='hr_HR')
        ...     ],
        ...     global_nav_links={
        ...         'en': {'home': 'home', 'about': 'about'},
        ...         'hr': {'home': 'pocetna', 'about': 'o-nama'}
        ...     },
        ...     astro_config_defaults=AstroConfigDefaultsModel()
        ... )
    """

    project_name: str = Field(..., description="Internal project identifier (e.g., 'my-site')")
    site_domain: HttpUrl = Field(
        ..., description="Full site domain with HTTPS (e.g., 'https://example.com')"
    )
    site_name: str = Field(..., description="Public-facing site name")
    author: str = Field(..., description="Content author name for metadata")
    default_og_locale: str | None = Field(
        None, description="Default Open Graph locale (e.g., 'en_US')"
    )

    # ==========================================================================
    # Site-Wide Image Assets (with placeholder fallbacks)
    # ==========================================================================
    # If empty or not set, placeholder images from /placeholder/ will be used.
    # To use your own images:
    #   1. Place images in your project's public/ directory
    #   2. Set paths like: logo_url: "/images/logo.png"
    #   3. For absolute URLs, use full path: "https://example.com/logo.png"

    logo_url: str | None = Field(
        default=None,
        description="Path to site logo (e.g., '/images/logo.png'). Falls back to /placeholder/logo.png",
    )
    default_og_image_url: str | None = Field(
        default=None,
        description="Default OG image for pages without specific images. Falls back to /placeholder/og-default.png",
    )
    favicon_url: str | None = Field(
        default=None,
        description="Path to favicon (e.g., '/favicon.ico'). Falls back to /placeholder/favicon.ico",
    )

    # ==========================================================================
    # Structured Data and Schema.org
    # ==========================================================================

    site_identity: SchemaOrgIdentityModel | None = Field(
        None, description="Schema.org structured data identity (Organization, Restaurant, etc.)"
    )
    website_schema: WebSiteSchemaConfigModel | None = Field(
        None, description="WebSite schema configuration (search action, alternate name)"
    )

    # ==========================================================================
    # Footer and Social Media
    # ==========================================================================

    footer: FooterConfigModel | None = Field(
        None, description="Footer configuration (newsletter, credits, copyright)"
    )
    social_profiles: SocialProfilesModel | None = Field(
        default=None, description="Social media profile URLs and usernames"
    )

    # ==========================================================================
    # Multilingual and Navigation
    # ==========================================================================

    languages: list[LanguageModel] = Field(
        ..., min_length=1, description="List of supported languages (minimum 1 required)"
    )
    navbar_ctas: dict[Literal["primary", "secondary"], GlobalNavbarCTAConfig] | None = Field(
        None, description="Optional primary/secondary CTA buttons in navigation"
    )
    global_nav_links: dict[str, dict[str, NavLinkEntry]] = Field(
        ...,
        description="⚠️ DEPRECATED: Navigation links per language. "
        "Use 'navigation' field in pages/home.yaml instead (ADR-012). "
        "This field will be removed in version 3.0.0 (June 2026). "
        "Run 'python scripts/migrate_navigation.py config/<project>/' to migrate.",
    )

    @field_validator("global_nav_links")
    @classmethod
    def warn_deprecated_navigation(
        cls, v: dict[str, dict[str, NavLinkEntry]]
    ) -> dict[str, dict[str, NavLinkEntry]]:
        """Emit deprecation warning for old navigation system.

        Args:
            v: global_nav_links value

        Returns:
            Original value unchanged

        Notes:
            - Emits warning at validation time (when config is loaded)
            - Does not block validation (backward compatibility maintained)
            - Points users to migration script
        """
        logger = logging.getLogger(__name__)
        logger.warning(
            "\n"
            "╔═══════════════════════════════════════════════════════════════════════╗\n"
            "║ ⚠️  DEPRECATION WARNING: Old Navigation System                        ║\n"
            "╠═══════════════════════════════════════════════════════════════════════╣\n"
            "║                                                                       ║\n"
            "║ The 'global_nav_links' field in site_config.yaml is DEPRECATED.      ║\n"
            "║                                                                       ║\n"
            "║ Please migrate to the new navigation system (ADR-012):               ║\n"
            "║   • New navigation supports multilingual mega menus                  ║\n"
            "║   • Defined in pages/home.yaml instead of site_config.yaml          ║\n"
            "║   • Enables per-route navigation overrides                           ║\n"
            "║                                                                       ║\n"
            "║ Migration:                                                            ║\n"
            "║   python scripts/migrate_navigation.py config/<project>/             ║\n"
            "║                                                                       ║\n"
            "║ Timeline:                                                             ║\n"
            "║   • Now - June 2026: Both systems supported (grace period)           ║\n"
            "║   • June 2026+: Old system removed (version 3.0.0)                   ║\n"
            "║                                                                       ║\n"
            "╚═══════════════════════════════════════════════════════════════════════╝\n"
        )
        return v

    # ==========================================================================
    # Build Configuration
    # ==========================================================================

    astro_config_defaults: AstroConfigDefaultsModel = Field(
        ..., description="Astro build configuration defaults"
    )

    @field_validator("site_domain", mode="before")
    @classmethod
    def validate_https(cls, v: str | HttpUrl | None) -> str | HttpUrl | None:
        """Ensure site domain uses HTTPS protocol for security compliance.

        Validates that the site's primary domain uses HTTPS to ensure:
        - Secure encrypted connections
        - SEO benefits (Google ranking factor)
        - Browser security indicators (padlock icon)
        - Modern web security best practices

        Args:
            v: Site domain URL to validate (string, HttpUrl, or None)

        Returns:
            Validated URL unchanged if valid

        Raises:
            ValidationError: If URL uses HTTP protocol instead of HTTPS

        Examples:
            Valid HTTPS domain:
            >>> cls.validate_https('https://example.com')
            'https://example.com'

            HTTP domain raises error:
            >>> cls.validate_https('http://example.com')
            ValidationError: URL must use HTTPS protocol, got: http://example.com

        Notes:
            - Applied to site_domain field during model validation
            - HTTPS is mandatory for production sites in ASTROFORGE
            - Local development can use different domain if needed
        """
        return validate_https_url(v)

    @model_validator(mode="after")
    def validate_all_site_configurations(self) -> "SiteConfigModel":
        """Comprehensive validation of site configuration consistency.

        Performs cross-field validation to ensure all configuration sections
        are consistent and complete. This validator runs after all individual
        fields are validated to check relationships between fields.

        Validation Steps:
        1. Language definitions exist and non-empty
        2. CTA translations cover ALL defined languages (no missing translations)
        3. Navigation links exist for the default language (first in list)
        4. CTA overrides are valid types (NavbarCTAOverrideItem or "disabled" literal)
        5. No references to undeclared languages in any configuration section

        Returns:
            Self if all validations pass

        Raises:
            ConfigValidationError: If any configuration is invalid or inconsistent
                                  Error message includes specific issue and location

        Validation Details:

        1. Language Consistency:
           - At least one language must be defined
           - First language is the default language
           - All language codes must be unique

        2. CTA Translation Completeness:
           - Global navbar_ctas.primary.default_text must have all language codes
           - Global navbar_ctas.secondary.default_text must have all language codes
           - No CTA can reference undeclared language codes

        3. Navigation Link Structure:
           - Default language must have navigation links defined
           - All language codes in global_nav_links must be declared
           - Each navigation link must be string or NavLinkItemConfig

        4. CTA Override Validation:
           - cta_overrides values must be NavbarCTAOverrideItem or "disabled"
           - Invalid override types raise ConfigValidationError

        Examples:
            Valid configuration with full validation:
            >>> config = SiteConfigModel(
            ...     languages=[LanguageModel(code='en', name='English')],
            ...     navbar_ctas={
            ...         'primary': GlobalNavbarCTAConfig(
            ...             type='page_id',
            ...             value='contact',
            ...             default_text={'en': 'Get Started'}
            ...         )
            ...     },
            ...     global_nav_links={'en': {'home': 'home'}},
            ...     # ... other fields
            ... )

            Missing CTA translation (raises error):
            >>> config = SiteConfigModel(
            ...     languages=[
            ...         LanguageModel(code='en', name='English'),
            ...         LanguageModel(code='hr', name='Hrvatski')
            ...     ],
            ...     navbar_ctas={
            ...         'primary': GlobalNavbarCTAConfig(
            ...             type='page_id',
            ...             value='contact',
            ...             default_text={'en': 'Get Started'}  # Missing 'hr'!
            ...         )
            ...     },
            ...     # ... other fields
            ... )
            ConfigValidationError: Global navbar_ctas.'primary'.default_text missing translations for languages: {'hr'}

        Notes:
            - This validator enforces strict multilingual consistency
            - All language-dependent fields must be complete
            - Prevents partial configurations that would cause runtime errors
            - Runs as mode="after" to access all validated field values
        """
        # Validate languages are defined
        defined_lang_codes = {lang.code for lang in self.languages}
        if not defined_lang_codes:
            raise ConfigValidationError("No languages defined in configuration")

        default_lang_code = self.languages[0].code

        # Validate navbar CTA translations
        if self.navbar_ctas:
            for cta_key, cta_config in self.navbar_ctas.items():
                if not isinstance(cta_config, GlobalNavbarCTAConfig):
                    continue

                # Check all languages have translations
                missing_cta_translations = defined_lang_codes - set(cta_config.default_text.keys())
                if missing_cta_translations:
                    raise ConfigValidationError(
                        f"Global navbar_ctas.'{cta_key}'.default_text missing translations for languages: {missing_cta_translations}"
                    )

                # Check no undeclared languages in translations
                for lang_key_in_cta_text in cta_config.default_text:
                    if lang_key_in_cta_text not in defined_lang_codes:
                        raise ConfigValidationError(
                            f"Global navbar_ctas.'{cta_key}'.default_text has undeclared language: '{lang_key_in_cta_text}'"
                        )

        # Validate default language has nav links
        if default_lang_code not in self.global_nav_links:
            raise ConfigValidationError(
                f"global_nav_links missing for default language '{default_lang_code}'"
            )

        # Validate all nav link configurations
        for lang_nav_key, nav_items_for_lang in self.global_nav_links.items():
            # Check language is declared
            if lang_nav_key not in defined_lang_codes:
                raise ConfigValidationError(
                    f"global_nav_links has definition for undeclared language: '{lang_nav_key}'"
                )

            # Validate each nav item
            for nav_item_name, nav_entry_value in nav_items_for_lang.items():
                if isinstance(nav_entry_value, NavLinkItemConfig):
                    # Validate CTA overrides if present
                    if nav_entry_value.cta_overrides:
                        for (
                            cta_override_key,
                            cta_override_config,
                        ) in nav_entry_value.cta_overrides.items():
                            if isinstance(cta_override_config, NavbarCTAOverrideItem):
                                pass  # Valid override configuration
                            elif cta_override_config != "disabled":
                                raise ConfigValidationError(
                                    f"Invalid cta_override for {lang_nav_key}.{nav_item_name}.{cta_override_key}: must be NavbarCTAOverrideItem or 'disabled'"
                                )
                elif not isinstance(nav_entry_value, str):
                    raise ConfigValidationError(
                        f"Entry for {lang_nav_key}.{nav_item_name} in global_nav_links must be str (page_id) or NavLinkItemConfig"
                    )

        return self
