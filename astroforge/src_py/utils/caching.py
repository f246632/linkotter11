"""
Caching utilities for performance optimization.

This module provides caching decorators and utilities to improve performance
by avoiding redundant computations and I/O operations.

Key optimizations:
- YAML file caching with LRU eviction
- File modification time checking
- Automatic cache invalidation
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from src_py.logging_config import get_logger

logger = get_logger(__name__)


# Cache for file modification times
_file_mtimes: dict[str, float] = {}


def _get_file_mtime(filepath: Path) -> float:
    """Get file modification time.

    Args:
        filepath: Path to file

    Returns:
        Modification time as float timestamp
    """
    try:
        return os.path.getmtime(filepath)
    except OSError:
        return 0.0


def _is_file_modified(filepath: Path) -> bool:
    """Check if file has been modified since last cache.

    Args:
        filepath: Path to file

    Returns:
        True if file has been modified or is new
    """
    filepath_str = str(filepath)
    current_mtime = _get_file_mtime(filepath)

    if filepath_str not in _file_mtimes:
        _file_mtimes[filepath_str] = current_mtime
        return True

    if current_mtime != _file_mtimes[filepath_str]:
        _file_mtimes[filepath_str] = current_mtime
        return True

    return False


@lru_cache(maxsize=256)
def _cached_yaml_load_impl(filepath_str: str, mtime: float) -> Any:
    """Internal cached YAML loader (mtime-based cache key).

    Args:
        filepath_str: File path as string (for hashability)
        mtime: File modification time (for cache invalidation)

    Returns:
        Parsed YAML data

    Raises:
        FileNotFoundError: If file doesn't exist
        yaml.YAMLError: If YAML parsing fails
    """
    filepath = Path(filepath_str)

    try:
        with open(filepath, encoding="utf-8") as f:
            data = yaml.safe_load(f)

        logger.debug(f"Loaded YAML from {filepath} (mtime: {mtime})")
        return data

    except FileNotFoundError:
        logger.error(f"YAML file not found: {filepath}")
        raise

    except yaml.YAMLError as e:
        logger.error(f"YAML parsing error in {filepath}: {e}")
        raise


def cached_yaml_load(filepath: Path) -> Any:
    """Load YAML file with caching based on modification time.

    This function caches YAML parsing results and automatically invalidates
    the cache when the file is modified. Uses LRU eviction with maxsize=256.

    Args:
        filepath: Path to YAML file

    Returns:
        Parsed YAML data (dict, list, or scalar)

    Raises:
        FileNotFoundError: If file doesn't exist
        yaml.YAMLError: If YAML parsing fails

    Example:
        >>> from pathlib import Path
        >>> data = cached_yaml_load(Path("config.yaml"))
        >>> # Second call uses cache if file unchanged
        >>> data2 = cached_yaml_load(Path("config.yaml"))
    """
    filepath_str = str(filepath.resolve())
    mtime = _get_file_mtime(filepath)

    return _cached_yaml_load_impl(filepath_str, mtime)


def clear_yaml_cache() -> None:
    """Clear the YAML file cache.

    Use this to force reload of all YAML files, useful for testing
    or when you know files have changed but mtimes haven't updated.

    Example:
        >>> clear_yaml_cache()
        >>> data = cached_yaml_load(Path("config.yaml"))  # Forces fresh load
    """
    _cached_yaml_load_impl.cache_clear()
    _file_mtimes.clear()
    logger.info("YAML cache cleared")


def get_cache_info() -> dict[str, Any]:
    """Get cache statistics.

    Returns:
        Dictionary with cache hits, misses, size, and maxsize

    Example:
        >>> info = get_cache_info()
        >>> print(f"Cache hit rate: {info['hits'] / (info['hits'] + info['misses']):.1%}")
    """
    cache_info = _cached_yaml_load_impl.cache_info()

    return {
        "hits": cache_info.hits,
        "misses": cache_info.misses,
        "size": cache_info.currsize,
        "maxsize": cache_info.maxsize,
        "hit_rate": cache_info.hits / (cache_info.hits + cache_info.misses)
        if (cache_info.hits + cache_info.misses) > 0
        else 0.0,
    }
