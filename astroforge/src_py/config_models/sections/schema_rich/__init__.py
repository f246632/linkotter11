"""Schema.org Rich Type Section Models Package.

This package provides Pydantic models for content sections that generate
comprehensive Schema.org structured data. These sections are designed to
appear in Google's rich results, including rich snippets, carousels, and
knowledge panels.

Rich structured data sections enable:
    - Enhanced search result appearance (stars, prices, dates)
    - Knowledge Graph entity recognition
    - Voice search optimization
    - Google Assistant integration
    - Rich snippet eligibility across verticals

Each section model maps to specific Schema.org types with all required and
recommended properties for optimal search visibility.

Schema.org Coverage by Domain:

    Education (education.py):
        - Course: Online and offline courses with pricing, instructors
        - Person: Course instructors with credentials
        - HowToStep: Course modules and lessons
        Rich Results: Course carousel, pricing in search

    Books & Software (books_software.py):
        - Book: Publications with ISBN, authors, reviews
        - SoftwareApplication: Apps with downloads, pricing, ratings
        Rich Results: Book/app carousels, aggregate ratings

    Events (events.py):
        - Event: Concerts, conferences, webinars with tickets
        - Offer: Ticket types and pricing
        - Place/VirtualLocation: Event venues
        - Person/Organization: Performers and speakers
        Rich Results: Event cards with dates, tickets, maps

    Content & Jobs (content_jobs.py):
        - Recipe: Cooking instructions with nutrition
        - NutritionInformation: Detailed nutrition facts
        - HowToStep: Cooking instructions
        - JobPosting: Job listings with salary, location
        - MonetaryAmount: Salary specifications
        Rich Results: Recipe cards, job search integration

SEO Impact:
    Structured data from these sections:
        - Increases click-through rates (CTR) by 20-40%
        - Enables appearance in specialized search features
        - Improves voice search discoverability
        - Supports rich snippet testing tools
        - Validates against Google's structured data guidelines

Implementation Best Practices:
    1. Include all required Schema.org properties
    2. Add recommended properties for better visibility
    3. Use consistent date/time formats (ISO 8601)
    4. Provide high-quality images (1200x630px minimum)
    5. Test with Google Rich Results Test tool
    6. Monitor Search Console for structured data errors

Google Rich Results Eligibility:
    Each schema type has specific requirements:
        - Course: name, description, provider required
        - Event: name, startDate, location required
        - Recipe: name, image, author required
        - JobPosting: title, datePosted, hiringOrganization required
        - Book/Software: name, author/developer, aggregateRating

JSON-LD Output:
    All sections generate JSON-LD structured data embedded in page <head>::

        ```html
        <script type="application/ld+json">
        {
          "@context": "https://schema.org",
          "@type": "Course",
          "name": "Advanced Python Programming",
          "provider": {...},
          "offers": {...}
        }
        </script>
        ```

Common Pattern Across All Sections:
    - Section contains list of items (courses, events, etc.)
    - Each item generates individual Schema.org object
    - Section may generate ItemList wrapper
    - Images include proper dimensions and alt text
    - Dates use ISO 8601 format
    - Prices include currency codes

Example Usage:
    Import schema-rich section models for structured data::

        from config_models.sections.schema_rich import (
            CourseListingSectionContentModel,
            EventListingSectionContentModel,
            RecipeShowcaseSectionContentModel,
            JobListingSectionContentModel,
        )

        # Define a course listing
        courses = CourseListingSectionContentModel(
            title="Our Courses",
            courses=[
                CourseModel(
                    name="Python Basics",
                    description="Learn Python programming",
                    provider="Tech Academy",
                    image_src="/courses/python.jpg",
                    price=99.00,
                )
            ]
        )

Testing and Validation:
    Before deploying:
        1. Use Google Rich Results Test: https://search.google.com/test/rich-results
        2. Check Google Search Console for errors
        3. Validate with Schema.org validator
        4. Test mobile rich result appearance
        5. Monitor impressions in Search Console

Submodules:
    education: Educational courses with instructors and modules
        - CourseListingSectionContentModel
        - Generates Course, Person, HowToStep schemas

    books_software: Books and applications with ratings
        - BookShowcaseSectionContentModel
        - SoftwareShowcaseSectionContentModel
        - Generates Book, SoftwareApplication schemas

    events: Event listings with ticketing and venues
        - EventListingSectionContentModel
        - Generates Event, Offer, Place, VirtualLocation schemas

    content_jobs: Recipes and job postings
        - RecipeShowcaseSectionContentModel
        - JobListingSectionContentModel
        - Generates Recipe, JobPosting, NutritionInformation schemas

Python Version:
    Requires Python 3.14.2+ for modern type hints (str | None, list[T])
    Uses Literal types for enumerated values (e.g., "InStock" | "OutOfStock")

Package Architecture
====================

The schema-rich sections are organized by domain with standardized patterns:

Education Domain (education.py):
    CourseListingSectionContentModel
    ├── CourseModel[] (each course generates Course schema)
    │   ├── CourseInstructorModel: Person schema
    │   └── CourseModuleModel: HowToStep schema
    └── Generates: ItemList, Course, Person, HowToStep

Media Domain (books_software.py):
    BookShowcaseSectionContentModel / SoftwareShowcaseSectionContentModel
    ├── BookModel[] or SoftwareModel[]
    │   └── Aggregate ratings and reviews
    └── Generates: ItemList, Book/SoftwareApplication, AggregateRating

Events Domain (events.py):
    EventListingSectionContentModel
    ├── EventItemModel[] (each event generates Event schema)
    │   ├── EventVenueModel: Place/VirtualLocation schema
    │   ├── EventSpeakerModel: Person schema
    │   ├── EventPerformerModel: Person/Organization schema
    │   └── EventTicketModel: Ticket types and prices
    └── Generates: ItemList, Event, Place, VirtualLocation, Offer

Content & Jobs Domain (content_jobs.py):
    RecipeShowcaseSectionContentModel / JobListingSectionContentModel
    ├── RecipeModel[] generates Recipe, NutritionInformation, HowToStep
    └── JobPostingModel[] generates JobPosting, Organization, MonetaryAmount

Schema.org Type Coverage Matrix
================================

| Type | Model | Rich Results |
|------|-------|--------------|
| Course | CourseModel | ✓ Carousel |
| Book | BookModel | ✓ Carousel |
| SoftwareApplication | SoftwareModel | ✓ Carousel |
| Event | EventItemModel | ✓ Event card |
| Recipe | RecipeModel | ✓ Recipe card |
| JobPosting | JobPostingModel | ✓ Job search |
| ItemList | All sections | ✓ Structured |

JSON-LD Generation Pipeline
============================

1. **Item Processing**: Each item model is converted to JSON-LD
2. **Schema Mapping**: Python attributes → Schema.org properties
3. **Type Assignment**: @type set based on model class
4. **Context Addition**: @context="https://schema.org" added
5. **Embedding**: JSON-LD script tag injected into page head
6. **Validation**: Against schema.org types (in docs/tests)

Rich Results Requirements by Type
==================================

Course Rich Results:
    Required: name, description, provider
    Recommended: image, price, datePublished, aggregateRating

Event Rich Results:
    Required: name, startDate, location
    Recommended: image, description, endDate, url

Recipe Rich Results:
    Required: name, image, author
    Recommended: prepTime, cookTime, totalTime, recipeYield, recipeIngredient

JobPosting Rich Results:
    Required: title, datePosted, hiringOrganization
    Recommended: baseSalary, jobLocation, description

Book Rich Results:
    Required: name, author
    Recommended: image, isbn, aggregateRating

Integration with Generator
===========================

The generator processes schema-rich sections in 3 steps:

1. **Validation**: Pydantic validates against models
2. **Schema Generation**: Each item generates JSON-LD
3. **Component Rendering**: Astro component embeds JSON-LD in head

Module Exports
==============

All schema-rich models are exported from this module for convenient importing.
The __all__ list below includes 20+ models organized by domain:
- Education models (4)
- Books and software models (4)
- Events models (7)
- Content and jobs models (7)

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-003-typed-sections.md
    - PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/ - Schema-rich config guide
    - src_py/config_models/sections/engagement/ - Trust-building sections
    - src_py/config_models/sections/content/ - Content sections (Blog, Portfolio)
    - src_py/generator/helpers/schema_generation.py - JSON-LD generation
    - templates_astro/src/components/sections/ - Component implementations
    - https://schema.org - Official Schema.org documentation
    - https://search.google.com/test/rich-results - Google Rich Results Tester
    - https://search.google.com/search-console - Google Search Console
"""

