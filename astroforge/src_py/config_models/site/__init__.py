"""Site configuration package for ASTROFORGE framework.

This package provides all site-wide configuration models organized into logical modules:

Navigation Models (.navigation):
    - GlobalNavbarCTAConfig: Global CTA button configuration with per-page overrides
    - NavbarCTAOverrideItem: Per-page CTA override specification
    - CTAOverrideOption: CTA override options (hide, replace, or use global)
    - NavLinkItemConfig: Navigation link item with multilingual support
    - NavLinkEntry: Individual navigation link with URL and display text

Social Media Models (.social):
    - SocialProfilesModel: Social media profile URLs for footer/header display

Schema.org Models (.schema):
    - SchemaOrgIdentityModel: Universal organization identity for JSON-LD structured data
    - WebSiteSchemaConfigModel: WebSite schema for enhanced search features (Sitelinks Search Box)

Footer Models (.footer):
    - NewsletterConfigModel: Newsletter signup form configuration with multilingual support
    - FooterConfigModel: Footer display options (newsletter, credits, copyright)

Main Configuration Models (.config):
    - AstroConfigDefaultsModel: Astro build configuration defaults
    - SiteConfigModel: Root site configuration model aggregating all sub-models

All models are re-exported from this __init__.py for backward compatibility and convenience.

Model Relationships:
    SiteConfigModel
    ├── navigation: GlobalNavbarCTAConfig (CTA button configuration)
    ├── nav_links: list[NavLinkItemConfig] (Navigation menu items)
    ├── social_profiles: SocialProfilesModel (Social media links)
    ├── schema_org_identity: SchemaOrgIdentityModel (Organization structured data)
    ├── website_schema: WebSiteSchemaConfigModel (WebSite JSON-LD features)
    ├── footer: FooterConfigModel (Footer configuration)
    │   └── newsletter: NewsletterConfigModel (Newsletter signup)
    └── astro_config: AstroConfigDefaultsModel (Build settings)

Examples:
    Basic import:
        >>> from src_py.config_models.site import SiteConfigModel, GlobalNavbarCTAConfig

    Navigation configuration:
        >>> from src_py.config_models.site import NavLinkItemConfig, NavLinkEntry
        >>> nav_link = NavLinkItemConfig(
        ...     type='internal',
        ...     link_data=NavLinkEntry(url='/about', display_text={'en': 'About Us'})
        ... )

    Schema.org identity:
        >>> from src_py.config_models.site import SchemaOrgIdentityModel
        >>> identity = SchemaOrgIdentityModel(
        ...     type='Organization',
        ...     name='ACME Corp',
        ...     description='Leading provider of innovative solutions'
        ... )

    Footer with newsletter:
        >>> from src_py.config_models.site import FooterConfigModel, NewsletterConfigModel
        >>> footer = FooterConfigModel(
        ...     newsletter=NewsletterConfigModel(
        ...         enabled=True,
        ...         title={'en': 'Subscribe'},
        ...         form_action='https://example.com/subscribe'
        ...     ),
        ...     show_credits=True
        ... )

Python 3.14.2 Features Used:
    - Type annotations without string quotes (PEP 649)
    - Modern type hints with | operator instead of Optional/Union
    - Pydantic v2 with Field() descriptors

Package Architecture
====================

The site configuration system follows a hierarchical composition pattern:

SiteConfigModel (Root)
├── AstroConfigDefaultsModel: Build and deployment settings
├── GlobalNavbarCTAConfig: Global call-to-action button
│   └── NavbarCTAOverrideItem[]: Per-page CTA overrides
├── NavLinkItemConfig[]: Navigation menu items
├── SocialProfilesModel: Social media profiles
├── SchemaOrgIdentityModel: Organization identity for structured data
├── WebSiteSchemaConfigModel: WebSite schema configuration
└── FooterConfigModel: Footer appearance and content
    └── NewsletterConfigModel: Newsletter signup form

Each submodel handles a specific concern:
- Navigation: Global menu structure with per-page customization
- Social: Brand presence across social platforms
- Schema.org: Structured data for search engines
- Footer: Copyright, credits, newsletter signup

Validation and Cross-References
================================

The site configuration enforces:
- All navigation URLs start with / or http/https
- Social media URLs are valid and use HTTPS
- Schema.org identity fields are properly formatted
- Newsletter forms have valid action URLs
- No circular references in override configurations

Integration with Page Configuration
====================================

SiteConfigModel interacts with page-level config:
- SiteConfigModel defines global CTA button
- Pages can override via NavbarCTAOverrideItem
- Footer configuration applies to all pages
- Schema.org identity appears on all pages unless overridden

See Also
========

- PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ - Creating site configs
- src_py/config_models/sections/ - Page section models
- src_py/config_models/page.py - Page-level configuration
- src_py/config_models/common.py - Shared models (ButtonModel, etc.)
- templates_astro/src/layouts/ - Astro layouts using site config
"""

# Navigation models
# Main configuration models
from .config import (
    AstroConfigDefaultsModel,
    SiteConfigModel,
)

# Footer models
from .footer import (
    FooterConfigModel,
    NewsletterConfigModel,
)
from .navigation import (
    CTAOverrideOption,
    GlobalNavbarCTAConfig,
    NavbarCTAOverrideItem,
    NavLinkEntry,
    NavLinkItemConfig,
    infer_is_external_from_type,
    validate_https_url,
)

# Schema.org models
from .schema import (
    SchemaOrgIdentityModel,
    WebSiteSchemaConfigModel,
)

# Social media models
from .social import SocialProfilesModel

__all__ = [
    # Navigation
    "GlobalNavbarCTAConfig",
    "NavbarCTAOverrideItem",
    "CTAOverrideOption",
    "NavLinkItemConfig",
    "NavLinkEntry",
    "validate_https_url",
    "infer_is_external_from_type",
    # Social
    "SocialProfilesModel",
    # Schema.org
    "SchemaOrgIdentityModel",
    "WebSiteSchemaConfigModel",
    # Footer
    "NewsletterConfigModel",
    "FooterConfigModel",
    # Config
    "AstroConfigDefaultsModel",
    "SiteConfigModel",
]
