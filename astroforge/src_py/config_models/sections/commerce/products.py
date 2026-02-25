"""Products and Services Section Models.

This module provides Pydantic models for displaying commercial offerings including
services and products in the ASTROFORGE static site generation framework.

These sections enable e-commerce and service-based businesses to showcase their
offerings with rich structured data, pricing information, and full Schema.org
integration for optimal SEO and rich search results.

Module Structure:
    Service Models:
        - ServicePriceModel: Pricing information for services
        - ServiceItemModel: Individual service offering
        - ServiceGridSectionContentModel: Grid of service cards

    Product Models:
        - ProductOfferModel: Pricing and availability (Schema.org Offer)
        - ProductReviewModel: Customer reviews (Schema.org Review)
        - ProductModel: Complete product information (Schema.org Product)
        - ProductShowcaseSectionContentModel: Filterable product grid

Schema.org Integration:
    Service Sections:
        - Service: Individual service offerings
        - ItemList: Collection of services
        - Offer: Service pricing and availability

    Product Sections:
        - Product: Complete product metadata
        - Offer: Pricing, currency, availability
        - AggregateRating: Average ratings and review counts
        - Review: Individual customer reviews

Key Features:
    1. **Full E-commerce Support**:
       - Product catalogs with pricing
       - Inventory status (InStock, OutOfStock, PreOrder, BackOrder)
       - Product variations (physical, digital, service)
       - Customer reviews and ratings

    2. **Service Business Support**:
       - Service offerings with pricing
       - Feature lists and highlights
       - Custom pricing units (per hour, per project, per session)
       - Category-based organization

    3. **Rich Structured Data**:
       - Complete Schema.org Product markup
       - Google Shopping compatibility
       - Rich snippet eligibility
       - Review stars in search results

    4. **Filtering and Organization**:
       - Client-side category filtering
       - Price range filtering
       - Brand filtering
       - Tag-based organization

Collection System Integration:
    Services and products can be managed through the universal collection system:

    1. **Define Collection** in `pages/services.yaml`::

        page_id: services
        collection_type: "services"
        schema_type: "Service"
        item_template: "service-detail"

    2. **Add Service Items** in `pages/services-colllection/*.yaml`::

        name: "Web Development"
        slug: "web-development"
        description: "Full-stack development services"
        price:
          amount: 150.00
          currency: "USD"
          unit: "per hour"
        features:
          - "Responsive design"
          - "SEO optimization"

    3. **Generator Creates**:
       - Service detail pages: /web-development/
       - Service listing: /services/
       - Category archives if configured

Python 3.14.2 Features:
    - Modern type hints: str | None, list[T], dict[K,V]
    - Comprehensive docstrings with Google-style formatting
    - F-string formatting in error messages
    - Return type annotations on validators
    - Literal types for restricted values

Usage Examples:
    Service grid::

        >>> service_grid = ServiceGridSectionContentModel(
        ...     title="Our Services",
        ...     subtitle="Comprehensive web solutions",
        ...     services=[
        ...         ServiceItemModel(
        ...             name="Web Development",
        ...             slug="web-development",
        ...             description="Full-stack development",
        ...             price=ServicePriceModel(amount=150.00, unit="per hour"),
        ...             features=["Responsive", "SEO-optimized"]
        ...         )
        ...     ]
        ... )

    Product showcase::

        >>> products = ProductShowcaseSectionContentModel(
        ...     title="Featured Products",
        ...     show_filters=True,
        ...     filter_by=["category", "price", "brand"],
        ...     products=[
        ...         ProductModel(
        ...             name="Pro Camera",
        ...             slug="pro-camera",
        ...             description="Professional DSLR camera",
        ...             sku="CAM-001",
        ...             brand="CameraCo",
        ...             category="Electronics",
        ...             image_src="/products/camera.jpg",
        ...             offer=ProductOfferModel(
        ...                 price=999.99,
        ...                 currency="USD",
        ...                 availability="InStock"
        ...             ),
        ...             aggregate_rating=4.5,
        ...             review_count=42
        ...         )
        ...     ]
        ... )

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
    - templates_astro/src/components/sections/ServiceGrid.astro
    - templates_astro/src/components/sections/ProductShowcase.astro
"""

from typing import Literal

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# SERVICE GRID MODELS
# =============================================================================


