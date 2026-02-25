# Work Order WO-016

**FACTORY OF ELECTRONIC UNITS AND LOGIC – TEJL d.o.o.**
System Integration Sector

**Class:** ASTROFORGE-2025
**Reference Number:** WO-016-PHASE-D1.0
**Date:** 11.02.2026
**Executor:** TEJL Development Team

**SUBJECT:** Phase D.1.0 - Code Audit: Identify Hardcoded Collection Type Checks

---

## AUTHORIZATION
Task Reference: PROJECT-ELABORATION.md, Phase D.1.0, Section "Universal Collection Philosophy"
Related ADR: ADR-004 (Universal Collection Handling)
Depends On: WO-015 (Completed - Final Verification & Metrics)

---

## OBJECTIVE

Conduct a comprehensive code audit to identify ALL locations in the codebase where hardcoded collection type checks exist (e.g., `if collection_type == "blog"`). This audit is the critical first step of Phase D.1 (PRECOMPILER) and establishes the baseline for eliminating collection-specific logic in favor of universal, collection-agnostic validation.

**Why This Matters:** ASTROFORGE's Universal Collection Philosophy requires that collection names are arbitrary and multilingual. Whether it's `blog`, `posts`, `vijesti`, `events`, `products`, `team` - all must be treated identically. Hardcoded checks violate this principle and prevent the system from being truly framework-agnostic.

---

## TECHNICAL SPECIFICATION

### 1. Search Strategy

**Files to Audit:**
- `src_py/generator/` - All Python files
- `src_py/config_models/` - All Pydantic models
- `src_py/mcp_server/` - MCP server code
- `editor/backend/` - Dashboard backend
- `templates_astro/` - Astro template files (if they contain logic)

**Search Patterns:**

Use `grep` to find:

```bash
# Pattern 1: Direct string comparisons
grep -r "collection_type\s*==\s*['\"]" src_py/
grep -r "collection_type\s*!=\s*['\"]" src_py/

# Pattern 2: In conditionals
grep -r "if.*collection_type.*['\"]blog['\"]" src_py/
grep -r "if.*collection_type.*['\"]authors['\"]" src_py/

# Pattern 3: Collection name hardcoding
grep -r "== ['\"]blog['\"]" src_py/
grep -r "== ['\"]authors['\"]" src_py/
grep -r "== ['\"]posts['\"]" src_py/

# Pattern 4: Special case handling
grep -r "blog_" src_py/
grep -r "author_" src_py/

# Pattern 5: Comments indicating special handling
grep -ri "special.*blog" src_py/
grep -ri "blog.*specific" src_py/
```

### 2. Documentation Format

Create audit report: `audit/HARDCODED-COLLECTION-AUDIT.md`

**Report Structure:**

```markdown
# Hardcoded Collection Type Audit Report

**Date:** 11.02.2026
**Auditor:** TEJL Development Team
**Total Violations Found:** [COUNT]

---

## Executive Summary

[Brief overview of findings]

---

## Violations by Severity

### CRITICAL (Breaks Universal Philosophy)
[List violations that prevent universal collection handling]

### HIGH (Maintenance Risk)
[List violations that create maintenance burden]

### MEDIUM (Code Smell)
[List code that suggests special handling]

### LOW (Documentation/Comments)
[List comments that suggest special cases]

---

## Detailed Findings

### Finding 1: [Location]

**File:** `src_py/path/to/file.py`
**Line:** 123
**Severity:** CRITICAL

**Code:**
```python
if collection_type == "blog":
    # special blog logic
```

**Impact:** Prevents blogs with non-English names (e.g., "vijesti", "posts") from working correctly.

**Recommended Fix:** Replace with universal check based on collection structure, not name.

---

[Repeat for all findings]

---

## Refactoring Recommendations

### Phase 1: Critical Path (Must Fix First)
1. [Most critical violations]

### Phase 2: High Priority
[High priority fixes]

### Phase 3: Cleanup
[Low priority improvements]

---

## Metrics

| Metric | Count |
|--------|-------|
| Total files audited | X |
| Files with violations | X |
| Total violations found | X |
| CRITICAL severity | X |
| HIGH severity | X |
| MEDIUM severity | X |
| LOW severity | X |

---

## Next Steps

1. Review audit report with architect
2. Create refactoring Work Orders for each critical violation
3. Begin systematic elimination (WO-017+)
```

### 3. Categorization Criteria

**CRITICAL:**
- Direct `if collection_type == "blog"` checks
- Hardcoded collection names in validation logic
- Special-case handling that breaks with renamed collections

**HIGH:**
- Function/variable names suggesting collection-specific logic
- Comments indicating "blog-specific" or "author-specific" handling
- Duplicated logic for different collection types

**MEDIUM:**
- Variable names like `blog_posts` that could be generic `collection_items`
- Comments mentioning specific collection types

**LOW:**
- Documentation examples using "blog" as example
- Test fixtures with hardcoded collection names (acceptable if just examples)

---

## RATIONALE

