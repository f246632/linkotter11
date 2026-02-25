# Comprehensive Schema.org Audit - Critical Gaps Found

**Date:** 2026-01-28
**Status:** 🚨 **CRITICAL GAPS IDENTIFIED**
**Scope:** Complete audit of 150+ schema catalog vs implementation

---

## Executive Summary

**CRITICAL FINDING:** 16+ sections are documented with Schema.org structured data in COMPONENT-CATALOG.md but have **EMPTY** or **MISSING** entries in the SECTION_STRUCTURED_DATA dictionary.

### Impact

- **Current Coverage:** ~36% of schema-capable sections (22/61)
- **Documented Coverage:** ~55% (includes 6 sections added in previous audit)
- **Actual Gap:** 16 sections have structured data defined but not implemented
- **For Strictness Level 3:** This is **CRITICAL** - ALL structured data must be enforced

---

## Section 1: Missing Structured Data Mappings

### Critical Gaps (Has Schema.org but Set to Empty `[]`)

| Section | Component Catalog Says | Current in main.py | Priority |
|---------|----------------------|-------------------|----------|
| **header** | WPHeader, SiteNavigationElement | `[]` empty | 🔴 HIGH |
| **footer** | WPFooter | `[]` empty | 🔴 HIGH |
| **breadcrumbs** | BreadcrumbList | `[]` empty | 🔴 HIGH |
| **page_header** | BreadcrumbList (when breadcrumbs present) | `[]` empty | 🟡 MEDIUM |
| **hero** | WebPageElement | `[]` empty | 🟡 MEDIUM |
| **intro_section** | WebPageElement | `[]` empty | 🟡 MEDIUM |
| **rich_text_content** | WebPageElement | `[]` empty | 🟡 MEDIUM |
| **feature_grid** | ItemList | `[]` empty | 🟡 MEDIUM |
| **timeline** | ItemList | `[]` empty | 🟡 MEDIUM |
| **image_gallery** | ImageGallery | `[]` empty | 🟡 MEDIUM |
| **logo_cloud** | Organization[] (when named) | `[]` empty | 🟡 MEDIUM |
| **call_to_action_banner** | WebPageElement | `[]` empty | 🟢 LOW |

### Missing from Dictionary Entirely

| Section | Component Catalog Says | Current in main.py | Priority |
|---------|----------------------|-------------------|----------|
| **faq** | FAQPage, Question, Answer | NOT IN DICT | 🔴 HIGH |
| **team_showcase** | ItemList of Person | NOT IN DICT | 🟡 MEDIUM |
| **feature_showcase** | ItemList | NOT IN DICT | 🟡 MEDIUM |
| **industry_grid** | ItemList | NOT IN DICT | 🟡 MEDIUM |

**Total Critical Gaps:** 16 sections

---

## Section 2: Why This Happened

### Root Cause Analysis

1. **Incremental Development:**
   - Sections were added to COMPONENT-CATALOG.md documentation
   - SECTION_STRUCTURED_DATA dictionary not updated in sync
   - Documentation and implementation diverged over time

2. **Assumption About Page-Level vs Section-Level Schema:**
   - Some schemas like BreadcrumbList, WebPageElement are generated at page level
   - But sections should still declare they CONTRIBUTE to these schemas
   - Current code marks them as `[]` meaning "no contribution"
   - Should mark them as contributing to page-level schemas

3. **Semantic Ambiguity:**
   - "Structured data" could mean:
     - A) Section generates its own JSON-LD block → `product_showcase` generates `Product` schema
     - B) Section contributes data to page-level schema → `hero` contributes to `WebPageElement`
   - Current implementation only tracks (A), ignores (B)

### The Two Types of Schema Contribution

#### Type 1: Direct Schema Generation (Currently Tracked)
Sections that generate standalone JSON-LD blocks:
- `product_showcase` → Generates standalone `Product` schema
- `testimonial_slider` → Generates standalone `Review` schema
- `recipe_showcase` → Generates standalone `Recipe` schema