class ServicePriceModel(BaseModel):
    """Price information for a service offering.

    Represents pricing details for services including the numerical amount,
    currency, and optional pricing unit (hourly, per project, per session, etc.).

    Used within ServiceItemModel to communicate pricing to potential clients.
    Supports flexible pricing units for different service billing models.

    Attributes:
        amount (float): Price amount (required).
            The numerical price value without currency symbols.
            Examples: 150.00, 99.99, 2500.00
        currency (str): Three-letter ISO 4217 currency code.
            Standard currency codes for international pricing.
            Examples: "USD", "EUR", "GBP", "CAD"
            Default: "USD"
        unit (str | None): Pricing unit or frequency.
            Describes what the price applies to.
            Examples: "per hour", "per project", "per month", "per session"
            Can also be: "one-time", "annually", "per page"

    Example:
        Hourly rate::

            >>> price = ServicePriceModel(
            ...     amount=150.00,
            ...     currency="USD",
            ...     unit="per hour"
            ... )

        Project-based pricing::

            >>> price = ServicePriceModel(
            ...     amount=5000.00,
            ...     currency="USD",
            ...     unit="per project"
            ... )

        Monthly retainer::

            >>> price = ServicePriceModel(
            ...     amount=2500.00,
            ...     currency="USD",
            ...     unit="per month"
            ... )

        Session-based pricing::

            >>> price = ServicePriceModel(
            ...     amount=250.00,
            ...     currency="EUR",
            ...     unit="per session"
            ... )

    Note:
        The amount should be a decimal number. Currency symbols are added
        automatically by the component based on the currency code.
    """

    amount: float
    currency: str = "USD"
    unit: str | None = None


class ServiceItemModel(BaseModel):
    """Individual service offering card.

    Represents a single service offered by a business, including description,
    pricing, features, and optional call-to-action. Used in service grids to
    showcase professional services, consulting, or any service-based offerings.

    Schema.org Mapping:
        Maps to Schema.org Service with:
            - name → Service.name
            - description → Service.description
            - price → Service.offers (Offer)
            - features → Service.serviceOutput
            - image_src → Service.image

    Attributes:
        name (str): Service name (required).
            Clear, descriptive name of the service.
            Examples: "Web Development", "SEO Consulting", "Graphic Design"
        slug (str): URL-safe identifier (required).
            Used for generating service detail page URLs.
            Examples: "web-development", "seo-consulting", "graphic-design"
        description (str): Service description (required).
            Brief overview of what the service includes.
            Should be 1-2 sentences, 50-100 words.
            Example: "Full-stack web application development with modern frameworks"
        icon (str | None): Icon identifier for visual representation.
            Icon library depends on project configuration.
            Examples: "code", "search", "palette", "megaphone"
        image_src (str | None): Path to service image or illustration.
            Optional visual representation of the service.
            Example: "/images/services/web-development.jpg"
        image_alt (str | None): Alt text for service image.
            Required if image_src is provided.
            Example: "Web development illustration showing code editor"
        price (ServicePriceModel | None): Pricing information.
            Optional pricing details. Can be omitted for "Contact us" pricing.
        features (list[str]): List of key service features or deliverables.
            Bullet points highlighting what's included.
            Examples: ["Responsive design", "SEO optimization", "Analytics setup"]
            Default: []
        cta_text (str | None): Call-to-action button text.
            Text for action button on service card.
            Examples: "Learn More", "Get Started", "Request Quote"
        cta_url (str | None): Call-to-action button URL.
            Link target for the CTA button.
            Examples: "/services/web-development", "/contact", "/quote"
        tags (list[str]): Tags for categorization and filtering.
            Used for client-side filtering or organization.
            Examples: ["development", "web"], ["marketing", "seo"]
            Default: []

    Example:
        Basic service::

            >>> service = ServiceItemModel(
            ...     name="Web Development",
            ...     slug="web-development",
            ...     description="Full-stack web application development"
            ... )

        Service with pricing and features::

            >>> service = ServiceItemModel(
            ...     name="Web Development",
            ...     slug="web-development",
            ...     description="Full-stack web application development with modern frameworks",
            ...     icon="code",
            ...     price=ServicePriceModel(
            ...         amount=150.00,
            ...         currency="USD",
            ...         unit="per hour"
            ...     ),
            ...     features=[
            ...         "Responsive design",
            ...         "SEO optimization",
            ...         "Performance optimization",
            ...         "Analytics integration"
            ...     ],
            ...     cta_text="Learn More",
            ...     cta_url="/services/web-development",
            ...     tags=["development", "web"]
            ... )

        Service with image::

            >>> service = ServiceItemModel(
            ...     name="SEO Consulting",
            ...     slug="seo-consulting",
            ...     description="Comprehensive SEO strategy and implementation",
            ...     icon="search",
            ...     image_src="/images/services/seo.jpg",
            ...     image_alt="SEO analytics dashboard",
            ...     price=ServicePriceModel(
            ...         amount=200.00,
            ...         currency="USD",
            ...         unit="per hour"
            ...     ),
            ...     features=[
            ...         "Technical SEO audit",
            ...         "Keyword research",
            ...         "Content strategy",
            ...         "Link building"
            ...     ],
            ...     cta_text="Request Consultation",
            ...     cta_url="/contact",
            ...     tags=["marketing", "seo"]
            ... )

        Service without pricing (contact for quote)::

            >>> service = ServiceItemModel(
            ...     name="Custom Software Development",
            ...     slug="custom-software",
            ...     description="Tailored software solutions for enterprise needs",
            ...     icon="code",
            ...     features=[
            ...         "Requirements analysis",
            ...         "Custom development",
            ...         "Quality assurance",
            ...         "Ongoing support"
            ...     ],
            ...     cta_text="Contact for Quote",
            ...     cta_url="/contact"
            ... )

    Note:
        Services can be managed as collections by storing them in
        `pages/services-colllection/*.yaml` and processing through
        the universal collection system.
    """

    name: str
    slug: str
    description: str
    icon: str | None = None
    image_src: str | None = None
    image_alt: str | None = None
    price: ServicePriceModel | None = None
    features: list[str] = Field(default_factory=list)
    cta_text: str | None = None
    cta_url: str | None = None
    tags: list[str] = Field(default_factory=list, description="Tags for this service")


