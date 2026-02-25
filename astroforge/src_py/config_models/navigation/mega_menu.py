"""Navigation models for multilingual mega menus with per-route overrides.

This module implements the new navigation architecture (ADR-012) that replaces
the single-language site_config.navigation with multilingual, page-level navigation
supporting mega menus, nested dropdowns, and per-route overrides.

Phase D.2.3 - Navigation Architecture Overhaul

Examples:
    Basic navigation:
        >>> nav = NavigationConfig(
        ...     main=[
        ...         NavItem(
        ...             label={"en": "Home", "sl": "Domov"},
        ...             href="/",
        ...             mega_menu_enabled=False
        ...         )
        ...     ]
        ... )

    Mega menu:
        >>> nav = NavigationConfig(
        ...     main=[
        ...         NavItem(
        ...             label={"en": "Services", "sl": "Storitve"},
        ...             href="/services/",
        ...             mega_menu_enabled=True,
        ...             keep_as_link=True,
        ...             mega_menu=NavMegaMenu(
        ...                 groups=[
        ...                     NavMegaMenuGroup(
        ...                         title={"en": "Categories", "sl": "Kategorije"},
        ...                         items=[
        ...                             NavMegaMenuItem(
        ...                                 label={"en": "SEO", "sl": "SEO"},
        ...                                 href="/seo/"
        ...                             )
        ...                         ]
        ...                     )
        ...                 ]
        ...             )
        ...         )
        ...     ]
        ... )
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator


class NavDropdownItem(BaseModel):
    """Single item in a nested dropdown within a mega menu item.

    This represents the deepest level of navigation nesting (level 2).

    Attributes:
        label: Multilingual label (dict mapping lang codes to strings)
        href: URL path (relative or absolute)
        description: Optional multilingual description for tooltips
        icon: Optional icon identifier (e.g., "icon-search", "fa-home")

    Example:
        >>> item = NavDropdownItem(
        ...     label={"en": "On-page SEO", "sl": "On-page SEO"},
        ...     href="/seo/on-page/",
        ...     description={"en": "Optimize your content", "sl": "Optimizirajte vsebino"}
        ... )
    """

    label: dict[str, str] = Field(
        ...,
        description="Multilingual label (lang_code: label)",
        min_length=1,
    )
    href: str = Field(
        ...,
        description="URL path (relative or absolute)",
        min_length=1,
    )
    description: dict[str, str] | None = Field(
        default=None,
        description="Optional multilingual description for tooltips",
    )
    icon: str | None = Field(
        default=None,
        description="Optional icon identifier",
    )

    @field_validator("label", "description")
    @classmethod
    def validate_nonempty_translations(cls, v: dict[str, str] | None) -> dict[str, str] | None:
        """Ensure all translations are non-empty strings."""
        if v is not None:
            for lang, text in v.items():
                if not text or not text.strip():
                    raise ValueError(f"Translation for '{lang}' cannot be empty")
        return v


class NavMegaMenuItem(BaseModel):
    """Item within a mega menu group.

    Can optionally contain a nested dropdown for second-level navigation.

    Attributes:
        label: Multilingual label
        href: URL path
        description: Optional multilingual description
        icon: Optional icon identifier
        dropdown: Optional nested dropdown (max 1 level deep)

    Example:
        >>> item = NavMegaMenuItem(
        ...     label={"en": "SEO Services", "sl": "SEO storitve"},
        ...     href="/seo/",
        ...     dropdown=[
        ...         NavDropdownItem(
        ...             label={"en": "On-page", "sl": "On-page"},
        ...             href="/seo/on-page/"
        ...         ),
        ...         NavDropdownItem(
        ...             label={"en": "Off-page", "sl": "Off-page"},
        ...             href="/seo/off-page/"
        ...         )
        ...     ]
        ... )
    """

    label: dict[str, str] = Field(
        ...,
        description="Multilingual label",
        min_length=1,
    )
    href: str = Field(
        ...,
        description="URL path",
        min_length=1,
    )
    description: dict[str, str] | None = Field(
        default=None,
        description="Optional multilingual description",
    )
    icon: str | None = Field(
        default=None,
        description="Optional icon identifier",
    )
    dropdown: list[NavDropdownItem] | None = Field(
        default=None,
        description="Optional nested dropdown (second level)",
        max_length=20,
    )

    @field_validator("label", "description")
    @classmethod
    def validate_nonempty_translations(cls, v: dict[str, str] | None) -> dict[str, str] | None:
        """Ensure all translations are non-empty strings."""
        if v is not None:
            for lang, text in v.items():
                if not text or not text.strip():
                    raise ValueError(f"Translation for '{lang}' cannot be empty")
        return v


class NavMegaMenuButton(BaseModel):
    """CTA button at the bottom of a mega menu group or global navigation.

    Attributes:
        text: Multilingual button text
        href: URL path for button action
        type: Button style (primary or secondary)
        icon: Optional icon identifier

    Example:
        >>> button = NavMegaMenuButton(
        ...     text={"en": "View All Services", "sl": "Vse storitve"},
        ...     href="/services/",
        ...     type="primary"
        ... )
    """

    text: dict[str, str] = Field(
        ...,
        description="Multilingual button text",
        min_length=1,
    )
    href: str = Field(
        ...,
        description="URL path for button action",
        min_length=1,
    )
    type: str = Field(
        default="primary",
        description="Button style (primary or secondary)",
        pattern="^(primary|secondary)$",
    )
    icon: str | None = Field(
        default=None,
        description="Optional icon identifier",
    )

    @field_validator("text")
    @classmethod
    def validate_nonempty_translations(cls, v: dict[str, str]) -> dict[str, str]:
        """Ensure all translations are non-empty strings."""
        for lang, text in v.items():
            if not text or not text.strip():
                raise ValueError(f"Translation for '{lang}' cannot be empty")
        return v


class NavMegaMenuGroup(BaseModel):
    """Single group (column) within a mega menu.

    A mega menu can contain up to 4 groups displayed side-by-side.

    Attributes:
        title: Multilingual group title
        items: List of navigation items in this group
        button: Optional CTA button at bottom of group

    Example:
        >>> group = NavMegaMenuGroup(
        ...     title={"en": "Our Services", "sl": "Naše storitve"},
        ...     items=[
        ...         NavMegaMenuItem(
        ...             label={"en": "SEO", "sl": "SEO"},
        ...             href="/seo/"
        ...         )
        ...     ],
        ...     button=NavMegaMenuButton(
        ...         text={"en": "All Services", "sl": "Vse storitve"},
        ...         href="/services/",
        ...         type="secondary"
        ...     )
        ... )
    """

    title: dict[str, str] = Field(
        ...,
        description="Multilingual group title",
        min_length=1,
    )
    items: list[NavMegaMenuItem] = Field(
        ...,
        description="List of navigation items in this group",
        min_length=1,
        max_length=20,
    )
    button: NavMegaMenuButton | None = Field(
        default=None,
        description="Optional CTA button at bottom of group",
    )

    @field_validator("title")
    @classmethod
    def validate_nonempty_translations(cls, v: dict[str, str]) -> dict[str, str]:
        """Ensure all translations are non-empty strings."""
        for lang, text in v.items():
            if not text or not text.strip():
                raise ValueError(f"Translation for '{lang}' cannot be empty")
        return v


class NavMegaMenu(BaseModel):
    """Mega menu configuration containing multiple groups.

    Mega menus display expanded content panels when hovering over navigation items.

    Attributes:
        groups: List of groups (max 4) displayed side-by-side
        layout: Layout style (columns or grid)

    Example:
        >>> mega_menu = NavMegaMenu(
        ...     groups=[
        ...         NavMegaMenuGroup(
        ...             title={"en": "Services", "sl": "Storitve"},
        ...             items=[
        ...                 NavMegaMenuItem(
        ...                     label={"en": "SEO", "sl": "SEO"},
        ...                     href="/seo/"
        ...                 )
        ...             ]
        ...         ),
        ...         NavMegaMenuGroup(
        ...             title={"en": "Industries", "sl": "Industrije"},
        ...             items=[
        ...                 NavMegaMenuItem(
        ...                     label={"en": "E-commerce", "sl": "E-trgovina"},
        ...                     href="/industries/ecommerce/"
        ...                 )
        ...             ]
        ...         )
        ...     ],
        ...     layout="columns"
        ... )
    """

    groups: list[NavMegaMenuGroup] = Field(
        ...,
        description="List of groups (max 4) displayed side-by-side",
        min_length=1,
        max_length=4,
    )
    layout: str = Field(
        default="columns",
        description="Layout style (columns or grid)",
        pattern="^(columns|grid)$",
    )


class NavItem(BaseModel):
    """Single top-level navigation item.

    Can be a simple link or trigger a mega menu dropdown.

    Attributes:
        label: Multilingual label
        href: URL path
        mega_menu_enabled: Whether this item triggers a mega menu
        keep_as_link: Keep parent clickable when mega menu enabled
        mega_menu: Mega menu configuration (required if mega_menu_enabled)
        icon: Optional icon identifier
        badge: Optional multilingual badge text (e.g., "New", "Beta")
        external: Whether link opens in new tab

    Example:
        >>> # Simple link
        >>> item = NavItem(
        ...     label={"en": "About", "sl": "O nas"},
        ...     href="/about/",
        ...     mega_menu_enabled=False
        ... )

        >>> # With mega menu
        >>> item = NavItem(
        ...     label={"en": "Services", "sl": "Storitve"},
        ...     href="/services/",
        ...     mega_menu_enabled=True,
        ...     keep_as_link=True,
        ...     mega_menu=NavMegaMenu(groups=[...])
        ... )
    """

    label: dict[str, str] = Field(
        ...,
        description="Multilingual label",
        min_length=1,
    )
    href: str = Field(
        ...,
        description="URL path",
        min_length=1,
    )
    mega_menu_enabled: bool = Field(
        default=False,
        description="Whether this item triggers a mega menu",
    )
    keep_as_link: bool = Field(
        default=True,
        description="Keep parent clickable when mega menu enabled",
    )
    mega_menu: NavMegaMenu | None = Field(
        default=None,
        description="Mega menu configuration (required if mega_menu_enabled)",
    )
    icon: str | None = Field(
        default=None,
        description="Optional icon identifier",
    )
    badge: dict[str, str] | None = Field(
        default=None,
        description="Optional multilingual badge text",
    )
    external: bool = Field(
        default=False,
        description="Whether link opens in new tab",
    )

    @field_validator("label", "badge")
    @classmethod
    def validate_nonempty_translations(cls, v: dict[str, str] | None) -> dict[str, str] | None:
        """Ensure all translations are non-empty strings."""
        if v is not None:
            for lang, text in v.items():
                if not text or not text.strip():
                    raise ValueError(f"Translation for '{lang}' cannot be empty")
        return v

    @field_validator("mega_menu")
    @classmethod
    def validate_mega_menu_consistency(cls, v: NavMegaMenu | None, info: Any) -> NavMegaMenu | None:
        """Ensure mega_menu is provided when mega_menu_enabled is True."""
        data = info.data
        if data.get("mega_menu_enabled") and not v:
            raise ValueError("mega_menu must be provided when mega_menu_enabled=True")
        if not data.get("mega_menu_enabled") and v:
            raise ValueError("mega_menu_enabled must be True when mega_menu is provided")
        return v


class NavigationConfig(BaseModel):
    """Complete navigation configuration for a page or route.

    Defines main navigation, optional footer navigation, and optional mobile-specific
    navigation (if different from desktop).

    Attributes:
        main: Main navigation items (typically header)
        footer: Optional footer navigation items
        mobile: Optional mobile-specific navigation (if different)
        cta_button: Optional global CTA button (appears in header)

    Example:
        >>> nav = NavigationConfig(
        ...     main=[
        ...         NavItem(
        ...             label={"en": "Home", "sl": "Domov"},
        ...             href="/",
        ...             mega_menu_enabled=False
        ...         ),
        ...         NavItem(
        ...             label={"en": "Services", "sl": "Storitve"},
        ...             href="/services/",
        ...             mega_menu_enabled=True,
        ...             mega_menu=NavMegaMenu(groups=[...])
        ...         )
        ...     ],
        ...     cta_button=NavMegaMenuButton(
        ...         text={"en": "Get Started", "sl": "Začni"},
        ...         href="/contact/",
        ...         type="primary"
        ...     )
        ... )
    """

    main: list[NavItem] = Field(
        ...,
        description="Main navigation items (typically header)",
        min_length=1,
        max_length=10,
    )
    footer: list[NavItem] | None = Field(
        default=None,
        description="Optional footer navigation items",
        max_length=20,
    )
    mobile: list[NavItem] | None = Field(
        default=None,
        description="Optional mobile-specific navigation",
        max_length=15,
    )
    cta_button: NavMegaMenuButton | None = Field(
        default=None,
        description="Optional global CTA button (appears in header)",
    )


class NavigationOverride(BaseModel):
    """Per-route navigation override.

    Allows different navigation for specific sections of the site.

    Attributes:
        route_pattern: Route pattern with wildcard support (e.g., "/blog/*")
        navigation: Navigation configuration for matching routes

    Example:
        >>> override = NavigationOverride(
        ...     route_pattern="/blog/*",
        ...     navigation=NavigationConfig(
        ...         main=[
        ...             NavItem(
        ...                 label={"en": "Blog", "sl": "Blog"},
        ...                 href="/blog/",
        ...                 mega_menu_enabled=False
        ...             )
        ...         ]
        ...     )
        ... )
    """

    route_pattern: str = Field(
        ...,
        description="Route pattern with wildcard support",
        min_length=1,
    )
    navigation: NavigationConfig = Field(
        ...,
        description="Navigation configuration for matching routes",
    )

    @field_validator("route_pattern")
    @classmethod
    def validate_route_pattern(cls, v: str) -> str:
        """Ensure route pattern starts with / and is valid."""
        if not v.startswith("/"):
            raise ValueError("route_pattern must start with '/'")
        return v
