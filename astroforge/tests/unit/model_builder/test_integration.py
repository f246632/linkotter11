"""Integration tests for ResolutionEngine.resolve_page().

Tests cover end-to-end page resolution including:
- Complete ResolvedPage structure
- Integration of all resolution phases (URL, Head, Sections, Breadcrumbs)
- Regular pages (non-collection)
- Multilingual pages
- Pages with references
- Pages with sections
- Edge cases and error handling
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
def site_config_full() -> SiteConfigModel:
    """Create full site config with identity."""

    class SchemaIdentity(BaseModel):
        type: str = "Organization"
        name: str
        logo_url: str | None = None
        same_as: list[str] | None = None

    config_dict = {
        "project_name": "test-site",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "logo_url": "https://example.com/logo.png",
        "languages": [
            {"code": "en", "name": "English", "og_locale": "en_US"},
            {"code": "sl", "name": "Slovenian", "og_locale": "sl_SI"},
        ],
        "global_nav_links": {
            "en": {"home": "home", "about": "about"},
            "sl": {"home": "home", "about": "about"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }

    config = SiteConfigModel.model_validate(config_dict)

    # Add site identity
    config.site_identity = SchemaIdentity(
        name="ACME Corporation",
        logo_url="https://example.com/acme-logo.png",
        same_as=["https://facebook.com/acme", "https://twitter.com/acme"],
    )

    return config


@pytest.fixture
def home_page_complete() -> PageConfigFileStructure:
    """Create complete home page with all features."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str
        keywords: list[str] = Field(default_factory=list)
        og_type: str = "website"
        twitter_card: str = "summary_large_image"

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="home")

    page.en = MinimalPageContent(
        seo=MinimalSEO(
            title="Home",
            meta_description="Welcome to our website",
            keywords=["home", "welcome", "main"],
        ),
        slug="",
    )

    page.sl = MinimalPageContent(
        seo=MinimalSEO(
            title="Domov",
            meta_description="Dobrodošli na našo spletno stran",
            keywords=["domov", "dobrodošli", "glavna"],
        ),
        slug="",
    )

    return page


@pytest.fixture
def about_page_with_sections() -> PageConfigFileStructure:
    """Create about page with sections."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str
        og_title: str | None = None
        twitter_title: str | None = None

    class SectionContent(BaseModel):
        title: str
        description: str

    class SimpleSection(BaseModel):
        type: str
        id: str
        content: SectionContent

    class PageContentWithSections(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SimpleSection]

    page = PageConfigFileStructure(page_id="about")

    page.en = PageContentWithSections(
        seo=MinimalSEO(
            title="About Us",
            meta_description="Learn about our company",
            og_title="About ACME Corp",
        ),
        slug="about",
        sections=[
            SimpleSection(
                type="hero",
                id="about-hero",
                content=SectionContent(
                    title="About Our Company",
                    description="We are a leading technology company",
                ),
            ),
            SimpleSection(
                type="team",
                id="our-team",
                content=SectionContent(
                    title="Our Team",
                    description="Meet the people behind ACME",
                ),
            ),
        ],
    )

    page.sl = PageContentWithSections(
        seo=MinimalSEO(
            title="O nas",
            meta_description="Spoznajte naše podjetje",
            og_title="O podjetju ACME",
        ),
        slug="o-nas",
        sections=[
            SimpleSection(
                type="hero",
                id="about-hero",
                content=SectionContent(
                    title="O našem podjetju",
                    description="Smo vodilno tehnološko podjetje",
                ),
            ),
            SimpleSection(
                type="team",
                id="our-team",
                content=SectionContent(
                    title="Naša ekipa",
                    description="Spoznajte ljudi za ACME",
                ),
            ),
        ],
    )

    return page


@pytest.fixture
def blog_post_with_references() -> PageConfigFileStructure:
    """Create blog post with author reference."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class SectionContentWithRef(BaseModel):
        title: str
        author: str  # Reference to author page

    class SectionWithRef(BaseModel):
        type: str
        id: str
        content: SectionContentWithRef

    class PageContentWithRefs(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SectionWithRef]

    page = PageConfigFileStructure(page_id="my_post", schema_type="BlogPosting")

    page.en = PageContentWithRefs(
        seo=MinimalSEO(
            title="My First Blog Post",
            meta_description="This is my first post",
        ),
        slug="my-first-post",
        sections=[
            SectionWithRef(
                type="article",
                id="main-article",
                content=SectionContentWithRef(
                    title="My First Blog Post",
                    author="john_doe",  # Reference
                ),
            ),
        ],
    )

    page.sl = PageContentWithRefs(
        seo=MinimalSEO(
            title="Moja prva objava",
            meta_description="To je moja prva objava",
        ),
        slug="moja-prva-objava",
        sections=[
            SectionWithRef(
                type="article",
                id="main-article",
                content=SectionContentWithRef(
                    title="Moja prva objava",
                    author="john_doe",
                ),
            ),
        ],
    )

    return page


