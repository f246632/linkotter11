"""Main detection engine orchestrator.

Coordinates all detection rules and aggregates results.
"""

import logging
from typing import Any

from .rules.assets import (
    MissingAltTextRule,
    MissingImageFileRule,
)
from .rules.base import Issue, Rule
from .rules.collections import (
    CategoryWithoutCollectionRule,
    EmptyCollectionRule,
    OrphanCollectionItemRule,
)
from .rules.funnels import (
    FunnelWithoutConversionGoalRule,
    IncompleteFunnelStepsRule,
)
from .rules.interlinks import (
    BrokenInternalLinkRule,
    DuplicateLinkTargetsRule,
    ExternalLinkAttributesRule,
)
from .rules.navigation import (
    BrokenNavigationLinkRule,
    MegaMenuStructureRule,
)
from .rules.references import MissingReferenceRule
from .rules.seo import (
    InvalidSchemaTypeRule,
    MissingSEOFieldsRule,
    SEOFieldLengthRule,
    SlugConflictRule,
)
from .rules.translations import (
    InconsistentTranslationStructureRule,
    MissingTranslationRule,
)

logger = logging.getLogger(__name__)


class DetectionEngine:
    """Orchestrates all detection rules.

    The engine runs all registered rules against config data and
    aggregates issues by category and severity.

    Attributes:
        rules: List of registered detection rules

    Example:
        >>> engine = DetectionEngine()
        >>> config_data = {
        ...     "pages": {"home": {"title": "Home"}},
        ...     "collection_items": {}
        ... }
        >>> issues = engine.run(config_data)
        >>> summary = engine.get_summary(issues)
        >>> summary["total"]
        0
    """

    def __init__(self) -> None:
        """Initialize detection engine with default rules."""
        self.rules: list[Rule] = []
        self._register_default_rules()

    def _register_default_rules(self) -> None:
        """Register all default detection rules."""
        # References (WO-017)
        self.rules.append(MissingReferenceRule())

        # Interlinks (WO-018)
        self.rules.append(BrokenInternalLinkRule())
        self.rules.append(ExternalLinkAttributesRule())
        self.rules.append(DuplicateLinkTargetsRule())

        # Translations (WO-018)
        self.rules.append(MissingTranslationRule())
        self.rules.append(InconsistentTranslationStructureRule())

        # SEO (WO-018)
        self.rules.append(MissingSEOFieldsRule())
        self.rules.append(SEOFieldLengthRule())
        self.rules.append(InvalidSchemaTypeRule())
        self.rules.append(SlugConflictRule())

        # Navigation (WO-018)
        self.rules.append(BrokenNavigationLinkRule())
        self.rules.append(MegaMenuStructureRule())

        # Collections (WO-018)
        self.rules.append(EmptyCollectionRule())
        self.rules.append(OrphanCollectionItemRule())
        self.rules.append(CategoryWithoutCollectionRule())

        # Assets (WO-018)
        self.rules.append(MissingImageFileRule())
        self.rules.append(MissingAltTextRule())

        # Funnels (WO-018)
        self.rules.append(IncompleteFunnelStepsRule())
        self.rules.append(FunnelWithoutConversionGoalRule())

    def register_rule(self, rule: Rule) -> None:
        """Register a custom detection rule.

        Args:
            rule: Rule instance to register

        Example:
            >>> engine = DetectionEngine()
            >>> class CustomRule:
            ...     rule_id = "CUSTOM001"
            ...     category = "Custom"
            ...     description = "My rule"
            ...     def check(self, config_data):
            ...         return []
            >>> custom_rule = CustomRule()
            >>> engine.register_rule(custom_rule)
            >>> len(engine.rules)
            2
        """
        self.rules.append(rule)

    def run(self, config_data: dict[str, Any]) -> list[Issue]:
        """Run all detection rules.

        Args:
            config_data: Complete site configuration data

        Returns:
            List of all issues found across all rules

        Example:
            >>> engine = DetectionEngine()
            >>> config_data = {
            ...     "pages": {
            ...         "blog": {"collection_type": "blog"},
            ...     },
            ...     "collection_items": {
            ...         "blog": [
            ...             {"item_id": "post-1", "author": "missing-author"}
            ...         ]
            ...     }
            ... }
            >>> issues = engine.run(config_data)
            >>> len(issues)
            1
            >>> issues[0].severity
            'ERROR'
        """
        all_issues: list[Issue] = []

        logger.info(f"Running {len(self.rules)} detection rules...")

        for rule in self.rules:
            try:
                logger.debug(f"Running rule {rule.rule_id}: {rule.description}")
                issues = rule.check(config_data)
                all_issues.extend(issues)
                logger.debug(f"Rule {rule.rule_id} found {len(issues)} issues")

            except Exception as e:
                logger.error(f"Rule {rule.rule_id} failed: {e}")
                # Continue with other rules even if one fails

        logger.info(f"Detection complete: {len(all_issues)} total issues found")

        return all_issues

    def get_summary(self, issues: list[Issue]) -> dict[str, Any]:
        """Generate summary statistics from issues.

        Args:
            issues: List of issues to summarize

        Returns:
            Summary dictionary with counts by severity and category

        Example:
            >>> engine = DetectionEngine()
            >>> issues = [
            ...     Issue(
            ...         severity="ERROR",
            ...         category="References",
            ...         rule_id="REF001",
            ...         message="Test",
            ...         affected_file="test.yaml"
            ...     ),
            ...     Issue(
            ...         severity="WARNING",
            ...         category="SEO",
            ...         rule_id="SEO001",
            ...         message="Test",
            ...         affected_file="test.yaml"
            ...     )
            ... ]
            >>> summary = engine.get_summary(issues)
            >>> summary["total"]
            2
            >>> summary["by_severity"]["ERROR"]
            1
            >>> summary["by_category"]["References"]
            1
        """
        by_severity: dict[str, int] = {}
        by_category: dict[str, int] = {}

        for issue in issues:
            # Count by severity
            by_severity[issue.severity] = by_severity.get(issue.severity, 0) + 1

            # Count by category
            by_category[issue.category] = by_category.get(issue.category, 0) + 1

        return {
            "total": len(issues),
            "by_severity": by_severity,
            "by_category": by_category,
        }