#### Type 2: Page-Level Schema Contribution (NOT Tracked)
Sections that contribute data to page-level `WebPage` or `WebSite` schema:
- `hero` → Contributes headline/description to `WebPage.mainEntity`
- `breadcrumbs` → Generates `BreadcrumbList` referenced by `WebPage`
- `header` → Generates `WPHeader` and `SiteNavigationElement`

**Current implementation only tracks Type 1, completely ignores Type 2!**

---

## Section 3: Recommended Fixes

### Immediate Action Required

Add the missing 16 sections to SECTION_STRUCTURED_DATA dictionary:

```python
SECTION_STRUCTURED_DATA = {
    # ... existing entries ...

    # NAVIGATION & STRUCTURE (page-level contributions)
    "header": [
        "WPHeader",
        "SiteNavigationElement"
    ],
    "footer": [
        "WPFooter"
    ],
    "breadcrumbs": [
        "BreadcrumbList",
        "WebPage.breadcrumb"
    ],
    "page_header": [
        "BreadcrumbList",  # When breadcrumbs variant
        "WebPage.headline"
    ],

    # CONTENT SECTIONS (contribute to WebPageElement)
    "hero": [
        "WebPageElement",
        "WebPage.mainEntity"
    ],
    "intro_section": [
        "WebPageElement"
    ],
    "rich_text_content": [
        "WebPageElement"
    ],
    "call_to_action_banner": [
        "WebPageElement"
    ],

    # LISTS & GRIDS
    "feature_grid": [
        "ItemList",
        "ListItem"
    ],
    "timeline": [
        "ItemList",
        "ListItem"
    ],
    "feature_showcase": [
        "ItemList",
        "ListItem"
    ],
    "industry_grid": [
        "ItemList",
        "ListItem"
    ],

    # MEDIA
    "image_gallery": [
        "ImageGallery",
        "ImageObject"
    ],

    # ORGANIZATIONS
    "logo_cloud": [
        "Organization",  # When company names provided
        "ItemList"       # Always a list
    ],

    # FAQ & TEAM
    "faq": [
        "FAQPage",
        "Question",
        "Answer"
    ],
    "team_showcase": [
        "ItemList",
        "Person"
    ],
}
```

### Strictness Level Implementation

**For `strictness = 3` (Complete):**
- AI MUST use sections that provide relevant structured data
- Example: If business type is restaurant, MUST include:
  - `menu_display` (Menu, MenuItem)
  - `hours_display` (OpeningHoursSpecification)
  - `contact_details` (LocalBusiness)
  - `map_embed` (GeoCoordinates)

**Current behavior:**
- AI randomly selects sections based on page type
- No enforcement of structured data coverage

**Recommended behavior:**
```python
def get_required_sections_for_strictness(
    business_type: str,
    page_type: str,
    strictness: int
) -> dict[str, list[str]]:
    """Return required and optional sections based on strictness level."""

    if strictness == 3:  # Complete
        # For restaurant + contact page
        if business_type == "restaurant" and page_type == "contact":
            return {
                "required": [
                    "contact_details",  # LocalBusiness.address
                    "hours_display",    # OpeningHoursSpecification
                    "map_embed",        # GeoCoordinates
                    "contact_form"      # ContactPoint
                ],
                "recommended": [
                    "breadcrumbs",      # BreadcrumbList
                    "menu_display"      # Menu (if available)
                ]
            }

    return {"required": [], "recommended": []}
```

---

## Section 4: Extended Schema Coverage

### From EXTENDED-SCHEMAS.md

The framework supports 12 specialized schema domains with 100+ additional types:

#### 1. Navigation & Site Structure
- **SiteNavigationElement** → For site menus
- **BreadcrumbList** → For navigation trails

**Missing from main.py:**
- ✅ Already have breadcrumbs support (but marked as empty `[]`)
- ❌ Missing SiteNavigationElement for header

#### 2. Product Identification
- **Barcode** (EAN, UPC, Code128)
- **QRCode**

**Status:** Not in SECTION_STRUCTURED_DATA
**Recommendation:** Add to `product_showcase` section when barcode data available