class ServiceGridSectionContentModel(BaseSectionContent):
    """Service grid section for displaying service offerings.

    Displays a responsive grid of service cards showcasing professional services,
    consulting offerings, or any service-based business model. Each card includes
    service details, pricing, features, and call-to-action buttons.

    Perfect for agencies, consultancies, freelancers, and service-based businesses
    to present their offerings in a clean, organized format.

    Features:
        - Responsive grid layout (2-3 columns)
        - Service icons or images
        - Pricing display with flexible units
        - Feature lists
        - Call-to-action buttons
        - Hover effects and card shadows

    Schema.org Mapping:
        Maps to ItemList of Service with:
            - @type: "ItemList"
            - itemListElement → array of Service objects
            - Each service includes offers (Offer) with pricing

    Component Variants:
        The Astro component supports multiple layouts:
            - grid: Standard card grid (default)
            - list: Vertical list with detailed information
            - minimal: Clean minimal cards
            - featured: Large featured service + smaller cards

    Attributes:
        title (str | None): Section title.
            Describes the service collection.
            Examples: "Our Services", "What We Offer", "Service Packages"
        subtitle (str | None): Section subtitle or description.
            Additional context about the services.
            Example: "Comprehensive solutions for your business needs"
        services (list[ServiceItemModel]): List of service offerings.
            Order determines display sequence in the grid.
            Default: []

    Example:
        Basic service grid::

            >>> service_grid = ServiceGridSectionContentModel(
            ...     title="Our Services",
            ...     services=[
            ...         ServiceItemModel(
            ...             name="Consulting",
            ...             slug="consulting",
            ...             description="Expert guidance"
            ...         )
            ...     ]
            ... )

        Complete service grid with pricing::

            >>> service_grid = ServiceGridSectionContentModel(
            ...     title="Professional Services",
            ...     subtitle="Comprehensive solutions for your business",
            ...     services=[
            ...         ServiceItemModel(
            ...             name="Web Development",
            ...             slug="web-development",
            ...             description="Full-stack web application development",
            ...             icon="code",
            ...             price=ServicePriceModel(
            ...                 amount=150.00,
            ...                 currency="USD",
            ...                 unit="per hour"
            ...             ),
            ...             features=[
            ...                 "Responsive design",
            ...                 "SEO optimization",
            ...                 "Performance tuning"
            ...             ],
            ...             cta_text="Learn More",
            ...             cta_url="/services/web-development"
            ...         ),
            ...         ServiceItemModel(
            ...             name="SEO Consulting",
            ...             slug="seo-consulting",
            ...             description="Boost your search engine rankings",
            ...             icon="search",
            ...             price=ServicePriceModel(
            ...                 amount=200.00,
            ...                 currency="USD",
            ...                 unit="per hour"
            ...             ),
            ...             features=[
            ...                 "Technical SEO audit",
            ...                 "Keyword research",
            ...                 "Content strategy"
            ...             ],
            ...             cta_text="Get Started",
            ...             cta_url="/contact"
            ...         ),
            ...         ServiceItemModel(
            ...             name="Graphic Design",
            ...             slug="graphic-design",
            ...             description="Creative design solutions",
            ...             icon="palette",
            ...             price=ServicePriceModel(
            ...                 amount=100.00,
            ...                 currency="USD",
            ...                 unit="per hour"
            ...             ),
            ...             features=[
            ...                 "Brand identity",
            ...                 "Print materials",
            ...                 "Digital assets"
            ...             ],
            ...             cta_text="View Portfolio",
            ...             cta_url="/portfolio"
            ...         )
            ...     ]
            ... )

        Service packages (project-based pricing)::

            >>> packages = ServiceGridSectionContentModel(
            ...     title="Service Packages",
            ...     subtitle="Choose the package that fits your needs",
            ...     services=[
            ...         ServiceItemModel(
            ...             name="Starter Package",
            ...             slug="starter",
            ...             description="Perfect for small businesses",
            ...             price=ServicePriceModel(
            ...                 amount=2500.00,
            ...                 currency="USD",
            ...                 unit="one-time"
            ...             ),
            ...             features=[
            ...                 "5-page website",
            ...                 "Mobile responsive",
            ...                 "Basic SEO"
            ...             ],
            ...             cta_text="Get Started",
            ...             cta_url="/contact?package=starter"
            ...         ),
            ...         ServiceItemModel(
            ...             name="Professional Package",
            ...             slug="professional",
            ...             description="For growing businesses",
            ...             price=ServicePriceModel(
            ...                 amount=5000.00,
            ...                 currency="USD",
            ...                 unit="one-time"
            ...             ),
            ...             features=[
            ...                 "10-page website",
            ...                 "Custom design",
            ...                 "Advanced SEO",
            ...                 "Analytics setup"
            ...             ],
            ...             cta_text="Choose Plan",
            ...             cta_url="/contact?package=pro"
            ...         )
            ...     ]
            ... )

    Collection System Integration:
        For large service catalogs, use the collection system:

        1. Define in `pages/services.yaml`::

            page_id: services
            collection_type: "services"
            schema_type: "Service"

        2. Add services in `pages/services-colllection/*.yaml`

        3. Generator creates service detail pages and listings

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
        - templates_astro/src/components/sections/ServiceGrid.astro
    """

    title: str | None = None
    subtitle: str | None = None
    services: list[ServiceItemModel] = Field(default_factory=list)


