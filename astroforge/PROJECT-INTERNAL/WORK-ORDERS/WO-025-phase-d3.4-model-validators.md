# Work Order WO-025: Phase D.3.4 - MODEL Validators

**Class:** Model Compiler Development
**Reference Number:** WO-025
**Date:** 11.02.2026
**Executor:** Development Team
**Phase:** D.3.4 - MODEL Validators
**Estimated Duration:** 1 week
**Priority:** HIGH (Critical Path - Final D.3 Subphase)

---

## Subject

Implement comprehensive validation suite for compiled MODEL files to ensure data integrity, URL uniqueness, valid internal references, translation completeness, and Schema.org compliance.

---

## Authorization

**Task Reference:** PROJECT-ELABORATION.md, Phase D.3, Point D.3.4

**Specification:** PHASE-D-SPECIFICATION.md, Section D.3.4 (Lines 1631-1700)

**Dependencies:**
- ✅ D.3.1 MODEL Schema Design (WO-022) - COMPLETE
- ✅ D.3.2 Resolution Engine (WO-023) - COMPLETE
- ✅ D.3.3 Compilation Pipeline (WO-024) - COMPLETE
- This is the final subphase of D.3 (MODEL Compiler)

---

## Context

The MODEL Validators provide the final quality gate for compiled website models. After compilation transforms YAML configs into fully-resolved MODELs, validators ensure:

1. **Data Integrity** - No duplicate URLs, no broken internal references
2. **Translation Completeness** - All languages have required content
3. **Schema.org Validity** - JSON-LD conforms to Schema.org specifications
4. **Asset References** - All referenced assets exist

This is the last piece of Phase D.3, completing the MODEL Compiler subsystem.

---

## Objectives

### Primary Goal
Implement `ModelValidator` class in `src_py/model_builder/validators.py` that can validate any compiled WebsiteModel and produce detailed ValidationReport.

### Core Operations
1. **URL Uniqueness Validation** - Detect duplicate URLs per language
2. **Internal Reference Validation** - Verify all internal links resolve
3. **Translation Validation** - Check translation completeness across languages
4. **Schema.org Validation** - Validate JSON-LD structure and types
5. **Asset Validation** - Verify all referenced assets exist
6. **Navigation Validation** - Check navigation structure integrity
7. **Sitemap Validation** - Verify sitemap URLs match actual pages

---

## Technical Specification

### File Structure

```
src_py/model_builder/
├── __init__.py
├── model_schema.py         # ✅ Complete (WO-022)
├── resolver.py             # ✅ Complete (WO-023)
├── compiler.py             # ✅ Complete (WO-024)
└── validators.py           # 📝 TO CREATE (WO-025)
```

### ModelValidator Class

```python
class ModelValidator:
    """Validates compiled MODEL for integrity and correctness."""

    def __init__(self, model: WebsiteModel):
        """Initialize validator with MODEL to validate."""
        self.model = model
        self.page_index: dict[str, ResolvedPage] = self._build_page_index()
        self.url_index: dict[str, dict[str, str]] = self._build_url_index()

    def validate(self) -> ValidationReport:
        """Run all validation checks and return report."""
        ...

    def _validate_url_uniqueness(self) -> list[ValidationIssue]:
        """Ensure all URLs are unique per language."""
        ...

    def _validate_internal_references(self) -> list[ValidationIssue]:
        """Check all internal links resolve to valid pages."""
        ...

    def _validate_translations(self) -> list[ValidationIssue]:
        """Verify translation completeness across languages."""
        ...

    def _validate_schema_org(self) -> list[ValidationIssue]:
        """Validate JSON-LD structure and Schema.org types."""
        ...

    def _validate_assets(self) -> list[ValidationIssue]:
        """Verify all referenced assets exist in manifest."""
        ...

    def _validate_navigation(self) -> list[ValidationIssue]:
        """Check navigation structure integrity."""
        ...

    def _validate_sitemaps(self) -> list[ValidationIssue]:
        """Verify sitemap URLs match actual pages."""
        ...

    def _build_page_index(self) -> dict[str, ResolvedPage]:
        """Build page_id → page lookup index."""
        ...

    def _build_url_index(self) -> dict[str, dict[str, str]]:
        """Build url → page_id lookup index per language."""
        ...

    def _extract_internal_links(self, data: dict[str, Any]) -> list[str]:
        """Recursively extract all internal links from section data."""
        ...
```

### ValidationReport Model

