"""Tests for DiffGenerator utility.

Tests the DiffGenerator's ability to create unified diffs for:
- New file creation (old_content=None)
- File modification (with context)
- File deletion (new_content="")
"""

import pytest

from src_py.precompiler.corrections.diff_generator import DiffGenerator


class TestDiffGenerator:
    """Test suite for DiffGenerator."""

    @pytest.fixture
    def diff_gen(self) -> DiffGenerator:
        """Create DiffGenerator instance.

        Returns:
            DiffGenerator instance
        """
        return DiffGenerator()

    def test_new_file_creation(self, diff_gen: DiffGenerator) -> None:
        """Test diff generation for new file creation (old_content=None)."""
        new_content = "page_id: home\ntitle:\n  en: Homepage\n"
        file_path = "pages/home.yaml"

        diff = diff_gen.generate_diff(
            old_content=None,
            new_content=new_content,
            file_path=file_path,
        )

        # Verify unified diff format
        assert "--- pages/home.yaml" in diff
        assert "+++ pages/home.yaml" in diff
        # All lines should be additions (+ prefix)
        assert "+page_id: home" in diff
        assert "+title:" in diff
        assert "+  en: Homepage" in diff
        # No deletions (- prefix)
        assert "\n-" not in diff

    def test_file_modification_with_context(self, diff_gen: DiffGenerator) -> None:
        """Test diff generation for file modification with context lines."""
        old_content = "page_id: home\ntitle:\n  en: Homepage\n"
        new_content = "page_id: home\ntitle:\n  en: Homepage\nmeta_description:\n  en: Welcome\n"
        file_path = "pages/home.yaml"

        diff = diff_gen.generate_diff(
            old_content=old_content,
            new_content=new_content,
            file_path=file_path,
            context_lines=3,
        )

        # Verify unified diff format
        assert "--- pages/home.yaml" in diff
        assert "+++ pages/home.yaml" in diff
        # Should show additions
        assert "+meta_description:" in diff
        assert "+  en: Welcome" in diff
        # Should include context (unchanged lines)
        assert " page_id: home" in diff or "page_id: home" in diff

    def test_file_deletion(self, diff_gen: DiffGenerator) -> None:
        """Test diff generation for file deletion (new_content='')."""
        old_content = "page_id: obsolete\ntitle:\n  en: Obsolete Page\n"
        new_content = ""
        file_path = "pages/obsolete.yaml"

        diff = diff_gen.generate_diff(
            old_content=old_content,
            new_content=new_content,
            file_path=file_path,
        )

        # Verify unified diff format
        assert "--- pages/obsolete.yaml" in diff
        assert "+++ pages/obsolete.yaml" in diff
        # All lines should be deletions (- prefix)
        assert "-page_id: obsolete" in diff
        assert "-title:" in diff
        assert "-  en: Obsolete Page" in diff
        # No additions
        lines = diff.split("\n")
        addition_lines = [
            line for line in lines if line.startswith("+") and not line.startswith("+++")
        ]
        assert len(addition_lines) == 0

    def test_unified_diff_format_headers(self, diff_gen: DiffGenerator) -> None:
        """Test that unified diff has correct headers."""
        old_content = "line1\n"
        new_content = "line1\nline2\n"
        file_path = "test.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        lines = diff.split("\n")
        # First two lines should be --- and +++
        assert lines[0].startswith("--- test.txt")
        assert lines[1].startswith("+++ test.txt")

    def test_unified_diff_format_chunk_header(self, diff_gen: DiffGenerator) -> None:
        """Test that diff includes @@ chunk headers."""
        old_content = "line1\nline2\nline3\n"
        new_content = "line1\nline2-modified\nline3\n"
        file_path = "test.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should have @@ chunk header
        assert "@@" in diff

    def test_context_lines_parameter(self, diff_gen: DiffGenerator) -> None:
        """Test that context_lines parameter controls context size."""
        old_content = "\n".join([f"line{i}" for i in range(1, 21)])  # 20 lines
        # Modify line 10
        new_lines = old_content.split("\n")
        new_lines[9] = "line10-modified"
        new_content = "\n".join(new_lines)
        file_path = "test.txt"

        # Test with 1 line of context
        diff_small = diff_gen.generate_diff(old_content, new_content, file_path, context_lines=1)

        # Test with 5 lines of context
        diff_large = diff_gen.generate_diff(old_content, new_content, file_path, context_lines=5)

        # Larger context should have more lines
        assert len(diff_large.split("\n")) > len(diff_small.split("\n"))

    def test_no_changes_empty_diff(self, diff_gen: DiffGenerator) -> None:
        """Test that identical content produces empty diff."""
        content = "page_id: home\ntitle:\n  en: Homepage\n"
        file_path = "pages/home.yaml"

        diff = diff_gen.generate_diff(
            old_content=content,
            new_content=content,
            file_path=file_path,
        )

        # No changes should produce empty diff
        assert diff == ""

    def test_multiline_yaml_content(self, diff_gen: DiffGenerator) -> None:
        """Test diff generation with realistic YAML content."""
        old_yaml = """page_id: home
type: regular
title:
  en: Homepage
slug:
  en: ""
"""

        new_yaml = """page_id: home
type: regular
title:
  en: Homepage
  hr: Početna
slug:
  en: ""
  hr: ""
meta_description:
  en: Welcome to our site
  hr: Dobrodošli
"""

        diff = diff_gen.generate_diff(old_yaml, new_yaml, "pages/home.yaml")

        # Verify additions are shown
        assert "+  hr: Početna" in diff
        assert "+  hr: " in diff
        assert "+meta_description:" in diff
        assert "+  en: Welcome to our site" in diff

    def test_diff_preserves_line_endings(self, diff_gen: DiffGenerator) -> None:
        """Test that diff handles different line endings correctly."""
        old_content = "line1\nline2\n"
        new_content = "line1\nline2-modified\n"
        file_path = "test.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should generate valid diff
        assert len(diff) > 0
        assert "line2-modified" in diff

    def test_empty_old_content_shows_all_additions(self, diff_gen: DiffGenerator) -> None:
        """Test that empty old content (new file) shows all lines as additions."""
        new_content = "line1\nline2\nline3\n"
        file_path = "new-file.txt"

        diff = diff_gen.generate_diff(None, new_content, file_path)

        # All lines should be additions
        assert "+line1" in diff
        assert "+line2" in diff
        assert "+line3" in diff

    def test_empty_new_content_shows_all_deletions(self, diff_gen: DiffGenerator) -> None:
        """Test that empty new content (deletion) shows all lines as deletions."""
        old_content = "line1\nline2\nline3\n"
        file_path = "deleted-file.txt"

        diff = diff_gen.generate_diff(old_content, "", file_path)

        # All lines should be deletions
        assert "-line1" in diff
        assert "-line2" in diff
        assert "-line3" in diff

    def test_file_path_in_diff_headers(self, diff_gen: DiffGenerator) -> None:
        """Test that file path appears in diff headers."""
        old_content = "old\n"
        new_content = "new\n"

        # Test with simple path
        diff1 = diff_gen.generate_diff(old_content, new_content, "test.txt")
        assert "test.txt" in diff1

        # Test with nested path
        diff2 = diff_gen.generate_diff(
            old_content, new_content, "pages/authors-colllection/author.yaml"
        )
        assert "pages/authors-colllection/author.yaml" in diff2

    def test_addition_and_deletion_in_same_diff(self, diff_gen: DiffGenerator) -> None:
        """Test diff with both additions and deletions."""
        old_content = "line1\nline2\nline3\n"
        new_content = "line1\nline2-modified\nline4\n"
        file_path = "test.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should have both additions and deletions
        assert "-line2" in diff or "-line3" in diff
        assert "+line2-modified" in diff or "+line4" in diff

    def test_large_file_diff(self, diff_gen: DiffGenerator) -> None:
        """Test diff generation with large files."""
        # Create large content
        old_lines = [f"line{i}" for i in range(1, 101)]  # 100 lines
        old_content = "\n".join(old_lines) + "\n"

        # Modify line 50
        new_lines = old_lines.copy()
        new_lines[49] = "line50-modified"
        new_content = "\n".join(new_lines) + "\n"

        diff = diff_gen.generate_diff(old_content, new_content, "large.txt")

        # Should generate valid diff
        assert len(diff) > 0
        assert "line50-modified" in diff
        # Should have context around the change
        assert "line49" in diff or "line51" in diff

    def test_special_characters_in_content(self, diff_gen: DiffGenerator) -> None:
        """Test diff with special characters."""
        old_content = "normal: value\n"
        new_content = "normal: value\nspecial: #@!$%^&*()\nunicode: čćžšđ\n"
        file_path = "special.yaml"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should handle special characters
        assert len(diff) > 0
        assert "+special:" in diff
        assert "+unicode:" in diff

    def test_whitespace_only_changes(self, diff_gen: DiffGenerator) -> None:
        """Test diff detects whitespace-only changes."""
        old_content = "line1\nline2\n"
        new_content = "line1\n  line2\n"  # Added indentation
        file_path = "whitespace.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should show whitespace changes
        assert len(diff) > 0
        assert "-line2" in diff
        assert "+  line2" in diff

    def test_default_context_lines(self, diff_gen: DiffGenerator) -> None:
        """Test that default context_lines is 3."""
        old_content = "\n".join([f"line{i}" for i in range(1, 11)])
        # Modify middle line
        new_content = old_content.replace("line5", "line5-modified")
        file_path = "test.txt"

        # Call without context_lines parameter (should default to 3)
        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should have context lines around the change
        assert "line4" in diff or "line6" in diff
        assert "line5-modified" in diff


