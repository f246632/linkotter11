"""Auto-correction system for detected issues.

This module provides automated correction generation for issues detected
by the Detection Rules Engine. It includes:

- Base models (Correction) for representing proposed fixes
- CorrectionEngine for routing issues to appropriate generators
- Correction generators for each issue category (8 total)
- Utilities for diff generation and YAML content creation

The correction system supports 8 issue categories:
- References: Missing page/author/category references
- Interlinks: Broken or invalid internal/external links
- Translations: Missing translations and inconsistencies
- SEO: SEO metadata issues (meta descriptions, titles, slugs, schema)
- Navigation: Navigation structure issues
- Collections: Collection configuration issues
- Assets: Missing or invalid assets
- Funnels: Sales funnel validation issues

Example:
    >>> from src_py.precompiler.corrections import Correction, CorrectionEngine
    >>> from pathlib import Path
    >>>
    >>> engine = CorrectionEngine(
    ...     config_dir=Path("config/tejl-agency"),
    ...     all_pages=loaded_pages,
    ...     languages=["en", "hr"]
    ... )
    >>> correction = engine.propose_correction(detected_issue)
    >>> print(correction.preview)
    Create missing author page 'john-doe'
    >>> print(correction.safety)
    safe
    >>> print(correction.action)
    create_file

You can also import individual generators:
    >>> from src_py.precompiler.corrections.generators import (
    ...     ReferencesCorrectionGenerator,
    ...     SEOCorrectionGenerator
    ... )

Or access all generators through the engine:
    >>> engine.generators.keys()
    dict_keys(['References', 'Interlinks', 'Translations', 'SEO',
               'Navigation', 'Collections', 'Assets', 'Funnels'])
"""

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.engine import CorrectionEngine
from src_py.precompiler.corrections.generators import (
    AssetsCorrectionGenerator,
    CollectionsCorrectionGenerator,
    FunnelsCorrectionGenerator,
    InterlinksCorrectionGenerator,
    NavigationCorrectionGenerator,
    ReferencesCorrectionGenerator,
    SEOCorrectionGenerator,
    TranslationsCorrectionGenerator,
)

__all__ = [
    # Core correction system
    "Correction",
    "CorrectionEngine",
    # All 8 correction generators
    "AssetsCorrectionGenerator",
    "CollectionsCorrectionGenerator",
    "FunnelsCorrectionGenerator",
    "InterlinksCorrectionGenerator",
    "NavigationCorrectionGenerator",
    "ReferencesCorrectionGenerator",
    "SEOCorrectionGenerator",
    "TranslationsCorrectionGenerator",
]
