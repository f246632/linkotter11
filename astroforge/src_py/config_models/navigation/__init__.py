"""Navigation configuration models.

This package contains Pydantic models for the navigation system,
including mega menus, dropdowns, and per-route overrides.

Phase D.2.3 - Navigation Architecture Overhaul (ADR-012)
"""

from .mega_menu import (
    NavDropdownItem,
    NavigationConfig,
    NavigationOverride,
    NavItem,
    NavMegaMenu,
    NavMegaMenuButton,
    NavMegaMenuGroup,
    NavMegaMenuItem,
)

__all__ = [
    "NavDropdownItem",
    "NavMegaMenuItem",
    "NavMegaMenuButton",
    "NavMegaMenuGroup",
    "NavMegaMenu",
    "NavItem",
    "NavigationConfig",
    "NavigationOverride",
]
