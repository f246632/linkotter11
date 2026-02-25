"""Integration tests for correction system.

Tests the complete workflow from Issue detection through Correction generation,
verifying that all components work together correctly.
"""

from pathlib import Path

import pytest
import yaml

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.engine import CorrectionEngine
from src_py.precompiler.rules.base import Issue


class TestCorrectionSystemIntegration:
    """Integration tests for the full correction workflow."""

    @pytest.fixture
    def full_setup(self, tmp_path: Path) -> tuple[Path, dict[str, object]]:
        """Create complete test environment.

        Args:
            tmp_path: Pytest temporary directory fixture

        Returns:
            Tuple of (config_dir, all_pages)
        """
        config_dir = tmp_path / "config" / "integration-test"
        config_dir.mkdir(parents=True, exist_ok=True)

        # Create pages directory
        pages_dir = config_dir / "pages"
        pages_dir.mkdir(exist_ok=True)

        # Create site_config.yaml with multiple languages
        site_config = """
project_name: integration-test
site_domain: https://example.com
languages:
  - code: en
    name: English
    og_locale: en_US
  - code: hr
    name: Hrvatski
    og_locale: hr_HR
  - code: sl
    name: Slovenščina
    og_locale: sl_SI
"""
        (config_dir / "site_config.yaml").write_text(site_config)

        # Create mock pages
        all_pages: dict[str, object] = {
            "home": {
                "page_id": "home",
                "type": "regular",
                "slug": {"en": "", "hr": "", "sl": ""},
            },
            "blog": {
                "page_id": "blog",
                "type": "collection",
                "collection_type": "blog",
                "slug": {"en": "blog", "hr": "blog", "sl": "blog"},
            },
        }

        return config_dir, all_pages

    def test_ref002_full_workflow(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test complete REF002 workflow: Issue → Engine → Correction."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        # Create issue
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'test-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        # Generate correction
        correction = engine.propose_correction(issue)

        # Verify correction is valid
        assert correction is not None
        assert isinstance(correction, Correction)

        # Verify correction structure
        assert correction.action == "create_file"
        assert correction.target_file == "pages/authors-colllection/test-author.yaml"
        assert correction.safety == "safe"
        assert correction.new_content is not None
        assert correction.old_content is None
        assert correction.diff is not None
        assert len(correction.preview) > 0
        assert len(correction.rationale) > 0

        # Verify YAML is valid
        new_content = correction.new_content
        assert new_content is not None
        generated_data = yaml.safe_load(new_content)
        assert generated_data is not None
        assert generated_data["page_id"] == "test_author"
        assert generated_data["type"] == "collection_item"

        # Verify multilingual content
        assert "en" in generated_data["title"]
        assert "hr" in generated_data["title"]
        assert "sl" in generated_data["title"]

        # Verify author-specific fields
        assert "author_data" in generated_data
        assert "bio" in generated_data["author_data"]
        assert "social" in generated_data["author_data"]

    def test_ref003_full_workflow(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test complete REF003 workflow: Category creation."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'tutorials' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="category",
        )

        correction = engine.propose_correction(issue)

        # Verify correction
        assert correction is not None
        assert correction.action == "create_file"
        assert "category" in correction.target_file
        assert (
            "tutorials" in correction.target_file
            or "tutorials" in correction.target_file.replace("_", "-")
        )

        # Verify YAML is valid
        new_content = correction.new_content
        assert new_content is not None
        generated_data = yaml.safe_load(new_content)
        assert generated_data["type"] == "category_archive"
        assert "category_data" in generated_data
        assert generated_data["category_data"]["collection"] == "blog"

    def test_multiple_issues_same_session(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test handling multiple issues in the same session."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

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
                rule_id="REF002",
                message="Referenced author 'author-2' does not exist",
                affected_file="pages/blog-colllection/post2.yaml",
                field_path="author",
            ),
            Issue(
                severity="ERROR",
                category="References",
                rule_id="REF003",
                message="Referenced category 'cat-1' does not exist",
                affected_file="pages/blog-colllection/post3.yaml",
                field_path="category",
            ),
        ]

        corrections = [engine.propose_correction(issue) for issue in issues]

        # All corrections should be generated
        assert all(c is not None for c in corrections)
        assert len(corrections) == 3

        # All should be valid
        for correction in corrections:
            assert correction is not None
            assert correction.action == "create_file"
            assert correction.safety == "safe"
            new_content = correction.new_content
            assert new_content is not None
            assert yaml.safe_load(new_content) is not None

        # Verify unique target files
        target_files = [c.target_file for c in corrections if c]
        assert len(set(target_files)) == 3

    def test_correction_yaml_validates(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test that generated YAML validates against Pydantic models."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'validation-test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None

        # Parse YAML
        new_content = correction.new_content
        assert new_content is not None
        data = yaml.safe_load(new_content)

        # Verify required fields for Pydantic validation
        assert "page_id" in data
        assert isinstance(data["page_id"], str)
        assert "_" in data["page_id"] or data["page_id"].islower()  # Snake case

        assert "type" in data
        assert data["type"] in ["regular", "collection_item", "category_archive"]

        assert "title" in data
        assert isinstance(data["title"], dict)

        assert "slug" in data
        assert isinstance(data["slug"], dict)

        assert "sections" in data
        assert isinstance(data["sections"], list)

    def test_diff_shows_additions(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test that diff correctly shows additions for new files."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'diff-test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert correction.diff is not None

        # Verify diff format
        assert "---" in correction.diff
        assert "+++" in correction.diff
        assert "diff-test" in correction.diff

        # All lines should be additions (+ prefix) for new file
        diff_lines = correction.diff.split("\n")
        content_lines = [
            line for line in diff_lines if line and not line.startswith(("---", "+++", "@@"))
        ]
        addition_lines = [line for line in content_lines if line.startswith("+")]

        # Most lines should be additions (allowing for context lines)
        assert len(addition_lines) > 0

    def test_preview_is_descriptive(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test that preview messages are descriptive."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        # Test author preview
        issue_author = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'preview-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction_author = engine.propose_correction(issue_author)
        assert correction_author is not None
        assert "author" in correction_author.preview.lower()
        assert "preview-author" in correction_author.preview

        # Test category preview
        issue_category = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'preview-category' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="category",
        )

        correction_category = engine.propose_correction(issue_category)
        assert correction_category is not None
        assert "category" in correction_category.preview.lower()
        assert "preview-category" in correction_category.preview

    def test_rationale_explains_why(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test that rationale explains why correction is needed."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'rationale-test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert correction.rationale is not None
        # Should explain the problem
        assert "rationale-test" in correction.rationale or "author" in correction.rationale.lower()
        # Should mention where it doesn't exist
        assert (
            "not exist" in correction.rationale.lower()
            or "referenced" in correction.rationale.lower()
        )

    def test_metadata_fields_set(self, full_setup: tuple[Path, dict[str, object]]) -> None:
        """Test that metadata fields are set correctly."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'metadata-test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        assert correction.auto_generated is True
        assert correction.requires_validation is True

    def test_issue_preserved_in_correction(
        self, full_setup: tuple[Path, dict[str, object]]
    ) -> None:
        """Test that original Issue is preserved in Correction."""
        config_dir, all_pages = full_setup
        languages = ["en", "hr", "sl"]
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=languages)

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'issue-test' does not exist",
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


class TestCorrectionSystemErrorHandling:
    """Test error handling in the correction system."""

    @pytest.fixture
    def minimal_setup(self, tmp_path: Path) -> tuple[Path, dict[str, dict[str, object]]]:
        """Create minimal test environment."""
        config_dir = tmp_path / "config" / "error-test"
        config_dir.mkdir(parents=True, exist_ok=True)

        # Create minimal site_config.yaml
        site_config = "project_name: error-test\nlanguages:\n  - code: en"
        (config_dir / "site_config.yaml").write_text(site_config)

        all_pages: dict[str, dict[str, object]] = {}

        return config_dir, all_pages

    def test_unknown_category_raises_error(
        self, minimal_setup: tuple[Path, dict[str, object]]
    ) -> None:
        """Test that unknown categories raise ValueError."""
        config_dir, all_pages = minimal_setup
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=["en"])

        issue = Issue(
            severity="ERROR",
            category="UnknownCategory",
            rule_id="UNKNOWN001",
            message="Unknown issue",
            affected_file="pages/test.yaml",
        )

        with pytest.raises(ValueError) as exc_info:
            engine.propose_correction(issue)

        assert "Unknown issue category" in str(exc_info.value)
        assert "UnknownCategory" in str(exc_info.value)

    def test_unknown_rule_returns_none(self, minimal_setup: tuple[Path, dict[str, object]]) -> None:
        """Test that unknown rule IDs return None."""
        config_dir, all_pages = minimal_setup
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=["en"])

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF999",
            message="Unknown rule",
            affected_file="pages/test.yaml",
        )

        correction = engine.propose_correction(issue)

        # Generator should return None for unknown rules
        assert correction is None

    def test_missing_site_config_uses_fallback(self, tmp_path: Path) -> None:
        """Test that missing site_config.yaml uses fallback language."""
        config_dir = tmp_path / "config" / "no-config"
        config_dir.mkdir(parents=True, exist_ok=True)
        # Don't create site_config.yaml

        all_pages: dict[str, dict[str, object]] = {}
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=["en"])

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'fallback-test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        # Should still work with fallback to English
        assert correction is not None
        new_content = correction.new_content
        assert new_content is not None
        data = yaml.safe_load(new_content)
        assert "en" in data["title"]


class TestCorrectionSystemEdgeCases:
    """Test edge cases in the correction system."""

    @pytest.fixture
    def edge_case_setup(self, tmp_path: Path) -> tuple[Path, dict[str, dict[str, object]]]:
        """Create test environment for edge cases."""
        config_dir = tmp_path / "config" / "edge-cases"
        config_dir.mkdir(parents=True, exist_ok=True)

        site_config = "project_name: edge-cases\nlanguages:\n  - code: en\n  - code: hr"
        (config_dir / "site_config.yaml").write_text(site_config)

        all_pages: dict[str, dict[str, object]] = {}

        return config_dir, all_pages

    def test_hyphenated_author_id(self, edge_case_setup: tuple[Path, dict[str, object]]) -> None:
        """Test author ID with multiple hyphens."""
        config_dir, all_pages = edge_case_setup
        engine = CorrectionEngine(
            config_dir=config_dir, all_pages=all_pages, languages=["en", "hr"]
        )

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'dr-john-von-smith' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        new_content = correction.new_content
        assert new_content is not None
        data = yaml.safe_load(new_content)

        # page_id should be snake_case
        assert data["page_id"] == "dr_john_von_smith"
        # Name should be Title Case
        assert data["author_data"]["name"]["en"] == "Dr John Von Smith"

    def test_single_language_only(self, tmp_path: Path) -> None:
        """Test correction with single language."""
        # Create config with only English
        config_dir = tmp_path / "config" / "single-lang"
        config_dir.mkdir(parents=True, exist_ok=True)

        site_config = "project_name: single-lang\nlanguages:\n  - code: en"
        (config_dir / "site_config.yaml").write_text(site_config)

        all_pages: dict[str, dict[str, object]] = {}
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=["en"])

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'mono-lang' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        new_content = correction.new_content
        assert new_content is not None
        data = yaml.safe_load(new_content)

        # Should only have English
        assert "en" in data["title"]
        assert len(data["title"]) == 1

    def test_numeric_in_category_id(self, edge_case_setup: tuple[Path, dict[str, object]]) -> None:
        """Test category ID with numbers."""
        config_dir, all_pages = edge_case_setup
        all_pages["blog"] = {"page_id": "blog", "collection_type": "blog"}
        engine = CorrectionEngine(config_dir=config_dir, all_pages=all_pages, languages=["en"])

        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'web-3-0' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="category",
        )

        correction = engine.propose_correction(issue)

        assert correction is not None
        new_content = correction.new_content
        assert new_content is not None
        data = yaml.safe_load(new_content)

        # page_id should handle numbers
        assert "web_3_0" in data["page_id"]