class TestDiffGeneratorEdgeCases:
    """Test edge cases for DiffGenerator."""

    @pytest.fixture
    def diff_gen(self) -> DiffGenerator:
        """Create DiffGenerator instance."""
        return DiffGenerator()

    def test_single_line_file(self, diff_gen: DiffGenerator) -> None:
        """Test diff for single-line file."""
        old_content = "single line"
        new_content = "modified line"
        file_path = "single.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        assert "-single line" in diff
        assert "+modified line" in diff

    def test_file_with_no_trailing_newline(self, diff_gen: DiffGenerator) -> None:
        """Test diff with content lacking trailing newline."""
        old_content = "line1\nline2"  # No trailing newline
        new_content = "line1\nline2\nline3"
        file_path = "no-newline.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should still generate valid diff
        assert len(diff) > 0
        assert "+line3" in diff

    def test_zero_context_lines(self, diff_gen: DiffGenerator) -> None:
        """Test diff with zero context lines."""
        old_content = "line1\nline2\nline3\n"
        new_content = "line1\nline2-modified\nline3\n"
        file_path = "zero-context.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path, context_lines=0)

        # Should still show the change
        assert "-line2" in diff
        assert "+line2-modified" in diff

    def test_very_long_line(self, diff_gen: DiffGenerator) -> None:
        """Test diff with very long lines."""
        long_line = "x" * 1000
        old_content = f"short\n{long_line}\nshort\n"
        new_content = f"short\n{long_line}-modified\nshort\n"
        file_path = "long-line.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        # Should handle long lines
        assert len(diff) > 0
        assert "-" + long_line in diff
        assert "+" + long_line + "-modified" in diff

    def test_empty_file_to_content(self, diff_gen: DiffGenerator) -> None:
        """Test diff from empty file to content."""
        old_content = ""
        new_content = "new content\n"
        file_path = "empty-to-content.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        assert "+new content" in diff

    def test_content_to_empty_file(self, diff_gen: DiffGenerator) -> None:
        """Test diff from content to empty file."""
        old_content = "old content\n"
        new_content = ""
        file_path = "content-to-empty.txt"

        diff = diff_gen.generate_diff(old_content, new_content, file_path)

        assert "-old content" in diff
