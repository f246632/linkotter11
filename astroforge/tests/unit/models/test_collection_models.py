"""
Tests for collection models (CollectionConfigModel, PaginationConfigModel, etc.).

These tests verify:
1. ADR-004 compliance: Defaults require explicit configuration
2. Collection config validation
3. URL generation helpers work correctly

CRITICAL: These tests catch dangerous defaults that were causing silent failures.
The defaults changed from True to False per ADR-004 to prevent:
- Unexpected pagination on author/tag collections
- Orphan pages without listing pages
"""

import pytest
from pydantic import ValidationError

from src_py.config_models.collections import (
    BreadcrumbLabelsLangModel,
    CategoryConfigModel,
    CollectionConfigModel,
    PaginationConfigModel,
    UrlConfigLangModel,
)


class TestPaginationConfigModelDefaults:
    """Test PaginationConfigModel default values per ADR-004.

    CRITICAL: These tests ensure we don't regress to dangerous defaults
    that caused the fitness-coach author listing to silently fail.
    """

    def test_enabled_defaults_to_false(self):
        """Test that pagination.enabled defaults to False per ADR-004.

        This is CRITICAL: Before ADR-004, enabled defaulted to True which caused:
        - Author collections to use pagination path instead of listing path
        - Empty author listing pages because pagination expected different data
        """
        config = PaginationConfigModel()
        assert config.enabled is False, (
            "pagination.enabled MUST default to False per ADR-004. "
            "True default causes silent failures in author/tag collections."
        )

    def test_items_per_page_default(self):
        """Test that items_per_page has a reasonable default."""
        config = PaginationConfigModel()
        assert config.items_per_page == 9

    def test_slug_pattern_default(self):
        """Test that slug_pattern has a reasonable default."""
        config = PaginationConfigModel()
        assert config.slug_pattern == "page/{n}/"

    def test_explicit_enabled_true_works(self):
        """Test that explicitly setting enabled=True works."""
        config = PaginationConfigModel(enabled=True)
        assert config.enabled is True

    def test_explicit_enabled_false_works(self):
        """Test that explicitly setting enabled=False works."""
        config = PaginationConfigModel(enabled=False)
        assert config.enabled is False

    def test_slug_pattern_can_be_string(self):
        """Test that slug_pattern can be a simple string."""
        config = PaginationConfigModel(slug_pattern="stranica/{n}/")
        assert config.slug_pattern == "stranica/{n}/"

    def test_slug_pattern_can_be_dict_for_multilingual(self):
        """Test that slug_pattern can be a dict for multilingual sites."""
        config = PaginationConfigModel(
            slug_pattern={"en": "page/{n}/", "hr": "stranica/{n}/", "de": "seite/{n}/"}
        )
        assert config.slug_pattern["en"] == "page/{n}/"
        assert config.slug_pattern["hr"] == "stranica/{n}/"


class TestCollectionConfigModelDefaults:
    """Test CollectionConfigModel default values per ADR-004.

    CRITICAL: These tests ensure we don't regress to dangerous defaults.
    """

    def test_collection_config_standalone_usage(self):
        """Test that CollectionConfigModel still exists for backward compatibility.

        Note: In unified structure (Phase 3), collection configs are merged into
        page configs. CollectionConfigModel is kept for legacy support and
        might be used internally.
        """
        config = CollectionConfigModel(collection_type="blog")
        assert config.collection_type == "blog"
        # generate_listing removed - collections now defined in PageConfigFileStructure

    def test_pagination_enabled_defaults_to_false(self):
        """Test that nested pagination.enabled defaults to False."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.pagination.enabled is False

    def test_schema_type_default(self):
        """Test that schema_type defaults to BlogPosting."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.schema_type == "BlogPosting"

    def test_collection_type_required(self):
        """Test that collection_type is required."""
        with pytest.raises(ValidationError) as exc_info:
            CollectionConfigModel()
        assert "collection_type" in str(exc_info.value)

    def test_item_layout_default(self):
        """Test that item_layout has a reasonable default."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.item_layout == "blog-post"

    def test_listing_layout_default(self):
        """Test that listing_layout has a reasonable default."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.listing_layout == "blog-listing"

    def test_category_layout_default(self):
        """Test that category_layout has a reasonable default."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.category_layout == "blog-category"

    def test_categories_default_empty(self):
        """Test that categories defaults to empty list."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.categories == []

    def test_tags_config_optional(self):
        """Test that tag configuration is optional (tags now simple fields, not TagDefinitionModel)."""
        config = CollectionConfigModel(collection_type="blog")
        # Tags are now handled at item level, not collection level
        assert hasattr(config, "url_config")  # URL config exists for tag prefixes


