"""Detection rules for ASTROFORGE config analysis.

Each module implements rules for a specific category:
    - references: Author, category, tag references
    - interlinks: Internal and external links
    - translations: Translation completeness
    - seo: SEO validation (meta, slugs, schema)
    - navigation: Navigation structure
    - collections: Collection consistency
    - assets: Asset path validation
    - funnels: Sales funnel validation
"""

from .base import (
    CATEGORY_ASSETS,
    CATEGORY_COLLECTIONS,
    CATEGORY_FUNNELS,
    CATEGORY_INTERLINKS,
    CATEGORY_NAVIGATION,
    CATEGORY_REFERENCES,
    CATEGORY_SEO,
    CATEGORY_TRANSLATIONS,
    SEVERITY_ERROR,
    SEVERITY_SUGGESTION,
    SEVERITY_WARNING,
    Issue,
    Rule,
)

__all__ = [
    "Issue",
    "Rule",
    "SEVERITY_ERROR",
    "SEVERITY_WARNING",
    "SEVERITY_SUGGESTION",
    "CATEGORY_INTERLINKS",
    "CATEGORY_REFERENCES",
    "CATEGORY_FUNNELS",
    "CATEGORY_TRANSLATIONS",
    "CATEGORY_SEO",
    "CATEGORY_NAVIGATION",
    "CATEGORY_COLLECTIONS",
    "CATEGORY_ASSETS",
]
