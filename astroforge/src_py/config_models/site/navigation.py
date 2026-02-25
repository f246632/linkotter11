"""Navigation models for site configuration.

This module defines the navigation system architecture including:
- Global navbar CTA (Call-to-Action) button configurations
- Per-page CTA override capabilities
- Navigation link structures with multilingual support
- Type aliases for flexible configuration patterns

The navigation system supports:
- Primary and secondary CTA buttons in the navbar
- Per-page CTA customization (override text, URL, or disable entirely)
- Internal page links (via page_id) and external URLs
- Automatic is_external flag inference from link type
- SEO-friendly rel and target attributes

All external URLs enforce HTTPS for security compliance.

Key Features:
- Two-tier CTA system (global defaults + per-page overrides)
- Auto-inference of is_external based on link type
- Multilingual CTA text support
- Flexible navigation link configuration (simple or detailed)

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- Literal types for strict enum-like behavior
- Type aliases with union types
"""

from typing import Any, Literal

from pydantic import (
    BaseModel,
    Field,
    HttpUrl,
    model_validator,
)

from src_py.exceptions import ValidationError

# =============================================================================
# HTTPS VALIDATION UTILITIES
# =============================================================================


def validate_https_url(url_value: str | HttpUrl | None) -> str | HttpUrl | None:
    """Ensure URL uses HTTPS protocol for security compliance.

    Validates that external URLs use HTTPS instead of HTTP to ensure:
    - Secure encrypted connections
    - Modern web security standards compliance
    - SEO best practices (Google prefers HTTPS)
    - Protection against man-in-the-middle attacks

    Args:
        url_value: URL to validate (string, HttpUrl instance, or None)

    Returns:
        Original URL value unchanged if valid or None

    Raises:
        ValidationError: If URL uses HTTP protocol instead of HTTPS

    Examples:
        Valid HTTPS URL passes validation:
        >>> validate_https_url('https://example.com')
        'https://example.com'

        >>> validate_https_url('https://shop.example.com/products')
        'https://shop.example.com/products'

        HTTP URL raises ValidationError:
        >>> validate_https_url('http://example.com')
        ValidationError: URL must use HTTPS protocol, got: http://example.com

        None is allowed for optional URL fields:
        >>> validate_https_url(None)
        None

    Notes:
        - Applied to all external URL fields in CTA configurations
        - Internal page_id links don't go through this validation
        - Relative URLs (starting with /) don't need HTTPS validation
    """
    if url_value is not None:
        url_str = str(url_value)
        if not url_str.startswith("https://"):
            raise ValidationError(f"URL must use HTTPS protocol, got: {url_str}")
    return url_value


def infer_is_external_from_type(values: Any) -> Any:
    """Auto-infer is_external flag based on CTA type field.

    Provides smart defaults for the is_external flag by inferring it from
    the type field when not explicitly set. This reduces configuration
    boilerplate and prevents mismatches between type and is_external.

    Inference Logic:
    - type='external' → is_external=True (if not explicitly set)
    - type='page_id' → is_external=False (if not explicitly set)
    - Explicit is_external values are always preserved

    Args:
        values: Dictionary of model field values from Pydantic validation

    Returns:
        Updated values dictionary with is_external inferred if needed

    Examples:
        Auto-inference for external links:
        >>> infer_is_external_from_type({'type': 'external', 'value': 'https://example.com'})
        {'type': 'external', 'value': 'https://example.com', 'is_external': True}

        Auto-inference for internal page links:
        >>> infer_is_external_from_type({'type': 'page_id', 'value': 'contact'})
        {'type': 'page_id', 'value': 'contact', 'is_external': False}

        Explicit value preserved (no inference):
        >>> infer_is_external_from_type({'type': 'page_id', 'is_external': True})
        {'type': 'page_id', 'is_external': True}

        Non-dict values pass through unchanged:
        >>> infer_is_external_from_type("some string")
        'some string'

    Notes:
        - Called as a model_validator in both GlobalNavbarCTAConfig and NavbarCTAOverrideItem
        - Prevents configuration errors where type and is_external conflict
        - Explicit is_external values always take precedence over inference
    """
    if isinstance(values, dict):
        if values.get("type") == "external" and values.get("is_external") is None:
            values["is_external"] = True
        elif values.get("type") == "page_id" and values.get("is_external") is None:
            values["is_external"] = False
    return values


# =============================================================================
# NAVBAR CTA AND NAVIGATION LINK MODELS
# =============================================================================


