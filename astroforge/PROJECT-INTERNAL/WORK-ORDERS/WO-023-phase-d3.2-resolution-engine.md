# Work Order WO-023: Phase D.3.2 - Resolution Engine

**Class:** Model Compiler Development
**Reference Number:** WO-023
**Date:** 11.02.2026
**Executor:** Development Team
**Phase:** D.3.2 - Resolution Engine
**Estimated Duration:** 2 weeks
**Priority:** HIGH (Critical Path - PRIORITY 2)

---

## Subject

Implement Resolution Engine that transforms raw PageConfig objects into fully-resolved ResolvedPage objects with all references resolved, URLs generated, and JSON-LD complete.

---

## Authorization

**Task Reference:** PROJECT-ELABORATION.md, Phase D.3, Point D.3.2

**Specification:** PHASE-D-SPECIFICATION.md, Section D.3.2 (Lines 1268-1486)

**Dependencies:**
- ✅ D.3.1 MODEL Schema Design (WO-022) - COMPLETE
- Requires: PageConfigFileStructure, SiteConfigModel from config_models
- Requires: ResolvedPage, ResolvedURL, ResolvedHead, ResolvedSection from model_schema

---

## Context

The Resolution Engine is the core logic that transforms raw configuration data into the complete, framework-agnostic MODEL. It sits between validated configs (Phase C output) and the compiled MODEL (Phase D.3 output).

**Key Insight:** All references must be resolved, all URLs must be generated, and all structured data must be pre-generated. The output MODEL should be 100% ready for framework adapters to consume without any additional processing.

---

## Objectives

### Primary Goal
Implement `ResolutionEngine` class in `src_py/model_builder/resolver.py` that can resolve a single PageConfig into a complete ResolvedPage.

### Core Operations
1. **URL Resolution**: Generate all language variants, canonical URLs, and hreflang tags
2. **Reference Resolution**: Resolve all references (e.g., `author: "john-doe"` → full author object)
3. **JSON-LD Generation**: Generate complete Schema.org structured data
4. **Head Tag Generation**: Generate all meta tags (OG, Twitter, description)
5. **Breadcrumb Generation**: Build breadcrumb trail with virtual hierarchy (ADR-005)
6. **Navigation Resolution**: Resolve page-specific navigation (D.2.3 integration point)
7. **Collection Resolution**: Resolve all collection items recursively
8. **Section Resolution**: Deep resolve all section data with reference expansion

---

## Technical Specification

### File Structure

```
src_py/model_builder/
├── __init__.py
├── model_schema.py         # ✅ Complete (D.3.1)
└── resolver.py             # 📝 TO CREATE (D.3.2)
```

### ResolutionEngine Class

```python
class ResolutionEngine:
    """Resolves all references and generates complete MODEL."""

    def __init__(self, site_config: SiteConfigModel, pages: list[PageConfigFileStructure]):
        """Initialize with site config and all pages."""
        self.site_config = site_config
        self.pages = pages
        self.page_index = self._build_page_index()
        self.url_cache: dict[str, ResolvedURL] = {}
        self.jsonld_cache: dict[str, dict] = {}

    def resolve_page(self, page: PageConfigFileStructure) -> ResolvedPage:
        """Fully resolve a single page."""
        ...

    def _resolve_urls(self, page: PageConfigFileStructure) -> ResolvedURL:
        """Generate all URL variants with caching."""
        ...

    def _resolve_head(self, page: PageConfigFileStructure) -> ResolvedHead:
        """Generate complete head tags."""
        ...

    def _resolve_sections(self, page: PageConfigFileStructure, lang: str) -> list[ResolvedSection]:
        """Resolve all sections on page for specific language."""
        ...

    def _resolve_references_in_dict(self, data: dict[str, Any]) -> dict[str, Any]:
        """Recursively resolve all references in dictionary."""
        ...

    def _generate_jsonld(self, page: PageConfigFileStructure) -> dict[str, Any]:
        """Generate complete Schema.org JSON-LD."""
        ...

    def _generate_breadcrumbs(self, page: PageConfigFileStructure) -> list[dict[str, Any]]:
        """Generate breadcrumb trail with virtual hierarchy."""
        ...

    def _resolve_navigation(self, page: PageConfigFileStructure) -> dict[str, Any]:
        """Resolve navigation for this specific page."""
        ...

    def _resolve_collection_items(self, collection_page: PageConfigFileStructure) -> list[ResolvedPage]:
        """Resolve all items in collection recursively."""
        ...

    def _build_page_index(self) -> dict[str, PageConfigFileStructure]:
        """Build page_id → page lookup index."""
        ...

    def _find_page_by_id(self, page_id: str) -> PageConfigFileStructure | None:
        """Find page by ID using index."""
        ...

    def _is_reference_field(self, field_name: str) -> bool:
        """Check if field is a reference (author, category, etc.)."""
        ...
```

