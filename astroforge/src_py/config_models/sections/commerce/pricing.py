"""Pricing Section Models.

This module provides Pydantic models for displaying pricing information in
the ASTROFORGE static site generation framework.

Pricing sections enable SaaS companies, service businesses, and subscription-based
products to present tiered pricing plans with feature comparisons, billing toggles,
and conversion-optimized layouts.

Module Structure:
    Detailed Pricing Tables:
        - PricingFeatureModel: Individual feature with included/excluded status
        - PricingTierModel: Complete pricing tier/plan with features
        - BillingToggleModel: Monthly/yearly billing toggle configuration
        - PricingTableSectionContentModel: Comprehensive pricing comparison table

    Simple Pricing Cards:
        - SimplePlanCtaModel: Call-to-action button for plans
        - SimplePlanModel: Simplified plan for basic pricing displays
        - PricingSectionContentModel: Simple pricing card layout

Two Pricing Approaches:
    1. **Pricing Table** (Detailed):
       - Feature-by-feature comparison
       - Toggle between monthly/yearly billing
       - Included/excluded feature indicators
       - Complex plans with many features
       - Best for: SaaS, complex services

    2. **Simple Pricing** (Cards):
       - Basic plan cards
       - Simple feature lists
       - Fixed pricing display
       - Minimal comparison
       - Best for: Simple services, packages

Schema.org Integration:
    Both pricing types map to Schema.org Offer with:
        - name → Offer.name
        - price → Offer.price
        - currency → Offer.priceCurrency
        - features → Offer.description

Key Features:
    1. **Billing Period Toggle**:
       - Switch between monthly and yearly pricing
       - Optional discount display for annual billing
       - Smooth price transitions with animation

    2. **Feature Comparison**:
       - Checkmarks for included features
       - X marks or grayed text for excluded features
       - Optional tooltips for feature details

    3. **Conversion Optimization**:
       - "Most Popular" badge support
       - Featured plan highlighting
       - Clear call-to-action buttons
       - Mobile-responsive layouts

    4. **Sales Funnel Integration**:
       - Optional salesFunnelLevel (1-3)
       - Optional salesFunnelId for tracking
       - Support for multi-step conversion paths

Python 3.14.2 Features:
    - Modern type hints: str | None, list[T], dict[K,V]
    - Comprehensive docstrings with Google-style formatting
    - Literal types for restricted values (funnel levels, availability)
    - F-string formatting in error messages
    - Return type annotations on validators

Usage Examples:
    Detailed pricing table::

        >>> pricing = PricingTableSectionContentModel(
        ...     title="Choose Your Plan",
        ...     subtitle="Flexible pricing for every need",
        ...     show_billing_toggle=True,
        ...     tiers=[
        ...         PricingTierModel(
        ...             name="Professional",
        ...             slug="pro",
        ...             description="For growing businesses",
        ...             price_monthly=49.99,
        ...             price_yearly=499.99,
        ...             currency="USD",
        ...             features=[
        ...                 PricingFeatureModel(text="Unlimited users", included=True),
        ...                 PricingFeatureModel(text="Priority support", included=True)
        ...             ],
        ...             is_featured=True
        ...         )
        ...     ]
        ... )

    Simple pricing cards::

        >>> pricing = PricingSectionContentModel(
        ...     title="Simple Pricing",
        ...     plans=[
        ...         SimplePlanModel(
        ...             name="Starter",
        ...             price="$9",
        ...             period="/month",
        ...             features=["5 projects", "1GB storage"],
        ...             cta=SimplePlanCtaModel(text="Get Started", url="/signup")
        ...         )
        ...     ]
        ... )

See Also:
    - templates_astro/src/components/sections/PricingTable.astro
    - templates_astro/src/components/sections/Pricing.astro
"""

from typing import Literal

from pydantic import BaseModel, Field

from ..base import BaseSectionContent, StrictModel

# =============================================================================
# PRICING TABLE MODELS (Detailed comparison tables)
# =============================================================================


