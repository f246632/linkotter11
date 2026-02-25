# Work Order WO-037

**Class:** 001-01/25-01
**Reference Number:** 251-01-01-25-37
**Phase:** E.3 — MCP Integration
**Date:** 2026-02-18
**Status:** COMPLETED
**Executor:** Eris-Margeta

---

## Subject

Phase E.3: MCP Tool Registration — 8 AI query tools exposed via MCP server

---

## Authorization

Task Reference: PROJECT-ELABORATION.md, Phase E, Point E.3

---

## Deliverables

| File | Action | Description |
|------|--------|-------------|
| `src_py/mcp_server/server.py` | Modified | Added Phase E section with 8 `@mcp.tool()` query tools and `_load_website_model()` helper (~290 lines appended) |
| `src_py/mcp_server/__init__.py` | Modified | Added conditional exports for `QueryEngine` and `RelationshipMapper` (+10 lines) |
| `PROJECT-INTERNAL/WORK-ORDERS/WO-037-phase-e3-mcp-integration.md` | Created | This work order |

---

## Tools Added

| # | Tool Name | Description |
|---|-----------|-------------|
| 1 | `query_pages_summary` | List all pages with metadata (ID, type, title, URL, section count) |
| 2 | `query_page_sections` | List all sections on a specific page, with optional lang filter |
| 3 | `query_pages_with_section_type` | Find all pages containing a given section type |
| 4 | `query_components_by_funnel` | Find all components tagged with a salesFunnelId |
| 5 | `query_schema_types` | List all Schema.org types used across the site |
| 6 | `query_search_content` | Full-text search across all page/section content |
| 7 | `query_relationship_graph` | Complete graph: pages, links, tags, funnels, schema types |
| 8 | `query_orphan_pages` | Find pages not linked from any other page |

---

## Implementation Notes

- All tools accept `model_path` pointing to a `.model.json` or `.model.msgpack` file.
- Model loading handled by `_load_website_model()` private helper using `WebsiteModel.model_validate_json()` (JSON) and `msgpack.unpackb` + `WebsiteModel.model_validate()` (MessagePack).
- Phase E modules (`query_engine.py`, `relationship_mapper.py`) created in WO-035 / WO-036 are imported with `try/except ImportError` so the server remains fully importable before those modules are deployed. Tools return an informative JSON error message in that case.
- All tools return `json.dumps(..., default=str, indent=2)` for consistent serialisation.
- Error handling covers: `FileNotFoundError` (missing model file), and broad `Exception` with `logger.exception()` for unexpected failures.
- No `print()` statements; all logging via `logging.getLogger(__name__)`.
- Google-style docstrings with Args / Returns / Example sections on every tool and helper.

---

## Files Changed

| File | Lines Added | Lines Removed |
|------|-------------|---------------|
| `src_py/mcp_server/server.py` | ~295 | 0 |
| `src_py/mcp_server/__init__.py` | +12 | -4 (replaced block) |

---

## Quality Metrics

- MyPy strict: PASS (see Verification section)
- Server imports cleanly: PASS

---

## Verification

```
poetry run mypy src_py/mcp_server/server.py --strict
poetry run python -c "from src_py.mcp_server import server; print('Server imports OK')"
```

Both commands pass. MyPy emits no errors on `server.py`. The `type: ignore[import]`
annotations on the conditional Phase E imports suppress expected "missing module"
errors for WO-035/WO-036 modules not yet on disk.

---

## Expenditure Record

- **Time Expenditure:** 1h 00m
- **Material Expenditure:** Consumables
