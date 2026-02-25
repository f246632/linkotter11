"""
Tests for MODEL schema - Complete Pydantic models for website representation.

Test Coverage:
    - All model instantiation and validation
    - Serialization/deserialization (MessagePack + JSON)
    - Model validators (uniqueness, language matching, etc.)
    - Edge cases and error conditions
"""

from datetime import datetime

import pytest
from pydantic import ValidationError

from src_py.model_builder.model_schema import (
    AssetManifest,
    ModelMeta,
    ResolvedHead,
    ResolvedPage,
    ResolvedSection,
    ResolvedURL,
    WebsiteModel,
)

# ============================================================================
# FIXTURES
# ============================================================================


@pytest.fixture
def sample_model_meta() -> ModelMeta:
    """Sample MODEL metadata."""
    return ModelMeta(
        generated_at=datetime(2026, 2, 11, 12, 0, 0),
        generator_version="2.0.0",
        source_config="config/test-site",
        model_schema_version="1.0.0",
        languages=["en", "sl"],
        default_language="en",
    )


@pytest.fixture
def sample_resolved_url() -> ResolvedURL:
    """Sample resolved URL."""
    return ResolvedURL(
        path={"en": "/about/", "sl": "/o-nas/"},
        canonical="https://example.com/about/",
        hreflang=[
            {"lang": "en", "url": "https://example.com/about/"},
            {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
        ],
    )


@pytest.fixture
def sample_resolved_head() -> ResolvedHead:
    """Sample resolved head tags."""
    return ResolvedHead(
        title={"en": "About Us", "sl": "O nas"},
        meta=[
            {"name": "description", "content": "About page", "lang": "en"},
            {"name": "description", "content": "O strani", "lang": "sl"},
        ],
        jsonld={"@context": "https://schema.org", "@type": "WebPage", "name": "About Us"},
        canonical="https://example.com/about/",
        hreflang=[
            {"lang": "en", "url": "https://example.com/about/"},
            {"lang": "sl", "url": "https://example.com/sl/o-nas/"},
        ],
        og={"en": {"og:title": "About Us", "og:url": "/about/"}},
        twitter={"en": {"twitter:card": "summary", "twitter:title": "About Us"}},
    )


@pytest.fixture
def sample_resolved_page(
    sample_resolved_url: ResolvedURL, sample_resolved_head: ResolvedHead
) -> ResolvedPage:
    """Sample resolved page."""
    return ResolvedPage(
        id="about",
        type="regular",
        url=sample_resolved_url,
        head=sample_resolved_head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "About Us", "sl": "O nas"},
                    "subtitle": {"en": "Learn more", "sl": "Izvedi več"},
                },
            )
        ],
        breadcrumbs=[
            {"label": {"en": "Home", "sl": "Domov"}, "url": "/"},
            {"label": {"en": "About", "sl": "O nas"}, "url": None},
        ],
        navigation={},
    )


@pytest.fixture
def sample_website_model(
    sample_model_meta: ModelMeta, sample_resolved_page: ResolvedPage
) -> WebsiteModel:
    """Sample complete website MODEL."""
    return WebsiteModel(
        meta=sample_model_meta,
        site={"brand": "Test Site", "domain": "https://example.com"},
        pages=[sample_resolved_page],
        assets=AssetManifest(),
        sitemaps={"en": ["/", "/about/"], "sl": ["/sl/", "/sl/o-nas/"]},
        navigation={},
    )


# ============================================================================
# MODEL META TESTS
# ============================================================================


def test_model_meta_valid(sample_model_meta: ModelMeta) -> None:
    """Test valid ModelMeta instantiation."""
    assert sample_model_meta.generator_version == "2.0.0"
    assert sample_model_meta.languages == ["en", "sl"]
    assert sample_model_meta.default_language == "en"


