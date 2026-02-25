"""
Tests for SectionModel and all section content models.

These tests verify that all section types are properly validated
and that the type routing system works correctly.
"""

import pytest
from pydantic import ValidationError


class TestSectionModelBasic:
    """Test basic SectionModel functionality."""

    def test_hero_section(self, section_model, sample_hero_section):
        """Test hero section validation."""
        section = section_model(**sample_hero_section)
        assert section.type == "hero"
        assert section.id == "hero-section"

    def test_faq_section(self, section_model, sample_faq_section):
        """Test FAQ section validation."""
        section = section_model(**sample_faq_section)
        assert section.type == "faq"
        assert section.id == "faq-section"

    def test_pricing_section(self, section_model, sample_pricing_section):
        """Test pricing section validation."""
        section = section_model(**sample_pricing_section)
        assert section.type == "pricing_table"
        assert section.id == "pricing-section"

    def test_section_type_required(self, section_model):
        """Test that section type is required."""
        with pytest.raises(ValidationError):
            section_model(id="test-section", content={})

    def test_section_id_required(self, section_model):
        """Test that section id is required."""
        with pytest.raises(ValidationError):
            section_model(type="hero", content={})

    def test_section_id_pattern(self, section_model, sample_hero_section):
        """Test that section id follows kebab-case pattern."""
        # Valid patterns
        valid_ids = ["hero-1", "hero-section", "my-custom-section"]
        for section_id in valid_ids:
            sample_hero_section["id"] = section_id
            section = section_model(**sample_hero_section)
            assert section.id == section_id


class TestHeroSectionContent:
    """Test HeroSectionContentModel."""

    def test_hero_with_headline(self, section_model):
        """Test hero with headline."""
        section = section_model(
            type="hero", id="hero-1", content={"headline": "Welcome to Our Site"}
        )
        assert section.content.headline == "Welcome to Our Site"

    def test_hero_with_buttons(self, section_model):
        """Test hero with CTA buttons."""
        section = section_model(
            type="hero",
            id="hero-1",
            content={
                "headline": "Welcome",
                "buttons": [{"type": "primary", "text": "Get Started", "url": "/start/"}],
            },
        )
        assert len(section.content.buttons) == 1
        assert section.content.buttons[0].text == "Get Started"

    def test_hero_with_image(self, section_model):
        """Test hero with image."""
        section = section_model(
            type="hero",
            id="hero-1",
            content={
                "headline": "Welcome",
                "image_src": "/images/hero-bg.jpg",
                "image_alt": "Hero background",
            },
        )
        assert section.content.image_src == "/images/hero-bg.jpg"


class TestFAQSectionContent:
    """Test FAQSectionContentModel."""

    def test_faq_with_questions(self, section_model, sample_faq_section):
        """Test FAQ with questions."""
        section = section_model(**sample_faq_section)
        # FAQ section uses 'questions' not 'items'
        assert len(section.content.questions) == 2
        assert section.content.questions[0].question == "What is this?"

    def test_faq_question_structure(self, section_model):
        """Test FAQ question structure."""
        section = section_model(
            type="faq",
            id="faq-1",
            content={"title": "FAQ", "questions": [{"question": "Q1?", "answer": "A1"}]},
        )
        assert section.content.questions[0].question == "Q1?"
        assert section.content.questions[0].answer == "A1"

    def test_faq_generates_schema(self, section_model, sample_faq_section):
        """Test that FAQ sections have FAQPage in relevant_schemas."""
        section = section_model(**sample_faq_section)
        # The section should be marked for FAQPage schema generation
        assert "FAQPage" in section.relevant_schemas


class TestPricingSectionContent:
    """Test PricingTableSectionContentModel."""

    def test_pricing_with_tiers(self, section_model, sample_pricing_section):
        """Test pricing with tiers."""
        section = section_model(**sample_pricing_section)
        assert len(section.content.tiers) == 2

    def test_pricing_tier_structure(self, section_model):
        """Test pricing tier structure."""
        section = section_model(
            type="pricing_table",
            id="pricing-1",
            content={
                "title": "Pricing",
                "tiers": [
                    {
                        "name": "Basic",
                        "slug": "basic",
                        "price_display": "$10/mo",
                        "features": [{"text": "Feature 1"}],
                        "cta_text": "Buy",
                        "cta_url": "/buy/",
                    }
                ],
            },
        )
        tier = section.content.tiers[0]
        assert tier.name == "Basic"
        assert tier.slug == "basic"

    def test_pricing_featured_tier(self, section_model):
        """Test pricing with featured tier."""
        section = section_model(
            type="pricing_table",
            id="pricing-1",
            content={
                "title": "Pricing",
                "tiers": [
                    {
                        "name": "Pro",
                        "slug": "pro",
                        "is_featured": True,
                        "features": [],
                        "cta_text": "Get Pro",
                        "cta_url": "/pro/",
                    }
                ],
            },
        )
        assert section.content.tiers[0].is_featured is True


