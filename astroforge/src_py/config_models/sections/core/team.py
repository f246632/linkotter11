"""Team Showcase Section Models.

Team sections display team members with photos, bios, and social links
in grid layouts.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[TeamMemberModel]
    - Comprehensive docstrings with Examples sections

Example:
    >>> team = TeamShowcaseSectionContentModel(
    ...     title="Meet Our Team",
    ...     team_members=[
    ...         TeamMemberModel(name="John Doe", role="CEO")
    ...     ]
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/TeamShowcase.astro for component
"""

from pydantic import Field

from ..base import BaseSectionContent, StrictModel


class TeamMemberSocialLinkModel(StrictModel):
    """Social media link for team members.

    Represents a single social media profile link with platform identification
    for proper icon display and link formatting.

    Visual Display:
        - Icon-only links (Twitter, LinkedIn, GitHub icons)
        - Hover effects showing platform name
        - Opens in new tab with proper rel attributes
        - Consistent sizing and spacing

    Attributes:
        platform: Platform name (determines icon used).
            Supported: "linkedin", "twitter", "github", "dribbble",
                      "instagram", "facebook", "youtube", "medium",
                      "behance", "stackoverflow", "codepen"
        url: Full URL to the social profile.
            Must be complete URL including https://

    Example:
        LinkedIn profile::

            link = TeamMemberSocialLinkModel(
                platform="linkedin",
                url="https://linkedin.com/in/johndoe"
            )

        GitHub profile::

            link = TeamMemberSocialLinkModel(
                platform="github",
                url="https://github.com/johndoe"
            )
    """

    platform: str
    url: str


class TeamMemberModel(StrictModel):
    """Individual team member profile.

    Represents a team member with their information, photo, and social links.
    Used in team showcase sections and about pages.

    Visual Display:
        - Circular or rounded square photo
        - Name prominently displayed
        - Role/title below name
        - Bio text (1-3 sentences)
        - Social media icon links
        - Hover effects (card lift, overlay)

    Schema.org mapping: Person within Organization

    Attributes:
        name: Team member's full name (required).
            Example: "John Doe", "Dr. Jane Smith"
        role: Job title/role (required).
            Example: "Lead Developer", "CEO", "Senior Designer"
        bio: Short biography (1-3 sentences recommended).
            Example: "Passionate about web performance and clean code"
        image_src: Path to member's photo.
            Example: "/images/team/john.jpg"
            Recommended: Square image, minimum 400x400px
        image_alt: Alt text for the photo (accessibility).
            Example: "John Doe headshot", "Portrait of Jane Smith"
        social_links: List of social media profile links.
            Display as icon links below the bio
        tags: Tags for categorizing team members.
            Examples: ["engineering", "leadership"], ["design", "ui-ux"]
            Used for filtering or grouping team members

    Example:
        Executive team member::

            member = TeamMemberModel(
                name="John Doe",
                role="Chief Technology Officer",
                bio="Leading technical strategy and innovation with 15 years of industry experience",
                image_src="/images/team/john.jpg",
                image_alt="John Doe headshot",
                social_links=[
                    TeamMemberSocialLinkModel(platform="linkedin", url="https://linkedin.com/in/johndoe"),
                    TeamMemberSocialLinkModel(platform="twitter", url="https://twitter.com/johndoe")
                ],
                tags=["leadership", "engineering"]
            )

        Developer team member::

            member = TeamMemberModel(
                name="Jane Smith",
                role="Senior Full-Stack Developer",
                bio="Passionate about web performance and clean code. Open source contributor and conference speaker.",
                image_src="/images/team/jane.jpg",
                image_alt="Jane Smith profile photo",
                social_links=[
                    TeamMemberSocialLinkModel(platform="github", url="https://github.com/janesmith"),
                    TeamMemberSocialLinkModel(platform="stackoverflow", url="https://stackoverflow.com/users/123/jane")
                ],
                tags=["engineering", "backend"]
            )

        Designer team member::

            member = TeamMemberModel(
                name="Alex Chen",
                role="Lead Product Designer",
                bio="Creating delightful user experiences through research-driven design",
                image_src="/images/team/alex.jpg",
                image_alt="Alex Chen headshot",
                social_links=[
                    TeamMemberSocialLinkModel(platform="dribbble", url="https://dribbble.com/alexchen"),
                    TeamMemberSocialLinkModel(platform="behance", url="https://behance.net/alexchen")
                ],
                tags=["design", "ui-ux"]
            )

    See Also:
        - TeamMemberSocialLinkModel for social profile links
        - TeamShowcaseSectionContentModel for displaying team grids
    """

    name: str
    role: str
    bio: str | None = None
    image_src: str | None = None
    image_alt: str | None = None
    social_links: list[TeamMemberSocialLinkModel] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list, description="Tags for this team member")


