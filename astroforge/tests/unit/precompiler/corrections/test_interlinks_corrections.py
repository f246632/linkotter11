"""Tests for interlinks correction generator.

Tests the InterlinksCorrectionGenerator which fixes:
- LINK001: Broken internal links
- LINK002: External links missing attributes
- LINK003: Broken anchor links
"""

from pathlib import Path

import pytest

from src_py.precompiler.corrections.generators.interlinks import (
    InterlinksCorrectionGenerator,
)
from src_py.precompiler.rules.base import Issue


class TestInterlinksCorrectionGenerator:
    """Test suite for InterlinksCorrectionGenerator."""

    @pytest.fixture
    def config_dir(self, tmp_path: Path) -> Path:
        """Create temporary config directory with test files.

        Args:
            tmp_path: Pytest temporary directory fixture

        Returns:
            Path to temporary config directory
        """
        config_dir = tmp_path / "config" / "test-site"
        config_dir.mkdir(parents=True, exist_ok=True)

        pages_dir = config_dir / "pages"
        pages_dir.mkdir(exist_ok=True)

        return config_dir

    @pytest.fixture
    def all_pages(self) -> dict[str, dict[str, object]]:
        """Create mock pages dictionary with valid URLs.

        Returns:
            Dictionary of page configurations
        """
        return {
            "home": {
                "page_id": "home",
                "slug": {"en": "", "hr": ""},
            },
            "about": {
                "page_id": "about",
                "slug": {"en": "about", "hr": "o-nama"},
            },
            "blog": {
                "page_id": "blog",
                "slug": {"en": "blog", "hr": "blog"},
            },
        }

    @pytest.fixture
    def generator(
        self, config_dir: Path, all_pages: dict[str, dict[str, object]]
    ) -> InterlinksCorrectionGenerator:
        """Create generator instance.

        Args:
            config_dir: Temporary config directory
            all_pages: Mock pages dictionary

        Returns:
            Configured InterlinksCorrectionGenerator instance
        """
        return InterlinksCorrectionGenerator(config_dir=config_dir, all_pages=all_pages)

    def test_generate_correction_link001(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test correction for LINK001 (broken internal link)."""
        # Create test file with broken link
        test_file = config_dir / "pages" / "home.yaml"
        test_content = """page_id: home
title:
  en: Home
sections:
  - type: cta
    cta:
      href: "/broken-page/"
      text:
        en: Click here
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK001",
            message="Internal link '/broken-page/' points to non-existent page",
            affected_file="pages/home.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.action == "modify_file"
        assert correction.safety == "review"
        new_content = correction.new_content
        assert new_content is not None
        assert "FIXME" in new_content
        assert "broken-page" in correction.preview

    def test_generate_correction_link002(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test correction for LINK002 (missing external link attributes)."""
        # Create test file with external link missing rel
        test_file = config_dir / "pages" / "home.yaml"
        test_content = """page_id: home
title:
  en: Home
sections:
  - type: cta
    cta:
      href: "https://example.com"
      target: "_blank"
      text:
        en: External Link
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="External link missing rel='noopener'",
            affected_file="pages/home.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.action == "modify_file"
        assert correction.safety == "safe"
        assert "noopener" in correction.preview
        assert correction.new_content is not None
        # Should have rel: noopener in the new content
        new_content = correction.new_content
        assert new_content is not None
        assert "rel:" in new_content

    def test_generate_correction_link003(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test correction for LINK003 (broken anchor link)."""
        # Create test file with broken anchor
        test_file = config_dir / "pages" / "home.yaml"
        test_content = """page_id: home
title:
  en: Home
sections:
  - type: cta
    cta:
      href: "#missing-section"
      text:
        en: Jump to section
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK003",
            message="Anchor link '#missing-section' points to non-existent section",
            affected_file="pages/home.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.action == "modify_file"
        assert correction.safety == "review"
        assert "missing-section" in correction.preview
        new_content = correction.new_content
        assert new_content is not None
        assert "FIXME" in new_content

    def test_generate_correction_unknown_rule(
        self, generator: InterlinksCorrectionGenerator
    ) -> None:
        """Test that unknown rule IDs return None."""
        issue = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK999",
            message="Unknown issue",
            affected_file="pages/test.yaml",
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_link002_adds_rel_when_missing(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test LINK002 adds rel field when it doesn't exist."""
        test_file = config_dir / "pages" / "test.yaml"
        test_content = """page_id: test
sections:
  - type: cta
    cta:
      href: "https://external.com"
      target: "_blank"
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel='noopener'",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        new_content = correction.new_content
        assert new_content is not None
        assert "rel: noopener" in new_content

    def test_link002_appends_to_existing_rel(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test LINK002 appends noopener to existing rel value."""
        test_file = config_dir / "pages" / "test.yaml"
        test_content = """page_id: test
sections:
  - type: cta
    cta:
      href: "https://external.com"
      target: "_blank"
      rel: "external"
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing noopener in rel",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        # Should append noopener to existing rel
        new_content = correction.new_content
        assert new_content is not None
        assert "external noopener" in new_content

    def test_link001_suggests_valid_urls(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test LINK001 includes valid URL suggestions."""
        test_file = config_dir / "pages" / "test.yaml"
        test_content = """page_id: test
sections:
  - type: cta
    cta:
      href: "/invalid/"
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK001",
            message="Internal link '/invalid/' points to non-existent page",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        # Should include valid URLs in the comment
        new_content = correction.new_content
        assert new_content is not None
        assert "/about/" in new_content or "/blog/" in new_content

    def test_link001_file_not_found_returns_none(
        self, generator: InterlinksCorrectionGenerator
    ) -> None:
        """Test LINK001 returns None if file doesn't exist."""
        issue = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK001",
            message="Broken link",
            affected_file="pages/nonexistent.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_link002_file_not_found_returns_none(
        self, generator: InterlinksCorrectionGenerator
    ) -> None:
        """Test LINK002 returns None if file doesn't exist."""
        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel",
            affected_file="pages/nonexistent.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_link003_file_not_found_returns_none(
        self, generator: InterlinksCorrectionGenerator
    ) -> None:
        """Test LINK003 returns None if file doesn't exist."""
        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK003",
            message="Broken anchor",
            affected_file="pages/nonexistent.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_diff_generation(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test that diffs are generated correctly."""
        test_file = config_dir / "pages" / "test.yaml"
        test_content = """page_id: test
sections:
  - type: cta
    cta:
      href: "https://external.com"
      target: "_blank"
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        assert correction.diff is not None
        assert len(correction.diff) > 0
        assert "pages/test.yaml" in correction.diff

    def test_safety_levels(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test that safety levels are appropriate for each rule."""
        test_file = config_dir / "pages" / "test.yaml"
        test_content = """page_id: test
sections:
  - type: cta
    cta:
      href: "/broken/"
"""
        test_file.write_text(test_content)

        # LINK001 should be "review" (user needs to verify fix)
        issue1 = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK001",
            message="Broken link '/broken/'",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )
        correction1 = generator.generate_correction(issue1)
        assert correction1 is not None
        assert correction1.safety == "review"

        # LINK002 should be "safe" (security fix, no side effects)
        test_content2 = """page_id: test
sections:
  - type: cta
    cta:
      href: "https://external.com"
      target: "_blank"
"""
        test_file.write_text(test_content2)

        issue2 = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.rel",
        )
        correction2 = generator.generate_correction(issue2)
        assert correction2 is not None
        assert correction2.safety == "safe"

        # LINK003 should be "review" (needs manual verification)
        test_content3 = """page_id: test
sections:
  - type: cta
    cta:
      href: "#anchor"
"""
        test_file.write_text(test_content3)

        issue3 = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK003",
            message="Broken anchor '#anchor'",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )
        correction3 = generator.generate_correction(issue3)
        assert correction3 is not None
        assert correction3.safety == "review"

    def test_rationale_is_clear(
        self, generator: InterlinksCorrectionGenerator, config_dir: Path
    ) -> None:
        """Test that rationale provides clear explanation."""
        test_file = config_dir / "pages" / "test.yaml"
        test_content = """page_id: test
sections:
  - type: cta
    cta:
      href: "https://external.com"
      target: "_blank"
"""
        test_file.write_text(test_content)

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is not None
        rationale = correction.rationale
        assert rationale is not None
        # Should mention security and window.opener
        assert "security" in rationale.lower()
        assert "noopener" in rationale.lower()