# =============================================================================
# PRODUCT SHOWCASE MODELS
# =============================================================================


class ProductOfferModel(BaseModel):
    """Product offer with pricing and availability information.

    Represents a complete Schema.org Offer for a product, including price,
    currency, availability status, and optional validity period. Required
    for proper e-commerce structured data and Google Shopping integration.

    This model maps directly to Schema.org's Offer type, enabling rich
    product snippets in search results with price, availability, and
    seller information.

    Schema.org Mapping:
        Maps to Schema.org Offer with:
            - price → Offer.price
            - currency → Offer.priceCurrency
            - availability → Offer.availability (ItemAvailability enum)
            - price_valid_until → Offer.priceValidUntil
            - url → Offer.url
            - seller → Offer.seller (Organization)

    Attributes:
        price (float): Product price (required).
            Numerical price value without currency symbols.
            Examples: 29.99, 499.00, 1299.99
        currency (str): Three-letter ISO 4217 currency code.
            Standard currency codes for international e-commerce.
            Examples: "USD", "EUR", "GBP", "CAD", "JPY"
            Default: "EUR"
        availability (Literal): Stock availability status.
            Valid values:
                - "InStock": Product available for immediate purchase
                - "OutOfStock": Product temporarily unavailable
                - "PreOrder": Product available for pre-order
                - "BackOrder": Product on back order
            Default: "InStock"
        price_valid_until (str | None): ISO date when price expires.
            Format: YYYY-MM-DD
            Used for sales, promotions, or dynamic pricing.
            Examples: "2026-12-31", "2024-06-30"
        url (str | None): Direct purchase or product detail URL.
            Link to buy the product or view full details.
            Examples: "/buy/product-123", "/products/pro-camera"
        seller (str | None): Seller or organization name.
            The business or entity selling the product.
            Examples: "My Store", "TechRetail Inc.", "Global Electronics"

    Example:
        Basic offer::

            >>> offer = ProductOfferModel(
            ...     price=29.99,
            ...     currency="USD",
            ...     availability="InStock"
            ... )

        Complete offer with validity::

            >>> offer = ProductOfferModel(
            ...     price=499.99,
            ...     currency="USD",
            ...     availability="InStock",
            ...     price_valid_until="2024-12-31",
            ...     url="/buy/pro-camera",
            ...     seller="TechRetail Inc."
            ... )

        Pre-order offer::

            >>> offer = ProductOfferModel(
            ...     price=999.99,
            ...     currency="USD",
            ...     availability="PreOrder",
            ...     url="/preorder/new-gadget"
            ... )

        Out of stock offer::

            >>> offer = ProductOfferModel(
            ...     price=79.99,
            ...     currency="EUR",
            ...     availability="OutOfStock"
            ... )

        Limited-time sale::

            >>> offer = ProductOfferModel(
            ...     price=199.99,
            ...     currency="USD",
            ...     availability="InStock",
            ...     price_valid_until="2024-06-30",
            ...     url="/sale/summer-deal"
            ... )

    Note:
        The availability field affects how search engines display your product.
        Google Shopping requires accurate availability information for eligibility.
    """

    price: float
    currency: str = "EUR"
    availability: Literal["InStock", "OutOfStock", "PreOrder", "BackOrder"] = "InStock"
    price_valid_until: str | None = None
    url: str | None = None
    seller: str | None = None