class TestCollectionConfigUrlHelpers:
    """Test URL helper methods on CollectionConfigModel."""

    @pytest.fixture
    def multilingual_collection_config(self):
        """Create a collection config with multilingual URL settings."""
        return CollectionConfigModel(
            collection_type="blog",
            url_config={
                "en": UrlConfigLangModel(
                    prefix="blog",
                    tags_prefix="tags",
                    author_prefix="author",
                    category_slugs={"news": "news", "training": "training"},
                ),
                "hr": UrlConfigLangModel(
                    prefix="blog",
                    tags_prefix="oznake",
                    author_prefix="autor",
                    category_slugs={"news": "novosti", "training": "trening"},
                ),
            },
            categories=[
                CategoryConfigModel(
                    id="news",
                    schema_type="NewsArticle",
                    en={"name": "News", "slug": "news"},
                    hr={"name": "Novosti", "slug": "novosti"},
                ),
                CategoryConfigModel(
                    id="training",
                    schema_type="BlogPosting",
                    en={"name": "Training", "slug": "training"},
                    hr={"name": "Trening", "slug": "trening"},
                ),
            ],
        )

    def test_get_url_prefix_with_url_config(self, multilingual_collection_config):
        """Test get_url_prefix uses url_config when available."""
        assert multilingual_collection_config.get_url_prefix("en") == "blog"
        assert multilingual_collection_config.get_url_prefix("hr") == "blog"

    def test_get_url_prefix_fallback_to_slug_prefix(self):
        """Test get_url_prefix falls back to slug_prefix."""
        config = CollectionConfigModel(collection_type="portfolio", slug_prefix="projects")
        assert config.get_url_prefix("en") == "projects"
        assert config.get_url_prefix("hr") == "projects"

    def test_get_url_prefix_fallback_to_blog(self):
        """Test get_url_prefix falls back to 'blog' as default."""
        config = CollectionConfigModel(collection_type="custom")
        assert config.get_url_prefix("en") == "blog"

    def test_get_tags_prefix_with_url_config(self, multilingual_collection_config):
        """Test get_tags_prefix returns language-specific prefix."""
        assert multilingual_collection_config.get_tags_prefix("en") == "tags"
        assert multilingual_collection_config.get_tags_prefix("hr") == "oznake"

    def test_get_tags_prefix_fallback(self):
        """Test get_tags_prefix falls back to 'tags'."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.get_tags_prefix("en") == "tags"
        assert config.get_tags_prefix("hr") == "tags"

    def test_get_author_prefix_with_url_config(self, multilingual_collection_config):
        """Test get_author_prefix returns language-specific prefix."""
        assert multilingual_collection_config.get_author_prefix("en") == "author"
        assert multilingual_collection_config.get_author_prefix("hr") == "autor"

    def test_get_author_prefix_fallback(self):
        """Test get_author_prefix falls back to 'author'."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.get_author_prefix("en") == "author"

    def test_get_category_slug_with_url_config(self, multilingual_collection_config):
        """Test get_category_slug returns translated slug."""
        assert multilingual_collection_config.get_category_slug("news", "en") == "news"
        assert multilingual_collection_config.get_category_slug("news", "hr") == "novosti"
        assert multilingual_collection_config.get_category_slug("training", "hr") == "trening"

    def test_get_category_slug_fallback_to_id(self, multilingual_collection_config):
        """Test get_category_slug falls back to category_id."""
        assert multilingual_collection_config.get_category_slug("unknown", "en") == "unknown"

    def test_get_category_info(self, multilingual_collection_config):
        """Test get_category_info returns full category details."""
        info = multilingual_collection_config.get_category_info("news", "en")
        assert info is not None
        assert info["id"] == "news"
        assert info["schema_type"] == "NewsArticle"
        assert info["name"] == "News"
        assert info["slug"] == "news"

    def test_get_category_info_missing(self, multilingual_collection_config):
        """Test get_category_info returns None for missing category."""
        info = multilingual_collection_config.get_category_info("nonexistent", "en")
        assert info is None


class TestCollectionConfigPagination:
    """Test pagination-related methods on CollectionConfigModel."""

    def test_get_pagination_slug_string(self):
        """Test get_pagination_slug with string pattern."""
        config = CollectionConfigModel(
            collection_type="blog",
            pagination=PaginationConfigModel(enabled=True, slug_pattern="page/{n}/"),
        )
        assert config.get_pagination_slug("en") == "page/{n}/"
        assert config.get_pagination_slug("hr") == "page/{n}/"

    def test_get_pagination_slug_dict(self):
        """Test get_pagination_slug with dict pattern."""
        config = CollectionConfigModel(
            collection_type="blog",
            pagination=PaginationConfigModel(
                enabled=True, slug_pattern={"en": "page/{n}/", "hr": "stranica/{n}/"}
            ),
        )
        assert config.get_pagination_slug("en") == "page/{n}/"
        assert config.get_pagination_slug("hr") == "stranica/{n}/"

    def test_get_pagination_slug_fallback(self):
        """Test get_pagination_slug falls back for missing language."""
        config = CollectionConfigModel(
            collection_type="blog",
            pagination=PaginationConfigModel(enabled=True, slug_pattern={"en": "page/{n}/"}),
        )
        # Should fall back to default pattern for missing language
        assert config.get_pagination_slug("hr") == "page/{n}/"


