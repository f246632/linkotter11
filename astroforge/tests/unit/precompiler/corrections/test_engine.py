"""Tests for CorrectionEngine orchestration.

Tests the CorrectionEngine's ability to route issues to appropriate
correction generators and handle unknown categories.
"""

from pathlib import Path

import pytest

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.engine import CorrectionEngine
from src_py.precompiler.rules.base import Issue


class TestCorrectionEngine:
    """Test suite for CorrectionEngine."""

    @pytest.fixture
    def config_dir(self, tmp_path: Path) -> Path:
        """Create temporary config directory.

        Args:
            tmp_path: Pytest temporary directory fixture

        Returns:
            Path to temporary config directory
        """
        config_dir = tmp_path / "config" / "test-site"
        config_dir.mkdir(parents=True, exist_ok=True)

        # Create minimal site_config.yaml
        site_config_content = """
project_name: test-site
languages:
  - code: en
    name: English
"""
        (config_dir / "site_config.yaml").write_text(site_config_content)

        return config_dir

    @pytest.fixture
    def all_pages(self) -> dict[str, dict[str, str]]:
        """Create mock pages dictionary.

        Returns:
            Dictionary of page configurations
        """
        return {
            "home": {"page_id": "home", "type": "regular"},
            "blog": {"page_id": "blog", "type": "collection", "collection_type": "blog"},
        }

    @pytest.fixture
    def engine(self, config_dir: Path, all_pages: dict[str, dict[str, str]]) -> CorrectionEngine:
        """Create CorrectionEngine instance.

        Args:
            config_dir: Temporary config directory
            all_pages: Mock pages dictionary

        Returns:
            Configured CorrectionEngine instance
        """
        return CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=["en"])

    def test_engine_initialization(self, engine: CorrectionEngine) -> None:
        """Test that engine initializes with generators."""
        assert engine.generators is not None
        assert isinstance(engine.generators, dict)
        # At minimum, should have References generator
        assert "References" in engine.generators

    def test_route_to_references_generator(self, engine: CorrectionEngine) -> None:
        """Test routing REF001 issue to References generator."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Referenced author 'test-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert isinstance(correction, Correction)
        assert correction.issue.category == "References"

    def test_route_to_references_generator_ref002(self, engine: CorrectionEngine) -> None:
        """Test routing REF002 issue to References generator."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'jane-doe' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert correction.action == "create_file"
        assert "authors-colllection" in correction.target_file

    def test_route_to_references_generator_ref003(self, engine: CorrectionEngine) -> None:
        """Test routing REF003 issue to References generator."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'tutorials' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="category",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert correction.action == "create_file"
        assert "category" in correction.target_file

    def test_unknown_category_raises_error(self, engine: CorrectionEngine) -> None:
        """Test that unknown categories raise ValueError."""
        issue = Issue(
            severity="ERROR",
            category="UnknownCategory",
            rule_id="UNKNOWN001",
            message="Unknown issue type",
            affected_file="pages/test.yaml",
        )

        with pytest.raises(ValueError) as exc_info:
            engine.propose_correction(issue)

        assert "Unknown issue category" in str(exc_info.value)
        assert "UnknownCategory" in str(exc_info.value)

    def test_error_message_lists_supported_categories(self, engine: CorrectionEngine) -> None:
        """Test that error message lists supported categories."""
        issue = Issue(
            severity="ERROR",
            category="InvalidCategory",
            rule_id="INVALID001",
            message="Invalid category test",
            affected_file="pages/test.yaml",
        )

        with pytest.raises(ValueError) as exc_info:
            engine.propose_correction(issue)

        error_message = str(exc_info.value)
        assert "Supported categories:" in error_message
        assert "References" in error_message

    def test_correction_returns_with_real_issue_object(self, engine: CorrectionEngine) -> None:
        """Test that correction is returned with real Issue object."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'real-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
            proposed_fix="Create author page",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert correction.issue == issue
        assert correction.issue.severity == "ERROR"
        assert correction.issue.rule_id == "REF002"
        assert correction.issue.proposed_fix == "Create author page"

    def test_generator_returns_none_for_unknown_rule(self, engine: CorrectionEngine) -> None:
        """Test that generator returns None for unknown rule IDs."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF999",
            message="Unknown rule",
            affected_file="pages/test.yaml",
        )

        correction = engine.propose_correction(issue)

        # Generator should return None for unknown rule IDs
        assert correction is None

    def test_multiple_issues_same_category(self, engine: CorrectionEngine) -> None:
        """Test handling multiple issues from the same category."""
        issue1 = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'author-1' does not exist",
            affected_file="pages/blog-colllection/post1.yaml",
            field_path="author",
        )

        issue2 = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'author-2' does not exist",
            affected_file="pages/blog-colllection/post2.yaml",
            field_path="author",
        )

        correction1 = engine.propose_correction(issue1)
        correction2 = engine.propose_correction(issue2)

        assert correction1 is not None
        assert correction2 is not None
        assert "author-1" in correction1.target_file
        assert "author-2" in correction2.target_file

    def test_correction_object_structure(self, engine: CorrectionEngine) -> None:
        """Test that returned Correction has all required fields."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert hasattr(correction, "issue")
        assert hasattr(correction, "action")
        assert hasattr(correction, "target_file")
        assert hasattr(correction, "new_content")
        assert hasattr(correction, "old_content")
        assert hasattr(correction, "diff")
        assert hasattr(correction, "preview")
        assert hasattr(correction, "safety")
        assert hasattr(correction, "rationale")

    def test_engine_with_different_config_dirs(self, tmp_path: Path) -> None:
        """Test engine works with different config directories."""
        # Create two different config directories
        config_dir1 = tmp_path / "config" / "site1"
        config_dir1.mkdir(parents=True, exist_ok=True)

        config_dir2 = tmp_path / "config" / "site2"
        config_dir2.mkdir(parents=True, exist_ok=True)

        # Create site_config.yaml for both
        for config_dir in [config_dir1, config_dir2]:
            (config_dir / "site_config.yaml").write_text(
                "project_name: test\nlanguages:\n  - code: en"
            )

        engine1 = CorrectionEngine(config_dir=config_dir1, all_pages={}, languages=["en"])
        engine2 = CorrectionEngine(config_dir=config_dir2, all_pages={}, languages=["en"])

        assert engine1.config_dir == config_dir1
        assert engine2.config_dir == config_dir2

    def test_engine_preserves_all_pages_reference(
        self, engine: CorrectionEngine, all_pages: dict[str, dict[str, str]]
    ) -> None:
        """Test that engine preserves reference to all_pages."""
        assert engine.all_pages == all_pages
        assert "home" in engine.all_pages
        assert "blog" in engine.all_pages