class PricingFeatureModel(StrictModel):
    """Individual feature in a pricing tier with inclusion status.

    Represents a single feature within a pricing plan, indicating whether
    it's included or excluded, with optional tooltip for additional details.

    Used in pricing comparison tables to show feature-by-feature differences
    between tiers. Visual indicators (checkmarks, X marks) are automatically
    rendered based on the `included` flag.

    Visual Rendering:
        - included=True: Green checkmark + feature text
        - included=False: Gray X mark + grayed feature text

    Attributes:
        text (str): Feature description text (required).
            Should be clear and concise (3-8 words).
            Examples: "Unlimited projects", "Priority support", "Advanced analytics"
        included (bool): Whether feature is included in this tier.
            True = feature available, False = feature not available
            Default: True
        tooltip (str | None): Optional tooltip with additional details.
            Shown on hover. Use for clarifying feature limits or details.
            Examples: "Available in Pro plan", "Up to 100 users", "Email support only"

    Example:
        Included feature::

            >>> feature = PricingFeatureModel(
            ...     text="Unlimited projects",
            ...     included=True
            ... )

        Excluded feature::

            >>> feature = PricingFeatureModel(
            ...     text="Priority support",
            ...     included=False
            ... )

        Feature with tooltip::

            >>> feature = PricingFeatureModel(
            ...     text="Team members",
            ...     included=True,
            ...     tooltip="Up to 10 team members"
            ... )

        Feature explaining limitation::

            >>> feature = PricingFeatureModel(
            ...     text="API access",
            ...     included=False,
            ...     tooltip="Available in Enterprise plan"
            ... )

    Note:
        Keep feature text consistent across tiers for proper comparison.
        Order matters - list features in the same order for all tiers.
    """

    text: str
    included: bool = True
    tooltip: str | None = None


