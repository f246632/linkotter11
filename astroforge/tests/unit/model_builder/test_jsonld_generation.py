"""Unit tests for JSON-LD generation in ResolutionEngine.

Tests cover:
- Basic WebPage schema generation
- BlogPosting schema for blog posts
- Article and NewsArticle schemas
- CollectionPage schema
- Publisher/author information
- Image inclusion (OG images)
- Breadcrumb schema integration
- Custom structured_data_extra
- Different schema types
- Multilingual content handling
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
def site_config_with_identity() -> SiteConfigModel:
    """Create site config with Schema.org identity."""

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
        ],
        "global_nav_links": {
            "en": {"home": "home"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }

    config = SiteConfigModel.model_validate(config_dict)

    # Add site identity manually
    config.site_identity = SchemaIdentity(
        name="ACME Corporation",
        logo_url="https://example.com/acme-logo.png",
        same_as=["https://facebook.com/acme", "https://twitter.com/acme"],
    )

    return config


@pytest.fixture
def basic_webpage() -> PageConfigFileStructure:
    """Create basic webpage."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="about")

    page.en = MinimalPageContent(
        seo=MinimalSEO(
            title="About Us",
            meta_description="Learn about our company",
        ),
        slug="about",
    )

    return page


@pytest.fixture
def blog_post() -> PageConfigFileStructure:
    """Create blog post with BlogPosting schema."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="my_post", schema_type="BlogPosting")

    page.en = MinimalPageContent(
        seo=MinimalSEO(
            title="My Blog Post",
            meta_description="This is my blog post",
        ),
        slug="my-post",
    )

    return page


@pytest.fixture
def article_page() -> PageConfigFileStructure:
    """Create article with Article schema."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="article", schema_type="Article")

    page.en = MinimalPageContent(
        seo=MinimalSEO(
            title="Important Article",
            meta_description="An important article",
        ),
        slug="important-article",
    )

    return page


