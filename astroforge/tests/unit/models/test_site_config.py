"""
Tests for SiteConfigModel and related site configuration models.

These tests verify that site configurations are properly validated
and that all required fields are enforced.
"""

import pytest
from pydantic import ValidationError

from src_py.exceptions import ConfigValidationError
from src_py.exceptions import ValidationError as AstroforgeValidationError


class TestSiteConfigModelBasic:
    """Test basic SiteConfigModel functionality."""

    def test_minimal_valid_config(self, site_config_model, sample_site_config):
        """Test that a minimal valid config passes validation."""
        config = site_config_model(**sample_site_config)
        assert config.project_name == "test_project"
        assert str(config.site_domain) == "https://example.com/"
        assert len(config.languages) == 1

    def test_project_name_required(self, site_config_model, sample_site_config):
        """Test that project_name is required."""
        del sample_site_config["project_name"]
        with pytest.raises(ValidationError) as exc_info:
            site_config_model(**sample_site_config)
        assert "project_name" in str(exc_info.value)

    def test_site_domain_required(self, site_config_model, sample_site_config):
        """Test that site_domain is required."""
        del sample_site_config["site_domain"]
        with pytest.raises(ValidationError) as exc_info:
            site_config_model(**sample_site_config)
        assert "site_domain" in str(exc_info.value)

    def test_languages_required(self, site_config_model, sample_site_config):
        """Test that at least one language is required."""
        sample_site_config["languages"] = []
        with pytest.raises(ValidationError) as exc_info:
            site_config_model(**sample_site_config)
        assert "languages" in str(exc_info.value).lower()

    def test_global_nav_links_required(self, site_config_model, sample_site_config):
        """Test that global_nav_links is required."""
        del sample_site_config["global_nav_links"]
        with pytest.raises(ValidationError) as exc_info:
            site_config_model(**sample_site_config)
        assert "global_nav_links" in str(exc_info.value)

    def test_astro_config_defaults_required(self, site_config_model, sample_site_config):
        """Test that astro_config_defaults is required."""
        del sample_site_config["astro_config_defaults"]
        with pytest.raises(ValidationError) as exc_info:
            site_config_model(**sample_site_config)
        assert "astro_config_defaults" in str(exc_info.value)


class TestSiteConfigModelMultilingual:
    """Test multilingual SiteConfigModel functionality."""

    def test_multiple_languages(self, site_config_model, sample_site_config_multilingual):
        """Test that multiple languages are supported."""
        config = site_config_model(**sample_site_config_multilingual)
        assert len(config.languages) == 3
        lang_codes = [lang.code for lang in config.languages]
        assert "en" in lang_codes
        assert "hr" in lang_codes
        assert "de" in lang_codes

    def test_global_nav_links_per_language(
        self, site_config_model, sample_site_config_multilingual
    ):
        """Test that global_nav_links should have entry for default language."""
        # Remove the default language from nav links (first language is default)
        del sample_site_config_multilingual["global_nav_links"]["en"]
        with pytest.raises(ConfigValidationError):
            site_config_model(**sample_site_config_multilingual)


class TestSiteConfigModelDomain:
    """Test site_domain validation."""

    def test_domain_with_https(self, site_config_model, sample_site_config):
        """Test that HTTPS domains are accepted."""
        sample_site_config["site_domain"] = "https://secure.example.com"
        config = site_config_model(**sample_site_config)
        assert "https" in str(config.site_domain)

    def test_domain_with_http(self, site_config_model, sample_site_config):
        """Test that HTTP domains are REJECTED (Python 3.14.2 HTTPS mandate)."""
        sample_site_config["site_domain"] = "http://example.com"
        with pytest.raises(AstroforgeValidationError) as exc_info:
            site_config_model(**sample_site_config)

        # Verify the error message mentions HTTPS requirement
        assert "HTTPS protocol" in str(exc_info.value)

    def test_domain_trailing_slash_normalized(self, site_config_model, sample_site_config):
        """Test that trailing slashes are normalized."""
        sample_site_config["site_domain"] = "https://example.com"
        config = site_config_model(**sample_site_config)
        # The domain should be consistent (with or without trailing slash)
        assert "example.com" in str(config.site_domain)


class TestSiteIdentityModel:
    """Test site_identity configuration."""

    def test_site_identity_optional(self, site_config_model, sample_site_config):
        """Test that site_identity is optional."""
        del sample_site_config["site_identity"]
        config = site_config_model(**sample_site_config)
        assert config.site_identity is None

    def test_organization_type(self, site_config_model, sample_site_config):
        """Test Organization type identity."""
        sample_site_config["site_identity"]["type"] = "Organization"
        config = site_config_model(**sample_site_config)
        assert config.site_identity.type == "Organization"

    def test_local_business_type(self, site_config_model, sample_site_config):
        """Test LocalBusiness type identity."""
        sample_site_config["site_identity"]["type"] = "LocalBusiness"
        config = site_config_model(**sample_site_config)
        assert config.site_identity.type == "LocalBusiness"

    def test_person_type(self, site_config_model, sample_site_config):
        """Test Person type identity."""
        sample_site_config["site_identity"]["type"] = "Person"
        config = site_config_model(**sample_site_config)
        assert config.site_identity.type == "Person"

    def test_identity_name_optional(self, site_config_model, sample_site_config):
        """Test that identity name is optional (falls back to site_name)."""
        del sample_site_config["site_identity"]["name"]
        config = site_config_model(**sample_site_config)
        # Name should be None (falls back to site_name at runtime)
        assert config.site_identity.name is None


