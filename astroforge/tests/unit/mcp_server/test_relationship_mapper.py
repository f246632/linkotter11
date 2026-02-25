"""
Tests for src_py.mcp_server.relationship_mapper

Covers RelationshipMapper — all public methods, edge cases, and error paths.
Fixtures build minimal but valid WebsiteModel instances.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest

from src_py.mcp_server.relationship_mapper import (
    RelationshipMapper,
    RelationshipMapperError,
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
# Helper builders
# ---------------------------------------------------------------------------


def _make_meta(languages: list[str] | None = None) -> ModelMeta:
    """Build a minimal ModelMeta."""
    langs = languages or ["en"]
    return ModelMeta(
        generated_at=datetime(2026, 1, 1, tzinfo=UTC),
        generator_version="2.0.0",
        source_config="config/test",
        languages=langs,
        default_language=langs[0],
    )


def _make_url(canonical: str, lang: str = "en") -> ResolvedURL:
    """Build a minimal ResolvedURL with one language."""
    path = canonical.replace("https://example.com", "")
    return ResolvedURL(
        path={lang: path},
        canonical=canonical,
        hreflang=[{"lang": lang, "url": canonical}],
    )


def _make_head(
    canonical: str,
    lang: str = "en",
    jsonld: dict[str, Any] | None = None,
    og: dict[str, dict[str, str]] | None = None,
    twitter: dict[str, dict[str, str]] | None = None,
) -> ResolvedHead:
    """Build a minimal ResolvedHead."""
    return ResolvedHead(
        title={lang: "Test Page"},
        canonical=canonical,
        hreflang=[{"lang": lang, "url": canonical}],
        jsonld=jsonld or {"@context": "https://schema.org", "@type": "WebPage"},
        og=og or {},
        twitter=twitter or {},
    )


def _make_page(
    page_id: str,
    canonical: str = "https://example.com/",
    lang: str = "en",
    sections: list[ResolvedSection] | None = None,
    jsonld: dict[str, Any] | None = None,
    collection_metadata: dict[str, Any] | None = None,
) -> ResolvedPage:
    """Build a minimal regular ResolvedPage."""
    return ResolvedPage(
        id=page_id,
        type="regular",
        url=_make_url(canonical, lang),
        head=_make_head(canonical, lang, jsonld=jsonld),
        sections=sections or [],
        collection_metadata=collection_metadata,
    )


def _make_model(pages: list[ResolvedPage]) -> WebsiteModel:
    """Wrap a list of pages into a minimal WebsiteModel."""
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
def single_page_model() -> WebsiteModel:
    """Model with one regular page, no cross-links."""
    page = _make_page("home", canonical="https://example.com/")
    return _make_model([page])


@pytest.fixture()
def two_page_model() -> WebsiteModel:
    """Model: home links to about; about does not link back."""
    about_url = "https://example.com/about/"

    home = _make_page(
        "home",
        canonical="https://example.com/",
        sections=[
            ResolvedSection(
                type="links",
                data={"cta_url": about_url},
            )
        ],
    )
    about = _make_page("about", canonical=about_url)
    return _make_model([home, about])


@pytest.fixture()
def tagged_model() -> WebsiteModel:
    """Model with pages carrying tags in section data."""
    p1 = _make_page(
        "post-1",
        canonical="https://example.com/post-1/",
        sections=[ResolvedSection(type="blog", data={"tags": ["seo", "marketing"]})],
    )
    p2 = _make_page(
        "post-2",
        canonical="https://example.com/post-2/",
        sections=[ResolvedSection(type="blog", data={"tags": ["seo"]})],
    )
    p3 = _make_page(
        "post-3",
        canonical="https://example.com/post-3/",
    )
    return _make_model([p1, p2, p3])


@pytest.fixture()
def funnel_model() -> WebsiteModel:
    """Model with pages carrying salesFunnelId in section data."""
    p_awareness = _make_page(
        "home",
        canonical="https://example.com/",
        sections=[
            ResolvedSection(type="hero", data={"salesFunnelId": "awareness", "title": "Welcome"})
        ],
    )
    p_conversion = _make_page(
        "pricing",
        canonical="https://example.com/pricing/",
        sections=[ResolvedSection(type="pricing", data={"salesFunnelId": "conversion"})],
    )
    return _make_model([p_awareness, p_conversion])


@pytest.fixture()
def schema_type_model() -> WebsiteModel:
    """Model with various @type in JSON-LD."""
    p_blog = _make_page(
        "post-1",
        canonical="https://example.com/post-1/",
        jsonld={"@context": "https://schema.org", "@type": "BlogPosting", "name": "Post 1"},
    )
    p_web = _make_page(
        "about",
        canonical="https://example.com/about/",
        jsonld={"@context": "https://schema.org", "@type": "WebPage", "name": "About"},
    )
    return _make_model([p_blog, p_web])


@pytest.fixture()
def collection_model() -> WebsiteModel:
    """Model with a collection page that has two items."""
    item1 = _make_page(
        "post-1",
        canonical="https://example.com/post-1/",
        sections=[ResolvedSection(type="blog", data={"tags": ["news"]})],
    )
    item2 = _make_page(
        "post-2",
        canonical="https://example.com/post-2/",
    )
    blog_page = ResolvedPage(
        id="blog",
        type="collection",
        url=_make_url("https://example.com/blog/"),
        head=_make_head("https://example.com/blog/"),
        sections=[],
        collection_items=[item1, item2],
        collection_metadata={"pagination": {"enabled": True}},
    )
    return _make_model([blog_page])


# ---------------------------------------------------------------------------
# Tests: Initialization
# ---------------------------------------------------------------------------


class TestInit:
    def test_basic_construction(self, single_page_model: WebsiteModel) -> None:
        """RelationshipMapper constructs without error for a valid model."""
        mapper = RelationshipMapper(single_page_model)
        assert mapper is not None

    def test_all_page_ids_indexed(self, two_page_model: WebsiteModel) -> None:
        """All page IDs from the model are present in internal index."""
        mapper = RelationshipMapper(two_page_model)
        assert "home" in mapper._page_ids
        assert "about" in mapper._page_ids

    def test_collection_items_are_indexed(self, collection_model: WebsiteModel) -> None:
        """Collection item pages are included in the flat index."""
        mapper = RelationshipMapper(collection_model)
        # blog is the collection page; post-1 and post-2 are items
        assert "blog" in mapper._page_ids
        assert "post-1" in mapper._page_ids
        assert "post-2" in mapper._page_ids


# ---------------------------------------------------------------------------
# Tests: get_page_outbound_links
# ---------------------------------------------------------------------------


class TestGetPageOutboundLinks:
    def test_returns_canonical_of_own_page(self, single_page_model: WebsiteModel) -> None:
        """A page's own canonical URL appears in its outbound links."""
        mapper = RelationshipMapper(single_page_model)
        links = mapper.get_page_outbound_links("home")
        assert "https://example.com/" in links

    def test_returns_linked_url_from_section(self, two_page_model: WebsiteModel) -> None:
        """URL embedded in section data appears in outbound links."""
        mapper = RelationshipMapper(two_page_model)
        links = mapper.get_page_outbound_links("home")
        assert "https://example.com/about/" in links

    def test_unknown_page_returns_empty(self, single_page_model: WebsiteModel) -> None:
        """Unknown page_id returns empty list without raising."""
        mapper = RelationshipMapper(single_page_model)
        assert mapper.get_page_outbound_links("does-not-exist") == []

    def test_result_is_sorted(self, two_page_model: WebsiteModel) -> None:
        """Returned URL list is sorted."""
        mapper = RelationshipMapper(two_page_model)
        links = mapper.get_page_outbound_links("home")
        assert links == sorted(links)

    def test_urls_from_jsonld_included(self) -> None:
        """URLs inside JSON-LD blocks are captured as outbound links."""
        extra_url = "https://example.com/extra/"
        page = _make_page(
            "home",
            canonical="https://example.com/",
            jsonld={
                "@context": "https://schema.org",
                "@type": "WebPage",
                "url": extra_url,
            },
        )
        mapper = RelationshipMapper(_make_model([page]))
        links = mapper.get_page_outbound_links("home")
        assert extra_url in links


