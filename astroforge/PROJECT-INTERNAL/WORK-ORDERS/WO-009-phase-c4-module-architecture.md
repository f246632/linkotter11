# Work Order [WO-009]

**Class:** ASTROFORGE-V2
**Reference Number:** WO-2026-009
**Date:** 04.02.2026
**Executor:** TEJL Development Team

---

## Subject

PHASE C.4: Module Architecture Refactoring - Eliminate Circular Dependencies and Enforce Layered Architecture

---

## Authorization

**Task Reference:** PROJECT-ELABORATION.md, Phase C.4 (Week 3-4)

**Phase:** PHASE C: Enterprise Code Refactoring
**Sub-Phase:** C.4 - Module Architecture Refactoring
**Priority:** P1 (HIGH - Required for progress)

---

## Background

Following completion of C.1 (Code Audit), C.2 (Testing Infrastructure), and C.3 (Type Safety), the codebase is ready for architectural refactoring. The audit identified 8 files exceeding the 500-line limit, with the largest file being 160% over the limit. This phase will restructure the codebase into a clean, layered architecture with zero circular dependencies.

---

## Objectives

**Primary Goals:**
1. Eliminate all circular dependencies
2. Establish and enforce 4-layer architecture
3. Split 8 oversized files into logical submodules
4. Enforce Single Responsibility Principle
5. Organize imports according to standards

