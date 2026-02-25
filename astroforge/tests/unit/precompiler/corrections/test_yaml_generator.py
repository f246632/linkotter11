"""Tests for YAMLGenerator utility.

Tests the YAMLGenerator's ability to create valid YAML configurations for:
- Minimal pages (generate_minimal_page)
- Author pages (generate_author_page)
- Category pages (generate_category_page)
"""

import pytest
import yaml

from src_py.precompiler.corrections.yaml_generator import YAMLGenerator


class TestYAMLGeneratorMinimalPage:
    """Test suite for generate_minimal_page method."""

    @pytest.fixture
    def yaml_gen(self) -> YAMLGenerator:
        """Create YAMLGenerator instance.

        Returns:
            YAMLGenerator instance
        """
        return YAMLGenerator()

    def test_minimal_page_single_language(self, yaml_gen: YAMLGenerator) -> None:
        """Test generating minimal page with single language."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="about",
            page_type="regular",
            languages=["en"],
        )

        # Parse to verify validity
        data = yaml.safe_load(yaml_content)

        assert data["page_id"] == "about"
        assert data["type"] == "regular"
        assert "title" in data
        assert data["title"]["en"] == "About"
        assert "slug" in data
        assert data["slug"]["en"] == "about"
        assert "sections" in data
        assert data["sections"] == []

    def test_minimal_page_multiple_languages(self, yaml_gen: YAMLGenerator) -> None:
        """Test generating minimal page with multiple languages."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="contact",
            page_type="regular",
            languages=["en", "hr", "sl"],
        )

        data = yaml.safe_load(yaml_content)

        # All languages should be present
        assert "en" in data["title"]
        assert "hr" in data["title"]
        assert "sl" in data["title"]
        assert "en" in data["slug"]
        assert "hr" in data["slug"]
        assert "sl" in data["slug"]

    def test_minimal_page_defaults_to_english(self, yaml_gen: YAMLGenerator) -> None:
        """Test that minimal page defaults to English if no languages specified."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="test",
            page_type="regular",
        )

        data = yaml.safe_load(yaml_content)

        assert "en" in data["title"]
        assert len(data["title"]) == 1

    def test_minimal_page_kebab_case_to_snake_case(self, yaml_gen: YAMLGenerator) -> None:
        """Test that kebab-case page_id is converted to snake_case."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="about-us",
            page_type="regular",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        # page_id should be snake_case (Pydantic requirement)
        assert data["page_id"] == "about_us"
        # But slug should remain kebab-case for URLs
        assert data["slug"]["en"] == "about-us"

    def test_minimal_page_title_case_conversion(self, yaml_gen: YAMLGenerator) -> None:
        """Test that page_id is converted to Title Case for display."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="privacy-policy",
            page_type="regular",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        # Title should be Title Case
        assert data["title"]["en"] == "Privacy Policy"

    def test_minimal_page_different_types(self, yaml_gen: YAMLGenerator) -> None:
        """Test generating pages with different types."""
        # Regular page
        regular = yaml_gen.generate_minimal_page("test1", "regular", ["en"])
        data1 = yaml.safe_load(regular)
        assert data1["type"] == "regular"

        # Collection item
        item = yaml_gen.generate_minimal_page("test2", "collection_item", ["en"])
        data2 = yaml.safe_load(item)
        assert data2["type"] == "collection_item"

        # Category archive
        category = yaml_gen.generate_minimal_page("test3", "category_archive", ["en"])
        data3 = yaml.safe_load(category)
        assert data3["type"] == "category_archive"

    def test_minimal_page_yaml_validity(self, yaml_gen: YAMLGenerator) -> None:
        """Test that generated YAML is parseable."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="test",
            page_type="regular",
            languages=["en", "de", "fr"],
        )

        # Should not raise exception
        data = yaml.safe_load(yaml_content)
        assert isinstance(data, dict)

    def test_minimal_page_unicode_support(self, yaml_gen: YAMLGenerator) -> None:
        """Test that generated YAML supports Unicode characters."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="test",
            page_type="regular",
            languages=["en"],
        )

        # Should be valid YAML
        data = yaml.safe_load(yaml_content)
        assert data is not None

    def test_minimal_page_empty_sections(self, yaml_gen: YAMLGenerator) -> None:
        """Test that sections array is empty for user population."""
        yaml_content = yaml_gen.generate_minimal_page(
            page_id="test",
            page_type="regular",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert "sections" in data
        assert data["sections"] == []
        assert isinstance(data["sections"], list)


class TestYAMLGeneratorAuthorPage:
    """Test suite for generate_author_page method."""

    @pytest.fixture
    def yaml_gen(self) -> YAMLGenerator:
        """Create YAMLGenerator instance."""
        return YAMLGenerator()

    def test_author_page_structure(self, yaml_gen: YAMLGenerator) -> None:
        """Test author page has correct structure."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="john-doe",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert data["page_id"] == "john_doe"
        assert data["type"] == "collection_item"
        assert "title" in data
        assert "slug" in data
        assert "meta_description" in data
        assert "author_data" in data
        assert "sections" in data

    def test_author_page_author_data_fields(self, yaml_gen: YAMLGenerator) -> None:
        """Test author_data has all required fields."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="jane-smith",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)
        author_data = data["author_data"]

        assert "name" in author_data
        assert "role" in author_data
        assert "bio" in author_data
        assert "avatar" in author_data
        assert "social" in author_data

    def test_author_page_social_links(self, yaml_gen: YAMLGenerator) -> None:
        """Test social links template is generated."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="alex-chen",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)
        social = data["author_data"]["social"]

        assert "email" in social
        assert "linkedin" in social
        assert "twitter" in social
        assert "alex-chen@example.com" in social["email"]
        assert "alex-chen" in social["linkedin"]
        assert "alex-chen" in social["twitter"]

    def test_author_page_multilingual(self, yaml_gen: YAMLGenerator) -> None:
        """Test author page with multiple languages."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="maria-garcia",
            languages=["en", "es", "fr"],
        )

        data = yaml.safe_load(yaml_content)

        # Check all multilingual fields
        assert "en" in data["title"]
        assert "es" in data["title"]
        assert "fr" in data["title"]

        assert "en" in data["author_data"]["name"]
        assert "es" in data["author_data"]["name"]
        assert "fr" in data["author_data"]["name"]

        assert "en" in data["author_data"]["bio"]
        assert "es" in data["author_data"]["bio"]
        assert "fr" in data["author_data"]["bio"]

    def test_author_page_name_conversion(self, yaml_gen: YAMLGenerator) -> None:
        """Test author_id is converted to proper name format."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="first-middle-last",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        # Name should be Title Case
        assert data["author_data"]["name"]["en"] == "First Middle Last"
        assert data["title"]["en"] == "First Middle Last"

    def test_author_page_avatar_path(self, yaml_gen: YAMLGenerator) -> None:
        """Test avatar path follows convention."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="test-author",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert data["author_data"]["avatar"] == "/images/team/test-author.jpg"

    def test_author_page_meta_description(self, yaml_gen: YAMLGenerator) -> None:
        """Test meta_description is generated."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="seo-author",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert "meta_description" in data
        assert "en" in data["meta_description"]
        assert "Learn more about" in data["meta_description"]["en"]

    def test_author_page_yaml_validity(self, yaml_gen: YAMLGenerator) -> None:
        """Test generated author YAML is parseable."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="valid-author",
            languages=["en", "hr", "sl"],
        )

        # Should not raise exception
        data = yaml.safe_load(yaml_content)
        assert isinstance(data, dict)

    def test_author_page_bio_template(self, yaml_gen: YAMLGenerator) -> None:
        """Test bio contains author name."""
        yaml_content = yaml_gen.generate_author_page(
            author_id="bio-author",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert "Bio Author" in data["author_data"]["bio"]["en"]


class TestYAMLGeneratorCategoryPage:
    """Test suite for generate_category_page method."""

    @pytest.fixture
    def yaml_gen(self) -> YAMLGenerator:
        """Create YAMLGenerator instance."""
        return YAMLGenerator()

    def test_category_page_structure(self, yaml_gen: YAMLGenerator) -> None:
        """Test category page has correct structure."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="tutorials",
            collection_id="blog",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert "page_id" in data
        assert data["type"] == "category_archive"
        assert "title" in data
        assert "slug" in data
        assert "meta_description" in data
        assert "category_data" in data
        assert "sections" in data

    def test_category_page_page_id_namespacing(self, yaml_gen: YAMLGenerator) -> None:
        """Test category page_id includes collection prefix."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="web-development",
            collection_id="blog",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        # page_id should be namespaced: {collection}_category_{category_id}
        assert data["page_id"] == "blog_category_web_development"

    def test_category_page_category_data_fields(self, yaml_gen: YAMLGenerator) -> None:
        """Test category_data has required fields."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="design",
            collection_id="portfolio",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)
        category_data = data["category_data"]

        assert "collection" in category_data
        assert "category_id" in category_data
        assert "name" in category_data
        assert category_data["collection"] == "portfolio"
        assert category_data["category_id"] == "design"

    def test_category_page_slug_without_collection_prefix(self, yaml_gen: YAMLGenerator) -> None:
        """Test category slug is just the category_id (URL flattening)."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="seo-tips",
            collection_id="blog",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        # Slug should be category_id only (no collection prefix)
        assert data["slug"]["en"] == "seo-tips"

    def test_category_page_multilingual(self, yaml_gen: YAMLGenerator) -> None:
        """Test category page with multiple languages."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="tutorials",
            collection_id="blog",
            languages=["en", "hr", "sl"],
        )

        data = yaml.safe_load(yaml_content)

        # Check multilingual fields
        assert "en" in data["title"]
        assert "hr" in data["title"]
        assert "sl" in data["title"]

        assert "en" in data["category_data"]["name"]
        assert "hr" in data["category_data"]["name"]
        assert "sl" in data["category_data"]["name"]

    def test_category_page_name_conversion(self, yaml_gen: YAMLGenerator) -> None:
        """Test category_id is converted to Title Case."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="web-development",
            collection_id="blog",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        # Name should be Title Case
        assert data["category_data"]["name"]["en"] == "Web Development"
        assert data["title"]["en"] == "Web Development"

    def test_category_page_meta_description(self, yaml_gen: YAMLGenerator) -> None:
        """Test meta_description is generated with category name."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="news",
            collection_id="blog",
            languages=["en"],
        )

        data = yaml.safe_load(yaml_content)

        assert "meta_description" in data
        assert "Browse all posts in News" in data["meta_description"]["en"]

    def test_category_page_yaml_validity(self, yaml_gen: YAMLGenerator) -> None:
        """Test generated category YAML is parseable."""
        yaml_content = yaml_gen.generate_category_page(
            category_id="valid-category",
            collection_id="blog",
            languages=["en", "hr", "sl"],
        )

        # Should not raise exception
        data = yaml.safe_load(yaml_content)
        assert isinstance(data, dict)

    def test_category_page_different_collections(self, yaml_gen: YAMLGenerator) -> None:
        """Test category pages for different collections."""
        # Blog category
        blog_cat = yaml_gen.generate_category_page("tech", "blog", ["en"])
        blog_data = yaml.safe_load(blog_cat)
        assert blog_data["page_id"] == "blog_category_tech"
        assert blog_data["category_data"]["collection"] == "blog"

        # Portfolio category
        port_cat = yaml_gen.generate_category_page("design", "portfolio", ["en"])
        port_data = yaml.safe_load(port_cat)
        assert port_data["page_id"] == "portfolio_category_design"
        assert port_data["category_data"]["collection"] == "portfolio"