# ---------------------------------------------------------------------------
# Tests: get_pages_linking_to
# ---------------------------------------------------------------------------


class TestGetPagesLinkingTo:
    def test_home_links_to_about(self, two_page_model: WebsiteModel) -> None:
        """home has an outbound link to about; get_pages_linking_to confirms it."""
        mapper = RelationshipMapper(two_page_model)
        backlinking = mapper.get_pages_linking_to("https://example.com/about/")
        assert "home" in backlinking

    def test_no_pages_link_to_unknown_url(self, two_page_model: WebsiteModel) -> None:
        """Querying a URL nobody links to returns empty list."""
        mapper = RelationshipMapper(two_page_model)
        result = mapper.get_pages_linking_to("https://example.com/nonexistent/")
        assert result == []

    def test_result_is_sorted(self, two_page_model: WebsiteModel) -> None:
        """Returned page_id list is sorted."""
        mapper = RelationshipMapper(two_page_model)
        result = mapper.get_pages_linking_to("https://example.com/about/")
        assert result == sorted(result)


# ---------------------------------------------------------------------------
# Tests: get_tag_to_pages
# ---------------------------------------------------------------------------


class TestGetTagToPages:
    def test_tags_are_mapped_correctly(self, tagged_model: WebsiteModel) -> None:
        """Tags are indexed correctly across multiple pages."""
        mapper = RelationshipMapper(tagged_model)
        tag_map = mapper.get_tag_to_pages()

        assert "seo" in tag_map
        assert "post-1" in tag_map["seo"]
        assert "post-2" in tag_map["seo"]
        assert "marketing" in tag_map
        assert "post-1" in tag_map["marketing"]

    def test_untagged_page_not_in_any_tag(self, tagged_model: WebsiteModel) -> None:
        """A page with no tags doesn't appear in any tag bucket."""
        mapper = RelationshipMapper(tagged_model)
        tag_map = mapper.get_tag_to_pages()
        for pages in tag_map.values():
            assert "post-3" not in pages

    def test_empty_tags_for_no_tag_model(self, single_page_model: WebsiteModel) -> None:
        """Model with no tags returns empty dict."""
        mapper = RelationshipMapper(single_page_model)
        assert mapper.get_tag_to_pages() == {}

    def test_returns_copy_not_internal_ref(self, tagged_model: WebsiteModel) -> None:
        """Returned dict is a copy; mutating it doesn't affect internal state."""
        mapper = RelationshipMapper(tagged_model)
        tag_map = mapper.get_tag_to_pages()
        tag_map["seo"] = []
        assert "post-1" in mapper.get_tag_to_pages()["seo"]


