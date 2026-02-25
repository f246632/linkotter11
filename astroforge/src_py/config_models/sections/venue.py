"""Venue & Industry-Specific Section Models.

This module defines section content models for venue-based and industry-specific
businesses including restaurants, fitness studios, service locations, and other
physical establishments.

These specialized sections enable proper Schema.org structured data generation
for LocalBusiness types, enhancing local SEO and enabling rich results in Google
Search (maps, business hours, menus, etc.).

Python 3.14.2 Features:
    - Modern union syntax: str | None instead of Optional[str]
    - Generic syntax: list[T], dict[K,V]
    - Literal types for constrained values
    - Comprehensive Google-style docstrings

Section Models:
    MenuDisplaySectionContentModel: Restaurant/cafe menu with categories and items
    ClassScheduleSectionContentModel: Fitness/yoga class schedule with instructors
    HoursDisplaySectionContentModel: Business operating hours with current status

Schema.org Structured Data:
    - **Menu**: Restaurant menu with hasMenuSection and MenuItem
    - **MenuItem**: Individual dish with offers, nutrition, allergens
    - **Schedule**: Recurring event schedule for classes/programs
    - **Event**: Individual class/session with instructor and location
    - **OpeningHoursSpecification**: Business hours by day/time
    - **LocalBusiness**: Base type for venue information

Industry Applications:
    1. **Restaurants & Cafes**:
       - MenuDisplaySectionContentModel for food/drink menus
       - HoursDisplaySectionContentModel for opening hours
       - Enables Google menu rich results and "Open Now" indicators

    2. **Fitness Studios & Gyms**:
       - ClassScheduleSectionContentModel for class schedules
       - HoursDisplaySectionContentModel for facility hours
       - Enables class booking integrations

    3. **Service Businesses**:
       - HoursDisplaySectionContentModel for service hours
       - Supports "Open Now" status and holiday hours

    4. **Spas & Salons**:
       - ClassScheduleSectionContentModel for appointment slots
       - HoursDisplaySectionContentModel for business hours

Local SEO Benefits:
    - Rich results in Google Search (menu items, hours, classes)
    - Google Maps integration (hours, menu, class schedule)
    - "Open Now" / "Closed" status in search results
    - Menu items appear in Google Search with prices
    - Class schedules appear in event listings
    - Enhanced local business profile

Example:
    Restaurant configuration with menu and hours::

        # config/restaurant/pages/home.yaml
        sections:
          # Menu section with categories
          - type: menu_display
            id: restaurant-menu
            content:
              title: "Our Menu"
              subtitle: "Fresh, locally-sourced ingredients"
              currency: "USD"
              pdf_url: "/menu.pdf"
              categories:
                - name: "Appetizers"
                  description: "Start your meal right"
                  items:
                    - name: "Bruschetta"
                      description: "Grilled bread with tomatoes and basil"
                      price: 8.99
                      dietary: ["vegetarian"]
                    - name: "Calamari"
                      description: "Lightly fried squid"
                      price: 12.99

                - name: "Main Courses"
                  items:
                    - name: "Margherita Pizza"
                      description: "Classic tomato and mozzarella"
                      price: 14.99
                      dietary: ["vegetarian"]
                      image_src: "/images/pizza.jpg"
                      is_featured: true

          # Business hours section
          - type: hours_display
            id: business-hours
            content:
              title: "Hours of Operation"
              show_current_status: true
              hours:
                - days: "Monday - Friday"
                  hours: "11:00 AM - 10:00 PM"
                - days: "Saturday - Sunday"
                  hours: "10:00 AM - 11:00 PM"
              note: "Holiday hours may vary. Please call ahead."

Example:
    Fitness studio with class schedule::

        # config/yoga-studio/pages/schedule.yaml
        sections:
          - type: class_schedule
            id: class-schedule
            content:
              title: "Weekly Class Schedule"
              subtitle: "Find your perfect class"
              classes:
                - name: "Morning Vinyasa"
                  slug: "morning-vinyasa"
                  description: "Energizing flow to start your day"
                  instructor:
                    name: "Sarah Johnson"
                    slug: "sarah-johnson"
                    image: "/images/instructors/sarah.jpg"
                  day_of_week: 1  # Monday
                  start_time: "07:00"
                  duration_minutes: 60
                  location: "Studio A"
                  level: "All Levels"
                  capacity: 20
                  spots_available: 5
                  booking_url: "/book/morning-vinyasa"

                - name: "Power Yoga"
                  slug: "power-yoga"
                  instructor:
                    name: "Mike Chen"
                    slug: "mike-chen"
                  day_of_week: 3  # Wednesday
                  start_time: "18:00"
                  duration_minutes: 90
                  level: "Intermediate"

Integration with LocalBusiness:
    These sections work together with site_config.yaml's organization data
    to provide complete LocalBusiness structured data:

    - Menu → Appears in Google Search menu rich results
    - Hours → "Open Now" status in search and maps
    - Schedule → Event listings and booking integrations

See Also:
    - src_py/config_models/sections/base.py for BaseSectionContent
    - src_py/config_models/site_config.py for organization/LocalBusiness data
    - Google LocalBusiness docs: https://developers.google.com/search/docs/appearance/structured-data/local-business
"""