```python
@dataclass
class ValidationIssue:
    """Single validation issue."""
    severity: Literal["ERROR", "WARNING", "INFO"]
    category: str  # "url", "reference", "translation", "schema", "asset"
    message: str
    page_id: str | None = None
    location: str | None = None  # "section.hero.items[0].link"
    details: dict[str, Any] = field(default_factory=dict)

@dataclass
class ValidationReport:
    """Complete validation report."""
    success: bool
    total_issues: int
    errors: int
    warnings: int
    info: int
    issues: list[ValidationIssue]
    checked_at: datetime
    model_version: str

    def add_issue(self, issue: ValidationIssue) -> None:
        """Add issue and update counters."""
        ...

    def has_errors(self) -> bool:
        """Check if report has any errors."""
        return self.errors > 0

    def get_issues_by_category(self, category: str) -> list[ValidationIssue]:
        """Filter issues by category."""
        ...

    def to_json(self) -> str:
        """Export report as JSON."""
        ...
```

### Key Algorithms

#### 1. URL Uniqueness Validation
```python
def _validate_url_uniqueness(self) -> list[ValidationIssue]:
    """
    Ensure no duplicate URLs per language.

    Rules:
    - Each language has separate URL namespace
    - Homepage URL "/" must exist for each language
    - No two pages can share same URL in same language
    """
    issues = []

    for lang in self.model.meta.languages:
        url_map: dict[str, list[str]] = {}  # url → list of page_ids

        for page in self.model.pages:
            url = page.url.path.get(lang)
            if url:
                if url not in url_map:
                    url_map[url] = []
                url_map[url].append(page.id)

        # Check for duplicates
        for url, page_ids in url_map.items():
            if len(page_ids) > 1:
                issues.append(ValidationIssue(
                    severity="ERROR",
                    category="url",
                    message=f"Duplicate URL in '{lang}': {url}",
                    details={"url": url, "pages": page_ids, "language": lang}
                ))

    return issues
```

#### 2. Internal Reference Validation
```python
def _validate_internal_references(self) -> list[ValidationIssue]:
    """
    Check all internal links resolve to valid pages.

    Internal links:
    - Start with "/" (relative to site root)
    - Must resolve to actual page URL
    - Check in all section data recursively
    """
    issues = []

    for page in self.model.pages:
        for section in page.sections:
            # Recursively extract all hrefs from section data
            internal_links = self._extract_internal_links(section.data)

            for link in internal_links:
                # Check if link resolves to any page URL
                found = False
                for lang in self.model.meta.languages:
                    if link in self.url_index.get(lang, {}):
                        found = True
                        break

                if not found:
                    issues.append(ValidationIssue(
                        severity="ERROR",
                        category="reference",
                        message=f"Broken internal link: {link}",
                        page_id=page.id,
                        location=f"section.{section.type}",
                        details={"link": link}
                    ))

    return issues
```

#### 3. Translation Validation
```python
def _validate_translations(self) -> list[ValidationIssue]:
    """
    Verify translation completeness.

    Checks:
    - All pages have URLs in all languages
    - Required fields translated (title, description)
    - Hreflang tags present for all languages
    """
    issues = []
    default_lang = self.model.meta.default_language

    for page in self.model.pages:
        for lang in self.model.meta.languages:
            # Check URL exists
            if lang not in page.url.path:
                issues.append(ValidationIssue(
                    severity="ERROR",
                    category="translation",
                    message=f"Missing URL for language '{lang}'",
                    page_id=page.id,
                    details={"language": lang}
                ))

            # Check hreflang
            if lang not in page.url.hreflang:
                issues.append(ValidationIssue(
                    severity="WARNING",
                    category="translation",
                    message=f"Missing hreflang tag for '{lang}'",
                    page_id=page.id,
                    details={"language": lang}
                ))

    return issues
```

#### 4. Schema.org Validation
```python
def _validate_schema_org(self) -> list[ValidationIssue]:
    """
    Validate JSON-LD structure.

    Checks:
    - Required @context and @type fields
    - Valid Schema.org type names
    - Required fields for specific types (e.g., BlogPosting needs author)
    """
    issues = []

    for page in self.model.pages:
        jsonld = page.head.jsonld

        # Check @context
        if "@context" not in jsonld:
            issues.append(ValidationIssue(
                severity="ERROR",
                category="schema",
                message="Missing @context in JSON-LD",
                page_id=page.id
            ))

        # Check @type
        if "@type" not in jsonld:
            issues.append(ValidationIssue(
                severity="ERROR",
                category="schema",
                message="Missing @type in JSON-LD",
                page_id=page.id
            ))
        else:
            schema_type = jsonld["@type"]
            # Validate type-specific required fields
            required_fields = self._get_required_fields(schema_type)
            for field in required_fields:
                if field not in jsonld:
                    issues.append(ValidationIssue(
                        severity="WARNING",
                        category="schema",
                        message=f"Missing recommended field '{field}' for {schema_type}",
                        page_id=page.id,
                        details={"schema_type": schema_type, "field": field}
                    ))

    return issues
```

---

## Implementation Plan

