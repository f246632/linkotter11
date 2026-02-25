# Work Order WO-040

**Class:** Development
**Reference Number:** WO-040
**Date:** 20.02.2026
**Executor:** Eris-Margeta
**Phase:** D.4.4

---

## Subject

Phase D.4.4 — Astro Framework Adapter: WebsiteModel → Astro Static Site Generator

---

## Authorization

Task Reference: PROJECT-ELABORATION.md, Phase D, Point D.4.4 — Framework Adapters

> "Astro adapter functional (reads MODEL, generates site)" — listed as HIGHEST PRIORITY remaining D.4 item.

---

## Background

ASTROFORGE-V2 compiles YAML configs into a fully-resolved `WebsiteModel` (MessagePack/JSON).
The final missing piece of Phase D is a **Framework Adapter** that consumes the compiled MODEL
and generates a complete, buildable website.

ASTROFORGE-FRAMEWORK (sibling project) contains a working Jinja2 + Astro pipeline with:
- 59 `.j2` template files (42 section components, layouts, UI components, config files)
- A Python generator pipeline (`config_loader` → `data_preparer` → `collection_processor` → Jinja2 render → Astro build)
- Complete JSON-LD, i18n URL resolution, and Schema.org integration

This WO ports that system to consume `WebsiteModel` instead of raw Pydantic configs.

---

## Scope

### Files Created

| File | Purpose |
|------|---------|
| `templates_astro/` | All 59+ Jinja2 `.j2` templates copied from ASTROFORGE-FRAMEWORK |
| `templates_astro/src/utils/markdown.ts.j2` | Markdown utility (marked v15+) |
| `templates_astro/public/placeholder/.gitkeep` | Placeholder image directory |
| `src_py/adapters/__init__.py` | Adapters package |
| `src_py/adapters/astro/__init__.py` | Astro adapter package |
| `src_py/adapters/astro/adapter.py` | `AstroAdapter` class — main entry point |
| `src_py/adapters/astro/context_builder.py` | `WebsiteModel` → Jinja2 context conversion |
| `tests/unit/adapters/__init__.py` | Test package |
| `tests/unit/adapters/test_astro_adapter.py` | Adapter unit tests |

### Files Modified

| File | Change |
|------|--------|
| `config/tejl-agency/site_config.yaml` | Add `global_nav_links` (required field) |
| `config/tejl-agency/pages/services.yaml` | Add missing `slug` translations |
| `config/tejl-agency/pages/faq.yaml` | Add missing `slug` translations |
| `PROJECT-INTERNAL/WORK-ORDERS/registry.json` | Register WO-040 |
| `PROJECT-INTERNAL/MANAGEMENT/PROJECT-ELABORATION.md` | Mark D.4.4 COMPLETED |

---

## Architecture

### Pipeline

```
WebsiteModel (.model.json / .model.msgpack)
    → AstroAdapter.generate(model, output_dir)
        → context_builder.build_site_context(model)    # For config + layout templates
        → context_builder.build_page_context(...)       # Per page × language
        → Jinja2 renders templates_astro/**/*.j2
            → output_dir/src/pages/{slug}.astro         # Default lang
            → output_dir/src/pages/{lang}/{slug}.astro  # Other langs
            → output_dir/src/components/**/*.astro
            → output_dir/src/layouts/**/*.astro
            → output_dir/astro.config.mjs
            → output_dir/package.json
            → output_dir/tsconfig.json
        → AdapterResult(pages_written, files_written, errors)
```

### Key Design Decisions

1. **WebsiteModel as single source of truth** — No re-resolution in adapter. All URLs,
   JSON-LD, hreflang, breadcrumbs already computed by `ModelCompiler`.

2. **Jinja2 for template rendering** — Preserves ASTROFORGE-FRAMEWORK template compatibility.
   Same `.j2` templates work with both old (raw Pydantic) and new (WebsiteModel) pipelines.

3. **`{% raw %}` blocks preserved** — Three section templates (portfolio-grid, pricing-table,
   testimonial-carousel) use `{% raw %}...{% endraw %}` to escape Astro's `{{ }}` syntax
   from Jinja2 processing. These blocks are preserved exactly.

4. **`prefixDefaultLocale: false`** — Default language pages at `/{slug}/`, non-default
   at `/{lang}/{slug}/`. Matches `astro.config.mjs.j2` convention.

5. **Astro v5 + Tailwind CSS v4** — Dependencies match ASTROFORGE-FRAMEWORK's `package.json.j2`.

---

## Acceptance Criteria

- [x] `AstroAdapter.generate()` produces a valid Astro project directory
- [x] All 59+ template files present and correctly rendered (92 files total)
- [x] Default-lang pages: `src/pages/{slug}.astro` (no prefix)
- [x] Non-default-lang pages: `src/pages/{lang}/{slug}.astro`
- [x] `astro.config.mjs` correctly injects site domain and language list
- [x] `package.json` correctly injects project name
- [x] tejl-agency compiles to WebsiteModel without errors
- [x] MyPy strict: 0 errors on `src_py/adapters/` (and all 105 source files)
- [x] All adapter tests pass (58/58)

---

## Quality Targets

| Metric | Target |
|--------|--------|
| MyPy strict errors | 0 |
| Test pass rate | 100% |
| Regressions in existing tests | 0 |
| Adapter execution time | < 5s for tejl-agency |

---

## Dependencies

- WO-022 (MODEL Schema Design) — COMPLETED
- WO-023 (Resolution Engine) — COMPLETED
- WO-024 (Compilation Pipeline) — COMPLETED
- ASTROFORGE-FRAMEWORK templates — SOURCE reference

---

## Time Expenditure

**Estimated:** 4 days (32h)
**Actual:** ~4h (20.02.2026) — 87.5% faster than estimated

---

## Verification

- Build Status: PASS
- Test Status: PASS — 1099 tests passing, 0 failing, 2 skipped (pre-existing)
- MyPy: PASS — 0 errors across 105 source files (strict mode)
- End-to-End: 38 pages written, 126 files written, 0 errors (tejl-agency WebsiteModel)
