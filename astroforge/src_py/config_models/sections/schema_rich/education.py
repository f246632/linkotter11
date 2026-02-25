"""Education Course Schema Models.

This module provides Pydantic models for educational course sections with
comprehensive Schema.org Course markup. Course sections generate structured
data that enables Google's course carousel, rich snippets with ratings and
pricing, and enhanced search visibility for educational content.

Schema.org Types Generated:
    Course: Educational courses with full details
        - Required: name, description, provider
        - Recommended: image, aggregateRating, offers
        - Optional: instructor, modules, prerequisites

    Person: Course instructors and educators
        - Properties: name, image, jobTitle, url

    HowToStep/CreativeWork: Course modules and lessons
        - Properties: title, description, duration

Rich Results in Google:
    Course sections can appear in:
        - Course carousel (horizontal scrolling courses)
        - Knowledge panels with course details
        - Rich snippets with star ratings
        - Price information in search results
        - Provider information and logos

SEO Benefits:
    - Increased CTR through enhanced results (up to 35%)
    - Higher visibility in educational searches
    - Course comparison features in search
    - Voice search optimization for "courses about X"
    - Education-specific search filters

Required Properties for Rich Results:
    Minimum for Course carousel eligibility:
        1. name (course title)
        2. description (what students learn)
        3. provider (organization name)

    Recommended for better visibility:
        4. image (course thumbnail)
        5. aggregateRating (4.5 stars, 200 reviews)
        6. offers.price (pricing information)

Example JSON-LD Output:
    ```json
    {
      "@context": "https://schema.org",
      "@type": "Course",
      "name": "Advanced Python Programming",
      "description": "Master Python with real-world projects",
      "provider": {
        "@type": "Organization",
        "name": "Tech Academy",
        "url": "https://techacademy.com"
      },
      "image": "https://example.com/python-course.jpg",
      "offers": {
        "@type": "Offer",
        "price": "99.00",
        "priceCurrency": "EUR"
      },
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": "4.8",
        "reviewCount": "342"
      },
      "instructor": {
        "@type": "Person",
        "name": "Dr. Jane Smith",
        "jobTitle": "Senior Python Developer"
      }
    }
    ```

Use Cases:
    - Online learning platforms
    - University course catalogs
    - Corporate training programs
    - Certification courses
    - Workshop and bootcamp listings

Testing and Validation:
    1. Google Rich Results Test: https://search.google.com/test/rich-results
    2. Validate all required properties present
    3. Check image dimensions (1200x675px minimum)
    4. Verify ISO 8601 duration format (PT30M, PT2H)
    5. Test mobile rich result appearance

Python Features:
    - Modern type hints with Literal for skill levels
    - Pydantic Field validation for required properties
    - Nested models for complex relationships
    - ISO 8601 duration support

See Also:
    - Google Course markup: https://developers.google.com/search/docs/data-types/course
    - Schema.org Course: https://schema.org/Course
    - Schema.org Person: https://schema.org/Person
"""

from typing import Literal

from pydantic import BaseModel, Field

from ..base import BaseSectionContent


class CourseInstructorModel(BaseModel):
    """Course instructor represented as Schema.org Person.

    Defines an educator, teacher, or instructor for a course. Generates Person
    structured data that enhances course credibility and may appear in knowledge
    panels.

    Args:
        name: Instructor's full name. Required. Examples: "Dr. Jane Smith",
            "Prof. John Doe", "Maria Garcia"
        image: URL to instructor photo. Recommended. Use professional headshot.
            Minimum 400x400px. Examples: "/instructors/jane-smith.jpg"
        bio: Instructor biography highlighting expertise and credentials. Optional.
            Keep to 2-3 sentences. Examples: "Ph.D. in Computer Science with 15
            years teaching experience"
        job_title: Instructor's professional title. Recommended. Examples: "Senior
            Python Developer", "Professor of Computer Science", "Lead Instructor"
        url: Link to instructor profile page or personal website. Optional. Enables
            entity linking in Knowledge Graph.

    Example:
        ```yaml
        instructor:
          name: "Dr. Jane Smith"
          image: "/instructors/jane.jpg"
          bio: "Ph.D. in CS with 15+ years teaching Python"
          job_title: "Lead Python Instructor"
          url: "/instructors/jane-smith"
        ```

    Schema.org Output:
        ```json
        {
          "@type": "Person",
          "name": "Dr. Jane Smith",
          "image": "https://example.com/jane.jpg",
          "jobTitle": "Lead Python Instructor",
          "url": "https://example.com/instructors/jane-smith"
        }
        ```

    Notes:
        - name is required for valid Person markup
        - image increases trust and engagement
        - job_title adds credibility
        - url enables Knowledge Graph connections
    """

    name: str
    image: str | None = None
    bio: str | None = None
    job_title: str | None = None
    url: str | None = None