class PricingTierModel(StrictModel):
    """Complete pricing tier/plan with features and metadata.

    Represents a single pricing option in a comparison table or pricing grid.
    Includes pricing for both monthly and yearly billing, feature lists,
    highlighting options, and conversion tracking metadata.

    This is the comprehensive pricing model used for detailed pricing tables
    with feature comparisons and billing toggles.

    Highlighting Options:
        - is_featured/is_popular: Visual emphasis (colored border, shadow)
        - badge: Custom badge text ("Most Popular", "Best Value", etc.)
        - Typically one tier per section is featured

    Sales Funnel Integration:
        - salesFunnelLevel: 1 (decision), 2 (consideration), 3 (awareness)
        - salesFunnelId: Tracking identifier (defaults to slug or first tag)
        - Used for conversion tracking and analytics

    Schema.org Mapping:
        Maps to Schema.org Offer with:
            - name → Offer.name
            - description → Offer.description
            - price_monthly/price_yearly → Offer.price
            - currency → Offer.priceCurrency
            - features → Offer.description (combined)

    Attributes:
        name (str): Plan name (required).
            Clear, descriptive tier name.
            Examples: "Starter", "Professional", "Enterprise", "Basic"
        slug (str): URL-safe identifier (required).
            Used for tracking and linking.
            Examples: "starter", "pro", "enterprise"
        description (str | None): Plan description or tagline.
            Brief explanation of who this plan is for.
            Examples: "For individuals", "For growing businesses", "For large teams"
        price_monthly (float | None): Monthly billing price.
            Numerical price for monthly subscription.
            Examples: 9.99, 49.99, 199.99
        price_yearly (float | None): Yearly billing price.
            Numerical price for annual subscription.
            Usually discounted vs. 12x monthly.
            Examples: 99.99, 499.99, 1999.99
        price_display (str | None): Custom price text override.
            Use instead of numerical prices for custom pricing.
            Examples: "Contact us", "Custom", "Free", "$99/mo"
        price_unit (str | None): Price unit or billing frequency.
            Additional context for pricing.
            Examples: "per user", "per month", "per session", "one-time"
        currency (str): Three-letter ISO currency code.
            Examples: "USD", "EUR", "GBP"
            Default: "USD"
        features (list[PricingFeatureModel]): List of plan features.
            Feature comparison with included/excluded status.
            Default: []
        cta_text (str): Call-to-action button text.
            Examples: "Get Started", "Start Free Trial", "Contact Sales", "Choose Plan"
            Default: "Get Started"
        cta_url (str): Call-to-action button URL.
            Link target for signup or contact.
            Examples: "/signup?plan=pro", "/contact", "#checkout"
            Default: "#"
        is_featured (bool): Whether to visually highlight this tier.
            Typically used for recommended or most popular plan.
            Default: False
        is_popular (bool): Alternative flag for highlighting.
            Alias for is_featured.
            Default: False
        badge (str | None): Badge text displayed on tier.
            Examples: "Most Popular", "Best Value", "Recommended", "New"
        tags (list[str]): Tags for categorization or filtering.
            Examples: ["business", "popular"], ["advanced", "enterprise"]
            Default: []
        salesFunnelLevel (Literal[1, 2, 3] | None): Conversion funnel stage.
            1 = Decision stage (ready to buy)
            2 = Consideration stage (comparing options)
            3 = Awareness stage (learning)
        salesFunnelId (str | None): Funnel tracking identifier.
            Used for analytics. Defaults to slug or first tag if not set.
            Examples: "web-dev", "seo-services", "consulting"

    Example:
        Basic pricing tier::

            >>> tier = PricingTierModel(
            ...     name="Professional",
            ...     slug="pro",
            ...     price_monthly=49.99,
            ...     features=[
            ...         PricingFeatureModel(text="Unlimited projects", included=True)
            ...     ]
            ... )

        Featured tier with monthly/yearly pricing::

            >>> tier = PricingTierModel(
            ...     name="Professional",
            ...     slug="pro",
            ...     description="For growing businesses",
            ...     price_monthly=49.99,
            ...     price_yearly=499.99,
            ...     currency="USD",
            ...     features=[
            ...         PricingFeatureModel(text="Unlimited users", included=True),
            ...         PricingFeatureModel(text="Priority support", included=True),
            ...         PricingFeatureModel(text="Advanced analytics", included=True),
            ...         PricingFeatureModel(text="Custom integrations", included=False)
            ...     ],
            ...     cta_text="Start Free Trial",
            ...     cta_url="/signup?plan=pro",
            ...     is_featured=True,
            ...     badge="Most Popular",
            ...     tags=["business", "popular"]
            ... )

        Enterprise tier with custom pricing::

            >>> tier = PricingTierModel(
            ...     name="Enterprise",
            ...     slug="enterprise",
            ...     description="For large organizations",
            ...     price_display="Contact us",
            ...     features=[
            ...         PricingFeatureModel(text="Unlimited everything", included=True),
            ...         PricingFeatureModel(text="Dedicated account manager", included=True),
            ...         PricingFeatureModel(text="Custom SLA", included=True)
            ...     ],
            ...     cta_text="Contact Sales",
            ...     cta_url="/contact",
            ...     badge="Best for Teams"
            ... )

        Free tier::

            >>> tier = PricingTierModel(
            ...     name="Free",
            ...     slug="free",
            ...     description="For individuals getting started",
            ...     price_display="$0",
            ...     price_monthly=0.00,
            ...     features=[
            ...         PricingFeatureModel(text="5 projects", included=True),
            ...         PricingFeatureModel(text="1GB storage", included=True),
            ...         PricingFeatureModel(text="Community support", included=True),
            ...         PricingFeatureModel(text="Priority support", included=False)
            ...     ],
            ...     cta_text="Get Started Free",
            ...     cta_url="/signup?plan=free"
            ... )

    Note:
        When show_billing_toggle is enabled, component switches between
        price_monthly and price_yearly. Ensure both are set if using toggle.
    """

    name: str
    slug: str
    description: str | None = None
    price_monthly: float | None = None
    price_yearly: float | None = None
    price_display: str | None = None
    price_unit: str | None = None
    currency: str = "USD"
    features: list[PricingFeatureModel] = Field(default_factory=list)
    cta_text: str = "Get Started"
    cta_url: str = "#"
    is_featured: bool = False
    is_popular: bool = False
    badge: str | None = None
    tags: list[str] = Field(default_factory=list, description="Tags for this pricing tier")
    salesFunnelLevel: Literal[1, 2, 3] | None = Field(
        default=None,
        description="Override section's funnel level for this tier (1=decision, 2=consideration, 3=awareness)",
    )
    salesFunnelId: str | None = Field(
        default=None,
        description="Funnel chain identifier. If not set, derived from slug or first tag.",
    )


