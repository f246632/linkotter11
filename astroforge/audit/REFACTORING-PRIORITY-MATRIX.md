# Refactoring Priority Matrix - Phase C

**Date:** 2026-02-03
**Phase:** PHASE C.1 - Code Audit & Baseline
**Purpose:** Prioritized roadmap for enterprise refactoring

---

## Priority Classification

| Priority | Severity | Criteria |
|----------|----------|----------|
| **P0** | CRITICAL | Blocks all other work, must fix immediately |
| **P1** | HIGH | Blocks specific phases, required for progress |
| **P2** | MEDIUM | Important but not blocking, quality improvement |
| **P3** | LOW | Nice to have, deferred to future phases |

---

## Effort Estimation

| Effort | Time | Complexity |
|--------|------|------------|
| **XS** | <30 min | Trivial change |
| **S** | 30 min - 2 hours | Simple change |
| **M** | 2-8 hours | Moderate complexity |
| **L** | 8-24 hours | Complex, multi-file |
| **XL** | 1-5 days | Major refactoring |

---

## 1. CRITICAL BLOCKERS (P0) - Fix Immediately

These issues **MUST** be resolved before any Phase C.2+ work can begin.

### P0-1: Fix Ruff Configuration (BLOCKER)

**Priority:** P0
**Effort:** XS (5 minutes)
**Severity:** CRITICAL - Blocks all linting

**Issue:**
```toml
# pyproject.toml line 87
target-version = "py314"  # NOT SUPPORTED
```

**Impact:**
- Cannot run Ruff linting
- Cannot check code quality
- Blocks CI/CD setup (C.7)
- Blocks pre-commit hooks (C.7)

**Resolution:**
```toml
# Change to:
target-version = "py312"  # Highest supported version
```

**Files Modified:** `pyproject.toml` (1 line)

**Verification:**
```bash
poetry run ruff check src_py/
# Should run without configuration error
```

**Dependencies:** None
**Blocks:** C.7 (Code Quality Automation)
**Risk:** NONE - Backward compatible

---

### P0-2: Fix MyPy Package Name Error (BLOCKER)

**Priority:** P0
**Effort:** XS (15 minutes)
**Severity:** CRITICAL - Blocks all type checking

**Issue:**
```
ASTROFORGE-V2 is not a valid Python package name
```

**Root Cause:** Directory name `ASTROFORGE-V2` contains hyphen, but `pyproject.toml` declares package as `astroforge`.

**Impact:**
- Cannot run MyPy type checking
- Cannot measure type coverage
- Blocks C.3 (Type Safety Implementation)
- Cannot identify untyped functions

**Resolution Option 1 (Recommended):**
```toml
# Add to pyproject.toml
[tool.mypy]
python_version = "3.14"
mypy_path = "src_py"
namespace_packages = true
explicit_package_bases = true
```

**Resolution Option 2:**
```toml
# Add to pyproject.toml
[tool.mypy]
python_version = "3.14"
files = ["src_py"]
# Ignore package name validation
```

**Files Modified:** `pyproject.toml` (+5 lines)

**Verification:**
```bash
poetry run mypy src_py/ --strict
# Should run and report actual type errors, not package name error
```

**Dependencies:** None
**Blocks:** C.3 (Type Safety Implementation)
**Risk:** LOW - Configuration only

---

### P0-3: Delete Obsolete Tests (BLOCKER)

**Priority:** P0
**Effort:** S (30 minutes)
**Severity:** CRITICAL - 21 test failures block test suite

**Issue:** 21 tests import archived modules that no longer exist:
- `src_py.generator` (9 tests)
- `src_py.jsonld` (6 tests)
- `src_py.precompiler` (2 tests)
- `src_py.schema_registry` (4 tests)

**Impact:**
- Test suite shows 21 errors on every run
- Obscures real test failures
- Blocks CI/CD (all tests must pass)
- Confuses developers about codebase state

**Resolution:** Delete or archive obsolete tests

