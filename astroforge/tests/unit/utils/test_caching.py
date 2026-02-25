"""
Unit tests for caching utilities.

Tests the YAML caching functionality including cache hits, misses,
and automatic invalidation on file modification.
"""

from pathlib import Path

import pytest

from src_py.utils.caching import (
    cached_yaml_load,
    clear_yaml_cache,
    get_cache_info,
)


class TestYAMLCaching:
    """Test suite for YAML file caching."""

    def test_cached_yaml_load_basic(self, tmp_path: Path) -> None:
        """Test basic YAML loading."""
        yaml_file = tmp_path / "test.yaml"
        yaml_file.write_text("key: value\nlist:\n  - item1\n  - item2\n")

        data = cached_yaml_load(yaml_file)

        assert data["key"] == "value"
        assert data["list"] == ["item1", "item2"]

    def test_cache_hit_on_second_load(self, tmp_path: Path) -> None:
        """Test that second load uses cache."""
        yaml_file = tmp_path / "test.yaml"
        yaml_file.write_text("key: value\n")

        # Clear cache to start fresh
        clear_yaml_cache()

        # First load - cache miss
        data1 = cached_yaml_load(yaml_file)
        info1 = get_cache_info()

        # Second load - cache hit
        data2 = cached_yaml_load(yaml_file)
        info2 = get_cache_info()

        assert data1 == data2
        assert info2["hits"] > info1["hits"]

    def test_cache_invalidation_on_file_change(self, tmp_path: Path) -> None:
        """Test that cache is invalidated when file changes."""
        import os
        import time

        yaml_file = tmp_path / "test.yaml"
        yaml_file.write_text("key: value1\n")

        # First load
        data1 = cached_yaml_load(yaml_file)
        assert data1["key"] == "value1"

        # Ensure mtime changes (file system time resolution is typically 1 second)
        time.sleep(0.01)
        current_time = time.time()
        os.utime(yaml_file, (current_time, current_time))

        # Modify file
        yaml_file.write_text("key: value2\n")

        # Second load should get new content
        data2 = cached_yaml_load(yaml_file)
        assert data2["key"] == "value2"

    def test_cache_clear(self, tmp_path: Path) -> None:
        """Test manual cache clearing."""
        yaml_file = tmp_path / "test.yaml"
        yaml_file.write_text("key: value\n")

        # Load and cache
        cached_yaml_load(yaml_file)
        info1 = get_cache_info()
        assert info1["size"] > 0

        # Clear cache
        clear_yaml_cache()
        info2 = get_cache_info()
        assert info2["size"] == 0
        assert info2["hits"] == 0
        assert info2["misses"] == 0

    def test_cache_info_hit_rate(self, tmp_path: Path) -> None:
        """Test cache hit rate calculation."""
        yaml_file = tmp_path / "test.yaml"
        yaml_file.write_text("key: value\n")

        clear_yaml_cache()

        # First load - miss
        cached_yaml_load(yaml_file)

        # Multiple loads - hits
        for _ in range(10):
            cached_yaml_load(yaml_file)

        info = get_cache_info()
        assert info["misses"] >= 1
        assert info["hits"] >= 10
        assert 0.9 <= info["hit_rate"] <= 1.0

    def test_file_not_found(self, tmp_path: Path) -> None:
        """Test error handling for missing file."""
        yaml_file = tmp_path / "nonexistent.yaml"

        with pytest.raises(FileNotFoundError):
            cached_yaml_load(yaml_file)

    def test_invalid_yaml(self, tmp_path: Path) -> None:
        """Test error handling for invalid YAML."""
        yaml_file = tmp_path / "invalid.yaml"
        yaml_file.write_text("key: [unclosed\n")

        with pytest.raises(Exception):  # yaml.YAMLError
            cached_yaml_load(yaml_file)

    def test_multiple_files_cached(self, tmp_path: Path) -> None:
        """Test that multiple files can be cached simultaneously."""
        files = []
        for i in range(5):
            yaml_file = tmp_path / f"test{i}.yaml"
            yaml_file.write_text(f"key: value{i}\n")
            files.append(yaml_file)

        clear_yaml_cache()

        # Load all files
        for f in files:
            cached_yaml_load(f)

        info = get_cache_info()
        assert info["size"] >= 5

        # Load all files again - should hit cache
        for f in files:
            cached_yaml_load(f)

        info2 = get_cache_info()
        assert info2["hits"] >= 5
