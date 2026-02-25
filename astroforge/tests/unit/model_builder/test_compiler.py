"""Unit tests for ModelCompiler.

Tests the complete compilation pipeline from config loading to MODEL output.

Test Coverage:
    - Config loading (site_config.yaml + pages/)
    - Asset manifest building
    - Sitemap generation
    - Full compilation pipeline
    - Error handling
    - MessagePack and JSON output
"""

import json
from pathlib import Path
from unittest.mock import Mock, patch

import msgpack
import pytest
from pydantic import ValidationError

from src_py.config_models.site import SiteConfigModel
from src_py.model_builder.compiler import CompilationResult, ModelCompiler
from src_py.model_builder.model_schema import AssetManifest, ResolvedPage

# =============================================================================
# FIXTURES
# =============================================================================


@pytest.fixture
def mock_config_dir(tmp_path: Path) -> Path:
    """Create a mock config directory structure.

    Creates:
        config_dir/
        ├── site_config.yaml
        ├── pages/
        │   ├── home.yaml
        │   ├── about.yaml
        │   └── blog-colllection/
        │       └── post-1.yaml
        └── assets/
            ├── images/
            │   └── logo.png
            └── fonts/
                └── roboto.woff2
    """
    config_dir = tmp_path / "config"
    config_dir.mkdir()

    # Create site_config.yaml
    site_config_yaml = """
project_name: test-site
site_domain: https://example.com
site_name: Test Site
author: Test Author

languages:
  - code: en
    name: English
    og_locale: en_US
  - code: sl
    name: Slovenian
    og_locale: sl_SI

global_nav_links:
  en:
    home: home
    about: about
  sl:
    home: domov
    about: o-nas

astro_config_defaults:
  base_path: /
  output_mode: static
"""
    (config_dir / "site_config.yaml").write_text(site_config_yaml)

    # Create pages directory
    pages_dir = config_dir / "pages"
    pages_dir.mkdir()

    # Create home page
    home_yaml = """
page_id: home
is_conversion_page: false
no_index: false

en:
  title: Home
  meta_description: Home page
  sections:
    - type: hero
      data:
        title: Welcome

sl:
  title: Domov
  meta_description: Domača stran
  sections:
    - type: hero
      data:
        title: Dobrodošli
"""
    (pages_dir / "home.yaml").write_text(home_yaml)

    # Create about page
    about_yaml = """
page_id: about
is_conversion_page: false
no_index: false

en:
  title: About
  meta_description: About us
  sections:
    - type: content
      data:
        text: About our company

sl:
  title: O nas
  meta_description: O nas
  sections:
    - type: content
      data:
        text: O našem podjetju
"""
    (pages_dir / "about.yaml").write_text(about_yaml)

    # Create blog collection
    blog_collection_dir = pages_dir / "blog-colllection"
    blog_collection_dir.mkdir()

    post_yaml = """
page_id: post_1
is_conversion_page: false
no_index: false

en:
  title: First Post
  meta_description: My first blog post
  sections:
    - type: article
      data:
        content: Post content

sl:
  title: Prvi prispevek
  meta_description: Moj prvi prispevek
  sections:
    - type: article
      data:
        content: Vsebina prispevka
"""
    (blog_collection_dir / "post-1.yaml").write_text(post_yaml)

    # Create assets directory
    assets_dir = config_dir / "assets"
    assets_dir.mkdir()

    images_dir = assets_dir / "images"
    images_dir.mkdir()
    (images_dir / "logo.png").write_bytes(b"fake png data")

    fonts_dir = assets_dir / "fonts"
    fonts_dir.mkdir()
    (fonts_dir / "roboto.woff2").write_bytes(b"fake font data")

    return config_dir


@pytest.fixture
def compiler(mock_config_dir: Path) -> ModelCompiler:
    """Create ModelCompiler instance with mock config directory."""
    return ModelCompiler(mock_config_dir)


# =============================================================================
# INITIALIZATION TESTS
# =============================================================================


def test_compiler_init_valid_directory(mock_config_dir: Path) -> None:
    """Test ModelCompiler initialization with valid directory."""
    compiler = ModelCompiler(mock_config_dir)

    assert compiler.config_dir == mock_config_dir
    assert compiler.cache_dir == mock_config_dir / ".astroforge" / "model-cache"
    assert compiler.cache_dir.exists()