class ProductReviewModel(BaseModel):
    """Customer review for a product.

    Represents an individual customer review with rating, text, and author
    information. Used to display social proof and contribute to aggregate
    ratings in Schema.org Product markup.

    Multiple reviews contribute to the product's AggregateRating, which
    displays as star ratings in search results.

    Schema.org Mapping:
        Maps to Schema.org Review with:
            - author → Review.author (Person.name)
            - rating → Review.reviewRating (Rating.ratingValue)
            - review_body → Review.reviewBody
            - date_published → Review.datePublished

    Attributes:
        author (str): Reviewer's name (required).
            Can be full name or username.
            Examples: "John Doe", "JaneSmith123", "TechEnthusiast"
        rating (int): Star rating from 1-5 (required).
            Validated to be between 1 (lowest) and 5 (highest).
            Examples: 5 (excellent), 4 (good), 3 (average), 2 (poor), 1 (very poor)
        review_body (str): Review text content (required).
            The customer's written review. Should be substantive.
            Example: "Excellent product! The quality exceeded my expectations..."
        date_published (str | None): ISO date when review was published.
            Format: YYYY-MM-DD
            Examples: "2024-01-15", "2023-12-20"

    Example:
        Basic review::

            >>> review = ProductReviewModel(
            ...     author="John Doe",
            ...     rating=5,
            ...     review_body="Excellent product! Highly recommend."
            ... )

        Review with date::

            >>> review = ProductReviewModel(
            ...     author="Jane Smith",
            ...     rating=4,
            ...     review_body="Great camera with excellent image quality. Minor issues with battery life.",
            ...     date_published="2024-01-15"
            ... )

        Detailed review::

            >>> review = ProductReviewModel(
            ...     author="TechReviewer99",
            ...     rating=5,
            ...     review_body="This camera exceeded all my expectations. "
            ...                 "The image quality is outstanding, even in low light. "
            ...                 "The autofocus is lightning fast and accurate. "
            ...                 "Professional build quality that feels premium. "
            ...                 "Highly recommended for both amateurs and professionals.",
            ...     date_published="2024-02-01"
            ... )

        Mixed review::

            >>> review = ProductReviewModel(
            ...     author="CriticalBuyer",
            ...     rating=3,
            ...     review_body="Decent product but overpriced. Quality is good but not exceptional for the cost.",
            ...     date_published="2023-11-20"
            ... )

    Validation:
        - rating must be an integer between 1 and 5 (inclusive)
        - review_body should be substantive (typically 20+ characters)
        - date_published should be in ISO format if provided

    Note:
        Reviews contribute to the product's aggregate_rating and review_count
        in ProductModel, which affects search result display.
    """

    author: str
    rating: int = Field(ge=1, le=5)
    review_body: str
    date_published: str | None = None


