"""Stats Counter Section Models.

This module provides Pydantic models for displaying key performance indicators,
metrics, and statistics in visually engaging counter displays. Stats sections
are powerful engagement tools that build credibility through quantifiable achievements.

The stats counter sections support:
    - Multiple layout variants (inline, grid, cards, compact)
    - Animated count-up effects for dynamic presentation
    - Icon integration for visual context
    - Flexible formatting with prefixes/suffixes ($, +, %, K, M)
    - Responsive column configurations (2-6 columns)

Use Cases:
    - Showcase business metrics (customers served, projects completed)
    - Display social proof numbers (reviews, ratings, users)
    - Present company milestones (years in business, team size)
    - Highlight performance metrics (uptime %, response time)

Python Features:
    - Modern type hints: str | None, list[T], dict[K,V] (Python 3.12+)
    - Comprehensive docstrings with YAML examples
    - Pydantic Field validation with constraints
    - F-string formatting in error messages

Example YAML Configuration:
    ```yaml
    - type: stats_counter
      variant: grid
      title: "Our Impact By The Numbers"
      subtitle: "Trusted by thousands worldwide"
      columns: 4
      animate: true
      stats:
        - value: 10000
          label: "Projects Delivered"
          suffix: "+"
          icon: "briefcase"
        - value: 98
          label: "Client Satisfaction"
          suffix: "%"
          icon: "star"
        - value: 15
          label: "Years Experience"
          suffix: "+"
          icon: "calendar"
        - value: 50
          label: "Team Members"
          suffix: "+"
          icon: "users"
    ```

SEO Benefits:
    While stats sections don't generate Schema.org markup directly, they:
        - Build user trust through quantifiable social proof
        - Increase time-on-page with engaging animations
        - Support conversion optimization through credibility signals
        - Complement other structured data (Organization, LocalBusiness)

Astro Component:
    Rendered by: templates_astro/src/components/sections/StatsCounter.astro
    Supports: Intersection Observer for scroll-triggered animations
    Accessible: Proper semantic markup with aria-labels

Sections Included:
    StatItemModel: Individual statistic with value, label, and formatting
    StatsCounterSectionContentModel: Container section with layout options

See Also:
    - engagement.social: Newsletter and lead generation sections
    - engagement.enterprise: Trust badges and industry grids
    - sections.core.testimonials: User testimonials for qualitative proof
"""

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# STATS COUNTER MODELS
# =============================================================================


class StatItemModel(BaseModel):
    """Individual statistic/metric item for display in stats counters.

    Represents a single KPI or achievement metric with flexible formatting options.
    Supports numeric values with customizable prefixes, suffixes, and optional icons.

    The stat item can display:
        - Whole numbers (users, projects, years)
        - Decimals (ratings, percentages)
        - Pre-formatted strings (for special cases like "24/7")

    Args:
        value: The statistic value to display. Can be:
            - int: Whole number (e.g., 10000 for "10000 Projects")
            - float: Decimal number (e.g., 4.9 for "4.9 Rating")
            - str: Pre-formatted text (e.g., "99.9%" or "24/7")
        label: Human-readable label for the metric (e.g., "Happy Clients", "Uptime")
        prefix: Optional prefix before value (e.g., "$" for "$5000")
        suffix: Optional suffix after value (e.g., "+" for "1000+", "%" for "98%",
            "K" for "10K", "M" for "5M")
        icon: Optional icon identifier for visual context (e.g., "users", "star",
            "briefcase", "clock"). Icons enhance metric understanding.
        description: Optional detailed explanation of the metric. Shown as tooltip
            or subtext depending on section variant.

    Example:
        Basic numeric stat with suffix::

            ```yaml
            - value: 150
              label: "Happy Clients"
              suffix: "+"
            ```

        Monetary stat with prefix::

            ```yaml
            - value: 2.5
              label: "Revenue Generated"
              prefix: "$"
              suffix: "M"
              icon: "dollar-sign"
            ```

        Percentage with icon and description::

            ```yaml
            - value: 99.9
              label: "Uptime"
              suffix: "%"
              icon: "clock"
              description: "Average uptime over the past 12 months"
            ```

        Pre-formatted string::

            ```yaml
            - value: "24/7"
              label: "Support Availability"
              icon: "headset"
            ```

    Notes:
        - For animated count-up, numeric values work best
        - String values display statically without animation
        - Keep labels concise (1-3 words) for better visual hierarchy
        - Use icons consistently across all stats in a section
    """

    value: int | float | str
    label: str
    prefix: str | None = None
    suffix: str | None = None
    icon: str | None = Field(default=None, description="Icon identifier for this stat")
    description: str | None = Field(default=None, description="Optional longer description text")


