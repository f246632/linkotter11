"""Unit tests for navigation resolution system.

Tests the navigation resolution implementation in ResolutionEngine,
verifying multilingual extraction, route matching, and fallback logic.

Work Order: WO-028
Related: ADR-012, Phase D.2.3
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src_py.config_models.navigation import (
    NavDropdownItem,
    NavigationConfig,
    NavigationOverride,
    NavItem,
    NavMegaMenu,
    NavMegaMenuButton,
    NavMegaMenuGroup,
    NavMegaMenuItem,
)
from src_py.config_models.page import PageConfigFileStructure
from src_py.config_models.site.config import SiteConfigModel
from src_py.model_builder.resolver import ResolutionEngine

# =============================================================================
# FIXTURES
# =============================================================================


@pytest.fixture
def minimal_site_config() -> SiteConfigModel:
    """Minimal site config for testing."""
    return SiteConfigModel(
        project_name="test-project",
        site_domain="https://example.com",
        site_name="Test Site",
        author="Test Author",
        languages=[
            {"code": "en", "name": "English", "og_locale": "en_US"},
            {"code": "hr", "name": "Hrvatski", "og_locale": "hr_HR"},
        ],
        global_nav_links={
            "en": {"home": "home", "about": "about"},
            "hr": {"home": "pocetna", "about": "o-nama"},
        },
        astro_config_defaults={"base_path": "/", "output_mode": "static"},
    )


@pytest.fixture
def navigation_config_basic() -> NavigationConfig:
    """Basic navigation config with multilingual labels."""
    return NavigationConfig(
        main=[
            NavItem(
                label={"en": "Home", "hr": "Početna"},
                href="/",
                mega_menu_enabled=False,
            ),
            NavItem(
                label={"en": "About", "hr": "O nama"},
                href="/about/",
                mega_menu_enabled=False,
            ),
        ]
    )


@pytest.fixture
def navigation_config_with_mega_menu() -> NavigationConfig:
    """Navigation config with mega menu."""
    return NavigationConfig(
        main=[
            NavItem(
                label={"en": "Services", "hr": "Usluge"},
                href="/services/",
                mega_menu_enabled=True,
                keep_as_link=True,
                mega_menu=NavMegaMenu(
                    groups=[
                        NavMegaMenuGroup(
                            title={"en": "Our Services", "hr": "Naše usluge"},
                            items=[
                                NavMegaMenuItem(
                                    label={"en": "SEO", "hr": "SEO"},
                                    href="/seo/",
                                    description={
                                        "en": "Search optimization",
                                        "hr": "Optimizacija pretraživanja",
                                    },
                                ),
                                NavMegaMenuItem(
                                    label={"en": "Web Design", "hr": "Web dizajn"},
                                    href="/design/",
                                ),
                            ],
                            button=NavMegaMenuButton(
                                text={"en": "View All", "hr": "Pogledaj sve"},
                                href="/services/",
                                type="primary",
                            ),
                        )
                    ],
                    layout="columns",
                ),
            )
        ],
        cta_button=NavMegaMenuButton(
            text={"en": "Contact Us", "hr": "Kontaktirajte nas"},
            href="/contact/",
            type="primary",
        ),
    )


@pytest.fixture
def navigation_config_with_nested_dropdown() -> NavigationConfig:
    """Navigation config with nested dropdown (2 levels)."""
    return NavigationConfig(
        main=[
            NavItem(
                label={"en": "Products", "hr": "Proizvodi"},
                href="/products/",
                mega_menu_enabled=True,
                keep_as_link=False,
                mega_menu=NavMegaMenu(
                    groups=[
                        NavMegaMenuGroup(
                            title={"en": "Categories", "hr": "Kategorije"},
                            items=[
                                NavMegaMenuItem(
                                    label={"en": "Software", "hr": "Softver"},
                                    href="/software/",
                                    dropdown=[
                                        NavDropdownItem(
                                            label={"en": "SaaS", "hr": "SaaS"},
                                            href="/software/saas/",
                                            description={
                                                "en": "Cloud software",
                                                "hr": "Cloud softver",
                                            },
                                        ),
                                        NavDropdownItem(
                                            label={"en": "Desktop", "hr": "Desktop"},
                                            href="/software/desktop/",
                                        ),
                                    ],
                                )
                            ],
                        )
                    ],
                    layout="grid",
                ),
            )
        ]
    )


@pytest.fixture
def page_with_navigation(navigation_config_basic: NavigationConfig) -> PageConfigFileStructure:
    """Page with direct navigation field."""
    return PageConfigFileStructure(
        page_id="home",
        slug={"en": "", "hr": ""},
        page_type="home",
        page_title={"en": "Home", "hr": "Početna"},
        meta_description={"en": "Welcome", "hr": "Dobrodošli"},
        navigation=navigation_config_basic,
    )


@pytest.fixture
def page_with_navigation_override(
    navigation_config_basic: NavigationConfig,
) -> PageConfigFileStructure:
    """Page with navigation override."""
    override_nav = NavigationConfig(
        main=[
            NavItem(
                label={"en": "Blog", "hr": "Blog"},
                href="/blog/",
                mega_menu_enabled=False,
            )
        ]
    )
    return PageConfigFileStructure(
        page_id="blog_post",
        slug={"en": "my-post", "hr": "moj-post"},
        page_type="blog-post",
        page_title={"en": "My Post", "hr": "Moj post"},
        meta_description={"en": "Post", "hr": "Post"},
        navigation_override=NavigationOverride(
            route_pattern="/blog/*",
            navigation=override_nav,
        ),
    )


@pytest.fixture
def page_without_navigation() -> PageConfigFileStructure:
    """Page without navigation (tests fallback)."""
    return PageConfigFileStructure(
        page_id="about",
        slug={"en": "about", "hr": "o-nama"},
        page_type="standard",
        page_title={"en": "About", "hr": "O nama"},
        meta_description={"en": "About us", "hr": "O nama"},
    )


@pytest.fixture
def resolution_engine(
    minimal_site_config: SiteConfigModel,
    page_without_navigation: PageConfigFileStructure,
) -> ResolutionEngine:
    """Resolution engine instance for testing."""
    return ResolutionEngine(site_config=minimal_site_config, pages=[page_without_navigation])


# =============================================================================
# TESTS: ROUTE PATTERN MATCHING
# =============================================================================


def test_route_matches_pattern_exact(resolution_engine: ResolutionEngine) -> None:
    """Test exact route pattern matching."""
    assert resolution_engine._route_matches_pattern("/blog/", "/blog/")
    assert not resolution_engine._route_matches_pattern("/blog/post/", "/blog/")


def test_route_matches_pattern_wildcard(resolution_engine: ResolutionEngine) -> None:
    """Test wildcard route pattern matching."""
    assert resolution_engine._route_matches_pattern("/blog/post-1/", "/blog/*")
    assert resolution_engine._route_matches_pattern("/blog/category/seo/", "/blog/*")
    assert not resolution_engine._route_matches_pattern("/services/", "/blog/*")


def test_route_matches_pattern_double_wildcard(resolution_engine: ResolutionEngine) -> None:
    """Test double wildcard pattern matching."""
    assert resolution_engine._route_matches_pattern("/blog/post/", "/blog/**")
    assert resolution_engine._route_matches_pattern("/blog/category/seo/post/", "/blog/**")


def test_route_matches_pattern_root(resolution_engine: ResolutionEngine) -> None:
    """Test root pattern matching."""
    assert resolution_engine._route_matches_pattern("/", "/")
    assert not resolution_engine._route_matches_pattern("/about/", "/")


# =============================================================================
# TESTS: MULTILINGUAL LABEL EXTRACTION
# =============================================================================


def test_extract_nav_for_language_basic(
    resolution_engine: ResolutionEngine,
    navigation_config_basic: NavigationConfig,
) -> None:
    """Test extracting single language from multilingual navigation."""
    nav_dict = navigation_config_basic.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    assert "main" in extracted
    assert len(extracted["main"]) == 2
    assert extracted["main"][0]["label"] == "Home"
    assert extracted["main"][1]["label"] == "About"


def test_extract_nav_for_language_croatian(
    resolution_engine: ResolutionEngine,
    navigation_config_basic: NavigationConfig,
) -> None:
    """Test extracting Croatian labels."""
    nav_dict = navigation_config_basic.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "hr")

    assert extracted["main"][0]["label"] == "Početna"
    assert extracted["main"][1]["label"] == "O nama"


def test_extract_nav_items_preserves_structure(
    resolution_engine: ResolutionEngine,
    navigation_config_basic: NavigationConfig,
) -> None:
    """Test that extraction preserves navigation item structure."""
    nav_dict = navigation_config_basic.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    item = extracted["main"][0]
    assert "label" in item
    assert "href" in item
    assert "mega_menu_enabled" in item
    assert item["href"] == "/"
    assert item["mega_menu_enabled"] is False


# =============================================================================
# TESTS: MEGA MENU EXTRACTION
# =============================================================================


def test_extract_mega_menu_for_language(
    resolution_engine: ResolutionEngine,
    navigation_config_with_mega_menu: NavigationConfig,
) -> None:
    """Test extracting mega menu with groups."""
    nav_dict = navigation_config_with_mega_menu.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    assert len(extracted["main"]) == 1
    nav_item = extracted["main"][0]
    assert nav_item["mega_menu_enabled"] is True
    assert "mega_menu" in nav_item

    mega_menu = nav_item["mega_menu"]
    assert "groups" in mega_menu
    assert len(mega_menu["groups"]) == 1

    group = mega_menu["groups"][0]
    assert group["title"] == "Our Services"
    assert len(group["items"]) == 2
    assert group["items"][0]["label"] == "SEO"
    assert group["items"][0]["description"] == "Search optimization"


def test_extract_mega_menu_croatian_labels(
    resolution_engine: ResolutionEngine,
    navigation_config_with_mega_menu: NavigationConfig,
) -> None:
    """Test extracting mega menu with Croatian labels."""
    nav_dict = navigation_config_with_mega_menu.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "hr")

    group = extracted["main"][0]["mega_menu"]["groups"][0]
    assert group["title"] == "Naše usluge"
    assert group["items"][0]["label"] == "SEO"
    assert group["items"][0]["description"] == "Optimizacija pretraživanja"


def test_extract_mega_menu_with_button(
    resolution_engine: ResolutionEngine,
    navigation_config_with_mega_menu: NavigationConfig,
) -> None:
    """Test extracting mega menu group CTA button."""
    nav_dict = navigation_config_with_mega_menu.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    group = extracted["main"][0]["mega_menu"]["groups"][0]
    assert "button" in group
    assert group["button"]["text"] == "View All"
    assert group["button"]["href"] == "/services/"
    assert group["button"]["type"] == "primary"


def test_extract_global_cta_button(
    resolution_engine: ResolutionEngine,
    navigation_config_with_mega_menu: NavigationConfig,
) -> None:
    """Test extracting global CTA button."""
    nav_dict = navigation_config_with_mega_menu.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    assert "cta_button" in extracted
    assert extracted["cta_button"]["text"] == "Contact Us"
    assert extracted["cta_button"]["href"] == "/contact/"


# =============================================================================
# TESTS: NESTED DROPDOWNS
# =============================================================================


def test_extract_nested_dropdown(
    resolution_engine: ResolutionEngine,
    navigation_config_with_nested_dropdown: NavigationConfig,
) -> None:
    """Test extracting nested dropdown (2 levels deep)."""
    nav_dict = navigation_config_with_nested_dropdown.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    mega_item = extracted["main"][0]["mega_menu"]["groups"][0]["items"][0]
    assert "dropdown" in mega_item
    assert len(mega_item["dropdown"]) == 2

    dropdown_item = mega_item["dropdown"][0]
    assert dropdown_item["label"] == "SaaS"
    assert dropdown_item["href"] == "/software/saas/"
    assert dropdown_item["description"] == "Cloud software"


def test_extract_nested_dropdown_missing_description(
    resolution_engine: ResolutionEngine,
    navigation_config_with_nested_dropdown: NavigationConfig,
) -> None:
    """Test nested dropdown item without description."""
    nav_dict = navigation_config_with_nested_dropdown.model_dump()
    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    dropdown_item = extracted["main"][0]["mega_menu"]["groups"][0]["items"][0]["dropdown"][1]
    assert dropdown_item["label"] == "Desktop"
    assert dropdown_item["description"] is None


# =============================================================================
# TESTS: RESOLUTION ORDER (4-LEVEL FALLBACK)
# =============================================================================


def test_resolve_navigation_uses_override(
    minimal_site_config: SiteConfigModel,
    page_with_navigation_override: PageConfigFileStructure,
) -> None:
    """Test resolution uses navigation_override when route matches."""
    engine = ResolutionEngine(
        site_config=minimal_site_config, pages=[page_with_navigation_override]
    )

    # Mock _resolve_urls to return /blog/my-post/
    with patch.object(engine, "_resolve_urls") as mock_urls:
        mock_urls.return_value = MagicMock(path={"en": "/blog/my-post/", "hr": "/blog/moj-post/"})

        result = engine._resolve_navigation(page_with_navigation_override)

        assert "en" in result
        assert "hr" in result
        assert result["en"]["main"][0]["label"] == "Blog"


def test_resolve_navigation_uses_direct_field(
    minimal_site_config: SiteConfigModel,
    page_with_navigation: PageConfigFileStructure,
) -> None:
    """Test resolution uses direct navigation field when present."""
    engine = ResolutionEngine(site_config=minimal_site_config, pages=[page_with_navigation])

    with patch.object(engine, "_resolve_urls") as mock_urls:
        mock_urls.return_value = MagicMock(path={"en": "/", "hr": "/"})

        result = engine._resolve_navigation(page_with_navigation)

        assert result["en"]["main"][0]["label"] == "Home"
        assert result["hr"]["main"][0]["label"] == "Početna"


def test_resolve_navigation_falls_back_to_home(
    minimal_site_config: SiteConfigModel,
    page_without_navigation: PageConfigFileStructure,
    page_with_navigation: PageConfigFileStructure,
) -> None:
    """Test resolution falls back to home page navigation."""
    engine = ResolutionEngine(
        site_config=minimal_site_config,
        pages=[page_with_navigation, page_without_navigation],
    )

    with patch.object(engine, "_resolve_urls") as mock_urls:
        mock_urls.return_value = MagicMock(path={"en": "/about/", "hr": "/o-nama/"})

        result = engine._resolve_navigation(page_without_navigation)

        # Should use home page navigation
        assert result["en"]["main"][0]["label"] == "Home"


def test_resolve_navigation_falls_back_to_legacy(
    minimal_site_config: SiteConfigModel,
    page_without_navigation: PageConfigFileStructure,
) -> None:
    """Test resolution falls back to legacy global_nav_links."""
    engine = ResolutionEngine(site_config=minimal_site_config, pages=[page_without_navigation])

    with patch.object(engine, "_resolve_urls") as mock_urls:
        mock_urls.return_value = MagicMock(path={"en": "/about/", "hr": "/o-nama/"})

        result = engine._resolve_navigation(page_without_navigation)

        # Should use legacy navigation with warning
        assert "main" in result["en"]
        assert len(result["en"]["main"]) > 0


# =============================================================================
# TESTS: LEGACY NAVIGATION CONVERSION
# =============================================================================


def test_convert_legacy_nav_simple_strings(
    resolution_engine: ResolutionEngine,
) -> None:
    """Test converting legacy navigation with simple string values."""
    legacy_nav = {
        "en": {"home": "home", "about": "about"},
        "hr": {"home": "pocetna", "about": "o-nama"},
    }

    result = resolution_engine._convert_legacy_nav(legacy_nav, "en")

    assert "main" in result
    assert len(result["main"]) == 2
    assert all("label" in item for item in result["main"])
    assert all("href" in item for item in result["main"])


def test_convert_legacy_nav_complex_config(
    resolution_engine: ResolutionEngine,
) -> None:
    """Test converting legacy navigation with complex NavLinkItemConfig."""
    legacy_nav = {
        "en": {
            "home": {"label": "Home", "href": "/"},
            "about": {"label": "About Us", "href": "/about/"},
        },
        "hr": {
            "home": {"label": "Početna", "href": "/"},
            "about": {"label": "O nama", "href": "/o-nama/"},
        },
    }

    result = resolution_engine._convert_legacy_nav(legacy_nav, "en")

    assert result["main"][0]["label"] == "Home"
    assert result["main"][0]["href"] == "/"


def test_convert_legacy_nav_empty(
    resolution_engine: ResolutionEngine,
) -> None:
    """Test converting empty legacy navigation."""
    result = resolution_engine._convert_legacy_nav({}, "en")

    assert result["main"] == []
    assert result["footer"] == []
    assert result["cta_button"] is None


# =============================================================================
# TESTS: EDGE CASES
# =============================================================================


def test_extract_nav_missing_language_falls_back_to_english(
    resolution_engine: ResolutionEngine,
) -> None:
    """Test extraction falls back to English when language missing."""
    nav_dict = {
        "main": [
            {
                "label": {"en": "Home", "fr": "Accueil"},  # Missing hr
                "href": "/",
                "mega_menu_enabled": False,
            }
        ]
    }

    extracted = resolution_engine._extract_nav_for_language(nav_dict, "hr")

    # Should fall back to English
    assert extracted["main"][0]["label"] == "Home"


def test_extract_nav_empty_main(
    resolution_engine: ResolutionEngine,
) -> None:
    """Test extraction with empty main navigation."""
    nav_dict = {"main": []}

    extracted = resolution_engine._extract_nav_for_language(nav_dict, "en")

    assert extracted["main"] == []
    assert "footer" in extracted
    assert "cta_button" in extracted


def test_extract_button_for_language_none(
    resolution_engine: ResolutionEngine,
) -> None:
    """Test extracting None button."""
    result = resolution_engine._extract_button_for_lang(None, "en")

    assert result is None


def test_resolve_navigation_no_languages(
    minimal_site_config: SiteConfigModel,
    page_with_navigation: PageConfigFileStructure,
) -> None:
    """Test resolution when no languages defined."""
    # Create site config with empty languages (would fail validation in reality)
    site_config_no_langs = minimal_site_config.model_copy(update={"languages": []})
    engine = ResolutionEngine(site_config=site_config_no_langs, pages=[page_with_navigation])

    result = engine._resolve_navigation(page_with_navigation)

    # Should return empty dict (no languages to process)
    assert result == {}


def test_resolve_navigation_override_no_match(
    minimal_site_config: SiteConfigModel,
    page_with_navigation_override: PageConfigFileStructure,
) -> None:
    """Test navigation override when route doesn't match pattern."""
    engine = ResolutionEngine(
        site_config=minimal_site_config, pages=[page_with_navigation_override]
    )

    # Mock _resolve_urls to return URL that doesn't match /blog/*
    with patch.object(engine, "_resolve_urls") as mock_urls:
        mock_urls.return_value = MagicMock(path={"en": "/services/", "hr": "/usluge/"})

        result = engine._resolve_navigation(page_with_navigation_override)

        # Should NOT use override navigation, should fall back
        assert result["en"]["main"][0]["label"] != "Blog"


# =============================================================================
# TESTS: INTEGRATION
# =============================================================================


def test_full_navigation_resolution_pipeline(
    minimal_site_config: SiteConfigModel,
    page_with_navigation: PageConfigFileStructure,
) -> None:
    """Test complete navigation resolution pipeline."""
    engine = ResolutionEngine(site_config=minimal_site_config, pages=[page_with_navigation])

    with patch.object(engine, "_resolve_urls") as mock_urls:
        mock_urls.return_value = MagicMock(path={"en": "/", "hr": "/"})

        # Resolve navigation
        result = engine._resolve_navigation(page_with_navigation)

        # Verify structure for all languages
        assert "en" in result
        assert "hr" in result

        # Verify English navigation
        en_nav = result["en"]
        assert "main" in en_nav
        assert "footer" in en_nav
        assert "cta_button" in en_nav
        assert en_nav["main"][0]["label"] == "Home"

        # Verify Croatian navigation
        hr_nav = result["hr"]
        assert hr_nav["main"][0]["label"] == "Početna"

        # Verify all items have required fields
        for item in en_nav["main"]:
            assert "label" in item
            assert "href" in item
            assert "mega_menu_enabled" in item