def test_model_meta_default_language_not_in_languages() -> None:
    """Test validation error when default_language not in languages."""
    with pytest.raises(ValidationError, match="must be in languages list"):
        ModelMeta(
            generated_at=datetime.now(),
            generator_version="2.0.0",
            source_config="config/test",
            languages=["en", "sl"],
            default_language="de",  # Not in languages!
        )


def test_model_meta_schema_version_pattern() -> None:
    """Test model_schema_version follows semver pattern."""
    # Valid semver
    meta = ModelMeta(
        generated_at=datetime.now(),
        generator_version="2.0.0",
        source_config="config/test",
        model_schema_version="1.2.3",
        languages=["en"],
        default_language="en",
    )
    assert meta.model_schema_version == "1.2.3"


# ============================================================================
# RESOLVED URL TESTS
# ============================================================================


def test_resolved_url_valid(sample_resolved_url: ResolvedURL) -> None:
    """Test valid ResolvedURL instantiation."""
    assert sample_resolved_url.path == {"en": "/about/", "sl": "/o-nas/"}
    assert sample_resolved_url.canonical == "https://example.com/about/"
    assert len(sample_resolved_url.hreflang) == 2


def test_resolved_url_hreflang_mismatch() -> None:
    """Test validation error when hreflang doesn't match paths."""
    with pytest.raises(ValidationError, match="must match path languages"):
        ResolvedURL(
            path={"en": "/about/", "sl": "/o-nas/"},
            canonical="https://example.com/about/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/about/"},
                # Missing "sl" in hreflang!
            ],
        )


# ============================================================================
# RESOLVED HEAD TESTS
# ============================================================================


def test_resolved_head_valid(sample_resolved_head: ResolvedHead) -> None:
    """Test valid ResolvedHead instantiation."""
    assert sample_resolved_head.title == {"en": "About Us", "sl": "O nas"}
    assert len(sample_resolved_head.meta) == 2
    assert sample_resolved_head.jsonld["@type"] == "WebPage"


def test_resolved_head_empty_og_twitter() -> None:
    """Test ResolvedHead with empty OG and Twitter tags."""
    head = ResolvedHead(
        title={"en": "Test"},
        meta=[],
        jsonld={"@type": "WebPage"},
        canonical="https://example.com/",
        hreflang=[{"lang": "en", "url": "https://example.com/"}],
        og={},  # Empty OG
        twitter={},  # Empty Twitter
    )
    assert head.og == {}
    assert head.twitter == {}


# ============================================================================
# RESOLVED SECTION TESTS
# ============================================================================


def test_resolved_section_valid() -> None:
    """Test valid ResolvedSection instantiation."""
    section = ResolvedSection(
        type="hero",
        data={
            "title": {"en": "Welcome", "sl": "Dobrodošli"},
            "cta": {"text": {"en": "Learn More", "sl": "Izvedi več"}},
        },
    )
    assert section.type == "hero"
    assert section.data["title"]["en"] == "Welcome"
    assert section.schema_jsonld is None


def test_resolved_section_with_jsonld() -> None:
    """Test ResolvedSection with Schema.org JSON-LD."""
    section = ResolvedSection(
        type="faq", data={"questions": []}, schema_jsonld={"@type": "FAQPage", "mainEntity": []}
    )
    assert section.schema_jsonld["@type"] == "FAQPage"


# ============================================================================
# RESOLVED PAGE TESTS
# ============================================================================


def test_resolved_page_regular_valid(sample_resolved_page: ResolvedPage) -> None:
    """Test valid regular page instantiation."""
    assert sample_resolved_page.id == "about"
    assert sample_resolved_page.type == "regular"
    assert len(sample_resolved_page.sections) == 1
    assert sample_resolved_page.collection_items is None


def test_resolved_page_collection_without_items(
    sample_resolved_url: ResolvedURL, sample_resolved_head: ResolvedHead
) -> None:
    """Test validation error for collection page without items."""
    with pytest.raises(ValidationError, match="must have collection_items"):
        ResolvedPage(
            id="blog",
            type="collection",
            url=sample_resolved_url,
            head=sample_resolved_head,
            sections=[],
            collection_items=None,  # Missing items!
        )