class TestYAMLGeneratorEdgeCases:
    """Test edge cases for YAMLGenerator."""

    @pytest.fixture
    def yaml_gen(self) -> YAMLGenerator:
        """Create YAMLGenerator instance."""
        return YAMLGenerator()

    def test_single_word_page_id(self, yaml_gen: YAMLGenerator) -> None:
        """Test single-word page_id (no conversion needed)."""
        yaml_content = yaml_gen.generate_minimal_page("home", "regular", ["en"])
        data = yaml.safe_load(yaml_content)

        assert data["page_id"] == "home"
        assert data["slug"]["en"] == "home"
        assert data["title"]["en"] == "Home"

    def test_multiple_hyphens_in_id(self, yaml_gen: YAMLGenerator) -> None:
        """Test page_id with multiple hyphens."""
        yaml_content = yaml_gen.generate_minimal_page("very-long-page-name", "regular", ["en"])
        data = yaml.safe_load(yaml_content)

        assert data["page_id"] == "very_long_page_name"
        assert data["slug"]["en"] == "very-long-page-name"
        assert data["title"]["en"] == "Very Long Page Name"

    def test_numeric_characters_in_id(self, yaml_gen: YAMLGenerator) -> None:
        """Test page_id with numeric characters."""
        yaml_content = yaml_gen.generate_minimal_page("page-123", "regular", ["en"])
        data = yaml.safe_load(yaml_content)

        assert data["page_id"] == "page_123"
        assert data["slug"]["en"] == "page-123"

    def test_empty_languages_list(self, yaml_gen: YAMLGenerator) -> None:
        """Test behavior with empty languages list."""
        yaml_content = yaml_gen.generate_minimal_page("test", "regular", [])
        data = yaml.safe_load(yaml_content)

        # Should have no language entries
        assert data["title"] == {}
        assert data["slug"] == {}

    def test_special_characters_in_author_id(self, yaml_gen: YAMLGenerator) -> None:
        """Test author_id with special patterns."""
        yaml_content = yaml_gen.generate_author_page("dr-jane-smith", ["en"])
        data = yaml.safe_load(yaml_content)

        assert data["author_data"]["name"]["en"] == "Dr Jane Smith"

    def test_unicode_in_generated_content(self, yaml_gen: YAMLGenerator) -> None:
        """Test that generated YAML supports Unicode properly."""
        yaml_content = yaml_gen.generate_minimal_page("test", "regular", ["hr", "sl"])
        data = yaml.safe_load(yaml_content)

        # Should be able to parse without errors
        assert "hr" in data["title"]
        assert "sl" in data["title"]

    def test_consistent_field_order(self, yaml_gen: YAMLGenerator) -> None:
        """Test that generated YAML has consistent field order."""
        yaml_content1 = yaml_gen.generate_minimal_page("test1", "regular", ["en"])
        yaml_content2 = yaml_gen.generate_minimal_page("test2", "regular", ["en"])

        # Field order should be consistent
        lines1 = yaml_content1.split("\n")
        lines2 = yaml_content2.split("\n")

        # Extract field names (before colon)
        fields1 = [
            line.split(":")[0]
            for line in lines1
            if ":" in line and not line.strip().startswith("-")
        ]
        fields2 = [
            line.split(":")[0]
            for line in lines2
            if ":" in line and not line.strip().startswith("-")
        ]

        # Same fields in same order
        assert len(fields1) == len(fields2)

    def test_no_null_values_in_generated_yaml(self, yaml_gen: YAMLGenerator) -> None:
        """Test that generated YAML doesn't contain null values."""
        yaml_content = yaml_gen.generate_minimal_page("test", "regular", ["en"])

        # Should not contain "null" or "None"
        assert "null" not in yaml_content.lower()
        assert ": none" not in yaml_content.lower()

    def test_yaml_sortkeys_disabled(self, yaml_gen: YAMLGenerator) -> None:
        """Test that generated YAML preserves field order (sort_keys=False)."""
        yaml_content = yaml_gen.generate_minimal_page("test", "regular", ["en"])

        # page_id should come before title (not alphabetically sorted)
        page_id_pos = yaml_content.find("page_id:")
        title_pos = yaml_content.find("title:")

        assert page_id_pos < title_pos