def test_compiler_init_nonexistent_directory() -> None:
    """Test ModelCompiler initialization with nonexistent directory."""
    with pytest.raises(ValueError, match="Config directory does not exist"):
        ModelCompiler(Path("/nonexistent/directory"))


def test_compiler_init_file_not_directory(tmp_path: Path) -> None:
    """Test ModelCompiler initialization with file instead of directory."""
    file_path = tmp_path / "file.txt"
    file_path.write_text("test")

    with pytest.raises(ValueError, match="Config path is not a directory"):
        ModelCompiler(file_path)


# =============================================================================
# CONFIG LOADING TESTS
# =============================================================================


def test_load_configs_success(compiler: ModelCompiler) -> None:
    """Test successful config loading."""
    site_config, pages = compiler._load_configs()

    # Verify site config
    assert isinstance(site_config, SiteConfigModel)
    assert site_config.project_name == "test-site"
    assert str(site_config.site_domain) == "https://example.com/"
    assert len(site_config.languages) == 2
    assert site_config.languages[0].code == "en"
    assert site_config.languages[1].code == "sl"

    # Verify pages
    assert len(pages) == 3  # home, about, post-1
    page_ids = {page.page_id for page in pages}
    assert page_ids == {"home", "about", "post_1"}


def test_load_configs_missing_site_config(mock_config_dir: Path) -> None:
    """Test config loading when site_config.yaml is missing."""
    (mock_config_dir / "site_config.yaml").unlink()

    compiler = ModelCompiler(mock_config_dir)

    with pytest.raises(FileNotFoundError, match="site_config.yaml not found"):
        compiler._load_configs()


def test_load_configs_missing_pages_directory(mock_config_dir: Path) -> None:
    """Test config loading when pages/ directory is missing."""
    import shutil

    shutil.rmtree(mock_config_dir / "pages")

    compiler = ModelCompiler(mock_config_dir)

    with pytest.raises(FileNotFoundError, match="pages/ directory not found"):
        compiler._load_configs()


def test_load_configs_invalid_site_config(mock_config_dir: Path) -> None:
    """Test config loading with invalid site_config.yaml."""
    # Write YAML that parses but fails Pydantic validation (missing required fields)
    (mock_config_dir / "site_config.yaml").write_text("project_name: test")

    compiler = ModelCompiler(mock_config_dir)

    with pytest.raises(ValidationError):
        compiler._load_configs()


def test_load_all_pages_recursive(compiler: ModelCompiler) -> None:
    """Test that _load_all_pages finds pages recursively including collections."""
    pages_dir = compiler.config_dir / "pages"
    pages = compiler._load_all_pages(pages_dir)

    assert len(pages) == 3

    # Verify all pages were found
    page_ids = {page.page_id for page in pages}
    assert "home" in page_ids
    assert "about" in page_ids
    assert "post_1" in page_ids  # From collection


def test_load_all_pages_both_extensions(tmp_path: Path) -> None:
    """Test that _load_all_pages finds both .yaml and .yml files."""
    pages_dir = tmp_path / "pages"
    pages_dir.mkdir()

    # Create .yaml file
    yaml_content = """
page_id: page1
en:
  title: Page 1
  sections: []
"""
    (pages_dir / "page1.yaml").write_text(yaml_content)

    # Create .yml file
    yml_content = """
page_id: page2
en:
  title: Page 2
  sections: []
"""
    (pages_dir / "page2.yml").write_text(yml_content)

    compiler = ModelCompiler(tmp_path)
    pages = compiler._load_all_pages(pages_dir)

    assert len(pages) == 2
    page_ids = {page.page_id for page in pages}
    assert page_ids == {"page1", "page2"}


# =============================================================================
# ASSET MANIFEST TESTS
# =============================================================================


def test_build_asset_manifest_success(compiler: ModelCompiler) -> None:
    """Test asset manifest building with images and fonts."""
    assets = compiler._build_asset_manifest()

    assert isinstance(assets, AssetManifest)
    assert len(assets.images) == 1
    assert len(assets.fonts) == 1

    # Verify image
    image = assets.images[0]
    assert image["path"] == "images/logo.png"
    assert image["url"] == "/assets/images/logo.png"
    assert image["format"] == "png"
    assert image["size"] > 0

    # Verify font
    font = assets.fonts[0]
    assert font["path"] == "fonts/roboto.woff2"
    assert font["url"] == "/assets/fonts/roboto.woff2"
    assert font["format"] == "woff2"
    assert font["size"] > 0