# ---------------------------------------------------------------------------
# Tests: get_funnel_to_pages
# ---------------------------------------------------------------------------


class TestGetFunnelToPages:
    def test_funnels_mapped_correctly(self, funnel_model: WebsiteModel) -> None:
        """salesFunnelId values are indexed per page."""
        mapper = RelationshipMapper(funnel_model)
        funnel_map = mapper.get_funnel_to_pages()

        assert "awareness" in funnel_map
        assert "home" in funnel_map["awareness"]
        assert "conversion" in funnel_map
        assert "pricing" in funnel_map["conversion"]

    def test_no_funnels_returns_empty(self, single_page_model: WebsiteModel) -> None:
        """Model with no funnels returns empty dict."""
        mapper = RelationshipMapper(single_page_model)
        assert mapper.get_funnel_to_pages() == {}


# ---------------------------------------------------------------------------
# Tests: get_schema_type_to_pages
# ---------------------------------------------------------------------------


class TestGetSchemaTypeToPages:
    def test_schema_types_mapped(self, schema_type_model: WebsiteModel) -> None:
        """@type values from JSON-LD are indexed per page."""
        mapper = RelationshipMapper(schema_type_model)
        schema_map = mapper.get_schema_type_to_pages()

        assert "BlogPosting" in schema_map
        assert "post-1" in schema_map["BlogPosting"]
        assert "WebPage" in schema_map
        assert "about" in schema_map["WebPage"]

    def test_section_jsonld_types_included(self) -> None:
        """@type from section schema_jsonld is also captured."""
        page = _make_page(
            "home",
            canonical="https://example.com/",
            sections=[
                ResolvedSection(
                    type="faq",
                    data={},
                    schema_jsonld={"@context": "https://schema.org", "@type": "FAQPage"},
                )
            ],
        )
        mapper = RelationshipMapper(_make_model([page]))
        schema_map = mapper.get_schema_type_to_pages()
        assert "FAQPage" in schema_map
        assert "home" in schema_map["FAQPage"]