**Files to Delete:**
```bash
# Generator tests (9 files)
tests/unit/generator/helpers/test_collection_pages.py
tests/unit/generator/helpers/test_related_items.py
tests/unit/generator/helpers/test_social_profiles.py
tests/unit/generator/helpers/test_url_builder.py
tests/unit/generator/test_astro_context_preparer.py
tests/unit/generator/test_build_utils.py
tests/unit/generator/test_collection_processor.py
tests/unit/generator/test_path_utils.py
tests/unit/generator/test_templating.py

# JSON-LD tests (6 files)
tests/unit/jsonld/types/test_barcode.py
tests/unit/jsonld/types/test_civic.py
tests/unit/jsonld/types/test_financial.py
tests/unit/jsonld/types/test_legal.py
tests/unit/jsonld/types/test_navigation.py
scripts/tests/unit/test_id_generator.py
scripts/tests/unit/test_jsonld_builder.py

# Precompiler tests (2 files)
tests/unit/precompiler/test_broken_links.py
tests/unit/precompiler/test_precompiler.py

# Schema registry tests (3 files)
tests/unit/schema_registry/test_types.py
tests/unit/schema_registry/test_validator.py
scripts/tests/unit/test_schema_validator.py
```

**Alternative (Archive):**
```bash
mkdir -p old_core/old_tests/
mv tests/unit/generator/ old_core/old_tests/
mv tests/unit/jsonld/ old_core/old_tests/
mv tests/unit/precompiler/ old_core/old_tests/
mv tests/unit/schema_registry/ old_core/old_tests/
mv scripts/tests/unit/test_*jsonld* old_core/old_tests/
mv scripts/tests/unit/test_schema_validator.py old_core/old_tests/
```

**Files Modified:** 21 files deleted/moved

**Verification:**
```bash
poetry run pytest
# Should collect 426 tests with 0 errors
```

**Dependencies:** None
**Blocks:** C.2 (Testing Infrastructure), C.7 (CI/CD)
**Risk:** NONE - Tests reference non-existent code

---

## 2. HIGH PRIORITY (P1) - Required for Progress

### P1-1: Split Oversized Files

**Priority:** P1
**Effort:** L (12 hours)
**Severity:** HIGH - Violates Single Responsibility Principle

**Issue:** 8 files exceed 500-line limit

| File | Lines | Excess |
|------|-------|--------|
| `collections.py` | 1,300 | +800 (160%) |
| `site.py` | 838 | +338 (68%) |
| `sections/core.py` | 778 | +278 (56%) |
| `sections/engagement.py` | 667 | +167 (33%) |
| `sections/schema_rich.py` | 626 | +126 (25%) |
| `sections/content.py` | 615 | +115 (23%) |
| `sections/commerce.py` | 535 | +35 (7%) |
| `mcp_server/server.py` | 527 | +27 (5%) |

**Impact:**
- Hard to navigate and understand
- Violates Single Responsibility Principle
- Increases cognitive load
- Difficult to test in isolation
- High merge conflict risk

**Resolution Strategy:**

**1. `collections.py` (1,300 lines) → Split into:**
- `collections/base.py` - Base collection models
- `collections/blog.py` - Blog-specific models
- `collections/portfolio.py` - Portfolio models
- `collections/products.py` - Product models
- `collections/__init__.py` - Public API

**2. `site.py` (838 lines) → Split into:**
- `site/config.py` - Site configuration model
- `site/languages.py` - Language/i18n models
- `site/navigation.py` - Navigation models
- `site/seo.py` - SEO settings
- `site/__init__.py` - Public API

**3. Section files → Group by domain:**
- Keep under 500 lines per file
- Extract shared utilities
- Create section category submodules

**Phase:** C.4 (Module Architecture Refactoring)

**Dependencies:** P0-1, P0-2, P0-3 (need working tools)
**Blocks:** None (quality improvement)
**Risk:** MEDIUM - Requires careful refactoring with tests

---

### P1-2: Test MCP Server (0% Coverage)

**Priority:** P1
**Effort:** M (8 hours)
**Severity:** HIGH - Critical functionality untested

**Issue:** Entire `mcp_server/` module has 0% test coverage (1,076 lines)

**Impact:**
- Critical AI integration functionality unverified
- Unknown bugs may exist
- Cannot refactor safely
- Violates quality standards

**Resolution:** Write comprehensive tests

**Test Coverage Required:**
```python
# tests/unit/mcp_server/test_server.py
- Test resource listing
- Test schema generation
- Test validation endpoints
- Test error handling

# tests/unit/mcp_server/test_sync_generator.py
- Test MCP schema sync
- Test model registry updates
- Test file writing

# tests/unit/mcp_server/test_model_registry.py
- Test model registration
- Test schema extraction
```

