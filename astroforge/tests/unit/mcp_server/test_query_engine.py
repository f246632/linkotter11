"""
Tests for src_py.mcp_server.query_engine

Covers SiteIndex and QueryEngine with minimal WebsiteModel fixtures.
Minimum 20 tests; all public methods exercised including edge cases.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest

from src_py.mcp_server.query_engine import (
    QueryEngine,
    QueryEngineError,
    SiteIndex,
    _collect_all_pages,
    _extract_string_values,
    _section_to_summary,
)
from src_py.model_builder.model_schema import (
    AssetManifest,
    ModelMeta,
    ResolvedHead,
    ResolvedPage,
    ResolvedSection,
    ResolvedURL,
    WebsiteModel,
)

# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------


def _make_meta(langs: list[str] = None, default_lang: str = "en") -> ModelMeta:
    langs = langs or ["en"]
    return ModelMeta(
        generated_at=datetime(2026, 2, 18, 12, 0, 0, tzinfo=UTC),
        generator_version="2.0.0",
        source_config="config/test",
        languages=langs,
        default_language=default_lang,
    )


def _make_url(
    lang: str = "en", slug: str = "/", canonical: str = "https://example.com/"
) -> ResolvedURL:
    return ResolvedURL(
        path={lang: slug},
        canonical=canonical,
        hreflang=[{"lang": lang, "url": canonical}],
    )


def _make_head(
    title: dict[str, str] | None = None,
    jsonld: dict[str, Any] | None = None,
) -> ResolvedHead:
    return ResolvedHead(
        title=title or {"en": "Test Page"},
        jsonld=jsonld or {"@context": "https://schema.org", "@type": "WebPage", "name": "Test"},
        canonical="https://example.com/",
        hreflang=[{"lang": "en", "url": "https://example.com/"}],
    )


def _make_section(
    section_type: str = "hero",
    data: dict[str, Any] | None = None,
    schema_jsonld: dict[str, Any] | None = None,
) -> ResolvedSection:
    return ResolvedSection(
        type=section_type,
        data=data or {"title": {"en": "Hello World"}},
        schema_jsonld=schema_jsonld,
    )


def _make_page(
    page_id: str = "home",
    page_type: str = "regular",
    sections: list[ResolvedSection] | None = None,
    head: ResolvedHead | None = None,
    url: ResolvedURL | None = None,
    collection_items: list[ResolvedPage] | None = None,
) -> ResolvedPage:
    return ResolvedPage(
        id=page_id,
        type=page_type,  # type: ignore[arg-type]
        url=url or _make_url(),
        head=head or _make_head(),
        sections=sections or [],
        collection_items=collection_items,
    )


def _make_model(pages: list[ResolvedPage] | None = None) -> WebsiteModel:
    pages = pages or [_make_page()]
    return WebsiteModel(
        meta=_make_meta(),
        site={"name": "Test Site"},
        pages=pages,
        assets=AssetManifest(),
    )


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def minimal_model() -> WebsiteModel:
    """Single-page model with one hero section."""
    hero = _make_section(
        "hero",
        data={"title": {"en": "Welcome"}, "id": "main-hero"},
    )
    home = _make_page("home", sections=[hero])
    return _make_model([home])


@pytest.fixture()
def multi_page_model() -> WebsiteModel:
    """Three-page model: home, about, contact."""
    hero = _make_section("hero", data={"title": {"en": "Welcome to our site"}})
    faq_jsonld: dict[str, Any] = {"@context": "https://schema.org", "@type": "FAQPage"}
    faq = _make_section(
        "faq", data={"questions": [{"q": "What?", "a": "This."}]}, schema_jsonld=faq_jsonld
    )
    contact_hero = _make_section("hero", data={"title": {"en": "Contact us today"}})
    features = _make_section("features", data={"items": ["Speed", "Quality"]})

    home = _make_page(
        "home",
        head=_make_head(jsonld={"@context": "https://schema.org", "@type": "WebSite"}),
        sections=[hero, faq],
    )
    about = _make_page(
        "about",
        head=_make_head(title={"en": "About Us"}),
        sections=[features],
    )
    contact = _make_page(
        "contact",
        head=_make_head(title={"en": "Contact"}),
        sections=[contact_hero],
    )
    return _make_model([home, about, contact])


@pytest.fixture()
def funnel_model() -> WebsiteModel:
    """Model with salesFunnelId on two sections."""
    s1 = _make_section(
        "cta", data={"salesFunnelId": "main-cta", "id": "hero-cta", "text": {"en": "Sign up"}}
    )
    s2 = _make_section("banner", data={"salesFunnelId": "main-cta", "text": {"en": "Join now"}})
    s3 = _make_section("hero", data={"salesFunnelId": "secondary", "title": {"en": "Hi"}})
    home = _make_page("home", sections=[s1, s2, s3])
    return _make_model([home])


@pytest.fixture()
def collection_model() -> WebsiteModel:
    """Collection page with two items."""
    item1 = _make_page(
        "post-one",
        head=_make_head(
            title={"en": "Post One"},
            jsonld={"@context": "https://schema.org", "@type": "BlogPosting"},
        ),
        sections=[_make_section("article", data={"body": {"en": "Content of post one"}})],
    )
    item2 = _make_page(
        "post-two",
        head=_make_head(title={"en": "Post Two"}),
        sections=[],
    )
    blog = _make_page(
        "blog",
        page_type="collection",
        sections=[_make_section("hero", data={"title": {"en": "Our Blog"}})],
        collection_items=[item1, item2],
    )
    return _make_model([blog])


@pytest.fixture()
def empty_sections_model() -> WebsiteModel:
    """Model with a page that has no sections."""
    return _make_model([_make_page("bare")])


# ---------------------------------------------------------------------------
# Tests: _extract_string_values helper
# ---------------------------------------------------------------------------


class TestExtractStringValues:
    def test_extracts_from_flat_dict(self) -> None:
        result = _extract_string_values({"en": "Hello", "sl": "Zdravo"})
        assert "Hello" in result
        assert "Zdravo" in result

    def test_extracts_from_nested_dict(self) -> None:
        result = _extract_string_values({"outer": {"inner": "deep"}})
        assert "deep" in result

    def test_extracts_from_list(self) -> None:
        result = _extract_string_values(["alpha", "beta"])
        assert result == ["alpha", "beta"]

    def test_ignores_non_strings(self) -> None:
        result = _extract_string_values({"num": 42, "flag": True, "text": "ok"})
        assert result == ["ok"]

    def test_returns_empty_for_empty_dict(self) -> None:
        assert _extract_string_values({}) == []

    def test_max_depth_guard(self) -> None:
        # Build a structure deeper than max_depth (10)
        deep: Any = "leaf"
        for _ in range(15):
            deep = {"nested": deep}
        # Should not raise; may or may not find leaf depending on depth cut-off
        result = _extract_string_values(deep)
        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# Tests: _section_to_summary helper
# ---------------------------------------------------------------------------


class TestSectionToSummary:
    def test_basic_summary(self) -> None:
        s = _make_section("hero", data={"title": {"en": "Hi"}})
        summary = _section_to_summary(s)
        assert summary["type"] == "hero"
        assert summary["id"] is None
        assert summary["tags"] == []
        assert summary["funnel_id"] is None
        assert "title" in summary["content_keys"]
        assert summary["has_jsonld"] is False

    def test_summary_with_id_and_tags(self) -> None:
        s = _make_section("features", data={"id": "my-features", "tags": ["tag1", "tag2"]})
        summary = _section_to_summary(s)
        assert summary["id"] == "my-features"
        assert summary["tags"] == ["tag1", "tag2"]

    def test_summary_with_jsonld(self) -> None:
        s = _make_section(
            "faq",
            data={},
            schema_jsonld={"@type": "FAQPage"},
        )
        summary = _section_to_summary(s)
        assert summary["has_jsonld"] is True

    def test_summary_with_funnel_id(self) -> None:
        s = _make_section("cta", data={"salesFunnelId": "my-funnel"})
        summary = _section_to_summary(s)
        assert summary["funnel_id"] == "my-funnel"


# ---------------------------------------------------------------------------
# Tests: SiteIndex.from_model
# ---------------------------------------------------------------------------


class TestSiteIndex:
    def test_builds_page_index(self, minimal_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(minimal_model)
        assert "home" in index._pages_by_id

    def test_builds_section_type_index(self, minimal_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(minimal_model)
        assert "hero" in index._sections_by_type
        assert "home" in index._sections_by_type["hero"]

    def test_schema_types_extracted(self, multi_page_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(multi_page_model)
        assert "WebSite" in index._schema_types
        assert "FAQPage" in index._schema_types

    def test_schema_types_sorted(self, multi_page_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(multi_page_model)
        assert index._schema_types == sorted(index._schema_types)

    def test_collection_items_indexed(self, collection_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(collection_model)
        assert "post-one" in index._pages_by_id
        assert "post-two" in index._pages_by_id

    def test_funnel_index_built(self, funnel_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(funnel_model)
        assert "main-cta" in index._funnels
        assert len(index._funnels["main-cta"]) == 2

    def test_jsonld_by_page_populated(self, multi_page_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(multi_page_model)
        assert "home" in index._jsonld_by_page
        # home has head jsonld + faq section jsonld
        assert len(index._jsonld_by_page["home"]) == 2

    def test_empty_sections_page_in_index(self, empty_sections_model: WebsiteModel) -> None:
        index = SiteIndex.from_model(empty_sections_model)
        assert "bare" in index._pages_by_id
        assert index._jsonld_by_page["bare"] == [index._pages_by_id["bare"].head.jsonld]


# ---------------------------------------------------------------------------
# Tests: QueryEngine public API
# ---------------------------------------------------------------------------


class TestQueryEngineGetPagesSummary:
    def test_returns_list(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        result = engine.get_pages_summary()
        assert isinstance(result, list)
        assert len(result) == 1

    def test_summary_fields_present(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        summary = engine.get_pages_summary()[0]
        assert "page_id" in summary
        assert "type" in summary
        assert "slugs" in summary
        assert "section_count" in summary
        assert "schema_types" in summary
        assert "canonical" in summary

    def test_section_count_correct(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        summary = engine.get_pages_summary()[0]
        assert summary["section_count"] == 1

    def test_collection_items_appear_in_summary(self, collection_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(collection_model)
        ids = {s["page_id"] for s in engine.get_pages_summary()}
        assert "blog" in ids
        assert "post-one" in ids
        assert "post-two" in ids


class TestQueryEngineGetPageSections:
    def test_returns_sections(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        sections = engine.get_page_sections("home")
        assert len(sections) == 1
        assert sections[0]["type"] == "hero"

    def test_returns_empty_for_unknown_page(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        result = engine.get_page_sections("nonexistent")
        assert result == []

    def test_returns_empty_for_page_with_no_sections(
        self, empty_sections_model: WebsiteModel
    ) -> None:
        engine = QueryEngine.from_model(empty_sections_model)
        result = engine.get_page_sections("bare")
        assert result == []

    def test_raises_on_empty_page_id(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        with pytest.raises(QueryEngineError):
            engine.get_page_sections("")

    def test_lang_param_accepted(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        # lang param should not raise and should return same result
        result_no_lang = engine.get_page_sections("home")
        result_with_lang = engine.get_page_sections("home", lang="en")
        assert result_no_lang == result_with_lang

    def test_section_summary_keys(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        section = engine.get_page_sections("home")[0]
        assert "type" in section
        assert "id" in section
        assert "tags" in section
        assert "funnel_id" in section
        assert "content_keys" in section
        assert "has_jsonld" in section


class TestQueryEngineGetPagesWithSectionType:
    def test_returns_page_ids(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        result = engine.get_pages_with_section_type("hero")
        assert "home" in result
        assert "contact" in result

    def test_returns_sorted_list(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        result = engine.get_pages_with_section_type("hero")
        assert result == sorted(result)

    def test_returns_empty_for_unknown_type(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        result = engine.get_pages_with_section_type("nonexistent-type")
        assert result == []

    def test_no_duplicates(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        result = engine.get_pages_with_section_type("hero")
        assert len(result) == len(set(result))


class TestQueryEngineGetComponentsByFunnel:
    def test_returns_components(self, funnel_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(funnel_model)
        comps = engine.get_components_by_funnel("main-cta")
        assert len(comps) == 2

    def test_component_fields(self, funnel_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(funnel_model)
        comp = engine.get_components_by_funnel("main-cta")[0]
        assert "page_id" in comp
        assert "section_type" in comp
        assert "funnel_id" in comp
        assert comp["funnel_id"] == "main-cta"

    def test_returns_empty_for_unknown_funnel(self, funnel_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(funnel_model)
        result = engine.get_components_by_funnel("ghost-funnel")
        assert result == []

    def test_secondary_funnel(self, funnel_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(funnel_model)
        comps = engine.get_components_by_funnel("secondary")
        assert len(comps) == 1
        assert comps[0]["section_type"] == "hero"


class TestQueryEngineGetSchemaTypesUsed:
    def test_returns_sorted_list(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        types = engine.get_schema_types_used()
        assert types == sorted(types)

    def test_includes_page_and_section_types(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        types = engine.get_schema_types_used()
        assert "WebSite" in types
        assert "FAQPage" in types

    def test_no_duplicates(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        types = engine.get_schema_types_used()
        assert len(types) == len(set(types))

    def test_returns_list_type(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        result = engine.get_schema_types_used()
        assert isinstance(result, list)


class TestQueryEngineSearchContent:
    def test_finds_match_in_section(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        results = engine.search_content("contact")
        page_ids = [r["page_id"] for r in results]
        assert "contact" in page_ids

    def test_case_insensitive(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        lower = engine.search_content("welcome")
        upper = engine.search_content("WELCOME")
        assert len(lower) == len(upper)

    def test_no_match_returns_empty(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        results = engine.search_content("zzznomatchzzz")
        assert results == []

    def test_result_has_required_keys(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        results = engine.search_content("Welcome")
        assert len(results) > 0
        r = results[0]
        assert "page_id" in r
        assert "section_index" in r
        assert "section_type" in r
        assert "match_context" in r

    def test_unicode_search(self) -> None:
        """Unicode content should be searchable without errors."""
        hero = _make_section("hero", data={"title": {"sl": "Zdravo svêt", "en": "Hello"}})
        model = _make_model([_make_page("home", sections=[hero])])
        engine = QueryEngine.from_model(model)
        results = engine.search_content("Zdravo")
        assert len(results) > 0

    def test_empty_query_matches_all_sections(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        # Empty string is a substring of every string, so every section with
        # at least one string should match.
        results = engine.search_content("")
        assert len(results) > 0

    def test_head_title_match_returns_none_section_index(
        self, multi_page_model: WebsiteModel
    ) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        results = engine.search_content("About Us")
        head_matches = [r for r in results if r["section_index"] is None]
        assert len(head_matches) > 0


class TestQueryEngineGetAllPagesJsonld:
    def test_returns_dict(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        result = engine.get_all_pages_jsonld()
        assert isinstance(result, dict)

    def test_all_pages_present(self, multi_page_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(multi_page_model)
        result = engine.get_all_pages_jsonld()
        assert "home" in result
        assert "about" in result
        assert "contact" in result

    def test_values_are_lists(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        result = engine.get_all_pages_jsonld()
        for v in result.values():
            assert isinstance(v, list)

    def test_collection_items_included(self, collection_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(collection_model)
        result = engine.get_all_pages_jsonld()
        assert "post-one" in result
        # post-one has BlogPosting jsonld in head
        assert any(j.get("@type") == "BlogPosting" for j in result["post-one"])


class TestQueryEngineFromModel:
    def test_convenience_constructor_returns_engine(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        assert isinstance(engine, QueryEngine)

    def test_engine_functional_after_from_model(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        assert isinstance(engine.get_pages_summary(), list)
        assert isinstance(engine.get_schema_types_used(), list)


class TestQueryEngineEdgeCases:
    def test_page_with_non_string_id_in_section_data(self) -> None:
        """Non-string id field in data should not break summary."""
        s = _make_section("hero", data={"id": 42, "title": {"en": "Hi"}})
        summary = _section_to_summary(s)
        assert summary["id"] is None

    def test_collect_all_pages_flat_model(self, minimal_model: WebsiteModel) -> None:
        flat = _collect_all_pages(minimal_model.pages)
        assert len(flat) == 1

    def test_collect_all_pages_collection_model(self, collection_model: WebsiteModel) -> None:
        flat = _collect_all_pages(collection_model.pages)
        # blog + post-one + post-two = 3
        assert len(flat) == 3

    def test_query_engine_error_is_raised_on_empty_page_id(
        self, minimal_model: WebsiteModel
    ) -> None:
        engine = QueryEngine.from_model(minimal_model)
        with pytest.raises(QueryEngineError):
            engine.get_page_sections("")

    def test_model_with_no_section_jsonld(self, empty_sections_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(empty_sections_model)
        types = engine.get_schema_types_used()
        # Head jsonld has @type WebPage
        assert "WebPage" in types

    def test_get_pages_summary_includes_canonical(self, minimal_model: WebsiteModel) -> None:
        engine = QueryEngine.from_model(minimal_model)
        summary = engine.get_pages_summary()[0]
        assert summary["canonical"].startswith("https://")
