"""Unit tests for URL resolution in ResolutionEngine.

Tests cover:
- Regular page URL generation
- Homepage URL generation (empty slug)
- Multilingual URL generation
- Collection item URL generation (ADR-005 flattening)
- URL caching
- Hreflang tag generation
- Canonical URL generation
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
def site_config_bilingual() -> SiteConfigModel:
    """Create bilingual site config (Croatian + English)."""
    # Create minimal site config for testing
    config_dict = {
        "project_name": "test-site",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "languages": [
            {"code": "hr", "name": "Hrvatski", "og_locale": "hr_HR"},
            {"code": "en", "name": "English", "og_locale": "en_US"},
        ],
        "global_nav_links": {
            "hr": {"home": "home"},  # Simple string page_id
            "en": {"home": "home"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }
    return SiteConfigModel.model_validate(config_dict)


@pytest.fixture
def home_page() -> PageConfigFileStructure:
    """Create homepage config with empty slugs."""

    # Create minimal SEO model
    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(
        page_id="home",
        is_home=True,
    )

    # Add language content
    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Početna", meta_description="Opis"),
        slug="",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Home", meta_description="Description"),
        slug="",
    )

    return page


@pytest.fixture
def about_page() -> PageConfigFileStructure:
    """Create regular page with different slugs per language."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="about")

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="O nama", meta_description="Opis"),
        slug="o-nama",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="About", meta_description="Description"),
        slug="about",
    )

    return page