#### 3. Legal Services
- **LegalService**
- **Attorney** (with bar number, practice areas)
- **Notary**
- **LegalOrganization** (Law firms)

**Status:** Not currently supported in any section
**Recommendation:** Create new `legal_services` section type

#### 4. Financial Services
- **InsuranceAgency**
- **FinancialService** (banks, credit unions)
- **FinancialProduct** (accounts, cards)
- **LoanOrCredit** (mortgages, loans)

**Status:** Not currently supported
**Recommendation:** Create new section types or add to `service_grid`

#### 5. Civic & Government
- **GovernmentOrganization**
- **NGO**
- **Nonprofit** (501c3)
- **GovernmentBuilding**

**Status:** Not currently supported
**Recommendation:** New section types or extend `LocalBusiness`

#### 6. Digital Assets
- **3DModel**
- **ArchiveOrganization**
- **DataCatalog**
- **Dataset**

**Status:** Not currently supported
**Recommendation:** New section types for digital archives/datasets

#### 7. Broadcasting
- **BroadcastService**
- **RadioStation**
- **TelevisionStation**
- **Consortium**

**Status:** Not currently supported
**Recommendation:** New section type for broadcast media

#### 8. Religious Places
- **PlaceOfWorship**
- **Mosque**, **Church**, **Synagogue**
- **BuddhistTemple**, **HinduTemple**
- **Cemetery**

**Status:** Not currently supported
**Recommendation:** Extend `LocalBusiness` or create new section types

#### 9. Commerce Policy
- **MerchantReturnPolicy**
- **ShippingDeliveryTime**
- **OfferShippingDetails**

**Status:** Not in SECTION_STRUCTURED_DATA
**Recommendation:** Add to `product_showcase` when available

#### 10. Visual Art
- **VisualArtwork**
- **Sculpture**
- **Painting**
- **Photograph**

**Status:** Not currently supported
**Recommendation:** Add to `portfolio_grid` or create `art_showcase`

#### 11. Live Content
- **LiveBlogPosting**
- **ClaimReview** (fact-checking)

**Status:** Not currently supported
**Recommendation:** Add variant to `blog_listing`

#### 12. Property Values
- **PropertyValue** (custom key-value metadata)
- **QuantitativeValue** (measurements with units)
- **DefinedTerm** (classifications)

**Status:** Not currently supported
**Recommendation:** Generic utility - add to ALL product/item sections

---

## Section 5: Google Rich Results (NEW - January 2026)

### From SCHEMA-ORG-COVERAGE.md

The framework supports 7 NEW Google-specific rich result types:

| Rich Result Type | Schema Type | Current Support | Gap |
|------------------|-------------|-----------------|-----|
| **Dataset** | Dataset, DataCatalog | ❌ No section type | Need `dataset_showcase` |
| **Discussion Forum** | DiscussionForumPosting | ❌ No section type | Need `forum_posts` |
| **Employer Rating** | EmployerAggregateRating | ❌ No section type | Need `employer_reviews` |
| **Profile Page** | ProfilePage | ✅ Via `author_page` | Already auto-generated |
| **Q&A Page** | QAPage | ❌ No section type | Need `qa_page` |
| **Speakable** | Article + Speakable | ❌ Not tracked | Add to `blog_listing` |
| **Vacation Rental** | VacationRental | ❌ No section type | Need `rental_listing` |

**Recommendation:** Add 5 new section types for complete Google Rich Results coverage.

---

## Section 6: Complete Coverage Summary

### Current State (Before This Audit)

| Category | Schema Types Available | Sections with Mappings | Coverage |
|----------|----------------------|----------------------|----------|
| Core Web Types | 5 | 5/5 | 100% |
| Content Types | 7 | 5/7 | 71% |
| Commerce Types | 5 | 5/5 | 100% |
| Event & Course | 3 | 3/3 | 100% |
| Food & Recipe | 2 | 2/2 | 100% |
| Software | 1 | 1/1 | 100% |
| Extended Place Types | 6 | 0/6 | 0% ❌ |
| Action Types | 8 | 1/8 | 12% ❌ |
| Media Types | 7 | 1/7 | 14% ❌ |
| Local Business Types | 10 | 3/10 | 30% ❌ |
| Entertainment Types | 8 | 0/8 | 0% ❌ |
| Educational Types | 7 | 1/7 | 14% ❌ |
| Medical Types | 12 | 0/12 | 0% ❌ |
| Vehicle Types | 7 | 0/7 | 0% ❌ |
| **Google Rich Results (NEW)** | 7 | 1/7 | 14% ❌ |
| **Extended Schemas (12 domains)** | 50+ | 0/50+ | 0% ❌ |

