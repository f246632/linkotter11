"""Unit tests for the Astro framework adapter (Phase D.4.4).

Tests cover:
    - AdapterResult dataclass
    - AstroAdapter template discovery and categorisation
    - Config template rendering
    - Component/layout template rendering
    - Utility template rendering
    - Passthrough (specialty page) template copying
    - Page template rendering (per page × language)
    - Public asset copying
    - Full generate() pipeline
    - build_site_context and build_page_context helpers
    - path_to_slug utility
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from src_py.adapters.astro.adapter import AdapterResult, AstroAdapter
from src_py.adapters.astro.context_builder import (
    build_page_context,
    build_site_context,
    path_to_slug,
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

# =============================================================================
# HELPERS & FIXTURES
# =============================================================================


def _make_meta(languages: list[str] = None, default: str = "en") -> ModelMeta:
    """Create a minimal ModelMeta for testing."""
    langs = languages or ["en"]
    return ModelMeta(
        generated_at=datetime(2026, 2, 20, 12, 0, 0, tzinfo=UTC),
        generator_version="2.0.0",
        source_config="config/test-site",
        languages=langs,
        default_language=default,
    )


def _make_url(
    paths: dict[str, str],
    canonical: str = "https://example.com/about/",
) -> ResolvedURL:
    """Create a ResolvedURL for testing."""
    hreflang = [{"lang": lang, "url": canonical} for lang in paths]
    return ResolvedURL(path=paths, canonical=canonical, hreflang=hreflang)


def _make_head(
    title: dict[str, str] | None = None,
    meta: list[dict[str, str]] | None = None,
    canonical: str = "https://example.com/about/",
) -> ResolvedHead:
    """Create a minimal ResolvedHead for testing."""
    return ResolvedHead(
        title=title or {"en": "Test Page"},
        meta=meta or [{"name": "description", "content": "desc", "lang": "en"}],
        jsonld={},
        canonical=canonical,
        hreflang=[{"lang": "en", "url": canonical}],
        og={"en": {"og:title": "Test Page", "og:type": "website"}},
        twitter={"en": {"twitter:card": "summary_large_image"}},
    )


def _make_page(
    page_id: str = "about",
    paths: dict[str, str] | None = None,
    sections: list[ResolvedSection] | None = None,
) -> ResolvedPage:
    """Create a minimal ResolvedPage for testing."""
    _paths = paths or {"en": "/about/"}
    return ResolvedPage(
        id=page_id,
        type="regular",
        url=_make_url(_paths),
        head=_make_head(),
        sections=sections or [],
        navigation={},
        breadcrumbs=[],
        collection_items=None,
        collection_metadata=None,
    )


def _make_model(
    pages: list[ResolvedPage] | None = None,
    languages: list[str] | None = None,
    default: str = "en",
) -> WebsiteModel:
    """Create a minimal WebsiteModel for testing."""
    _langs = languages or ["en"]
    _pages = pages or [_make_page()]
    return WebsiteModel(
        meta=_make_meta(_langs, default),
        site={
            "project_name": "test-site",
            "site_domain": "https://example.com",
            "global_nav_links": {"en": {}},
        },
        pages=_pages,
        assets=AssetManifest(),
        sitemaps={},
    )


def _make_minimal_templates(tmp_path: Path) -> Path:
    """Create a minimal templates_astro directory for adapter tests.

    Returns the templates_dir path.
    """
    tpl = tmp_path / "templates_astro"
    tpl.mkdir()

    # Config templates
    (tpl / "astro.config.mjs.j2").write_text(
        "export default { site: '{{ site_domain }}' };", encoding="utf-8"
    )
    (tpl / "package.json.j2").write_text('{"name": "{{ project_name }}"}', encoding="utf-8")

    # Component template
    (tpl / "src" / "layouts").mkdir(parents=True)
    (tpl / "src" / "layouts" / "base-layout.astro.j2").write_text(
        "<html><slot /></html>", encoding="utf-8"
    )

    # Component in sections dir
    (tpl / "src" / "components" / "sections").mkdir(parents=True)
    (tpl / "src" / "components" / "sections" / "hero-section.astro.j2").write_text(
        "<section>Hero</section>", encoding="utf-8"
    )

    # Style template
    (tpl / "src" / "styles").mkdir(parents=True)
    (tpl / "src" / "styles" / "global.css").write_text("@import 'tailwindcss';", encoding="utf-8")

    # Utility template
    (tpl / "src" / "utils").mkdir(parents=True)
    (tpl / "src" / "utils" / "markdown.ts.j2").write_text(
        "export function parseMarkdown(s: string) { return s; }",
        encoding="utf-8",
    )

    # Generic page template (rendered per page × lang)
    (tpl / "src" / "pages").mkdir(parents=True)
    (tpl / "src" / "pages" / "generic-page.astro.j2").write_text(
        "---\nconst title = '{{ title }}';\n---\n<h1>{title}</h1>",
        encoding="utf-8",
    )

    # Specialty page template (passthrough — copied verbatim)
    (tpl / "src" / "pages" / "blog-post.astro.j2").write_text(
        "---\nconst posts = {{ posts | tojson | safe if posts else '[]' }};\n---",
        encoding="utf-8",
    )

    # Public assets
    (tpl / "public").mkdir()
    (tpl / "public" / "favicon.svg").write_text("<svg></svg>", encoding="utf-8")

    return tpl


# =============================================================================
# AdapterResult TESTS
# =============================================================================


class TestAdapterResult:
    """Tests for the AdapterResult dataclass."""

    def test_success_when_no_errors(self) -> None:
        result = AdapterResult(output_dir=Path("/tmp/x"), pages_written=5, files_written=20)
        assert result.success is True

    def test_not_success_when_errors(self) -> None:
        result = AdapterResult(
            output_dir=Path("/tmp/x"),
            pages_written=0,
            files_written=0,
            errors=["Something went wrong"],
        )
        assert result.success is False

    def test_default_errors_is_empty_list(self) -> None:
        result = AdapterResult(output_dir=Path("/tmp/x"), pages_written=0, files_written=0)
        assert result.errors == []


# =============================================================================
# path_to_slug TESTS
# =============================================================================


class TestPathToSlug:
    """Tests for the path_to_slug utility function."""

    def test_root_path_returns_index(self) -> None:
        assert path_to_slug("/") == "index"

    def test_empty_string_returns_index(self) -> None:
        assert path_to_slug("") == "index"

    def test_simple_path(self) -> None:
        assert path_to_slug("/about/") == "about"

    def test_path_without_trailing_slash(self) -> None:
        assert path_to_slug("/about") == "about"

    def test_nested_path_uses_double_dash(self) -> None:
        assert path_to_slug("/blog/seo-tips/") == "blog--seo-tips"

    def test_deeply_nested_path(self) -> None:
        assert path_to_slug("/a/b/c/") == "a--b--c"


# =============================================================================
# build_site_context TESTS
# =============================================================================


class TestBuildSiteContext:
    """Tests for build_site_context()."""

    def test_returns_project_name(self) -> None:
        model = _make_model()
        ctx = build_site_context(model)
        assert ctx["project_name"] == "test-site"

    def test_returns_site_domain(self) -> None:
        model = _make_model()
        ctx = build_site_context(model)
        assert ctx["site_domain"] == "https://example.com"

    def test_returns_languages(self) -> None:
        model = _make_model(languages=["en", "hr"])
        ctx = build_site_context(model)
        assert ctx["languages"] == ["en", "hr"]

    def test_returns_default_language(self) -> None:
        model = _make_model(languages=["en", "hr"], default="en")
        ctx = build_site_context(model)
        assert ctx["default_language"] == "en"

    def test_returns_site_config(self) -> None:
        model = _make_model()
        ctx = build_site_context(model)
        assert "site_config" in ctx
        assert isinstance(ctx["site_config"], dict)

    def test_fallback_project_name(self) -> None:
        """When site dict has no project_name, fallback is used."""
        model = _make_model()
        model.site = {"site_domain": "https://x.com"}
        ctx = build_site_context(model)
        assert ctx["project_name"] == "astroforge-site"

    def test_fallback_site_domain(self) -> None:
        """When site dict has no site_domain, fallback is used."""
        model = _make_model()
        model.site = {"project_name": "my-site"}
        ctx = build_site_context(model)
        assert ctx["site_domain"] == "https://example.com"


# =============================================================================
# build_page_context TESTS
# =============================================================================


class TestBuildPageContext:
    """Tests for build_page_context()."""

    def test_includes_site_context(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert "project_name" in ctx
        assert "languages" in ctx

    def test_current_locale(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["current_locale"] == "en"

    def test_title_extracted(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["title"] == "Test Page"

    def test_canonical_url(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["canonical_url"] == "https://example.com/about/"

    def test_page_id(self) -> None:
        model = _make_model()
        page = _make_page(page_id="about")
        ctx = build_page_context(model, page, "en")
        assert ctx["page_id"] == "about"

    def test_page_type(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["page_type"] == "regular"

    def test_sections_built_correctly(self) -> None:
        section = ResolvedSection(type="hero", data={"id": "hero-1", "headline": "Hi"})
        model = _make_model()
        page = _make_page(sections=[section])
        ctx = build_page_context(model, page, "en")
        assert len(ctx["sections"]) == 1
        s = ctx["sections"][0]
        assert s["type"] == "hero"
        assert s["id"] == "hero-1"
        assert s["content"] == {"id": "hero-1", "headline": "Hi"}

    def test_section_id_falls_back_to_type(self) -> None:
        """When section data has no 'id' key, section type is used as fallback."""
        section = ResolvedSection(type="hero", data={"headline": "Hi"})
        model = _make_model()
        page = _make_page(sections=[section])
        ctx = build_page_context(model, page, "en")
        assert ctx["sections"][0]["id"] == "hero"

    def test_no_index_false_by_default(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["no_index"] is False

    def test_no_index_true_when_robots_noindex(self) -> None:
        model = _make_model()
        page = _make_page()
        page.head.meta = [{"name": "robots", "content": "noindex"}]
        ctx = build_page_context(model, page, "en")
        assert ctx["no_index"] is True

    def test_collection_items_none_for_regular_page(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["collection_items"] is None

    def test_og_title_extracted(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["og_title"] == "Test Page"

    def test_og_type_extracted(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["og_type"] == "website"

    def test_twitter_card_extracted(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert ctx["twitter_card"] == "summary_large_image"

    def test_json_ld_is_string(self) -> None:
        model = _make_model()
        page = _make_page()
        ctx = build_page_context(model, page, "en")
        assert isinstance(ctx["json_ld"], str)

    def test_x_default_href_falls_back_to_default_lang(self) -> None:
        model = _make_model()
        page = _make_page(paths={"en": "/about/"})
        ctx = build_page_context(model, page, "en")
        # x_default should be the canonical (default lang URL)
        assert ctx["x_default_href"] == "https://example.com/about/"


# =============================================================================
# AstroAdapter TEMPLATE DISCOVERY TESTS
# =============================================================================


class TestTemplateDiscovery:
    """Tests for _discover_templates() categorisation."""

    def test_config_templates_discovered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        configs, _, _, _, _ = adapter._discover_templates()
        assert "astro.config.mjs.j2" in configs
        assert "package.json.j2" in configs

    def test_component_templates_discovered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        _, components, _, _, _ = adapter._discover_templates()
        assert any("base-layout.astro.j2" in c for c in components)
        assert any("hero-section.astro.j2" in c for c in components)

    def test_page_template_discovered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        _, _, page_tmpl, _, _ = adapter._discover_templates()
        assert page_tmpl == "src/pages/generic-page.astro.j2"

    def test_utility_template_discovered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        _, _, _, utils, _ = adapter._discover_templates()
        assert any("markdown.ts.j2" in u for u in utils)

    def test_passthrough_templates_discovered(self, tmp_path: Path) -> None:
        """Specialty page templates (not generic-page) go to passthrough."""
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        _, _, _, _, passthrough = adapter._discover_templates()
        assert any("blog-post.astro.j2" in p for p in passthrough)

    def test_generic_page_not_in_passthrough(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        _, _, _, _, passthrough = adapter._discover_templates()
        assert not any("generic-page" in p for p in passthrough)

    def test_page_template_none_if_missing(self, tmp_path: Path) -> None:
        tpl = tmp_path / "templates_astro"
        tpl.mkdir()
        (tpl / "src" / "pages").mkdir(parents=True)
        # No generic-page.astro.j2
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out", templates_dir=tpl)
        _, _, page_tmpl, _, _ = adapter._discover_templates()
        assert page_tmpl is None


# =============================================================================
# AstroAdapter FULL GENERATE() TESTS
# =============================================================================


class TestAstroAdapterGenerate:
    """Integration tests for AstroAdapter.generate()."""

    def test_generate_succeeds_with_minimal_templates(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model(pages=[_make_page("home", {"en": "/"})])
        out = tmp_path / "out"
        result = AstroAdapter(model, out, templates_dir=tpl).generate()
        assert result.success, f"Errors: {result.errors}"

    def test_output_dir_created(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "new_out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        assert out.exists()

    def test_config_file_rendered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        astro_config = out / "astro.config.mjs"
        assert astro_config.exists()
        content = astro_config.read_text()
        assert "https://example.com" in content

    def test_package_json_rendered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        pkg = out / "package.json"
        assert pkg.exists()
        data = json.loads(pkg.read_text())
        assert data["name"] == "test-site"

    def test_component_template_mirrored(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        layout = out / "src" / "layouts" / "base-layout.astro"
        assert layout.exists()

    def test_utility_template_rendered(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        util = out / "src" / "utils" / "markdown.ts"
        assert util.exists()

    def test_passthrough_template_copied(self, tmp_path: Path) -> None:
        """Specialty page templates are copied verbatim (no rendering)."""
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        blog_post = out / "src" / "pages" / "blog-post.astro"
        assert blog_post.exists()
        # The raw Jinja2 source is preserved (not rendered)
        content = blog_post.read_text()
        assert "{{ posts" in content

    def test_page_written_for_default_lang(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model(pages=[_make_page("about", {"en": "/about/"})])
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        page_file = out / "src" / "pages" / "about.astro"
        assert page_file.exists()

    def test_home_page_maps_to_index(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model(pages=[_make_page("home", {"en": "/"})])
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        page_file = out / "src" / "pages" / "index.astro"
        assert page_file.exists()

    def test_non_default_lang_page_in_lang_subdir(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model(
            pages=[_make_page("about", {"en": "/about/", "hr": "/o-nama/"})],
            languages=["en", "hr"],
        )
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        hr_page = out / "src" / "pages" / "hr" / "o-nama.astro"
        assert hr_page.exists()

    def test_pages_written_count_reflects_langs(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model(
            pages=[_make_page("about", {"en": "/about/", "hr": "/o-nama/"})],
            languages=["en", "hr"],
        )
        out = tmp_path / "out"
        result = AstroAdapter(model, out, templates_dir=tpl).generate()
        assert result.pages_written == 2  # 1 page × 2 languages

    def test_public_asset_copied(self, tmp_path: Path) -> None:
        tpl = _make_minimal_templates(tmp_path)
        model = _make_model()
        out = tmp_path / "out"
        AstroAdapter(model, out, templates_dir=tpl).generate()
        favicon = out / "public" / "favicon.svg"
        assert favicon.exists()
        assert "<svg>" in favicon.read_text()

    def test_missing_templates_dir_returns_error(self, tmp_path: Path) -> None:
        model = _make_model()
        out = tmp_path / "out"
        result = AstroAdapter(model, out, templates_dir=tmp_path / "nonexistent").generate()
        assert not result.success
        assert "not found" in result.errors[0].lower()

    def test_page_missing_lang_path_skipped(self, tmp_path: Path) -> None:
        """A page with no path for a language is silently skipped."""
        tpl = _make_minimal_templates(tmp_path)
        # 'hr' language listed, but page only has 'en' path
        model = _make_model(
            pages=[_make_page("about", {"en": "/about/"})],
            languages=["en", "hr"],
        )
        out = tmp_path / "out"
        result = AstroAdapter(model, out, templates_dir=tpl).generate()
        assert result.success
        assert result.pages_written == 1  # only en

    def test_no_page_template_adds_error(self, tmp_path: Path) -> None:
        """When generic-page.astro.j2 is absent, an error is added."""
        tpl = tmp_path / "tpl"
        tpl.mkdir()
        (tpl / "src" / "pages").mkdir(parents=True)
        model = _make_model()
        out = tmp_path / "out"
        result = AstroAdapter(model, out, templates_dir=tpl).generate()
        assert not result.success
        assert any("page template" in e.lower() for e in result.errors)

    def test_default_templates_dir_resolved_relative_to_package(self, tmp_path: Path) -> None:
        """The default templates_dir is resolved relative to adapter.py (3 levels up)."""
        model = _make_model()
        adapter = AstroAdapter(model, tmp_path / "out")
        assert adapter._templates_dir.name == "templates_astro"


# =============================================================================
# AstroAdapter MODULE-LEVEL IMPORTS
# =============================================================================


class TestAdapterImports:
    """Smoke tests verifying public re-exports from the adapters package."""

    def test_adapter_importable_from_adapters_package(self) -> None:
        from src_py.adapters import AstroAdapter as AA  # noqa: F401, N817

    def test_result_importable_from_adapters_package(self) -> None:
        from src_py.adapters import AdapterResult as AR  # noqa: F401, N817

    def test_adapter_importable_from_astro_subpackage(self) -> None:
        from src_py.adapters.astro import AstroAdapter as AA  # noqa: F401, N817