class TeamShowcaseSectionContentModel(BaseSectionContent):
    """Team showcase section for displaying team member profiles.

    Shows team members in a responsive grid layout with photos, bios,
    and social links. Commonly used on About pages and Team pages.

    Visual Layout:
        - Responsive grid (1-4 columns depending on screen size)
        - Equal-height cards for consistency
        - Photos at top of each card
        - Name and role centered below photo
        - Bio text below role
        - Social icons at bottom of card
        - Hover effects (lift, shadow, overlay)

    Schema.org mapping: Organization with member array of Person

    Variants:
        - default: Standard card grid with photos
        - compact: Smaller cards, less spacing
        - list: Vertical list layout (mobile-style)
        - horizontal: Horizontal scrolling row
        - minimal: Name, role, and photo only
        - detailed: Extended bios with expandable details

    Common Use Cases:
        - About page team section
        - Leadership team showcase
        - Department/team pages
        - Contributor pages
        - Advisory board display

    Filtering and Grouping:
        - Can filter by tags (e.g., show only "engineering" team)
        - Can group by department/role
        - Alphabetical or custom ordering
        - Search/filter UI (optional)

    Attributes:
        title: Section title (required).
            Examples: "Meet Our Team", "Leadership", "Our People"
        subtitle: Optional subtitle providing context.
            Example: "The people behind ASTROFORGE"
        team_members: List of team members to display.
            Each member is a TeamMemberModel instance

    Example:
        Full team showcase::

            team = TeamShowcaseSectionContentModel(
                title="Meet Our Team",
                subtitle="The people behind ASTROFORGE",
                team_members=[
                    TeamMemberModel(
                        name="John Doe",
                        role="Chief Executive Officer",
                        bio="Visionary leader with 20 years in tech",
                        image_src="/images/team/john.jpg",
                        image_alt="John Doe CEO headshot"
                    ),
                    TeamMemberModel(
                        name="Jane Smith",
                        role="Chief Technology Officer",
                        bio="Building scalable systems and leading innovation",
                        image_src="/images/team/jane.jpg",
                        image_alt="Jane Smith CTO headshot"
                    )
                ]
            )

        Engineering team (filtered)::

            team = TeamShowcaseSectionContentModel(
                title="Engineering Team",
                subtitle="Building the future of static sites",
                team_members=[
                    # Only members with tags=["engineering"]
                    TeamMemberModel(
                        name="Alex Chen",
                        role="Senior Developer",
                        bio="Full-stack wizard specializing in performance",
                        image_src="/images/team/alex.jpg",
                        image_alt="Alex Chen developer photo",
                        tags=["engineering", "backend"]
                    )
                ],
                variant="compact"
            )

        Leadership showcase (minimal)::

            team = TeamShowcaseSectionContentModel(
                title="Leadership",
                team_members=[
                    TeamMemberModel(name="John Doe", role="CEO"),
                    TeamMemberModel(name="Jane Smith", role="CTO"),
                    TeamMemberModel(name="Bob Wilson", role="CFO")
                ],
                variant="minimal"
            )

    See Also:
        - TeamMemberModel for individual member profiles
        - templates_astro/src/components/sections/TeamShowcase.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for team page design
    """

    title: str
    subtitle: str | None = None
    team_members: list[TeamMemberModel] = Field(default_factory=list)
