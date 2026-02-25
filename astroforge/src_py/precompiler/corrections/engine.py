"""Main correction engine that routes issues to appropriate generators.

The CorrectionEngine acts as the orchestrator for the correction system:
1. Receives an Issue from the Detection Rules Engine
2. Routes to the appropriate generator based on issue category
3. Returns a Correction with proposed fix and diff preview

This engine serves as the central hub connecting detection rules to
correction generators, providing a unified interface for generating
fixes for all types of detected issues.

Architecture:
    Detection Rules Engine → Issue → CorrectionEngine → Generator → Correction

Example:
    >>> from pathlib import Path
    >>> from src_py.precompiler.corrections.engine import CorrectionEngine
    >>> from src_py.precompiler.rules.base import Issue
    >>>
    >>> engine = CorrectionEngine(
    ...     config_dir=Path("config/tejl-agency"),
    ...     all_pages=loaded_pages,
    ...     languages=["en", "hr"]
    ... )
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="References",
    ...     rule_id="REF002",
    ...     message="Missing author reference",
    ...     affected_file="pages/blog-colllection/my-post.yaml"
    ... )
    >>> correction = engine.propose_correction(issue)
    >>> print(correction.preview)
    Create missing author page 'john-doe'
"""

from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

from src_py.precompiler.corrections.base import Correction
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
from src_py.precompiler.rules.base import Issue


class CorrectionGenerator(Protocol):
    """Protocol for correction generator implementations.

    All correction generators must implement this protocol to be compatible
    with the CorrectionEngine routing system.

    Methods:
        generate_correction: Generate a correction for the given issue
    """

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for a detected issue.

        Args:
            issue: Detected issue to generate correction for

        Returns:
            Correction object with proposed fix, or None if no correction available
        """
        ...


if TYPE_CHECKING:
    pass


class CorrectionEngine:
    """Generates corrections for detected issues.

    Routes issues to specialized generators based on category.
    Each generator is responsible for a specific category of issues
    (References, Interlinks, Translations, SEO, Navigation, Collections,
    Assets, Funnels).

    The engine initializes all generators and maintains a routing table
    that maps issue categories to their corresponding generators.

    Attributes:
        config_dir: Root config directory (e.g., config/tejl-agency/)
        all_pages: Dictionary of all loaded PageConfig objects keyed by page_id
        languages: List of configured language codes (e.g., ["en", "hr", "de"])

    Example:
        >>> from pathlib import Path
        >>> engine = CorrectionEngine(
        ...     config_dir=Path("config/tejl-agency"),
        ...     all_pages={"home": home_config, "about": about_config},
        ...     languages=["en", "hr"]
        ... )
        >>> correction = engine.propose_correction(issue)
        >>> if correction:
        ...     print(f"Fix: {correction.preview}")
        ...     print(f"Safety: {correction.safety}")
    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any], languages: list[str]) -> None:
        """Initialize the correction engine.

        Sets up all correction generators and creates the routing table
        for mapping issue categories to generators.

        Args:
            config_dir: Root config directory containing pages/, site_config.yaml, etc.
            all_pages: Dictionary mapping page_id to PageConfig objects
            languages: List of configured language codes (e.g., ["en", "hr", "de"])

        Example:
            >>> from pathlib import Path
            >>> engine = CorrectionEngine(
            ...     config_dir=Path("config/tejl-agency"),
            ...     all_pages=loaded_pages,
            ...     languages=["en", "hr"]
            ... )
        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.languages = languages

        # Initialize all correction generators
        self.generators: dict[str, CorrectionGenerator] = {
            "References": ReferencesCorrectionGenerator(config_dir, all_pages),
            "Interlinks": InterlinksCorrectionGenerator(config_dir, all_pages),
            "Translations": TranslationsCorrectionGenerator(config_dir, all_pages, languages),
            "SEO": SEOCorrectionGenerator(config_dir, all_pages, languages),
            "Navigation": NavigationCorrectionGenerator(config_dir, all_pages),
            "Collections": CollectionsCorrectionGenerator(config_dir, all_pages),
            "Assets": AssetsCorrectionGenerator(config_dir, all_pages),
            "Funnels": FunnelsCorrectionGenerator(config_dir, all_pages),
        }

    def propose_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for a detected issue.

        Routes the issue to the appropriate generator based on its category.
        The generator analyzes the issue and returns a Correction object with
        the proposed fix, diff preview, and safety classification.

        Args:
            issue: Detected issue from Detection Rules Engine, containing
                category, rule_id, message, and metadata

        Returns:
            Correction object with proposed fix and diff preview, or None if
            no correction is available for this issue type

        Raises:
            ValueError: If issue category is unknown/unsupported

        Example:
            >>> issue = Issue(
            ...     severity="ERROR",
            ...     category="References",
            ...     rule_id="REF002",
            ...     message="Missing author 'john-doe'",
            ...     affected_file="pages/blog-colllection/post.yaml"
            ... )
            >>> correction = engine.propose_correction(issue)
            >>> if correction:
            ...     print(f"Action: {correction.action}")
            ...     print(f"Target: {correction.target_file}")
            ...     print(f"Diff:\\n{correction.diff}")

        Note:
            This method performs routing only. The actual correction generation
            logic is implemented in the category-specific generators.
        """
        generator = self.generators.get(issue.category)

        if not generator:
            raise ValueError(
                f"Unknown issue category: {issue.category}. "
                f"Supported categories: {', '.join(self.generators.keys())}"
            )

        return generator.generate_correction(issue)