class TestInterlinksCorrectionGeneratorEdgeCases:
    """Test edge cases for InterlinksCorrectionGenerator."""

    @pytest.fixture
    def generator(self, tmp_path: Path) -> InterlinksCorrectionGenerator:
        """Create minimal generator for edge case tests."""
        config_dir = tmp_path / "config" / "test"
        config_dir.mkdir(parents=True, exist_ok=True)
        (config_dir / "pages").mkdir(exist_ok=True)

        all_pages = {"home": {"page_id": "home", "slug": {"en": ""}}}

        return InterlinksCorrectionGenerator(config_dir=config_dir, all_pages=all_pages)

    def test_link001_no_url_in_message(
        self, generator: InterlinksCorrectionGenerator, tmp_path: Path
    ) -> None:
        """Test LINK001 handles message without URL gracefully."""
        config_dir = tmp_path / "config" / "test"
        test_file = config_dir / "pages" / "test.yaml"
        test_file.write_text("page_id: test\n")

        issue = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK001",
            message="Broken link with no URL in message",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        # Should return None if can't extract URL
        assert correction is None

    def test_link003_no_anchor_in_message(
        self, generator: InterlinksCorrectionGenerator, tmp_path: Path
    ) -> None:
        """Test LINK003 handles message without anchor gracefully."""
        config_dir = tmp_path / "config" / "test"
        test_file = config_dir / "pages" / "test.yaml"
        test_file.write_text("page_id: test\n")

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK003",
            message="Broken anchor with no anchor ID in message",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        # Should return None if can't extract anchor
        assert correction is None

    def test_link002_invalid_yaml_returns_none(
        self, generator: InterlinksCorrectionGenerator, tmp_path: Path
    ) -> None:
        """Test LINK002 returns None for invalid YAML files."""
        config_dir = tmp_path / "config" / "test"
        test_file = config_dir / "pages" / "invalid.yaml"
        test_file.write_text("invalid: yaml: content: ::::")

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel",
            affected_file="pages/invalid.yaml",
            field_path="sections[0].cta.rel",
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_link002_missing_field_path(
        self, generator: InterlinksCorrectionGenerator, tmp_path: Path
    ) -> None:
        """Test LINK002 returns None if field_path is missing."""
        config_dir = tmp_path / "config" / "test"
        test_file = config_dir / "pages" / "test.yaml"
        test_file.write_text("page_id: test\n")

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK002",
            message="Missing rel",
            affected_file="pages/test.yaml",
            field_path=None,
        )

        correction = generator.generate_correction(issue)

        assert correction is None

    def test_link001_href_not_found_in_file(
        self, generator: InterlinksCorrectionGenerator, tmp_path: Path
    ) -> None:
        """Test LINK001 returns None if href not found in file."""
        config_dir = tmp_path / "config" / "test"
        test_file = config_dir / "pages" / "test.yaml"
        test_file.write_text("page_id: test\ntitle:\n  en: Test\n")

        issue = Issue(
            severity="ERROR",
            category="Interlinks",
            rule_id="LINK001",
            message="Internal link '/not-in-file/' is broken",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        # Should return None if can't find the href to modify
        assert correction is None

    def test_link003_anchor_not_found_in_file(
        self, generator: InterlinksCorrectionGenerator, tmp_path: Path
    ) -> None:
        """Test LINK003 returns None if anchor not found in file."""
        config_dir = tmp_path / "config" / "test"
        test_file = config_dir / "pages" / "test.yaml"
        test_file.write_text("page_id: test\ntitle:\n  en: Test\n")

        issue = Issue(
            severity="WARNING",
            category="Interlinks",
            rule_id="LINK003",
            message="Anchor '#not-in-file' is broken",
            affected_file="pages/test.yaml",
            field_path="sections[0].cta.href",
        )

        correction = generator.generate_correction(issue)

        # Should return None if can't find the anchor to modify
        assert correction is None