class BillingToggleModel(BaseModel):
    """Billing period toggle configuration for pricing tables.

    Configures the labels and discount messaging for the monthly/yearly
    billing toggle switch in pricing tables. This toggle allows users to
    switch between monthly and annual pricing with a single click.

    The toggle typically displays as a switch or segmented control above
    the pricing tiers, instantly updating all displayed prices when toggled.

    Common Use Cases:
        - SaaS subscription pricing
        - Membership plans
        - Service retainers
        - Software licenses

    Attributes:
        monthly_label (str): Label text for monthly billing option.
            Displayed on the toggle button.
            Examples: "Monthly", "Pay Monthly", "Billed Monthly"
            Default: "Monthly"
        yearly_label (str): Label text for yearly billing option.
            Displayed on the toggle button.
            Examples: "Yearly", "Annually", "Annual", "Pay Yearly"
            Default: "Yearly"
        yearly_discount (str | None): Discount message for annual billing.
            Encourages users to choose annual billing.
            Examples: "Save 20%", "2 months free", "Best value", "Save $100/year"

    Example:
        Basic toggle configuration::

            >>> toggle = BillingToggleModel(
            ...     monthly_label="Monthly",
            ...     yearly_label="Annually"
            ... )

        Toggle with discount message::

            >>> toggle = BillingToggleModel(
            ...     monthly_label="Pay Monthly",
            ...     yearly_label="Pay Annually",
            ...     yearly_discount="Save 20%"
            ... )

        Toggle with strong discount incentive::

            >>> toggle = BillingToggleModel(
            ...     monthly_label="Monthly",
            ...     yearly_label="Yearly",
            ...     yearly_discount="🎉 Save 2 months!"
            ... )

        Custom labels::

            >>> toggle = BillingToggleModel(
            ...     monthly_label="Billed Monthly",
            ...     yearly_label="Billed Annually",
            ...     yearly_discount="Best Value - Save $100"
            ... )

    Note:
        The discount message typically appears next to or below the yearly
        option as a badge or small text to incentivize annual billing.
    """

    monthly_label: str = "Monthly"
    yearly_label: str = "Yearly"
    yearly_discount: str | None = None