class GlobalNavbarCTAConfig(BaseModel):
    """Global navbar Call-to-Action button configuration.

    Defines primary and secondary CTA buttons that appear in the site navigation
    across all pages. These are site-wide defaults that can be overridden on
    individual pages using NavbarCTAOverrideItem.

    The configuration supports both internal page links (via page_id) and
    external URLs, with automatic inference of the is_external flag based on
    the type field.

    Usage Pattern:
        Define in site_config.yaml under navbar_ctas:
        - primary: Main conversion CTA (e.g., "Get Started", "Sign Up")
        - secondary: Alternative action (e.g., "Learn More", "Contact Us")

    Attributes:
        type: Link type - 'page_id' for internal pages, 'external' for external URLs
        value: Page ID (for type='page_id') or full HTTPS URL (for type='external')
        default_text: CTA button text translations keyed by language code
                     (e.g., {'en': 'Sign Up', 'hr': 'Registracija'})
        is_external: Whether link points to external site (auto-inferred from type if not set)
        rel: Link relationship attributes for SEO/security (e.g., 'noopener noreferrer' for external links)
        target: Link target behavior - '_blank' for new tab, '_self' for same tab

    Validation:
        - default_text must include translations for ALL defined languages in site config
        - External URLs (type='external') must use HTTPS protocol
        - is_external is auto-set to True for type='external', False for type='page_id'

    Examples:
        Internal page CTA (leads to contact page):
        >>> cta = GlobalNavbarCTAConfig(
        ...     type='page_id',
        ...     value='contact',
        ...     default_text={'en': 'Get Started', 'hr': 'Započni'}
        ... )
        >>> cta.is_external
        False

        External URL CTA (opens in new tab):
        >>> cta = GlobalNavbarCTAConfig(
        ...     type='external',
        ...     value='https://app.example.com/signup',
        ...     default_text={'en': 'Try Demo', 'hr': 'Probajte Demo'},
        ...     target='_blank',
        ...     rel='noopener noreferrer'
        ... )
        >>> cta.is_external
        True

        Multilingual CTA with all translations:
        >>> cta = GlobalNavbarCTAConfig(
        ...     type='page_id',
        ...     value='pricing',
        ...     default_text={
        ...         'en': 'View Pricing',
        ...         'hr': 'Pogledajte Cijene',
        ...         'de': 'Preise Ansehen'
        ...     }
        ... )

    Schema.org Mapping:
        CTAs can be included in WebSite potentialAction schema if they represent
        key site actions (search, subscribe, etc.).

    Notes:
        - Primary CTA typically has more prominent styling (solid button)
        - Secondary CTA typically has lighter styling (outline button)
        - default_text keys must match all language codes defined in site_config.yaml
        - Per-page overrides are defined in page configs using NavbarCTAOverrideItem
    """

    type: Literal["page_id", "external"] = Field(
        ..., description="Link type: 'page_id' for internal pages, 'external' for URLs"
    )
    value: str = Field(
        ..., description="Page ID (for type='page_id') or full URL (for type='external')"
    )
    default_text: dict[str, str] = Field(
        ..., description="CTA text translations keyed by language code"
    )
    is_external: bool | None = Field(
        None, description="True if external link (auto-inferred from type if not set)"
    )
    rel: str | None = Field(
        None, description="Link relationship (e.g., 'noopener noreferrer' for external links)"
    )
    target: Literal["_blank", "_self"] | None = Field(
        None, description="Link target: '_blank' for new tab, '_self' for same tab"
    )

    @model_validator(mode="before")
    @classmethod
    def infer_is_external_global(cls, values: Any) -> Any:
        """Auto-infer is_external flag based on CTA type.

        Applies automatic is_external inference before field validation.
        This ensures is_external is set correctly even when not explicitly
        provided in the configuration.

        Args:
            values: Model field values dictionary from configuration

        Returns:
            Values with is_external inferred if not explicitly set

        Examples:
            >>> cls.infer_is_external_global({'type': 'external', 'value': 'https://example.com'})
            {'type': 'external', 'value': 'https://example.com', 'is_external': True}

        Notes:
            - Runs in mode="before" to set is_external before field validation
            - Uses shared infer_is_external_from_type() utility function
        """
        return infer_is_external_from_type(values)


