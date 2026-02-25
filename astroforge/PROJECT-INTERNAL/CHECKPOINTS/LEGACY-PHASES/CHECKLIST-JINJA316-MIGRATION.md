# Jinja 3.1.6 Migration - Execution Checklist

**Reference:** [PHASE-MODERNIZATION-JINJA.md](./PHASE-MODERNIZATION-JINJA.md)

**Estimated Time:** 2-3 hours

---

## Pre-Migration (15 min)

### Checkpoint Creation

- [ ] Create backup branch: `git checkout -b checkpoint/pre-jinja316-upgrade`
- [ ] Commit current state: `git add -A && git commit -m "checkpoint: pre-jinja 3.1.6 upgrade"`
- [ ] Push checkpoint: `git push origin checkpoint/pre-jinja316-upgrade`
- [ ] Document version: `python3 -c "import jinja2; print(jinja2.__version__)" > JINJA_VERSION_PRE.txt`

### Baseline Tests

- [ ] Run tests: `pytest tests/ -v > TEST_RESULTS_PRE_JINJA316.txt`
- [ ] Run validation: `just validate > VALIDATION_PRE_JINJA316.txt`
- [ ] Generate all: `just clean && just web`
- [ ] Record time: `time just web fitness-coach > /dev/null` → _____ seconds

### Template Audit

- [ ] Count templates: `find templates_astro -name "*.j2" | wc -l` → 81 expected
- [ ] Audit patterns: `grep -rh "{% \|{{ " templates_astro/ --include="*.j2" | sort | uniq > TEMPLATE_PATTERNS_AUDIT.txt`

---

## Dependency Update (10 min)

### Verify Poetry Configuration

- [ ] **Check `pyproject.toml` has:**
  ```toml
  [tool.poetry.dependencies]
  Jinja2 = "^3.1.6"
  ```
  ✅ **NOTE:** Already configured - no edit needed!

### Install with Poetry

- [ ] Install: `poetry install`
- [ ] Verify: `poetry run python -c "import jinja2; print(jinja2.__version__)"` → **3.1.6**
- [ ] Check MarkupSafe: `poetry run python -c "import markupsafe; print(markupsafe.__version__)"`
- [ ] Dependency check: `poetry check` → "All set!"

---

## Code Modernization (30 min)

### Update templating.py

- [ ] **Backup original:** `cp src_py/generator/templating.py src_py/generator/templating.py.backup`

- [ ] **Add imports:**
  ```python
  from jinja2 import Environment, FileSystemLoader, select_autoescape, FileSystemBytecodeCache
  from pathlib import Path
  ```

- [ ] **Update `setup_jinja_env()` function** (see PHASE-MODERNIZATION-JINJA.md section 3.1)
  - [ ] Add bytecode cache initialization
  - [ ] Update autoescape configuration
  - [ ] Add `cache_size=-1`
  - [ ] Add `auto_reload=False`
  - [ ] Add security policies
  - [ ] Add logging for cache setup

### Create Cache Manager

- [ ] **Create file:** `src_py/generator/jinja_cache_manager.py`
- [ ] **Add functions:** (copy from PHASE-MODERNIZATION-JINJA.md section 3.2)
  - [ ] `clear_jinja_cache()`
  - [ ] `get_cache_stats()`

### Update .gitignore

- [ ] Add to `.gitignore`:
  ```
  # Jinja2 bytecode cache
  .jinja_cache/
  templates_astro/.jinja_cache/
  ```

### Create Benchmark Script

- [ ] **Create file:** `scripts/utilities/benchmark_jinja.py`
- [ ] **Add code:** (copy from PHASE-MODERNIZATION-JINJA.md Performance section)

---

## Testing (45 min)

### Unit Tests

- [ ] Run all tests: `poetry run pytest tests/ -v --tb=short`
- [ ] All 163 tests pass: ✅ / ❌
- [ ] Run with coverage: `poetry run pytest tests/ --cov=src_py --cov-report=term`
- [ ] Coverage maintained or improved: ✅ / ❌

### Integration Tests

- [ ] Clean slate: `just clean`
- [ ] Generate all: `just web`
- [ ] Exit code: `echo $?` → **0** expected
- [ ] Cache created: `ls -lh templates_astro/.jinja_cache/` → files exist
- [ ] Cache stats:
  ```bash
  poetry run python -c "from src_py.generator.jinja_cache_manager import get_cache_stats; from pathlib import Path; print(get_cache_stats(Path('templates_astro/.jinja_cache')))"
  ```
  → `{"files": 81, ...}`

### Validation Tests

- [ ] Full validation: `just validate`
- [ ] All phases pass: ✅ / ❌