class PricingTableSectionContentModel(BaseSectionContent):
    """Comprehensive pricing table with feature comparison and billing toggle.

    Displays a detailed pricing comparison table with multiple tiers, feature-by-feature
    comparisons, and optional monthly/yearly billing toggle. Perfect for SaaS products,
    subscription services, and any offering with multiple pricing tiers.

    This is the more detailed pricing presentation compared to PricingSectionContentModel,
    offering:
        - Detailed feature comparisons
        - Billing period toggle (monthly/yearly)
        - Feature inclusion/exclusion indicators
        - Tooltips for feature details
        - Featured tier highlighting
        - Custom badges

    Visual Layout:
        - Responsive grid (1-3 columns depending on viewport)
        - Featured tier stands out (colored border, shadow, scale)
        - Billing toggle at top center
        - Feature rows aligned across all tiers
        - Clear call-to-action buttons

    Schema.org Mapping:
        Maps to ItemList of Offer with:
            - @type: "ItemList"
            - itemListElement → array of Offer objects
            - Each offer includes price, priceCurrency, description

    Component Features:
        - Smooth price transitions when toggling billing period
        - Sticky headers on scroll (mobile)
        - Hover effects on tier cards
        - Accessibility with keyboard navigation
        - Mobile-optimized (stacks vertically or horizontal scroll)

    Attributes:
        title (str | None): Section title.
            Describes the pricing section.
            Examples: "Choose Your Plan", "Pricing Plans", "Find Your Perfect Fit"
        subtitle (str | None): Section subtitle or description.
            Additional context about pricing.
            Examples: "Flexible pricing for every need", "Start free, scale as you grow"
        billing_toggle (BillingToggleModel | None): Toggle configuration.
            Customize toggle labels and discount messaging.
            If None, uses default labels ("Monthly" / "Yearly").
        show_billing_toggle (bool): Whether to display billing toggle.
            If True, shows monthly/yearly toggle (requires both prices in tiers).
            If False, shows only one price (typically monthly).
            Default: True
        tiers (list[PricingTierModel]): List of pricing tiers/plans.
            Order determines display sequence (typically cheapest to most expensive).
            Default: []

    Example:
        Basic pricing table::

            >>> pricing = PricingTableSectionContentModel(
            ...     title="Choose Your Plan",
            ...     tiers=[
            ...         PricingTierModel(
            ...             name="Starter",
            ...             slug="starter",
            ...             price_monthly=19.99,
            ...             features=[
            ...                 PricingFeatureModel(text="10 projects", included=True)
            ...             ]
            ...         )
            ...     ]
            ... )

        Complete pricing table with toggle::

            >>> pricing = PricingTableSectionContentModel(
            ...     title="Choose Your Plan",
            ...     subtitle="Flexible pricing for teams of all sizes",
            ...     show_billing_toggle=True,
            ...     billing_toggle=BillingToggleModel(
            ...         monthly_label="Monthly",
            ...         yearly_label="Annually",
            ...         yearly_discount="Save 20%"
            ...     ),
            ...     tiers=[
            ...         PricingTierModel(
            ...             name="Starter",
            ...             slug="starter",
            ...             description="For individuals",
            ...             price_monthly=19.99,
            ...             price_yearly=199.99,
            ...             features=[
            ...                 PricingFeatureModel(text="10 projects", included=True),
            ...                 PricingFeatureModel(text="5GB storage", included=True),
            ...                 PricingFeatureModel(text="Email support", included=True),
            ...                 PricingFeatureModel(text="Priority support", included=False)
            ...             ],
            ...             cta_text="Get Started",
            ...             cta_url="/signup?plan=starter"
            ...         ),
            ...         PricingTierModel(
            ...             name="Professional",
            ...             slug="pro",
            ...             description="For growing businesses",
            ...             price_monthly=49.99,
            ...             price_yearly=499.99,
            ...             features=[
            ...                 PricingFeatureModel(text="Unlimited projects", included=True),
            ...                 PricingFeatureModel(text="50GB storage", included=True),
            ...                 PricingFeatureModel(text="Email support", included=True),
            ...                 PricingFeatureModel(text="Priority support", included=True)
            ...             ],
            ...             cta_text="Start Free Trial",
            ...             cta_url="/signup?plan=pro",
            ...             is_featured=True,
            ...             badge="Most Popular"
            ...         ),
            ...         PricingTierModel(
            ...             name="Enterprise",
            ...             slug="enterprise",
            ...             description="For large organizations",
            ...             price_display="Contact us",
            ...             features=[
            ...                 PricingFeatureModel(text="Unlimited everything", included=True),
            ...                 PricingFeatureModel(text="Custom storage", included=True),
            ...                 PricingFeatureModel(text="24/7 phone support", included=True),
            ...                 PricingFeatureModel(text="Dedicated account manager", included=True)
            ...             ],
            ...             cta_text="Contact Sales",
            ...             cta_url="/contact"
            ...         )
            ...     ]
            ... )

        Simple monthly-only pricing::

            >>> pricing = PricingTableSectionContentModel(
            ...     title="Membership Plans",
            ...     show_billing_toggle=False,
            ...     tiers=[
            ...         PricingTierModel(
            ...             name="Basic",
            ...             slug="basic",
            ...             price_monthly=9.99,
            ...             features=[
            ...                 PricingFeatureModel(text="Access to basic content", included=True)
            ...             ]
            ...         )
            ...     ]
            ... )

    Best Practices:
        - Show 2-4 tiers (too many is overwhelming)
        - Mark most popular tier as featured
        - Use consistent feature order across all tiers
        - Offer annual discount (typically 10-20%)
        - Keep feature lists concise (8-12 items)
        - Use tooltips for complex features

    Conversion Optimization:
        - Featured tier draws attention
        - Clear CTA buttons with action-oriented text
        - Discount messaging encourages annual billing
        - Social proof (badges like "Most Popular")

    See Also:
        - templates_astro/src/components/sections/PricingTable.astro
        - PricingTierModel (individual tier configuration)
        - PricingFeatureModel (feature comparison items)
    """

    title: str | None = None
    subtitle: str | None = None
    billing_toggle: BillingToggleModel | None = None
    show_billing_toggle: bool = True
    tiers: list[PricingTierModel] = Field(default_factory=list)