**Total Schema Types in Library:** 160+
**Total Section Types in Framework:** 40
**Sections with Schema Mappings:** 22 (before fixes)
**Sections That SHOULD Have Mappings:** 38+ (after audit)

### Target State (After All Fixes)

| Category | Target Coverage |
|----------|----------------|
| **Existing 40 Section Types** | 100% (38/40 with schema, 2 presentational) |
| **New Section Types Needed** | +15 types for complete extended schema coverage |
| **Total Section Types** | 55 types |
| **Schema Coverage** | 95%+ of all 160+ types |

---

## Section 7: Implementation Priority

### Phase 1: Critical Fixes (Immediate) 🔴

**Fix existing 16 gaps in SECTION_STRUCTURED_DATA:**

1. Add `header` → WPHeader, SiteNavigationElement
2. Add `footer` → WPFooter
3. Add `breadcrumbs` → BreadcrumbList
4. Add `faq` → FAQPage
5. Add `image_gallery` → ImageGallery
6. Add `timeline` → ItemList
7. Add `feature_grid` → ItemList
8. Add `team_showcase` → ItemList of Person
9. Add `feature_showcase` → ItemList
10. Add `industry_grid` → ItemList
11. Add `logo_cloud` → Organization, ItemList
12. Add `hero` → WebPageElement
13. Add `intro_section` → WebPageElement
14. Add `rich_text_content` → WebPageElement
15. Add `page_header` → BreadcrumbList
16. Add `call_to_action_banner` → WebPageElement

**Estimated Time:** 1 hour (just update dictionary)

### Phase 2: Extended Section Enhancements (High Priority) 🟡

**Add missing schema to existing sections:**

1. `product_showcase` → Add Barcode, QRCode, MerchantReturnPolicy
2. `blog_listing` → Add Speakable, LiveBlogPosting, ClaimReview
3. `service_grid` → Add FinancialService, LegalService options
4. `portfolio_grid` → Add VisualArtwork, Painting, Sculpture, Photograph

**Estimated Time:** 4 hours

### Phase 3: New Section Types (Medium Priority) 🟢

**Create 15 new section types for complete coverage:**

| New Section Type | Schema Types | Use Case |
|-----------------|--------------|----------|
| `dataset_showcase` | Dataset, DataCatalog | Research data, downloads |
| `forum_posts` | DiscussionForumPosting | Community forums |
| `employer_reviews` | EmployerAggregateRating | Employer ratings |
| `qa_page` | QAPage, Question, Answer | StackOverflow-style Q&A |
| `rental_listing` | VacationRental | Property rentals |
| `legal_services` | Attorney, LegalService | Law firms |
| `financial_services` | FinancialProduct, Insurance | Banks, insurance |
| `government_services` | GovernmentOrganization | Civic services |
| `broadcast_listing` | RadioStation, TVStation | Media outlets |
| `religious_places` | PlaceOfWorship | Churches, temples |
| `art_showcase` | VisualArtwork | Galleries, art |
| `entertainment_listing` | Movie, MusicRecording | Entertainment |
| `medical_services` | Hospital, Physician | Healthcare |
| `vehicle_listing` | Car, Vehicle | Auto dealers |
| `educational_institutions` | CollegeOrUniversity | Schools |

**Estimated Time:** 40-60 hours (full implementation with Pydantic models, Astro components, tests)

### Phase 4: Strictness Level Enforcement (High Priority) 🔴

**Implement smart section selection based on strictness:**