**Target:** 80%+ coverage on mcp_server module

**Phase:** C.2 (Testing Infrastructure)

**Dependencies:** P0-3 (clean test suite)
**Blocks:** C.8 (Performance), C.9 (Security)
**Risk:** MEDIUM - May discover bugs

---

### P1-3: Improve Low-Coverage Modules

**Priority:** P1
**Effort:** M (6 hours)
**Severity:** HIGH - Below 80% target

**Issue:** 3 modules below 80% coverage target:

| Module | Coverage | Gap |
|--------|----------|-----|
| `common.py` | 71% | -9% |
| `site.py` | 68% | -12% |
| `sections/section.py` | 61% | -19% |

**Resolution:** Write missing tests for uncovered code paths

**Phase:** C.2 (Testing Infrastructure)

**Dependencies:** P0-3 (clean test suite)
**Blocks:** None (quality improvement)
**Risk:** LOW - Adding tests only

---

## 3. MEDIUM PRIORITY (P2) - Quality Improvements

### P2-1: Eliminate `Any` Type Usage

**Priority:** P2
**Effort:** S (2 hours)
**Severity:** MEDIUM - Type safety gap

**Issue:** 4 instances of `Any` type in codebase

**Impact:**
- Reduces type safety
- Loses IDE autocomplete benefits
- May hide bugs

**Resolution:** Replace `Any` with specific types

**Phase:** C.3 (Type Safety Implementation)

**Dependencies:** P0-2 (MyPy working)
**Blocks:** None
**Risk:** LOW - Type refinement only

---

### P2-2: Complete Docstring Coverage

**Priority:** P2
**Effort:** S (2 hours)
**Severity:** MEDIUM - Documentation gap

**Issue:** 2 files without docstrings (90.5% coverage)

**Target:** 100% docstring coverage

**Resolution:** Add Google-style docstrings to all public APIs

**Phase:** C.6 (Documentation & Docstrings)

**Dependencies:** None
**Blocks:** None
**Risk:** NONE

---

### P2-3: Add Pre-commit Hooks

**Priority:** P2
**Effort:** S (2 hours)
**Severity:** MEDIUM - Quality automation

**Issue:** No pre-commit hooks to enforce quality

**Resolution:** Setup `.pre-commit-config.yaml` with:
- Ruff linting
- MyPy type checking
- Trailing whitespace removal
- YAML/JSON validation

**Phase:** C.7 (Code Quality Automation)

**Dependencies:** P0-1, P0-2 (tools working)
**Blocks:** None
**Risk:** NONE

---

### P2-4: Setup CI/CD Pipeline

**Priority:** P2
**Effort:** M (4 hours)
**Severity:** MEDIUM - Automation gap

**Issue:** No CI/CD pipeline for quality checks

**Resolution:** Create `.github/workflows/quality.yml` with:
- Automated testing
- Coverage reporting
- Type checking
- Linting

**Phase:** C.7 (Code Quality Automation)

**Dependencies:** P0-1, P0-2, P0-3 (all tools working)
**Blocks:** None
**Risk:** LOW

---

## 4. LOW PRIORITY (P3) - Nice to Have

### P3-1: Performance Optimization

**Priority:** P3
**Effort:** M (6 hours)
**Severity:** LOW - No known performance issues

**Issue:** No performance baseline or optimization

**Resolution:** Profile and optimize during C.8

**Phase:** C.8 (Performance & Optimization)

**Dependencies:** P1-2 (tests must pass)
**Blocks:** None
**Risk:** LOW

---

### P3-2: Security Hardening

**Priority:** P3
**Effort:** S (3 hours)
**Severity:** LOW - No known vulnerabilities

**Issue:** No security audit performed

**Resolution:** Run Bandit, audit dependencies during C.9

**Phase:** C.9 (Security Hardening)

**Dependencies:** None
**Blocks:** None
**Risk:** LOW

---

### P3-3: Architecture Documentation

**Priority:** P3
**Effort:** M (4 hours)
**Severity:** LOW - Small codebase is self-documenting

**Issue:** No formal architecture diagrams

**Resolution:** Create architecture diagrams during C.6