class TestCorrectionEngineIntegration:
    """Integration tests for CorrectionEngine with real generators."""

    @pytest.fixture
    def full_config_dir(self, tmp_path: Path) -> Path:
        """Create full config directory with site_config.yaml.

        Args:
            tmp_path: Pytest temporary directory fixture

        Returns:
            Path to configured directory
        """
        config_dir = tmp_path / "config" / "integration-test"
        config_dir.mkdir(parents=True, exist_ok=True)

        site_config = """
project_name: integration-test
languages:
  - code: en
    name: English
  - code: hr
    name: Croatian
  - code: sl
    name: Slovenian
"""
        (config_dir / "site_config.yaml").write_text(site_config)

        return config_dir

    def test_full_workflow_ref002_author(self, full_config_dir: Path) -> None:
        """Test complete workflow: Issue → Engine → Generator → Correction."""
        all_pages = {"blog": {"page_id": "blog", "collection_type": "blog"}}
        engine = CorrectionEngine(
            config_dir=full_config_dir, all_pages=all_pages, languages=["en", "hr", "sl"]
        )

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'integration-test-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        # Verify complete correction
        assert correction is not None
        assert correction.action == "create_file"
        assert correction.target_file == "pages/authors-colllection/integration-test-author.yaml"
        assert correction.safety == "safe"
        assert correction.new_content is not None
        assert correction.diff is not None
        assert len(correction.diff) > 0

        # Verify multilingual content
        new_content = correction.new_content
        assert new_content is not None
        assert "en:" in new_content or "en: " in new_content
        assert "hr:" in new_content or "hr: " in new_content
        assert "sl:" in new_content or "sl: " in new_content

    def test_full_workflow_ref003_category(self, full_config_dir: Path) -> None:
        """Test complete workflow for category creation."""
        all_pages = {"blog": {"page_id": "blog", "collection_type": "blog"}}
        engine = CorrectionEngine(
            config_dir=full_config_dir, all_pages=all_pages, languages=["en", "hr", "sl"]
        )

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'integration-category' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="category",
        )

        correction = engine.propose_correction(issue)

        # Verify category correction
        assert correction is not None
        assert correction.action == "create_file"
        assert "category" in correction.target_file
        assert (
            "integration-category" in correction.target_file
            or "integration_category" in correction.target_file
        )
        assert correction.safety == "safe"

        # Verify category-specific content
        new_content = correction.new_content
        assert new_content is not None
        assert "category_archive" in new_content
        assert "category_data" in new_content

    def test_full_workflow_multiple_issue_types(self, full_config_dir: Path) -> None:
        """Test handling multiple different issue types."""
        all_pages = {"blog": {"page_id": "blog", "collection_type": "blog"}}
        engine = CorrectionEngine(
            config_dir=full_config_dir, all_pages=all_pages, languages=["en", "hr", "sl"]
        )

        issues = [
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF002",
                message="Referenced author 'author-1' does not exist",
                affected_file="pages/blog-colllection/post1.yaml",
                field_path="author",
            ),
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF003",
                message="Referenced category 'cat-1' does not exist",
                affected_file="pages/blog-colllection/post2.yaml",
                field_path="category",
            ),
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF002",
                message="Referenced author 'author-2' does not exist",
                affected_file="pages/blog-colllection/post3.yaml",
                field_path="author",
            ),
        ]

        corrections = [engine.propose_correction(issue) for issue in issues]

        # All corrections should be generated
        assert all(c is not None for c in corrections)
        assert len(corrections) == 3

        # Verify different target files
        target_files = [c.target_file for c in corrections if c]
        assert len(set(target_files)) == 3  # All unique

        # Verify correct types
        assert any("author-1" in tf for tf in target_files)
        assert any("author-2" in tf for tf in target_files)
        assert any("cat-1" in tf or "cat_1" in tf for tf in target_files)

    def test_all_corrections_are_valid(self, full_config_dir: Path) -> None:
        """Test that all generated corrections pass validation."""
        all_pages = {"blog": {"page_id": "blog", "collection_type": "blog"}}
        engine = CorrectionEngine(
            config_dir=full_config_dir, all_pages=all_pages, languages=["en", "hr", "sl"]
        )

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'valid-test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        # Validate correction structure
        assert correction is not None
        assert isinstance(correction, Correction)
        assert correction.action in ["create_file", "modify_file", "delete_file"]
        assert correction.safety in ["safe", "review", "dangerous"]
        assert isinstance(correction.target_file, str)
        assert len(correction.target_file) > 0
        assert isinstance(correction.preview, str)
        assert len(correction.preview) > 0
        assert isinstance(correction.rationale, str)
        assert len(correction.rationale) > 0