### Step 1: Core Infrastructure (Days 1-2)
- [ ] Create `src_py/model_builder/validators.py`
- [ ] Implement ValidationIssue dataclass
- [ ] Implement ValidationReport dataclass
- [ ] Implement ModelValidator.__init__() with indexing
- [ ] Implement _build_page_index() and _build_url_index()
- [ ] Add type hints and docstrings
- [ ] Write unit tests for infrastructure

### Step 2: URL Uniqueness Validation (Day 3)
- [ ] Implement _validate_url_uniqueness()
- [ ] Handle edge cases (missing URLs, empty paths)
- [ ] Test with duplicate URLs
- [ ] Test with multilingual duplicates
- [ ] Write comprehensive tests

### Step 3: Internal Reference Validation (Day 4)
- [ ] Implement _extract_internal_links() recursive helper
- [ ] Implement _validate_internal_references()
- [ ] Handle complex section structures
- [ ] Test with broken links
- [ ] Test with valid links
- [ ] Write comprehensive tests

### Step 4: Translation Validation (Day 5)
- [ ] Implement _validate_translations()
- [ ] Check URL completeness
- [ ] Check hreflang completeness
- [ ] Test with missing translations
- [ ] Test with complete translations
- [ ] Write comprehensive tests

### Step 5: Schema.org Validation (Day 6)
- [ ] Implement _validate_schema_org()
- [ ] Implement _get_required_fields() helper
- [ ] Validate common types (WebPage, BlogPosting, etc.)
- [ ] Test with invalid JSON-LD
- [ ] Test with valid JSON-LD
- [ ] Write comprehensive tests

### Step 6: Asset & Navigation Validation (Day 7)
- [ ] Implement _validate_assets()
- [ ] Implement _validate_navigation()
- [ ] Implement _validate_sitemaps()
- [ ] Test asset references
- [ ] Test navigation structure
- [ ] Write comprehensive tests

### Step 7: Integration & Testing (Days 8-9)
- [ ] Implement main validate() method
- [ ] Integration tests with real compiled MODELs
- [ ] Test ValidationReport JSON export
- [ ] Performance benchmarking
- [ ] Documentation updates
- [ ] Update __init__.py exports

---

## Acceptance Criteria

### Functional Requirements
- [ ] ModelValidator can validate any WebsiteModel
- [ ] All 7 validation categories implemented
- [ ] ValidationReport captures all issue types
- [ ] Duplicate URLs detected per language
- [ ] Broken internal links detected
- [ ] Missing translations detected
- [ ] Invalid JSON-LD detected
- [ ] Missing assets detected
- [ ] Navigation structure validated
- [ ] Sitemap URLs validated

### Quality Requirements
- [ ] 100% type safety (mypy --strict passes)
- [ ] 90%+ test coverage on validators.py
- [ ] All functions have Google-style docstrings
- [ ] No circular dependencies
- [ ] Performance: <100ms for 100-page MODEL
- [ ] Memory efficient (no unnecessary copies)

### Test Cases
1. **URL uniqueness** - Detect duplicate URLs in same language
2. **Multilingual URLs** - Separate namespaces per language
3. **Broken internal links** - Detect non-existent page references
4. **Valid internal links** - Pass when all links resolve
5. **Missing translations** - Detect incomplete language coverage
6. **Complete translations** - Pass with full translations
7. **Invalid JSON-LD** - Detect missing @context/@type
8. **Valid JSON-LD** - Pass with proper Schema.org structure
9. **Missing assets** - Detect references to non-existent files
10. **Valid assets** - Pass when all assets in manifest
11. **Empty MODEL** - Handle edge case gracefully
12. **Large MODEL** - Validate 1000+ pages efficiently

---

## Files to Create/Modify

### New Files
- `src_py/model_builder/validators.py` (~600-800 lines)
- `tests/unit/model_builder/test_validators.py` (~500 lines)
- `tests/unit/model_builder/test_url_validation.py` (~150 lines)
- `tests/unit/model_builder/test_reference_validation.py` (~150 lines)
- `tests/unit/model_builder/test_translation_validation.py` (~150 lines)
- `tests/unit/model_builder/test_schema_validation.py` (~150 lines)

### Modified Files
- `src_py/model_builder/__init__.py` (+5 lines) - Export ModelValidator
- `PROJECT-ELABORATION.md` (+5 lines) - Mark D.3.4 complete

### Total Estimated Lines
- Implementation: ~700 lines
- Tests: ~1,100 lines
- **Total: ~1,800 lines**

---

## Dependencies

### External Packages
- `pydantic` - Already installed (config models, model schema)
- No new dependencies required

### Internal Modules
- `src_py.model_builder.model_schema` - WebsiteModel, ResolvedPage, etc.
- Standard library: `dataclasses`, `datetime`, `typing`