class TestCollectionConfigBreadcrumbs:
    """Test breadcrumb-related methods on CollectionConfigModel."""

    def test_get_breadcrumb_labels_with_config(self):
        """Test get_breadcrumb_labels returns configured labels."""
        config = CollectionConfigModel(
            collection_type="blog",
            breadcrumb_labels={
                "en": BreadcrumbLabelsLangModel(home="Home", blog="Blog"),
                "hr": BreadcrumbLabelsLangModel(home="Početna", blog="Blog"),
            },
        )
        labels_en = config.get_breadcrumb_labels("en")
        assert labels_en["home"] == "Home"
        assert labels_en["blog"] == "Blog"

        labels_hr = config.get_breadcrumb_labels("hr")
        assert labels_hr["home"] == "Početna"

    def test_get_breadcrumb_labels_fallback(self):
        """Test get_breadcrumb_labels returns defaults."""
        config = CollectionConfigModel(collection_type="blog")
        labels = config.get_breadcrumb_labels("en")
        assert labels["home"] == "Home"
        assert labels["blog"] == "Blog"


class TestCollectionConfigTags:
    """Test tag-related configuration (Phase 4 - tags now simple fields)."""

    def test_tag_prefix_configuration(self):
        """Test that tag URL prefixes can be configured per language."""
        config = CollectionConfigModel(
            collection_type="blog",
            url_config={
                "en": UrlConfigLangModel(prefix="blog", tags_prefix="tags"),
                "hr": UrlConfigLangModel(prefix="blog", tags_prefix="oznake"),
            },
        )
        assert config.get_tags_prefix("en") == "tags"
        assert config.get_tags_prefix("hr") == "oznake"

    def test_tags_extracted_from_items(self):
        """Test that tags are now extracted from collection items, not predefined.

        Note: Tag extraction logic has moved to the generator phase.
        Collections no longer have a 'tags' field with TagDefinitionModel.
        """
        config = CollectionConfigModel(collection_type="blog")
        # No tags field on the collection model anymore
        assert not hasattr(config, "tags") or config.__dict__.get("tags") is None


class TestADR004Compliance:
    """Meta-tests to verify ADR-004 compliance.

    ADR-004 states:
    - Default to False to require explicit configuration
    - All page generation is explicit - nothing auto-generated
    """

    def test_new_collection_does_not_auto_paginate(self):
        """Test that a new collection doesn't auto-paginate.

        This was the bug: authors collection had pagination.enabled=True
        by default, causing it to use pagination path generation which
        produced empty listings.
        """
        config = CollectionConfigModel(collection_type="authors")

        # CRITICAL assertion
        assert config.pagination.enabled is False, (
            "New collections must NOT auto-paginate. "
            "This default caused authors listing to fail silently."
        )
        # Note: generate_listing moved to PageConfigFileStructure in unified structure

    def test_blog_collection_requires_explicit_pagination(self):
        """Test that even blog collections need explicit pagination."""
        config = CollectionConfigModel(collection_type="blog")
        assert config.pagination.enabled is False

    def test_tags_collection_requires_explicit_config(self):
        """Test that tags collection needs explicit configuration (pagination defaults to False)."""
        config = CollectionConfigModel(collection_type="tags")
        assert config.pagination.enabled is False
        # generate_listing removed - now in PageConfigFileStructure

    def test_explicit_config_overrides_defaults(self):
        """Test that explicit config properly overrides defaults."""
        config = CollectionConfigModel(
            collection_type="blog",
            pagination=PaginationConfigModel(enabled=True, items_per_page=12),
        )
        assert config.pagination.enabled is True
        assert config.pagination.items_per_page == 12
        # generate_listing removed - now in PageConfigFileStructure


class TestCategoryConfigModel:
    """Test CategoryConfigModel validation."""

    def test_minimal_category(self):
        """Test minimal category definition."""
        category = CategoryConfigModel(id="news")
        assert category.id == "news"
        assert category.schema_type == "BlogPosting"  # default

    def test_category_with_custom_schema(self):
        """Test category with custom schema type."""
        category = CategoryConfigModel(id="news", schema_type="NewsArticle")
        assert category.schema_type == "NewsArticle"

    def test_category_allows_extra_fields(self):
        """Test that category allows language content as extra fields."""
        # Extra="allow" lets us add language codes dynamically
        category = CategoryConfigModel(
            id="news",
            en={"name": "News", "slug": "news"},
            hr={"name": "Novosti", "slug": "novosti"},
        )
        assert category.id == "news"
        # Extra fields accessible via model_dump()
        data = category.model_dump()
        assert data["en"]["name"] == "News"


class TestUrlConfigLangModel:
    """Test UrlConfigLangModel validation."""

    def test_minimal_url_config(self):
        """Test minimal URL config."""
        config = UrlConfigLangModel(prefix="blog")
        assert config.prefix == "blog"
        assert config.tags_prefix == "tags"  # default
        assert config.author_prefix == "author"  # default
        assert config.category_slugs == {}  # default

    def test_full_url_config(self):
        """Test full URL config."""
        config = UrlConfigLangModel(
            prefix="blog",
            tags_prefix="oznake",
            author_prefix="autor",
            category_slugs={"news": "novosti"},
        )
        assert config.tags_prefix == "oznake"
        assert config.author_prefix == "autor"
        assert config.category_slugs["news"] == "novosti"