**Phase:** C.6 (Documentation)

**Dependencies:** P1-1 (after module refactoring)
**Blocks:** None
**Risk:** NONE

---

## 5. Execution Roadmap

### Week 1: Critical Blockers (P0)

**Day 1 Morning (2 hours):**
1. ✅ P0-1: Fix Ruff configuration (5 min)
2. ✅ P0-2: Fix MyPy configuration (15 min)
3. ✅ P0-3: Delete obsolete tests (30 min)
4. ✅ Verify all tools run (30 min)
5. ✅ Run full test suite (30 min)

**Day 1 Afternoon: Begin C.2 (Testing Infrastructure)**

### Week 1-2: Testing (P1)

**C.2 Tasks:**
- P1-2: Test MCP server (8 hours)
- P1-3: Improve low-coverage modules (6 hours)

**Target:** 80%+ overall coverage

### Week 2-3: Type Safety (P2)

**C.3 Tasks:**
- P2-1: Eliminate `Any` usage (2 hours)
- Enable strict MyPy (20 hours)
- Type all functions (30 hours)

### Week 3-4: Module Refactoring (P1)

**C.4 Tasks:**
- P1-1: Split 8 oversized files (12 hours)
- Eliminate circular dependencies (if any)
- Enforce layer architecture

### Week 4-7: Remaining Phases

- **C.5:** Error handling (30 hours)
- **C.6:** Documentation (40 hours)
  - P2-2: Complete docstrings (2 hours)
  - P3-3: Architecture diagrams (4 hours)
- **C.7:** Automation (20 hours)
  - P2-3: Pre-commit hooks (2 hours)
  - P2-4: CI/CD pipeline (4 hours)
- **C.8:** Performance (25 hours)
  - P3-1: Optimization (6 hours)
- **C.9:** Security (15 hours)
  - P3-2: Security audit (3 hours)
- **C.10:** Verification (20 hours)

---

## 6. Risk Assessment

| Issue | Probability | Impact | Mitigation |
|-------|-------------|--------|------------|
| Breaking changes during refactoring | HIGH | HIGH | Write tests first (C.2) |
| Performance regression | LOW | MEDIUM | Benchmark before/after |
| New bugs introduced | MEDIUM | MEDIUM | Maintain >80% coverage |
| Scope creep | MEDIUM | HIGH | Strict adherence to matrix |
| Tool compatibility | LOW | HIGH | Already resolved (P0-1, P0-2) |

---

## 7. Success Metrics

| Metric | Baseline | Target | Priority |
|--------|----------|--------|----------|
| Ruff working | ❌ | ✅ | P0-1 |
| MyPy working | ❌ | ✅ | P0-2 |
| Test import errors | 21 | 0 | P0-3 |
| Test coverage | 70.1% | 80%+ | P1-2, P1-3 |
| Files >500 lines | 8 | 0 | P1-1 |
| `Any` type usage | 4 | 0 | P2-1 |
| Docstring coverage | 90.5% | 100% | P2-2 |
| Pre-commit hooks | ❌ | ✅ | P2-3 |
| CI/CD pipeline | ❌ | ✅ | P2-4 |

---

## 8. Architect Approval

**Status:** PENDING

**Approval Required For:**
- ✅ Priority classifications (P0-P3)
- ✅ Effort estimates (XS-XL)
- ✅ Execution roadmap (Week 1-7)
- ✅ Risk mitigation strategies

**Sign-off:** _________________________

**Date:** _________________________

---

## 9. Conclusion

**Total Issues:** 13 identified
**Critical (P0):** 3 - **Must fix before C.2**
**High (P1):** 3 - Required for quality
**Medium (P2):** 4 - Quality improvements
**Low (P3):** 3 - Nice to have

**Immediate Action Plan (Day 1):**
1. Fix Ruff config (5 min)
2. Fix MyPy config (15 min)
3. Delete obsolete tests (30 min)
4. Verify tools work (30 min)
5. **BEGIN C.2 (Testing Infrastructure)**

**Estimated Phase C Duration:** 7 weeks (376 hours total)

**Readiness Assessment:** ✅ **READY TO PROCEED** after P0 fixes (2 hours)

---

**Document Status:** COMPLETE
**Next Action:** Fix P0 blockers, then begin C.2
**Review Date:** After P0 completion