@pytest.fixture
def blog_post() -> PageConfigFileStructure:
    """Create collection item (blog post) with multilingual slugs."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="astro_vs_nextjs")  # Use underscore per pattern

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Astro vs Next.js", meta_description="Usporedba"),
        slug="astro-vs-nextjs-2026",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Astro vs Next.js", meta_description="Comparison"),
        slug="astro-vs-nextjs-2026",
    )

    return page


# =============================================================================
# TESTS: HOMEPAGE URL GENERATION
# =============================================================================


def test_homepage_url_default_language(
    site_config_bilingual: SiteConfigModel, home_page: PageConfigFileStructure
) -> None:
    """Test homepage URL for default language is root /."""
    engine = ResolutionEngine(site_config_bilingual, [home_page])
    url = engine._resolve_urls(home_page)

    assert url.path["hr"] == "/"
    assert "home" not in url.path["hr"]
    assert url.canonical == "https://example.com/"


def test_homepage_url_secondary_language(
    site_config_bilingual: SiteConfigModel, home_page: PageConfigFileStructure
) -> None:
    """Test homepage URL for secondary language has lang prefix."""
    engine = ResolutionEngine(site_config_bilingual, [home_page])
    url = engine._resolve_urls(home_page)

    assert url.path["en"] == "/en/"
    assert url.canonical == "https://example.com/"  # Still default lang


def test_homepage_hreflang(
    site_config_bilingual: SiteConfigModel, home_page: PageConfigFileStructure
) -> None:
    """Test hreflang tags generated correctly for homepage."""
    engine = ResolutionEngine(site_config_bilingual, [home_page])
    url = engine._resolve_urls(home_page)

    assert len(url.hreflang) == 2

    # Find Croatian and English entries
    hr_entry = next(e for e in url.hreflang if e["lang"] == "hr")
    en_entry = next(e for e in url.hreflang if e["lang"] == "en")

    assert hr_entry["url"] == "https://example.com/"
    assert en_entry["url"] == "https://example.com/en/"


# =============================================================================
# TESTS: REGULAR PAGE URL GENERATION
# =============================================================================


def test_regular_page_default_language(
    site_config_bilingual: SiteConfigModel, about_page: PageConfigFileStructure
) -> None:
    """Test regular page URL for default language has no lang prefix."""
    engine = ResolutionEngine(site_config_bilingual, [about_page])
    url = engine._resolve_urls(about_page)

    assert url.path["hr"] == "/o-nama/"
    assert not url.path["hr"].startswith("/hr/")


def test_regular_page_secondary_language(
    site_config_bilingual: SiteConfigModel, about_page: PageConfigFileStructure
) -> None:
    """Test regular page URL for secondary language has lang prefix."""
    engine = ResolutionEngine(site_config_bilingual, [about_page])
    url = engine._resolve_urls(about_page)

    assert url.path["en"] == "/en/about/"
    assert url.path["en"].startswith("/en/")


def test_regular_page_canonical(
    site_config_bilingual: SiteConfigModel, about_page: PageConfigFileStructure
) -> None:
    """Test canonical URL always points to default language."""
    engine = ResolutionEngine(site_config_bilingual, [about_page])
    url = engine._resolve_urls(about_page)

    assert url.canonical == "https://example.com/o-nama/"
    assert "/en/" not in url.canonical


def test_regular_page_hreflang(
    site_config_bilingual: SiteConfigModel, about_page: PageConfigFileStructure
) -> None:
    """Test hreflang tags for regular page."""
    engine = ResolutionEngine(site_config_bilingual, [about_page])
    url = engine._resolve_urls(about_page)

    hr_entry = next(e for e in url.hreflang if e["lang"] == "hr")
    en_entry = next(e for e in url.hreflang if e["lang"] == "en")

    assert hr_entry["url"] == "https://example.com/o-nama/"
    assert en_entry["url"] == "https://example.com/en/about/"


# =============================================================================
# TESTS: COLLECTION ITEM URL GENERATION (ADR-005 FLATTENING)
# =============================================================================


def test_collection_item_flattened_l1(
    site_config_bilingual: SiteConfigModel, blog_post: PageConfigFileStructure
) -> None:
    """Test collection items are flattened to L1 (ADR-005)."""
    engine = ResolutionEngine(site_config_bilingual, [blog_post])
    url = engine._resolve_urls(blog_post)

    # Should be /slug/ NOT /blog/slug/
    assert url.path["hr"] == "/astro-vs-nextjs-2026/"
    assert "/blog/" not in url.path["hr"]

    assert url.path["en"] == "/en/astro-vs-nextjs-2026/"
    assert "/blog/" not in url.path["en"]


def test_collection_item_canonical(
    site_config_bilingual: SiteConfigModel, blog_post: PageConfigFileStructure
) -> None:
    """Test canonical URL for collection item."""
    engine = ResolutionEngine(site_config_bilingual, [blog_post])
    url = engine._resolve_urls(blog_post)

    assert url.canonical == "https://example.com/astro-vs-nextjs-2026/"


# =============================================================================
# TESTS: URL CACHING
# =============================================================================


def test_url_caching(
    site_config_bilingual: SiteConfigModel, about_page: PageConfigFileStructure
) -> None:
    """Test URLs are cached to avoid regeneration."""
    engine = ResolutionEngine(site_config_bilingual, [about_page])

    # First call - not cached
    url1 = engine._resolve_urls(about_page)

    # Second call - should return cached version
    url2 = engine._resolve_urls(about_page)

    # Should be the exact same object
    assert url1 is url2

    # Cache should contain entry
    cache_key = f"url:{about_page.page_id}"
    assert cache_key in engine.url_cache


# =============================================================================
# TESTS: ERROR HANDLING
# =============================================================================


def test_missing_language_content(
    site_config_bilingual: SiteConfigModel,
) -> None:
    """Test error raised when page missing content for language."""
    page = PageConfigFileStructure(page_id="incomplete")

    # Only add Croatian content, missing English
    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Test", meta_description="Test"),
        slug="test",
    )

    engine = ResolutionEngine(site_config_bilingual, [page])

    with pytest.raises(ValueError, match="missing content for language 'en'"):
        engine._resolve_urls(page)


# =============================================================================
# TESTS: SLUG EDGE CASES
# =============================================================================


def test_slug_with_trailing_slash_stripped(
    site_config_bilingual: SiteConfigModel,
) -> None:
    """Test slugs with trailing slashes are handled correctly."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="test")
    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Test", meta_description="Test"),
        slug="test-page/",  # Trailing slash
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Test", meta_description="Test"),
        slug="/test-page",  # Leading slash
    )

    engine = ResolutionEngine(site_config_bilingual, [page])
    url = engine._resolve_urls(page)

    # Both should be normalized to /test-page/
    assert url.path["hr"] == "/test-page/"
    assert url.path["en"] == "/en/test-page/"


def test_none_slug_treated_as_homepage(
    site_config_bilingual: SiteConfigModel,
) -> None:
    """Test None slug is treated same as empty string (homepage)."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="home_alt", is_home=False)  # Use underscore per pattern
    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Test", meta_description="Test"),
        slug=None,
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Test", meta_description="Test"),
        slug=None,
    )

    engine = ResolutionEngine(site_config_bilingual, [page])
    url = engine._resolve_urls(page)

    # None slug should result in homepage-style URLs
    assert url.path["hr"] == "/"
    assert url.path["en"] == "/en/"
