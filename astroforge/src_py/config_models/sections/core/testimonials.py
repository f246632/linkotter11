"""Testimonial Section Models.

Testimonial sections display customer reviews and social proof
in carousel/slider formats.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[TestimonialModel]
    - Comprehensive docstrings with Examples sections

Example:
    >>> slider = TestimonialSliderSectionContentModel(
    ...     title="What Our Customers Say",
    ...     testimonials=[
    ...         TestimonialModel(quote="Amazing!", author_name="John Smith")
    ...     ]
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/TestimonialSlider.astro for component
"""

from pydantic import Field

from ..base import BaseSectionContent, StrictModel


class TestimonialModel(StrictModel):
    """Individual testimonial item for customer reviews and social proof.

    Represents a single customer testimonial with quote, author information,
    and optional photo. Used to build trust and demonstrate value.

    Visual Display:
        - Quoted text prominently displayed
        - Author photo (circular or rounded)
        - Author name and title below quote
        - Optional company logo
        - Star rating (if applicable)
        - Quote marks styling

    Schema.org mapping: Review (with author as Person)

    Attributes:
        quote: The testimonial text (required).
            Keep concise: 1-3 sentences ideal
            Example: "ASTROFORGE transformed our web presence completely!"
        author_name: Name of the person giving the testimonial (required).
            Example: "Jane Doe", "John Smith"
        author_title: Job title or role of the author.
            Example: "CTO at TechCorp", "Marketing Director"
        author_image: Path to author's photo.
            Example: "/images/testimonials/jane.jpg"
            Recommended: Square image, minimum 200x200px
        tags: Tags for categorizing testimonials.
            Examples: ["enterprise", "success-story"], ["speed", "seo"]
            Used for filtering by feature/benefit

    Example:
        Enterprise customer testimonial::

            testimonial = TestimonialModel(
                quote="ASTROFORGE transformed our web presence completely! Our page load times dropped by 70% and organic traffic doubled.",
                author_name="Jane Doe",
                author_title="CTO at TechCorp",
                author_image="/images/testimonials/jane.jpg",
                tags=["enterprise", "performance", "seo"]
            )

        Small business testimonial::

            testimonial = TestimonialModel(
                quote="Setup took just 20 minutes. The documentation is crystal clear and the results are impressive.",
                author_name="Mike Johnson",
                author_title="Founder, DesignStudio",
                tags=["ease-of-use", "small-business"]
            )

        Feature-specific testimonial::

            testimonial = TestimonialModel(
                quote="The SEO tools saved us countless hours. We're now ranking for our target keywords.",
                author_name="Sarah Chen",
                author_title="Marketing Manager",
                author_image="/images/testimonials/sarah.jpg",
                tags=["seo", "marketing"]
            )

    See Also:
        - TestimonialSliderSectionContentModel for displaying testimonials
    """

    quote: str
    author_name: str
    author_title: str | None = None
    author_image: str | None = None
    tags: list[str] = Field(default_factory=list, description="Tags for this testimonial")


class TestimonialSliderSectionContentModel(BaseSectionContent):
    """Testimonial slider section for customer reviews and social proof.

    Displays customer testimonials in an interactive carousel/slider format
    to showcase positive experiences and build trust with potential customers.

    Visual Layout:
        - Horizontal carousel/slider interface
        - Navigation arrows (prev/next)
        - Pagination dots for slide count
        - Auto-rotation option (5-7 second intervals)
        - Smooth slide transitions
        - Mobile swipe support
        - Responsive: 1-3 testimonials visible at once

    Schema.org mapping: Review aggregate (enables review rich snippets)

    Variants:
        - default: Standard carousel with arrows
        - grid: Show 2-3 testimonials at once (no slider)
        - vertical: Vertical scrolling stack
        - fade: Fade transition instead of slide
        - minimal: Simple rotation, no controls
        - wall: Grid of many testimonials (no slider)

    Common Use Cases:
        - Homepage social proof section
        - Product page trust-building
        - Case study testimonials
        - Service page validation
        - Pricing page reassurance
        - Landing page conversions

    Best Practices:
        - Include 5-10 testimonials minimum
        - Mix different customer types/industries
        - Use real photos when possible
        - Keep quotes concise (1-3 sentences)
        - Include specific results/numbers
        - Tag by feature/benefit for filtering

    Attributes:
        title: Section title (required).
            Examples: "What Our Customers Say", "Success Stories", "Trusted By"
        testimonials: List of testimonials to display.
            Each is a TestimonialModel instance
            Recommended: 5-10 testimonials for good variety

    Example:
        Homepage testimonial slider::

            slider = TestimonialSliderSectionContentModel(
                title="What Our Customers Say",
                testimonials=[
                    TestimonialModel(
                        quote="Amazing product! Cut our deployment time by 80%.",
                        author_name="John Smith",
                        author_title="CEO at StartupCo",
                        author_image="/images/testimonials/john.jpg"
                    ),
                    TestimonialModel(
                        quote="Best decision we made this year. ROI in just 2 months.",
                        author_name="Lisa Wang",
                        author_title="VP Engineering at TechCorp",
                        author_image="/images/testimonials/lisa.jpg"
                    ),
                    TestimonialModel(
                        quote="The support team is incredible. Always responsive and helpful.",
                        author_name="David Brown",
                        author_title="CTO at FinanceApp"
                    )
                ]
            )

        Product-specific testimonial grid::

            slider = TestimonialSliderSectionContentModel(
                title="Why Developers Love ASTROFORGE",
                testimonials=[
                    TestimonialModel(
                        quote="Documentation is top-notch. Got started in minutes.",
                        author_name="Alex Rivera",
                        author_title="Senior Developer",
                        tags=["developer-experience", "documentation"]
                    ),
                    TestimonialModel(
                        quote="Performance is outstanding. Lighthouse scores of 100 across the board.",
                        author_name="Maria Garcia",
                        author_title="Performance Engineer",
                        tags=["performance", "speed"]
                    )
                ],
                variant="grid"
            )

        Enterprise social proof::

            slider = TestimonialSliderSectionContentModel(
                title="Trusted by Industry Leaders",
                testimonials=[
                    TestimonialModel(
                        quote="Scales effortlessly for our global sites serving millions daily.",
                        author_name="Jennifer Lee",
                        author_title="Director of Engineering at GlobalCorp",
                        author_image="/images/testimonials/jennifer.jpg",
                        tags=["enterprise", "scale"]
                    )
                ],
                variant="minimal"
            )

    See Also:
        - TestimonialModel for individual testimonial structure
        - templates_astro/src/components/sections/TestimonialSlider.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for testimonial best practices
    """

    title: str
    testimonials: list[TestimonialModel] = Field(default_factory=list)