from typing import Literal

from pydantic import BaseModel, Field

from .base import BaseSectionContent

# =============================================================================
# MENU DISPLAY MODELS (Restaurant)
# =============================================================================


class MenuItemModel(BaseModel):
    """Individual menu item for restaurant menus.

    Represents a single dish, beverage, or menu offering with pricing,
    description, and dietary information. Maps to Schema.org MenuItem
    type for rich menu results in Google Search.

    Attributes:
        name (str): Menu item name. Should be clear and appetizing.
            Examples: "Margherita Pizza", "Grilled Salmon", "Caesar Salad"

        description (str | None): Detailed description of the item including
            ingredients, preparation method, or notable features. Used for
            customer decision-making and SEO.
            Example: "Wild-caught salmon grilled to perfection with lemon butter"

        price (float): Item price as decimal number. Currency determined by
            MenuDisplaySectionContentModel.currency field. Required.
            Examples: 12.99, 8.50, 24.00

        image_src (str | None): Path to item image. High-quality food photos
            increase ordering likelihood. Recommended for featured items.
            Example: "/images/menu/pizza-margherita.jpg"

        image_alt (str | None): Alt text for item image. Required when
            image_src is provided. Should describe the dish appearance.
            Example: "Margherita pizza with fresh basil and mozzarella"

        dietary (list[Literal[...]]): Dietary restriction and preference tags.
            Helps customers quickly filter suitable options. Supported values:
            - "vegetarian": No meat or fish
            - "vegan": No animal products
            - "gluten-free": No gluten ingredients
            - "spicy": Contains spicy ingredients
            - "halal": Prepared per Islamic law
            - "kosher": Prepared per Jewish law

        is_featured (bool): Whether to highlight as featured/popular item.
            Featured items typically appear with special styling or badges.
            Use for bestsellers or chef recommendations. Default: False.

    Example:
        Restaurant menu items::

            items:
              - name: "Margherita Pizza"
                description: "Classic Neapolitan pizza with San Marzano tomatoes, fresh mozzarella, and basil"
                price: 14.99
                image_src: "/images/menu/margherita.jpg"
                image_alt: "Margherita pizza with fresh basil"
                dietary: ["vegetarian"]
                is_featured: true

              - name: "Vegan Buddha Bowl"
                description: "Quinoa, roasted vegetables, chickpeas, tahini dressing"
                price: 12.99
                dietary: ["vegan", "gluten-free"]

              - name: "Spicy Chicken Wings"
                description: "Buffalo-style wings with blue cheese dip"
                price: 10.99
                dietary: ["spicy", "gluten-free"]

    Schema.org Mapping:
        Each item generates MenuItem structured data:
        - name → name
        - description → description
        - price → offers.price
        - dietary → suitableForDiet (RestrictedDiet type)
        - image_src → image

    See Also:
        - MenuCategoryModel for organizing items into categories
        - MenuDisplaySectionContentModel for complete menu section
    """

    name: str
    description: str | None = None
    price: float
    image_src: str | None = None
    image_alt: str | None = None
    dietary: list[Literal["vegetarian", "vegan", "gluten-free", "spicy", "halal", "kosher"]] = (
        Field(default_factory=list)
    )
    is_featured: bool = False