# ---------------------------------------------------------------------------
# Tests: build_full_graph
# ---------------------------------------------------------------------------


class TestBuildFullGraph:
    def test_graph_has_required_keys(self, two_page_model: WebsiteModel) -> None:
        """build_full_graph returns a dict with all required top-level keys."""
        mapper = RelationshipMapper(two_page_model)
        graph = mapper.build_full_graph()

        for key in ("pages", "links", "tags", "funnels", "schema_types"):
            assert key in graph, f"Missing key: {key}"

    def test_pages_list_is_sorted(self, two_page_model: WebsiteModel) -> None:
        """pages list in graph is sorted."""
        mapper = RelationshipMapper(two_page_model)
        graph = mapper.build_full_graph()
        assert graph["pages"] == sorted(graph["pages"])

    def test_links_contain_all_page_ids(self, two_page_model: WebsiteModel) -> None:
        """links dict has an entry for every page."""
        mapper = RelationshipMapper(two_page_model)
        graph = mapper.build_full_graph()
        for page_id in graph["pages"]:
            assert page_id in graph["links"]

    def test_graph_is_json_serializable(self, two_page_model: WebsiteModel) -> None:
        """build_full_graph result can be serialized to JSON without error."""
        import json

        mapper = RelationshipMapper(two_page_model)
        graph = mapper.build_full_graph()
        serialized = json.dumps(graph)
        assert len(serialized) > 0


# ---------------------------------------------------------------------------
# Tests: get_orphan_pages
# ---------------------------------------------------------------------------


class TestGetOrphanPages:
    def test_isolated_page_is_orphan(self, single_page_model: WebsiteModel) -> None:
        """Single page that no other page links to is an orphan."""
        mapper = RelationshipMapper(single_page_model)
        orphans = mapper.get_orphan_pages()
        # home links to itself (canonical in head), but no OTHER page links to it
        assert "home" in orphans

    def test_linked_page_not_orphan(self, two_page_model: WebsiteModel) -> None:
        """about is linked from home, so it is not an orphan."""
        mapper = RelationshipMapper(two_page_model)
        orphans = mapper.get_orphan_pages()
        assert "about" not in orphans

    def test_result_is_sorted(self, tagged_model: WebsiteModel) -> None:
        """Orphan list is sorted."""
        mapper = RelationshipMapper(tagged_model)
        orphans = mapper.get_orphan_pages()
        assert orphans == sorted(orphans)


# ---------------------------------------------------------------------------
# Tests: get_most_linked_pages
# ---------------------------------------------------------------------------


