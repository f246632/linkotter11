"""Unit tests for correction base models.

Tests the Correction model and its integration with the Issue model
from the Detection Rules Engine.
"""

import pytest

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.rules.base import Issue


class TestCorrectionModel:
    """Test suite for Correction model."""

    def test_create_file_correction(self) -> None:
        """Test creating a correction for a new file."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'john-doe' does not exist",
            affected_file="pages/blog-colllection/my-post.yaml",
            field_path="author",
            proposed_fix="Create pages/authors-colllection/john-doe.yaml",
        )

        yaml_content = "page_id: john-doe\ntitle:\n  en: John Doe\n"
        diff_content = "+page_id: john-doe\n+title:\n+  en: John Doe"

        correction = Correction(
            issue=issue,
            action="create_file",
            target_file="pages/authors-colllection/john-doe.yaml",
            new_content=yaml_content,
            old_content=None,
            diff=diff_content,
            preview="Create missing author page 'john-doe'",
            safety="safe",
            rationale="Referenced author does not exist in authors-colllection/",
        )

        assert correction.action == "create_file"
        assert correction.target_file == "pages/authors-colllection/john-doe.yaml"
        assert correction.new_content == yaml_content
        assert correction.old_content is None
        assert correction.diff == diff_content
        assert correction.preview == "Create missing author page 'john-doe'"
        assert correction.safety == "safe"
        assert correction.auto_generated is True
        assert correction.requires_validation is True
        assert correction.issue.rule_id == "REF002"

    def test_modify_file_correction(self) -> None:
        """Test creating a correction for modifying an existing file."""
        issue = Issue(
            severity="WARNING",
            category="SEO",
            rule_id="SEO001",
            message="Missing meta_description field",
            affected_file="pages/home.yaml",
            field_path="meta_description",
            proposed_fix="Add meta_description field with default value",
        )

        old_yaml = "page_id: home\ntitle:\n  en: Homepage\n"
        new_yaml = "page_id: home\ntitle:\n  en: Homepage\nmeta_description:\n  en: Welcome to our homepage\n"
        diff_content = "@@ -1,2 +1,4 @@\n page_id: home\n title:\n   en: Homepage\n+meta_description:\n+  en: Welcome to our homepage"

        correction = Correction(
            issue=issue,
            action="modify_file",
            target_file="pages/home.yaml",
            new_content=new_yaml,
            old_content=old_yaml,
            diff=diff_content,
            preview="Add missing meta_description field to home page",
            safety="review",
            rationale="SEO metadata is missing, adding default value",
        )

        assert correction.action == "modify_file"
        assert correction.target_file == "pages/home.yaml"
        assert correction.new_content == new_yaml
        assert correction.old_content == old_yaml
        assert correction.safety == "review"
        assert correction.issue.severity == "WARNING"

    def test_delete_file_correction(self) -> None:
        """Test creating a correction for deleting a file."""
        issue = Issue(
            severity="SUGGESTION",
            category="Collections",
            rule_id="COLL005",
            message="Orphaned file not referenced anywhere",
            affected_file="pages/obsolete.yaml",
            proposed_fix="Delete unreferenced file",
        )

        old_yaml = "page_id: obsolete\ntitle:\n  en: Obsolete Page\n"
        diff_content = "-page_id: obsolete\n-title:\n-  en: Obsolete Page"

        correction = Correction(
            issue=issue,
            action="delete_file",
            target_file="pages/obsolete.yaml",
            new_content=None,
            old_content=old_yaml,
            diff=diff_content,
            preview="Delete unreferenced page 'obsolete.yaml'",
            safety="dangerous",
            rationale="Page is not referenced anywhere and appears to be obsolete",
        )

        assert correction.action == "delete_file"
        assert correction.target_file == "pages/obsolete.yaml"
        assert correction.new_content is None
        assert correction.old_content == old_yaml
        assert correction.safety == "dangerous"

    def test_correction_metadata_defaults(self) -> None:
        """Test that metadata fields have correct default values."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Test issue",
            affected_file="test.yaml",
        )

        correction = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test preview",
            safety="safe",
            rationale="Test rationale",
        )

        # Check defaults
        assert correction.auto_generated is True
        assert correction.requires_validation is True

    def test_correction_metadata_override(self) -> None:
        """Test that metadata fields can be overridden."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Test issue",
            affected_file="test.yaml",
        )

        correction = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test preview",
            safety="safe",
            rationale="Test rationale",
            auto_generated=False,
            requires_validation=False,
        )

        assert correction.auto_generated is False
        assert correction.requires_validation is False

    def test_correction_safety_levels(self) -> None:
        """Test all three safety levels are valid."""
        issue = Issue(
            severity="ERROR",
            category="Test",
            rule_id="TEST001",
            message="Test",
            affected_file="test.yaml",
        )

        # Test safe
        correction_safe = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test",
            rationale="Test",
            safety="safe",
        )
        assert correction_safe.safety == "safe"

        # Test review
        correction_review = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test",
            rationale="Test",
            safety="review",
        )
        assert correction_review.safety == "review"

        # Test dangerous
        correction_dangerous = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test",
            rationale="Test",
            safety="dangerous",
        )
        assert correction_dangerous.safety == "dangerous"

    def test_correction_action_types(self) -> None:
        """Test all three action types are valid."""
        issue = Issue(
            severity="ERROR",
            category="Test",
            rule_id="TEST001",
            message="Test",
            affected_file="test.yaml",
        )

        # Test create_file
        correction_create = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test",
            safety="safe",
            rationale="Test",
        )
        assert correction_create.action == "create_file"

        # Test modify_file
        correction_modify = Correction(
            issue=issue,
            action="modify_file",
            target_file="test.yaml",
            new_content="new",
            old_content="old",
            diff="@@ -1 +1 @@\n-old\n+new",
            preview="Test",
            safety="safe",
            rationale="Test",
        )
        assert correction_modify.action == "modify_file"

        # Test delete_file
        correction_delete = Correction(
            issue=issue,
            action="delete_file",
            target_file="test.yaml",
            old_content="old",
            diff="-old",
            preview="Test",
            safety="safe",
            rationale="Test",
        )
        assert correction_delete.action == "delete_file"

    def test_correction_with_issue_containing_fix_action(self) -> None:
        """Test that Correction works with Issue containing fix_action callable."""

        def dummy_fix() -> None:
            """Dummy fix action."""
            pass

        issue = Issue(
            severity="ERROR",
            category="Test",
            rule_id="TEST001",
            message="Test with fix action",
            affected_file="test.yaml",
            fix_action=dummy_fix,
        )

        correction = Correction(
            issue=issue,
            action="create_file",
            target_file="test.yaml",
            new_content="content",
            diff="+content",
            preview="Test",
            safety="safe",
            rationale="Test",
        )

        assert correction.issue.fix_action is not None
        assert callable(correction.issue.fix_action)


class TestCorrectionValidation:
    """Test Pydantic validation for Correction model."""

    def test_invalid_action_rejected(self) -> None:
        """Test that invalid action values are rejected."""
        issue = Issue(
            severity="ERROR",
            category="Test",
            rule_id="TEST001",
            message="Test",
            affected_file="test.yaml",
        )

        with pytest.raises(ValueError):
            Correction(
                issue=issue,
                action="invalid_action",  # type: ignore[arg-type]
                target_file="test.yaml",
                new_content="content",
                diff="+content",
                preview="Test",
                safety="safe",
                rationale="Test",
            )

    def test_invalid_safety_rejected(self) -> None:
        """Test that invalid safety values are rejected."""
        issue = Issue(
            severity="ERROR",
            category="Test",
            rule_id="TEST001",
            message="Test",
            affected_file="test.yaml",
        )

        with pytest.raises(ValueError):
            Correction(
                issue=issue,
                action="create_file",
                target_file="test.yaml",
                new_content="content",
                diff="+content",
                preview="Test",
                safety="invalid_safety",  # type: ignore[arg-type]
                rationale="Test",
            )

    def test_required_fields_enforced(self) -> None:
        """Test that required fields are enforced."""
        issue = Issue(
            severity="ERROR",
            category="Test",
            rule_id="TEST001",
            message="Test",
            affected_file="test.yaml",
        )

        # Missing 'diff' field
        with pytest.raises(ValueError):
            Correction(
                issue=issue,
                action="create_file",
                target_file="test.yaml",
                new_content="content",
                preview="Test",
                safety="safe",
                rationale="Test",
            )  # type: ignore[call-arg]