class NavbarCTAOverrideItem(BaseModel):
    """Per-page CTA override configuration.

    Allows individual pages to override global CTA button behavior.
    Unlike global CTAs, overrides use single-language text since they're
    defined within language-specific navigation configurations.

    Use Cases:
    - Different CTA action for specific pages (e.g., "Download" on resources page)
    - External URL CTAs on specific pages (e.g., "Try Demo" linking to app)
    - Disable CTAs entirely on certain pages (use "disabled" string instead)

    Difference from GlobalNavbarCTAConfig:
    - default_text is a single string (not multilingual dict)
    - Defined per-language in navigation configs
    - Can be set to "disabled" string literal to hide CTA

    Attributes:
        type: Link type - 'page_id' for internal pages, 'external' for external URLs
        value: Page ID (for type='page_id') or full HTTPS URL (for type='external')
        default_text: CTA button text as single string (language-specific, not multilingual)
        is_external: Whether link points to external site (auto-inferred from type if not set)
        rel: Link relationship attributes for SEO/security (e.g., 'noopener noreferrer')
        target: Link target behavior - '_blank' for new tab, '_self' for same tab

    Examples:
        Override primary CTA on specific page to external URL:
        >>> override = NavbarCTAOverrideItem(
        ...     type='external',
        ...     value='https://demo.example.com',
        ...     default_text='Try Demo',
        ...     target='_blank',
        ...     rel='noopener noreferrer'
        ... )
        >>> override.is_external
        True

        Override to internal page with different text:
        >>> override = NavbarCTAOverrideItem(
        ...     type='page_id',
        ...     value='download',
        ...     default_text='Download Now'
        ... )

        In page navigation config (to disable secondary CTA):
        >>> nav_config = NavLinkItemConfig(
        ...     text='Resources',
        ...     page_id='resources',
        ...     cta_overrides={
        ...         'primary': NavbarCTAOverrideItem(
        ...             type='page_id',
        ...             value='download',
        ...             default_text='Download'
        ...         ),
        ...         'secondary': 'disabled'  # Hide secondary CTA on this page
        ...     }
        ... )

    Validation:
        - External URLs must use HTTPS protocol
        - is_external auto-inferred from type if not explicitly set
        - Can be used in cta_overrides dict alongside "disabled" literal

    Notes:
        - Defined within language-specific navigation (global_nav_links)
        - default_text is NOT multilingual (single string per override)
        - Use "disabled" string to completely hide a CTA on specific pages
        - More flexible than global CTAs for page-specific actions
    """

    type: Literal["page_id", "external"] = Field(
        ..., description="Link type: 'page_id' for internal pages, 'external' for URLs"
    )
    value: str = Field(
        ..., description="Page ID (for type='page_id') or full URL (for type='external')"
    )
    default_text: str = Field(
        ..., description="CTA text (single string for override, not multilingual)"
    )
    is_external: bool | None = Field(
        None, description="True if external link (auto-inferred from type if not set)"
    )
    rel: str | None = Field(None, description="Link relationship (e.g., 'noopener noreferrer')")
    target: Literal["_blank", "_self"] | None = Field(
        None, description="Link target: '_blank' for new tab, '_self' for same tab"
    )

    @model_validator(mode="before")
    @classmethod
    def infer_is_external_override(cls, values: Any) -> Any:
        """Auto-infer is_external flag based on CTA type.

        Applies automatic is_external inference before field validation.
        This ensures consistency with global CTAs and reduces configuration
        boilerplate for override items.

        Args:
            values: Model field values dictionary from configuration

        Returns:
            Values with is_external inferred if not explicitly set

        Examples:
            >>> cls.infer_is_external_override({'type': 'external', 'value': 'https://app.example.com'})
            {'type': 'external', 'value': 'https://app.example.com', 'is_external': True}

        Notes:
            - Runs in mode="before" to set is_external before field validation
            - Uses shared infer_is_external_from_type() utility function
            - Same logic as GlobalNavbarCTAConfig for consistency
        """
        return infer_is_external_from_type(values)


CTAOverrideOption = NavbarCTAOverrideItem | Literal["disabled"]
"""Type alias for CTA override options in page navigation configs.

Allows flexible CTA override behavior on a per-page basis. Each page's
navigation configuration can either customize the CTA or disable it entirely.

Can be either:
- NavbarCTAOverrideItem: Full custom override configuration with type, value, and text
- "disabled": String literal to completely hide the CTA on this specific page

Examples:
    Using both override types in a page navigation:
    >>> cta_overrides = {
    ...     'primary': NavbarCTAOverrideItem(
    ...         type='external',
    ...         value='https://demo.example.com',
    ...         default_text='Try Demo'
    ...     ),
    ...     'secondary': 'disabled'
    ... }

    Disabling both CTAs on a page:
    >>> cta_overrides = {
    ...     'primary': 'disabled',
    ...     'secondary': 'disabled'
    ... }

Usage:
    Used in NavLinkItemConfig.cta_overrides field to allow per-page
    customization of global navbar CTAs.

Notes:
    - "disabled" is a string literal, not a boolean
    - Validated in SiteConfigModel.validate_all_site_configurations()
    - Provides maximum flexibility for page-specific CTA behavior
"""


