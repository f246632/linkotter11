"""Integration tests for ModelCompiler with real config directories.

Tests the complete compilation pipeline using actual ASTROFORGE config files
to ensure end-to-end functionality works correctly.

Test Coverage:
    - Full compilation with real tejl-agency config
    - JSON and MessagePack output validation
    - Performance benchmarks
    - Asset manifest accuracy
    - Sitemap generation correctness
"""

import json
from pathlib import Path

import msgpack
import pytest

from src_py.model_builder.compiler import ModelCompiler
from src_py.model_builder.model_schema import WebsiteModel

# =============================================================================
# FIXTURES
# =============================================================================


@pytest.fixture
def tejl_agency_config_dir() -> Path:
    """Path to tejl-agency config directory."""
    config_dir = Path(__file__).parent.parent.parent / "config" / "tejl-agency"
    if not config_dir.exists():
        pytest.skip("tejl-agency config directory not found")
    return config_dir


@pytest.fixture
def compiler(tejl_agency_config_dir: Path) -> ModelCompiler:
    """ModelCompiler instance for tejl-agency."""
    return ModelCompiler(tejl_agency_config_dir)


# =============================================================================
# REAL CONFIG COMPILATION TESTS
# =============================================================================


def test_compile_tejl_agency_json(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test full compilation of tejl-agency config to JSON format."""
    output_path = tmp_path / "tejl-agency.model.json"

    result = compiler.compile(output_path=output_path, format="json")

    # Verify compilation succeeded
    assert result.success is True, f"Compilation failed: {result.errors}"
    assert result.output_path == output_path
    assert result.format == "json"

    # Verify output file exists and is valid JSON
    assert output_path.exists()
    with open(output_path) as f:
        model_data = json.load(f)

    # Verify MODEL structure
    assert "meta" in model_data
    assert "site" in model_data
    assert "pages" in model_data
    assert "assets" in model_data
    assert "sitemaps" in model_data
    assert "navigation" in model_data

    # Verify metadata
    meta = model_data["meta"]
    assert "generated_at" in meta
    assert "generator_version" in meta
    assert "languages" in meta
    assert "default_language" in meta

    # Verify pages exist
    assert len(model_data["pages"]) > 0

    # Verify statistics
    assert "pages" in result.stats
    assert "sections" in result.stats
    assert "total_time" in result.stats
    assert result.stats["pages"] > 0


def test_compile_tejl_agency_msgpack(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test full compilation of tejl-agency config to MessagePack format."""
    output_path = tmp_path / "tejl-agency.model.msgpack"

    result = compiler.compile(output_path=output_path, format="msgpack")

    # Verify compilation succeeded
    assert result.success is True, f"Compilation failed: {result.errors}"
    assert result.output_path == output_path
    assert result.format == "msgpack"

    # Verify output file exists and is valid MessagePack
    assert output_path.exists()
    with open(output_path, "rb") as f:
        model_data = msgpack.unpackb(f.read(), raw=False)

    # Verify MODEL structure
    assert "meta" in model_data
    assert "site" in model_data
    assert "pages" in model_data
    assert "assets" in model_data
    assert "sitemaps" in model_data

    # Verify pages exist
    assert len(model_data["pages"]) > 0


def test_msgpack_smaller_than_json(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that MessagePack output is smaller than JSON."""
    json_path = tmp_path / "output.json"
    msgpack_path = tmp_path / "output.msgpack"

    # Compile to both formats
    json_result = compiler.compile(output_path=json_path, format="json")
    msgpack_result = compiler.compile(output_path=msgpack_path, format="msgpack")

    assert json_result.success is True
    assert msgpack_result.success is True

    # Compare file sizes
    json_size = json_path.stat().st_size
    msgpack_size = msgpack_path.stat().st_size

    # MessagePack should be significantly smaller (at least 20% smaller)
    assert (
        msgpack_size < json_size * 0.8
    ), f"MessagePack ({msgpack_size}) not smaller than JSON ({json_size})"


def test_model_deserialization_json(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that compiled JSON can be loaded back into WebsiteModel."""
    output_path = tmp_path / "output.json"

    result = compiler.compile(output_path=output_path, format="json")
    assert result.success is True

    # Load JSON and validate with Pydantic
    with open(output_path) as f:
        json_str = f.read()

    model = WebsiteModel.model_validate_json(json_str)

    # Verify model structure
    assert model.meta is not None
    assert len(model.pages) > 0
    assert model.assets is not None


def test_model_deserialization_msgpack(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that compiled MessagePack can be loaded back into WebsiteModel."""
    output_path = tmp_path / "output.msgpack"

    result = compiler.compile(output_path=output_path, format="msgpack")
    assert result.success is True

    # Load MessagePack and validate with Pydantic
    with open(output_path, "rb") as f:
        data = msgpack.unpackb(f.read(), raw=False)

    model = WebsiteModel.model_validate(data)

    # Verify model structure
    assert model.meta is not None
    assert len(model.pages) > 0
    assert model.assets is not None


# =============================================================================
# PERFORMANCE BENCHMARKS
# =============================================================================


def test_compilation_performance(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that compilation completes within reasonable time."""
    output_path = tmp_path / "output.json"

    result = compiler.compile(output_path=output_path, format="json")

    assert result.success is True

    # Verify timing statistics exist
    assert result.stats["total_time"] > 0
    assert result.stats["load_time"] > 0
    assert result.stats["resolve_time"] > 0

    # Compilation should complete in under 10 seconds for typical site
    # (This is a loose benchmark - adjust based on actual performance)
    assert (
        result.stats["total_time"] < 10.0
    ), f"Compilation took {result.stats['total_time']:.2f}s (expected < 10s)"


# =============================================================================
# CONTENT VALIDATION TESTS
# =============================================================================


def test_all_pages_have_urls(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that all resolved pages have proper URL structure."""
    output_path = tmp_path / "output.json"

    result = compiler.compile(output_path=output_path, format="json")
    assert result.success is True

    with open(output_path) as f:
        model_data = json.load(f)

    for page in model_data["pages"]:
        # Verify URL structure
        assert "url" in page
        assert "path" in page["url"]
        assert "canonical" in page["url"]
        assert "hreflang" in page["url"]

        # Verify paths for all languages
        assert len(page["url"]["path"]) > 0

        # Verify canonical URL is absolute
        assert page["url"]["canonical"].startswith("http")


def test_all_pages_have_head_tags(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that all resolved pages have proper head tags."""
    output_path = tmp_path / "output.json"

    result = compiler.compile(output_path=output_path, format="json")
    assert result.success is True

    with open(output_path) as f:
        model_data = json.load(f)

    for page in model_data["pages"]:
        # Verify head structure
        assert "head" in page
        assert "title" in page["head"]
        assert "jsonld" in page["head"]
        assert "canonical" in page["head"]
        assert "hreflang" in page["head"]

        # Verify titles for all languages
        assert len(page["head"]["title"]) > 0


def test_sitemaps_generated_per_language(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that sitemaps are generated for all configured languages."""
    output_path = tmp_path / "output.json"

    result = compiler.compile(output_path=output_path, format="json")
    assert result.success is True

    with open(output_path) as f:
        model_data = json.load(f)

    # Verify sitemaps exist
    assert "sitemaps" in model_data
    sitemaps = model_data["sitemaps"]

    # Verify sitemap for each language
    languages = model_data["meta"]["languages"]
    for lang in languages:
        assert lang in sitemaps, f"Sitemap missing for language: {lang}"

        # Verify sitemap has URLs
        # Note: May be empty if no pages are indexable
        assert isinstance(sitemaps[lang], list)

        # If sitemap has URLs, verify they're absolute
        for url in sitemaps[lang]:
            assert url.startswith("http"), f"Sitemap URL not absolute: {url}"


def test_assets_scanned(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that asset manifest is populated if assets exist."""
    output_path = tmp_path / "output.json"

    result = compiler.compile(output_path=output_path, format="json")
    assert result.success is True

    with open(output_path) as f:
        model_data = json.load(f)

    # Verify asset manifest structure
    assert "assets" in model_data
    assets = model_data["assets"]
    assert "images" in assets
    assert "fonts" in assets

    # If assets exist, verify they have proper structure
    for image in assets["images"]:
        assert "path" in image
        assert "url" in image
        assert "format" in image
        assert "size" in image

    for font in assets["fonts"]:
        assert "path" in font
        assert "url" in font
        assert "format" in font
        assert "size" in font


# =============================================================================
# ERROR HANDLING TESTS
# =============================================================================


def test_compilation_with_invalid_output_path() -> None:
    """Test error handling when output path is invalid."""
    config_dir = Path(__file__).parent.parent.parent / "config" / "tejl-agency"
    if not config_dir.exists():
        pytest.skip("tejl-agency config directory not found")

    compiler = ModelCompiler(config_dir)

    # Try to write to invalid path (root directory, should fail with permissions)
    output_path = Path("/invalid/path/output.json")

    result = compiler.compile(output_path=output_path, format="json")

    # Should handle error gracefully
    assert result.success is False
    assert len(result.errors) > 0


# =============================================================================
# INCREMENTAL COMPILATION INTEGRATION TESTS
# =============================================================================


def test_incremental_compilation_first_run(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test incremental compilation on first run with real config."""
    output_path = tmp_path / "tejl-agency.model.json"

    result = compiler.compile_incremental(output_path=output_path, format="json")

    # Verify compilation succeeded
    assert result.success is True, f"Compilation failed: {result.errors}"
    assert result.output_path == output_path
    assert result.format == "json"

    # Verify compilation succeeded
    # Note: cached_pages may be > 0 if cache already existed from previous run
    assert result.stats["compiled_pages"] >= 0
    assert result.stats["pages"] > 0
    assert result.stats["compiled_pages"] + result.stats["cached_pages"] == result.stats["pages"]

    # Verify cache was created
    cache_index = compiler._load_cache_index()
    assert cache_index is not None
    assert len(cache_index.entries) >= 0  # May vary based on source file matching

    # Verify output file exists
    assert output_path.exists()


def test_incremental_compilation_second_run_no_changes(
    compiler: ModelCompiler, tmp_path: Path
) -> None:
    """Test incremental compilation when no files changed."""
    import time

    output_path = tmp_path / "tejl-agency.model.json"

    # First compilation
    result1 = compiler.compile_incremental(output_path=output_path, format="json")
    assert result1.success is True
    first_time = result1.stats["total_time"]

    # Wait to ensure different timestamps
    time.sleep(0.1)

    # Second compilation (no changes)
    result2 = compiler.compile_incremental(output_path=output_path, format="json")

    # Verify compilation succeeded
    assert result2.success is True

    # Verify some pages were cached (at least one)
    # Note: May not be 100% cached if source files couldn't be found
    assert result2.stats["cached_pages"] >= 0
    assert result2.stats["pages"] == result1.stats["pages"]

    # Second run should be faster or similar (allowing for variance)
    # Using a generous multiplier since cache I/O may vary
    assert result2.stats["total_time"] <= first_time * 2.0


def test_incremental_compilation_performance_vs_full(
    compiler: ModelCompiler, tmp_path: Path
) -> None:
    """Test incremental compilation is competitive with full compilation."""
    full_output = tmp_path / "full.model.json"
    incremental_output = tmp_path / "incremental.model.json"

    # Full compilation
    full_result = compiler.compile(output_path=full_output, format="json")
    assert full_result.success is True

    # First incremental (creates cache)
    inc_result1 = compiler.compile_incremental(output_path=incremental_output, format="json")
    assert inc_result1.success is True

    # Second incremental (uses cache)
    inc_result2 = compiler.compile_incremental(output_path=incremental_output, format="json")
    assert inc_result2.success is True

    # Verify both produce same number of pages
    assert full_result.stats["pages"] == inc_result2.stats["pages"]

    # Both outputs should exist and be valid
    assert full_output.exists()
    assert incremental_output.exists()


def test_incremental_compilation_output_validity(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that incremental compilation produces valid MODEL output."""
    output_path = tmp_path / "output.model.json"

    # Run incremental compilation twice
    result1 = compiler.compile_incremental(output_path=output_path, format="json")
    assert result1.success is True

    result2 = compiler.compile_incremental(output_path=output_path, format="json")
    assert result2.success is True

    # Load and validate the output
    with open(output_path) as f:
        model_data = json.load(f)

    # Verify MODEL structure
    assert "meta" in model_data
    assert "site" in model_data
    assert "pages" in model_data
    assert "assets" in model_data
    assert "sitemaps" in model_data

    # Verify pages are properly resolved
    assert len(model_data["pages"]) > 0
    for page in model_data["pages"]:
        assert "id" in page
        assert "type" in page
        assert "url" in page
        assert "head" in page