def test_resolved_page_regular_with_collection_items(
    sample_resolved_url: ResolvedURL, sample_resolved_head: ResolvedHead
) -> None:
    """Test validation error for regular page with collection items."""
    with pytest.raises(ValidationError, match="cannot have collection_items"):
        ResolvedPage(
            id="about",
            type="regular",
            url=sample_resolved_url,
            head=sample_resolved_head,
            sections=[],
            collection_items=[],  # Should not have items!
        )


# ============================================================================
# ASSET MANIFEST TESTS
# ============================================================================


def test_asset_manifest_empty() -> None:
    """Test empty AssetManifest instantiation."""
    manifest = AssetManifest()
    assert manifest.images == []
    assert manifest.fonts == []
    assert manifest.videos == []
    assert manifest.documents == []


def test_asset_manifest_with_assets() -> None:
    """Test AssetManifest with assets."""
    manifest = AssetManifest(
        images=[
            {"path": "/assets/images/hero.jpg", "type": "image/jpeg", "width": 1920, "height": 1080}
        ],
        fonts=[{"path": "/assets/fonts/inter.woff2", "type": "font/woff2", "family": "Inter"}],
    )
    assert len(manifest.images) == 1
    assert len(manifest.fonts) == 1
    assert manifest.images[0]["path"] == "/assets/images/hero.jpg"


# ============================================================================
# WEBSITE MODEL TESTS
# ============================================================================


def test_website_model_valid(sample_website_model: WebsiteModel) -> None:
    """Test valid WebsiteModel instantiation."""
    assert sample_website_model.meta.generator_version == "2.0.0"
    assert len(sample_website_model.pages) == 1
    assert sample_website_model.pages[0].id == "about"
    assert len(sample_website_model.sitemaps) == 2


def test_website_model_duplicate_page_ids(
    sample_model_meta: ModelMeta, sample_resolved_page: ResolvedPage
) -> None:
    """Test validation error for duplicate page IDs."""
    with pytest.raises(ValidationError, match="Duplicate page IDs"):
        WebsiteModel(
            meta=sample_model_meta,
            site={},
            pages=[
                sample_resolved_page,
                sample_resolved_page,  # Duplicate!
            ],
            sitemaps={"en": [], "sl": []},
        )


def test_website_model_sitemap_language_mismatch(
    sample_model_meta: ModelMeta, sample_resolved_page: ResolvedPage
) -> None:
    """Test validation error when sitemap languages don't match meta languages."""
    with pytest.raises(ValidationError, match="must match model languages"):
        WebsiteModel(
            meta=sample_model_meta,  # Has "en" and "sl"
            site={},
            pages=[sample_resolved_page],
            sitemaps={"en": []},  # Missing "sl"!
        )


# ============================================================================
# SERIALIZATION TESTS
# ============================================================================


def test_website_model_to_json(sample_website_model: WebsiteModel) -> None:
    """Test JSON serialization."""
    json_str = sample_website_model.to_json()
    assert isinstance(json_str, str)
    assert '"generator_version": "2.0.0"' in json_str
    assert '"id": "about"' in json_str


def test_website_model_from_json(sample_website_model: WebsiteModel) -> None:
    """Test JSON deserialization."""
    json_str = sample_website_model.to_json()
    restored = WebsiteModel.from_json(json_str)

    assert restored.meta.generator_version == sample_website_model.meta.generator_version
    assert restored.pages[0].id == sample_website_model.pages[0].id
    assert restored.sitemaps == sample_website_model.sitemaps


def test_website_model_to_messagepack(sample_website_model: WebsiteModel) -> None:
    """Test MessagePack serialization."""
    msgpack_bytes = sample_website_model.to_messagepack()
    assert isinstance(msgpack_bytes, bytes)
    assert len(msgpack_bytes) > 0