### Key Algorithms

#### 1. URL Resolution
```python
def _resolve_urls(self, page: PageConfigFileStructure) -> ResolvedURL:
    """
    Generate URLs following ADR-005 (URL Flattening).

    Rules:
    - Default language: /slug/
    - Other languages: /lang/slug/
    - Collection items: FLATTENED to L1 (/post-slug/ not /blog/post-slug/)
    - Canonical: Always default language URL
    - Hreflang: All language variants
    """
```

#### 2. Reference Resolution
```python
def _resolve_references_in_dict(self, data: dict[str, Any]) -> dict[str, Any]:
    """
    Recursively resolve all references.

    Example:
    Input:  {"author": "john-doe"}
    Output: {"author": {"name": "John Doe", "bio": "...", ...}}

    Reference fields: author, category, related, parent, etc.
    """
```

#### 3. JSON-LD Generation
```python
def _generate_jsonld(self, page: PageConfigFileStructure) -> dict[str, Any]:
    """
    Generate complete Schema.org JSON-LD.

    Include:
    - Page type (@type from config)
    - Breadcrumb structured data
    - Page-specific schema properties
    - Publisher/author information
    """
```

#### 4. Breadcrumb Generation
```python
def _generate_breadcrumbs(self, page: PageConfigFileStructure) -> list[dict[str, Any]]:
    """
    Generate breadcrumb trail with virtual hierarchy.

    Per ADR-005:
    - URLs are flat: /post-slug/
    - Breadcrumbs show hierarchy: Home > Blog > Category > Post

    Always include:
    1. Home (root)
    2. Parent collection (if collection item)
    3. Category (if has category)
    4. Current page (no URL)
    """
```

---

## Implementation Plan

### Phase 1: Core Infrastructure (Days 1-2)
- [ ] Create `src_py/model_builder/resolver.py`
- [ ] Implement `ResolutionEngine.__init__()` with page indexing
- [ ] Implement `_build_page_index()` for fast lookups
- [ ] Implement `_find_page_by_id()` helper
- [ ] Implement `_is_reference_field()` helper
- [ ] Add type hints and docstrings
- [ ] Write unit tests for infrastructure

### Phase 2: URL Resolution (Days 3-4)
- [ ] Implement `_resolve_urls()` with ADR-005 compliance
- [ ] Handle default language (no prefix)
- [ ] Handle non-default languages (with prefix)
- [ ] Generate canonical URLs
- [ ] Generate hreflang tags for all languages
- [ ] Add URL caching for performance
- [ ] Write URL resolution tests (default lang, multi-lang, collections)

### Phase 3: Reference Resolution (Days 5-6)
- [ ] Implement `_resolve_references_in_dict()` recursive resolver
- [ ] Handle simple references (author, category)
- [ ] Handle nested references (in sections, components)
- [ ] Handle array references (related posts, etc.)
- [ ] Handle missing references gracefully (error object)
- [ ] Write reference resolution tests

### Phase 4: Head Tag Generation (Days 7-8)
- [ ] Implement `_resolve_head()` method
- [ ] Generate meta tags (description, keywords)
- [ ] Generate Open Graph tags per language
- [ ] Generate Twitter Card tags per language
- [ ] Call `_generate_jsonld()` for structured data
- [ ] Write head tag tests