class MenuCategoryModel(BaseModel):
    """Menu category grouping related items.

    Organizes menu items into logical sections like Appetizers, Main Courses,
    Desserts, etc. Each category becomes a hasMenuSection in Schema.org Menu
    structured data.

    Attributes:
        name (str): Category name displayed as section heading. Should be
            clear and standard. Examples: "Appetizers", "Main Courses",
            "Desserts", "Beverages", "Specials"

        description (str | None): Optional category description providing
            context or highlighting features. Examples: "Start your meal right",
            "Handcrafted daily specials", "Locally-sourced ingredients"

        items (list[MenuItemModel]): List of menu items in this category.
            Order determines display order. Typically 3-10 items per category
            for optimal menu readability.

    Example:
        Menu categories with items::

            categories:
              - name: "Appetizers"
                description: "Perfect starters to share"
                items:
                  - name: "Bruschetta"
                    description: "Grilled bread with fresh tomatoes"
                    price: 8.99
                  - name: "Calamari"
                    description: "Lightly fried squid"
                    price: 12.99

              - name: "Main Courses"
                description: "Chef's signature dishes"
                items:
                  - name: "Grilled Salmon"
                    price: 24.99
                  - name: "Ribeye Steak"
                    price: 32.99

              - name: "Desserts"
                items:
                  - name: "Tiramisu"
                    price: 7.99
                  - name: "Chocolate Lava Cake"
                    price: 8.99

    Best Practices:
        1. Use standard category names customers expect
        2. Order categories logically (Appetizers → Mains → Desserts)
        3. Keep 3-8 items per category for readability
        4. Use descriptions to highlight unique aspects
        5. Feature seasonal items in "Specials" category

    See Also:
        - MenuItemModel for individual menu items
        - MenuDisplaySectionContentModel for complete menu section
    """

    name: str
    description: str | None = None
    items: list[MenuItemModel] = Field(default_factory=list)


class MenuDisplaySectionContentModel(BaseSectionContent):
    """Restaurant menu display section with categories and items.

    Displays a complete restaurant menu organized into categories with items,
    prices, descriptions, and dietary information. Generates Schema.org Menu
    structured data enabling Google to display menu items in search results
    and Google Maps.

    Critical for restaurant SEO and local discovery. Menu structured data
    can appear as rich results showing dishes and prices directly in search.

    Schema.org Mapping:
        - Menu: Root menu object
        - hasMenuSection: Each category becomes a MenuSection
        - hasMenuItem: Items within sections
        - Offer: Price and currency for each item

    Attributes:
        title (str | None): Section heading displayed above menu.
            Examples: "Our Menu", "Food & Drinks", "What We Serve"

        subtitle (str | None): Section subheading providing context.
            Examples: "Fresh, locally-sourced ingredients",
            "Handcrafted with love", "Farm to table dining"

        currency (str): ISO 4217 currency code for all prices in menu.
            Must be 3-letter uppercase code. Examples: "USD", "EUR", "GBP",
            "CAD", "AUD". Default: "EUR"

        pdf_url (str | None): URL to downloadable PDF version of menu.
            Useful for printing or offline viewing. Should be relative path
            to PDF file. Example: "/downloads/menu.pdf"

        categories (list[MenuCategoryModel]): List of menu categories with
            their items. Each category organizes related dishes. Typically
            3-6 categories for optimal menu organization.

    Example:
        Complete restaurant menu::

            # config/restaurant/pages/menu.yaml
            sections:
              - type: menu_display
                id: full-menu
                content:
                  title: "Our Menu"
                  subtitle: "Fresh ingredients, bold flavors"
                  currency: "USD"
                  pdf_url: "/downloads/menu-2026.pdf"
                  categories:
                    - name: "Appetizers"
                      description: "Perfect for sharing"
                      items:
                        - name: "Bruschetta"
                          description: "Grilled bread with tomatoes and basil"
                          price: 8.99
                          dietary: ["vegetarian"]
                        - name: "Calamari Fritti"
                          description: "Lightly fried squid with aioli"
                          price: 12.99

                    - name: "Main Courses"
                      description: "Chef's signature dishes"
                      items:
                        - name: "Margherita Pizza"
                          description: "Classic Neapolitan style"
                          price: 14.99
                          image_src: "/images/menu/pizza.jpg"
                          dietary: ["vegetarian"]
                          is_featured: true
                        - name: "Grilled Salmon"
                          description: "Wild-caught with lemon butter"
                          price: 24.99
                          dietary: ["gluten-free"]
                        - name: "Ribeye Steak"
                          description: "12oz aged beef with sides"
                          price: 32.99

                    - name: "Desserts"
                      items:
                        - name: "Tiramisu"
                          description: "Classic Italian dessert"
                          price: 7.99
                        - name: "Vegan Chocolate Cake"
                          description: "Rich and moist"
                          price: 8.99
                          dietary: ["vegan"]

                    - name: "Beverages"
                      items:
                        - name: "Espresso"
                          price: 3.50
                        - name: "Fresh Orange Juice"
                          price: 4.99

    Example:
        Minimal cafe menu::

            content:
              title: "Cafe Menu"
              currency: "EUR"
              categories:
                - name: "Coffee"
                  items:
                    - name: "Cappuccino"
                      price: 3.50
                    - name: "Latte"
                      price: 4.00
                - name: "Pastries"
                  items:
                    - name: "Croissant"
                      price: 2.50
                      dietary: ["vegetarian"]

    SEO Benefits:
        - Menu items appear in Google Search results
        - "Menu" button in Google Maps listing
        - Rich results with prices and dietary info
        - Improved local search rankings
        - Direct customer access to menu without visiting site

    Best Practices:
        1. Keep prices current (update quarterly)
        2. Include dietary tags for common restrictions
        3. Use high-quality images for featured items
        4. Provide PDF for full menu download
        5. Order categories logically (Appetizers → Mains → Desserts)
        6. Keep item descriptions concise but appetizing
        7. Highlight specials with is_featured flag

    Variants:
        - **default**: Standard menu layout with categories
        - **compact**: Condensed layout for quick reference
        - **gallery**: Image-heavy layout with large photos
        - **minimal**: Text-only minimal design

    Accessibility:
        - Semantic heading hierarchy (h2 for title, h3 for categories)
        - Descriptive image alt text for menu items
        - Clear price formatting with currency symbol
        - Dietary tags visible without hover

    See Also:
        - MenuCategoryModel for category structure
        - MenuItemModel for individual item details
        - HoursDisplaySectionContentModel for restaurant hours
        - Google Menu docs: https://developers.google.com/search/docs/appearance/structured-data/menu
    """

    title: str | None = None
    subtitle: str | None = None
    currency: str = "EUR"
    pdf_url: str | None = None
    categories: list[MenuCategoryModel] = Field(default_factory=list)


