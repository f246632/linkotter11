# Phase D.5: Frontend Integration & Stabilization

**Class:** Critical Infrastructure
**Priority:** P0 (Must complete before Phase E)
**Estimated Duration:** 2-3 weeks
**Status:** Not Started

---

## Executive Summary

**Problem:** The MODEL Compiler (D.3) is fully implemented but has NO Dashboard access. If D.2 (Dashboard Evolution) gets redesigned or delayed, users cannot access critical features.

**Solution:** Create a stable API layer and minimal Dashboard UI for ALL backend features, independent of D.2's visualization redesign.

**Goal:** Ensure 100% feature accessibility via Dashboard, future-proof against D.2 changes.

---

## Motivation

### Current State

| Feature | Backend Status | Dashboard UI | Accessible? |
|---------|----------------|--------------|-------------|
| Precompiler (D.1) | ✅ Complete | ✅ Has UI (WO-020) | ✅ Yes |
| MODEL Compiler (D.3) | ✅ Complete | ❌ No UI | ❌ **NO** |
| Config Editor | ✅ Complete | ✅ Has UI | ✅ Yes |
| Validation | ✅ Complete | ✅ Has UI | ✅ Yes |

### Risk

If D.2 (Dashboard Evolution) gets redesigned:
- D.2.2 (3D Visualization) might change routing/UI structure
- D.2.3 (Navigation Overhaul) might break existing pages
- D.2.4 (CMS Integration) might change data flow

**Without D.5, MODEL Compiler features are orphaned!**

---

## Objectives

### Primary Goals

1. **API Stability:** Create RESTful API layer for all backend features
2. **Dashboard Access:** Minimal UI for MODEL compilation, validation, inspection
3. **Future-Proof:** Independent of D.2 redesign, backward compatible
4. **Complete Coverage:** 100% feature accessibility (no backend-only features)

### Non-Goals

