"""Unit tests for reference resolution in ResolutionEngine.

Tests cover:
- Simple references (single page ID string)
- Nested references (references in nested dicts)
- Array references (list of page IDs)
- Missing reference handling
- Reference field extraction (title, slug, url)
- Mixed reference scenarios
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

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Ivan Horvat", meta_description="Autor"),
        slug="ivan-horvat",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="John Doe", meta_description="Author"),
        slug="john-doe",
    )

    return page


@pytest.fixture
def category_page() -> PageConfigFileStructure:
    """Create category page to be referenced."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="web_dev")

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Web Razvoj", meta_description="Kategorija"),
        slug="web-razvoj",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Web Development", meta_description="Category"),
        slug="web-development",
    )

    return page


@pytest.fixture
def related_post_1() -> PageConfigFileStructure:
    """Create first related post."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="react_tips")

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="React Savjeti", meta_description="Savjeti"),
        slug="react-savjeti",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="React Tips", meta_description="Tips"),
        slug="react-tips",
    )

    return page


@pytest.fixture
def related_post_2() -> PageConfigFileStructure:
    """Create second related post."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="vue_guide")

    page.hr = MinimalPageContent(
        seo=MinimalSEO(title="Vue Vodič", meta_description="Vodič"),
        slug="vue-vodic",
    )
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Vue Guide", meta_description="Guide"),
        slug="vue-guide",
    )

    return page


# =============================================================================
# TESTS: SIMPLE REFERENCES
# =============================================================================