def test_website_model_from_messagepack(sample_website_model: WebsiteModel) -> None:
    """Test MessagePack deserialization."""
    msgpack_bytes = sample_website_model.to_messagepack()
    restored = WebsiteModel.from_messagepack(msgpack_bytes)

    assert restored.meta.generator_version == sample_website_model.meta.generator_version
    assert restored.pages[0].id == sample_website_model.pages[0].id
    assert restored.sitemaps == sample_website_model.sitemaps


def test_json_serialization_preserves_utf8(
    sample_model_meta: ModelMeta,
    sample_resolved_url: ResolvedURL,
    sample_resolved_head: ResolvedHead,
) -> None:
    """Test that JSON serialization preserves UTF-8 characters."""
    page = ResolvedPage(
        id="test",
        type="regular",
        url=sample_resolved_url,
        head=sample_resolved_head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {
                        "en": "Welcome",
                        "sl": "Dobrodošli",
                        "ru": "Добро пожаловать",  # Cyrillic
                        "zh": "欢迎",  # Chinese
                    }
                },
            )
        ],
    )

    model = WebsiteModel(
        meta=sample_model_meta, site={}, pages=[page], sitemaps={"en": [], "sl": []}
    )

    json_str = model.to_json()
    restored = WebsiteModel.from_json(json_str)

    section_data = restored.pages[0].sections[0].data
    assert section_data["title"]["sl"] == "Dobrodošli"
    assert section_data["title"]["ru"] == "Добро пожаловать"
    assert section_data["title"]["zh"] == "欢迎"


def test_messagepack_serialization_preserves_utf8(
    sample_model_meta: ModelMeta,
    sample_resolved_url: ResolvedURL,
    sample_resolved_head: ResolvedHead,
) -> None:
    """Test that MessagePack serialization preserves UTF-8 characters."""
    page = ResolvedPage(
        id="test",
        type="regular",
        url=sample_resolved_url,
        head=sample_resolved_head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {
                        "en": "Welcome",
                        "sl": "Dobrodošli",
                        "ru": "Добро пожаловать",  # Cyrillic
                        "zh": "欢迎",  # Chinese
                    }
                },
            )
        ],
    )

    model = WebsiteModel(
        meta=sample_model_meta, site={}, pages=[page], sitemaps={"en": [], "sl": []}
    )

    msgpack_bytes = model.to_messagepack()
    restored = WebsiteModel.from_messagepack(msgpack_bytes)

    section_data = restored.pages[0].sections[0].data
    assert section_data["title"]["sl"] == "Dobrodošli"
    assert section_data["title"]["ru"] == "Добро пожаловать"
    assert section_data["title"]["zh"] == "欢迎"


# ============================================================================
# EDGE CASES
# ============================================================================


def test_website_model_no_pages(sample_model_meta: ModelMeta) -> None:
    """Test validation error for MODEL with no pages."""
    with pytest.raises(ValidationError, match="at least 1 item"):
        WebsiteModel(
            meta=sample_model_meta,
            site={},
            pages=[],  # No pages!
            sitemaps={"en": [], "sl": []},
        )


def test_website_model_empty_sitemaps(
    sample_model_meta: ModelMeta, sample_resolved_page: ResolvedPage
) -> None:
    """Test WebsiteModel with empty sitemaps dict."""
    model = WebsiteModel(
        meta=sample_model_meta,
        site={},
        pages=[sample_resolved_page],
        sitemaps={},  # Empty sitemaps - should be allowed
    )
    assert model.sitemaps == {}


def test_messagepack_smaller_than_json(sample_website_model: WebsiteModel) -> None:
    """Test that MessagePack serialization is smaller than JSON."""
    json_str = sample_website_model.to_json()
    msgpack_bytes = sample_website_model.to_messagepack()

    json_size = len(json_str.encode("utf-8"))
    msgpack_size = len(msgpack_bytes)

    # MessagePack should be smaller
    assert msgpack_size < json_size