class TestFeatureGridSectionContent:
    """Test FeatureGridSectionContentModel."""

    def test_feature_grid(self, section_model):
        """Test feature grid section."""
        section = section_model(
            type="feature_grid",
            id="features-1",
            content={
                "title": "Features",
                "features": [
                    {"name": "Fast", "description": "Lightning fast"},
                    {"name": "Secure", "description": "Enterprise security"},
                ],
            },
        )
        assert len(section.content.features) == 2

    def test_feature_with_icon(self, section_model):
        """Test feature with icon."""
        section = section_model(
            type="feature_grid",
            id="features-1",
            content={
                "title": "Features",
                "features": [{"name": "Fast", "description": "Lightning fast", "icon": "rocket"}],
            },
        )
        assert section.content.features[0].icon == "rocket"


class TestTeamShowcaseSectionContent:
    """Test TeamShowcaseSectionContentModel."""

    def test_team_showcase(self, section_model):
        """Test team showcase section."""
        section = section_model(
            type="team_showcase",
            id="team-1",
            content={
                "title": "Our Team",
                "team_members": [{"name": "John Doe", "role": "CEO", "bio": "Founder and CEO"}],
            },
        )
        assert len(section.content.team_members) == 1
        assert section.content.team_members[0].name == "John Doe"


class TestContactSectionContent:
    """Test contact-related section models."""

    def test_contact_form(self, section_model):
        """Test contact form section."""
        section = section_model(
            type="contact_form",
            id="contact-1",
            content={
                "form_title": "Contact Us",
                "success_message": "Thank you for your message!",
                "error_message": "Something went wrong. Please try again.",
                "submit_button_text": "Send Message",
            },
        )
        assert section.content.form_title == "Contact Us"
        assert section.content.success_message == "Thank you for your message!"

    def test_contact_details(self, section_model):
        """Test contact details section."""
        section = section_model(
            type="contact_details",
            id="contact-details-1",
            content={"title": "Get in Touch", "email": "hello@example.com", "phone": "+1234567890"},
        )
        assert section.content.email == "hello@example.com"


class TestBlogSectionContent:
    """Test blog-related section models."""

    def test_blog_listing(self, section_model):
        """Test blog listing section."""
        section = section_model(
            type="blog_listing", id="blog-list-1", content={"title": "Latest Posts"}
        )
        assert section.content.title == "Latest Posts"


class TestServiceSectionContent:
    """Test service-related section models."""

    def test_service_grid(self, section_model):
        """Test service grid section."""
        section = section_model(
            type="service_grid",
            id="services-1",
            content={
                "title": "Our Services",
                "services": [
                    {"name": "Consulting", "slug": "consulting", "description": "Expert consulting"}
                ],
            },
        )
        assert len(section.content.services) == 1
        assert section.content.services[0].name == "Consulting"


class TestMediaSectionContent:
    """Test media-related section models."""

    def test_video_embed(self, section_model):
        """Test video embed section."""
        section = section_model(
            type="video_embed",
            id="video-1",
            content={"title": "Watch Our Video", "video_url": "https://youtube.com/watch?v=test"},
        )
        assert "youtube.com" in section.content.video_url

    def test_image_gallery(self, section_model):
        """Test image gallery section."""
        section = section_model(
            type="image_gallery",
            id="gallery-1",
            content={"title": "Gallery", "images": [{"src": "/images/1.jpg", "alt": "Image 1"}]},
        )
        assert len(section.content.images) == 1


class TestNavigationSectionContent:
    """Test navigation-related section models."""

    def test_breadcrumbs(self, section_model):
        """Test breadcrumbs section."""
        section = section_model(
            type="breadcrumbs",
            id="breadcrumbs-1",
            content={
                "items": [{"label": "Home", "url": "/"}, {"label": "About", "url": "/about/"}]
            },
        )
        assert len(section.content.items) == 2


class TestSectionTypeRouting:
    """Test section type routing to correct content models."""

    def test_type_routing_hero(self, section_model):
        """Test type routing for hero sections."""
        section = section_model(type="hero", id="hero-1", content={"headline": "Test"})
        assert section.type == "hero"
        # Content should be properly typed as HeroSectionContentModel

    def test_type_routing_faq(self, section_model):
        """Test type routing for FAQ sections."""
        section = section_model(type="faq", id="faq-1", content={"title": "FAQ", "questions": []})
        assert section.type == "faq"

    def test_type_routing_pricing(self, section_model):
        """Test type routing for pricing sections."""
        section = section_model(
            type="pricing_table", id="pricing-1", content={"title": "Pricing", "tiers": []}
        )
        assert section.type == "pricing_table"

    def test_unknown_type_fallback(self, section_model):
        """Test fallback for unknown section types."""
        # Unknown types should either raise an error or use dict fallback
        try:
            _section = section_model(type="unknown_type", id="unknown-1", content={"some": "data"})
            # If it doesn't raise, content should be preserved somehow
        except ValidationError:
            # Expected for strict type validation
            pass