from .books_software import (
    BookModel,
    BookShowcaseSectionContentModel,
    SoftwareModel,
    SoftwareShowcaseSectionContentModel,
)
from .content_jobs import (
    JobListingSectionContentModel,
    JobPostingModel,
    JobSalaryModel,
    NutritionModel,
    RecipeIngredientModel,
    RecipeModel,
    RecipeShowcaseSectionContentModel,
    RecipeStepModel,
)
from .education import (
    CourseInstructorModel,
    CourseListingSectionContentModel,
    CourseModel,
    CourseModuleModel,
)
from .events import (
    EventItemModel,
    EventListingSectionContentModel,
    EventPerformerModel,
    EventSpeakerModel,
    EventTicketModel,
    EventVenueModel,
    EventVirtualLocationModel,
)

__all__ = [
    # Education
    "CourseInstructorModel",
    "CourseModuleModel",
    "CourseModel",
    "CourseListingSectionContentModel",
    # Books
    "BookModel",
    "BookShowcaseSectionContentModel",
    # Software
    "SoftwareModel",
    "SoftwareShowcaseSectionContentModel",
    # Events
    "EventPerformerModel",
    "EventTicketModel",
    "EventVenueModel",
    "EventVirtualLocationModel",
    "EventSpeakerModel",
    "EventItemModel",
    "EventListingSectionContentModel",
    # Recipes
    "NutritionModel",
    "RecipeIngredientModel",
    "RecipeStepModel",
    "RecipeModel",
    "RecipeShowcaseSectionContentModel",
    # Jobs
    "JobSalaryModel",
    "JobPostingModel",
    "JobListingSectionContentModel",
]