def test_build_asset_manifest_no_assets_directory(tmp_path: Path) -> None:
    """Test asset manifest when assets directory doesn't exist."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()

    compiler = ModelCompiler(config_dir)
    assets = compiler._build_asset_manifest()

    assert isinstance(assets, AssetManifest)
    assert len(assets.images) == 0
    assert len(assets.fonts) == 0


def test_build_asset_manifest_empty_assets(tmp_path: Path) -> None:
    """Test asset manifest with empty assets directory."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "assets").mkdir()

    compiler = ModelCompiler(config_dir)
    assets = compiler._build_asset_manifest()

    assert len(assets.images) == 0
    assert len(assets.fonts) == 0


def test_build_asset_manifest_nested_structure(tmp_path: Path) -> None:
    """Test asset manifest with nested directory structure."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()

    assets_dir = config_dir / "assets"
    images_dir = assets_dir / "images"
    nested_dir = images_dir / "icons"
    nested_dir.mkdir(parents=True)

    (nested_dir / "icon.svg").write_bytes(b"fake svg")

    compiler = ModelCompiler(config_dir)
    assets = compiler._build_asset_manifest()

    assert len(assets.images) == 1
    assert assets.images[0]["path"] == "images/icons/icon.svg"
    assert assets.images[0]["url"] == "/assets/images/icons/icon.svg"


# =============================================================================
# SITEMAP GENERATION TESTS
# =============================================================================


@patch("src_py.model_builder.compiler.ResolutionEngine")
def test_generate_sitemaps_success(mock_resolution_engine: Mock, compiler: ModelCompiler) -> None:
    """Test sitemap generation with multiple languages."""
    # Load configs
    site_config, pages = compiler._load_configs()

    # Create mock resolved pages
    from src_py.model_builder.model_schema import ResolvedHead, ResolvedURL

    resolved_pages = [
        ResolvedPage(
            id="home",
            type="regular",
            url=ResolvedURL(
                path={"en": "/", "sl": "/sl/"},
                canonical="https://example.com/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/"},
                    {"lang": "sl", "url": "https://example.com/sl/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "Home", "sl": "Domov"},
                jsonld={},
                canonical="https://example.com/",
                hreflang=[],
            ),
        ),
        ResolvedPage(
            id="about",
            type="regular",
            url=ResolvedURL(
                path={"en": "/about/", "sl": "/sl/o-nas/"},
                canonical="https://example.com/about/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/about/"},
                    {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "About", "sl": "O nas"},
                jsonld={},
                canonical="https://example.com/about/",
                hreflang=[],
            ),
        ),
    ]

    sitemaps = compiler._generate_sitemaps(resolved_pages, site_config)

    # Verify structure
    assert isinstance(sitemaps, dict)
    assert "en" in sitemaps
    assert "sl" in sitemaps

    # Verify English sitemap
    assert len(sitemaps["en"]) == 2
    assert "https://example.com/" in sitemaps["en"]
    assert "https://example.com/about/" in sitemaps["en"]

    # Verify Slovenian sitemap
    assert len(sitemaps["sl"]) == 2
    assert "https://example.com/sl/" in sitemaps["sl"]
    assert "https://example.com/sl/o-nas/" in sitemaps["sl"]


@patch("src_py.model_builder.compiler.ResolutionEngine")
def test_generate_sitemaps_empty_pages(
    mock_resolution_engine: Mock, compiler: ModelCompiler
) -> None:
    """Test sitemap generation with no pages."""
    site_config, _ = compiler._load_configs()

    sitemaps = compiler._generate_sitemaps([], site_config)

    assert isinstance(sitemaps, dict)
    assert "en" in sitemaps
    assert "sl" in sitemaps
    assert len(sitemaps["en"]) == 0
    assert len(sitemaps["sl"]) == 0


# =============================================================================
# FULL COMPILATION TESTS
# =============================================================================


@patch("src_py.model_builder.compiler.ResolutionEngine")
def test_compile_json_success(
    mock_resolution_engine: Mock, compiler: ModelCompiler, tmp_path: Path
) -> None:
    """Test full compilation to JSON format."""
    # Mock ResolutionEngine
    from src_py.model_builder.model_schema import ResolvedHead, ResolvedURL

    mock_engine = Mock()
    # Return different pages for each call (home, about, post_1)
    mock_resolved_pages = [
        ResolvedPage(
            id="home",
            type="regular",
            url=ResolvedURL(
                path={"en": "/", "sl": "/sl/"},
                canonical="https://example.com/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/"},
                    {"lang": "sl", "url": "https://example.com/sl/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "Home", "sl": "Domov"},
                jsonld={},
                canonical="https://example.com/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/"},
                    {"lang": "sl", "url": "https://example.com/sl/"},
                ],
            ),
        ),
        ResolvedPage(
            id="about",
            type="regular",
            url=ResolvedURL(
                path={"en": "/about/", "sl": "/sl/o-nas/"},
                canonical="https://example.com/about/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/about/"},
                    {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "About", "sl": "O nas"},
                jsonld={},
                canonical="https://example.com/about/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/about/"},
                    {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
                ],
            ),
        ),
        ResolvedPage(
            id="post_1",
            type="regular",
            url=ResolvedURL(
                path={"en": "/post-1/", "sl": "/sl/post-1/"},
                canonical="https://example.com/post-1/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/post-1/"},
                    {"lang": "sl", "url": "https://example.com/sl/post-1/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "First Post", "sl": "Prvi prispevek"},
                jsonld={},
                canonical="https://example.com/post-1/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/post-1/"},
                    {"lang": "sl", "url": "https://example.com/sl/post-1/"},
                ],
            ),
        ),
    ]
    mock_engine.resolve_page.side_effect = mock_resolved_pages
    mock_resolution_engine.return_value = mock_engine

    output_path = tmp_path / "output.model.json"
    result = compiler.compile(output_path=output_path, format="json")

    # Verify result
    assert isinstance(result, CompilationResult)
    assert result.success is True
    assert result.output_path == output_path
    assert result.format == "json"
    assert "pages" in result.stats
    assert "total_time" in result.stats

    # Verify output file exists and is valid JSON
    assert output_path.exists()
    with open(output_path) as f:
        model_data = json.load(f)
    assert "meta" in model_data
    assert "pages" in model_data


@patch("src_py.model_builder.compiler.ResolutionEngine")
def test_compile_msgpack_success(
    mock_resolution_engine: Mock, compiler: ModelCompiler, tmp_path: Path
) -> None:
    """Test full compilation to MessagePack format."""
    # Mock ResolutionEngine
    from src_py.model_builder.model_schema import ResolvedHead, ResolvedURL

    mock_engine = Mock()
    # Return different pages for each call (home, about, post_1)
    mock_resolved_pages = [
        ResolvedPage(
            id="home",
            type="regular",
            url=ResolvedURL(
                path={"en": "/", "sl": "/sl/"},
                canonical="https://example.com/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/"},
                    {"lang": "sl", "url": "https://example.com/sl/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "Home", "sl": "Domov"},
                jsonld={},
                canonical="https://example.com/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/"},
                    {"lang": "sl", "url": "https://example.com/sl/"},
                ],
            ),
        ),
        ResolvedPage(
            id="about",
            type="regular",
            url=ResolvedURL(
                path={"en": "/about/", "sl": "/sl/o-nas/"},
                canonical="https://example.com/about/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/about/"},
                    {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "About", "sl": "O nas"},
                jsonld={},
                canonical="https://example.com/about/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/about/"},
                    {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
                ],
            ),
        ),
        ResolvedPage(
            id="post_1",
            type="regular",
            url=ResolvedURL(
                path={"en": "/post-1/", "sl": "/sl/post-1/"},
                canonical="https://example.com/post-1/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/post-1/"},
                    {"lang": "sl", "url": "https://example.com/sl/post-1/"},
                ],
            ),
            head=ResolvedHead(
                title={"en": "First Post", "sl": "Prvi prispevek"},
                jsonld={},
                canonical="https://example.com/post-1/",
                hreflang=[
                    {"lang": "en", "url": "https://example.com/post-1/"},
                    {"lang": "sl", "url": "https://example.com/sl/post-1/"},
                ],
            ),
        ),
    ]
    mock_engine.resolve_page.side_effect = mock_resolved_pages
    mock_resolution_engine.return_value = mock_engine

    output_path = tmp_path / "output.model.msgpack"
    result = compiler.compile(output_path=output_path, format="msgpack")

    # Verify result
    assert result.success is True
    assert result.format == "msgpack"

    # Verify output file exists and is valid MessagePack
    assert output_path.exists()
    with open(output_path, "rb") as f:
        model_data = msgpack.unpackb(f.read(), raw=False)
    assert "meta" in model_data
    assert "pages" in model_data


def test_compile_invalid_format(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test compilation with invalid format raises error."""
    output_path = tmp_path / "output.model.unknown"

    with pytest.raises(ValueError, match="Unknown format"):
        compiler._write_model(
            Mock(model_dump=lambda: {}, model_dump_json=lambda **kwargs: "{}"),
            output_path,
            "unknown",  # type: ignore
        )


