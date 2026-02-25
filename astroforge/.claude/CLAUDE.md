# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> **IMPORTANT:** This project follows the TEJL repository structure. Read `CLAUDE.md` (root) first, then `PROJECT-INTERNAL/GOVERNANCE/AI-INSTRUCTIONS.md`.
>
> **Backlog / Current Phase:** `PROJECT-INTERNAL/MANAGEMENT/PROJECT-ELABORATION.md`

---

## Commands

### Development

```bash
just start-dashboard        # Start FastAPI dashboard on port 7420 (auto-syncs MCP)
just stop-dashboard         # Stop the dashboard
just dashboard-status       # Check if dashboard is running
just dashboard-logs         # Tail dashboard logs
just mcp-sync               # Sync Pydantic models → MCP schemas (run after model changes)
```

### Quality

```bash
just lint                   # Ruff linter on src_py/
just lint-fix               # Ruff linter with auto-fix
just format                 # Ruff formatter on src_py/
just typecheck              # MyPy strict check on src_py/
just quality                # lint + typecheck + test
just ci                     # format + quality (full CI equivalent)
```

### Testing

```bash
just test                                                    # Full test suite with coverage
poetry run pytest tests/unit/config_models/                  # Run a specific test directory
poetry run pytest tests/unit/test_foo.py                     # Run a single test file
poetry run pytest tests/unit/test_foo.py::test_bar           # Run a single test function
poetry run pytest -k "test_blog"                             # Run tests matching a pattern
poetry run pytest --cov=src_py --cov-report=term             # With coverage
```

### Validation

```bash
just validate                   # Full config validation (all projects)
just validate <project>         # Validate specific project
just ai-check <project>         # Quick syntax check (faster)
just test-pydantic *args        # Pydantic model tests
```

### Site Generation (legacy Astro pipeline)

```bash
just web                    # Generate all projects
just web <project>          # Generate specific project
just run <project>          # Start Astro dev server (port 4321)
just clean                  # Clean output/ directory
just nuclear-clean          # Clean everything (caches, venv, node_modules)
```

---

## Architecture

ASTROFORGE is a **Website Compilation Layer** — it transforms YAML configs into a validated, framework-agnostic website MODEL.

```
YAML Config Files
    → Pydantic Validation (src_py/config_models/)
        → PRECOMPILER (src_py/precompiler/) — detects issues, auto-corrects
            → MODEL COMPILER (src_py/model_builder/) — resolves all refs, generates JSON-LD
                → Website MODEL (.model file, MessagePack/JSON)
                    → Framework Adapter (Astro, Next.js, etc.)
                        → Static Site
```

### Python Source (`src_py/`)

| Module | Purpose |
|--------|---------|
| `config_models/` | Pydantic v2 models for all YAML config types. 7,800+ lines, 50+ section types. Foundation of the entire system. |
| `precompiler/` | Static analysis engine. 19 detection rules across 8 categories. Finds issues in configs before compilation. |
| `model_builder/` | Compiles validated configs into fully-resolved website MODELs. Resolves all references, generates JSON-LD, builds URLs. Outputs MessagePack (prod) or JSON (dev). |
| `mcp_server/` | MCP server exposing Pydantic schemas to Claude Code for AI-driven config generation. Run `just mcp-sync` after model changes. |
| `exceptions.py` | Centralized exception hierarchy (`AstroforgeError` → domain-specific types). |
| `logging_config.py` | Logging setup. All modules use `logging.getLogger(__name__)` — no `print()`. |
| `security/` | Path traversal prevention, input sanitization. |
| `cli/` | CLI tools including `model_inspector.py`. |

### Dashboard (`editor/`)

- `editor/backend/main.py` — FastAPI app (port 7420). Endpoints for loading configs, AI-driven modifications, validation, save-to-disk, precompiler results, MODEL compilation.
- `editor/frontend/` — Vanilla JS dashboard with 2D graph visualization, AI prompt UI, config editor.

### Config Files (`config/<project>/`)

- `site_config.yaml` — Site identity, languages, global settings.
- `pages/<name>.yaml` — Page definition. Collection pages have `collection_type` field.
- `pages/<name>-colllection/` — Collection items (**3 L's**, not 2).

### Key Identifier Rules

| Field | Pattern | Example |
|-------|---------|---------|
| `page_id` | `snake_case` | `about_us` |
| Section `id` | `kebab-case` | `hero-main` |
| `slug` | `kebab-case` | `about-us` |

### Adding a New Section Type

Every new section type requires all three:
1. **Pydantic model** in `src_py/config_models/sections.py` — add to `SectionContentType` union AND `type_to_content_model_map`
2. **Astro component** in `templates_astro/src/components/sections/`
3. **JSON-LD** in `src_py/model_builder/` (structured data generation)

---

## Current Phase Status (as of 2026-02-18)

From `PROJECT-INTERNAL/MANAGEMENT/PROJECT-ELABORATION.md`:

**COMPLETED:** Phase C (Enterprise Refactoring), Phase D.1 (Precompiler), Phase D.3 (Model Compiler), Phase D.4.1–D.4.3, Phase D.5 (Frontend Integration), Phase D.2.1 + D.2.3 (Dashboard + Navigation)

**NEXT PRIORITIES:**
1. **D.4.4** — Framework Adapters (Astro adapter that reads MODEL → generates site) — **HIGHEST PRIORITY**
2. **D.2.2** — 3D Visualization Research (WO-033 created, not started)
3. **D.2.4** — CMS Integration (inline editing)
4. **C.9–C.10** — Security Hardening & Final Verification
5. **Phase E** — AI Introspection & Queries (depends on MODEL format being finalized)

**Current metrics:** 232 tests, 89% coverage, 100% MyPy strict, 99.7% docstring coverage.

---

## Critical Rules

1. **Poetry only** — `pip install` is forbidden. Use `poetry add`, `poetry run python`.
2. **Validate before commits**: `just validate`
3. **No hardcoded collection names** in generator code — universal collection philosophy (ADR-004)
4. **All text from YAML** — no hardcoded strings in Astro components
5. **Comments are code** — update comments when changing logic
6. **No placeholders** — all provided code must be complete and copy-pasteable
7. **Work Order required** for all completed tasks — log to `PROJECT-INTERNAL/WORK-ORDERS/registry.json`

---

## Key Documentation

| Purpose | File |
|---------|------|
| Protocol & rules | `PROJECT-INTERNAL/GOVERNANCE/AI-INSTRUCTIONS.md` |
| Current backlog | `PROJECT-INTERNAL/MANAGEMENT/PROJECT-ELABORATION.md` |
| Common pitfalls | `PROJECT-INTERNAL/GUIDES/GOTCHAS.md` |
| Code patterns | `PROJECT-INTERNAL/GUIDES/PATTERNS.md` |
| Architecture decisions | `PROJECT-INTERNAL/ARCHITECTURE/` |
| Creating website configs | `PROJECT-INTERNAL/GUIDES/AI-CONFIG-GUIDE/` |

---

*Last updated: 2026-02-18*