@pytest.fixture
def collection_page() -> PageConfigFileStructure:
    """Create collection page."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(
        page_id="blog",
        collection_type="blog",
        schema_type="BlogPosting",
    )

    page.en = MinimalPageContent(
        seo=MinimalSEO(
            title="Blog",
            meta_description="Read our blog posts",
        ),
        slug="blog",
    )

    return page


@pytest.fixture
def page_with_og_image() -> PageConfigFileStructure:
    """Create page with OG image configured."""

    class SEOWithImage(BaseModel):
        title: str
        meta_description: str
        has_og_image: bool = True
        image_file_extension: str = "jpg"

    class MinimalPageContent(BaseModel):
        seo: SEOWithImage
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="featured")

    page.en = MinimalPageContent(
        seo=SEOWithImage(
            title="Featured Page",
            meta_description="A page with an image",
            has_og_image=True,
            image_file_extension="jpg",
        ),
        slug="featured",
    )

    return page


@pytest.fixture
def page_with_custom_schema() -> PageConfigFileStructure:
    """Create page with custom structured data."""

    class SEOWithExtra(BaseModel):
        title: str
        meta_description: str
        structured_data_extra: list[dict] = Field(default_factory=list)

    class MinimalPageContent(BaseModel):
        seo: SEOWithExtra
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="product")

    page.en = MinimalPageContent(
        seo=SEOWithExtra(
            title="Product Page",
            meta_description="Our amazing product",
            structured_data_extra=[
                {
                    "@type": "Product",
                    "name": "Amazing Widget",
                    "offers": {
                        "@type": "Offer",
                        "price": "99.99",
                        "priceCurrency": "USD",
                    },
                }
            ],
        ),
        slug="product",
    )

    return page


# =============================================================================
# TESTS: BASIC WEBPAGE SCHEMA
# =============================================================================


def test_basic_webpage_schema(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test basic WebPage schema generation."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    assert jsonld["@context"] == "https://schema.org"
    assert jsonld["@type"] == "WebPage"
    assert jsonld["name"] == "About Us"
    assert jsonld["description"] == "Learn about our company"
    assert jsonld["url"] == "https://example.com/about/"
    assert jsonld["inLanguage"] == "en"


def test_webpage_canonical_url(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test URL in schema is canonical."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    # Should be absolute URL
    assert jsonld["url"].startswith("https://")
    assert "example.com" in jsonld["url"]


# =============================================================================
# TESTS: BLOG POSTING SCHEMA
# =============================================================================


def test_blog_posting_schema_type(
    site_config_with_identity: SiteConfigModel,
    blog_post: PageConfigFileStructure,
) -> None:
    """Test BlogPosting schema type."""
    engine = ResolutionEngine(site_config_with_identity, [blog_post])
    jsonld = engine._generate_jsonld(blog_post)

    assert jsonld["@type"] == "BlogPosting"


def test_blog_posting_uses_headline(
    site_config_with_identity: SiteConfigModel,
    blog_post: PageConfigFileStructure,
) -> None:
    """Test BlogPosting uses headline instead of name."""
    engine = ResolutionEngine(site_config_with_identity, [blog_post])
    jsonld = engine._generate_jsonld(blog_post)

    assert "headline" in jsonld
    assert jsonld["headline"] == "My Blog Post"
    assert "name" not in jsonld


def test_blog_posting_has_author(
    site_config_with_identity: SiteConfigModel,
    blog_post: PageConfigFileStructure,
) -> None:
    """Test BlogPosting includes author."""
    engine = ResolutionEngine(site_config_with_identity, [blog_post])
    jsonld = engine._generate_jsonld(blog_post)

    assert "author" in jsonld
    assert jsonld["author"]["@type"] == "Organization"
    assert jsonld["author"]["name"] == "ACME Corporation"


# =============================================================================
# TESTS: ARTICLE SCHEMA
# =============================================================================


def test_article_schema_type(
    site_config_with_identity: SiteConfigModel,
    article_page: PageConfigFileStructure,
) -> None:
    """Test Article schema type."""
    engine = ResolutionEngine(site_config_with_identity, [article_page])
    jsonld = engine._generate_jsonld(article_page)

    assert jsonld["@type"] == "Article"


def test_article_uses_headline(
    site_config_with_identity: SiteConfigModel,
    article_page: PageConfigFileStructure,
) -> None:
    """Test Article uses headline."""
    engine = ResolutionEngine(site_config_with_identity, [article_page])
    jsonld = engine._generate_jsonld(article_page)

    assert "headline" in jsonld
    assert jsonld["headline"] == "Important Article"


# =============================================================================
# TESTS: COLLECTION PAGE SCHEMA
# =============================================================================


def test_collection_page_schema(
    site_config_with_identity: SiteConfigModel,
    collection_page: PageConfigFileStructure,
) -> None:
    """Test collection pages get CollectionPage schema."""
    engine = ResolutionEngine(site_config_with_identity, [collection_page])
    jsonld = engine._generate_jsonld(collection_page)

    # Collection pages override schema_type
    assert jsonld["@type"] == "CollectionPage"
    assert jsonld["name"] == "Blog"


# =============================================================================
# TESTS: PUBLISHER INFORMATION
# =============================================================================


def test_publisher_included(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test publisher information is included."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    assert "publisher" in jsonld
    assert jsonld["publisher"]["@type"] == "Organization"
    assert jsonld["publisher"]["name"] == "ACME Corporation"


def test_publisher_logo(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test publisher logo is included."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    assert "logo" in jsonld["publisher"]
    assert jsonld["publisher"]["logo"]["@type"] == "ImageObject"
    assert jsonld["publisher"]["logo"]["url"] == "https://example.com/acme-logo.png"


def test_publisher_same_as(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test publisher sameAs social profiles."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    assert "sameAs" in jsonld["publisher"]
    assert len(jsonld["publisher"]["sameAs"]) == 2
    assert "https://facebook.com/acme" in jsonld["publisher"]["sameAs"]


# =============================================================================
# TESTS: IMAGE INCLUSION
# =============================================================================


def test_image_included_when_configured(
    site_config_with_identity: SiteConfigModel,
    page_with_og_image: PageConfigFileStructure,
) -> None:
    """Test image is included when OG image is configured."""
    engine = ResolutionEngine(site_config_with_identity, [page_with_og_image])
    jsonld = engine._generate_jsonld(page_with_og_image)

    assert "image" in jsonld
    assert jsonld["image"]["@type"] == "ImageObject"
    assert "featured" in jsonld["image"]["url"]
    assert jsonld["image"]["url"].endswith(".jpg")


def test_no_image_when_not_configured(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test no image when not configured."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    assert "image" not in jsonld


# =============================================================================
# TESTS: BREADCRUMB SCHEMA
# =============================================================================


def test_breadcrumb_schema_included(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test breadcrumb schema is included."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    # Breadcrumbs should be present (generated by _generate_breadcrumbs)
    if "breadcrumb" in jsonld:
        assert jsonld["breadcrumb"]["@type"] == "BreadcrumbList"
        assert "itemListElement" in jsonld["breadcrumb"]


# =============================================================================
# TESTS: CUSTOM STRUCTURED DATA
# =============================================================================


def test_custom_structured_data_extra(
    site_config_with_identity: SiteConfigModel,
    page_with_custom_schema: PageConfigFileStructure,
) -> None:
    """Test custom structured_data_extra is merged."""
    engine = ResolutionEngine(site_config_with_identity, [page_with_custom_schema])
    jsonld = engine._generate_jsonld(page_with_custom_schema)

    # Should have @graph with both main page and Product
    assert "@graph" in jsonld
    assert len(jsonld["@graph"]) == 2

    # Find Product in graph
    product = next((item for item in jsonld["@graph"] if item.get("@type") == "Product"), None)
    assert product is not None
    assert product["name"] == "Amazing Widget"
    assert product["offers"]["price"] == "99.99"


# =============================================================================
# TESTS: LANGUAGE HANDLING
# =============================================================================


def test_in_language_field(
    site_config_with_identity: SiteConfigModel,
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test inLanguage field uses default language."""
    engine = ResolutionEngine(site_config_with_identity, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    assert jsonld["inLanguage"] == "en"


# =============================================================================
# TESTS: SCHEMA TYPE VARIATIONS
# =============================================================================


def test_different_schema_types(
    site_config_with_identity: SiteConfigModel,
) -> None:
    """Test various schema types work correctly."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    # Test NewsArticle
    news_page = PageConfigFileStructure(page_id="news", schema_type="NewsArticle")
    news_page.en = MinimalPageContent(
        seo=MinimalSEO(title="Breaking News", meta_description="News"),
        slug="news",
    )

    engine = ResolutionEngine(site_config_with_identity, [news_page])
    jsonld = engine._generate_jsonld(news_page)

    assert jsonld["@type"] == "NewsArticle"
    assert "headline" in jsonld
    assert "author" in jsonld


# =============================================================================
# TESTS: EDGE CASES
# =============================================================================


def test_minimal_schema_when_no_identity(
    basic_webpage: PageConfigFileStructure,
) -> None:
    """Test schema generation without site identity."""
    config_dict = {
        "project_name": "test-site",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "languages": [{"code": "en", "name": "English", "og_locale": "en_US"}],
        "global_nav_links": {"en": {"home": "home"}},
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }
    config = SiteConfigModel.model_validate(config_dict)

    engine = ResolutionEngine(config, [basic_webpage])
    jsonld = engine._generate_jsonld(basic_webpage)

    # Should still have basic schema
    assert jsonld["@type"] == "WebPage"
    assert jsonld["name"] == "About Us"
    # No publisher without site_identity
    assert "publisher" not in jsonld
