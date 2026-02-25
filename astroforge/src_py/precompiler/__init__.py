"""ASTROFORGE Precompiler - Config Analysis, Issue Detection, and Auto-Correction.

The precompiler analyzes ASTROFORGE config files, detects issues before website
generation, and provides automated corrections with diff previews.

Architecture:
    1. Detection Rules Engine → detects issues across 8 categories
    2. Correction Engine → generates automated fixes with safety levels
    3. Unified reporting → structured issue reports with actionable corrections

Modules:
    rules: Detection rule implementations (8 categories, 30+ rules)
    corrections: Auto-correction generators (8 generators)
    engine: Main detection orchestrator

Detection Categories:
    - References: Missing page/author/category references
    - Interlinks: Broken or invalid internal/external links
    - Translations: Missing translations and inconsistencies
    - SEO: SEO metadata issues (meta descriptions, titles, slugs, schema)
    - Navigation: Navigation structure issues
    - Collections: Collection configuration issues
    - Assets: Missing or invalid assets
    - Funnels: Sales funnel validation issues

Example (Detection):
    >>> from src_py.precompiler import DetectionEngine, Issue
    >>> engine = DetectionEngine()
    >>> config_data = {
    ...     "pages": {"home": {"title": "Home"}},
    ...     "collection_items": {}
    ... }
    >>> issues = engine.run(config_data)
    >>> summary = engine.get_summary(issues)
    >>> summary["total"]
    0

Example (Correction):
    >>> from src_py.precompiler import CorrectionEngine, Correction
    >>> from pathlib import Path
    >>> corr_engine = CorrectionEngine(
    ...     config_dir=Path("config/mysite"),
    ...     all_pages=loaded_pages,
    ...     languages=["en", "hr"]
    ... )
    >>> correction = corr_engine.propose_correction(issue)
    >>> print(correction.preview)
    Create missing author page 'john-doe'
    >>> print(correction.safety)
    safe

Example (Individual Generators):
    >>> from src_py.precompiler.corrections import (
    ...     ReferencesCorrectionGenerator,
    ...     SEOCorrectionGenerator
    ... )
"""

from src_py.precompiler.corrections import Correction, CorrectionEngine
from src_py.precompiler.engine import DetectionEngine
from src_py.precompiler.rules.base import (
    SEVERITY_ERROR,
    SEVERITY_SUGGESTION,
    SEVERITY_WARNING,
    Issue,
    Rule,
)

__all__ = [
    # Detection engine and models
    "DetectionEngine",
    "Issue",
    "Rule",
    "SEVERITY_ERROR",
    "SEVERITY_WARNING",
    "SEVERITY_SUGGESTION",
    # Correction engine and models
    "Correction",
    "CorrectionEngine",
]