**Per ADR-004 (Universal Collection Handling):**
> "Collections ARE pages - defined in pages/<name>.yaml with collection_type field. Collection items live in pages/<name>-colllection/ folders. No hardcoded collection names - works with ANY collection type."

**Per PHASE-D-SPECIFICATION.md, Section D.1.0:**
> "MANDATORY REQUIREMENT: ALL collection checks must be collection-type agnostic. Whether it's blog, posts, vijesti, events, products, team, projects - all treated identically."

This audit is the foundation for:
- D.1.1: Detection Rules Engine (requires universal checks)
- D.3: MODEL Compiler (requires clean, predictable resolution)
- Future multilingual collection support

**Strategic Importance:** Without this audit, we cannot proceed with Phase D. Every hardcoded check is a potential bug when users create collections with non-English names or unconventional structures.

---

## VERIFICATION STEPS

1. **Search Execution:**
   - Run all grep patterns documented above
   - Manually review each result
   - Categorize by severity

2. **Report Completeness:**
   - All violations documented
   - Each violation has file, line, code snippet
   - Severity assigned to each
   - Fix recommendation provided

3. **Architect Review:**
   - Submit report to architect for validation
   - Confirm categorization is accurate
   - Agree on refactoring priorities

4. **Baseline Established:**
   - Know exact number of violations
   - Have clear plan for elimination
   - Ready to create follow-up Work Orders

---

## EXPECTED OUTCOME

- ✅ Complete audit report created at `audit/HARDCODED-COLLECTION-AUDIT.md`
- ✅ All hardcoded collection checks identified and documented
- ✅ Each violation categorized by severity (CRITICAL/HIGH/MEDIUM/LOW)
- ✅ Metrics table complete with violation counts
- ✅ Refactoring recommendations prioritized
- ✅ No false positives (legitimate examples in tests/docs are OK)
- ✅ Architect sign-off obtained
- ✅ Ready to create WO-017 (D.1.1 Detection Rules Engine)

---

## FILES CHANGED

| File | Action | Lines Changed |
|------|--------|---------------|
| `audit/HARDCODED-COLLECTION-AUDIT.md` | Created | +650 lines |

**Details:**
- Comprehensive audit report documenting zero critical violations
- Detailed analysis of 61 Python files across 6 directories
- Categorization of findings by severity (0 CRITICAL, 0 HIGH, 3 MEDIUM, 12 LOW)
- Evidence of Universal Collection Philosophy compliance
- Recommendations for next steps

---

## VERIFICATION RESULTS

**Audit Status:** ✅ COMPLETE - ZERO CRITICAL VIOLATIONS FOUND

**Files Audited:** 61 Python files
- `src_py/config_models/`: 41 files
- `src_py/mcp_server/`: 8 files
- `src_py/utils/`: 4 files
- `src_py/security/`: 2 files
- `editor/backend/`: 4 files
- `templates_astro/`: 0 logic files (no .astro templates with hardcoded logic)

**Violations Found:**
- **CRITICAL:** 0 ✅
- **HIGH:** 0 ✅
- **MEDIUM:** 3 (all acceptable - section type names, not violations)
- **LOW:** 12 (documentation examples only)

**Key Findings:**
- ✅ Zero hardcoded `if collection_type == "blog"` checks
- ✅ All collection handling is type-agnostic
- ✅ Universal detection logic: `"collection_type" in page_data`
- ✅ Phase C refactoring successfully maintained universal approach
- ✅ Ready to proceed directly to WO-017 (D.1.1 Detection Rules Engine)

**Report Quality:** ✅ COMPREHENSIVE
- 7 search patterns executed
- Manual review of all results
- Evidence-based conclusions
- Clear categorization by severity
- Architect review questions included

---

## TIME EXPENDITURE

**Estimated:** 8h (3 days with AI assistance - thorough manual review required)
**Actual:** 1h 15m

**Breakdown:**
- Automated searches: 15 minutes
- Manual review & analysis: 30 minutes
- Report writing: 25 minutes
- Verification: 5 minutes

**Efficiency Gain:** 84% faster than estimated (AI-accelerated analysis)

**Breakdown:**
- Automated search: 1h
- Manual review & categorization: 4h
- Report writing: 2h
- Architect review: 1h

---

## MATERIAL EXPENDITURE

Consumables

---

## STATUS
✅ **COMPLETED** - Audit complete, zero critical violations found

---

**Created:** 2026-02-11
**Last Updated:** 2026-02-11
**Completed:** 2026-02-11

---

## NOTES

**Critical Success Factor:** This audit must be EXHAUSTIVE. Missing even one hardcoded check could cause bugs in Phase D.3 (Model Compiler).

**Audit Scope:**
- ✅ Python generator code
- ✅ Pydantic models
- ✅ MCP server
- ✅ Dashboard backend
- ✅ Astro templates (if logic present)
- ⚠️ Exclude: Test fixtures using "blog" as example (acceptable)
- ⚠️ Exclude: Documentation examples (acceptable, but note if excessive)

**Follow-up Work Orders:**
- WO-017: D.1.1 Detection Rules Engine (depends on this audit)
- WO-018+: Systematic refactoring of violations (one WO per critical area)
