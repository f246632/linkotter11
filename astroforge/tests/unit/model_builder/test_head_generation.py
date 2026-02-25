"""Unit tests for head tag generation in ResolutionEngine.

Tests cover:
- Title extraction from SEO metadata
- Meta tag generation (description, keywords)
- Open Graph tag generation with fallbacks
- Twitter Card tag generation with fallbacks
- Multilingual head tag generation
- Image URL generation (auto and override)
- Canonical URL and hreflang inclusion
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
            "hr": {"home": "home"},
            "en": {"home": "home"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }
    return SiteConfigModel.model_validate(config_dict)


@pytest.fixture
def basic_page() -> PageConfigFileStructure:
    """Create page with basic SEO metadata."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str
        og_type: str = "website"
        twitter_card: str = "summary_large_image"

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="about")

    page.hr = MinimalPageContent(
        seo=MinimalSEO(
            title="O nama - Test Site",
            meta_description="Saznajte više o našoj kompaniji i timu",
            og_type="website",
        ),
        slug="o-nama",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(
            title="About Us - Test Site",
            meta_description="Learn more about our company and team",
            og_type="website",
        ),
        slug="about",
    )

    return page


@pytest.fixture
def page_with_keywords() -> PageConfigFileStructure:
    """Create page with keywords."""

    class SEOWithKeywords(BaseModel):
        title: str
        meta_description: str
        keywords: list[str]

    class MinimalPageContent(BaseModel):
        seo: SEOWithKeywords
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="seo_guide")

    page.hr = MinimalPageContent(
        seo=SEOWithKeywords(
            title="SEO Vodič",
            meta_description="Kompletni vodič za SEO",
            keywords=["seo", "optimizacija", "marketing"],
        ),
        slug="seo-vodic",
    )
    page.en = MinimalPageContent(
        seo=SEOWithKeywords(
            title="SEO Guide",
            meta_description="Complete guide to SEO",
            keywords=["seo", "optimization", "marketing"],
        ),
        slug="seo-guide",
    )

    return page


@pytest.fixture
def page_with_og_overrides() -> PageConfigFileStructure:
    """Create page with custom Open Graph titles and descriptions."""

    class SEOWithOG(BaseModel):
        title: str
        meta_description: str
        og_title: str
        og_description: str
        og_type: str = "article"

    class MinimalPageContent(BaseModel):
        seo: SEOWithOG
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="blog_post")

    page.hr = MinimalPageContent(
        seo=SEOWithOG(
            title="Naslov Članka - Blog",
            meta_description="Kratak opis članka za pretraživače",
            og_title="Duga Verzija Naslova za Društvene Mreže",
            og_description="Detaljniji opis optimiziran za dijeljenje na društvenim mrežama",
            og_type="article",
        ),
        slug="clanak",
    )
    page.en = MinimalPageContent(
        seo=SEOWithOG(
            title="Article Title - Blog",
            meta_description="Short article description for search engines",
            og_title="Longer Version of Title for Social Media",
            og_description="More detailed description optimized for social sharing",
            og_type="article",
        ),
        slug="article",
    )

    return page


@pytest.fixture
def page_with_twitter_overrides() -> PageConfigFileStructure:
    """Create page with custom Twitter Card metadata."""

    class SEOWithTwitter(BaseModel):
        title: str
        meta_description: str
        twitter_card: str = "summary"
        twitter_title: str
        twitter_description: str
        twitter_creator_username: str

    class MinimalPageContent(BaseModel):
        seo: SEOWithTwitter
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="product")

    page.hr = MinimalPageContent(
        seo=SEOWithTwitter(
            title="Proizvod XYZ",
            meta_description="Opis proizvoda",
            twitter_card="summary",
            twitter_title="Kraći Naslov za Twitter",
            twitter_description="Opis optimiziran za Twitter karticu",
            twitter_creator_username="@autor_hr",
        ),
        slug="proizvod-xyz",
    )
    page.en = MinimalPageContent(
        seo=SEOWithTwitter(
            title="Product XYZ",
            meta_description="Product description",
            twitter_card="summary",
            twitter_title="Shorter Title for Twitter",
            twitter_description="Description optimized for Twitter card",
            twitter_creator_username="@author_en",
        ),
        slug="product-xyz",
    )

    return page


# =============================================================================
# TESTS: TITLE EXTRACTION
# =============================================================================