# =============================================================================
# SIMPLE PRICING MODELS (Basic pricing cards)
# =============================================================================


class SimplePlanCtaModel(StrictModel):
    """Call-to-action button for simple pricing plans.

    Represents a clickable button on a pricing card, directing users to
    signup, purchase, or contact pages. Used in SimplePlanModel for
    basic pricing presentations.

    Attributes:
        text (str): Button text (required).
            Action-oriented text for the button.
            Examples: "Get Started", "Sign Up", "Buy Now", "Contact Sales", "Try Free"
        url (str): Button target URL (required).
            Where the button should navigate.
            Examples: "/signup", "/signup?plan=pro", "/contact", "/checkout"

    Example:
        Basic CTA::

            >>> cta = SimplePlanCtaModel(
            ...     text="Get Started",
            ...     url="/signup"
            ... )

        Plan-specific signup::

            >>> cta = SimplePlanCtaModel(
            ...     text="Start Free Trial",
            ...     url="/signup?plan=pro"
            ... )

        Contact sales CTA::

            >>> cta = SimplePlanCtaModel(
            ...     text="Contact Sales",
            ...     url="/contact"
            ... )

        Direct purchase::

            >>> cta = SimplePlanCtaModel(
            ...     text="Buy Now",
            ...     url="/checkout?plan=starter"
            ... )

    Note:
        Keep button text concise (2-3 words) for optimal conversion.
    """

    text: str
    url: str


