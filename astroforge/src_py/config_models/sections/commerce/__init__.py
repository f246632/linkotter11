"""Commerce Section Models Package.

This package provides comprehensive Pydantic models for e-commerce and commercial
content in the ASTROFORGE static site generation framework.

The commerce sections enable online stores, service businesses, and subscription
platforms to present products, services, and pricing with complete Schema.org
structured data for optimal SEO and conversion optimization.

Package Organization:
    pricing.py:
        Detailed Pricing Tables:
            - PricingFeatureModel: Feature with inclusion status
            - PricingTierModel: Complete pricing tier/plan
            - BillingToggleModel: Monthly/yearly toggle configuration
            - PricingTableSectionContentModel: Feature comparison table

        Simple Pricing Cards:
            - SimplePlanCtaModel: Call-to-action button
            - SimplePlanModel: Simplified pricing plan
            - PricingSectionContentModel: Basic pricing cards

    products.py:
        Service Models:
            - ServicePriceModel: Service pricing information
            - ServiceItemModel: Individual service offering
            - ServiceGridSectionContentModel: Service offerings grid

        Product Models:
            - ProductOfferModel: Pricing and availability (Schema.org Offer)
            - ProductReviewModel: Customer reviews (Schema.org Review)
            - ProductModel: Complete product with all metadata
            - ProductShowcaseSectionContentModel: Product catalog grid

Key Features:
    1. **Complete E-commerce Support**:
       - Full Schema.org Product markup
       - Google Shopping eligibility
       - Rich snippets with prices and ratings
       - Inventory status tracking (InStock, OutOfStock, PreOrder)
       - Product reviews and aggregate ratings
       - Multiple product types (physical, digital, service)

    2. **Service Business Support**:
       - Service offerings with flexible pricing
       - Feature lists and highlights
       - Custom pricing units (hourly, per project, per session)
       - Category-based organization
       - Collection system integration

    3. **SaaS Pricing Optimization**:
       - Detailed feature comparison tables
       - Monthly/yearly billing toggle
       - Feature inclusion/exclusion indicators
       - Featured plan highlighting
       - Conversion-optimized layouts
       - Sales funnel tracking integration

    4. **Flexible Pricing Presentations**:
       - Detailed comparison tables (PricingTable)
       - Simple pricing cards (Pricing)
       - Custom pricing options ("Contact us")
       - Discount messaging for annual billing
       - Badge support ("Most Popular", "Best Value")

Schema.org Integration:
    All commerce sections provide complete structured data:

    Products:
        - Product: Complete product metadata
        - Offer: Pricing, currency, availability
        - AggregateRating: Star ratings and review counts
        - Review: Individual customer reviews
        - ItemList: Product collections

    Services:
        - Service: Service offerings
        - Offer: Service pricing
        - ItemList: Service collections

    Pricing:
        - Offer: Pricing tiers and plans
        - ItemList: Plan collections

Pricing Comparison:
    Two approaches for different use cases:

    PricingTableSectionContentModel (Detailed):
        ✓ Feature-by-feature comparison
        ✓ Monthly/yearly billing toggle
        ✓ Included/excluded indicators
        ✓ Tooltips for feature details
        ✓ Best for: SaaS, subscriptions, complex services

    PricingSectionContentModel (Simple):
        ✓ Clean pricing cards
        ✓ Simple feature lists
        ✓ No billing toggle
        ✓ Minimal comparison
        ✓ Best for: Simple services, packages, one-time pricing

Product Types Supported:
    Physical Products:
        - Weight and dimensions
        - Shipping information
        - Inventory tracking
        - Multiple images

    Digital Products:
        - File format (PDF, MP4, ZIP, etc.)
        - File size
        - Instant delivery
        - Download links

    Service Products:
        - No physical attributes
        - Scheduling options
        - Duration information
        - Booking links

Collection System Integration:
    Services and products can be managed through collections:

    1. **Define Service Collection** in `pages/services.yaml`::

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
    - Literal types for restricted values
    - Type-safe field definitions with Pydantic validation
    - F-string formatting in error messages

Usage Examples:
    Detailed pricing table with billing toggle::

        >>> pricing_table = PricingTableSectionContentModel(
        ...     title="Choose Your Plan",
        ...     subtitle="Flexible pricing for every need",
        ...     show_billing_toggle=True,
        ...     billing_toggle=BillingToggleModel(
        ...         monthly_label="Monthly",
        ...         yearly_label="Annually",
        ...         yearly_discount="Save 20%"
        ...     ),
        ...     tiers=[
        ...         PricingTierModel(
        ...             name="Professional",
        ...             slug="pro",
        ...             description="For growing businesses",
        ...             price_monthly=49.99,
        ...             price_yearly=499.99,
        ...             features=[
        ...                 PricingFeatureModel(text="Unlimited users", included=True),
        ...                 PricingFeatureModel(text="Priority support", included=True)
        ...             ],
        ...             is_featured=True,
        ...             badge="Most Popular"
        ...         )
        ...     ]
        ... )

    Simple pricing cards::

        >>> simple_pricing = PricingSectionContentModel(
        ...     title="Service Packages",
        ...     plans=[
        ...         SimplePlanModel(
        ...             name="Starter",
        ...             price="$1,500",
        ...             period="one-time",
        ...             features=["3-page website", "Mobile responsive"],
        ...             cta=SimplePlanCtaModel(text="Get Started", url="/contact")
        ...         )
        ...     ]
        ... )

    Service grid::

        >>> services = ServiceGridSectionContentModel(
        ...     title="Our Services",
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

    Product showcase with filtering::

        >>> products = ProductShowcaseSectionContentModel(
        ...     title="Shop All Products",
        ...     show_filters=True,
        ...     filter_by=["category", "price", "brand"],
        ...     products=[
        ...         ProductModel(
        ...             name="Pro Camera",
        ...             slug="pro-camera",
        ...             description="Professional DSLR camera",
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

Conversion Optimization Best Practices:
    Pricing Tables:
        - Show 2-4 tiers (not overwhelming)
        - Mark most popular tier as featured
        - Offer 15-20% annual discount
        - Use social proof badges
        - Clear, action-oriented CTAs

    Product Showcases:
        - High-quality product images
        - Clear pricing and availability
        - Customer reviews and ratings
        - Easy filtering and sorting
        - Mobile-optimized checkout flow

    Service Grids:
        - Clear service descriptions
        - Transparent pricing
        - Feature highlights
        - Strong CTAs
        - Social proof (testimonials, case studies)

SEO Benefits:
    - Complete Schema.org markup for rich snippets
    - Google Shopping eligibility for products
    - Star ratings in search results
    - Price information in search results
    - Structured data for service offerings
    - All content in HTML (crawlable)

Integration Points:
    - Generator: src_py/generator/helpers/collection_pages.py
    - Components: templates_astro/src/components/sections/
    - Validation: src_py/config_models/validation/
    - Type Registry: src_py/config_models/registry.py

Module Exports
==============

All commerce models are exported from this module for convenient importing.
The __all__ list below includes 15+ models organized by category:
- Pricing models (7)
- Service and product models (8)

See Also:
    - PROJECT-INTERNAL/ARCHITECTURE/ADR-004-universal-collection-handling.md
    - templates_astro/src/components/sections/PricingTable.astro
    - templates_astro/src/components/sections/Pricing.astro
    - templates_astro/src/components/sections/ServiceGrid.astro
    - templates_astro/src/components/sections/ProductShowcase.astro
"""

from .pricing import (
    BillingToggleModel,
    PricingFeatureModel,
    PricingSectionContentModel,
    PricingTableSectionContentModel,
    PricingTierModel,
    SimplePlanCtaModel,
    SimplePlanModel,
)
from .products import (
    ProductModel,
    ProductOfferModel,
    ProductReviewModel,
    ProductShowcaseSectionContentModel,
    ServiceGridSectionContentModel,
    ServiceItemModel,
    ServicePriceModel,
)

__all__ = [
    # Pricing models
    "PricingFeatureModel",
    "PricingTierModel",
    "BillingToggleModel",
    "PricingTableSectionContentModel",
    "SimplePlanCtaModel",
    "SimplePlanModel",
    "PricingSectionContentModel",
    # Product and service models
    "ServicePriceModel",
    "ServiceItemModel",
    "ServiceGridSectionContentModel",
    "ProductOfferModel",
    "ProductReviewModel",
    "ProductModel",
    "ProductShowcaseSectionContentModel",
]