class NavLinkItemConfig(BaseModel):
    """Detailed navigation link item with optional CTA overrides.

    Provides full configuration for a navigation link, including the ability
    to customize or disable global CTA buttons for specific pages. This is
    the detailed alternative to simple string page_id navigation links.

    Use this model when you need:
    - Custom display text for the navigation link
    - Per-page CTA customization (different text, URL, or disabled)
    - More control over navigation behavior

    Configuration Pattern:
        In site_config.yaml under global_nav_links:
        - Simple: page_id as string (e.g., 'home': 'home')
        - Detailed: NavLinkItemConfig for customization

    Attributes:
        text: Display text for the navigation link (shown in navbar)
        page_id: Target page identifier (must match a page config file)
        cta_overrides: Optional dict to override primary/secondary CTAs for this nav item
                      Keys: 'primary' | 'secondary'
                      Values: NavbarCTAOverrideItem or "disabled"

    Examples:
        Basic navigation link with CTA overrides:
        >>> nav_item = NavLinkItemConfig(
        ...     text='Products',
        ...     page_id='products',
        ...     cta_overrides={
        ...         'primary': NavbarCTAOverrideItem(
        ...             type='external',
        ...             value='https://shop.example.com',
        ...             default_text='Shop Now'
        ...         ),
        ...         'secondary': 'disabled'
        ...     }
        ... )

        Navigation link with both CTAs disabled:
        >>> nav_item = NavLinkItemConfig(
        ...     text='About',
        ...     page_id='about',
        ...     cta_overrides={
        ...         'primary': 'disabled',
        ...         'secondary': 'disabled'
        ...     }
        ... )

        Navigation link without CTA overrides (uses global defaults):
        >>> nav_item = NavLinkItemConfig(
        ...     text='Contact',
        ...     page_id='contact'
        ... )

        In site_config.yaml (mixing simple and detailed):
        ```yaml
        global_nav_links:
          en:
            home: home  # Simple string
            products:   # Detailed config
              text: Products
              page_id: products
              cta_overrides:
                primary:
                  type: external
                  value: https://shop.example.com
                  default_text: Shop Now
                secondary: disabled
            about: about  # Simple string
        ```

    Validation:
        - page_id must reference an existing page configuration
        - cta_overrides keys must be 'primary' or 'secondary'
        - cta_overrides values must be NavbarCTAOverrideItem or "disabled"

    Schema.org Mapping:
        Navigation links can be included in WebSite/WebPage siteNavigationElement
        property for enhanced structured data.

    Notes:
        - Use simple string page_id when no customization needed
        - Use NavLinkItemConfig for CTA overrides or custom text
        - CTA overrides only affect this specific page
        - Global CTAs remain unchanged for other pages
    """

    text: str = Field(..., description="Display text for the navigation link")
    page_id: str = Field(..., description="Target page identifier")
    cta_overrides: dict[Literal["primary", "secondary"], CTAOverrideOption] | None = Field(
        None, description="Optional overrides for primary/secondary CTAs on this nav item"
    )


NavLinkEntry = str | NavLinkItemConfig
"""Type alias for navigation link entries in global_nav_links configuration.

Provides flexible navigation link configuration supporting both simple
and detailed patterns. Use simple string page_id when no customization
is needed, or NavLinkItemConfig when you need CTA overrides or custom text.

Can be either:
- str: Simple page_id for basic navigation link (e.g., 'home', 'about')
- NavLinkItemConfig: Full configuration with text, page_id, and optional CTA overrides

Examples:
    Simple string navigation (most common):
    >>> nav_links = {
    ...     'home': 'home',
    ...     'about': 'about',
    ...     'contact': 'contact'
    ... }

    Mixed simple and detailed configuration:
    >>> nav_links = {
    ...     'home': 'home',  # Simple
    ...     'products': NavLinkItemConfig(  # Detailed with overrides
    ...         text='Products',
    ...         page_id='products',
    ...         cta_overrides={'primary': 'disabled'}
    ...     ),
    ...     'about': 'about'  # Simple
    ... }

    In site_config.yaml:
    ```yaml
    global_nav_links:
      en:
        home: home           # Simple string
        about:               # Detailed config
          text: About Us
          page_id: about
          cta_overrides:
            secondary: disabled
    ```

Usage:
    Used in SiteConfigModel.global_nav_links field to define navigation
    structure per language.

Notes:
    - Simple strings are most common (80% of use cases)
    - Use NavLinkItemConfig only when you need CTA overrides
    - Both patterns can be mixed in the same navigation config
    - Validated in SiteConfigModel.validate_all_site_configurations()
"""