@pytest.fixture
def author_page() -> PageConfigFileStructure:
    """Create author page to be referenced."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="john_doe")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="John Doe", meta_description="Author profile"),
        slug="john-doe",
    )

    page.sl = MinimalPageContent(
        seo=MinimalSEO(title="John Doe", meta_description="Profil avtorja"),
        slug="john-doe",
    )

    return page


# =============================================================================
# TESTS: COMPLETE PAGE RESOLUTION
# =============================================================================


def test_resolve_page_complete_structure(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test complete ResolvedPage structure."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    # Check all major components present
    assert resolved.id == "about"
    assert resolved.type == "regular"
    assert resolved.url is not None
    assert resolved.head is not None
    assert resolved.sections is not None
    assert resolved.breadcrumbs is not None
    assert resolved.navigation is not None  # Empty dict from placeholder
    assert resolved.collection_items is None  # Regular page, not collection
    assert resolved.collection_metadata is None


def test_resolved_page_urls(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test URL resolution in resolved page."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    # Check URL structure (field is 'path' not 'paths')
    assert "en" in resolved.url.path
    assert "sl" in resolved.url.path
    assert resolved.url.path["en"] == "/about/"
    assert resolved.url.path["sl"] == "/sl/o-nas/"
    assert resolved.url.canonical == "https://example.com/about/"
    assert len(resolved.url.hreflang) == 2


def test_resolved_page_head(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test head tag generation in resolved page."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    # Check head structure
    assert "en" in resolved.head.title
    assert "sl" in resolved.head.title
    assert resolved.head.title["en"] == "About Us"
    assert resolved.head.title["sl"] == "O nas"
    assert len(resolved.head.meta) > 0
    assert resolved.head.jsonld is not None
    assert resolved.head.canonical == "https://example.com/about/"


def test_resolved_page_sections(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test section resolution in resolved page."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    # Check sections
    assert len(resolved.sections) == 2
    assert resolved.sections[0].type == "hero"
    assert resolved.sections[0].data["id"] == "about-hero"
    assert resolved.sections[1].type == "team"
    assert resolved.sections[1].data["id"] == "our-team"


def test_resolved_page_breadcrumbs(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test breadcrumb generation in resolved page."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    # Check breadcrumbs
    assert len(resolved.breadcrumbs) == 2
    assert resolved.breadcrumbs[0]["url"] == "/"  # Home
    assert resolved.breadcrumbs[0]["label"]["en"] == "Home"
    assert resolved.breadcrumbs[1]["url"] is None  # Current page
    assert resolved.breadcrumbs[1]["label"]["en"] == "About Us"


# =============================================================================
# TESTS: REFERENCE RESOLUTION INTEGRATION
# =============================================================================


def test_resolved_page_with_references(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    author_page: PageConfigFileStructure,
    blog_post_with_references: PageConfigFileStructure,
) -> None:
    """Test reference resolution in complete page."""
    engine = ResolutionEngine(
        site_config_full, [home_page_complete, author_page, blog_post_with_references]
    )
    resolved = engine.resolve_page(blog_post_with_references)

    # Check that references in sections are resolved
    assert len(resolved.sections) == 1
    assert "author" in resolved.sections[0].data
    assert isinstance(resolved.sections[0].data["author"], dict)
    assert resolved.sections[0].data["author"]["page_id"] == "john_doe"


# =============================================================================
# TESTS: JSON-LD INTEGRATION
# =============================================================================


def test_resolved_page_jsonld_schema_type(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    blog_post_with_references: PageConfigFileStructure,
    author_page: PageConfigFileStructure,
) -> None:
    """Test JSON-LD schema type in resolved page."""
    engine = ResolutionEngine(
        site_config_full, [home_page_complete, author_page, blog_post_with_references]
    )
    resolved = engine.resolve_page(blog_post_with_references)

    # Check JSON-LD in head
    assert resolved.head.jsonld["@type"] == "BlogPosting"
    assert "headline" in resolved.head.jsonld
    assert "author" in resolved.head.jsonld


# =============================================================================
# TESTS: MULTILINGUAL INTEGRATION
# =============================================================================


def test_resolved_page_all_languages(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test all language variants are present."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    # Check all languages in URLs (field is 'path' not 'paths')
    assert "en" in resolved.url.path
    assert "sl" in resolved.url.path

    # Check all languages in head
    assert "en" in resolved.head.title
    assert "sl" in resolved.head.title

    # Check all languages in breadcrumbs
    assert "en" in resolved.breadcrumbs[0]["label"]
    assert "sl" in resolved.breadcrumbs[0]["label"]


# =============================================================================
# TESTS: HOME PAGE RESOLUTION
# =============================================================================


def test_resolve_home_page(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
) -> None:
    """Test home page resolution."""
    engine = ResolutionEngine(site_config_full, [home_page_complete])
    resolved = engine.resolve_page(home_page_complete)

    # Check home page specifics (field is 'path' not 'paths')
    assert resolved.id == "home"
    assert resolved.url.path["en"] == "/"
    assert resolved.url.path["sl"] == "/sl/"
    assert resolved.url.canonical == "https://example.com/"


# =============================================================================
# TESTS: PAGE TYPE DETECTION
# =============================================================================


def test_regular_page_type(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
) -> None:
    """Test regular page type detection."""
    engine = ResolutionEngine(site_config_full, [home_page_complete, about_page_with_sections])
    resolved = engine.resolve_page(about_page_with_sections)

    assert resolved.type == "regular"
    assert resolved.collection_items is None
    assert resolved.collection_metadata is None


def test_collection_page_type(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
) -> None:
    """Test collection page type detection."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    # Create collection page with content for all languages
    blog_page = PageConfigFileStructure(page_id="blog", collection_type="blog")
    blog_page.en = MinimalPageContent(
        seo=MinimalSEO(title="Blog", meta_description="Read our articles"),
        slug="blog",
    )
    blog_page.sl = MinimalPageContent(
        seo=MinimalSEO(title="Blog", meta_description="Preberite naše članke"),
        slug="blog",
    )

    engine = ResolutionEngine(site_config_full, [home_page_complete, blog_page])
    resolved = engine.resolve_page(blog_page)

    assert resolved.type == "collection"
    # Collection items are empty list (placeholder not yet implemented)
    assert resolved.collection_items == []
    assert resolved.collection_metadata == {}


