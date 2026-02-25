"""Common Pydantic models shared across ASTROFORGE configuration.

This module provides foundational models used throughout the configuration system:
- Language configuration for multilingual support
- Button models for CTAs and navigation
- FAQ item models for structured Q&A content
- Social media image models (Open Graph, Twitter Cards)

All models enforce strict validation including HTTPS-only URLs for security.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator
- F-string enhancements for error messages
"""

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator

from src_py.exceptions import ValidationError

# =============================================================================
# HTTPS VALIDATION UTILITIES
# =============================================================================


def validate_https_url(url_value: str | HttpUrl | None) -> str | HttpUrl | None:
    """Ensure URL uses HTTPS protocol for security.

    Args:
        url_value: URL to validate (string, HttpUrl, or None)

    Returns:
        Original URL value if valid

    Raises:
        ValidationError: If URL uses HTTP instead of HTTPS

    Examples:
        >>> validate_https_url('https://example.com')
        'https://example.com'

        >>> validate_https_url('http://example.com')
        ValidationError: URL must use HTTPS protocol, got: http://example.com
    """
    if url_value is not None:
        url_str = str(url_value)
        if not url_str.startswith("https://"):
            raise ValidationError(f"URL must use HTTPS protocol, got: {url_str}")
    return url_value


# =============================================================================
# LANGUAGE CONFIGURATION
# =============================================================================


class LanguageModel(BaseModel):
    """Language configuration for multilingual site support.

    Attributes:
        code: ISO 639-1 language code (e.g., 'en', 'hr', 'de')
        name: Human-readable language name (e.g., 'English', 'Hrvatski')
        og_locale: Optional Open Graph locale (e.g., 'en_US', 'hr_HR')

    Examples:
        >>> lang = LanguageModel(code='en', name='English', og_locale='en_US')
        >>> lang.code
        'en'
    """

    code: str = Field(..., description="ISO 639-1 language code", min_length=2, max_length=10)
    name: str = Field(..., description="Human-readable language name")
    og_locale: str | None = Field(
        None, description="Open Graph locale for social media (e.g., 'en_US')"
    )


# =============================================================================
# BUTTON & CTA MODELS
# =============================================================================


class ButtonModel(BaseModel):
    """Button/CTA configuration with link attributes.

    Supports both internal page links and external URLs with proper
    attributes for security and accessibility.

    Attributes:
        type: Visual style variant ('primary' or 'secondary')
        text: Button label text
        url: Target URL (internal path or external HTTPS URL)
        is_external: Whether link points to external site
        rel: Link relationship (e.g., 'nofollow', 'noopener')
        target: Link target ('_blank' for new tab, '_self' for same tab)
        variant: Optional custom styling variant
        is_draft: If True, redirects to homepage (for unpublished content)

    Examples:
        >>> btn = ButtonModel(
        ...     type='primary',
        ...     text='Learn More',
        ...     url='/about',
        ...     is_external=False
        ... )
    """

    type: Literal["primary", "secondary"] = Field(..., description="Button visual style variant")
    text: str = Field(..., description="Button label text displayed to users")
    url: str = Field(..., description="Target URL (internal path or external HTTPS URL)")
    is_external: bool = Field(False, description="True if link points to external site")
    rel: str | None = Field(
        None, description="Link relationship attribute (e.g., 'noopener noreferrer')"
    )
    target: Literal["_blank", "_self"] | None = Field(
        None, description="Link target: '_blank' for new tab, '_self' for same tab"
    )
    variant: str | None = Field(None, description="Optional custom styling variant override")
    is_draft: bool = Field(
        False, description="If True, redirects to homepage (for unpublished resources)"
    )

    @model_validator(mode="after")
    def validate_external_link_security(self) -> "ButtonModel":
        """Ensure external links have proper security attributes.

        Automatically sets appropriate 'rel' and 'target' for external links
        if not explicitly provided.

        Returns:
            Self with validated attributes
        """
        if self.is_external:
            # External links should open in new tab by default
            if self.target is None:
                self.target = "_blank"

            # External links should have security attributes
            if self.rel is None:
                self.rel = "noopener noreferrer"

        return self


