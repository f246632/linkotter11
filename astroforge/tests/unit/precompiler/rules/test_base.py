"""Tests for base precompiler classes and protocols."""

from src_py.precompiler.rules.base import (
    CATEGORY_REFERENCES,
    SEVERITY_ERROR,
    SEVERITY_SUGGESTION,
    SEVERITY_WARNING,
    Issue,
)


class TestIssue:
    """Test Issue model."""

    def test_issue_creation(self) -> None:
        """Test creating an Issue instance."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Test issue",
            affected_file="test.yaml",
        )

        assert issue.severity == "ERROR"
        assert issue.category == "References"
        assert issue.rule_id == "REF001"
        assert issue.message == "Test issue"
        assert issue.affected_file == "test.yaml"
        assert issue.field_path is None
        assert issue.proposed_fix is None

    def test_issue_with_optional_fields(self) -> None:
        """Test Issue with optional fields."""
        issue = Issue(
            severity="WARNING",
            category="SEO",
            rule_id="SEO001",
            message="Missing meta description",
            affected_file="pages/about.yaml",
            field_path="seo.meta_description",
            proposed_fix="Add meta_description field",
        )

        assert issue.field_path == "seo.meta_description"
        assert issue.proposed_fix == "Add meta_description field"

    def test_issue_severity_levels(self) -> None:
        """Test all severity levels are valid."""
        for severity in ["ERROR", "WARNING", "SUGGESTION"]:
            issue = Issue(
                severity=severity,  # type: ignore
                category="Test",
                rule_id="TEST001",
                message="Test",
                affected_file="test.yaml",
            )
            assert issue.severity == severity

    def test_issue_with_fix_action(self) -> None:
        """Test Issue with fix action callable."""

        def fix_function() -> None:
            pass

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Test",
            affected_file="test.yaml",
            fix_action=fix_function,
        )

        assert issue.fix_action is not None
        assert callable(issue.fix_action)

    def test_issue_model_dump(self) -> None:
        """Test Issue serialization (fix_action excluded)."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Test",
            affected_file="test.yaml",
            fix_action=lambda: None,
        )

        # Model dump should exclude fix_action
        data = issue.model_dump()
        assert "fix_action" not in data
        assert data["severity"] == "ERROR"
        assert data["category"] == "References"


class TestConstants:
    """Test module constants."""

    def test_severity_constants(self) -> None:
        """Test severity level constants."""
        assert SEVERITY_ERROR == "ERROR"
        assert SEVERITY_WARNING == "WARNING"
        assert SEVERITY_SUGGESTION == "SUGGESTION"

    def test_category_constants(self) -> None:
        """Test category constants."""
        assert CATEGORY_REFERENCES == "References"
        # Add other category tests as constants are added