# =============================================================================
# TESTS: ERROR HANDLING
# =============================================================================


def test_resolve_page_single_language(
    home_page_complete: PageConfigFileStructure,
) -> None:
    """Test page resolution with single language site."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    # Create single-language site config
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
    site_config_single = SiteConfigModel.model_validate(config_dict)

    # Create page with only English content (matches single-language config)
    page = PageConfigFileStructure(page_id="about")
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="About", meta_description="About us"),
        slug="about",
    )

    engine = ResolutionEngine(site_config_single, [home_page_complete, page])

    # Should work fine with single language
    resolved = engine.resolve_page(page)
    assert resolved.id == "about"
    # English URL should work (field is 'path' not 'paths')
    assert resolved.url.path["en"] == "/about/"


# =============================================================================
# TESTS: PERFORMANCE
# =============================================================================


def test_page_index_lookup_performance(
    site_config_full: SiteConfigModel,
    home_page_complete: PageConfigFileStructure,
    about_page_with_sections: PageConfigFileStructure,
    author_page: PageConfigFileStructure,
) -> None:
    """Test O(1) page lookup via index."""
    engine = ResolutionEngine(
        site_config_full, [home_page_complete, about_page_with_sections, author_page]
    )

    # Test direct index access
    found_page = engine._find_page_by_id("about")
    assert found_page is not None
    assert found_page.page_id == "about"

    # Test that lookups are O(1) via index
    assert "about" in engine.page_index
    assert engine.page_index["about"].page_id == "about"