---

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|-----------|
| **Complex nested data traversal** | HIGH | • Implement recursive _extract_internal_links()<br>• Test with deep nested structures<br>• Handle cycles gracefully |
| **Performance with large MODELs** | MEDIUM | • Use indexes (page_index, url_index)<br>• O(1) lookups instead of linear scans<br>• Benchmark with 1000+ pages |
| **Schema.org spec complexity** | MEDIUM | • Start with common types only<br>• Validate required fields per type<br>• Allow extension for custom types |
| **False positives in validation** | LOW | • Clear severity levels (ERROR vs WARNING)<br>• Detailed error messages<br>• User can review and ignore |

---

## Success Metrics

1. **Functionality**: All 12 test cases pass
2. **Performance**: <100ms for 100-page MODEL, <1s for 1000-page MODEL
3. **Quality**: 90%+ coverage, mypy --strict passes, 100% docstring coverage
4. **Integration**: Validates real compiled MODELs without errors

---

## Next Steps (After Completion)

1. **Phase D.3 is COMPLETE** - All MODEL Compiler subphases done
2. Consider D.4 (Verification & Tooling):
   - D.4.1: MODEL Diff Tools
   - D.4.2: MODEL Inspector (CLI)
   - D.4.3: Documentation
   - D.4.4: Framework Adapters
3. Or proceed to other Phase D priorities per PROJECT-ELABORATION.md

---

## References

- **PHASE-D-SPECIFICATION.md** - Lines 1631-1700 (D.3.4 specification)
- **PROJECT-ELABORATION.md** - Lines 1296-1300 (D.3 summary)
- **WO-022** - D.3.1 MODEL Schema Design (prerequisite)
- **WO-023** - D.3.2 Resolution Engine (prerequisite)
- **WO-024** - D.3.3 Compilation Pipeline (prerequisite)

---

## Notes

- This is the **FINAL SUBPHASE** of D.3 (MODEL Compiler)
- Completes the full CONFIG → MODEL → VALIDATED MODEL pipeline
- Critical for production readiness (catches errors before deployment)
- Must maintain 100% type safety (mypy --strict)
- All validation logic must be deterministic
- Performance is important (will run on every compilation)

---

## COMPLETION SUMMARY

**Status:** ✅ COMPLETED
**Started:** 2026-02-11
**Completed:** 2026-02-11
**Time Estimated:** 1 week (40h)
**Time Actual:** 3h
**Efficiency Gain:** 92%

### Implementation Results

**Files Created:**
- `src_py/model_builder/validators.py` (650 lines) - Complete validation system
- `tests/unit/model_builder/test_validators.py` (25 tests, 820 lines)

**Quality Metrics:**
- ✅ **Tests:** 177/177 passing (all model_builder tests) in 0.42s
- ✅ **Validator Tests:** 25/25 passing in 0.21s
- ✅ **MyPy:** 0 errors (100% strict compliance on all 5 files)
- ✅ **Coverage:** 94% on validators.py (exceeds 90% target)
- ✅ **Overall Coverage:** 89% (model_builder package)
- ✅ **Documentation:** 100% Google-style docstrings

### Core Features Implemented

1. ✅ **ValidationIssue & ValidationReport** - Complete data models
2. ✅ **ModelValidator Class** - Full validation orchestration
3. ✅ **URL Uniqueness Validation** - Per-language duplicate detection
4. ✅ **Internal Reference Validation** - Broken link detection
5. ✅ **Translation Validation** - Missing URL/hreflang detection
6. ✅ **Schema.org Validation** - JSON-LD structure validation
7. ✅ **Asset Validation** - Missing asset detection
8. ✅ **Navigation Validation** - Structure integrity checks
9. ✅ **Sitemap Validation** - URL consistency verification
10. ✅ **Helper Methods** - Recursive extraction, field analysis

### Acceptance Criteria Status

**Functional Requirements:** 10/10 ✅ COMPLETE
**Quality Requirements:** 6/6 ✅ COMPLETE
**Test Cases:** 12/12 ✅ PASSING

### Architecture Highlights

- **Comprehensive Validation:** 7 validation categories + 3 helper methods
- **Fast Indexing:** O(1) page/URL lookups via indexes
- **Type Safety:** Union types for recursive methods
- **Flexible Reporting:** Severity levels (ERROR/WARNING/INFO)
- **JSON Export:** Full report serialization
- **Filter Methods:** By category, by severity

### Test Coverage Breakdown

- ValidationIssue: 2 tests (creation, to_dict)
- ValidationReport: 9 tests (add, filter, export, counters)
- ModelValidator: 14 tests (initialization, all 7 validators, helpers)
- Total: 25 tests, 94% code coverage

**Phase D.3 (MODEL Compiler) is now COMPLETE!**

---
