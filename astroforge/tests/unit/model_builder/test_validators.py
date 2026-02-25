"""Tests for MODEL validation system."""

from datetime import datetime

import pytest

from src_py.model_builder.model_schema import (
    AssetManifest,
    ModelMeta,
    ResolvedHead,
    ResolvedPage,
    ResolvedSection,
    ResolvedURL,
    WebsiteModel,
)
from src_py.model_builder.validators import (
    ModelValidator,
    ValidationIssue,
    ValidationReport,
)


class TestValidationIssue:
    """Tests for ValidationIssue dataclass."""

    def test_validation_issue_creation(self) -> None:
        """Test creating a validation issue."""
        issue = ValidationIssue(
            severity="ERROR",
            category="url",
            message="Duplicate URL",
            page_id="home",
            location="url.path.en",
            details={"url": "/", "pages": ["home", "index"]},
        )

        assert issue.severity == "ERROR"
        assert issue.category == "url"
        assert issue.message == "Duplicate URL"
        assert issue.page_id == "home"
        assert issue.location == "url.path.en"
        assert issue.details == {"url": "/", "pages": ["home", "index"]}

    def test_validation_issue_to_dict(self) -> None:
        """Test converting validation issue to dictionary."""
        issue = ValidationIssue(
            severity="WARNING",
            category="translation",
            message="Missing translation",
            page_id="about",
            details={"language": "de"},
        )

        issue_dict = issue.to_dict()

        assert issue_dict["severity"] == "WARNING"
        assert issue_dict["category"] == "translation"
        assert issue_dict["message"] == "Missing translation"
        assert issue_dict["page_id"] == "about"
        assert issue_dict["details"] == {"language": "de"}