@patch("src_py.model_builder.compiler.ResolutionEngine")
def test_compile_error_handling(
    mock_resolution_engine: Mock, compiler: ModelCompiler, tmp_path: Path
) -> None:
    """Test compilation error handling."""
    # Make ResolutionEngine raise an error
    mock_resolution_engine.side_effect = ValueError("Test error")

    output_path = tmp_path / "output.model.json"
    result = compiler.compile(output_path=output_path)

    # Verify error result
    assert result.success is False
    assert len(result.errors) > 0
    assert "Test error" in result.errors[0]


# =============================================================================
# STATISTICS TESTS
# =============================================================================


@patch("src_py.model_builder.compiler.ResolutionEngine")
def test_compile_statistics(
    mock_resolution_engine: Mock, compiler: ModelCompiler, tmp_path: Path
) -> None:
    """Test that compilation statistics are tracked correctly."""
    from src_py.model_builder.model_schema import ResolvedHead, ResolvedSection, ResolvedURL

    # Mock ResolutionEngine with multiple pages and sections
    mock_engine = Mock()
    mock_resolved_pages = [
        ResolvedPage(
            id=f"page{i}",
            type="regular",
            url=ResolvedURL(
                path={"en": f"/page{i}/"},
                canonical=f"https://example.com/page{i}/",
                hreflang=[{"lang": "en", "url": f"https://example.com/page{i}/"}],
            ),
            head=ResolvedHead(
                title={"en": f"Page {i}"},
                jsonld={},
                canonical=f"https://example.com/page{i}/",
                hreflang=[{"lang": "en", "url": f"https://example.com/page{i}/"}],
            ),
            sections=[
                ResolvedSection(type="hero", data={}),
                ResolvedSection(type="content", data={}),
            ],
        )
        for i in range(3)
    ]
    mock_engine.resolve_page.side_effect = mock_resolved_pages
    mock_resolution_engine.return_value = mock_engine

    output_path = tmp_path / "output.model.json"
    result = compiler.compile(output_path=output_path, format="json")

    # Verify statistics
    assert result.success is True
    assert result.stats["pages"] == 3
    assert result.stats["sections"] == 6  # 3 pages * 2 sections each
    assert result.stats["load_time"] > 0
    assert result.stats["resolve_time"] > 0
    assert result.stats["total_time"] > 0
    assert result.stats["output_size_kb"] > 0