# =============================================================================
# FAQ MODELS
# =============================================================================


class FAQItemModel(BaseModel):
    """FAQ (Frequently Asked Question) item for structured Q&A content.

    Used for FAQ sections with proper Schema.org markup.

    Attributes:
        question: The question text
        answer: The answer text (can include HTML)
        tags: Optional categorization tags for filtering

    Examples:
        >>> faq = FAQItemModel(
        ...     question='What is ASTROFORGE?',
        ...     answer='A web framework for the AI era.',
        ...     tags=['general', 'introduction']
        ... )
    """

    question: str = Field(..., description="The question text")
    answer: str = Field(..., description="The answer text (can include HTML)")
    tags: list[str] = Field(
        default_factory=list, description="Optional categorization tags for filtering/grouping"
    )


# =============================================================================
# SOCIAL MEDIA IMAGE MODELS
# =============================================================================


class OpenGraphImageModel(BaseModel):
    """Open Graph image metadata for social media sharing.

    Provides comprehensive image metadata for Facebook, LinkedIn, and
    other platforms that support Open Graph protocol.

    All URLs MUST use HTTPS for security.

    Attributes:
        url: Primary image URL (HTTPS required)
        secure_url: Explicit HTTPS URL (auto-set from url if not provided)
        type: MIME type (e.g., 'image/jpeg', 'image/png')
        width: Image width in pixels
        height: Image height in pixels
        alt: Alternative text for accessibility

    Examples:
        >>> og = OpenGraphImageModel(
        ...     url='https://example.com/image.jpg',
        ...     width=1200,
        ...     height=630,
        ...     alt='Product photo'
        ... )
    """

    url: HttpUrl = Field(..., description="Primary image URL (HTTPS required)")
    secure_url: HttpUrl | None = Field(
        None, description="Explicit HTTPS URL (auto-set if not provided)"
    )
    type: str | None = Field(None, description="Image MIME type (e.g., 'image/jpeg')")
    width: int | None = Field(None, description="Image width in pixels", ge=1)
    height: int | None = Field(None, description="Image height in pixels", ge=1)
    alt: str = Field(..., description="Alternative text for accessibility")

    @field_validator("url", "secure_url", mode="before")
    @classmethod
    def validate_https(cls, v: str | HttpUrl | None) -> str | HttpUrl | None:
        """Ensure image URLs use HTTPS protocol.

        Args:
            v: URL value to validate

        Returns:
            Validated URL

        Raises:
            ValidationError: If URL uses HTTP instead of HTTPS
        """
        return validate_https_url(v)

    @model_validator(mode="after")
    def ensure_secure_url_set(self) -> "OpenGraphImageModel":
        """Auto-populate secure_url from url if not explicitly provided.

        Since we enforce HTTPS on all URLs, the url field is always secure.
        This method ensures secure_url mirrors url for platforms that
        explicitly check for it.

        Returns:
            Self with secure_url set
        """
        if self.url and not self.secure_url:
            self.secure_url = self.url

        return self


class TwitterImageModel(BaseModel):
    """Twitter Card image metadata for Twitter/X sharing.

    Provides image metadata specifically for Twitter Card protocol.
    All URLs MUST use HTTPS for security.

    Attributes:
        url: Image URL (HTTPS required)
        alt: Alternative text for accessibility

    Examples:
        >>> twitter = TwitterImageModel(
        ...     url='https://example.com/twitter-card.jpg',
        ...     alt='Product showcase'
        ... )
    """

    url: HttpUrl = Field(..., description="Image URL (HTTPS required)")
    alt: str = Field(..., description="Alternative text for accessibility")

    @field_validator("url", mode="before")
    @classmethod
    def validate_https(cls, v: str | HttpUrl | None) -> str | HttpUrl | None:
        """Ensure image URL uses HTTPS protocol.

        Args:
            v: URL value to validate

        Returns:
            Validated URL

        Raises:
            ValidationError: If URL uses HTTP instead of HTTPS
        """
        return validate_https_url(v)