class StatsCounterSectionContentModel(BaseSectionContent):
    """Stats counter section for displaying key performance metrics.

    Container section that displays multiple statistics in various layout configurations.
    Supports animated count-up effects and responsive column layouts for maximum
    visual impact and credibility building.

    This section is ideal for:
        - Homepage hero sections showcasing achievements
        - About pages demonstrating company scale
        - Landing pages building trust through numbers
        - Service pages highlighting experience metrics

    Layout Variants (via `variant` field from BaseSectionContent):
        inline: Horizontal row of stats, no borders (default)
            - Best for: 2-4 stats in a compact header/footer area
            - Responsive: Stacks on mobile

        grid: Card grid with borders and spacing
            - Best for: 4-8 stats with equal importance
            - Responsive: 2 columns on tablet, 1 on mobile

        cards: Elevated cards with shadows and icons
            - Best for: 3-6 stats requiring visual emphasis
            - Includes: Background colors, hover effects

        compact: Dense display with minimal spacing
            - Best for: Sidebar or narrow areas
            - Text-only: No icons, smaller font sizes

    Args:
        title: Optional section title (e.g., "Our Impact", "By The Numbers")
        subtitle: Optional explanatory subtitle for context
        stats: List of StatItemModel objects to display (typically 3-6 items)
        columns: Number of columns for grid/cards layouts (2-6). Ignored for
            inline/compact variants. Auto-responsive on smaller screens.
        animate: Whether to enable scroll-triggered count-up animation. When true,
            numbers animate from 0 to final value when section enters viewport.
            Defaults to True.

    Example:
        Inline stats for hero section::

            ```yaml
            type: stats_counter
            variant: inline
            stats:
              - value: 10000
                label: "Projects"
                suffix: "+"
              - value: 98
                label: "Satisfaction"
                suffix: "%"
              - value: 15
                label: "Years"
                suffix: "+"
            ```

        Grid layout with title::

            ```yaml
            type: stats_counter
            variant: grid
            title: "Our Impact By The Numbers"
            subtitle: "Trusted by businesses worldwide"
            columns: 4
            animate: true
            stats:
              - value: 50000
                label: "Active Users"
                suffix: "+"
                icon: "users"
              - value: 4.9
                label: "Average Rating"
                suffix: "/5"
                icon: "star"
              - value: 99.9
                label: "Uptime"
                suffix: "%"
                icon: "server"
              - value: 24
                label: "Support"
                suffix: "/7"
                icon: "headset"
            ```

        Cards variant with descriptions::

            ```yaml
            type: stats_counter
            variant: cards
            title: "Why Choose Us"
            columns: 3
            stats:
              - value: 2500
                label: "Successful Projects"
                suffix: "+"
                icon: "briefcase"
                description: "Delivered on time and on budget"
              - value: 98
                label: "Client Retention"
                suffix: "%"
                icon: "heart"
                description: "Long-term partnerships built on trust"
              - value: 15
                label: "Industry Experience"
                suffix: "+"
                icon: "award"
                description: "Leading innovation since 2009"
            ```

    SEO Considerations:
        - No direct Schema.org markup (stats are presentation elements)
        - However, stats build trust signals that improve user engagement
        - Consider pairing with Organization schema elsewhere on page
        - High numbers increase perceived authority and trustworthiness

    Accessibility:
        - Stats are wrapped in semantic HTML (<figure>, <figcaption>)
        - Animated numbers include aria-live="polite" for screen readers
        - Icons include aria-hidden="true" as they're decorative
        - Sufficient color contrast maintained across all variants

    Animation Behavior:
        When animate=true:
            1. Section observes scroll position via Intersection Observer
            2. When 50% visible, count-up animation triggers
            3. Numbers animate over ~2 seconds with easing
            4. Animation runs once per page load
            5. Reduces motion for users with prefers-reduced-motion

    Astro Component:
        Rendered by: templates_astro/src/components/sections/StatsCounter.astro
        Client-side: Uses View Transitions API for smooth animations
        Progressive: Works without JavaScript (shows final values)

    Notes:
        - Keep stat count between 3-6 for optimal visual balance
        - Use consistent icon style across all stats
        - Ensure suffix/prefix consistency (all "+" or all "%")
        - Test animation performance on mobile devices
        - Consider disabling animations if >8 stats for performance
    """

    title: str | None = None
    subtitle: str | None = None
    stats: list[StatItemModel] = Field(default_factory=list)
    columns: int | None = Field(
        default=None, ge=2, le=6, description="Number of columns in grid (2-6)"
    )
    animate: bool | None = Field(default=True, description="Whether to animate count-up effect")