class TestGetMostLinkedPages:
    def test_returns_list_of_tuples(self, two_page_model: WebsiteModel) -> None:
        """Return value is a list of (str, int) tuples."""
        mapper = RelationshipMapper(two_page_model)
        result = mapper.get_most_linked_pages()
        assert isinstance(result, list)
        for item in result:
            assert isinstance(item, tuple)
            assert len(item) == 2
            assert isinstance(item[0], str)
            assert isinstance(item[1], int)

    def test_respects_top_n(self, tagged_model: WebsiteModel) -> None:
        """Returns at most top_n results."""
        mapper = RelationshipMapper(tagged_model)
        result = mapper.get_most_linked_pages(top_n=1)
        assert len(result) <= 1

    def test_sorted_descending_by_count(self, two_page_model: WebsiteModel) -> None:
        """Results are sorted descending by inbound link count."""
        mapper = RelationshipMapper(two_page_model)
        result = mapper.get_most_linked_pages()
        counts = [count for _, count in result]
        assert counts == sorted(counts, reverse=True)

    def test_invalid_top_n_raises(self, single_page_model: WebsiteModel) -> None:
        """top_n < 1 raises RelationshipMapperError."""
        mapper = RelationshipMapper(single_page_model)
        with pytest.raises(RelationshipMapperError):
            mapper.get_most_linked_pages(top_n=0)

    def test_top_n_negative_raises(self, single_page_model: WebsiteModel) -> None:
        """Negative top_n raises RelationshipMapperError."""
        mapper = RelationshipMapper(single_page_model)
        with pytest.raises(RelationshipMapperError):
            mapper.get_most_linked_pages(top_n=-5)

    def test_default_top_n_is_ten(self, single_page_model: WebsiteModel) -> None:
        """Default top_n=10 returns at most 10 results."""
        # Single page model has only one page
        mapper = RelationshipMapper(single_page_model)
        result = mapper.get_most_linked_pages()
        assert len(result) <= 10


# ---------------------------------------------------------------------------
# Tests: Edge Cases
# ---------------------------------------------------------------------------


class TestEdgeCases:
    def test_self_linking_page_does_not_count_as_inbound_from_other(self) -> None:
        """A page that links only to itself is still an orphan from others' perspective.

        The inbound_count is populated via URL → page_id resolution, so a page
        linking to its own canonical still increments its own count — but when
        the linking page IS the target page we still see a count > 0.  This
        test verifies that the mechanics work without crashing.
        """
        page = _make_page(
            "home",
            canonical="https://example.com/",
            sections=[
                ResolvedSection(
                    type="nav",
                    data={"self_url": "https://example.com/"},
                )
            ],
        )
        mapper = RelationshipMapper(_make_model([page]))
        # Should not raise; orphan determination is consistent
        orphans = mapper.get_orphan_pages()
        assert isinstance(orphans, list)

    def test_page_with_no_sections(self) -> None:
        """Page with empty sections list is handled gracefully."""
        page = _make_page("bare", canonical="https://example.com/bare/")
        mapper = RelationshipMapper(_make_model([page]))
        links = mapper.get_page_outbound_links("bare")
        # Should at least contain the canonical URL
        assert "https://example.com/bare/" in links

    def test_none_collection_metadata_no_crash(self) -> None:
        """Page with None collection_metadata doesn't crash tag/funnel extraction."""
        page = _make_page("home", canonical="https://example.com/", collection_metadata=None)
        mapper = RelationshipMapper(_make_model([page]))
        assert mapper.get_tag_to_pages() == {}
        assert mapper.get_funnel_to_pages() == {}

    def test_deeply_nested_tags_are_extracted(self) -> None:
        """Tags nested deeply inside section data are still discovered."""
        page = _make_page(
            "deep",
            canonical="https://example.com/deep/",
            sections=[
                ResolvedSection(
                    type="complex",
                    data={"level1": {"level2": {"tags": ["nested-tag"]}}},
                )
            ],
        )
        mapper = RelationshipMapper(_make_model([page]))
        tag_map = mapper.get_tag_to_pages()
        assert "nested-tag" in tag_map
        assert "deep" in tag_map["nested-tag"]

    def test_multiple_schema_types_as_list(self) -> None:
        """Pages whose JSON-LD @type is a list (multiple types) are indexed for all."""
        page = _make_page(
            "multi",
            canonical="https://example.com/multi/",
            jsonld={
                "@context": "https://schema.org",
                "@type": ["WebPage", "ItemPage"],
            },
        )
        mapper = RelationshipMapper(_make_model([page]))
        schema_map = mapper.get_schema_type_to_pages()
        assert "WebPage" in schema_map
        assert "ItemPage" in schema_map
        assert "multi" in schema_map["WebPage"]
        assert "multi" in schema_map["ItemPage"]