class CourseModuleModel(BaseModel):
    """Course module or lesson represented as HowToStep or CreativeWork.

    Defines a single lesson, module, or unit within a course curriculum. Can
    represent video lessons, readings, quizzes, or any instructional component.

    Args:
        title: Module or lesson title. Required. Be specific and descriptive.
            Examples: "Introduction to Python Syntax", "Module 1: Variables and Data Types"
        description: What students will learn in this module. Optional. Focus on
            learning outcomes. Examples: "Learn how to define and use variables"
        duration: Module length in ISO 8601 duration format. Optional but recommended.
            Format: PT#H#M#S where # is number. Examples: "PT30M" (30 minutes),
            "PT1H30M" (1.5 hours), "PT45M" (45 minutes)
        is_free_preview: Boolean indicating if module is available without purchase.
            Defaults to False. Set to True for free sample lessons.

    Example:
        ```yaml
        modules:
          - title: "Introduction to Python"
            description: "Learn Python basics and setup"
            duration: "PT45M"
            is_free_preview: true
          - title: "Variables and Data Types"
            description: "Understanding Python variables"
            duration: "PT1H30M"
            is_free_preview: false
        ```

    ISO 8601 Duration Format:
        Pattern: PT[hours]H[minutes]M[seconds]S
        - PT30M = 30 minutes
        - PT1H = 1 hour
        - PT1H30M = 1 hour 30 minutes
        - PT2H45M30S = 2 hours 45 minutes 30 seconds

    Schema.org Output:
        ```json
        {
          "@type": "HowToStep",
          "name": "Introduction to Python",
          "text": "Learn Python basics and setup",
          "duration": "PT45M"
        }
        ```

    Notes:
        - title is required
        - Use consistent duration format
        - Free preview modules encourage enrollment
        - List modules in learning sequence
    """

    title: str
    description: str | None = None
    duration: str | None = None
    is_free_preview: bool = False