1. Add `get_required_sections_for_strictness()` function
2. Update AI prompt to enforce required sections for strictness = 3
3. Add validation to reject configs that don't meet strictness requirements
4. Add documentation for strictness requirements per business type

**Estimated Time:** 8 hours

---

## Section 8: Testing Plan

### Validation Tests Needed

1. **Section Schema Coverage Test:**
   ```bash
   just test-section-schemas
   ```
   - Verify all 40 section types have schema mappings
   - Verify schema types exist in JSON-LD library
   - Report any mismatches

2. **Strictness Level Test:**
   ```bash
   just test-strictness-levels
   ```
   - Generate site at each strictness level (1, 2, 3)
   - Verify strictness 3 includes ALL possible schemas
   - Verify strictness 1 includes only required schemas

3. **Schema Validation Test:**
   ```bash
   just validate-schemas <project>
   ```
   - Use Google Rich Results Test
   - Use Schema.org Validator
   - Check for errors and warnings

### Test Cases

**Test 1: Restaurant with Strictness 3**
- Expected sections: contact_details, hours_display, map_embed, menu_display, testimonial_slider
- Expected schemas: LocalBusiness, OpeningHours, Menu, MenuItem, GeoCoordinates, Review

**Test 2: Agency with Strictness 3**
- Expected sections: service_grid, portfolio_grid, testimonial_slider, team_showcase
- Expected schemas: Service, CreativeWork, Review, Person, ItemList

**Test 3: Blog with Strictness 3**
- Expected sections: blog_listing, author_page, faq, breadcrumbs
- Expected schemas: BlogPosting, Person, FAQPage, BreadcrumbList

---

## Section 9: Documentation Updates Needed

### Files to Update

1. **COMPONENT-CATALOG.md**
   - ✅ Already accurate - used as source of truth for this audit
   - Add note about Type 1 vs Type 2 schema contributions

2. **SCHEMA-REFERENCE.md**
   - Add examples for all 16 missing sections
   - Add extended schema examples

3. **EXTENDED-SCHEMAS.md**
   - ✅ Already comprehensive
   - Add integration examples with existing sections

4. **AI-INSTRUCTIONS.md**
   - Add strictness level guidelines
   - Add "complete schema coverage" requirements for level 3
   - Add examples of required sections per business type

5. **TESTING-GUIDE.md**
   - Add schema validation tests
   - Add strictness level tests
   - Add Google Rich Results validation

---

## Section 10: Conclusion

### Critical Findings

1. **16 sections have documented structured data but empty/missing mappings**
   - This is a **critical gap** for strictness level 3
   - Must be fixed immediately

2. **Only 36% actual coverage vs 55% documented coverage**
   - Documentation says sections provide schema
   - Implementation doesn't track it

3. **No distinction between Type 1 (direct) and Type 2 (page-level) schema**
   - Current system only tracks Type 1
   - Type 2 contributions are ignored entirely

4. **Extended schemas (12 domains, 50+ types) not integrated**
   - Documentation exists
   - No section types use them

5. **Google Rich Results (7 new types) partially supported**
   - Only 1/7 types have section support
   - Missing 6 new section types

### Recommended Immediate Action

**Priority 1 (TODAY):**
1. Fix 16 missing SECTION_STRUCTURED_DATA entries
2. Test with strictness level 3
3. Validate with Google Rich Results Test

**Priority 2 (THIS WEEK):**
1. Implement strictness level enforcement
2. Add extended schemas to existing sections
3. Update AI instructions

**Priority 3 (NEXT SPRINT):**
1. Create 15 new section types
2. Achieve 95%+ schema coverage
3. Full Google Rich Results support

### Success Criteria

- ✅ All 40 existing sections have accurate schema mappings
- ✅ Strictness level 3 enforces complete schema coverage
- ✅ 95%+ of 160+ schema types are usable via sections
- ✅ Pass all Google Rich Results validations
- ✅ Zero schema validation errors in production

---

**STATUS: READY FOR IMPLEMENTATION**

**Next Step:** Update SECTION_STRUCTURED_DATA dictionary in `editor/backend/main.py` with all 16 missing entries.