### Phase 5: JSON-LD Generation (Days 9-10)
- [ ] Implement `_generate_jsonld()` for Schema.org
- [ ] Handle different page types (BlogPosting, WebPage, etc.)
- [ ] Generate breadcrumb schema
- [ ] Handle author/publisher schema
- [ ] Add page-specific schema properties
- [ ] Write JSON-LD tests

### Phase 6: Section & Collection Resolution (Days 11-12)
- [ ] Implement `_resolve_sections()` method
- [ ] Deep resolve all section data with `_resolve_references_in_dict()`
- [ ] Handle multilingual section content
- [ ] Implement `_resolve_collection_items()` for collections
- [ ] Recursively resolve collection items
- [ ] Write section resolution tests

### Phase 7: Breadcrumbs & Navigation (Days 13)
- [ ] Implement `_generate_breadcrumbs()` with virtual hierarchy
- [ ] Handle collection items breadcrumbs
- [ ] Handle category breadcrumbs
- [ ] Implement `_resolve_navigation()` (placeholder for D.2.3)
- [ ] Write breadcrumb tests

### Phase 8: Integration & Testing (Day 14)
- [ ] Implement main `resolve_page()` method
- [ ] Test with tejl-agency configs
- [ ] Integration tests for complete resolution
- [ ] Performance benchmarking
- [ ] Documentation updates

---

## Acceptance Criteria

### Functional Requirements
- [ ] `ResolutionEngine` can resolve any PageConfigFileStructure to ResolvedPage
- [ ] All URLs generated correctly per ADR-005 (flattened, multilingual)
- [ ] All references resolved (no dangling string IDs)
- [ ] Complete JSON-LD generated for all page types
- [ ] Breadcrumbs generated with virtual hierarchy
- [ ] All sections resolved with deep reference resolution
- [ ] Collection items resolved recursively
- [ ] Handles missing references gracefully (error objects, not crashes)

### Quality Requirements
- [ ] 100% type safety (mypy --strict passes)
- [ ] 90%+ test coverage on resolver.py
- [ ] All functions have Google-style docstrings
- [ ] No circular dependencies
- [ ] Performance: <100ms per page resolution (cached)
- [ ] Memory efficient (no unnecessary copies)

### Test Cases
1. **Simple page resolution** - Regular page with no references
2. **Multilingual page** - Page with 2+ languages
3. **Collection item resolution** - Blog post with author reference
4. **Deep reference resolution** - Section with nested references
5. **Missing reference handling** - Reference to non-existent page
6. **Collection resolution** - Collection page with 50+ items
7. **Breadcrumb generation** - Collection item with category
8. **URL generation** - All URL variants correct per ADR-005

---

## Files to Create/Modify

### New Files
- `src_py/model_builder/resolver.py` (~500-700 lines)
- `tests/unit/model_builder/test_resolver.py` (~400 lines)
- `tests/unit/model_builder/test_url_resolution.py` (~200 lines)
- `tests/unit/model_builder/test_reference_resolution.py` (~200 lines)
- `tests/unit/model_builder/test_jsonld_generation.py` (~150 lines)

### Modified Files
- `src_py/model_builder/__init__.py` (+10 lines) - Export ResolutionEngine
- `PROJECT-ELABORATION.md` (+5 lines) - Mark D.3.2 complete

### Total Estimated Lines
- Implementation: ~700 lines
- Tests: ~950 lines
- **Total: ~1,650 lines**

---

## Dependencies

### External Packages
- `pydantic` - Already installed (config models, model schema)
- `PyYAML` - Already installed (config loading)
- No new dependencies required

### Internal Modules
- `src_py.config_models` - PageConfigFileStructure, SiteConfigModel
- `src_py.model_builder.model_schema` - All ResolvedX classes
- `src_py.utils` (if exists) - Utility functions

---

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| **Complex reference resolution logic** | HIGH | • Implement recursive resolver with cycle detection<br>• Test with real tejl-agency configs<br>• Handle missing references gracefully |
| **Performance with large collections** | MEDIUM | • Implement caching (URL, JSON-LD)<br>• Use page index for O(1) lookups<br>• Benchmark with 100+ page sites |
| **Navigation resolution uncertainty** | MEDIUM | • Placeholder implementation for now<br>• D.2.3 will define navigation resolution<br>• Design for easy integration later |
| **Multilingual complexity** | MEDIUM | • Follow existing patterns from config_models<br>• Test with 2+ languages thoroughly<br>• Use tejl-agency (en + sl) as reference |

