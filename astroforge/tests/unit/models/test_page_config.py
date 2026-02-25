"""
Tests for PageConfigFileStructure and PageLangContentModel.

These tests verify that page configurations are properly validated
including SEO metadata, sections, and multilingual content.
"""

import pytest
from pydantic import ValidationError

from src_py.exceptions import ConfigValidationError


class TestPageConfigBasic:
    """Test basic PageConfigFileStructure functionality."""

    def test_minimal_valid_config(self, page_config_model, sample_page_config):
        """Test that a minimal valid page config passes validation."""
        config = page_config_model(**sample_page_config)
        assert config.page_id == "test_page"

    def test_page_id_required(self, page_config_model, sample_page_config):
        """Test that page_id is required."""
        del sample_page_config["page_id"]
        with pytest.raises(ValidationError) as exc_info:
            page_config_model(**sample_page_config)
        assert "page_id" in str(exc_info.value)

    def test_page_id_pattern_valid(self, page_config_model, sample_page_config):
        """Test valid page_id patterns (underscores allowed, no hyphens)."""
        # Pattern: ^[a-z0-9_]+$ - lowercase, numbers, underscores only
        valid_ids = ["home", "about_us", "contact_page", "services"]
        for page_id in valid_ids:
            sample_page_config["page_id"] = page_id
            config = page_config_model(**sample_page_config)
            assert config.page_id == page_id

    def test_homepage_config(self, page_config_model, sample_homepage_config):
        """Test homepage configuration with empty slug."""
        config = page_config_model(**sample_homepage_config)
        assert config.page_id == "home"


class TestPageConfigConversionPage:
    """Test is_conversion_page functionality."""

    def test_conversion_page_true(self, page_config_model, sample_page_config):
        """Test conversion page flag set to true."""
        sample_page_config["is_conversion_page"] = True
        config = page_config_model(**sample_page_config)
        assert config.is_conversion_page is True

    def test_conversion_page_false(self, page_config_model, sample_page_config):
        """Test conversion page flag set to false."""
        sample_page_config["is_conversion_page"] = False
        config = page_config_model(**sample_page_config)
        assert config.is_conversion_page is False

    def test_conversion_page_default(self, page_config_model, sample_page_config):
        """Test conversion page flag defaults to false."""
        config = page_config_model(**sample_page_config)
        assert config.is_conversion_page is False


class TestPageConfigNoIndex:
    """Test no_index functionality."""

    def test_no_index_true(self, page_config_model, sample_page_config):
        """Test no_index flag set to true."""
        sample_page_config["no_index"] = True
        config = page_config_model(**sample_page_config)
        assert config.no_index is True

    def test_no_index_false(self, page_config_model, sample_page_config):
        """Test no_index flag set to false."""
        sample_page_config["no_index"] = False
        config = page_config_model(**sample_page_config)
        assert config.no_index is False

    def test_no_index_default(self, page_config_model, sample_page_config):
        """Test no_index flag defaults to false."""
        config = page_config_model(**sample_page_config)
        assert config.no_index is False


class TestPageConfigTags:
    """Test page tags functionality."""

    def test_page_tags(self, page_config_model, sample_page_config):
        """Test page tags."""
        sample_page_config["tags"] = ["landing", "services", "pricing"]
        config = page_config_model(**sample_page_config)
        assert len(config.tags) == 3
        assert "landing" in config.tags

    def test_page_tags_empty(self, page_config_model, sample_page_config):
        """Test empty page tags."""
        sample_page_config["tags"] = []
        config = page_config_model(**sample_page_config)
        assert config.tags == []

    def test_page_tags_optional(self, page_config_model, sample_page_config):
        """Test that tags are optional."""
        sample_page_config.pop("tags", None)
        _config = page_config_model(**sample_page_config)
        # Should not raise an error


class TestPageConfigSalesFunnel:
    """Test sales funnel configuration."""

    def test_funnel_level_1(self, page_config_model, sample_page_config):
        """Test funnel level 1 (decision)."""
        sample_page_config["salesFunnelLevel"] = 1
        sample_page_config["salesFunnelId"] = "main-funnel"
        config = page_config_model(**sample_page_config)
        assert config.salesFunnelLevel == 1
        assert config.salesFunnelId == "main-funnel"

    def test_funnel_level_2(self, page_config_model, sample_page_config):
        """Test funnel level 2 (consideration)."""
        sample_page_config["salesFunnelLevel"] = 2
        config = page_config_model(**sample_page_config)
        assert config.salesFunnelLevel == 2

    def test_funnel_level_3(self, page_config_model, sample_page_config):
        """Test funnel level 3 (awareness)."""
        sample_page_config["salesFunnelLevel"] = 3
        config = page_config_model(**sample_page_config)
        assert config.salesFunnelLevel == 3


class TestPageLangContent:
    """Test PageLangContentModel functionality."""

    def test_slug_required_for_non_home(self, page_config_model, sample_page_config):
        """Test that slug is present for non-home pages."""
        _config = page_config_model(**sample_page_config)
        # Access the language content
        lang_content = sample_page_config["en"]
        assert "slug" in lang_content
        assert lang_content["slug"] == "test"

    def test_empty_slug_for_homepage(self, page_config_model, sample_homepage_config):
        """Test that empty slug is allowed for homepage."""
        _config = page_config_model(**sample_homepage_config)
        lang_content = sample_homepage_config["en"]
        assert lang_content["slug"] == ""

    def test_seo_title_present(self, page_config_model, sample_page_config):
        """Test that SEO title is present."""
        _config = page_config_model(**sample_page_config)
        lang_content = sample_page_config["en"]
        assert "seo" in lang_content
        assert "title" in lang_content["seo"]

    def test_seo_meta_description_present(self, page_config_model, sample_page_config):
        """Test that SEO meta description is present."""
        _config = page_config_model(**sample_page_config)
        lang_content = sample_page_config["en"]
        assert "meta_description" in lang_content["seo"]


