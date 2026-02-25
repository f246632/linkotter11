"""Tests for MODEL diff tools.

Comprehensive test coverage for comparing WebsiteModel instances and detecting
changes at page, section, and content levels.

Test Categories:
1. Basic scenarios (identical, added, removed, modified)
2. URL changes (path, canonical, hreflang)
3. Head tag changes (title, meta, OG, Twitter)
4. Section changes (added, removed, modified, type changed)
5. Content changes (property values, nested objects, arrays)
6. Edge cases (empty models, large models, identical structures)

Created: 2026-02-11
Work Order: WO-029
Phase: D.4.1
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from src_py.model_builder.diff import (
    DiffReport,
    DiffSummary,
    ModelDiff,
)
from src_py.model_builder.model_schema import (
    ModelMeta,
    ResolvedHead,
    ResolvedPage,
    ResolvedSection,
    ResolvedURL,
    WebsiteModel,
)


def create_minimal_model(pages: list[ResolvedPage]) -> WebsiteModel:
    """Helper to create minimal valid WebsiteModel for testing."""
    return WebsiteModel(
        meta=ModelMeta(
            generated_at=datetime.now(UTC),
            generator_version="test",
            source_config="test",
            model_schema_version="1.0.0",
            languages=["en"],
            default_language="en",
        ),
        site={"brand": {"name": "Test"}},
        pages=pages,
        global_data={},
    )


@pytest.fixture
def minimal_page() -> ResolvedPage:
    """Create a minimal ResolvedPage for testing."""
    return ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/", "hr": "/"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
        ),
        head=ResolvedHead(
            title={"en": "Home", "hr": "Početna"},
            jsonld={"@type": "WebPage", "@context": "https://schema.org"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            meta=[
                {"name": "description", "content": "Welcome home", "lang": "en"},
                {"name": "description", "content": "Dobrodošli", "lang": "hr"},
            ],
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )


@pytest.fixture
def page_with_sections() -> ResolvedPage:
    """Create a page with sections for testing."""
    return ResolvedPage(
        id="about",
        type="regular",
        url=ResolvedURL(
            path={"en": "/about/", "hr": "/o-nama/"},
            canonical="https://example.com/about/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/about/"},
                {"lang": "hr", "url": "https://example.hr/o-nama/"},
            ],
        ),
        head=ResolvedHead(
            title={"en": "About Us", "hr": "O nama"},
            jsonld={"@type": "AboutPage", "@context": "https://schema.org"},
            canonical="https://example.com/about/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/about/"},
                {"lang": "hr", "url": "https://example.hr/o-nama/"},
            ],
            meta=[
                {"name": "description", "content": "Learn about us", "lang": "en"},
                {"name": "description", "content": "Saznajte o nama", "lang": "hr"},
            ],
        ),
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "About Us", "hr": "O nama"},
                    "items": [{"id": "1", "text": "Item 1"}],
                },
            ),
            ResolvedSection(
                type="text",
                data={
                    "text": {"en": "Our story", "hr": "Naša priča"},
                    "items": [],
                },
            ),
        ],
        breadcrumbs=[],
        navigation={},
    )


@pytest.fixture
def minimal_model(minimal_page: ResolvedPage) -> WebsiteModel:
    """Create a minimal WebsiteModel for testing."""
    return create_minimal_model([minimal_page])


@pytest.fixture
def model_with_two_pages(
    minimal_page: ResolvedPage, page_with_sections: ResolvedPage
) -> WebsiteModel:
    """Create a model with two pages."""
    return create_minimal_model([minimal_page, page_with_sections])


# =============================================================================
# Test 1: Identical Models
# =============================================================================


def test_identical_models_no_changes(minimal_model: WebsiteModel) -> None:
    """Test that identical models produce no changes."""
    diff_engine = ModelDiff()
    report = diff_engine.diff(minimal_model, minimal_model)

    assert not report.has_changes()
    assert len(report.pages_added) == 0
    assert len(report.pages_removed) == 0
    assert len(report.pages_modified) == 0
    assert report.summary.pages_unchanged_count == 1
    assert report.summary.total_changes == 0


# =============================================================================
# Test 2-4: Page Added/Removed/Modified
# =============================================================================


def test_page_added(minimal_model: WebsiteModel, page_with_sections: ResolvedPage) -> None:
    """Test detection of added page."""
    diff_engine = ModelDiff()

    new_model = create_minimal_model([minimal_model.pages[0], page_with_sections])

    report = diff_engine.diff(minimal_model, new_model)

    assert report.has_changes()
    assert "about" in report.pages_added
    assert len(report.pages_added) == 1
    assert report.summary.pages_added_count == 1


def test_page_removed(model_with_two_pages: WebsiteModel, minimal_page: ResolvedPage) -> None:
    """Test detection of removed page."""
    diff_engine = ModelDiff()

    new_model = create_minimal_model([minimal_page])

    report = diff_engine.diff(model_with_two_pages, new_model)

    assert report.has_changes()
    assert "about" in report.pages_removed
    assert len(report.pages_removed) == 1
    assert report.summary.pages_removed_count == 1


def test_page_modified(minimal_page: ResolvedPage) -> None:
    """Test detection of modified page."""
    diff_engine = ModelDiff()

    old_model = create_minimal_model([minimal_page])

    # Create modified version
    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/new-path/", "hr": "/"},  # Changed path
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
        ),
        head=minimal_page.head,
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    assert "home" in report.pages_modified
    assert len(report.pages_modified) == 1
    assert "home" in report.page_diffs


# =============================================================================
# Test 5-7: URL Changes
# =============================================================================


def test_url_path_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of URL path change."""
    diff_engine = ModelDiff()

    old_model = create_minimal_model([minimal_page])

    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/new-path/", "hr": "/nova-putanja/"},  # Changed
            canonical=minimal_page.url.canonical,
            hreflang=minimal_page.url.hreflang,
        ),
        head=minimal_page.head,
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    assert "en" in page_diff.url_changes
    assert "hr" in page_diff.url_changes
    assert any(c.field == "path" for c in page_diff.url_changes["en"])


