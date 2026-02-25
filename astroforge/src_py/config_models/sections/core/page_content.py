"""Page Content Section Models.

Sections for page structure and content display including headers,
rich text content, and FAQ sections.

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[FAQItemModel]
    - Comprehensive docstrings with Examples sections

Example:
    >>> header = PageHeaderSectionContentModel(
    ...     title="About Us",
    ...     subtitle="Building the future of static sites"
    ... )

See Also:
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for creating configs
    - templates_astro/src/components/sections/ for components
"""

from pydantic import Field

from ...common import FAQItemModel
from ..base import BaseSectionContent


class PageHeaderSectionContentModel(BaseSectionContent):
    """Page header section for interior pages.

    The standard header for non-homepage pages, providing context and navigation.
    Typically the first section on interior pages (About, Services, Blog, etc.).

    Visual Layout:
        - Full-width header area with background
        - Centered or left-aligned title
        - Optional subtitle below title
        - Breadcrumb navigation above title
        - Introduction text below (can be 1-3 paragraphs)
        - Responsive typography scaling

    Schema.org mapping: None (structural/navigational element)

    Variants:
        - default: Standard centered header
        - minimal: Compact header, reduced padding
        - expanded: Large header with more vertical space
        - left-aligned: Left-aligned content
        - with-image: Background image support

    Common Use Cases:
        - About page headers
        - Service category pages
        - Blog/collection listing pages
        - Legal/policy page headers
        - Team/contact page headers

    Attributes:
        title: Page title (required).
            Example: "About Us", "Our Services", "Blog"
        subtitle: Optional subtitle providing context.
            Example: "Building the future of static sites"
        description: Page description (can be longer than subtitle).
            Used for SEO and social sharing.
        breadcrumb_label: Label for this page in breadcrumbs.
            Example: "About" (instead of full "About Us")
        intro_text: Introduction paragraph(s) below the header.
            Can contain markdown formatting.

    Example:
        Standard about page header::

            header = PageHeaderSectionContentModel(
                title="About Us",
                subtitle="Building the future of static sites",
                breadcrumb_label="About",
                intro_text="We're a team of developers passionate about web performance and modern development workflows."
            )

        Service category header with description::

            header = PageHeaderSectionContentModel(
                title="Web Development Services",
                subtitle="Custom solutions for modern businesses",
                description="Comprehensive web development services including design, development, and deployment",
                intro_text="From concept to launch, we handle every aspect of your web presence with expertise and attention to detail.",
                variant="expanded"
            )

        Minimal blog listing header::

            header = PageHeaderSectionContentModel(
                title="Blog",
                subtitle="Latest articles and insights",
                breadcrumb_label="Blog",
                variant="minimal"
            )

    See Also:
        - HeroSectionContentModel for homepage hero sections
        - templates_astro/src/components/sections/PageHeader.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for page structure
    """

    title: str
    subtitle: str | None = None
    description: str | None = None
    breadcrumb_label: str | None = None
    intro_text: str | None = None


class RichTextContentSectionContentModel(BaseSectionContent):
    """Rich text content section for freeform content blocks.

    Flexible content section supporting markdown and HTML for articles,
    documentation, legal text, and any long-form content that needs
    rich formatting (headings, lists, links, emphasis, etc.).

    Visual Layout:
        - Contained width for readability (typically 65-75 characters)
        - Proper typography hierarchy (H2-H6)
        - Spaced paragraphs and lists
        - Inline code and code blocks
        - Responsive images and tables
        - Optional sidebar for TOC

    Schema.org mapping: Article or WebPageElement (depending on context)

    Variants:
        - default: Standard prose styling
        - wide: Full-width content
        - narrow: Extra-narrow for focus (poetry, quotes)
        - documentation: Code-friendly with syntax highlighting
        - legal: Dense text for terms/privacy pages

    Common Use Cases:
        - About page content
        - Privacy policy / terms of service
        - Documentation pages
        - Long-form blog content
        - FAQ answers
        - Feature explanations

    Content Formatting:
        Supports standard markdown:
        - Headings: ## H2, ### H3
        - Lists: -, *, 1.
        - Emphasis: **bold**, *italic*
        - Links: [text](url)
        - Code: `inline` or ```block```
        - Images: ![alt](src)
        - Tables, blockquotes, horizontal rules

    Attributes:
        subheading: Optional subheading above the content.
            Example: "Technical Details", "Our Story"
        text: Main content text (can be markdown/HTML) (required).
            Multi-line string with full markdown support.

    Example:
        Technical content with markdown::

            content = RichTextContentSectionContentModel(
                subheading="Technical Details",
                text=\"\"\"
                ## Performance

                Our framework delivers **sub-second** page loads through:

                - Static site generation
                - Aggressive caching
                - Optimized assets
                - CDN distribution

                See our [benchmark results](/benchmarks) for details.
                \"\"\"
            )

        Legal content (privacy policy)::

            content = RichTextContentSectionContentModel(
                subheading="Information We Collect",
                text=\"\"\"
                We collect the following types of information:

                1. **Account Information**: Name, email, password
                2. **Usage Data**: Pages visited, features used
                3. **Device Information**: Browser, OS, IP address

                All data is encrypted and stored securely.
                \"\"\",
                variant="legal"
            )

        Documentation content::

            content = RichTextContentSectionContentModel(
                text=\"\"\"
                ## Installation

                Install via Poetry:

                ```bash
                poetry add astroforge
                ```

                Or with npm:

                ```bash
                npm install astroforge
                ```
                \"\"\",
                variant="documentation"
            )

    See Also:
        - FAQSectionContentModel for structured Q&A format
        - templates_astro/src/components/sections/RichTextContent.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for markdown best practices
    """

    subheading: str | None = None
    text: str


