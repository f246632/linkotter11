# Work Order WO-038

**Class:** Feature Development
**Reference Number:** WO-038
**Date:** 18.02.2026
**Executor:** Eris-Margeta

---

## Subject

Phase E.4 — AI-Powered Dashboard Features: Fix Buttons, Conversation Inbox, Structured Data & SEO Opportunities

---

## Authorization

Task Reference: Operator-authorized extension of Phase E (AI Introspection) and Phase D.1 (Precompiler). Adds AI-powered fix capabilities and conversation management to the existing dashboard.

---

## Summary

Implemented a comprehensive AI-powered feature set for the ASTROFORGE dashboard, enabling Claude to actively fix precompiler issues, audit structured data, discover SEO opportunities, and store all AI interactions in a persistent conversation inbox.

---

## Files Changed

| File | Action | Description |
|------|--------|-------------|
| `editor/backend/prompts/__init__.py` | Created | Package init for AI prompt templates |
| `editor/backend/prompts/seo_system_prompt.py` | Created | SEO expert system prompt + build_prompt() helper |
| `editor/backend/services/conversation_service.py` | Created | JSON-based conversation thread CRUD |
| `editor/backend/models/ai_tasks.py` | Created | Pydantic models for all 5 AI task endpoint groups |
| `editor/backend/services/ai_task_service.py` | Created | Core AI orchestration service (fix_issue, fix_all, fix_structured_data, find_opportunities) |
| `editor/backend/routes/ai_tasks.py` | Created | FastAPI router with 7 endpoints under /api/ai/ |
| `editor/frontend/ai-inbox.html` | Created | Full AI conversation inbox page (~1300 lines) |
| `editor/frontend/ai-inbox.js` | Created | Placeholder for external loading |
| `editor/backend/services/precompiler_service.py` | Modified | Replaced placeholder forward_to_ai() with real Claude integration |
| `editor/backend/main.py` | Modified | Wired ai_tasks_router, /ai-inbox route, startup init |
| `editor/frontend/precompiler.js` | Modified | Added AI Fix button per issue, Fix All with AI, showAIFixResult modal |
| `editor/frontend/precompiler-ui.html` | Modified | Added AI action button group (Fix All, Structured Data, Opportunities, AI Inbox link) |
| `tests/unit/editor/backend/test_precompiler_service.py` | Modified | Updated TestForwardToAI to mock claude_daemon (3 tests) |

---

## Architecture

### New Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ai/fix-issue` | POST | AI generates YAML fix for a single precompiler issue |
| `/api/ai/fix-all` | POST | Batch AI fix for all issues matching severity filter |
| `/api/ai/fix-structured-data` | POST | Audit and improve Schema.org structured data |
| `/api/ai/find-opportunities` | POST | SEO opportunity discovery across project |
| `/api/ai/conversations` | GET | List conversation threads |
| `/api/ai/conversations/{project_id}/{conv_id}` | GET | Get single conversation |
| `/api/ai/conversations/{project_id}/{conv_id}/status` | PATCH | Update conversation status |
| `/ai-inbox` | GET | Serve AI inbox HTML page |

### SEO System Prompt

All AI calls are prefixed with a senior SEO/web expert system prompt covering:
- Technical SEO (Core Web Vitals, JSON-LD Schema.org, hreflang, crawlability)
- Content SEO (E-E-A-T, topical authority, search intent)
- ASTROFORGE operating context (YAML config structure, output format)

### Conversation Storage

Conversations stored as JSON in `.astroforge/conversations/<project_id>/<conversation_id>.json`

Each conversation tracks:
- `task_type`: precompiler_fix | structured_data | opportunity | general
- `status`: open | resolved | dismissed
- Full message thread with timestamps and metadata

---

## Verification

| Check | Status |
|-------|--------|
| Unit tests (full suite) | ✅ Pass (1035 passed, 8 skipped) |
| Ruff linting (all new files) | ✅ 0 violations |
| MyPy type check (new files) | ✅ 0 errors (pre-existing errors in claude_daemon.py only) |
| Test regressions | ✅ 0 regressions |
| TestForwardToAI (3 updated tests) | ✅ All pass with proper mocking |

---

## Time Expenditure

Estimated: 16h
Actual: 1.5h
Efficiency: 91% faster
