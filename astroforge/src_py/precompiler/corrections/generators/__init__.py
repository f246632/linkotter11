"""Correction generators for each issue category.

This package contains specialized generators that create Correction objects
for different categories of detected issues:

- references: Missing page/author/category references (REF001, REF002, REF003)
- interlinks: Broken or invalid interlinks (LINK001, LINK002, LINK003)
- translations: Missing translations and inconsistencies (TRANS001-TRANS005)
- seo: SEO metadata issues (SEO001-SEO004)
- navigation: Navigation structure issues (NAV001-NAV002)
- collections: Collection configuration issues (COLL001-COLL003)
- assets: Missing or invalid assets (ASSET001-ASSET002)
- funnels: Funnel configuration issues (FUNNEL001-FUNNEL002)

Each generator implements the CorrectionGenerator protocol and provides
the generate_correction(issue: Issue) -> Correction | None method.

Example:
-------
    >>> from src_py.precompiler.corrections.generators import (
    ...     ReferencesCorrectionGenerator,
    ...     SEOCorrectionGenerator
    ... )
    >>> from pathlib import Path
    >>>
    >>> generator = ReferencesCorrectionGenerator(
    ...     config_dir=Path("config/tejl-agency"),
    ...     all_pages=loaded_pages
    ... )
    >>> correction = generator.generate_correction(ref_issue)

Note:
----
    Generators are initialized by the CorrectionEngine and should not
    typically be used directly. The engine handles routing issues to
    the appropriate generator based on issue.category.

"""

from src_py.precompiler.corrections.generators.assets import AssetsCorrectionGenerator
from src_py.precompiler.corrections.generators.collections import (
    CollectionsCorrectionGenerator,
)
from src_py.precompiler.corrections.generators.funnels import FunnelsCorrectionGenerator
from src_py.precompiler.corrections.generators.interlinks import (
    InterlinksCorrectionGenerator,
)
from src_py.precompiler.corrections.generators.navigation import (
    NavigationCorrectionGenerator,
)
from src_py.precompiler.corrections.generators.references import (
    ReferencesCorrectionGenerator,
)
from src_py.precompiler.corrections.generators.seo import SEOCorrectionGenerator
from src_py.precompiler.corrections.generators.translations import (
    TranslationsCorrectionGenerator,
)

__all__ = [
    "AssetsCorrectionGenerator",
    "CollectionsCorrectionGenerator",
    "FunnelsCorrectionGenerator",
    "InterlinksCorrectionGenerator",
    "NavigationCorrectionGenerator",
    "ReferencesCorrectionGenerator",
    "SEOCorrectionGenerator",
    "TranslationsCorrectionGenerator",
]