class CourseModel(BaseModel):
    """Individual course with comprehensive Schema.org Course markup.

    Represents a complete educational course with all properties needed for Google's
    course rich results and carousel. Includes pricing, instructor, curriculum,
    ratings, and enrollment information.

    Args:
        name: Course title. Required. Be specific and benefit-focused. Examples:
            "Advanced Python Programming", "Complete Web Development Bootcamp"
        slug: URL-safe identifier for course page. Required. Used in URLs. Examples:
            "advanced-python", "web-dev-bootcamp"
        description: Detailed course description explaining what students learn.
            Required. 2-4 sentences recommended. Focus on outcomes and benefits.
        provider: Organization name offering the course. Optional but recommended
            for Course rich results. Examples: "Tech Academy", "Online University"
        image_src: Course thumbnail or hero image. Required. Minimum 1200x675px.
            Use high-quality, relevant imagery. Examples: "/courses/python-hero.jpg"
        image_alt: Descriptive alt text for course image. Accessibility and SEO.
        instructor: CourseInstructorModel with instructor details. Recommended.
            Adds credibility and may appear in rich results.
        price: Course price as float. Examples: 99.00, 299.99, 0.00 (for free)
        currency: ISO 4217 currency code. Defaults to "EUR". Examples: "USD", "GBP"
        is_free: Boolean flag for free courses. Defaults to False. Set True when
            price is 0 or course is offered at no cost.
        skill_level: Target audience skill level. Literal type with options:
            "Beginner", "Intermediate", "Advanced", "All Levels". Defaults to "All Levels"
        duration: Total course duration in ISO 8601 format. Examples: "PT10H" (10 hours),
            "PT40H" (40 hours), "PT3W" (3 weeks)
        modules: List of CourseModuleModel objects representing curriculum. Recommended
            for comprehensive courses. Shows course structure.
        learning_outcomes: List of what students will learn. Recommended. Use action
            verbs. Examples: ["Build web applications", "Master async programming"]
        prerequisites: List of required prior knowledge. Optional. Examples: ["Basic
            Python knowledge", "HTML/CSS fundamentals"]
        aggregate_rating: Average rating (0.0-5.0). Enables star ratings in search.
            Examples: 4.8, 4.5
        review_count: Number of reviews. Required if aggregate_rating provided.
            Validates rating credibility. Examples: 342, 1250
        enrollment_count: Total student enrollments. Optional social proof metric.
            Examples: 5000, 25000
        has_certificate: Boolean for certificate of completion. Defaults to False.
            Important for professional development courses.
        course_format: Delivery method. Literal: "online", "in-person", "hybrid".
            Defaults to "online". Affects availability expectations.
        language: Course language code (ISO 639-1). Defaults to "en". Examples:
            "en", "es", "de", "fr"

    Example:
        ```yaml
        - name: "Advanced Python Programming"
          slug: "advanced-python"
          description: "Master Python with real-world projects and best practices"
          provider: "Tech Academy"
          image_src: "/courses/python.jpg"
          image_alt: "Python code on screen"
          instructor:
            name: "Dr. Jane Smith"
            job_title: "Senior Developer"
          price: 99.00
          currency: "USD"
          skill_level: "Advanced"
          duration: "PT40H"
          modules:
            - title: "Async Programming"
              duration: "PT2H"
          learning_outcomes:
            - "Build scalable web applications"
            - "Master async/await patterns"
          prerequisites:
            - "Intermediate Python knowledge"
          aggregate_rating: 4.8
          review_count: 342
          enrollment_count: 5000
          has_certificate: true
          course_format: "online"
          language: "en"
        ```

    Schema.org Output:
        ```json
        {
          "@context": "https://schema.org",
          "@type": "Course",
          "name": "Advanced Python Programming",
          "description": "Master Python with real-world projects",
          "provider": {
            "@type": "Organization",
            "name": "Tech Academy"
          },
          "image": "https://example.com/courses/python.jpg",
          "offers": {
            "@type": "Offer",
            "price": "99.00",
            "priceCurrency": "USD"
          },
          "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.8",
            "reviewCount": "342"
          }
        }
        ```

    Rich Result Requirements:
        Minimum (Course carousel eligibility):
            - name
            - description
            - provider

        Recommended (better visibility):
            - image_src (high quality)
            - price or is_free
            - aggregate_rating + review_count
            - instructor

    Notes:
        - name, slug, description, image_src are required
        - provider highly recommended for rich results
        - Include rating only if you have reviews
        - Use realistic enrollment_count
        - Set is_free=true for free courses
        - Test with Google Rich Results Test tool
    """

    name: str
    slug: str
    description: str
    provider: str | None = None
    image_src: str
    image_alt: str | None = None
    instructor: CourseInstructorModel | None = None
    price: float | None = None
    currency: str = "EUR"
    is_free: bool = False
    skill_level: Literal["Beginner", "Intermediate", "Advanced", "All Levels"] = "All Levels"
    duration: str | None = None
    modules: list[CourseModuleModel] = Field(default_factory=list)
    learning_outcomes: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    aggregate_rating: float | None = None
    review_count: int | None = None
    enrollment_count: int | None = None
    has_certificate: bool = False
    course_format: Literal["online", "in-person", "hybrid"] = "online"
    language: str = "en"