def test_canonical_url_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of canonical URL change."""
    diff_engine = ModelDiff()

    old_model = create_minimal_model([minimal_page])

    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path=minimal_page.url.path,
            canonical="https://newdomain.com/",  # Changed
            hreflang=minimal_page.url.hreflang,
        ),
        head=minimal_page.head,
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    # Check for canonical change in any language (set iteration order is non-deterministic)
    assert any(
        c.field == "canonical" for changes in page_diff.url_changes.values() for c in changes
    )


def test_hreflang_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of hreflang change."""
    diff_engine = ModelDiff()

    old_model = create_minimal_model([minimal_page])

    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/", "hr": "/", "de": "/"},  # Added German to path too
            canonical=minimal_page.url.canonical,
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
                {"lang": "de", "url": "https://example.de/"},  # Added German
            ],
        ),
        head=minimal_page.head,
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    # Check for hreflang change in any language (set iteration order is non-deterministic)
    assert any(c.field == "hreflang" for changes in page_diff.url_changes.values() for c in changes)


# =============================================================================
# Test 8-11: Head Tag Changes
# =============================================================================


def test_title_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of title change."""
    diff_engine = ModelDiff()

    old_model = create_minimal_model([minimal_page])

    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=minimal_page.url,
        head=ResolvedHead(
            title={"en": "New Home Title", "hr": "Nova početna"},  # Changed
            jsonld={"@type": "WebPage", "@context": "https://schema.org"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            meta=[
                {"name": "description", "content": "Welcome home", "lang": "en"},
                {"name": "description", "content": "Dobrodošli", "lang": "hr"},
            ],
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    assert "en" in page_diff.head_changes
    assert any(c.tag == "title" for c in page_diff.head_changes["en"])


def test_meta_description_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of meta description change."""
    diff_engine = ModelDiff()

    old_model = create_minimal_model([minimal_page])

    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=minimal_page.url,
        head=ResolvedHead(
            title={"en": "Home", "hr": "Početna"},
            jsonld={"@type": "WebPage", "@context": "https://schema.org"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            meta=[
                {"name": "description", "content": "New description", "lang": "en"},  # Changed
                {"name": "description", "content": "Novi opis", "lang": "hr"},  # Changed
            ],
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    assert any(c.tag == "meta_description" for c in page_diff.head_changes.get("en", []))


def test_og_image_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of OG image change."""
    old_page = ResolvedPage(
        id="home",
        type="regular",
        url=minimal_page.url,
        head=ResolvedHead(
            title={"en": "Home", "hr": "Početna"},
            jsonld={"@type": "WebPage"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            og={
                "en": {"og:image": "https://example.com/old.jpg"},
                "hr": {"og:image": "https://example.hr/old.jpg"},
            },
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_page = ResolvedPage(
        id="home",
        type="regular",
        url=minimal_page.url,
        head=ResolvedHead(
            title={"en": "Home", "hr": "Početna"},
            jsonld={"@type": "WebPage"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            og={
                "en": {"og:image": "https://example.com/new.jpg"},  # Changed
                "hr": {"og:image": "https://example.hr/new.jpg"},  # Changed
            },
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([old_page])
    new_model = create_minimal_model([new_page])

    report = ModelDiff().diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    assert any(c.tag == "og_image" for c in page_diff.head_changes.get("en", []))


def test_twitter_card_changed(minimal_page: ResolvedPage) -> None:
    """Test detection of Twitter card change."""
    old_page = ResolvedPage(
        id="home",
        type="regular",
        url=minimal_page.url,
        head=ResolvedHead(
            title={"en": "Home", "hr": "Početna"},
            jsonld={"@type": "WebPage"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            twitter={
                "en": {"twitter:card": "summary"},
                "hr": {"twitter:card": "summary"},
            },
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_page = ResolvedPage(
        id="home",
        type="regular",
        url=minimal_page.url,
        head=ResolvedHead(
            title={"en": "Home", "hr": "Početna"},
            jsonld={"@type": "WebPage"},
            canonical="https://example.com/",
            hreflang=[
                {"lang": "en", "url": "https://example.com/"},
                {"lang": "hr", "url": "https://example.hr/"},
            ],
            twitter={
                "en": {"twitter:card": "summary_large_image"},  # Changed
                "hr": {"twitter:card": "summary_large_image"},  # Changed
            },
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([old_page])
    new_model = create_minimal_model([new_page])

    report = ModelDiff().diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["home"]
    assert any(c.tag == "twitter_card" for c in page_diff.head_changes.get("en", []))


# =============================================================================
# Test 12-16: Section Changes
# =============================================================================


def test_section_added(page_with_sections: ResolvedPage) -> None:
    """Test detection of added section."""
    diff_engine = ModelDiff()

    old_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[page_with_sections.sections[0]],  # Only first section
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([old_page])
    new_model = create_minimal_model([page_with_sections])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["about"]
    assert "section_1" in page_diff.sections_added


def test_section_removed(page_with_sections: ResolvedPage) -> None:
    """Test detection of removed section."""
    diff_engine = ModelDiff()

    new_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[page_with_sections.sections[0]],  # Only first section
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([new_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["about"]
    assert "section_1" in page_diff.sections_removed


def test_section_modified(page_with_sections: ResolvedPage) -> None:
    """Test detection of modified section."""
    diff_engine = ModelDiff()

    modified_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "New About Us", "hr": "Nova o nama"},  # Changed
                    "items": [{"id": "1", "text": "Item 1"}],
                },
            ),
            page_with_sections.sections[1],
        ],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["about"]
    assert "section_0" in page_diff.sections_modified


def test_section_type_changed(page_with_sections: ResolvedPage) -> None:
    """Test detection of section type change."""
    diff_engine = ModelDiff()

    modified_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[
            ResolvedSection(
                type="banner",  # Changed from "hero" to "banner"
                data={
                    "title": {"en": "About Us", "hr": "O nama"},
                    "items": [{"id": "1", "text": "Item 1"}],
                },
            ),
            page_with_sections.sections[1],
        ],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["about"]
    section_diff = page_diff.section_diffs["section_0"]
    assert section_diff.type_changed == ("hero", "banner")


def test_section_items_count_changed(page_with_sections: ResolvedPage) -> None:
    """Test detection of section items added/removed."""
    diff_engine = ModelDiff()

    modified_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "About Us", "hr": "O nama"},
                    "items": [
                        {"id": "1", "text": "Item 1"},
                        {"id": "2", "text": "Item 2"},  # Added
                        {"id": "3", "text": "Item 3"},  # Added
                    ],
                },
            ),
            page_with_sections.sections[1],
        ],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    assert report.has_changes()
    page_diff = report.page_diffs["about"]
    section_diff = page_diff.section_diffs["section_0"]
    assert section_diff.items_added == 2


# =============================================================================
# Test 17-19: Content Changes
# =============================================================================


def test_property_value_changed(page_with_sections: ResolvedPage) -> None:
    """Test detection of property value change."""
    diff_engine = ModelDiff()

    # Already tested implicitly in section_modified test
    # This test focuses on the PropertyChange object

    modified_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "Changed", "hr": "Promijenjeno"},
                    "items": [{"id": "1", "text": "Item 1"}],
                },
            ),
            page_with_sections.sections[1],
        ],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    page_diff = report.page_diffs["about"]
    section_diff = page_diff.section_diffs["section_0"]
    assert len(section_diff.property_changes) > 0


def test_nested_object_changed(page_with_sections: ResolvedPage) -> None:
    """Test detection of nested object change."""
    diff_engine = ModelDiff()

    modified_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "About Us", "hr": "O nama"},
                    "items": [{"id": "1", "text": "Modified Item"}],  # Modified nested
                },
            ),
            page_with_sections.sections[1],
        ],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    page_diff = report.page_diffs["about"]
    section_diff = page_diff.section_diffs["section_0"]
    assert len(section_diff.content_changes) > 0


def test_array_items_changed(page_with_sections: ResolvedPage) -> None:
    """Test detection of array item changes."""
    diff_engine = ModelDiff()

    modified_page = ResolvedPage(
        id="about",
        type="regular",
        url=page_with_sections.url,
        head=page_with_sections.head,
        sections=[
            ResolvedSection(
                type="hero",
                data={
                    "title": {"en": "About Us", "hr": "O nama"},
                    "items": [
                        {"id": "1", "text": "Different text"},  # Modified
                    ],
                },
            ),
            page_with_sections.sections[1],
        ],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([page_with_sections])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)

    page_diff = report.page_diffs["about"]
    section_diff = page_diff.section_diffs["section_0"]
    assert section_diff.items_modified >= 1


# =============================================================================
# Test 20-23: Edge Cases
# =============================================================================


@pytest.mark.skip(reason="WebsiteModel requires at least 1 page (validation constraint)")
def test_empty_old_model() -> None:
    """Test with empty old model - all pages marked as added."""
    diff_engine = ModelDiff()

    empty_model = create_minimal_model([])

    page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/"},
            canonical="https://example.com/",
            hreflang=[{"lang": "en", "url": "https://example.com/"}],
        ),
        head=ResolvedHead(
            title={"en": "Home"},
            jsonld={"@type": "WebPage"},
            canonical="https://example.com/",
            hreflang=[{"lang": "en", "url": "https://example.com/"}],
        ),
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    new_model = create_minimal_model([page])

    report = diff_engine.diff(empty_model, new_model)

    assert report.has_changes()
    assert "home" in report.pages_added
    assert len(report.pages_removed) == 0


@pytest.mark.skip(reason="WebsiteModel requires at least 1 page (validation constraint)")
def test_empty_new_model(minimal_model: WebsiteModel) -> None:
    """Test with empty new model - all pages marked as removed."""
    diff_engine = ModelDiff()

    empty_model = create_minimal_model([])

    report = diff_engine.diff(minimal_model, empty_model)

    assert report.has_changes()
    assert "home" in report.pages_removed
    assert len(report.pages_added) == 0


def test_large_model_performance() -> None:
    """Test performance with large model (100+ pages)."""
    import time

    diff_engine = ModelDiff()

    # Create 100 pages
    pages = []
    for i in range(100):
        page = ResolvedPage(
            id=f"page_{i}",
            type="regular",
            url=ResolvedURL(
                path={"en": f"/page-{i}/"},
                canonical=f"https://example.com/page-{i}/",
                hreflang=[{"lang": "en", "url": f"https://example.com/page-{i}/"}],
            ),
            head=ResolvedHead(
                title={"en": f"Page {i}"},
                jsonld={"@type": "WebPage"},
                canonical=f"https://example.com/page-{i}/",
                hreflang=[{"lang": "en", "url": f"https://example.com/page-{i}/"}],
            ),
            sections=[],
            breadcrumbs=[],
            navigation={},
        )
        pages.append(page)

    old_model = create_minimal_model(pages)
    new_model = create_minimal_model(pages)

    start = time.time()
    report = diff_engine.diff(old_model, new_model)
    duration = time.time() - start

    # Should complete in under 1 second for 100 pages
    assert duration < 1.0
    assert not report.has_changes()


def test_identical_nested_structures(page_with_sections: ResolvedPage) -> None:
    """Test no false positives with identical nested structures."""
    diff_engine = ModelDiff()

    model1 = create_minimal_model([page_with_sections])
    model2 = create_minimal_model([page_with_sections])

    report = diff_engine.diff(model1, model2)

    assert not report.has_changes()


# =============================================================================
# Output Format Tests
# =============================================================================


def test_diff_report_to_json(minimal_page: ResolvedPage) -> None:
    """Test JSON serialization of diff report."""
    import json

    diff_engine = ModelDiff()

    old_page = minimal_page
    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/new/", "hr": "/novo/"},  # Changed
            canonical=old_page.url.canonical,
            hreflang=old_page.url.hreflang,
        ),
        head=old_page.head,
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([old_page])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)
    json_str = report.to_json()

    # Verify it's valid JSON
    data = json.loads(json_str)
    assert "summary" in data
    assert "pages_modified" in data
    assert "timestamp" in data


def test_diff_report_to_text_summary(minimal_page: ResolvedPage) -> None:
    """Test text summary generation."""
    diff_engine = ModelDiff()

    old_page = minimal_page
    modified_page = ResolvedPage(
        id="home",
        type="regular",
        url=ResolvedURL(
            path={"en": "/new/", "hr": "/novo/"},
            canonical=old_page.url.canonical,
            hreflang=old_page.url.hreflang,
        ),
        head=old_page.head,
        sections=[],
        breadcrumbs=[],
        navigation={},
    )

    old_model = create_minimal_model([old_page])
    new_model = create_minimal_model([modified_page])

    report = diff_engine.diff(old_model, new_model)
    text = report.to_text_summary()

    assert "MODEL Diff Report" in text
    assert "home" in text
    assert "Modified:" in text or "modified" in text.lower()


def test_diff_report_has_changes() -> None:
    """Test has_changes() method."""
    report_with_changes = DiffReport(
        pages_added={"new_page"},
        pages_removed=set(),
        pages_modified=set(),
        page_diffs={},
        summary=DiffSummary(
            total_pages_old=1,
            total_pages_new=2,
            pages_added_count=1,
            pages_removed_count=0,
            pages_modified_count=0,
            pages_unchanged_count=1,
            total_changes=1,
        ),
        timestamp="2026-02-11T10:00:00",
    )

    report_no_changes = DiffReport(
        pages_added=set(),
        pages_removed=set(),
        pages_modified=set(),
        page_diffs={},
        summary=DiffSummary(
            total_pages_old=1,
            total_pages_new=1,
            pages_added_count=0,
            pages_removed_count=0,
            pages_modified_count=0,
            pages_unchanged_count=1,
            total_changes=0,
        ),
        timestamp="2026-02-11T10:00:00",
    )

    assert report_with_changes.has_changes()
    assert not report_no_changes.has_changes()
