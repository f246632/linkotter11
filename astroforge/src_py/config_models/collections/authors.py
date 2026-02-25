"""Author profile models for ASTROFORGE collection framework.

This module defines author-related models for content attribution and E-A-T
(Expertise, Authority, Trust) signals:
- Author credentials and certifications
- Social media profiles
- Employer/organization affiliations
- Language-specific author content

Authors are collection items that can be referenced from blog posts and
other content types for attribution and Schema.org Person structured data.

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AuthorCredentialModel(BaseModel):
    """Author credential or certification for E-A-T (Expertise, Authority, Trust).

    Represents professional credentials to establish author credibility
    for SEO and trust signals.

    Attributes:
        type: Credential type (certification, degree, or award)
        name: Credential name (e.g., 'Google Analytics Certified')
        issuer: Issuing organization (e.g., 'Google')
        date_issued: ISO 8601 date when credential was issued (YYYY-MM-DD)

    Examples:
        >>> cert = AuthorCredentialModel(
        ...     type='certification',
        ...     name='AWS Certified Solutions Architect',
        ...     issuer='Amazon Web Services',
        ...     date_issued='2023-06-15'
        ... )
    """

    type: Literal["certification", "degree", "award"] = Field(
        default="certification", description="Type of credential"
    )
    name: str = Field(..., description="Credential name")
    issuer: str | None = Field(None, description="Issuing organization or institution")
    date_issued: str | None = Field(None, description="Date issued in YYYY-MM-DD format")


class AuthorSocialModel(BaseModel):
    """Social media profiles for an author.

    Used for Schema.org Person sameAs links and social attribution.
    All usernames should be provided without @ symbol.

    Attributes:
        twitter: Twitter/X username (without @)
        instagram: Instagram username (without @)
        linkedin: LinkedIn profile URL or username
        youtube: YouTube channel URL
        github: GitHub username or profile URL
        website: Personal website URL

    Examples:
        >>> social = AuthorSocialModel(
        ...     twitter='johndoe',
        ...     linkedin='john-doe-123',
        ...     github='johndoe',
        ...     website='https://johndoe.com'
        ... )
    """

    twitter: str | None = Field(None, description="Twitter/X username (without @ symbol)")
    instagram: str | None = Field(None, description="Instagram username (without @ symbol)")
    linkedin: str | None = Field(None, description="LinkedIn profile URL or username")
    youtube: str | None = Field(None, description="YouTube channel URL")
    github: str | None = Field(None, description="GitHub username or profile URL")
    website: str | None = Field(None, description="Personal website URL")


class AuthorEmployerModel(BaseModel):
    """Organization an author works for.

    Used for Schema.org Person affiliation and professional context.

    Attributes:
        name: Organization name
        url: Organization website URL

    Examples:
        >>> employer = AuthorEmployerModel(
        ...     name='ACME Corporation',
        ...     url='https://acme.com'
        ... )
    """

    name: str = Field(..., description="Organization name")
    url: str | None = Field(None, description="Organization website URL")


class AuthorLangContentModel(BaseModel):
    """Language-specific content for an author profile.

    Represents complete author information in a single language.
    Used for author archive pages and post attribution.

    Attributes:
        name: Author full name
        title: Professional title or role
        bio: Full biography text (can include HTML)
        short_bio: Brief bio for compact displays (1-2 sentences)
        image: Author photo URL or path
        credentials: List of professional credentials
        social: Social media profile links
        employer: Current employer information
        knows_about: Subject matter expertise areas for Schema.org
        seo_title: Custom SEO title for author page
        seo_description: Custom meta description for author page

    Examples:
        >>> author = AuthorLangContentModel(
        ...     name='John Doe',
        ...     title='Senior Web Developer',
        ...     bio='John has 10 years of experience...',
        ...     short_bio='Senior developer specializing in React and TypeScript',
        ...     knows_about=['Web Development', 'React', 'TypeScript', 'Node.js']
        ... )
    """

    name: str = Field(..., description="Author full name")
    title: str | None = Field(
        None, description="Professional title or role (e.g., 'Senior Developer')"
    )
    bio: str = Field(..., description="Full biography text (can include HTML)")
    short_bio: str | None = Field(
        None, description="Brief bio for compact displays (1-2 sentences)"
    )
    image: str | None = Field(None, description="Author photo URL or path")
    credentials: list[AuthorCredentialModel] = Field(
        default_factory=list, description="Professional credentials for E-A-T signals"
    )
    social: AuthorSocialModel | None = Field(None, description="Social media profile links")
    employer: AuthorEmployerModel | None = Field(None, description="Current employer information")
    knows_about: list[str] = Field(
        default_factory=list, description="Subject matter expertise areas for Schema.org knowsAbout"
    )

    # SEO overrides
    seo_title: str | None = Field(
        None, description="Custom SEO title for author page (falls back to name)"
    )
    seo_description: str | None = Field(
        None, description="Custom meta description for author page (falls back to short_bio)"
    )


class AuthorModel(BaseModel):
    """Complete author profile definition for a collection item.

    Top-level model for author YAML files. Language-specific content
    is stored as dynamic fields keyed by language code.

    Attributes:
        slug: URL-safe slug for author page

    Examples:
        >>> author = AuthorModel(slug='john-doe')
        >>> # Language content added dynamically:
        >>> # author.en = AuthorLangContentModel(...)
        >>> # author.hr = AuthorLangContentModel(...)
    """

    slug: str = Field(
        ..., pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", description="URL-safe slug for author page"
    )

    model_config = ConfigDict(extra="allow")  # Allows language codes as keys (en, hr, etc.)
