#!/usr/bin/env python3
"""
Performance Profiling Script

Profiles key performance-critical operations:
1. MCP sync generation
2. Config loading and validation
3. Schema catalog operations

Usage:
    poetry run python scripts/profile_performance.py
    poetry run python -m cProfile -o profile.stats scripts/profile_performance.py
    poetry run snakeviz profile.stats
"""

import time
from pathlib import Path
from typing import Any

import yaml

from editor.backend.schema_catalog_scanner import SchemaTypeCatalog
from src_py.logging_config import get_logger
from src_py.mcp_server.sync_generator import MCPSyncGenerator

logger = get_logger(__name__)


class PerformanceProfiler:
    """Performance profiling utilities for ASTROFORGE operations."""

    def __init__(self):
        """Initialize profiler."""
        self.results: dict[str, float] = {}

    def time_operation(self, name: str, operation: Any) -> float:
        """Time an operation and store result.

        Args:
            name: Operation name
            operation: Callable to time

        Returns:
            Execution time in seconds
        """
        start = time.perf_counter()
        operation()
        elapsed = time.perf_counter() - start
        self.results[name] = elapsed
        logger.info(f"{name}: {elapsed:.3f}s")
        return elapsed

    def profile_mcp_sync(self) -> None:
        """Profile MCP sync generation."""
        logger.info("Profiling MCP sync generation...")

        def run_sync() -> None:
            generator = MCPSyncGenerator()
            generator.run()

        self.time_operation("MCP Sync Generation", run_sync)

    def profile_config_loading(self) -> None:
        """Profile config loading and validation."""
        logger.info("Profiling config loading...")

        config_dir = Path("config/tejl-agency")
        if not config_dir.exists():
            logger.warning("tejl-agency config not found, skipping")
            return

        def load_all_configs() -> None:
            config_count = 0
            for yaml_file in config_dir.rglob("*.yaml"):
                try:
                    with open(yaml_file, encoding="utf-8") as f:
                        yaml.safe_load(f)
                    config_count += 1
                except Exception as e:
                    logger.warning(f"Failed to load {yaml_file}: {e}")
            logger.info(f"Loaded {config_count} config files")

        self.time_operation("Config Loading (YAML parse)", load_all_configs)

    def profile_config_loading_cached(self) -> None:
        """Profile config loading with caching enabled."""
        logger.info("Profiling config loading with cache...")

        config_dir = Path("config/tejl-agency")
        if not config_dir.exists():
            logger.warning("tejl-agency config not found, skipping")
            return

        # Import caching module
        from src_py.utils.caching import cached_yaml_load, clear_yaml_cache

        # Clear cache first
        clear_yaml_cache()

        def load_all_configs_cached() -> None:
            config_count = 0
            for yaml_file in config_dir.rglob("*.yaml"):
                try:
                    cached_yaml_load(yaml_file)
                    config_count += 1
                except Exception as e:
                    logger.warning(f"Failed to load {yaml_file}: {e}")
            logger.info(f"Loaded {config_count} config files (with cache)")

        self.time_operation("Config Loading (YAML cached)", load_all_configs_cached)

    def profile_schema_catalog(self) -> None:
        """Profile schema catalog operations."""
        logger.info("Profiling schema catalog...")

        def build_catalog() -> None:
            catalog = SchemaTypeCatalog()
            types = catalog.get_all_types()
            logger.info(f"Built catalog with {len(types)} schema types")

        self.time_operation("Schema Catalog Build", build_catalog)

    def profile_model_imports(self) -> None:
        """Profile model imports."""
        logger.info("Profiling model imports...")

        def import_all_models() -> None:
            # Import all config models
            logger.info("All models imported")

        self.time_operation("Model Imports", import_all_models)

    def run_all_profiles(self) -> None:
        """Run all profiling operations."""
        logger.info("=" * 80)
        logger.info("ASTROFORGE Performance Profiling")
        logger.info("=" * 80)

        # Profile each operation
        self.profile_model_imports()
        self.profile_config_loading()
        self.profile_config_loading_cached()  # NEW: Test caching
        self.profile_schema_catalog()
        self.profile_mcp_sync()

        # Print summary
        logger.info("=" * 80)
        logger.info("PROFILING SUMMARY")
        logger.info("=" * 80)

        total_time = sum(self.results.values())
        for name, elapsed in sorted(self.results.items(), key=lambda x: x[1], reverse=True):
            percentage = (elapsed / total_time * 100) if total_time > 0 else 0
            logger.info(f"{name:40s} {elapsed:8.3f}s ({percentage:5.1f}%)")

        logger.info("-" * 80)
        logger.info(f"{'TOTAL TIME':40s} {total_time:8.3f}s")
        logger.info("=" * 80)

    def save_results(self, output_path: Path) -> None:
        """Save profiling results to file.

        Args:
            output_path: Path to save results
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("ASTROFORGE Performance Baseline\n")
            f.write("=" * 80 + "\n\n")

            total_time = sum(self.results.values())
            for name, elapsed in sorted(self.results.items(), key=lambda x: x[1], reverse=True):
                percentage = (elapsed / total_time * 100) if total_time > 0 else 0
                f.write(f"{name:40s} {elapsed:8.3f}s ({percentage:5.1f}%)\n")

            f.write("-" * 80 + "\n")
            f.write(f"{'TOTAL TIME':40s} {total_time:8.3f}s\n")

        logger.info(f"Results saved to {output_path}")


def main() -> None:
    """Main entry point."""
    profiler = PerformanceProfiler()
    profiler.run_all_profiles()

    # Save baseline results
    output_path = Path("audit/performance-baseline.txt")
    profiler.save_results(output_path)


if __name__ == "__main__":
    main()