### Performance Benchmarks

- [ ] **Cold cache:**
  ```bash
  rm -rf templates_astro/.jinja_cache/
  time just web fitness-coach > /dev/null
  ```
  Time: _____ seconds

- [ ] **Warm cache:**
  ```bash
  time just web fitness-coach > /dev/null
  ```
  Time: _____ seconds (should be 20-40% faster)

- [ ] Run benchmark script: `poetry run python scripts/utilities/benchmark_jinja.py`
  - Cold cache avg: _____ ms
  - Warm cache avg: _____ ms
  - Improvement: _____ %

### Visual Inspection

- [ ] Start server: `just run fitness-coach`
- [ ] Open: http://localhost:4321
- [ ] Check all pages render correctly
- [ ] No rendering artifacts
- [ ] No JavaScript console errors
- [ ] All components display properly

---

## Documentation (20 min)

### Update Developer Guide

- [ ] **File:** `PROJECT-INTERNAL/GUIDES/DEVELOPER-GUIDE.md`
- [ ] Add Jinja 3.1.6 section (copy from PHASE-MODERNIZATION-JINJA.md section 6.1)
- [ ] Document cache management

### Update README

- [ ] **File:** `README.md`
- [ ] Update architecture diagram with "Jinja2 3.1.6"
- [ ] Update "How It Works" section

### Create Migration Log

- [ ] **File:** `PROJECT-INTERNAL/DOCUMENTS/MIGRATION-LOG-JINJA316.md`
- [ ] Copy template from PHASE-MODERNIZATION-JINJA.md section 6.3
- [ ] Fill in actual test results
- [ ] Fill in performance metrics
- [ ] Add any specific observations

---

## Post-Migration Validation (10 min)

### Version Verification

- [ ] Jinja version: `poetry run python -c "import jinja2; print(jinja2.__version__)"` → **3.1.6**
- [ ] MarkupSafe: `poetry run python -c "import markupsafe; print(markupsafe.__version__)"` → **2.1.5+**

### Final Checks

- [ ] No conflicts: `poetry check` → "All set!" ✅
- [ ] Git status clean: `git status --short` → only intended changes
- [ ] Cache in .gitignore: `git status templates_astro/.jinja_cache/` → ignored

### All Systems Go

- [ ] All 163 tests pass: ✅ / ❌
- [ ] All 9 projects generate: ✅ / ❌
- [ ] All validations pass: ✅ / ❌
- [ ] Cache created and working: ✅ / ❌
- [ ] Performance improved: ✅ / ❌ (___% faster)
- [ ] No visual regressions: ✅ / ❌
- [ ] Documentation updated: ✅ / ❌

---

## Commit and Deploy

### Git Commit

- [ ] Stage changes: `git add -A`
- [ ] Review changes: `git diff --staged`
- [ ] Commit:
  ```bash
  git commit -m "feat(deps): upgrade Jinja2 to 3.1.6 with bytecode caching

  - Updated Jinja2 from 3.1.4 to 3.1.6 (security patches)
  - Implemented bytecode caching for 20-40% performance improvement
  - Added cache management utilities
  - Configured security policies and explicit autoescape
  - All 163 tests passing
  - All 9 projects validated"
  ```

### Verify Commit

- [ ] Review commit: `git show`
- [ ] Check files: `git diff HEAD~1 --name-only`

### Push (When Ready)

- [ ] Push to feature branch: `git push origin feat/jinja316-upgrade`
- [ ] Create PR if needed
- [ ] Merge to main after review

---

## Rollback Plan (If Issues Arise)

### Immediate Rollback

1. [ ] Revert commit: `git revert <commit-hash>`
2. [ ] Downgrade Jinja: `poetry add Jinja2@3.1.4`
3. [ ] Clear caches: `rm -rf templates_astro/.jinja_cache/`
4. [ ] Verify: `poetry run python -c "import jinja2; print(jinja2.__version__)"` → 3.1.4
5. [ ] Test: `just clean && just web-local && just validate`

---

## Sign-Off

**Migration Executed By:** _____________________ **Date:** __________

**Tests Verified By:** _____________________ **Date:** __________

**Performance Metrics:**
- Cold cache: _____ seconds
- Warm cache: _____ seconds (improvement: ____%)
- Benchmark: _____ ms (cold) → _____ ms (warm)

**Issues Encountered:**
_____________________________________________
_____________________________________________

**Resolution:**
_____________________________________________
_____________________________________________

**Status:** ✅ SUCCESS / ❌ ROLLED BACK

---

*Reference: PHASE-MODERNIZATION-JINJA.md for detailed procedures*