class TestValidationReport:
    """Tests for ValidationReport dataclass."""

    def test_validation_report_creation(self) -> None:
        """Test creating an empty validation report."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime(2026, 2, 11, 12, 0, 0),
            model_version="1.0.0",
        )

        assert report.success is True
        assert report.total_issues == 0
        assert report.errors == 0
        assert report.warnings == 0
        assert report.info == 0
        assert len(report.issues) == 0

    def test_add_error_issue(self) -> None:
        """Test adding ERROR-level issue updates counters and success flag."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version="1.0.0",
        )

        issue = ValidationIssue(
            severity="ERROR",
            category="url",
            message="Duplicate URL",
        )

        report.add_issue(issue)

        assert report.success is False  # Error should flip success flag
        assert report.total_issues == 1
        assert report.errors == 1
        assert report.warnings == 0
        assert len(report.issues) == 1

    def test_add_warning_issue(self) -> None:
        """Test adding WARNING-level issue keeps success=True."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version="1.0.0",
        )

        issue = ValidationIssue(
            severity="WARNING",
            category="translation",
            message="Missing hreflang",
        )

        report.add_issue(issue)

        assert report.success is True  # Warnings don't flip success flag
        assert report.total_issues == 1
        assert report.errors == 0
        assert report.warnings == 1

    def test_add_info_issue(self) -> None:
        """Test adding INFO-level issue."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version="1.0.0",
        )

        issue = ValidationIssue(
            severity="INFO",
            category="navigation",
            message="No navigation defined",
        )

        report.add_issue(issue)

        assert report.success is True
        assert report.total_issues == 1
        assert report.info == 1

    def test_has_errors(self) -> None:
        """Test has_errors() method."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version="1.0.0",
        )

        assert report.has_errors() is False

        report.add_issue(ValidationIssue(severity="ERROR", category="url", message="Error"))

        assert report.has_errors() is True

    def test_get_issues_by_category(self) -> None:
        """Test filtering issues by category."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version="1.0.0",
        )

        report.add_issue(ValidationIssue(severity="ERROR", category="url", message="URL error"))
        report.add_issue(
            ValidationIssue(
                severity="WARNING", category="translation", message="Translation warning"
            )
        )
        report.add_issue(
            ValidationIssue(severity="ERROR", category="url", message="Another URL error")
        )

        url_issues = report.get_issues_by_category("url")
        translation_issues = report.get_issues_by_category("translation")

        assert len(url_issues) == 2
        assert len(translation_issues) == 1
        assert all(issue.category == "url" for issue in url_issues)

    def test_get_issues_by_severity(self) -> None:
        """Test filtering issues by severity."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime.now(),
            model_version="1.0.0",
        )

        report.add_issue(ValidationIssue(severity="ERROR", category="url", message="Error 1"))
        report.add_issue(
            ValidationIssue(severity="WARNING", category="translation", message="Warning 1")
        )
        report.add_issue(ValidationIssue(severity="ERROR", category="reference", message="Error 2"))

        errors = report.get_issues_by_severity("ERROR")
        warnings = report.get_issues_by_severity("WARNING")

        assert len(errors) == 2
        assert len(warnings) == 1

    def test_to_json(self) -> None:
        """Test exporting report as JSON."""
        report = ValidationReport(
            success=False,
            total_issues=1,
            errors=1,
            warnings=0,
            info=0,
            issues=[
                ValidationIssue(
                    severity="ERROR",
                    category="url",
                    message="Duplicate URL",
                    page_id="home",
                )
            ],
            checked_at=datetime(2026, 2, 11, 12, 0, 0),
            model_version="1.0.0",
        )

        json_str = report.to_json()

        assert '"success": false' in json_str
        assert '"total_issues": 1' in json_str
        assert '"errors": 1' in json_str
        assert '"Duplicate URL"' in json_str

    def test_to_dict(self) -> None:
        """Test converting report to dictionary."""
        report = ValidationReport(
            success=True,
            total_issues=0,
            errors=0,
            warnings=0,
            info=0,
            issues=[],
            checked_at=datetime(2026, 2, 11, 12, 0, 0),
            model_version="1.0.0",
        )

        report_dict = report.to_dict()

        assert report_dict["success"] is True
        assert report_dict["total_issues"] == 0
        assert report_dict["model_version"] == "1.0.0"
        assert isinstance(report_dict["issues"], list)


class TestModelValidator:
    """Tests for ModelValidator class."""

    @pytest.fixture
    def minimal_model(self) -> WebsiteModel:
        """Create minimal valid WebsiteModel for testing."""
        return WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime(2026, 2, 11, 12, 0, 0),
                generator_version="1.0.0",
                source_config="/path/to/config",
                languages=["en", "de"],
                default_language="en",
            ),
            site={"base_url": "https://example.com", "title": "Test Site"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/", "de": "/"},
                        canonical="https://example.com/",
                        hreflang=[
                            {"lang": "en", "url": "https://example.com/"},
                            {"lang": "de", "url": "https://example.com/de/"},
                        ],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home", "de": "Startseite"},
                        meta=[
                            {"name": "description", "content": "Home page", "lang": "en"},
                            {"name": "description", "content": "Startseite", "lang": "de"},
                        ],
                        canonical="https://example.com/",
                        hreflang=[
                            {"lang": "en", "url": "https://example.com/"},
                            {"lang": "de", "url": "https://example.com/de/"},
                        ],
                        og={"en": {}, "de": {}},
                        twitter={"en": {}, "de": {}},
                        jsonld={
                            "@context": "https://schema.org",
                            "@type": "WebPage",
                            "name": "Home",
                        },
                    ),
                    sections=[],
                    breadcrumbs=[],
                )
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": ["https://example.com/"], "de": ["https://example.com/de/"]},
            navigation={},
        )

    def test_validator_initialization(self, minimal_model: WebsiteModel) -> None:
        """Test ModelValidator initialization."""
        validator = ModelValidator(minimal_model)

        assert validator.model == minimal_model
        assert len(validator.page_index) == 1
        assert "home" in validator.page_index
        assert "en" in validator.url_index
        assert "de" in validator.url_index

    def test_validate_returns_report(self, minimal_model: WebsiteModel) -> None:
        """Test validate() returns ValidationReport."""
        validator = ModelValidator(minimal_model)
        report = validator.validate()

        assert isinstance(report, ValidationReport)
        assert report.model_version == "1.0.0"

    def test_minimal_model_passes_validation(self, minimal_model: WebsiteModel) -> None:
        """Test that minimal valid model passes all validations."""
        validator = ModelValidator(minimal_model)
        report = validator.validate()

        # Should have no errors (warnings/info OK)
        assert report.has_errors() is False

    def test_validate_url_uniqueness_detects_duplicates(self) -> None:
        """Test URL uniqueness validation detects duplicate URLs in same language."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home"},
                        meta=[{"name": "description", "content": "Home", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={},
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
                ResolvedPage(
                    id="index",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},  # Duplicate URL!
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Index"},
                        meta=[{"name": "description", "content": "Index", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={},
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_url_uniqueness()

        assert len(issues) == 1
        assert issues[0].severity == "ERROR"
        assert issues[0].category == "url"
        assert "Duplicate URL" in issues[0].message
        assert "/" in issues[0].details["url"]
        assert set(issues[0].details["pages"]) == {"home", "index"}

    def test_validate_url_uniqueness_allows_different_languages(self) -> None:
        """Test URL uniqueness allows same path in different languages."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en", "de"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/", "de": "/"},  # Same path in both languages is OK
                        canonical="https://example.com/",
                        hreflang=[
                            {"lang": "en", "url": "https://example.com/"},
                            {"lang": "de", "url": "https://example.com/de/"},
                        ],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home", "de": "Startseite"},
                        meta=[
                            {"name": "description", "content": "Home", "lang": "en"},
                            {"name": "description", "content": "Startseite", "lang": "de"},
                        ],
                        canonical="https://example.com/",
                        hreflang=[
                            {"lang": "en", "url": "https://example.com/"},
                            {"lang": "de", "url": "https://example.com/de/"},
                        ],
                        og={"en": {}, "de": {}},
                        twitter={"en": {}, "de": {}},
                        jsonld={},
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": [], "de": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_url_uniqueness()

        assert len(issues) == 0  # No issues - different language namespaces

    def test_validate_internal_references_detects_broken_links(self) -> None:
        """Test internal reference validation detects broken links."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home"},
                        meta=[{"name": "description", "content": "Home", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={},
                    ),
                    sections=[
                        ResolvedSection(
                            type="hero",
                            data={
                                "title": "Welcome",
                                "cta": {
                                    "text": "Learn More",
                                    "href": "/about",  # Broken link - /about doesn't exist
                                },
                            },
                            jsonld=None,
                        )
                    ],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_internal_references()

        assert len(issues) == 1
        assert issues[0].severity == "ERROR"
        assert issues[0].category == "reference"
        assert "Broken internal link" in issues[0].message
        assert issues[0].details["link"] == "/about"

    def test_validate_internal_references_passes_valid_links(self) -> None:
        """Test internal reference validation passes valid links."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home"},
                        meta=[{"name": "description", "content": "Home", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={},
                    ),
                    sections=[
                        ResolvedSection(
                            type="hero",
                            data={
                                "title": "Welcome",
                                "cta": {
                                    "text": "Learn More",
                                    "href": "/about",  # Valid link
                                },
                            },
                            jsonld=None,
                        )
                    ],
                    breadcrumbs=[],
                ),
                ResolvedPage(
                    id="about",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/about"},  # Target page exists
                        canonical="https://example.com/about",
                        hreflang=[{"lang": "en", "url": "https://example.com/about"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "About"},
                        meta=[{"name": "description", "content": "About", "lang": "en"}],
                        canonical="https://example.com/about",
                        hreflang=[{"lang": "en", "url": "https://example.com/about"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={},
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_internal_references()

        assert len(issues) == 0  # No issues - link is valid

    def test_validate_translations_detects_missing_urls(self) -> None:
        """Test translation validation detects missing URLs for languages."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en", "de"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},  # Missing German URL!
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home"},
                        meta=[{"name": "description", "content": "Home", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={},
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": [], "de": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_translations()

        # Should find missing German URL and hreflang
        url_issues = [i for i in issues if "Missing URL" in i.message]
        hreflang_issues = [i for i in issues if "hreflang" in i.message]

        assert len(url_issues) == 1
        assert url_issues[0].severity == "ERROR"
        assert url_issues[0].details["language"] == "de"

        assert len(hreflang_issues) == 1
        assert hreflang_issues[0].severity == "WARNING"

    def test_validate_schema_org_detects_missing_context(self) -> None:
        """Test Schema.org validation detects missing @context."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home"},
                        meta=[{"name": "description", "content": "Home", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={"@type": "WebPage"},  # Missing @context!
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_schema_org()

        context_issues = [i for i in issues if "@context" in i.message]
        assert len(context_issues) == 1
        assert context_issues[0].severity == "ERROR"

    def test_validate_schema_org_detects_missing_type(self) -> None:
        """Test Schema.org validation detects missing @type."""
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version="1.0.0",
                source_config="/test",
                languages=["en"],
                default_language="en",
            ),
            site={"base_url": "https://example.com"},
            pages=[
                ResolvedPage(
                    id="home",
                    type="regular",
                    url=ResolvedURL(
                        path={"en": "/"},
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                    ),
                    head=ResolvedHead(
                        title={"en": "Home"},
                        meta=[{"name": "description", "content": "Home", "lang": "en"}],
                        canonical="https://example.com/",
                        hreflang=[{"lang": "en", "url": "https://example.com/"}],
                        og={"en": {}},
                        twitter={"en": {}},
                        jsonld={"@context": "https://schema.org"},  # Missing @type!
                    ),
                    sections=[],
                    breadcrumbs=[],
                ),
            ],
            assets=AssetManifest(images=[], fonts=[]),
            sitemaps={"en": []},
            navigation={},
        )

        validator = ModelValidator(model)
        issues = validator._validate_schema_org()

        type_issues = [i for i in issues if "@type" in i.message]
        assert len(type_issues) == 1
        assert type_issues[0].severity == "ERROR"

    def test_extract_internal_links_from_nested_data(self, minimal_model: WebsiteModel) -> None:
        """Test _extract_internal_links() finds links in nested structures."""
        validator = ModelValidator(minimal_model)

        data = {
            "title": "Welcome",
            "cta": {"text": "Click here", "href": "/about"},
            "items": [
                {"name": "Item 1", "link": "/item-1"},
                {"name": "Item 2", "url": "/item-2"},
            ],
            "nested": {"deep": {"link": "/deep-link"}},
        }

        links = validator._extract_internal_links(data)

        assert set(links) == {"/about", "/item-1", "/item-2", "/deep-link"}

    def test_extract_internal_links_ignores_external_links(
        self, minimal_model: WebsiteModel
    ) -> None:
        """Test _extract_internal_links() ignores external URLs."""
        validator = ModelValidator(minimal_model)

        data = {
            "href": "/about",  # Internal link (starts with /)
            "link": "https://example.com/about",  # External link
            "url": "mailto:test@example.com",  # mailto link
            "other": "about",  # Not a link field
        }

        links = validator._extract_internal_links(data)

        assert links == ["/about"]  # Only internal link (href starting with /)

    def test_extract_asset_references(self, minimal_model: WebsiteModel) -> None:
        """Test _extract_asset_references() finds asset URLs."""
        validator = ModelValidator(minimal_model)

        data = {
            "hero": {
                "image": "/assets/images/hero.jpg",
                "background": "/assets/images/bg.png",
            },
            "items": [
                {"icon": "/assets/icons/check.svg"},
                {"logo": "/assets/logos/brand.svg"},
            ],
        }

        assets = validator._extract_asset_references(data)

        assert set(assets) == {
            "/assets/images/hero.jpg",
            "/assets/images/bg.png",
            "/assets/icons/check.svg",
            "/assets/logos/brand.svg",
        }

    def test_get_required_fields(self, minimal_model: WebsiteModel) -> None:
        """Test _get_required_fields() returns correct fields for Schema.org types."""
        validator = ModelValidator(minimal_model)

        blog_fields = validator._get_required_fields("BlogPosting")
        webpage_fields = validator._get_required_fields("WebPage")
        unknown_fields = validator._get_required_fields("UnknownType")

        assert "headline" in blog_fields
        assert "author" in blog_fields
        assert "name" in webpage_fields
        assert unknown_fields == []