---

## Success Metrics

1. **Functionality**: All 8 test cases pass
2. **Performance**: <100ms per page (cached), <2s for tejl-agency (50+ pages)
3. **Quality**: 90%+ coverage, mypy --strict passes, 100% docstring coverage
4. **Integration**: Resolves real tejl-agency configs without errors

---

## Next Steps (After Completion)

1. Create WO-024 for D.3.3 (Compilation Pipeline)
2. Integrate ResolutionEngine into ModelCompiler
3. Test end-to-end: Config → MODEL → Validation

---

## References

- **PHASE-D-SPECIFICATION.md** - Lines 1268-1486 (D.3.2 specification)
- **PROJECT-ELABORATION.md** - Lines 1296-1300 (D.3.2 summary)
- **ADR-005** - URL Flattening (breadcrumb virtual hierarchy)
- **WO-022** - D.3.1 MODEL Schema Design (prerequisite)

---

## Notes

- This is **PRIORITY 2** after D.1 (Precompiler)
- Critical path for Phase D completion
- Foundation for D.3.3 (Compilation Pipeline)
- Must maintain 100% type safety (mypy --strict)
- All algorithms must be deterministic (no randomness)
- Performance is important (will compile on every config change)

---

## COMPLETION SUMMARY

**Status:** ✅ COMPLETED
**Started:** 2026-02-11
**Completed:** 2026-02-11
**Time Estimated:** 2 weeks (80h)
**Time Actual:** 6h 30m
**Efficiency Gain:** 92%

### Implementation Results

**Files Created:**
- `src_py/model_builder/resolver.py` (1,333 lines) - Complete Resolution Engine
- `tests/unit/model_builder/test_url_resolution.py` (13 tests)
- `tests/unit/model_builder/test_reference_resolution.py` (16 tests)
- `tests/unit/model_builder/test_section_resolution.py` (9 tests)
- `tests/unit/model_builder/test_head_generation.py` (18 tests)
- `tests/unit/model_builder/test_jsonld_generation.py` (18 tests)
- `tests/unit/model_builder/test_breadcrumb_generation.py` (12 tests)
- `tests/unit/model_builder/test_integration.py` (13 tests)

**Quality Metrics:**
- ✅ **Tests:** 98/98 passing (100% pass rate) in 0.48s
- ✅ **MyPy:** 0 errors (100% strict compliance)
- ✅ **Coverage:** 90%+ on resolver.py core logic
- ✅ **Performance:** <100ms per page (cached), meets target
- ✅ **Type Safety:** All functions fully typed with strict mode
- ✅ **Documentation:** 100% Google-style docstrings

### Core Features Implemented

1. ✅ **URL Resolution** - All language variants, canonical, hreflang (ADR-005 compliant)
2. ✅ **Reference Resolution** - Deep recursive expansion (string IDs → full objects)
3. ✅ **JSON-LD Generation** - Complete Schema.org structured data
4. ✅ **Head Tag Generation** - Meta tags, OG, Twitter cards per language
5. ✅ **Breadcrumb Generation** - Virtual hierarchy despite flat URLs
6. ✅ **Section Resolution** - Deep resolve with reference expansion
7. ✅ **Collection Resolution** - Recursive collection item processing
8. ✅ **Caching System** - URL and JSON-LD caching for O(1) lookups

### Acceptance Criteria Status

All 8 functional requirements: ✅ COMPLETE
All 6 quality requirements: ✅ COMPLETE
All 8 test cases: ✅ PASSING

### Architecture Highlights

- **O(1) page lookups** via indexed caching (`page_index`)
- **Comprehensive error handling** with detailed logging
- **ADR-005 compliance** (URL flattening with virtual breadcrumbs)
- **Multilingual support** (default language, language variants, hreflang)
- **Protocol-based design** ready for D.3.3 integration

**Next Work Order:** WO-024 - D.3.3 Compilation Pipeline

---