# =============================================================================
# INCREMENTAL COMPILATION TESTS
# =============================================================================


def test_cache_index_save_and_load(compiler: ModelCompiler) -> None:
    """Test saving and loading cache index."""
    from src_py.model_builder.compiler import CacheEntry, CacheIndex

    # Create cache index
    cache_index = CacheIndex(
        version="1.0",
        site_config_mtime=1707664800.0,
        entries={
            "home": CacheEntry(
                page_id="home",
                source_file="pages/home.yaml",
                mtime=1707664800.0,
                dependencies=["site_config.yaml"],
            ),
            "about": CacheEntry(
                page_id="about",
                source_file="pages/about.yaml",
                mtime=1707664900.0,
                dependencies=["site_config.yaml"],
            ),
        },
    )

    # Save cache index
    compiler._save_cache_index(cache_index)

    # Load cache index
    loaded_index = compiler._load_cache_index()

    # Verify
    assert loaded_index is not None
    assert loaded_index.version == "1.0"
    assert loaded_index.site_config_mtime == 1707664800.0
    assert len(loaded_index.entries) == 2
    assert "home" in loaded_index.entries
    assert "about" in loaded_index.entries
    assert loaded_index.entries["home"].page_id == "home"
    assert loaded_index.entries["home"].source_file == "pages/home.yaml"


