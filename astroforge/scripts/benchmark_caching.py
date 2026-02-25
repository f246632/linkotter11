#!/usr/bin/env python3
"""
Benchmark caching performance improvements.

Demonstrates the benefit of YAML caching by comparing:
1. First load (cache miss)
2. Repeated loads (cache hits)
3. Overall speedup from caching
"""

import time
from pathlib import Path

import yaml

from src_py.logging_config import get_logger
from src_py.utils.caching import cached_yaml_load, clear_yaml_cache, get_cache_info

logger = get_logger(__name__)


def benchmark_uncached(config_dir: Path, iterations: int = 3) -> float:
    """Benchmark uncached YAML loading.

    Args:
        config_dir: Directory containing YAML files
        iterations: Number of times to load all files

    Returns:
        Total time in seconds
    """
    files = list(config_dir.rglob("*.yaml"))
    logger.info(f"Benchmarking uncached loading ({len(files)} files, {iterations} iterations)...")

    start = time.perf_counter()

    for _ in range(iterations):
        for yaml_file in files:
            try:
                with open(yaml_file, encoding="utf-8") as f:
                    yaml.safe_load(f)
            except Exception:  # nosec B110 - Intentional: benchmark ignores invalid files
                pass

    elapsed = time.perf_counter() - start
    logger.info(f"Uncached: {elapsed:.3f}s total ({elapsed/iterations:.3f}s per iteration)")

    return elapsed


def benchmark_cached(config_dir: Path, iterations: int = 3) -> float:
    """Benchmark cached YAML loading.

    Args:
        config_dir: Directory containing YAML files
        iterations: Number of times to load all files

    Returns:
        Total time in seconds
    """
    files = list(config_dir.rglob("*.yaml"))
    logger.info(f"Benchmarking cached loading ({len(files)} files, {iterations} iterations)...")

    # Clear cache before starting
    clear_yaml_cache()

    start = time.perf_counter()

    for _ in range(iterations):
        for yaml_file in files:
            try:
                cached_yaml_load(yaml_file)
            except Exception:  # nosec B110 - Intentional: benchmark ignores invalid files
                pass

    elapsed = time.perf_counter() - start

    # Get cache statistics
    info = get_cache_info()
    logger.info(f"Cached: {elapsed:.3f}s total ({elapsed/iterations:.3f}s per iteration)")
    logger.info(
        f"Cache stats: {info['hits']} hits, {info['misses']} misses, "
        f"hit rate: {info['hit_rate']:.1%}"
    )

    return elapsed


def main() -> None:
    """Run caching benchmark."""
    config_dir = Path("config/tejl-agency")

    if not config_dir.exists():
        logger.error(f"Config directory not found: {config_dir}")
        return

    logger.info("=" * 80)
    logger.info("YAML CACHING BENCHMARK")
    logger.info("=" * 80)

    iterations = 5

    # Benchmark uncached
    time_uncached = benchmark_uncached(config_dir, iterations)

    # Benchmark cached
    time_cached = benchmark_cached(config_dir, iterations)

    # Calculate improvement
    speedup = time_uncached / time_cached if time_cached > 0 else 0
    improvement_pct = (
        ((time_uncached - time_cached) / time_uncached * 100) if time_uncached > 0 else 0
    )

    logger.info("=" * 80)
    logger.info("BENCHMARK RESULTS")
    logger.info("=" * 80)
    logger.info(f"Uncached: {time_uncached:.3f}s")
    logger.info(f"Cached:   {time_cached:.3f}s")
    logger.info(f"Speedup:  {speedup:.2f}x")
    logger.info(f"Improvement: {improvement_pct:.1f}%")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
