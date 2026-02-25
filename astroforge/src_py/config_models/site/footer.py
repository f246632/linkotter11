"""Footer configuration models for site configuration.

This module defines footer-related models including:
- Newsletter signup form configuration
- Footer display options (credits, copyright)

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
"""

from pydantic import (
    BaseModel,
    Field,
)

# =============================================================================
# FOOTER CONFIGURATION
# =============================================================================


class NewsletterConfigModel(BaseModel):
    """Newsletter signup form configuration for site footer.

    Configures an optional newsletter signup form with multilingual support
    and external form handler integration (e.g., Mailchimp, ConvertKit).

    Attributes:
        enabled: Whether newsletter signup is displayed in footer
        title: Newsletter section title translations (e.g., {'en': 'Subscribe', 'hr': 'Pretplatite se'})
        placeholder: Email input placeholder translations
        button_text: Submit button text translations
        form_action: External form handler URL (e.g., Mailchimp webhook)
        privacy_text: Privacy notice text translations

    Examples:
        >>> newsletter = NewsletterConfigModel(
        ...     enabled=True,
        ...     title={'en': 'Stay Updated', 'hr': 'Ostanite u Tijeku'},
        ...     placeholder={'en': 'Your email', 'hr': 'Vaš email'},
        ...     button_text={'en': 'Subscribe', 'hr': 'Pretplati se'},
        ...     form_action='https://example.us1.list-manage.com/subscribe/post',
        ...     privacy_text={'en': 'We respect your privacy', 'hr': 'Poštujemo vašu privatnost'}
        ... )
    """

    enabled: bool = Field(
        default=False, description="Whether newsletter signup is displayed in footer"
    )
    title: dict[str, str] | None = Field(
        None, description="Newsletter section title translations keyed by language code"
    )
    placeholder: dict[str, str] | None = Field(
        None, description="Email input placeholder translations"
    )
    button_text: dict[str, str] | None = Field(None, description="Submit button text translations")
    form_action: str | None = Field(
        None, description="External form handler URL (e.g., Mailchimp webhook)"
    )
    privacy_text: dict[str, str] | None = Field(
        None, description="Privacy notice text translations"
    )


class FooterConfigModel(BaseModel):
    """Site footer configuration including newsletter and credits.

    Controls footer display options including newsletter signup,
    credits/attribution, and custom copyright notices.

    Attributes:
        newsletter: Optional newsletter signup configuration
        show_credits: Whether to show "Powered by ASTROFORGE" credits
        custom_copyright: Custom copyright text translations to override default

    Examples:
        >>> footer = FooterConfigModel(
        ...     newsletter=NewsletterConfigModel(enabled=True, ...),
        ...     show_credits=True,
        ...     custom_copyright={'en': '© 2026 ACME Corp', 'hr': '© 2026 ACME d.o.o.'}
        ... )
    """

    newsletter: NewsletterConfigModel | None = Field(
        None, description="Optional newsletter signup configuration"
    )
    show_credits: bool = Field(
        default=True, description="Whether to show 'Powered by ASTROFORGE' credits"
    )
    custom_copyright: dict[str, str] | None = Field(
        None, description="Custom copyright text translations to override default"
    )