class ProductModel(BaseModel):
    """Complete product information with Schema.org Product markup.

    Represents a comprehensive product definition with all metadata required
    for e-commerce functionality, SEO optimization, and rich search results.
    Includes pricing, reviews, images, and product-specific attributes.

    This model provides full Schema.org Product support, enabling:
        - Rich product snippets in Google Search
        - Google Shopping eligibility
        - Star ratings in search results
        - Product detail structured data

    Product Types:
        - **physical**: Tangible products (requires shipping)
        - **digital**: Downloadable products (files, software)
        - **service**: Service-based products

    Schema.org Mapping:
        Maps to Schema.org Product with:
            - name → Product.name
            - description → Product.description
            - sku → Product.sku
            - brand → Product.brand
            - category → Product.category
            - image_src/images → Product.image
            - offer → Product.offers (Offer)
            - aggregate_rating → Product.aggregateRating
            - reviews → Product.review (array of Review)

    Attributes:
        name (str): Product name (required).
            Clear, descriptive product name.
            Examples: "Pro Camera", "Premium Headphones", "SEO Toolkit"
        slug (str): URL-safe product identifier (required).
            Used for product detail page URLs.
            Examples: "pro-camera", "premium-headphones", "seo-toolkit"
        url (str | None): Product detail page URL.
            Optional link to full product page.
            Examples: "/products/pro-camera", "/shop/headphones"
        description (str): Product description (required).
            Detailed product description. Should be 50-200 words.
            Include key features, benefits, and use cases.
            Example: "Professional DSLR camera with 24MP sensor..."
        sku (str | None): Stock Keeping Unit identifier.
            Internal product code for inventory management.
            Examples: "CAM-001", "HP-PRO-2024", "PROD-12345"
        brand (str | None): Brand or manufacturer name.
            Examples: "CameraCo", "AudioTech", "DigitalTools Inc."
        category (str | None): Product category.
            Used for organization and filtering.
            Examples: "Electronics", "Software", "Accessories"
        image_src (str): Main product image path (required).
            Primary product photo. Recommended: 1200x1200px minimum.
            Example: "/images/products/camera.jpg"
        image_alt (str | None): Alt text for main image.
            Required for accessibility.
            Example: "Pro Camera - front view with lens attached"
        images (list[str]): Additional product images.
            Gallery of supplementary product photos.
            Examples: ["/products/camera-side.jpg", "/products/camera-back.jpg"]
            Default: []
        offer (ProductOfferModel): Pricing and availability (required).
            Complete offer information with price, currency, availability.
        aggregate_rating (float | None): Average customer rating.
            Calculated from all reviews. Scale: 0.0 to 5.0
            Example: 4.5
        review_count (int | None): Total number of reviews.
            Displayed alongside rating.
            Example: 42
        reviews (list[ProductReviewModel]): Customer reviews.
            Individual review objects.
            Default: []
        product_type (Literal): Product type classification.
            Values: "physical", "digital", "service"
            Default: "physical"
        file_format (str | None): Format for digital products.
            Applicable when product_type="digital"
            Examples: "PDF", "MP4", "ZIP", "EPUB"
        file_size (str | None): File size for digital products.
            Applicable when product_type="digital"
            Examples: "5.2 MB", "1.8 GB", "350 KB"
        weight (str | None): Weight for physical products.
            Applicable when product_type="physical"
            Examples: "1.5 kg", "500 g", "2 lbs"
        dimensions (str | None): Dimensions for physical products.
            Applicable when product_type="physical"
            Format: "L x W x H"
            Examples: "15 x 10 x 8 cm", "12 x 8 x 3 inches"

    Example:
        Basic product::

            >>> product = ProductModel(
            ...     name="Pro Camera",
            ...     slug="pro-camera",
            ...     description="Professional DSLR camera",
            ...     image_src="/products/camera.jpg",
            ...     offer=ProductOfferModel(
            ...         price=999.99,
            ...         currency="USD",
            ...         availability="InStock"
            ...     )
            ... )

        Complete physical product::

            >>> product = ProductModel(
            ...     name="Pro Camera DSLR 3000",
            ...     slug="pro-camera-dslr-3000",
            ...     url="/products/pro-camera-dslr-3000",
            ...     description="Professional-grade DSLR camera with 24MP sensor, 4K video, and weather sealing",
            ...     sku="CAM-DSLR-3000",
            ...     brand="CameraCo",
            ...     category="Electronics",
            ...     image_src="/images/products/camera-main.jpg",
            ...     image_alt="Pro Camera DSLR 3000 - front view",
            ...     images=[
            ...         "/images/products/camera-side.jpg",
            ...         "/images/products/camera-back.jpg",
            ...         "/images/products/camera-top.jpg"
            ...     ],
            ...     offer=ProductOfferModel(
            ...         price=999.99,
            ...         currency="USD",
            ...         availability="InStock",
            ...         url="/buy/camera-dslr-3000"
            ...     ),
            ...     aggregate_rating=4.5,
            ...     review_count=42,
            ...     reviews=[
            ...         ProductReviewModel(
            ...             author="John Photographer",
            ...             rating=5,
            ...             review_body="Outstanding camera! Professional quality.",
            ...             date_published="2024-01-15"
            ...         )
            ...     ],
            ...     product_type="physical",
            ...     weight="1.5 kg",
            ...     dimensions="15 x 10 x 8 cm"
            ... )

        Digital product::

            >>> product = ProductModel(
            ...     name="SEO Toolkit Pro",
            ...     slug="seo-toolkit-pro",
            ...     description="Complete SEO analysis and optimization toolkit",
            ...     sku="SOFT-SEO-PRO",
            ...     brand="DigitalTools",
            ...     category="Software",
            ...     image_src="/products/seo-toolkit.jpg",
            ...     image_alt="SEO Toolkit dashboard screenshot",
            ...     offer=ProductOfferModel(
            ...         price=49.99,
            ...         currency="USD",
            ...         availability="InStock"
            ...     ),
            ...     product_type="digital",
            ...     file_format="ZIP",
            ...     file_size="25 MB"
            ... )

        Service product::

            >>> product = ProductModel(
            ...     name="Premium Support Package",
            ...     slug="premium-support",
            ...     description="24/7 priority support with dedicated account manager",
            ...     category="Services",
            ...     image_src="/products/support.jpg",
            ...     offer=ProductOfferModel(
            ...         price=299.00,
            ...         currency="USD",
            ...         availability="InStock"
            ...     ),
            ...     product_type="service"
            ... )

    Collection System Integration:
        Products can be managed as collections:

        1. Define in `pages/products.yaml`::

            page_id: products
            collection_type: "products"
            schema_type: "Product"

        2. Add products in `pages/products-colllection/*.yaml`

        3. Generator creates product detail pages and catalog

    See Also:
        - ProductOfferModel (pricing and availability)
        - ProductReviewModel (customer reviews)
        - ProductShowcaseSectionContentModel (product catalog display)
    """

    name: str
    slug: str
    url: str | None = None
    description: str
    sku: str | None = None
    brand: str | None = None
    category: str | None = None
    image_src: str
    image_alt: str | None = None
    images: list[str] = Field(default_factory=list)
    offer: ProductOfferModel
    aggregate_rating: float | None = None
    review_count: int | None = None
    reviews: list[ProductReviewModel] = Field(default_factory=list)
    product_type: Literal["physical", "digital", "service"] = "physical"
    file_format: str | None = None
    file_size: str | None = None
    weight: str | None = None
    dimensions: str | None = None