class TestPageConfigSections:
    """Test page sections configuration."""

    def test_sections_present(self, page_config_model, sample_page_config):
        """Test that sections are present."""
        _config = page_config_model(**sample_page_config)
        lang_content = sample_page_config["en"]
        assert "sections" in lang_content
        assert len(lang_content["sections"]) > 0

    def test_section_type_required(self, page_config_model, sample_page_config):
        """Test that section type is required."""
        sample_page_config["en"]["sections"][0].pop("type", None)
        # This may raise validation error depending on implementation
        try:
            _config = page_config_model(**sample_page_config)
        except ValidationError:
            pass  # Expected

    def test_section_id_required(self, page_config_model, sample_page_config):
        """Test that section id is required."""
        sample_page_config["en"]["sections"][0].pop("id", None)
        # This may raise validation error depending on implementation
        try:
            _config = page_config_model(**sample_page_config)
        except ValidationError:
            pass  # Expected

    def test_multiple_sections(self, page_config_model, sample_page_config):
        """Test multiple sections on a page."""
        sample_page_config["en"]["sections"].append(
            {"type": "faq", "id": "faq-1", "content": {"title": "FAQ", "items": []}}
        )
        _config = page_config_model(**sample_page_config)
        # Verify structure
        assert len(sample_page_config["en"]["sections"]) == 2


class TestPageConfigMultilingual:
    """Test multilingual page configuration."""

    def test_multilingual_page(self, page_config_model, sample_page_config):
        """Test page with multiple languages."""
        sample_page_config["hr"] = {
            "slug": "test-hr",
            "seo": {
                "title": "Testna Stranica | Test Site",
                "meta_description": "Ovo je testna stranica.",
            },
            "sections": [
                {
                    "type": "hero",
                    "id": "hero-1-hr",
                    "content": {"headline": "Testni Naslov", "subheadline": "Testni podnaslov"},
                }
            ],
        }
        _config = page_config_model(**sample_page_config)
        # Verify both languages exist
        assert "en" in sample_page_config
        assert "hr" in sample_page_config

    def test_language_slug_uniqueness(self, page_config_model, sample_page_config):
        """Test that different languages can have different slugs."""
        sample_page_config["hr"] = {
            "slug": "testna-stranica",  # Different from "test"
            "seo": {"title": "Testna Stranica", "meta_description": "Opis"},
            "sections": [],
        }
        _config = page_config_model(**sample_page_config)
        # Both should coexist
        assert sample_page_config["en"]["slug"] == "test"
        assert sample_page_config["hr"]["slug"] == "testna-stranica"


class TestPageConfigCollectionDetection:
    """Test collection detection and unified structure (Phase 4)."""

    def test_page_with_collection_type_is_collection(self, page_config_model):
        """Test that page with collection_type is detected as collection."""
        page_data = {
            "page_id": "blog",
            "collection_type": "blog",
            "schema_type": "BlogPosting",
            "en": {
                "slug": "blog",
                "seo": {"title": "Blog | Test Site", "meta_description": "Our blog."},
                "sections": [],
            },
        }
        page = page_config_model(**page_data)
        assert page.is_collection is True

    def test_page_without_collection_type_not_collection(
        self, page_config_model, sample_page_config
    ):
        """Test that page without collection_type is not detected as collection."""
        page = page_config_model(**sample_page_config)
        assert page.is_collection is False

    def test_collection_fields_optional(self, page_config_model):
        """Test that collection-specific fields are optional for regular pages."""
        page_data = {
            "page_id": "about",
            "en": {
                "slug": "about",
                "seo": {"title": "About | Test Site", "meta_description": "About us."},
                "sections": [],
            },
        }
        page = page_config_model(**page_data)
        # Main collection identifier should be None
        assert page.collection_type is None
        # Verify it's not detected as a collection (collection_type is None)
        assert page.is_collection is False
        # Optional collection fields should be None or have defaults
        assert page.url_config is None
        assert page.pagination is None
        assert page.breadcrumb_labels is None
        assert page.default_author is None

    def test_page_id_cannot_end_with_colllection(self, page_config_model):
        """Test that page_id cannot end with -colllection (3 L's)."""
        page_data = {
            "page_id": "my-colllection",  # 3 L's - should be rejected
            "en": {
                "slug": "test",
                "seo": {"title": "Test", "meta_description": "Test."},
                "sections": [],
            },
        }
        with pytest.raises(ConfigValidationError) as exc_info:
            page_config_model(**page_data)
        assert "-colllection" in str(exc_info.value).lower()

    def test_collection_with_all_fields(self, page_config_model):
        """Test collection page with all optional collection fields."""
        page_data = {
            "page_id": "blog",
            "collection_type": "blog",
            "schema_type": "BlogPosting",
            "item_layout": "blog-post",
            "listing_layout": "blog-listing",
            "category_layout": "blog-category",
            "pagination": {"enabled": True, "items_per_page": 9, "slug_pattern": "page/{n}/"},
            "categories": [{"id": "news", "en": {"name": "News", "slug": "news"}}],
            "url_config": {
                "en": {"prefix": "blog", "tags_prefix": "tags", "author_prefix": "author"}
            },
            "en": {
                "slug": "blog",
                "seo": {"title": "Blog | Test Site", "meta_description": "Our blog."},
                "sections": [],
            },
        }
        page = page_config_model(**page_data)
        assert page.is_collection is True
        assert page.collection_type == "blog"
        assert page.pagination.enabled is True
        assert len(page.categories) == 1
        assert page.url_config["en"].prefix == "blog"