# =============================================================================
# CLASS SCHEDULE MODELS (Fitness/Yoga)
# =============================================================================


class ClassInstructorModel(BaseModel):
    """
    Class instructor info.

    Attributes:
        name: Instructor name (required)
        slug: URL-safe identifier (required)
        image: Instructor photo path
    """

    name: str
    slug: str
    image: str | None = None


class ScheduledClassModel(BaseModel):
    """
    Individual scheduled class.

    Represents a recurring fitness/yoga class.

    Attributes:
        name: Class name (required)
        slug: URL-safe identifier (required)
        description: Class description
        instructor: Instructor information
        day_of_week: Day of week (0=Sunday, 6=Saturday) (required)
        start_time: Start time in "HH:MM" format (required)
        duration_minutes: Class duration in minutes
        location: Room/location name
        level: Skill level (Beginner, Intermediate, Advanced, All Levels)
        capacity: Maximum class capacity
        spots_available: Current available spots
        booking_url: URL to book this class
    """

    name: str
    slug: str
    description: str | None = None
    instructor: ClassInstructorModel | None = None
    day_of_week: int = Field(..., ge=0, le=6)
    start_time: str
    duration_minutes: int = 60
    location: str | None = None
    level: str | None = None
    capacity: int | None = None
    spots_available: int | None = None
    booking_url: str | None = None


class ClassScheduleSectionContentModel(BaseSectionContent):
    """
    Class schedule section for fitness/yoga studios.

    Schema.org mapping: Schedule with Event array

    Attributes:
        title: Section title
        subtitle: Section subtitle
        classes: List of scheduled classes
        day_labels: Labels for days of the week
    """

    title: str | None = None
    subtitle: str | None = None
    classes: list[ScheduledClassModel] = Field(default_factory=list)
    day_labels: list[str] = Field(
        default=["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    )


# =============================================================================
# HOURS DISPLAY MODELS
# =============================================================================


class BusinessHoursModel(BaseModel):
    """
    Business hours for a specific day or range.

    Attributes:
        days: Day or day range (e.g., "Monday - Friday" or "Saturday") (required)
        hours: Hours string (e.g., "9:00 - 17:00" or "Closed") (required)
        is_closed: Whether closed on these days
    """

    days: str
    hours: str
    is_closed: bool = False


class HoursDisplaySectionContentModel(BaseSectionContent):
    """
    Business hours display section.

    Schema.org mapping: OpeningHoursSpecification

    Attributes:
        title: Section title
        subtitle: Section subtitle
        hours: List of hours by day/day range
        note: Additional note (e.g., "Holiday hours may vary")
        show_current_status: Show "Open Now" / "Closed" status
    """

    title: str | None = None
    subtitle: str | None = None
    hours: list[BusinessHoursModel] = Field(default_factory=list)
    note: str | None = None
    show_current_status: bool = True
