"""
ASTROFORGE Test Configuration and Shared Fixtures

This module provides common fixtures and utilities for all test modules.
"""

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

import pytest

# Add project root and src_py to path for imports
# src_py is needed for bare imports like `from exceptions import ...`
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src_py"))


# =============================================================================
# PATH FIXTURES
# =============================================================================


@pytest.fixture
def project_root() -> Path:
    """Return the project root directory."""
    return PROJECT_ROOT


@pytest.fixture
def config_dir(project_root: Path) -> Path:
    """Return the config directory."""
    return project_root / "config"


@pytest.fixture
def templates_dir(project_root: Path) -> Path:
    """Return the templates directory."""
    return project_root / "templates_astro"


@pytest.fixture
def temp_dir():
    """Provide a temporary directory that's cleaned up after test."""
    temp_path = tempfile.mkdtemp(prefix="astroforge_test_")
    yield Path(temp_path)
    shutil.rmtree(temp_path, ignore_errors=True)


# =============================================================================
# SAMPLE DATA FIXTURES
# =============================================================================


@pytest.fixture
def sample_site_config() -> dict[str, Any]:
    """Return a minimal valid site configuration."""
    return {
        "project_name": "test_project",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "default_og_locale": "en_US",
        "languages": [{"code": "en", "name": "English", "og_locale": "en_US"}],
        "site_identity": {
            "type": "Organization",
            "name": "Test Organization",
            "description": "A test organization",
        },
        "global_nav_links": {"en": {"home": "home", "about": "about"}},
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }


@pytest.fixture
def sample_site_config_multilingual() -> dict[str, Any]:
    """Return a multilingual site configuration."""
    return {
        "project_name": "test_multilingual",
        "site_domain": "https://example.com",
        "site_name": "Test Multilingual Site",
        "author": "Test Author",
        "default_og_locale": "en_US",
        "languages": [
            {"code": "en", "name": "English", "og_locale": "en_US"},
            {"code": "hr", "name": "Croatian", "og_locale": "hr_HR"},
            {"code": "de", "name": "German", "og_locale": "de_DE"},
        ],
        "site_identity": {
            "type": "Organization",
            "name": "Test Organization",
            "description": "A test organization",
        },
        "global_nav_links": {
            "en": {"home": "home", "about": "about"},
            "hr": {"home": "home", "about": "about"},
            "de": {"home": "home", "about": "about"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }


@pytest.fixture
def sample_page_config() -> dict[str, Any]:
    """Return a minimal valid page configuration."""
    return {
        "page_id": "test_page",
        "en": {
            "slug": "test",
            "seo": {
                "title": "Test Page | Test Site",
                "meta_description": "This is a test page for unit testing.",
            },
            "sections": [
                {
                    "type": "hero",
                    "id": "hero-1",
                    "content": {"headline": "Test Headline", "subheadline": "Test subheadline"},
                }
            ],
        },
    }


@pytest.fixture
def sample_homepage_config() -> dict[str, Any]:
    """Return a homepage configuration."""
    return {
        "page_id": "home",
        "en": {
            "slug": "",
            "seo": {"title": "Home | Test Site", "meta_description": "Welcome to our test site."},
            "sections": [
                {
                    "type": "hero",
                    "id": "hero-home",
                    "content": {"headline": "Welcome", "subheadline": "To our test site"},
                }
            ],
        },
    }


@pytest.fixture
def sample_blog_collection_config() -> dict[str, Any]:
    """Return a blog collection configuration."""
    return {
        "collection_name": "blog",
        "collection_type": "blog",
        "schema_type": "BlogPosting",
        "generate_listing": True,
        "url_config": {"en": {"prefix": "blog", "tags_prefix": "tags", "author_prefix": "author"}},
        "categories": [
            {"id": "news", "en": {"name": "News", "slug": "news"}},
            {"id": "tutorials", "en": {"name": "Tutorials", "slug": "tutorials"}},
        ],
    }


@pytest.fixture
def sample_blog_post() -> dict[str, Any]:
    """Return a sample blog post."""
    return {
        "item_id": "test-post",
        "date_published": "2026-01-15",
        "category_id": "news",
        "en": {
            "title": "Test Blog Post",
            "slug": "test-blog-post",
            "excerpt": "This is a test blog post excerpt.",
            "content": "# Test Content\n\nThis is the full content.",
            "tags": ["test", "example"],
            "author_slug": "test-author",
        },
    }


@pytest.fixture
def sample_author() -> dict[str, Any]:
    """Return a sample author."""
    return {
        "item_id": "test-author",
        "en": {
            "name": "Test Author",
            "slug": "test-author",
            "bio": "A test author for unit testing.",
            "short_bio": "Test author",
            "job_title": "Software Engineer",
        },
    }


# =============================================================================
# SECTION FIXTURES
# =============================================================================


@pytest.fixture
def sample_hero_section() -> dict[str, Any]:
    """Return a hero section configuration."""
    return {
        "type": "hero",
        "id": "hero-section",
        "content": {
            "headline": "Welcome to Our Site",
            "subheadline": "The best site ever",
            "buttons": [{"type": "primary", "text": "Get Started", "url": "/contact/"}],
        },
    }


@pytest.fixture
def sample_faq_section() -> dict[str, Any]:
    """Return a FAQ section configuration."""
    return {
        "type": "faq",
        "id": "faq-section",
        "content": {
            "title": "Frequently Asked Questions",
            "questions": [
                {"question": "What is this?", "answer": "This is a test FAQ."},
                {"question": "How does it work?", "answer": "It works through magic."},
            ],
        },
    }


@pytest.fixture
def sample_pricing_section() -> dict[str, Any]:
    """Return a pricing section configuration."""
    return {
        "type": "pricing_table",
        "id": "pricing-section",
        "content": {
            "title": "Our Pricing",
            "tiers": [
                {
                    "name": "Basic",
                    "slug": "basic",
                    "price_display": "$9/mo",
                    "features": [{"text": "Feature 1"}, {"text": "Feature 2"}],
                    "cta_text": "Get Started",
                    "cta_url": "/signup/",
                },
                {
                    "name": "Pro",
                    "slug": "pro",
                    "price_display": "$29/mo",
                    "features": [{"text": "All Basic features"}, {"text": "Feature 3"}],
                    "cta_text": "Get Pro",
                    "cta_url": "/signup/pro/",
                },
            ],
        },
    }


# =============================================================================
# MODEL FIXTURES
# =============================================================================


@pytest.fixture
def site_config_model():
    """Return the SiteConfigModel class."""
    from src_py.config_models import SiteConfigModel

    return SiteConfigModel


@pytest.fixture
def page_config_model():
    """Return the PageConfigFileStructure class."""
    from src_py.config_models import PageConfigFileStructure

    return PageConfigFileStructure


@pytest.fixture
def section_model():
    """Return the SectionModel class."""
    from src_py.config_models.sections import SectionModel

    return SectionModel


# =============================================================================
# UTILITY FIXTURES
# =============================================================================


@pytest.fixture
def json_ld_builder():
    """Return a JsonLdBuilder instance."""
    from src_py.jsonld import JsonLdBuilder

    return JsonLdBuilder.from_strings(site_domain="https://example.com", site_name="Test Site")


@pytest.fixture
def schema_id_generator():
    """Return a SchemaIdGenerator instance."""
    from src_py.jsonld.id_generator import SchemaIdGenerator

    return SchemaIdGenerator(site_domain="https://example.com")


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================


def assert_valid_json_ld(json_ld: dict[str, Any]) -> None:
    """Assert that a JSON-LD object has required fields."""
    assert "@context" in json_ld or "@type" in json_ld, "JSON-LD must have @context or @type"
    if "@context" in json_ld:
        assert json_ld["@context"] == "https://schema.org" or "schema.org" in str(
            json_ld["@context"]
        ), "Context must reference schema.org"


def assert_valid_schema_type(json_ld: dict[str, Any], expected_type: str) -> None:
    """Assert that a JSON-LD object has the expected schema type."""
    actual_type = json_ld.get("@type")
    assert actual_type == expected_type, f"Expected @type={expected_type}, got {actual_type}"


def create_temp_yaml_file(temp_dir: Path, filename: str, content: dict[str, Any]) -> Path:
    """Create a temporary YAML file with given content."""
    import yaml

    file_path = temp_dir / filename
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w") as f:
        yaml.dump(content, f, default_flow_style=False)
    return file_path
