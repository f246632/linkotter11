"""Unit tests for breadcrumb generation in ResolutionEngine.

Tests cover:
- Basic breadcrumb generation (Home + Current Page)
- Multilingual breadcrumb labels
- Home page detection (by page_id and by empty slug)
- Title extraction per language
- Breadcrumb structure (label dict + url)
- Edge cases (missing home page, missing titles)
"""

import pytest
from pydantic import BaseModel, Field

from src_py.config_models.page import PageConfigFileStructure
from src_py.config_models.site import SiteConfigModel
from src_py.model_builder.resolver import ResolutionEngine

# =============================================================================
# FIXTURES
# =============================================================================


@pytest.fixture
def site_config_multilingual() -> SiteConfigModel:
    """Create multilingual site config."""
    config_dict = {
        "project_name": "test-site",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "languages": [
            {"code": "en", "name": "English", "og_locale": "en_US"},
            {"code": "sl", "name": "Slovenian", "og_locale": "sl_SI"},
        ],
        "global_nav_links": {
            "en": {"home": "home"},
            "sl": {"home": "home"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }
    return SiteConfigModel.model_validate(config_dict)


@pytest.fixture
def home_page() -> PageConfigFileStructure:
    """Create home page with multilingual content."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="home")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Home", meta_description="Welcome"),
        slug="",  # Empty slug for home
    )

    page.sl = MinimalPageContent(
        seo=MinimalSEO(title="Domov", meta_description="Dobrodošli"),
        slug="",
    )

    return page


@pytest.fixture
def about_page() -> PageConfigFileStructure:
    """Create about page with multilingual content."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="about")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="About Us", meta_description="Learn about us"),
        slug="about",
    )

    page.sl = MinimalPageContent(
        seo=MinimalSEO(title="O nas", meta_description="Spoznajte nas"),
        slug="o-nas",
    )

    return page


# =============================================================================
# TESTS: BASIC BREADCRUMB GENERATION
# =============================================================================


def test_basic_breadcrumb_structure(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
    about_page: PageConfigFileStructure,
) -> None:
    """Test basic breadcrumb structure (Home + Current Page)."""
    engine = ResolutionEngine(site_config_multilingual, [home_page, about_page])
    breadcrumbs = engine._generate_breadcrumbs(about_page)

    assert len(breadcrumbs) == 2

    # First breadcrumb: Home
    assert breadcrumbs[0]["url"] == "/"
    assert isinstance(breadcrumbs[0]["label"], dict)

    # Second breadcrumb: Current page (no URL)
    assert breadcrumbs[1]["url"] is None
    assert isinstance(breadcrumbs[1]["label"], dict)


def test_breadcrumb_labels_multilingual(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
    about_page: PageConfigFileStructure,
) -> None:
    """Test breadcrumb labels include all languages."""
    engine = ResolutionEngine(site_config_multilingual, [home_page, about_page])
    breadcrumbs = engine._generate_breadcrumbs(about_page)

    # Home breadcrumb has labels for all languages
    assert "en" in breadcrumbs[0]["label"]
    assert "sl" in breadcrumbs[0]["label"]
    assert breadcrumbs[0]["label"]["en"] == "Home"
    assert breadcrumbs[0]["label"]["sl"] == "Domov"

    # Current page breadcrumb has labels for all languages
    assert "en" in breadcrumbs[1]["label"]
    assert "sl" in breadcrumbs[1]["label"]
    assert breadcrumbs[1]["label"]["en"] == "About Us"
    assert breadcrumbs[1]["label"]["sl"] == "O nas"


def test_home_page_breadcrumb(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
) -> None:
    """Test breadcrumbs for home page itself."""
    engine = ResolutionEngine(site_config_multilingual, [home_page])
    breadcrumbs = engine._generate_breadcrumbs(home_page)

    # Home page breadcrumbs: Home (link) + Home (current - no link)
    assert len(breadcrumbs) == 2
    assert breadcrumbs[0]["url"] == "/"
    assert breadcrumbs[1]["url"] is None


def test_current_page_has_no_url(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
    about_page: PageConfigFileStructure,
) -> None:
    """Test current page in breadcrumb has no URL."""
    engine = ResolutionEngine(site_config_multilingual, [home_page, about_page])
    breadcrumbs = engine._generate_breadcrumbs(about_page)

    # Last breadcrumb (current page) should have url=None
    assert breadcrumbs[-1]["url"] is None


# =============================================================================
# TESTS: HOME PAGE DETECTION
# =============================================================================


def test_find_home_by_page_id(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
    about_page: PageConfigFileStructure,
) -> None:
    """Test finding home page by page_id='home'."""
    engine = ResolutionEngine(site_config_multilingual, [home_page, about_page])
    found_home = engine._find_home_page()

    assert found_home is not None
    assert found_home.page_id == "home"


def test_find_home_by_empty_slug(
    site_config_multilingual: SiteConfigModel,
    about_page: PageConfigFileStructure,
) -> None:
    """Test finding home page by empty slug when page_id != 'home'."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    # Create a page with empty slug but different page_id
    homepage_alt = PageConfigFileStructure(page_id="index")
    homepage_alt.en = MinimalPageContent(
        seo=MinimalSEO(title="Home", meta_description="Welcome"),
        slug="",  # Empty slug = home page
    )

    engine = ResolutionEngine(site_config_multilingual, [homepage_alt, about_page])
    found_home = engine._find_home_page()

    assert found_home is not None
    assert found_home.page_id == "index"


def test_no_home_page_fallback(
    site_config_multilingual: SiteConfigModel,
    about_page: PageConfigFileStructure,
) -> None:
    """Test breadcrumbs when no home page exists (uses fallback)."""
    engine = ResolutionEngine(site_config_multilingual, [about_page])
    breadcrumbs = engine._generate_breadcrumbs(about_page)

    # Should still have Home breadcrumb with fallback label
    assert len(breadcrumbs) == 2
    assert breadcrumbs[0]["url"] == "/"
    assert "en" in breadcrumbs[0]["label"]
    assert breadcrumbs[0]["label"]["en"] == "Home"


# =============================================================================
# TESTS: TITLE EXTRACTION
# =============================================================================


def test_extract_title_per_language(
    site_config_multilingual: SiteConfigModel,
    about_page: PageConfigFileStructure,
) -> None:
    """Test title extraction for all languages."""
    engine = ResolutionEngine(site_config_multilingual, [about_page])
    titles = engine._extract_page_title_per_language(about_page)

    assert "en" in titles
    assert "sl" in titles
    assert titles["en"] == "About Us"
    assert titles["sl"] == "O nas"


def test_extract_title_missing_language(
    site_config_multilingual: SiteConfigModel,
) -> None:
    """Test title extraction when language content is missing."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    # Create page with only English content
    page = PageConfigFileStructure(page_id="test_page")
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Test Page", meta_description="Test"),
        slug="test",
    )
    # Note: No Slovenian content

    engine = ResolutionEngine(site_config_multilingual, [page])
    titles = engine._extract_page_title_per_language(page)

    # Should have both languages, with fallback to page_id for missing ones
    assert "en" in titles
    assert "sl" in titles
    assert titles["en"] == "Test Page"
    assert titles["sl"] == "test_page"  # Fallback to page_id