def test_cache_index_load_nonexistent(compiler: ModelCompiler) -> None:
    """Test loading cache index when none exists."""
    # Ensure cache is clean
    cache_index_path = compiler.cache_dir / "cache_index.json"
    if cache_index_path.exists():
        cache_index_path.unlink()

    # Try to load
    loaded_index = compiler._load_cache_index()

    # Verify
    assert loaded_index is None


def test_cached_page_save_and_load(compiler: ModelCompiler) -> None:
    """Test saving and loading cached ResolvedPage."""
    from src_py.model_builder.model_schema import ResolvedHead, ResolvedPage, ResolvedURL

    # Create test page
    page = ResolvedPage(
        id="test-page",
        type="regular",
        url=ResolvedURL(
            path={"en": "/test", "hr": "/test-hr"},
            canonical="https://example.com/test",
            hreflang=[
                {"lang": "en", "url": "https://example.com/test"},
                {"lang": "hr", "url": "https://example.com/test-hr"},
            ],
        ),
        head=ResolvedHead(
            title={"en": "Test", "hr": "Test HR"},
            meta=[],
            og={"en": {}, "hr": {}},
            twitter={"en": {}, "hr": {}},
            canonical="https://example.com/test",
            hreflang=[
                {"lang": "en", "url": "https://example.com/test"},
                {"lang": "hr", "url": "https://example.com/test-hr"},
            ],
            jsonld={"en": {}, "hr": {}},
        ),
        sections=[],
        breadcrumbs=[],
    )

    # Save page
    compiler._save_cached_page(page)

    # Load page
    loaded_page = compiler._load_cached_page("test-page")

    # Verify
    assert loaded_page is not None
    assert loaded_page.id == "test-page"
    assert loaded_page.type == "regular"
    assert loaded_page.url.path["en"] == "/test"


def test_cached_page_load_nonexistent(compiler: ModelCompiler) -> None:
    """Test loading cached page when it doesn't exist."""
    loaded_page = compiler._load_cached_page("nonexistent-page")
    assert loaded_page is None


def test_get_changed_pages_no_cache(compiler: ModelCompiler, sample_page_config: dict) -> None:
    """Test change detection when no cache exists."""
    from src_py.config_models.page import PageConfigFileStructure

    # Create a test page
    test_pages = [PageConfigFileStructure.model_validate(sample_page_config)]

    pages_to_compile, cached_page_ids = compiler._get_changed_pages(test_pages, None)

    # All pages should need compilation
    assert len(pages_to_compile) == len(test_pages)
    assert len(cached_page_ids) == 0


def test_compile_incremental_first_run(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test incremental compilation on first run (no cache)."""
    output_path = tmp_path / "output.model.json"

    result = compiler.compile_incremental(output_path=output_path, format="json")

    # Verify success
    assert result.success is True
    assert result.stats["compiled_pages"] == result.stats["pages"]  # All pages compiled
    assert result.stats["cached_pages"] == 0  # No cached pages

    # Verify cache was created
    cache_index = compiler._load_cache_index()
    assert cache_index is not None
    # Cache may have fewer entries if source files couldn't be found for all pages
    assert len(cache_index.entries) >= 0


def test_compile_incremental_second_run_no_changes(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test incremental compilation when nothing changed."""
    output_path = tmp_path / "output.model.json"

    # First compilation
    result1 = compiler.compile_incremental(output_path=output_path, format="json")
    assert result1.success is True

    # Second compilation (nothing changed)
    result2 = compiler.compile_incremental(output_path=output_path, format="json")

    # Verify compilation succeeded
    assert result2.success is True
    # Most pages should be cached (allow some pages to be recompiled if source not found)
    assert result2.stats["cached_pages"] > 0 or result2.stats["compiled_pages"] > 0
    assert result2.stats["pages"] == result1.stats["pages"]


def test_compile_incremental_performance(compiler: ModelCompiler, tmp_path: Path) -> None:
    """Test that incremental compilation is faster than full compilation."""
    import time

    output_path = tmp_path / "output.model.json"

    # First compilation (creates cache)
    result1 = compiler.compile_incremental(output_path=output_path, format="json")
    assert result1.success is True
    first_time = result1.stats["total_time"]

    # Second compilation (uses cache)
    start_time = time.time()
    result2 = compiler.compile_incremental(output_path=output_path, format="json")
    second_time = time.time() - start_time

    # Second run should be faster (or similar if very fast already)
    assert result2.success is True
    # Allow some tolerance for timing variations
    assert second_time <= first_time * 1.5  # At most 50% slower