class SimplePlanModel(StrictModel):
    """Simplified pricing plan for basic pricing card displays.

    A streamlined alternative to PricingTierModel for straightforward pricing
    presentations without detailed feature comparisons. Perfect for simple
    service packages, basic subscriptions, or when you need clean pricing
    cards without the complexity of comparison tables.

    Differences from PricingTierModel:
        - Display price as string (includes currency symbol)
        - Simple string list for features (no included/excluded states)
        - No billing toggle support
        - No detailed feature comparisons
        - Lighter weight and easier to configure

    Use When:
        - You have 2-3 simple pricing options
        - Features don't need detailed comparison
        - You want clean, minimal pricing cards
        - No billing period toggle needed
        - Emphasis on simplicity over detail

    Attributes:
        name (str): Plan name (required).
            Clear, descriptive plan name.
            Examples: "Basic", "Professional", "Enterprise", "Starter"
        description (str | None): Plan description or tagline.
            Brief explanation of the plan's target audience.
            Examples: "For individuals", "For growing teams", "For large organizations"
        price (str): Display price with currency symbol (required).
            Pre-formatted price string including currency.
            Examples: "$9", "$49", "€99", "Free", "Custom", "Contact us"
        period (str | None): Billing period or frequency.
            Displayed after the price.
            Examples: "/month", "/mo", "/year", "/annually", "per user"
        features (list[str]): Simple list of feature descriptions.
            Bullet points of what's included. No included/excluded logic.
            Examples: ["5 projects", "1GB storage", "Email support"]
            Default: []
        cta (SimplePlanCtaModel | None): Call-to-action button.
            Button for signup or purchase.
        is_featured (bool): Whether to visually highlight this plan.
            Featured plans get visual emphasis (border, shadow, scale).
            Default: False

    Example:
        Basic pricing plan::

            >>> plan = SimplePlanModel(
            ...     name="Basic",
            ...     price="$9",
            ...     period="/month",
            ...     features=["5 projects", "1GB storage"]
            ... )

        Complete pricing plan::

            >>> plan = SimplePlanModel(
            ...     name="Professional",
            ...     description="For growing businesses",
            ...     price="$49",
            ...     period="/month",
            ...     features=[
            ...         "Unlimited projects",
            ...         "50GB storage",
            ...         "Priority support",
            ...         "Advanced analytics"
            ...     ],
            ...     cta=SimplePlanCtaModel(
            ...         text="Start Free Trial",
            ...         url="/signup?plan=pro"
            ...     ),
            ...     is_featured=True
            ... )

        Free plan::

            >>> plan = SimplePlanModel(
            ...     name="Free",
            ...     description="For individuals getting started",
            ...     price="$0",
            ...     period="/forever",
            ...     features=[
            ...         "3 projects",
            ...         "500MB storage",
            ...         "Community support"
            ...     ],
            ...     cta=SimplePlanCtaModel(
            ...         text="Get Started Free",
            ...         url="/signup?plan=free"
            ...     )
            ... )

        Enterprise plan::

            >>> plan = SimplePlanModel(
            ...     name="Enterprise",
            ...     description="For large organizations",
            ...     price="Custom",
            ...     features=[
            ...         "Unlimited everything",
            ...         "Dedicated account manager",
            ...         "Custom SLA",
            ...         "24/7 phone support"
            ...     ],
            ...     cta=SimplePlanCtaModel(
            ...         text="Contact Sales",
            ...         url="/contact"
            ...     )
            ... )

        Service package::

            >>> plan = SimplePlanModel(
            ...     name="Website Package",
            ...     description="Complete website solution",
            ...     price="$2,500",
            ...     period="one-time",
            ...     features=[
            ...         "5-page website",
            ...         "Mobile responsive",
            ...         "SEO optimization",
            ...         "1 year hosting included"
            ...     ],
            ...     cta=SimplePlanCtaModel(
            ...         text="Get Started",
            ...         url="/contact?service=website"
            ...     )
            ... )

    Note:
        For detailed feature comparisons, billing toggles, or complex pricing
        tables, use PricingTableSectionContentModel with PricingTierModel instead.
    """

    name: str
    description: str | None = None
    price: str
    period: str | None = None
    features: list[str] = Field(default_factory=list)
    cta: SimplePlanCtaModel | None = None
    is_featured: bool = False