class CourseListingSectionContentModel(BaseSectionContent):
    """Course listing section with comprehensive Schema.org Course markup.

    Container section for displaying multiple courses with full structured data.
    Generates ItemList of Course objects for Google's course carousel and enhanced
    search results. Critical for educational platforms, online learning sites, and
    training providers.

    This section enables:
        - Google course carousel appearance
        - Rich snippets with ratings and prices
        - Course comparison in search results
        - Enhanced visibility for educational content
        - Voice search optimization

    Args:
        title: Section headline. Optional. Examples: "Our Courses", "Popular Courses",
            "Start Learning Today", "Course Catalog"
        subtitle: Supporting text providing context. Optional. Examples: "Choose from
            50+ expert-led courses", "Learn at your own pace"
        courses: List of CourseModel objects. This is the core content - each course
            generates full Schema.org Course markup with pricing, ratings, instructor,
            and curriculum details.
        show_filters: Boolean to enable filter controls in UI. Defaults to False.
            Set to True for large course catalogs (10+ courses) to enable filtering
            by skill level, price, format, or category.

    Example:
        Basic course listing::

            ```yaml
            type: course_listing
            title: "Our Courses"
            subtitle: "Expert-led training for developers"
            courses:
              - name: "Python Fundamentals"
                slug: "python-fundamentals"
                description: "Learn Python from scratch"
                provider: "Tech Academy"
                image_src: "/courses/python-basics.jpg"
                price: 49.00
                currency: "USD"
                skill_level: "Beginner"
                duration: "PT20H"
                aggregate_rating: 4.7
                review_count: 523

              - name: "Advanced JavaScript"
                slug: "advanced-javascript"
                description: "Master modern JavaScript"
                provider: "Tech Academy"
                image_src: "/courses/js-advanced.jpg"
                price: 99.00
                currency: "USD"
                skill_level: "Advanced"
                duration: "PT30H"
                aggregate_rating: 4.9
                review_count: 342
            ```

        With filters enabled::

            ```yaml
            type: course_listing
            title: "Course Catalog"
            subtitle: "Over 50 courses to choose from"
            show_filters: true
            courses:
              # ... course list
            ```

    Schema.org Output:
        Generates ItemList wrapper with Course items::

            ```json
            {
              "@context": "https://schema.org",
              "@type": "ItemList",
              "itemListElement": [
                {
                  "@type": "ListItem",
                  "position": 1,
                  "item": {
                    "@type": "Course",
                    "name": "Python Fundamentals",
                    "description": "Learn Python from scratch",
                    "provider": {
                      "@type": "Organization",
                      "name": "Tech Academy"
                    },
                    "offers": {
                      "@type": "Offer",
                      "price": "49.00",
                      "priceCurrency": "USD"
                    },
                    "aggregateRating": {
                      "@type": "AggregateRating",
                      "ratingValue": "4.7",
                      "reviewCount": "523"
                    }
                  }
                }
              ]
            }
            ```

    Google Rich Results:
        This section enables appearance in:
            - Course carousel (horizontal scrolling courses)
            - Knowledge panels with course details
            - Rich snippets with star ratings
            - Price display in search results
            - Provider information

        Requirements for carousel:
            - Minimum 3 courses recommended
            - Each course must have name, description, provider
            - Image highly recommended (1200x675px)
            - Ratings increase visibility

    SEO Strategy:
        Course listing pages should:
            - Target "[topic] courses" keywords
            - Include aggregate ratings for credibility
            - Show pricing transparency
            - Highlight instructor credentials
            - Link to individual course pages

    Filter Implementation:
        When show_filters=true, UI provides filtering by:
            - Skill level (Beginner, Intermediate, Advanced)
            - Price range (Free, Under $50, $50-$100, etc.)
            - Course format (Online, In-person, Hybrid)
            - Duration (Short courses, Full bootcamps)
            - Rating (4+ stars, 4.5+ stars)

    Conversion Optimization:
        - Lead with highest-rated courses
        - Show "Popular" or "Bestseller" badges
        - Include enrollment counts for social proof
        - Display free preview availability
        - Highlight certificate offerings

    Layout Best Practices:
        - Display 3-4 courses per row on desktop
        - Show rating stars prominently
        - Include instructor name and photo
        - Use high-quality course images
        - Add "Enroll Now" CTAs
        - Show course duration upfront

    Astro Component:
        Rendered by: templates_astro/src/components/sections/CourseListing.astro
        Features:
            - Responsive grid layout
            - Filter controls (when enabled)
            - Sort options (price, rating, popularity)
            - Course cards with hover effects
            - Modal previews for course details
            - Lazy loading for images
            - JSON-LD structured data injection

    Performance Considerations:
        - Lazy load course images
        - Paginate large course lists (20+ courses)
        - Implement client-side filtering for speed
        - Optimize images (WebP format)
        - Defer non-critical structured data

    Accessibility:
        - Course cards keyboard navigable
        - Rating stars have aria-labels
        - Filter controls accessible
        - Semantic HTML structure
        - Proper heading hierarchy

    Testing Checklist:
        1. Google Rich Results Test - all courses pass
        2. Valid JSON-LD syntax
        3. Images load properly (check URLs)
        4. Ratings display correctly
        5. Filters work on mobile
        6. Links to course pages functional

    Common Mistakes to Avoid:
        - Missing provider field (breaks carousel)
        - Invalid image URLs
        - Inconsistent currency codes
        - Wrong duration format (use ISO 8601)
        - Rating without review_count
        - Low-quality course images

    Notes:
        - Minimum 3 courses recommended for carousel
        - Each course should link to dedicated page
        - Keep course descriptions concise (2-3 sentences)
        - Update ratings and enrollment counts regularly
        - Test structured data after any changes
        - Monitor Search Console for errors
    """

    title: str | None = None
    subtitle: str | None = None
    courses: list[CourseModel] = Field(default_factory=list)
    show_filters: bool = False
