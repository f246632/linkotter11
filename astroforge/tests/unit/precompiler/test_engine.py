"""Tests for the Detection Engine."""

from typing import Any

from src_py.precompiler.engine import DetectionEngine
from src_py.precompiler.rules.base import Issue


class MockRule:
    """Mock rule for testing."""

    def __init__(
        self,
        rule_id: str,
        category: str,
        issues_to_return: list[Issue] | None = None,
    ):
        self._rule_id = rule_id
        self._category = category
        self._description = f"Mock rule {rule_id}"
        self._issues = issues_to_return or []

    @property
    def rule_id(self) -> str:
        return self._rule_id

    @property
    def category(self) -> str:
        return self._category

    @property
    def description(self) -> str:
        return self._description

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        return self._issues


class TestDetectionEngine:
    """Test DetectionEngine."""

    def test_engine_initialization(self) -> None:
        """Test engine initializes with default rules."""
        engine = DetectionEngine()

        # Should have at least the MissingReferenceRule
        assert len(engine.rules) >= 1
        assert any(rule.rule_id == "REF001" for rule in engine.rules)

    def test_register_custom_rule(self) -> None:
        """Test registering a custom rule."""
        engine = DetectionEngine()
        initial_count = len(engine.rules)

        custom_rule = MockRule("CUSTOM001", "Custom")
        engine.register_rule(custom_rule)

        assert len(engine.rules) == initial_count + 1
        assert custom_rule in engine.rules

    def test_run_with_no_issues(self) -> None:
        """Test running engine when no issues are found."""
        engine = DetectionEngine()

        config_data = {
            "pages": {
                "home": {
                    "title": {"en": "Home"},
                    "slug": {"en": "home"},
                    "meta_title": {"en": "Welcome to Our Website - Home Page"},
                    "meta_description": {
                        "en": "This is our homepage with complete SEO metadata for testing the detection engine. Perfect length between 120-160 characters as required."
                    },
                }
            },
            "collection_items": {},
        }

        issues = engine.run(config_data)
        assert isinstance(issues, list)
        assert len(issues) == 0

    def test_run_with_issues(self) -> None:
        """Test running engine when issues are found."""
        engine = DetectionEngine()

        config_data = {
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {"blog": [{"item_id": "post-1", "author": "missing-author"}]},
        }

        issues = engine.run(config_data)
        assert len(issues) > 0
        assert all(isinstance(issue, Issue) for issue in issues)

    def test_run_aggregates_issues_from_multiple_rules(self) -> None:
        """Test engine aggregates issues from all rules."""
        engine = DetectionEngine()

        # Create mock rules that return issues
        issue1 = Issue(
            severity="ERROR",
            category="Test1",
            rule_id="TEST001",
            message="Test issue 1",
            affected_file="test1.yaml",
        )
        issue2 = Issue(
            severity="WARNING",
            category="Test2",
            rule_id="TEST002",
            message="Test issue 2",
            affected_file="test2.yaml",
        )

        rule1 = MockRule("TEST001", "Test1", [issue1])
        rule2 = MockRule("TEST002", "Test2", [issue2])

        engine.register_rule(rule1)
        engine.register_rule(rule2)

        config_data = {"pages": {}, "collection_items": {}}
        issues = engine.run(config_data)

        # Should have issues from both mock rules + any from default rules
        assert len(issues) >= 2
        assert issue1 in issues
        assert issue2 in issues

    def test_run_continues_after_rule_failure(self) -> None:
        """Test engine continues running if one rule fails."""

        class FailingRule:
            rule_id = "FAIL001"
            category = "Failing"
            description = "This rule always fails"

            def check(self, config_data: dict[str, Any]) -> list[Issue]:
                raise ValueError("Simulated rule failure")

        engine = DetectionEngine()

        # Add failing rule
        failing_rule = FailingRule()
        engine.register_rule(failing_rule)

        # Add working rule
        working_issue = Issue(
            severity="ERROR",
            category="Working",
            rule_id="WORK001",
            message="Working rule issue",
            affected_file="test.yaml",
        )
        working_rule = MockRule("WORK001", "Working", [working_issue])
        engine.register_rule(working_rule)

        # Engine should still run and collect issues from working rule
        config_data = {"pages": {}, "collection_items": {}}
        issues = engine.run(config_data)

        # Should have issue from working rule
        assert working_issue in issues

    def test_get_summary_empty_issues(self) -> None:
        """Test summary generation with no issues."""
        engine = DetectionEngine()
        issues: list[Issue] = []

        summary = engine.get_summary(issues)

        assert summary["total"] == 0
        assert summary["by_severity"] == {}
        assert summary["by_category"] == {}

    def test_get_summary_with_issues(self) -> None:
        """Test summary generation with multiple issues."""
        engine = DetectionEngine()

        issues = [
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF001",
                message="Error 1",
                affected_file="test1.yaml",
            ),
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF001",
                message="Error 2",
                affected_file="test2.yaml",
            ),
            Issue(
                severity="WARNING",
                category="SEO",
                rule_id="SEO001",
                message="Warning 1",
                affected_file="test3.yaml",
            ),
            Issue(
                severity="WARNING",
                category="Navigation",
                rule_id="NAV001",
                message="Warning 2",
                affected_file="test4.yaml",
            ),
            Issue(
                severity="SUGGESTION",
                category="SEO",
                rule_id="SEO002",
                message="Suggestion 1",
                affected_file="test5.yaml",
            ),
        ]

        summary = engine.get_summary(issues)

        assert summary["total"] == 5
        assert summary["by_severity"]["ERROR"] == 2
        assert summary["by_severity"]["WARNING"] == 2
        assert summary["by_severity"]["SUGGESTION"] == 1
        assert summary["by_category"]["References"] == 2
        assert summary["by_category"]["SEO"] == 2
        assert summary["by_category"]["Navigation"] == 1

    def test_get_summary_counts_correctly(self) -> None:
        """Test summary counts issues correctly."""
        engine = DetectionEngine()

        # Create 10 errors in References category
        issues = [
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF001",
                message=f"Error {i}",
                affected_file=f"test{i}.yaml",
            )
            for i in range(10)
        ]

        summary = engine.get_summary(issues)

        assert summary["total"] == 10
        assert summary["by_severity"]["ERROR"] == 10
        assert summary["by_category"]["References"] == 10