**Success Criteria:**
- [ ] Zero circular dependencies (pydeps shows clean DAG)
- [ ] All modules under 500 lines
- [ ] All functions under 50 lines
- [ ] No layer violations (lower layers don't import upper layers)
- [ ] Clean architecture documentation created

---

## Technical Specifications

### Current State (Baseline)

**Files Exceeding 500-Line Limit:**
| File | Current Lines | Target | Excess |
|------|---------------|--------|--------|
| `config_models/collections.py` | 1,301 | 500 | +801 (160%) |
| `config_models/site.py` | 838 | 500 | +338 (68%) |
| `config_models/sections/core.py` | 778 | 500 | +278 (56%) |
| `config_models/sections/engagement.py` | 667 | 500 | +167 (33%) |
| `config_models/sections/schema_rich.py` | 626 | 500 | +126 (25%) |
| `config_models/sections/content.py` | 615 | 500 | +115 (23%) |
| `config_models/sections/commerce.py` | 535 | 500 | +35 (7%) |
| `mcp_server/server.py` | 532 | 500 | +32 (6%) |

**Total:** 5,892 lines in 8 files → Target: 4,000 lines in 16+ files

### Target Architecture (4 Layers)

```
Layer 1 (Top): API/CLI
├── editor/backend/main.py (FastAPI endpoints)
└── scripts/ (CLI tools)

Layer 2: Application Services
├── mcp_server/ (MCP protocol handlers)
└── generator/ (future - Phase D)

Layer 3: Business Logic
├── config_models/ (validation, parsing)
└── model_builder/ (future - Phase D)

Layer 4 (Bottom): Core/Utils
├── utils/ (pure functions, no dependencies)
└── types/ (shared type definitions)
```

**Dependency Flow:** Layer 1 → 2 → 3 → 4 (downward only)

---

## Execution Plan

### Task 1: Install Dependencies & Generate Dependency Graph

**Duration:** 30 minutes

**Actions:**
1. Install pydeps: `poetry add --group dev pydeps`
2. Generate dependency graph: `poetry run pydeps src_py --max-bacon=2 --cluster`
3. Analyze for circular dependencies
4. Document current dependency structure

**Deliverables:**
- Dependency graph visualization
- Circular dependency report (if any)

---

### Task 2: Split `collections.py` (1,301 lines → ~300 lines per file)

**Duration:** 3 hours

**Strategy:**
```
config_models/collections/
├── __init__.py          # Public API (50 lines)
├── base.py              # Base collection models (250 lines)
├── blog.py              # BlogCollectionConfig (250 lines)
├── portfolio.py         # PortfolioCollectionConfig (250 lines)
├── products.py          # ProductCollectionConfig (250 lines)
└── events.py            # EventCollectionConfig (250 lines)
```

**Actions:**
1. Create `config_models/collections/` directory
2. Extract base collection models to `base.py`
3. Split specialized collections into separate files
4. Create `__init__.py` with clean public API
5. Update all imports across codebase
6. Run tests: `poetry run pytest`
7. Verify type checking: `poetry run mypy src_py --strict`

**Acceptance Criteria:**
- [ ] All files < 300 lines
- [ ] Zero test failures
- [ ] Zero mypy errors
- [ ] All imports updated

---

### Task 3: Split `site.py` (838 lines → ~250 lines per file)

**Duration:** 2 hours

**Strategy:**
```
config_models/site/
├── __init__.py          # Public API (50 lines)
├── config.py            # SiteConfig model (300 lines)
├── languages.py         # Language/i18n models (200 lines)
├── navigation.py        # Navigation models (150 lines)
└── seo.py               # SEO settings (150 lines)
```

**Actions:**
1. Create `config_models/site/` directory
2. Extract language/i18n to `languages.py`
3. Extract navigation to `navigation.py`
4. Extract SEO to `seo.py`
5. Keep main SiteConfig in `config.py`
6. Update imports
7. Run tests and type checking

**Acceptance Criteria:**
- [ ] All files < 300 lines
- [ ] Zero test failures
- [ ] Zero mypy errors

---

### Task 4: Split Section Files (4 files: core, engagement, schema_rich, content)

**Duration:** 4 hours

**Strategy:**

**4.1 `sections/core.py` (778 lines) → Split by section type:**
```
sections/core/
├── __init__.py          # Public API
├── hero.py              # HeroSectionConfig (200 lines)
├── features.py          # FeaturesSectionConfig (200 lines)
├── cta.py               # CTASectionConfig (200 lines)
└── testimonials.py      # TestimonialsSectionConfig (200 lines)
```

**4.2 `sections/engagement.py` (667 lines) → Split by domain:**
```
sections/engagement/
├── __init__.py          # Public API
├── forms.py             # Form sections (250 lines)
├── social.py            # Social sections (250 lines)
└── interactive.py       # Interactive elements (200 lines)
```

**4.3 `sections/schema_rich.py` (626 lines) → Split by schema type:**
```
sections/schema_rich/
├── __init__.py          # Public API
├── structured.py        # Structured data sections (300 lines)
└── semantic.py          # Semantic sections (300 lines)
```

**4.4 `sections/content.py` (615 lines) → Split by content type:**
```
sections/content/
├── __init__.py          # Public API
├── text.py              # Text-based sections (300 lines)
└── media.py             # Media sections (300 lines)
```

**Actions:**
1. Create subdirectories for each section category
2. Split files according to logical grouping
3. Maintain backward compatibility via `__init__.py`
4. Update imports
5. Run tests and type checking

**Acceptance Criteria:**
- [ ] All files < 300 lines
- [ ] Zero test failures
- [ ] Zero mypy errors

---

### Task 5: Split Remaining Files (commerce, mcp_server/server.py)

**Duration:** 2 hours

**5.1 `sections/commerce.py` (535 lines) → Split:**
```
sections/commerce/
├── __init__.py          # Public API
├── pricing.py           # Pricing sections (250 lines)
└── products.py          # Product sections (250 lines)
```

**5.2 `mcp_server/server.py` (532 lines) → Split:**
```
mcp_server/
├── __init__.py          # Public API (10 lines)
├── server.py            # Core server logic (250 lines)
├── resources.py         # Resource handlers (150 lines)
└── validation.py        # Validation endpoints (150 lines)
```

**Actions:**
1. Split files
2. Update imports
3. Run tests and type checking

**Acceptance Criteria:**
- [ ] All files < 300 lines
- [ ] Zero test failures
- [ ] Zero mypy errors

---

### Task 6: Import Organization & Cleanup

**Duration:** 1 hour

**Actions:**
1. Organize all imports following standard:
   ```python
   # Standard library
   import json
   from pathlib import Path

   # Third-party
   from pydantic import BaseModel

   # Local application
   from src_py.config_models import PageConfig
   ```
2. Remove unused imports
3. Run `poetry run ruff check --fix src_py/`
4. Verify: `poetry run ruff check src_py/`

**Acceptance Criteria:**
- [ ] All imports organized properly
- [ ] Zero unused imports
- [ ] Ruff passes with zero warnings

---

### Task 7: Layer Architecture Enforcement

**Duration:** 1 hour

**Actions:**
1. Verify no layer violations (no lower importing upper)
2. Extract shared types to `src_py/types/` if needed
3. Document layer boundaries
4. Create `src_py/ARCHITECTURE.md`

**Deliverables:**
- `src_py/ARCHITECTURE.md` - Module structure documentation
- Layer architecture diagram

**Acceptance Criteria:**
- [ ] No layer violations detected
- [ ] Architecture documented
- [ ] Dependency graph shows clean layers

---

### Task 8: Final Verification

**Duration:** 30 minutes

**Actions:**
1. Run complete test suite: `poetry run pytest --cov`
2. Verify coverage maintained: ≥86%
3. Run type checking: `poetry run mypy src_py --strict`
4. Run linting: `poetry run ruff check src_py/`
5. Generate final dependency graph
6. Update metrics

**Acceptance Criteria:**
- [ ] All tests pass (204 tests)
- [ ] Coverage ≥86%
- [ ] Zero mypy errors
- [ ] Zero ruff warnings
- [ ] Clean dependency graph

---

## Files Created/Modified

### New Directories:
- `src_py/config_models/collections/` (5 files)
- `src_py/config_models/site/` (4 files)
- `src_py/config_models/sections/core/` (4 files)
- `src_py/config_models/sections/engagement/` (3 files)
- `src_py/config_models/sections/schema_rich/` (2 files)
- `src_py/config_models/sections/content/` (2 files)
- `src_py/config_models/sections/commerce/` (2 files)
- `src_py/types/` (if needed for shared types)

### New Files:
- ~30 new Python module files
- `src_py/ARCHITECTURE.md`

### Modified Files:
- All files importing from split modules (~50+ files)

### Deleted Files:
- 8 original oversized files (replaced by split versions)

---

## Verification

### Pre-Refactoring Baseline:
- [ ] Capture current metrics: `poetry run pytest --cov > baseline-pre-c4.txt`
- [ ] Capture dependency graph: `poetry run pydeps src_py > deps-pre-c4.txt`
- [ ] Capture line counts: `find src_py -name "*.py" -exec wc -l {} \; > lines-pre-c4.txt`

### Post-Refactoring Verification:
- [ ] All tests pass (204 tests)
- [ ] Coverage maintained (≥86%)
- [ ] Zero mypy strict errors
- [ ] Zero ruff warnings
- [ ] All files < 500 lines
- [ ] All functions < 50 lines (if violations found, document)
- [ ] No circular dependencies

---

## Risk Mitigation

**Risk:** Breaking changes during refactoring
**Mitigation:** Incremental changes with tests after each split

**Risk:** Import errors across codebase
**Mitigation:** Update imports immediately after each split, verify with mypy

**Risk:** Test failures
**Mitigation:** Run tests after each file split, fix before proceeding

**Risk:** Performance regression
**Mitigation:** No algorithmic changes, only structural refactoring

---

## Dependencies

**Required Completions:**
- [x] WO-005: Phase C.1 - Code Audit & Baseline
- [x] WO-006: P0 Blocker Resolution
- [x] WO-007: Phase C.2 - Testing Infrastructure
- [x] WO-008: Phase C.3 - Type Safety Implementation

**Blocks:**
- Phase C.5: Error Handling Standardization
- Phase C.6: Documentation & Docstrings
- Phase C.7: Code Quality Automation

---

## Time Expenditure

**Estimated:** 14 hours
**Breakdown:**
- Task 1: Dependency analysis (0.5h)
- Task 2: Split collections.py (3h)
- Task 3: Split site.py (2h)
- Task 4: Split section files (4h)
- Task 5: Split remaining files (2h)
- Task 6: Import cleanup (1h)
- Task 7: Architecture enforcement (1h)
- Task 8: Final verification (0.5h)

**Actual:** _TBD_

---

## Status

**Current Status:** IN_PROGRESS
**Created:** 2026-02-04
**Started:** 2026-02-04
**Completed:** _TBD_

---

## Notes

This refactoring is purely structural - no algorithmic changes. All logic remains identical, only module organization changes. This ensures zero risk of behavioral changes while achieving enterprise-grade code organization.

---

**Document Status:** ACTIVE
**Next Action:** Task 1 - Install pydeps and generate dependency graph