class ProductShowcaseSectionContentModel(BaseSectionContent):
    """Product showcase section for displaying filterable product catalogs.

    Displays a responsive grid of product cards with optional filtering by
    category, price range, brand, or custom attributes. Perfect for e-commerce
    stores, product catalogs, and online shops.

    Features:
        - Responsive product grid (2-4 columns)
        - Client-side filtering (no page reload)
        - Product images with hover effects
        - Price and availability display
        - Star ratings and review counts
        - Add to cart buttons (if integrated)
        - Sort by price, rating, name
        - SEO-friendly (all products in HTML)

    Filter Options:
        - **category**: Filter by product categories
        - **price**: Filter by price ranges (e.g., $0-$50, $50-$100)
        - **brand**: Filter by manufacturer/brand
        - **rating**: Filter by minimum star rating
        - **availability**: Filter by stock status

    Schema.org Mapping:
        Maps to ItemList of Product with:
            - @type: "ItemList"
            - itemListElement → array of Product objects
            - Each product includes:
                - offers (Offer) with price and availability
                - aggregateRating (AggregateRating) with star ratings
                - review (array of Review) for customer feedback

    Component Variants:
        The Astro component supports multiple layouts:
            - grid: Standard product grid (default)
            - list: Detailed list view with larger images
            - masonry: Pinterest-style masonry layout
            - carousel: Horizontal scrolling carousel

    Attributes:
        title (str | None): Section title.
            Describes the product collection.
            Examples: "Featured Products", "Bestsellers", "New Arrivals"
        subtitle (str | None): Section subtitle or description.
            Additional context about the products.
            Example: "Handpicked products just for you"
        products (list[ProductModel]): Products to display.
            Can be inline or populated from collection generator.
            Default: []
        show_filters (bool): Whether to show filter controls.
            If True, displays filter sidebar or top bar.
            If False, shows all products without filtering UI.
            Default: False
        filter_by (list[str]): Filter categories to enable.
            List of filterable attributes.
            Options: ["category", "price", "brand", "rating", "availability"]
            Default: []

    Example:
        Basic product showcase::

            >>> showcase = ProductShowcaseSectionContentModel(
            ...     title="Featured Products",
            ...     products=[
            ...         ProductModel(
            ...             name="Product 1",
            ...             slug="product-1",
            ...             description="Great product",
            ...             image_src="/products/1.jpg",
            ...             offer=ProductOfferModel(price=49.99)
            ...         )
            ...     ]
            ... )

        Product showcase with filtering::

            >>> showcase = ProductShowcaseSectionContentModel(
            ...     title="Shop All Products",
            ...     subtitle="Browse our complete catalog",
            ...     show_filters=True,
            ...     filter_by=["category", "price", "brand"],
            ...     products=[
            ...         ProductModel(
            ...             name="Pro Camera",
            ...             slug="pro-camera",
            ...             description="Professional DSLR camera",
            ...             sku="CAM-001",
            ...             brand="CameraCo",
            ...             category="Electronics",
            ...             image_src="/products/camera.jpg",
            ...             image_alt="Pro Camera",
            ...             offer=ProductOfferModel(
            ...                 price=999.99,
            ...                 currency="USD",
            ...                 availability="InStock"
            ...             ),
            ...             aggregate_rating=4.5,
            ...             review_count=42
            ...         ),
            ...         ProductModel(
            ...             name="Wireless Headphones",
            ...             slug="wireless-headphones",
            ...             description="Premium noise-cancelling headphones",
            ...             sku="HP-002",
            ...             brand="AudioTech",
            ...             category="Electronics",
            ...             image_src="/products/headphones.jpg",
            ...             offer=ProductOfferModel(
            ...                 price=299.99,
            ...                 currency="USD",
            ...                 availability="InStock"
            ...             ),
            ...             aggregate_rating=4.7,
            ...             review_count=128
            ...         )
            ...     ]
            ... )

        Featured products (no filters)::

            >>> featured = ProductShowcaseSectionContentModel(
            ...     title="Bestsellers",
            ...     subtitle="Our most popular products",
            ...     show_filters=False,
            ...     products=[...]
            ... )

        Category-specific showcase::

            >>> electronics = ProductShowcaseSectionContentModel(
            ...     title="Electronics",
            ...     subtitle="Latest gadgets and devices",
            ...     show_filters=True,
            ...     filter_by=["price", "brand", "rating"],
            ...     products=[...]  # Pre-filtered for Electronics category
            ... )

    Collection System Integration:
        For large product catalogs, use the collection system:

        1. Define in `pages/shop.yaml`::

            page_id: shop
            collection_type: "products"
            schema_type: "Product"
            item_template: "product-detail"
            pagination:
              enabled: true
              posts_per_page: 24

        2. Add products in `pages/shop-colllection/*.yaml`

        3. Generator creates:
            - Product detail pages: /product-slug/
            - Category archives: /category-slug/
            - Shop listing: /shop/, /shop/page/2/

    SEO Benefits:
        - Complete Schema.org Product markup
        - Rich snippets with prices and ratings
        - Google Shopping eligibility
        - All product data in HTML (crawlable)

    Performance:
        - Lazy load product images
        - Client-side filtering (no page reload)
        - Optimize images for web (WebP recommended)
        - Consider pagination for large catalogs

    See Also:
        - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
        - templates_astro/src/components/sections/ProductShowcase.astro
        - ProductModel (individual product structure)
    """

    title: str | None = None
    subtitle: str | None = None
    products: list[ProductModel] = Field(default_factory=list)
    show_filters: bool = False
    filter_by: list[str] = Field(default_factory=list)