class PricingSectionContentModel(BaseSectionContent):
    """Simple pricing cards section for straightforward pricing displays.

    Displays clean, minimal pricing cards without detailed feature comparisons
    or billing toggles. Perfect for simple service packages, basic subscriptions,
    or when you want to present pricing without overwhelming detail.

    This is the simpler alternative to PricingTableSectionContentModel, optimized
    for clarity and ease of decision-making when:
        - You have 2-3 straightforward pricing options
        - Features don't require detailed comparison
        - No billing period toggle needed
        - Emphasis is on simplicity and quick decision-making

    Visual Layout:
        - Clean card-based design
        - Responsive grid (1-3 columns)
        - Optional featured plan highlighting
        - Clear pricing and features
        - Prominent call-to-action buttons

    Schema.org Mapping:
        Maps to ItemList of Offer with:
            - @type: "ItemList"
            - itemListElement → array of Offer objects
            - Each offer includes name, price, description

    Component Features:
        - Responsive design (stacks on mobile)
        - Hover effects on cards
        - Featured plan emphasis
        - Clear visual hierarchy
        - Mobile-optimized buttons

    Attributes:
        title (str | None): Section title.
            Describes the pricing section.
            Examples: "Simple Pricing", "Membership Plans", "Choose Your Package"
        subtitle (str | None): Section subtitle or description.
            Additional context about pricing.
            Examples: "No hidden fees", "Transparent pricing", "Cancel anytime"
        plans (list[SimplePlanModel]): List of pricing plans.
            Order determines display sequence (typically cheap to expensive).
            Default: []

    Example:
        Basic pricing cards::

            >>> pricing = PricingSectionContentModel(
            ...     title="Simple Pricing",
            ...     plans=[
            ...         SimplePlanModel(
            ...             name="Starter",
            ...             price="$9",
            ...             period="/month",
            ...             features=["5 projects", "1GB storage"]
            ...         )
            ...     ]
            ... )

        Complete pricing section::

            >>> pricing = PricingSectionContentModel(
            ...     title="Membership Plans",
            ...     subtitle="Choose the plan that fits your needs",
            ...     plans=[
            ...         SimplePlanModel(
            ...             name="Basic",
            ...             description="For individuals",
            ...             price="$9",
            ...             period="/month",
            ...             features=[
            ...                 "5 projects",
            ...                 "1GB storage",
            ...                 "Email support"
            ...             ],
            ...             cta=SimplePlanCtaModel(
            ...                 text="Get Started",
            ...                 url="/signup?plan=basic"
            ...             )
            ...         ),
            ...         SimplePlanModel(
            ...             name="Professional",
            ...             description="For growing businesses",
            ...             price="$29",
            ...             period="/month",
            ...             features=[
            ...                 "Unlimited projects",
            ...                 "10GB storage",
            ...                 "Priority support",
            ...                 "Advanced analytics"
            ...             ],
            ...             cta=SimplePlanCtaModel(
            ...                 text="Start Free Trial",
            ...                 url="/signup?plan=pro"
            ...             ),
            ...             is_featured=True
            ...         ),
            ...         SimplePlanModel(
            ...             name="Enterprise",
            ...             description="For large teams",
            ...             price="Custom",
            ...             features=[
            ...                 "Unlimited everything",
            ...                 "Dedicated support",
            ...                 "Custom integrations",
            ...                 "SLA guarantee"
            ...             ],
            ...             cta=SimplePlanCtaModel(
            ...                 text="Contact Sales",
            ...                 url="/contact"
            ...             )
            ...         )
            ...     ]
            ... )

        Service packages::

            >>> packages = PricingSectionContentModel(
            ...     title="Service Packages",
            ...     subtitle="One-time pricing, no subscriptions",
            ...     plans=[
            ...         SimplePlanModel(
            ...             name="Website Starter",
            ...             price="$1,500",
            ...             period="one-time",
            ...             features=[
            ...                 "3-page website",
            ...                 "Mobile responsive",
            ...                 "Basic SEO"
            ...             ],
            ...             cta=SimplePlanCtaModel(
            ...                 text="Get Started",
            ...                 url="/contact?package=starter"
            ...             )
            ...         ),
            ...         SimplePlanModel(
            ...             name="Website Pro",
            ...             price="$3,500",
            ...             period="one-time",
            ...             features=[
            ...                 "10-page website",
            ...                 "Custom design",
            ...                 "Advanced SEO",
            ...                 "E-commerce ready"
            ...             ],
            ...             cta=SimplePlanCtaModel(
            ...                 text="Get Started",
            ...                 url="/contact?package=pro"
            ...             ),
            ...             is_featured=True
            ...         )
            ...     ]
            ... )

    When to Use:
        - 2-3 simple pricing options
        - No need for detailed feature comparison
        - Service packages or one-time pricing
        - Membership tiers without complex features
        - Quick pricing overview

    When to Use PricingTable Instead:
        - 3+ plans with many features
        - Need monthly/yearly billing toggle
        - Detailed feature-by-feature comparison
        - Complex SaaS pricing
        - Feature inclusion/exclusion indicators

    Best Practices:
        - Keep feature lists short (4-6 items)
        - Use clear, action-oriented CTA text
        - Highlight most popular plan
        - Keep pricing simple and transparent
        - Order from cheapest to most expensive

    See Also:
        - templates_astro/src/components/sections/Pricing.astro
        - PricingTableSectionContentModel (for detailed comparisons)
        - SimplePlanModel (individual plan configuration)
    """

    title: str | None = None
    subtitle: str | None = None
    plans: list[SimplePlanModel] = Field(default_factory=list)