def test_simple_reference_resolution(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test simple reference field resolves to full page object."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {"author": "john_doe", "title": "My Post"}
    resolved = engine._resolve_references_in_dict(data)

    # Author should be resolved to full object
    assert "author" in resolved
    assert isinstance(resolved["author"], dict)
    assert resolved["author"]["page_id"] == "john_doe"
    assert resolved["author"]["title"]["en"] == "John Doe"
    assert resolved["author"]["title"]["hr"] == "Ivan Horvat"
    assert resolved["author"]["slug"]["en"] == "john-doe"
    assert resolved["author"]["url"]["hr"] == "/ivan-horvat/"

    # Regular fields pass through
    assert resolved["title"] == "My Post"


def test_multiple_simple_references(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
    category_page: PageConfigFileStructure,
) -> None:
    """Test multiple reference fields in same object."""
    engine = ResolutionEngine(site_config_bilingual, [author_page, category_page])

    data = {
        "author": "john_doe",
        "category": "web_dev",
        "title": "My Article",
    }
    resolved = engine._resolve_references_in_dict(data)

    # Both references should be resolved
    assert resolved["author"]["page_id"] == "john_doe"
    assert resolved["author"]["title"]["en"] == "John Doe"
    assert resolved["category"]["page_id"] == "web_dev"
    assert resolved["category"]["title"]["en"] == "Web Development"
    assert resolved["title"] == "My Article"


# =============================================================================
# TESTS: NESTED REFERENCES
# =============================================================================


def test_nested_reference_resolution(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test references inside nested dictionaries."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {
        "title": "Post",
        "metadata": {
            "author": "john_doe",
            "published": "2026-02-11",
        },
    }
    resolved = engine._resolve_references_in_dict(data)

    # Nested reference should be resolved
    assert resolved["metadata"]["author"]["page_id"] == "john_doe"
    assert resolved["metadata"]["author"]["title"]["en"] == "John Doe"
    assert resolved["metadata"]["published"] == "2026-02-11"


def test_deeply_nested_references(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
    category_page: PageConfigFileStructure,
) -> None:
    """Test references at multiple nesting levels."""
    engine = ResolutionEngine(site_config_bilingual, [author_page, category_page])

    data = {
        "level1": {
            "author": "john_doe",
            "level2": {
                "category": "web_dev",
                "level3": {
                    "parent": "john_doe",
                },
            },
        },
    }
    resolved = engine._resolve_references_in_dict(data)

    # All nested references should be resolved
    assert resolved["level1"]["author"]["page_id"] == "john_doe"
    assert resolved["level1"]["level2"]["category"]["page_id"] == "web_dev"
    assert resolved["level1"]["level2"]["level3"]["parent"]["page_id"] == "john_doe"


# =============================================================================
# TESTS: ARRAY REFERENCES
# =============================================================================


def test_array_reference_resolution(
    site_config_bilingual: SiteConfigModel,
    related_post_1: PageConfigFileStructure,
    related_post_2: PageConfigFileStructure,
) -> None:
    """Test array of page IDs resolves to array of objects."""
    engine = ResolutionEngine(site_config_bilingual, [related_post_1, related_post_2])

    data = {
        "title": "Main Post",
        "related": ["react_tips", "vue_guide"],
    }
    resolved = engine._resolve_references_in_dict(data)

    # Related array should be resolved
    assert len(resolved["related"]) == 2
    assert resolved["related"][0]["page_id"] == "react_tips"
    assert resolved["related"][0]["title"]["en"] == "React Tips"
    assert resolved["related"][1]["page_id"] == "vue_guide"
    assert resolved["related"][1]["title"]["en"] == "Vue Guide"


def test_empty_reference_array(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test empty reference array remains empty."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {"title": "Post", "related": []}
    resolved = engine._resolve_references_in_dict(data)

    assert resolved["related"] == []


def test_mixed_array_with_references(
    site_config_bilingual: SiteConfigModel,
    related_post_1: PageConfigFileStructure,
) -> None:
    """Test array containing both references and nested dicts."""
    engine = ResolutionEngine(site_config_bilingual, [related_post_1])

    data = {
        "items": [
            "react_tips",  # Reference
            {"nested": {"author": "react_tips"}},  # Nested dict with reference
        ],
    }

    # Note: 'items' is not a standard reference field, but if it were:
    # The first string would be resolved, nested dict would be recursively processed
    resolved = engine._resolve_references_in_dict(data)

    # Since 'items' is not a reference field, strings pass through
    # But nested dicts with reference fields inside are still resolved
    assert resolved["items"][0] == "react_tips"  # Not a reference field name
    assert resolved["items"][1]["nested"]["author"]["page_id"] == "react_tips"


# =============================================================================
# TESTS: MISSING REFERENCES
# =============================================================================


def test_missing_reference_creates_error_object(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test missing reference creates error object with _error field."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {"author": "nonexistent_author", "title": "Post"}
    resolved = engine._resolve_references_in_dict(data)

    # Should create error object
    assert "_error" in resolved["author"]
    assert "nonexistent_author" in resolved["author"]["_error"]
    assert resolved["author"]["_ref"] == "nonexistent_author"


def test_missing_reference_in_array(
    site_config_bilingual: SiteConfigModel,
    related_post_1: PageConfigFileStructure,
) -> None:
    """Test missing reference in array creates error object."""
    engine = ResolutionEngine(site_config_bilingual, [related_post_1])

    data = {
        "related": ["react_tips", "nonexistent_post"],
    }
    resolved = engine._resolve_references_in_dict(data)

    # First item should resolve
    assert resolved["related"][0]["page_id"] == "react_tips"

    # Second item should be error object
    assert "_error" in resolved["related"][1]
    assert "nonexistent_post" in resolved["related"][1]["_error"]


# =============================================================================
# TESTS: REFERENCE FIELD EXTRACTION
# =============================================================================


def test_reference_includes_all_required_fields(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test resolved reference includes all expected fields."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {"author": "john_doe"}
    resolved = engine._resolve_references_in_dict(data)

    author = resolved["author"]

    # Should have all required fields
    assert "page_id" in author
    assert "title" in author
    assert "slug" in author
    assert "url" in author

    # Title should be dict with all languages
    assert isinstance(author["title"], dict)
    assert "hr" in author["title"]
    assert "en" in author["title"]

    # URL should be dict with all languages
    assert isinstance(author["url"], dict)
    assert "hr" in author["url"]
    assert "en" in author["url"]


def test_reference_url_is_resolved(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test URLs in resolved reference are properly resolved."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {"author": "john_doe"}
    resolved = engine._resolve_references_in_dict(data)

    # URLs should follow ADR-005 (URL flattening)
    assert resolved["author"]["url"]["hr"] == "/ivan-horvat/"
    assert resolved["author"]["url"]["en"] == "/en/john-doe/"


# =============================================================================
# TESTS: NON-REFERENCE FIELDS
# =============================================================================


def test_non_reference_string_passes_through(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test strings in non-reference fields are not resolved."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {
        "title": "john_doe",  # 'title' is not a reference field
        "content": "Some content",
    }
    resolved = engine._resolve_references_in_dict(data)

    # Should pass through as-is
    assert resolved["title"] == "john_doe"
    assert resolved["content"] == "Some content"


def test_non_reference_array_passes_through(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test arrays in non-reference fields pass through."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {
        "tags": ["javascript", "react", "vue"],  # 'tags' is not a reference field
    }
    resolved = engine._resolve_references_in_dict(data)

    # Should pass through as-is
    assert resolved["tags"] == ["javascript", "react", "vue"]


# =============================================================================
# TESTS: EDGE CASES
# =============================================================================


def test_empty_dict_returns_empty(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test empty dictionary returns empty."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {}
    resolved = engine._resolve_references_in_dict(data)

    assert resolved == {}


def test_dict_with_none_values(
    site_config_bilingual: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test dictionary with None values handles correctly."""
    engine = ResolutionEngine(site_config_bilingual, [author_page])

    data = {
        "author": "john_doe",
        "category": None,
        "tags": None,
    }
    resolved = engine._resolve_references_in_dict(data)

    assert resolved["author"]["page_id"] == "john_doe"
    assert resolved["category"] is None
    assert resolved["tags"] is None