- ❌ Advanced visualizations (that's D.2)
- ❌ 3D rendering (that's D.2.2)
- ❌ CMS features (that's D.2.4)
- Focus on **functional access**, not beautiful UX

---

## Technical Specification

### D.5.1: API Layer (Backend)

**File:** `editor/backend/routes/model_compiler.py`

```python
# MODEL Compilation Endpoints
POST   /api/model/compile              # Trigger compilation
GET    /api/model/status/{job_id}      # Check compilation status
GET    /api/model/download/{job_id}    # Download compiled MODEL
POST   /api/model/validate             # Run validators
GET    /api/model/validation/{job_id}  # Get validation report

# MODEL Inspection Endpoints (D.4 integration)
POST   /api/model/inspect              # Upload MODEL for inspection
GET    /api/model/query                # Query MODEL structure
GET    /api/model/diff                 # Diff two MODELs
```

**Features:**
- Async compilation (background jobs)
- Progress tracking (WebSocket or polling)
- Error handling with detailed messages
- File upload/download (MessagePack + JSON)
- CORS support for frontend

---

### D.5.2: Backend Services

**File:** `editor/backend/services/model_compiler_service.py`

```python
class ModelCompilerService:
    """Wraps ModelCompiler with async job management."""

    async def compile_async(
        self,
        config_dir: Path,
        output_format: Literal["json", "msgpack"],
    ) -> str:
        """Start compilation job, return job_id."""

    async def get_status(self, job_id: str) -> CompilationStatus:
        """Get compilation job status."""

    async def validate_model(
        self,
        model_path: Path,
    ) -> ValidationReport:
        """Run validators on compiled MODEL."""
```

**Job Management:**
- Store jobs in `.astroforge/compilation-jobs/`
- Job metadata in JSON
- Cleanup old jobs (>7 days)
- Max 10 concurrent compilations

---

### D.5.3: Dashboard UI (Minimal)

**File:** `editor/frontend/model-compiler.html`

**Layout:**
```
┌─────────────────────────────────────────────┐
│ MODEL Compiler                              │
├─────────────────────────────────────────────┤
│ [Select Project: tejl-agency ▼]             │
│ [Output Format: MessagePack ▼]              │
│ [Compile Button]                            │
├─────────────────────────────────────────────┤
│ Status: ⏳ Compiling... (45%)                │
│ Progress:                                   │
│ ✅ Loaded 52 pages                          │
│ ✅ Resolved references                      │
│ ⏳ Generating sitemaps...                    │
├─────────────────────────────────────────────┤
│ Validation Results:                         │
│ ✅ No errors found                          │
│ ⚠️  2 warnings (missing OG images)          │
│ ℹ️  3 info (sitemap suggestions)            │
├─────────────────────────────────────────────┤
│ [Download MODEL.msgpack]                    │
│ [Download validation-report.json]           │
│ [View in Inspector]                         │
└─────────────────────────────────────────────┘
```

**Features:**
- Vanilla JavaScript (no React, matches current Dashboard)
- Real-time progress updates
- Download buttons
- Validation results display (reuse precompiler UI patterns)
- Link to MODEL Inspector (D.5.4)

---

### D.5.4: MODEL Inspector UI

**File:** `editor/frontend/model-inspector.html`

**Purpose:** View compiled MODEL structure (visual JSON/MessagePack viewer)

**Features:**
- Upload MODEL file (drag & drop)
- Tree view of MODEL structure
- Page navigation
- Search/filter pages
- View resolved URLs, sections, JSON-LD
- Export specific pages

**Simple UI:**
```
┌────────────┬──────────────────────────────┐
│ Pages (52) │ Selected: home               │
│            │                              │
│ ✓ home     │ URL: /                       │
│   about    │ Type: regular                │
│   blog     │ Sections: 5                  │
│   - post-1 │                              │
│   - post-2 │ Sections:                    │
│   contact  │ - hero (Hero)                │
│            │ - features (FeatureGrid)     │
│            │ - cta (CallToAction)         │
│            │                              │
│            │ [View JSON-LD]               │
│            │ [View Head Tags]             │
└────────────┴──────────────────────────────┘
```

---

### D.5.5: API Documentation

**File:** `editor/backend/static/api-docs.html`

Auto-generated API docs using FastAPI's OpenAPI:
- Swagger UI at `/api/docs`
- ReDoc UI at `/api/redoc`
- OpenAPI JSON at `/api/openapi.json`

---

## Implementation Plan

### Week 1: Backend API Layer

**Days 1-2: API Routes**
- [ ] Create `routes/model_compiler.py`
- [ ] Implement compilation endpoints (compile, status, download)
- [ ] Implement validation endpoints
- [ ] Test with Postman/curl

**Days 3-4: Service Layer**
- [ ] Create `services/model_compiler_service.py`
- [ ] Implement async job management
- [ ] Add progress tracking
- [ ] File storage for compiled MODELs

**Day 5: Integration Testing**
- [ ] Test full compilation flow via API
- [ ] Test validation flow
- [ ] Test error handling
- [ ] Performance testing (100+ page site)

---

### Week 2: Dashboard UI

**Days 6-7: MODEL Compiler UI**
- [ ] Create `model-compiler.html`
- [ ] Vanilla JS for API calls
- [ ] Progress display (polling or WebSocket)
- [ ] Download buttons
- [ ] Validation results display

**Days 8-9: MODEL Inspector UI**
- [ ] Create `model-inspector.html`
- [ ] File upload handling
- [ ] Tree view of MODEL structure
- [ ] Page navigation
- [ ] Search/filter

**Day 10: Navigation Integration**
- [ ] Add "MODEL Compiler" to Dashboard navigation
- [ ] Add "MODEL Inspector" to navigation
- [ ] Test routing
- [ ] Ensure compatibility with existing Dashboard

---

### Week 3: Polish & Documentation

**Days 11-12: Error Handling & UX**
- [ ] Better error messages
- [ ] Loading states
- [ ] Empty states
- [ ] Help tooltips

**Days 13-14: Documentation**
- [ ] API documentation (Swagger/ReDoc)
- [ ] User guide for MODEL Compiler
- [ ] User guide for MODEL Inspector
- [ ] Developer guide for API integration

**Day 15: Integration Testing**
- [ ] Test with real tejl-agency configs
- [ ] Test all endpoints
- [ ] Test UI flows
- [ ] Verify no regressions in existing Dashboard

---

## Acceptance Criteria

### Functional Requirements

**API Layer:**
- [ ] All MODEL Compiler features accessible via REST API
- [ ] Async compilation with progress tracking
- [ ] Validation accessible via API
- [ ] File download working (MessagePack + JSON)
- [ ] Error handling with clear messages

**Dashboard UI:**
- [ ] MODEL Compiler UI accessible from Dashboard navigation
- [ ] Can trigger compilation from UI
- [ ] Can view compilation progress
- [ ] Can download compiled MODEL
- [ ] Can view validation results

**MODEL Inspector:**
- [ ] Can upload and view compiled MODELs
- [ ] Can navigate pages
- [ ] Can view page details (URLs, sections, JSON-LD)
- [ ] Can search/filter pages

### Quality Requirements

- [ ] 100% MyPy strict compliance (new Python code)
- [ ] API endpoints have 90%+ test coverage
- [ ] UI works in Chrome, Firefox, Safari
- [ ] No regressions in existing Dashboard features
- [ ] API documentation complete (Swagger)

### Compatibility Requirements

- [ ] Works with current Dashboard (no D.2 dependencies)
- [ ] Works if D.2 gets redesigned later
- [ ] Backward compatible with existing routes
- [ ] Can coexist with D.2.1+ features

---

## Files to Create/Modify

### New Files (Backend)

- `editor/backend/routes/model_compiler.py` (~400 lines)
- `editor/backend/services/model_compiler_service.py` (~500 lines)
- `editor/backend/schemas/model_compiler.py` (~150 lines) - Pydantic schemas for API
- `tests/unit/backend/test_model_compiler_routes.py` (~300 lines)
- `tests/unit/backend/test_model_compiler_service.py` (~400 lines)

### New Files (Frontend)

- `editor/frontend/model-compiler.html` (~200 lines)
- `editor/frontend/model-compiler.js` (~600 lines)
- `editor/frontend/model-inspector.html` (~250 lines)
- `editor/frontend/model-inspector.js` (~800 lines)
- `editor/frontend/api-client.js` (~200 lines) - Shared API client

### Modified Files

- `editor/backend/main.py` (+50 lines) - Mount new routes
- `editor/frontend/site-builder.html` (+20 lines) - Add navigation links
- `editor/frontend/styles.css` (+100 lines) - UI styling

### Total Estimated Lines

- **Backend:** ~1,800 lines (code + tests)
- **Frontend:** ~2,100 lines (HTML + JS)
- **Total:** ~3,900 lines

---

## Dependencies

### Internal

- ✅ D.3 (MODEL Compiler) - **COMPLETED**
- ✅ D.1 (Precompiler) - **COMPLETED** (for UI patterns)
- Phase D.4 (Optional) - Can integrate MODEL Inspector with D.4.2 CLI tools

### External

- No new Python dependencies (uses existing FastAPI, Pydantic)
- No new JS dependencies (vanilla JavaScript)

---

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|-----------|
| **D.2 redesign breaks navigation** | HIGH | Use separate route namespace `/model/*`<br>Independent navigation module |
| **Large MODEL files crash browser** | MEDIUM | Stream large files<br>Pagination in Inspector<br>Size warnings |
| **Async job management complexity** | MEDIUM | Use simple file-based storage<br>Single-process jobs (no Redis needed) |
| **UI inconsistency with future D.2** | LOW | Use minimal styling<br>Easy to restyle later |

---

## Success Metrics

1. **Accessibility:** 100% of backend features accessible via Dashboard
2. **Independence:** Works without D.2, unaffected by D.2 changes
3. **Performance:** Compilation triggers <1s, progress updates <5s
4. **Usability:** Users can compile + validate + inspect MODELs without CLI
5. **Quality:** 90%+ test coverage, 0 MyPy errors

---

## Relation to Other Phases

### Before D.5

- **Phase C:** ✅ Clean codebase, ready for new features
- **Phase D.1:** ✅ Precompiler with Dashboard UI (reference pattern)
- **Phase D.3:** ✅ MODEL Compiler backend (integrate here)

### After D.5

- **Phase D.2:** Can redesign Dashboard UI, D.5 APIs remain stable
- **Phase D.4:** CLI tools can coexist with D.5 Dashboard UI
- **Phase E:** AI queries can use D.5 APIs for MODEL inspection

### Independence

**D.5 is a "firewall" phase:**
- Protects D.3 features from D.2 redesign
- Provides stable API for future phases
- Minimal UI that can be restyled later
- Drop-in integration, no breaking changes

---

## Timeline

| Week | Focus | Deliverables |
|------|-------|--------------|
| 1 | Backend API | API routes, services, tests |
| 2 | Frontend UI | MODEL Compiler + Inspector UIs |
| 3 | Polish | Error handling, docs, testing |

**Total:** 3 weeks (15 working days)

---

## Next Steps

1. **Immediate:** Create WO-026 for D.5.1 (API Layer)
2. **After WO-026:** Create WO-027 for D.5.2 (Dashboard UI)
3. **After WO-027:** Integration testing with real configs
4. **Final:** Mark D.5 complete, ready for Phase E

---

## Notes

- **Critical:** This phase is essential for production readiness
- **Independence:** Must work regardless of D.2 status
- **Minimal:** Focus on functionality, not beautiful UX (D.2 handles that)
- **Stable:** APIs should NOT change when D.2 launches
- **Drop-in:** No breaking changes to existing Dashboard

---

**Status:** 📝 PROPOSED
**Created:** 2026-02-11
**Priority:** P0 (Critical Path)

---