class FAQSectionContentModel(BaseSectionContent):
    """FAQ section for frequently asked questions.

    Displays questions and answers in an interactive accordion/collapse format
    with proper Schema.org markup for Google's FAQ rich results feature.

    Visual Layout:
        - Accordion/expandable list interface
        - Click to expand/collapse answers
        - Optional icons (chevron, plus/minus)
        - Mobile-friendly touch targets
        - Smooth animations for expansion
        - Search/filter capability (optional)

    Schema.org mapping: FAQPage (enables rich results in Google search)

    Variants:
        - default: Accordion with one item open at a time
        - multi-expand: Allow multiple items open simultaneously
        - flat: All answers visible (no collapse)
        - grid: Two-column layout for many FAQs
        - minimal: Plain text, no decorations

    Common Use Cases:
        - Product FAQ pages
        - Support/help sections
        - Pricing questions
        - Onboarding assistance
        - Technical troubleshooting
        - Policy clarifications

    SEO Benefits:
        - FAQPage structured data for rich snippets
        - Featured snippet eligibility
        - Voice search optimization
        - Increased search visibility
        - Direct answers in SERPs

    Attributes:
        title: Section title.
            Examples: "Frequently Asked Questions", "Common Questions", "FAQ"
        subtitle: Optional subtitle providing context.
            Example: "Find answers to common questions about our service"
        questions: List of FAQ items (FAQItemModel instances).
            Each item has question and answer fields.

    Example:
        Product FAQ section::

            faq = FAQSectionContentModel(
                title="Frequently Asked Questions",
                subtitle="Find answers to common questions",
                questions=[
                    FAQItemModel(
                        question="How does it work?",
                        answer="It's simple! Just configure your YAML files and run the generator. The system handles compilation, optimization, and deployment automatically."
                    ),
                    FAQItemModel(
                        question="What are the pricing plans?",
                        answer="We offer three plans: Starter ($9/mo), Professional ($29/mo), and Enterprise (custom pricing). All plans include core features with varying limits."
                    ),
                    FAQItemModel(
                        question="Do you offer a free trial?",
                        answer="Yes! All new accounts get a 14-day free trial with full access to Professional features. No credit card required."
                    )
                ]
            )

        Support FAQ with categories::

            faq = FAQSectionContentModel(
                title="Technical Support",
                subtitle="Solutions to common technical issues",
                questions=[
                    FAQItemModel(
                        question="How do I reset my password?",
                        answer="Click 'Forgot Password' on the login page, enter your email, and follow the link sent to your inbox."
                    ),
                    FAQItemModel(
                        question="Can I export my data?",
                        answer="Yes, go to Settings > Data > Export. You can download your complete data in JSON or CSV format."
                    )
                ],
                variant="multi-expand"
            )

    See Also:
        - FAQItemModel in common.py for question/answer structure
        - RichTextContentSectionContentModel for long-form content
        - templates_astro/src/components/sections/FAQ.astro
        - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ for FAQ best practices
    """

    title: str | None = None
    subtitle: str | None = None
    questions: list[FAQItemModel] = Field(default_factory=list)
