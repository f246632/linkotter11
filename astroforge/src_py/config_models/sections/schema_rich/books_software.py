"""Books and Software Product Schema Models.

This module provides Pydantic models for showcasing books and software applications
with comprehensive Schema.org markup. These sections generate structured data that
enables Google's product carousels, rich snippets with ratings and pricing, and
enhanced visibility in product searches.

Schema.org Types Generated:
    Book: Publications, ebooks, audiobooks
        - Required: name, author
        - Recommended: isbn, image, aggregateRating, offers
        - Optional: publisher, datePublished, numberOfPages

    SoftwareApplication: Desktop apps, mobile apps, web services
        - Required: name, applicationCategory
        - Recommended: image, aggregateRating, offers, operatingSystem
        - Optional: downloadUrl, softwareVersion, fileSize

Rich Results in Google:
    Book/Software sections enable:
        - Product carousels with images and ratings
        - Rich snippets with star ratings
        - Price display in search results
        - Author/developer information
        - Download/purchase buttons
        - Review aggregation

SEO Benefits:
    - Increased CTR through enhanced product displays
    - Eligibility for Google Shopping integration
    - Better visibility in product searches
    - Rich snippet appearance with stars and pricing
    - Voice search optimization for product queries

Example JSON-LD Output:
    Book::
        ```json
        {
          "@context": "https://schema.org",
          "@type": "Book",
          "name": "Advanced Python",
          "author": "Jane Smith",
          "isbn": "978-1234567890",
          "bookFormat": "EBook",
          "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.8",
            "reviewCount": "523"
          },
          "offers": {
            "@type": "Offer",
            "price": "29.99",
            "priceCurrency": "EUR"
          }
        }
        ```

    SoftwareApplication::
        ```json
        {
          "@context": "https://schema.org",
          "@type": "SoftwareApplication",
          "name": "Code Editor Pro",
          "applicationCategory": "DeveloperApplication",
          "operatingSystem": ["Windows", "macOS", "Linux"],
          "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.9",
            "reviewCount": "1200"
          }
        }
        ```

Python Features:
    - Modern type hints with Literal for enums
    - Pydantic Field validation
    - ISBN format support
    - File size and version tracking

See Also:
    - Google Product markup: https://developers.google.com/search/docs/data-types/product
    - Schema.org Book: https://schema.org/Book
    - Schema.org SoftwareApplication: https://schema.org/SoftwareApplication
"""

from typing import Literal

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# BOOK SCHEMA MODELS
# =============================================================================


class BookModel(BaseModel):
    """
    Individual book (Schema.org: Book).

    Comprehensive book definition with all Schema.org Book fields.

    Attributes:
        name: Book title (required)
        slug: URL-safe identifier (required)
        author: Author name (required)
        description: Book description (required)
        isbn: ISBN number
        image_src: Book cover image (required)
        image_alt: Cover image alt text
        price: Book price
        currency: Currency code
        is_free: Whether book is free
        book_format: Paperback, Hardcover, EBook, Audiobook
        number_of_pages: Page count
        publisher: Publisher name
        date_published: Publication date in ISO format
        language: Book language code
        aggregate_rating: Average rating
        review_count: Number of reviews
        file_format: For ebooks (e.g., PDF, EPUB)
        file_size: For ebooks
    """

    name: str
    slug: str
    author: str
    description: str
    isbn: str | None = None
    image_src: str
    image_alt: str | None = None
    price: float | None = None
    currency: str = "EUR"
    is_free: bool = False
    book_format: Literal["Paperback", "Hardcover", "EBook", "Audiobook"] = "EBook"
    number_of_pages: int | None = None
    publisher: str | None = None
    date_published: str | None = None
    language: str = "en"
    aggregate_rating: float | None = None
    review_count: int | None = None
    file_format: str | None = None
    file_size: str | None = None


class BookShowcaseSectionContentModel(BaseSectionContent):
    """
    Book showcase section.

    Schema.org mapping: ItemList of Book

    Attributes:
        title: Section title
        subtitle: Section subtitle
        books: List of books to display
    """

    title: str | None = None
    subtitle: str | None = None
    books: list[BookModel] = Field(default_factory=list)


# =============================================================================
# SOFTWARE SCHEMA MODELS
# =============================================================================


class SoftwareModel(BaseModel):
    """
    Software application (Schema.org: SoftwareApplication).

    Comprehensive software definition with all Schema.org fields.

    Attributes:
        name: Software name (required)
        slug: URL-safe identifier (required)
        description: Software description (required)
        image_src: Software screenshot/logo (required)
        image_alt: Image alt text
        application_category: Category (e.g., "DeveloperApplication")
        operating_system: List of supported OS
        price: Software price
        currency: Currency code
        is_free: Whether software is free
        download_url: Download URL
        file_size: Download size
        software_version: Current version
        aggregate_rating: Average rating
        review_count: Number of reviews
        memory_requirements: RAM requirements
        storage_requirements: Disk space requirements
    """

    name: str
    slug: str
    description: str
    image_src: str
    image_alt: str | None = None
    application_category: str | None = None
    operating_system: list[str] = Field(default_factory=list)
    price: float | None = None
    currency: str = "EUR"
    is_free: bool = False
    download_url: str | None = None
    file_size: str | None = None
    software_version: str | None = None
    aggregate_rating: float | None = None
    review_count: int | None = None
    memory_requirements: str | None = None
    storage_requirements: str | None = None


class SoftwareShowcaseSectionContentModel(BaseSectionContent):
    """
    Software showcase section.

    Schema.org mapping: ItemList of SoftwareApplication

    Attributes:
        title: Section title
        subtitle: Section subtitle
        applications: List of applications to display
    """

    title: str | None = None
    subtitle: str | None = None
    applications: list[SoftwareModel] = Field(default_factory=list)
