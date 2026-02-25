"""Tests for secure path handling utilities."""

from pathlib import Path

import pytest

from src_py.exceptions import SecurityError
from src_py.security.path_utils import (
    is_safe_path,
    safe_path_join,
    validate_filename,
)


class TestSafePathJoin:
    """Tests for safe_path_join function."""

    def test_safe_join_normal_path(self, tmp_path: Path):
        """Test joining safe paths."""
        base = tmp_path / "config"
        base.mkdir()

        result = safe_path_join(base, "site.yaml")
        assert result == base / "site.yaml"

    def test_safe_join_nested_path(self, tmp_path: Path):
        """Test joining nested safe paths."""
        base = tmp_path / "config"
        base.mkdir()

        result = safe_path_join(base, "tejl-agency/site.yaml")
        assert result == base / "tejl-agency" / "site.yaml"

    def test_blocks_parent_directory_traversal(self, tmp_path: Path):
        """Test that .. traversal is blocked."""
        base = tmp_path / "config"
        base.mkdir()

        with pytest.raises(SecurityError, match="Path traversal detected"):
            safe_path_join(base, "../../../etc/passwd")

    def test_blocks_absolute_path_injection(self, tmp_path: Path):
        """Test that absolute paths are blocked."""
        base = tmp_path / "config"
        base.mkdir()

        with pytest.raises(SecurityError, match="Path traversal detected"):
            safe_path_join(base, "/etc/passwd")

    def test_blocks_subtle_traversal(self, tmp_path: Path):
        """Test blocking subtle traversal attempts."""
        base = tmp_path / "config"
        base.mkdir()

        with pytest.raises(SecurityError, match="Path traversal detected"):
            safe_path_join(base, "subdir/../../../../../../etc/passwd")

    def test_requires_absolute_base(self):
        """Test that base path must be absolute."""
        with pytest.raises(ValueError, match="Base path must be absolute"):
            safe_path_join(Path("relative/path"), "file.txt")

    def test_allows_safe_subdirectories(self, tmp_path: Path):
        """Test that legitimate subdirectories work."""
        base = tmp_path / "config"
        base.mkdir()

        result = safe_path_join(base, "a/b/c/d/file.yaml")
        assert result == base / "a" / "b" / "c" / "d" / "file.yaml"


class TestValidateFilename:
    """Tests for validate_filename function."""

    def test_valid_simple_filename(self):
        """Test valid simple filename."""
        assert validate_filename("site.yaml") == "site.yaml"

    def test_valid_filename_with_dashes(self):
        """Test filename with dashes and underscores."""
        assert validate_filename("my-site_config.yaml") == "my-site_config.yaml"

    def test_blocks_path_separator_slash(self):
        """Test blocking forward slash."""
        with pytest.raises(ValueError, match="path separators"):
            validate_filename("path/to/file.txt")

    def test_blocks_path_separator_backslash(self):
        """Test blocking backslash."""
        with pytest.raises(ValueError, match="path separators"):
            validate_filename("path\\to\\file.txt")

    def test_blocks_null_bytes(self):
        """Test blocking null byte injection."""
        with pytest.raises(ValueError, match="null bytes"):
            validate_filename("file\x00.txt")

    def test_blocks_dot_traversal(self):
        """Test blocking . and .. filenames."""
        with pytest.raises(ValueError, match="cannot be"):
            validate_filename(".")

        with pytest.raises(ValueError, match="cannot be"):
            validate_filename("..")

    def test_allows_hidden_files(self):
        """Test that hidden files (starting with .) are allowed."""
        assert validate_filename(".gitignore") == ".gitignore"

    def test_blocks_empty_filename(self):
        """Test blocking empty filename."""
        with pytest.raises(ValueError, match="cannot be empty"):
            validate_filename("")

    def test_blocks_too_long_filename(self):
        """Test blocking excessively long filenames."""
        long_name = "a" * 300
        with pytest.raises(ValueError, match="too long"):
            validate_filename(long_name)

    def test_custom_max_length(self):
        """Test custom max length validation."""
        assert validate_filename("short.txt", max_length=10) == "short.txt"

        with pytest.raises(ValueError, match="too long"):
            validate_filename("toolongname.txt", max_length=10)


class TestIsSafePath:
    """Tests for is_safe_path function."""

    def test_path_within_allowed_base(self, tmp_path: Path):
        """Test path within allowed base directory."""
        base = tmp_path / "config"
        base.mkdir()
        path = base / "site.yaml"

        assert is_safe_path(path, [base]) is True

    def test_path_outside_allowed_base(self, tmp_path: Path):
        """Test path outside allowed base directory."""
        base = tmp_path / "config"
        base.mkdir()
        evil_path = tmp_path / "etc" / "passwd"

        assert is_safe_path(evil_path, [base]) is False

    def test_path_within_multiple_allowed_bases(self, tmp_path: Path):
        """Test path checking against multiple allowed bases."""
        base1 = tmp_path / "config"
        base2 = tmp_path / "data"
        base1.mkdir()
        base2.mkdir()

        path_in_base2 = base2 / "file.txt"
        assert is_safe_path(path_in_base2, [base1, base2]) is True

    def test_path_outside_all_allowed_bases(self, tmp_path: Path):
        """Test path outside all allowed bases."""
        base1 = tmp_path / "config"
        base2 = tmp_path / "data"
        base1.mkdir()
        base2.mkdir()

        evil_path = tmp_path / "evil" / "file.txt"
        assert is_safe_path(evil_path, [base1, base2]) is False