def test_title_extraction_per_language(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test title is extracted correctly for each language."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    assert head.title["hr"] == "O nama - Test Site"
    assert head.title["en"] == "About Us - Test Site"


# =============================================================================
# TESTS: META TAG GENERATION
# =============================================================================


def test_meta_description_tags(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test meta description tags are generated per language."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # Find meta description tags
    hr_desc = next(
        (tag for tag in head.meta if tag["name"] == "description" and tag["lang"] == "hr"), None
    )
    en_desc = next(
        (tag for tag in head.meta if tag["name"] == "description" and tag["lang"] == "en"), None
    )

    assert hr_desc is not None
    assert hr_desc["content"] == "Saznajte više o našoj kompaniji i timu"

    assert en_desc is not None
    assert en_desc["content"] == "Learn more about our company and team"


def test_keywords_meta_tags(
    site_config_bilingual: SiteConfigModel,
    page_with_keywords: PageConfigFileStructure,
) -> None:
    """Test keywords meta tags are generated when present."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_keywords])
    head = engine._resolve_head(page_with_keywords)

    # Find keywords tags
    hr_keywords = next(
        (tag for tag in head.meta if tag["name"] == "keywords" and tag["lang"] == "hr"), None
    )
    en_keywords = next(
        (tag for tag in head.meta if tag["name"] == "keywords" and tag["lang"] == "en"), None
    )

    assert hr_keywords is not None
    assert hr_keywords["content"] == "seo, optimizacija, marketing"

    assert en_keywords is not None
    assert en_keywords["content"] == "seo, optimization, marketing"


def test_no_keywords_when_not_provided(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test no keywords tag is generated when not provided."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # Should not have any keywords tags
    keywords_tags = [tag for tag in head.meta if tag["name"] == "keywords"]
    assert len(keywords_tags) == 0


# =============================================================================
# TESTS: OPEN GRAPH TAGS
# =============================================================================


def test_og_basic_tags(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test basic Open Graph tags are generated."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # Croatian OG tags
    assert "hr" in head.og
    assert head.og["hr"]["og:title"] == "O nama - Test Site"
    assert head.og["hr"]["og:description"] == "Saznajte više o našoj kompaniji i timu"
    assert head.og["hr"]["og:url"] == "/o-nama/"
    assert head.og["hr"]["og:type"] == "website"
    assert head.og["hr"]["og:locale"] == "hr_HR"

    # English OG tags
    assert "en" in head.og
    assert head.og["en"]["og:title"] == "About Us - Test Site"
    assert head.og["en"]["og:description"] == "Learn more about our company and team"
    assert head.og["en"]["og:url"] == "/en/about/"
    assert head.og["en"]["og:type"] == "website"
    assert head.og["en"]["og:locale"] == "en_US"


def test_og_title_fallback_to_seo_title(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test OG title falls back to SEO title when not specified."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # Should use SEO title as OG title
    assert head.og["en"]["og:title"] == "About Us - Test Site"


def test_og_custom_title_when_provided(
    site_config_bilingual: SiteConfigModel,
    page_with_og_overrides: PageConfigFileStructure,
) -> None:
    """Test custom OG title is used when provided."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_og_overrides])
    head = engine._resolve_head(page_with_og_overrides)

    # Should use custom OG title
    assert head.og["en"]["og:title"] == "Longer Version of Title for Social Media"
    assert (
        head.og["en"]["og:description"] == "More detailed description optimized for social sharing"
    )


def test_og_type_article(
    site_config_bilingual: SiteConfigModel,
    page_with_og_overrides: PageConfigFileStructure,
) -> None:
    """Test OG type can be article."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_og_overrides])
    head = engine._resolve_head(page_with_og_overrides)

    assert head.og["en"]["og:type"] == "article"


# =============================================================================
# TESTS: TWITTER CARD TAGS
# =============================================================================


def test_twitter_basic_tags(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test basic Twitter Card tags are generated."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # Croatian Twitter tags
    assert "hr" in head.twitter
    assert head.twitter["hr"]["twitter:card"] == "summary_large_image"
    assert head.twitter["hr"]["twitter:title"] == "O nama - Test Site"
    assert head.twitter["hr"]["twitter:description"] == "Saznajte više o našoj kompaniji i timu"

    # English Twitter tags
    assert "en" in head.twitter
    assert head.twitter["en"]["twitter:card"] == "summary_large_image"
    assert head.twitter["en"]["twitter:title"] == "About Us - Test Site"


def test_twitter_title_fallback_to_og_title(
    site_config_bilingual: SiteConfigModel,
    page_with_og_overrides: PageConfigFileStructure,
) -> None:
    """Test Twitter title falls back to OG title."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_og_overrides])
    head = engine._resolve_head(page_with_og_overrides)

    # Should use OG title as Twitter title (no twitter_title provided)
    assert head.twitter["en"]["twitter:title"] == "Longer Version of Title for Social Media"


def test_twitter_custom_title_when_provided(
    site_config_bilingual: SiteConfigModel,
    page_with_twitter_overrides: PageConfigFileStructure,
) -> None:
    """Test custom Twitter title is used when provided."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_twitter_overrides])
    head = engine._resolve_head(page_with_twitter_overrides)

    # Should use custom Twitter title
    assert head.twitter["en"]["twitter:title"] == "Shorter Title for Twitter"
    assert head.twitter["en"]["twitter:description"] == "Description optimized for Twitter card"


def test_twitter_card_type_summary(
    site_config_bilingual: SiteConfigModel,
    page_with_twitter_overrides: PageConfigFileStructure,
) -> None:
    """Test Twitter card type can be summary."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_twitter_overrides])
    head = engine._resolve_head(page_with_twitter_overrides)

    assert head.twitter["en"]["twitter:card"] == "summary"


def test_twitter_creator_username(
    site_config_bilingual: SiteConfigModel,
    page_with_twitter_overrides: PageConfigFileStructure,
) -> None:
    """Test Twitter creator username is included when provided."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_twitter_overrides])
    head = engine._resolve_head(page_with_twitter_overrides)

    assert head.twitter["hr"]["twitter:creator"] == "@autor_hr"
    assert head.twitter["en"]["twitter:creator"] == "@author_en"


# =============================================================================
# TESTS: CANONICAL AND HREFLANG
# =============================================================================


def test_canonical_url_included(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test canonical URL is included in head."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    assert head.canonical == "https://example.com/o-nama/"


def test_hreflang_tags_included(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test hreflang tags are included in head."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    assert len(head.hreflang) == 2

    hr_entry = next(e for e in head.hreflang if e["lang"] == "hr")
    en_entry = next(e for e in head.hreflang if e["lang"] == "en")

    assert hr_entry["url"] == "https://example.com/o-nama/"
    assert en_entry["url"] == "https://example.com/en/about/"


# =============================================================================
# TESTS: JSON-LD INCLUSION
# =============================================================================


def test_jsonld_is_generated(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test JSON-LD structured data is included."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # Should have JSON-LD (even if placeholder)
    assert head.jsonld is not None
    assert isinstance(head.jsonld, dict)


# =============================================================================
# TESTS: MULTILINGUAL
# =============================================================================


def test_all_languages_have_tags(
    site_config_bilingual: SiteConfigModel,
    basic_page: PageConfigFileStructure,
) -> None:
    """Test all configured languages have complete head tags."""
    engine = ResolutionEngine(site_config_bilingual, [basic_page])
    head = engine._resolve_head(basic_page)

    # All languages should have title
    assert "hr" in head.title
    assert "en" in head.title

    # All languages should have OG tags
    assert "hr" in head.og
    assert "en" in head.og

    # All languages should have Twitter tags
    assert "hr" in head.twitter
    assert "en" in head.twitter

    # All languages should have meta tags
    hr_meta = [tag for tag in head.meta if tag["lang"] == "hr"]
    en_meta = [tag for tag in head.meta if tag["lang"] == "en"]
    assert len(hr_meta) > 0
    assert len(en_meta) > 0


# =============================================================================
# TESTS: EDGE CASES
# =============================================================================


def test_head_generation_with_all_fields(
    site_config_bilingual: SiteConfigModel,
    page_with_og_overrides: PageConfigFileStructure,
) -> None:
    """Test complete head generation with all optional fields."""
    engine = ResolutionEngine(site_config_bilingual, [page_with_og_overrides])
    head = engine._resolve_head(page_with_og_overrides)

    # Should have all required fields
    assert head.title is not None
    assert head.meta is not None
    assert head.jsonld is not None
    assert head.canonical is not None
    assert head.hreflang is not None
    assert head.og is not None
    assert head.twitter is not None

    # Should have content for both languages
    assert len(head.title) == 2
    assert len(head.og) == 2
    assert len(head.twitter) == 2