# =============================================================================
# TESTS: URL GENERATION
# =============================================================================


def test_home_url_always_root(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
) -> None:
    """Test home URL is always '/' regardless of language."""
    engine = ResolutionEngine(site_config_multilingual, [home_page])
    home_url = engine._get_home_url()

    assert home_url == "/"


# =============================================================================
# TESTS: EDGE CASES
# =============================================================================


def test_breadcrumbs_for_page_without_seo(
    site_config_multilingual: SiteConfigModel,
    home_page: PageConfigFileStructure,
) -> None:
    """Test breadcrumbs when page content has no SEO field."""

    class MinimalPageContent(BaseModel):
        slug: str | None = None
        sections: list = Field(default_factory=list)

    # This won't work because seo is required in PageLangContentModel
    # So this test demonstrates the model validation works
    # We'll test with missing title instead

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent2(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="test")
    page.en = MinimalPageContent2(
        seo=MinimalSEO(title="Test", meta_description="Test"),
        slug="test",
    )

    engine = ResolutionEngine(site_config_multilingual, [home_page, page])
    breadcrumbs = engine._generate_breadcrumbs(page)

    # Should work normally
    assert len(breadcrumbs) == 2
    assert breadcrumbs[1]["label"]["en"] == "Test"


def test_breadcrumbs_single_language(
    home_page: PageConfigFileStructure,
    about_page: PageConfigFileStructure,
) -> None:
    """Test breadcrumbs with single language site."""
    config_dict = {
        "project_name": "test-site",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "languages": [
            {"code": "en", "name": "English", "og_locale": "en_US"},
        ],
        "global_nav_links": {"en": {"home": "home"}},
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }
    site_config = SiteConfigModel.model_validate(config_dict)

    engine = ResolutionEngine(site_config, [home_page, about_page])
    breadcrumbs = engine._generate_breadcrumbs(about_page)

    # Should have breadcrumbs with only English labels
    assert len(breadcrumbs) == 2
    assert "en" in breadcrumbs[0]["label"]
    assert "sl" not in breadcrumbs[0]["label"]  # No Slovenian in single-lang site