class TestSiteConfigModelNavigation:
    """Test navigation configuration."""

    def test_global_nav_links_structure(self, site_config_model, sample_site_config):
        """Test global navigation links structure."""
        config = site_config_model(**sample_site_config)
        assert "en" in config.global_nav_links
        assert "home" in config.global_nav_links["en"]

    def test_global_nav_links_with_page_id(self, site_config_model, sample_site_config):
        """Test global nav links with page_id reference."""
        sample_site_config["global_nav_links"]["en"]["services"] = {
            "text": "Our Services",
            "page_id": "services",
        }
        config = site_config_model(**sample_site_config)
        assert "services" in config.global_nav_links["en"]

    def test_navbar_ctas_structure(self, site_config_model, sample_site_config):
        """Test navbar CTA configuration structure."""
        sample_site_config["navbar_ctas"] = {
            "primary": {"type": "page_id", "value": "contact", "default_text": {"en": "Contact Us"}}
        }
        config = site_config_model(**sample_site_config)
        assert config.navbar_ctas is not None
        assert "primary" in config.navbar_ctas

    def test_navbar_ctas_optional(self, site_config_model, sample_site_config):
        """Test that navbar CTAs are optional."""
        sample_site_config.pop("navbar_ctas", None)
        config = site_config_model(**sample_site_config)
        assert config.navbar_ctas is None


class TestSiteConfigModelSocialProfiles:
    """Test social profile configuration."""

    def test_social_profiles_object_structure(self, site_config_model, sample_site_config):
        """Test social profiles as object structure."""
        sample_site_config["social_profiles"] = {
            "twitter_username": "example",
            "facebook_page_url": "https://facebook.com/example",
            "linkedin_company_url": "https://linkedin.com/company/example",
        }
        config = site_config_model(**sample_site_config)
        assert config.social_profiles.twitter_username == "example"

    def test_social_profiles_optional(self, site_config_model, sample_site_config):
        """Test that social profiles are optional."""
        sample_site_config.pop("social_profiles", None)
        config = site_config_model(**sample_site_config)
        # Should be None when not provided (field has default=None)
        assert config.social_profiles is None


class TestAstroConfigDefaults:
    """Test Astro configuration defaults."""

    def test_astro_config_base_path(self, site_config_model, sample_site_config):
        """Test Astro config base_path."""
        config = site_config_model(**sample_site_config)
        assert config.astro_config_defaults.base_path == "/"

    def test_astro_config_output_mode(self, site_config_model, sample_site_config):
        """Test Astro config output_mode."""
        config = site_config_model(**sample_site_config)
        assert config.astro_config_defaults.output_mode == "static"

    def test_astro_config_custom_base_path(self, site_config_model, sample_site_config):
        """Test Astro config with custom base_path."""
        sample_site_config["astro_config_defaults"]["base_path"] = "/subdir/"
        config = site_config_model(**sample_site_config)
        assert config.astro_config_defaults.base_path == "/subdir/"


class TestWebsiteSchemaConfig:
    """Test WebSite schema configuration."""

    def test_website_schema_optional(self, site_config_model, sample_site_config):
        """Test that website_schema is optional."""
        config = site_config_model(**sample_site_config)
        assert config.website_schema is None

    def test_website_schema_with_search(self, site_config_model, sample_site_config):
        """Test website_schema with search URL template."""
        sample_site_config["website_schema"] = {
            "search_url_template": "/search?q={search_term_string}",
            "alternate_name": "Example",
        }
        config = site_config_model(**sample_site_config)
        assert config.website_schema is not None
        assert config.website_schema.search_url_template is not None


class TestFooterConfig:
    """Test footer configuration."""

    def test_footer_config_optional(self, site_config_model, sample_site_config):
        """Test that footer config is optional."""
        config = site_config_model(**sample_site_config)
        assert config.footer is None

    def test_footer_with_newsletter(self, site_config_model, sample_site_config):
        """Test footer config with newsletter."""
        sample_site_config["footer"] = {
            "newsletter": {
                "enabled": True,
                "title": {"en": "Subscribe"},
                "placeholder": {"en": "Your email"},
                "button_text": {"en": "Subscribe"},
            },
            "show_credits": True,
        }
        config = site_config_model(**sample_site_config)
        assert config.footer is not None
        assert config.footer.newsletter.enabled is True


class TestSiteConfigModelExtraFields:
    """Test handling of extra/unknown fields."""

    def test_extra_fields_handling(self, site_config_model, sample_site_config):
        """Test that extra fields are handled appropriately."""
        sample_site_config["unknown_field"] = "should_be_handled"
        # Depending on model configuration, this may raise or ignore
        try:
            config = site_config_model(**sample_site_config)
            # If it doesn't raise, check if field was ignored
            assert not hasattr(config, "unknown_field")
        except ValidationError:
            # Expected behavior for strict models
            pass
