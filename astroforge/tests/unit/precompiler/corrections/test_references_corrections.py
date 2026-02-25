"""Tests for references correction generator.

Tests the ReferencesCorrectionGenerator which creates missing pages
for broken references (authors, categories, regular pages).

Test Coverage:
- REF001: Missing referenced pages
- REF002: Broken author references
- REF003: Invalid category references
- Helper methods (extract ID, determine type, infer collection)
"""

from pathlib import Path

import pytest

from src_py.precompiler.corrections.generators.references import (
    ReferencesCorrectionGenerator,
)
from src_py.precompiler.rules.base import Issue


class TestReferencesCorrectionGenerator:
    """Test suite for ReferencesCorrectionGenerator."""

    @pytest.fixture
    def generator(self, tmp_path: Path) -> ReferencesCorrectionGenerator:
        """Create a generator instance with temp directory.

        Args:
            tmp_path: Pytest temporary directory fixture

        Returns:
            Configured ReferencesCorrectionGenerator instance
        """
        config_dir = tmp_path / "config" / "test-site"
        config_dir.mkdir(parents=True, exist_ok=True)

        # Create mock site_config.yaml
        site_config_content = """
project_name: test-site
site_domain: https://example.com
site_name: Test Site
author: Test Author
languages:
  - code: en
    name: English
    og_locale: en_US
  - code: hr
    name: Hrvatski
    og_locale: hr_HR
"""
        (config_dir / "site_config.yaml").write_text(site_config_content)

        all_pages = {
            "home": {"page_id": "home", "type": "regular"},
            "blog": {"page_id": "blog", "type": "collection", "collection_type": "blog"},
        }

        return ReferencesCorrectionGenerator(config_dir=config_dir, all_pages=all_pages)

    def test_generate_correction_ref001(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test correction generation for REF001 (missing reference)."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Referenced author 'john-doe' does not exist",
            affected_file="pages/blog-colllection/my-post.yaml",
            field_path="author",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.action == "create_file"
        assert correction.target_file == "pages/authors-colllection/john-doe.yaml"
        assert correction.safety == "safe"
        assert "john-doe" in correction.preview
        assert correction.new_content is not None
        assert "page_id: john_doe" in correction.new_content
        assert correction.old_content is None

    def test_generate_correction_ref002(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test correction generation for REF002 (broken author reference)."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'jane-smith' does not exist",
            affected_file="pages/blog-colllection/my-post.yaml",
            field_path="author",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.action == "create_file"
        assert correction.target_file == "pages/authors-colllection/jane-smith.yaml"
        assert correction.safety == "safe"
        assert "jane-smith" in correction.preview
        assert "bio template" in correction.preview
        assert correction.new_content is not None
        # Author pages should have bio and social fields
        assert "author_data" in correction.new_content
        assert "bio" in correction.new_content
        assert "social" in correction.new_content

    def test_generate_correction_ref003(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test correction generation for REF003 (invalid category reference)."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'tutorials' does not exist",
            affected_file="pages/blog-colllection/my-post.yaml",
            field_path="category",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.action == "create_file"
        # Category pages are in pages/ folder with collection prefix
        assert correction.target_file == "pages/blog_category_tutorials.yaml"
        assert correction.safety == "safe"
        assert "tutorials" in correction.preview
        assert "blog" in correction.preview
        assert correction.new_content is not None
        # Category pages should have category_data
        assert "category_archive" in correction.new_content
        assert "category_data" in correction.new_content

    def test_generate_correction_unknown_rule(
        self, generator: ReferencesCorrectionGenerator
    ) -> None:
        """Test that unknown rule IDs return None."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF999",
            message="Unknown issue",
            affected_file="pages/test.yaml",
            field_path=None,
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_extract_reference_id(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test extracting reference ID from various message formats."""
        # Standard format
        msg1 = "Referenced author 'john-doe' does not exist"
        assert generator._extract_reference_id(msg1) == "john-doe"

        # Category format
        msg2 = "Referenced category 'web-development' does not exist"
        assert generator._extract_reference_id(msg2) == "web-development"

        # Multiple words in quotes
        msg3 = "Referenced page 'about-us' does not exist"
        assert generator._extract_reference_id(msg3) == "about-us"

    def test_determine_reference_type(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test determining reference type from field path."""
        assert generator._determine_reference_type("author") == "author"
        assert generator._determine_reference_type("category") == "category"
        assert generator._determine_reference_type("categories") == "category"
        assert generator._determine_reference_type("related") == "regular"
        assert generator._determine_reference_type("tags") == "regular"
        assert generator._determine_reference_type(None) == "regular"

    def test_infer_collection_from_path(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test inferring collection ID from file path."""
        path1 = "pages/blog-colllection/my-post.yaml"
        assert generator._infer_collection_from_path(path1) == "blog"

        path2 = "pages/portfolio-colllection/project-1.yaml"
        assert generator._infer_collection_from_path(path2) == "portfolio"

        # Non-collection path
        path3 = "pages/home.yaml"
        assert generator._infer_collection_from_path(path3) == "unknown"

    def test_get_site_languages(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test extracting languages from site_config.yaml."""
        languages = generator._get_site_languages()

        assert isinstance(languages, list)
        assert "en" in languages
        assert "hr" in languages
        assert len(languages) == 2

    def test_get_site_languages_fallback(self, tmp_path: Path) -> None:
        """Test language extraction fallback when site_config.yaml is missing."""
        config_dir = tmp_path / "config" / "fallback-test"
        config_dir.mkdir(parents=True, exist_ok=True)

        generator = ReferencesCorrectionGenerator(config_dir=config_dir, all_pages={})

        languages = generator._get_site_languages()

        # Should fallback to English
        assert languages == ["en"]

    def test_diff_generation_for_new_file(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test that diff is generated correctly for new files."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'test-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.diff is not None
        assert len(correction.diff) > 0
        # Diff should show file path
        assert "authors-colllection/test-author.yaml" in correction.diff

    def test_multilingual_content_generation(
        self, generator: ReferencesCorrectionGenerator
    ) -> None:
        """Test that generated content includes all site languages."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'multilang-author' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.new_content is not None

        # Check both languages are present in generated YAML
        assert "en:" in correction.new_content or "en: " in correction.new_content
        assert "hr:" in correction.new_content or "hr: " in correction.new_content

    def test_rationale_explains_correction(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test that rationale provides clear explanation."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF002",
            message="Referenced author 'expert' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="author",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.rationale is not None
        # Rationale should mention the author ID and the issue
        assert "expert" in correction.rationale.lower()
        assert "author" in correction.rationale.lower()


class TestReferenceTypeDetection:
    """Test reference type detection logic."""

    @pytest.fixture
    def generator(self, tmp_path: Path) -> ReferencesCorrectionGenerator:
        """Create minimal generator for type detection tests."""
        config_dir = tmp_path / "config" / "test"
        config_dir.mkdir(parents=True, exist_ok=True)
        return ReferencesCorrectionGenerator(config_dir=config_dir, all_pages={})

    def test_author_type_detection_variants(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test various author field path formats."""
        assert generator._determine_reference_type("author") == "author"
        assert generator._determine_reference_type("Author") == "author"
        assert generator._determine_reference_type("post_author") == "author"
        assert generator._determine_reference_type("article.author") == "author"

    def test_category_type_detection_variants(
        self, generator: ReferencesCorrectionGenerator
    ) -> None:
        """Test various category field path formats."""
        assert generator._determine_reference_type("category") == "category"
        assert generator._determine_reference_type("categories") == "category"
        assert generator._determine_reference_type("Category") == "category"
        assert generator._determine_reference_type("post.categories") == "category"

    def test_regular_type_as_default(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test that unknown fields default to regular type."""
        assert generator._determine_reference_type("related") == "regular"
        assert generator._determine_reference_type("custom_field") == "regular"
        assert generator._determine_reference_type("unknown") == "regular"


class TestCategoryFolderInference:
    """Test category folder inference logic."""

    @pytest.fixture
    def generator(self, tmp_path: Path) -> ReferencesCorrectionGenerator:
        """Create minimal generator for folder inference tests."""
        config_dir = tmp_path / "config" / "test"
        config_dir.mkdir(parents=True, exist_ok=True)
        return ReferencesCorrectionGenerator(config_dir=config_dir, all_pages={})

    def test_category_folder_always_pages(self, generator: ReferencesCorrectionGenerator) -> None:
        """Test that categories always go in pages/ folder."""
        issue = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF003",
            message="Referenced category 'test' does not exist",
            affected_file="pages/blog-colllection/post.yaml",
            field_path="category",
        )

        folder = generator._infer_category_folder(issue)

        # Categories are always in pages/ folder (not in collection folders)
        assert folder == "pages"
