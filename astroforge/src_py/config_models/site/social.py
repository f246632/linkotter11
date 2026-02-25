"""Social media profile models for site configuration.

This module defines social media profile configuration used for:
- Schema.org structured data (Organization.sameAs property)
- Social sharing meta tags (Twitter, Facebook, etc.)
- Site-wide social media integration

All URL fields enforce HTTPS for security compliance. The model is flexible
and allows additional custom social platforms via Pydantic's extra='allow'.

Key Features:
- HTTPS validation on all URL fields
- Username fields for platforms with profile pages (Twitter, Instagram)
- Direct URL fields for platforms requiring full URLs
- Extensible for custom social platforms

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- Field validators with enhanced type hints
"""

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
)

from .navigation import validate_https_url

# =============================================================================
# SOCIAL MEDIA PROFILES
# =============================================================================


class SocialProfilesModel(BaseModel):
    """Social media profile configuration for Schema.org and social sharing.

    Provides standardized social media profile fields with automatic HTTPS validation.
    Used in site configuration to populate:
    - Schema.org Organization/Person sameAs property (JSON-LD)
    - Open Graph profile meta tags
    - Social sharing buttons and links

    All URL fields are validated to enforce HTTPS for security compliance.
    Username fields (Twitter, Instagram) store just the handle without @ symbol.

    The model is extensible via extra='allow', allowing custom social platforms
    to be added without modifying the schema.

    Attributes:
        twitter_username: Twitter/X username without @ symbol (e.g., 'astroforge')
        facebook_page_url: Full HTTPS URL to Facebook page
        instagram_username: Instagram username without @ symbol (e.g., 'astroforge_official')
        linkedin_company_url: Full HTTPS URL to LinkedIn company page
        github_organization_url: Full HTTPS URL to GitHub organization
        youtube_channel_url: Full HTTPS URL to YouTube channel
        pinterest_url: Full HTTPS URL to Pinterest profile

    Schema.org Mapping:
        All non-None URL fields are collected into the Organization.sameAs array
        for structured data. Username fields are converted to full URLs:
        - twitter_username → https://twitter.com/{username}
        - instagram_username → https://instagram.com/{username}

    Examples:
        Basic social profile configuration:
        >>> profiles = SocialProfilesModel(
        ...     twitter_username='astroforge',
        ...     facebook_page_url='https://facebook.com/astroforge',
        ...     linkedin_company_url='https://linkedin.com/company/astroforge'
        ... )

        With custom social platform (extra='allow'):
        >>> profiles = SocialProfilesModel(
        ...     twitter_username='mycompany',
        ...     mastodon_url='https://mastodon.social/@mycompany',
        ...     discord_server_url='https://discord.gg/myserver'
        ... )

        All usernames provided without @ symbol:
        >>> profiles = SocialProfilesModel(
        ...     twitter_username='johndoe',  # NOT '@johndoe'
        ...     instagram_username='jane_photos'  # NOT '@jane_photos'
        ... )

    Validation:
        - All *_url fields must use HTTPS (HTTP is rejected)
        - Username fields accept any string (no @ validation needed)
        - None/null values are allowed for all fields (all optional)

    Notes:
        - Use twitter_username for the Twitter/X handle, not full URL
        - Use instagram_username for Instagram handle, not full URL
        - All other platforms require full HTTPS URLs
        - Extra fields are preserved for custom social platforms
    """

    twitter_username: str | None = Field(None, description="Twitter/X username (without @ symbol)")
    facebook_page_url: HttpUrl | None = Field(
        None, description="Full URL to Facebook page (HTTPS required)"
    )
    instagram_username: str | None = Field(
        None, description="Instagram username (without @ symbol)"
    )
    linkedin_company_url: HttpUrl | None = Field(
        None, description="Full URL to LinkedIn company page (HTTPS required)"
    )
    github_organization_url: HttpUrl | None = Field(
        None, description="Full URL to GitHub organization (HTTPS required)"
    )
    youtube_channel_url: HttpUrl | None = Field(
        None, description="Full URL to YouTube channel (HTTPS required)"
    )
    pinterest_url: HttpUrl | None = Field(
        None, description="Full URL to Pinterest profile (HTTPS required)"
    )

    @field_validator(
        "facebook_page_url",
        "linkedin_company_url",
        "github_organization_url",
        "youtube_channel_url",
        "pinterest_url",
        mode="before",
    )
    @classmethod
    def validate_https(cls, v: str | HttpUrl | None) -> str | HttpUrl | None:
        """Ensure all social profile URLs use HTTPS protocol for security.

        Validates that URL fields use HTTPS instead of HTTP to ensure
        secure connections. This is critical for:
        - Security: Prevents man-in-the-middle attacks
        - SEO: Google prefers HTTPS links
        - Schema.org: Best practice for structured data URLs

        Args:
            v: URL value to validate (string, HttpUrl, or None)

        Returns:
            Original URL value if valid or None

        Raises:
            ValidationError: If URL uses HTTP protocol instead of HTTPS

        Examples:
            >>> # Valid HTTPS URL passes through
            >>> cls.validate_https('https://facebook.com/page')
            'https://facebook.com/page'

            >>> # HTTP URL raises ValidationError
            >>> cls.validate_https('http://facebook.com/page')
            ValidationError: URL must use HTTPS protocol, got: http://facebook.com/page

            >>> # None is allowed (optional fields)
            >>> cls.validate_https(None)
            None

        Notes:
            - Applied to all *_url fields except username fields
            - Username fields (twitter_username, instagram_username) don't need validation
            - Custom social platform URLs added via extra='allow' should also use HTTPS
        """
        return validate_https_url(v)

    model_config = ConfigDict(extra="allow")  # Allow additional custom social profile fields
