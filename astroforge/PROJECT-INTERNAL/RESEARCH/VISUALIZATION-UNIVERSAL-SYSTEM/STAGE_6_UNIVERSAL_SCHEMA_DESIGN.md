# Stage 6: Universal Schema Design - Complete Architectural Specification

**Date:** 2026-02-12
**Research Stage:** 6 of N
**Status:** COMPLETE
**Depends On:** Stages 1-5 findings

---

## Executive Summary

This document provides the complete architectural design for a **universal field extraction system** that replaces the current hardcoded, per-section-type extraction logic in the ASTROFORGE Config Canvas dashboard. The current system handles only 10 of 51 section types (19.6% coverage) with a 224-line if/elif chain. The proposed universal system handles **100% of section types** with approximately 250 lines of generic, schema-agnostic code, while simultaneously **removing 437 lines** of redundant extraction logic.

**Key Metrics:**

| Metric | Current | Proposed | Improvement |
|--------|---------|----------|-------------|
| Section type coverage (components) | 10/51 (19.6%) | 51/51 (100%) | +41 types |
| Lines of extraction code | ~750 | ~340 | -437 lines (58% reduction) |
| Extraction functions | 5 (divergent) | 6 (unified) | Single pipeline |
| YAML pattern handling | 2 of 4 | 4 of 4 | +2 patterns |
| Data redundancy | High (fields + components overlap) | Zero | Eliminated |
| Maintenance cost per new section | Manual code change | Zero | Fully automatic |

---

## Table of Contents

1. [Problem Inventory](#1-problem-inventory)
2. [Core Algorithms](#2-core-algorithms)
3. [Unified Extraction Pipeline](#3-unified-extraction-pipeline)
4. [Refactored Caller Functions](#4-refactored-caller-functions)
5. [Data Flow Diagram](#5-data-flow-diagram)
6. [Frontend Changes](#6-frontend-changes)
7. [Edge Cases](#7-edge-cases)
8. [Implementation Plan](#8-implementation-plan)
9. [Validation Strategy](#9-validation-strategy)
10. [Backward Compatibility](#10-backward-compatibility)
11. [Performance Considerations](#11-performance-considerations)

---

## 1. Problem Inventory

### P1: Hardcoded Component Extraction [CRITICAL]

**Location:** `editor/backend/main.py` lines 218-442

The `extract_components_from_section()` function uses a 224-line if/elif chain with 10 hardcoded handlers:

| Handler | Array Key | Name Key | Component Type |
|---------|-----------|----------|----------------|
| feature_grid | features | name | feature |
| testimonial_slider | testimonials | author.name | testimonial |
| stats_counter | stats | label | stat |
| pricing_cards | tiers | name | pricing_tier |
| menu_display | menu_sections | category | menu_section |
| accordion | accordion_items | question | accordion_item |
| tabs | tab_items | label | tab_item |
| timeline | timeline_events | title | timeline_event |
| team_grid | team_members | name | team_member |
| portfolio_grid | portfolio_items | title | portfolio_item |

**Impact:** 41 of 51 formal section types (80.4%) have ZERO component extraction. Sections like `service_grid`, `software_showcase`, `event_listing`, `course_listing`, `faq`, `product_showcase`, `book_showcase`, `job_listing`, and many others produce no components at all, even though they contain arrays of structured items in the YAML.

### P2: Redundant Data in Fields and Components [HIGH]

**Location:** `editor/backend/main.py` lines 899-931

The `extract_all_fields()` inner function flattens arrays of dicts into fields like `features_count: 4`, `features_1: "SEO"`, `features_2: "Web"`. When `extract_components_from_section()` ALSO extracts these same items as components, the data appears in TWO places: once as flattened field keys and once as expandable component nodes.

### P3: Inconsistent Extraction Across Page Types [HIGH]

**Location:** `editor/backend/main.py` lines 849-1413

Three different extraction functions use three different extraction strategies:

| Function | Field Extraction | Component Extraction |
|----------|-----------------|---------------------|
| `extract_page_sections()` | `extract_all_fields()` (recursive, comprehensive) | `extract_components_from_section()` (hardcoded) |
| `extract_collection_page_sections()` | Hardcoded: only heading + text | `extract_components_from_section()` (hardcoded) |
| `extract_collection_item_sections()` | Hardcoded: title, slug, excerpt, tags, author | `extract_components_from_section()` (hardcoded) |

Collection pages and collection items show far fewer fields than regular pages, despite containing the same section structures.

### P4: Flat-Structure Pages Invisible [HIGH]

Pages like `faq.yaml` that use a flat structure (no `sections` array; content keys directly under language key) are not parsed properly. The `extract_page_sections()` function only looks for a `sections` key under language data, completely missing inline content structures.

**Example (faq.yaml):**
```yaml
hr:
  seo: { title: "FAQ", description: "..." }
  hero:                    # <-- This dict is NOT detected
    title: "FAQ"
    subtitle: "Find answers..."
  faq_items:               # <-- This array is NOT detected
    - question: "How long?"
      answer: "3-6 months..."
```

### P5: Poor Item Name Fallback [MEDIUM]

`extract_all_fields()` uses `item.get("title") or item.get("name") or item.get("label") or f"Item {idx+1}"` as display name. Items with other name patterns (`question`, `category`, `author_name`, `slug`) fall through to "Item 1", "Item 2", etc.

### P6: Metadata Reading Inconsistency [MEDIUM]

Tags, salesFunnelId, and salesFunnelLevel are read from different locations in different extractors:
- `extract_page_sections`: reads from `section` (correct for content-wrapper pattern)
- `extract_collection_page_sections`: reads from `section_content` (misses section-level metadata)
- `extract_components_from_section`: reads from individual items (correct for components)

### P7: Missing salesFunnelLevel Display [LOW]

salesFunnelLevel is extracted in the backend but not displayed in the frontend. Already documented in Stage 4 research with implementation code ready.

---

## 2. Core Algorithms

The universal system replaces all hardcoded extraction with THREE generic algorithms plus two helpers.

### Algorithm A: Universal Field Extractor

```python
def extract_fields_universal(data: dict, skip_keys: set[str] | None = None) -> dict:
    """Extract ALL scalar and simple fields from any dict.

    Rules:
    1. Strings, numbers, booleans, None -> include directly (truncate strings at 200 chars)
    2. Dicts -> recurse with prefix (key_subkey)
    3. Lists of primitives -> pass through as-is
    4. Lists of dicts -> emit count ONLY (handled by Component Detector)
    5. Skip structural keys (type, id, content)

    This function replaces:
    - The inner extract_all_fields() in extract_page_sections()
    - The hardcoded field extraction in extract_collection_page_sections()
    - The hardcoded field extraction in extract_collection_item_sections()
    """
    STRUCTURAL_KEYS = {"type", "id", "content"}
    skip = (skip_keys or set()) | STRUCTURAL_KEYS
    result = {}

    for key, value in data.items():
        if key in skip:
            continue

        if isinstance(value, str):
            result[key] = value[:200]
        elif isinstance(value, int | float | bool) or value is None:
            result[key] = value
        elif isinstance(value, list):
            if len(value) == 0:
                result[f"{key}_count"] = 0
            elif isinstance(value[0], dict):
                # Array of objects -> Component Detector handles these
                result[f"{key}_count"] = len(value)
            else:
                # Array of primitives (strings, numbers)
                result[key] = value
        elif isinstance(value, dict):
            nested = extract_fields_universal(value, skip_keys=set())
            for nk, nv in nested.items():
                result[f"{key}_{nk}"] = nv

    return result
```

**KEY CHANGE:** Lists of dicts are NO LONGER flattened into `features_1`, `features_2` field keys. They emit only `features_count` and become components instead. This eliminates the P2 redundancy problem entirely.

### Algorithm B: Universal Component Detector

```python
def detect_components_universal(
    section_type: str,
    section_data: dict,
    lang_code: str,
) -> list[dict[str, Any]]:
    """Auto-detect arrays of objects and create components.

    Algorithm:
    1. Scan all values in section_data
    2. If value is list[dict] with len > 0 -> treat as component array
    3. For each item in array:
       a. Resolve display name via NAME_KEYS priority
       b. Extract all scalar fields
       c. Extract metadata (tags, salesFunnelId, salesFunnelLevel)
       d. Build component dict
    4. Return all components found

    This replaces the entire 224-line extract_components_from_section()
    with ~40 lines of universal code.
    """
    SKIP_KEYS = {"type", "id", "content", "variant", "style_config",
                 "tags", "salesFunnelLevel", "salesFunnelId"}
    components = []

    for array_key, array_value in section_data.items():
        if array_key in SKIP_KEYS:
            continue
        if not isinstance(array_value, list) or len(array_value) == 0:
            continue
        if not isinstance(array_value[0], dict):
            continue

        # This is a component array
        component_type = _singularize(array_key)

        for idx, item in enumerate(array_value[:20]):  # Cap at 20 items
            if not isinstance(item, dict):
                continue

            display_name = resolve_display_name(item, idx, component_type)
            item_fields = extract_fields_universal(
                item, skip_keys={"tags", "salesFunnelId", "salesFunnelLevel"}
            )

            components.append({
                "id": f"{component_type}-{idx}",
                "name": display_name,
                "type": component_type,
                "source_key": array_key,
                "fields": item_fields,
                "tags": item.get("tags", []),
                "salesFunnelId": item.get("salesFunnelId", ""),
                "salesFunnelLevel": item.get("salesFunnelLevel"),
            })

    return components
```

### Algorithm C: Universal Name Resolver

```python
NAME_KEYS = [
    "name", "title", "label", "headline", "question",
    "category", "author_name", "slug", "text",
]


def resolve_display_name(item: dict, idx: int, component_type: str) -> str:
    """Find the best display name for any dict item.

    Priority:
    1. Check NAME_KEYS in order
    2. For nested author objects: check author.name
    3. Fallback: first non-empty string value in dict
    4. Last resort: "{ComponentType} {idx+1}"
    """
    for key in NAME_KEYS:
        val = item.get(key)
        if val and isinstance(val, str):
            return val[:100]

    # Nested author pattern (testimonials)
    author = item.get("author")
    if isinstance(author, dict):
        for key in NAME_KEYS:
            val = author.get(key)
            if val and isinstance(val, str):
                return val[:100]

    # Fallback: first non-empty string value
    for val in item.values():
        if isinstance(val, str) and val.strip():
            return val[:100]

    # Last resort
    return f"{component_type.replace('_', ' ').title()} {idx + 1}"
```

### Helper: Singularize Array Keys

```python
def _singularize(key: str) -> str:
    """Convert plural array keys to singular component types.

    Examples:
        features -> feature
        testimonials -> testimonial
        faq_items -> faq_item
        menu_sections -> menu_section
        steps -> step
        categories -> category
    """
    if key.endswith("_items") or key.endswith("_sections"):
        return key[:-1]  # faq_items -> faq_item, menu_sections -> menu_section
    if key.endswith("ies"):
        return key[:-3] + "y"  # categories -> category
    if key.endswith("ses") or key.endswith("xes"):
        return key[:-2]  # classes -> class
    if key.endswith("s") and not key.endswith("ss"):
        return key[:-1]  # features -> feature
    return key
```

---

## 3. Unified Extraction Pipeline

### Current State: 3 Divergent Functions

```
extract_page_sections()            -> extract_all_fields() + extract_components_from_section()
extract_collection_page_sections() -> hardcoded heading/text + extract_components_from_section()
extract_collection_item_sections() -> hardcoded title/slug/excerpt + extract_components_from_section()
```

### New State: 1 Universal Function + 1 Helper

```python
def extract_sections_universal(
    lang_data: dict,
    lang_code: str,
    context: str = "page",
) -> list[dict[str, Any]]:
    """Universal section extractor for ANY page type.

    Handles all 4 YAML patterns:
      A) sections array with content wrapper
      B) sections array with direct fields
      C) flat structure (no sections array)
      D) collection metadata + sections

    Args:
        lang_data: Language-specific data dict (e.g., page_data["hr"])
        lang_code: Language code ("hr", "en", etc.)
        context: Page context ("page", "collection_page", "collection_item")

    Returns:
        List of section dicts ready for visualization
    """
    sections = []

    # --- STEP 1: Extract SEO section ---
    if "seo" in lang_data:
        seo = lang_data["seo"]
        sections.append({
            "id": f"seo-{lang_code}",
            "title": f"SEO META ({lang_code.upper()})",
            "color": "#FFB84D",
            "type": "seo",
            "fields": {"language": lang_code.upper(), **extract_fields_universal(seo)},
            "structured_data": [],
        })

    # --- STEP 2: Extract sections array (Patterns A & B) ---
    if "sections" in lang_data and isinstance(lang_data["sections"], list):
        for section in lang_data["sections"]:
            if not isinstance(section, dict):
                continue
            sections.append(_build_section_dict(section, lang_code))

    # --- STEP 3: Handle flat structure (Pattern C) ---
    KNOWN_STRUCTURAL = {"seo", "slug", "sections", "navigation",
                        "title", "excerpt", "author", "tags"}

    for key, value in lang_data.items():
        if key in KNOWN_STRUCTURAL:
            continue

        if isinstance(value, dict):
            # Inline section-like object (e.g., "hero" in faq.yaml)
            sections.append({
                "id": f"{key}-{lang_code}",
                "title": f"{key.upper().replace('_', ' ')} ({lang_code.upper()})",
                "color": get_section_color(key),
                "type": key,
                "fields": {"language": lang_code.upper(),
                           **extract_fields_universal(value)},
                "tags": value.get("tags", []),
                "salesFunnelId": value.get("salesFunnelId", ""),
                "salesFunnelLevel": value.get("salesFunnelLevel"),
                "structured_data": get_structured_data_for_section(key),
                "components": detect_components_universal(key, value, lang_code),
            })

        elif isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
            # Flat array of items (e.g., "faq_items" in faq.yaml)
            section_type = key.replace("_items", "").replace("_list", "")
            components = []
            for idx, item in enumerate(value[:20]):
                if isinstance(item, dict):
                    components.append({
                        "id": f"{_singularize(key)}-{idx}",
                        "name": resolve_display_name(item, idx, _singularize(key)),
                        "type": _singularize(key),
                        "source_key": key,
                        "fields": extract_fields_universal(item),
                        "tags": item.get("tags", []),
                        "salesFunnelId": item.get("salesFunnelId", ""),
                        "salesFunnelLevel": item.get("salesFunnelLevel"),
                    })

            sections.append({
                "id": f"{key}-{lang_code}",
                "title": f"{key.upper().replace('_', ' ')} ({lang_code.upper()})",
                "color": get_section_color(section_type),
                "type": section_type,
                "fields": {"language": lang_code.upper(),
                           f"{key}_count": len(value)},
                "tags": [],
                "salesFunnelId": "",
                "salesFunnelLevel": None,
                "structured_data": get_structured_data_for_section(section_type),
                "components": components,
            })

    return sections


def _build_section_dict(section: dict, lang_code: str) -> dict:
    """Build a standard section dict from a YAML section entry.

    Handles both Pattern A (content wrapper) and Pattern B (direct fields).
    """
    section_type = section.get("type", "unknown")
    section_id = section.get("id", f"{section_type}-{lang_code}")

    # Determine data source: content wrapper or direct
    section_data = section.get("content", section)

    # Extract fields (scalars + counts only, no array flattening)
    fields = {"language": lang_code.upper()}
    fields.update(extract_fields_universal(section_data))

    # Extract components (auto-detect arrays of objects)
    components = detect_components_universal(section_type, section_data, lang_code)

    # Cascading metadata read (section level first, then content level)
    tags = section.get("tags") or section_data.get("tags", [])
    funnel_id = section.get("salesFunnelId") or section_data.get("salesFunnelId", "")
    funnel_level = section.get("salesFunnelLevel") or section_data.get("salesFunnelLevel")

    return {
        "id": section_id,
        "title": section_type.upper().replace("_", " "),
        "color": get_section_color(section_type),
        "type": section_type,
        "fields": fields,
        "tags": tags if isinstance(tags, list) else [],
        "salesFunnelId": funnel_id if isinstance(funnel_id, str) else "",
        "salesFunnelLevel": funnel_level,
        "structured_data": get_structured_data_for_section(section_type),
        "components": components,
    }
```

---

## 4. Refactored Caller Functions

### 4a. extract_page_sections() -- Simplified

```python
def extract_page_sections(page_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract visual sections from page YAML data (ALL page types)."""
    sections = []
    PAGE_META_KEYS = {"page_id", "is_home", "tags", "schema_type", "is_conversion_page"}

    for key, value in page_data.items():
        if key in PAGE_META_KEYS or not isinstance(value, dict):
            continue
        sections.extend(extract_sections_universal(value, key, context="page"))

    return sections
```

**Reduction:** ~110 lines -> ~10 lines

### 4b. extract_collection_page_sections() -- Simplified

```python
def extract_collection_page_sections(page_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract visual sections from collection page."""
    sections = []

    # Collection metadata (page-level, stays specific)
    sections.append({
        "id": "collection_meta",
        "title": "COLLECTION METADATA",
        "color": "#ED8936",
        "type": "collection_meta",
        "fields": {
            "collection_type": page_data.get("collection_type", ""),
            "schema_type": page_data.get("schema_type", ""),
        },
        "structured_data": [],
    })

    # Categories (if present)
    if "categories" in page_data:
        categories = page_data["categories"]
        sections.append({
            "id": "categories",
            "title": "CATEGORIES",
            "color": "#48BB78",
            "type": "categories",
            "fields": {
                "count": len(categories),
                "categories": ", ".join([cat.get("id", "") for cat in categories]),
            },
            "structured_data": [],
        })

    # Pagination (if present)
    if "pagination" in page_data:
        pagination = page_data["pagination"]
        sections.append({
            "id": "pagination",
            "title": "PAGINATION",
            "color": "#4299E1",
            "type": "pagination",
            "fields": {
                "enabled": pagination.get("enabled", False),
                "items_per_page": pagination.get("items_per_page", "N/A"),
            },
            "structured_data": [],
        })

    # Language-specific content -> USE UNIVERSAL EXTRACTOR
    COLLECTION_META_KEYS = {
        "page_id", "collection_type", "schema_type", "categories",
        "pagination", "generate_listing", "url_config", "item_layout",
        "listing_layout", "category_layout", "default_author",
        "breadcrumb_labels",
    }

    for key, value in page_data.items():
        if key in COLLECTION_META_KEYS or not isinstance(value, dict):
            continue
        sections.extend(
            extract_sections_universal(value, key, context="collection_page")
        )

    return sections
```

**Reduction:** ~110 lines -> ~50 lines (metadata handling is page-type-specific and stays)

### 4c. extract_collection_item_sections() -- Simplified

```python
def extract_collection_item_sections(
    item_data: dict[str, Any], collection_name: str
) -> list[dict[str, Any]]:
    """Extract visual sections from collection item."""
    sections = []

    # Item metadata (all non-dict fields at top level)
    metadata_fields = extract_fields_universal(
        {k: v for k, v in item_data.items()
         if not isinstance(v, dict) and k not in ("page_id",)}
    )
    sections.append({
        "id": "item_meta",
        "title": f"{collection_name.upper()} ITEM METADATA",
        "color": "#ED8936",
        "type": "item_meta",
        "fields": metadata_fields,
        "structured_data": [],
    })

    # Language-specific content -> USE UNIVERSAL EXTRACTOR
    ITEM_META_KEYS = {
        "date_published", "date_modified", "post_type",
        "is_featured", "is_draft", "category_id",
    }

    for key, value in item_data.items():
        if key in ITEM_META_KEYS or not isinstance(value, dict):
            continue
        sections.extend(
            extract_sections_universal(value, key, context="collection_item")
        )

    return sections
```

**Reduction:** ~80 lines -> ~30 lines

### 4d. Functions to DELETE

| Function | Lines | Reason |
|----------|-------|--------|
| `extract_components_from_section()` | 224 | Replaced by `detect_components_universal()` |
| Inner `extract_all_fields()` | 33 | Replaced by `extract_fields_universal()` |

---

## 5. Data Flow Diagram

```
YAML File (any of 4 patterns)
    |
    v
page_data dict
    |
    +-- page_id, is_home, tags, schema_type     --> PAGE METADATA (unchanged)
    |
    +-- lang_code: {lang_data}                  --> Per-language processing
        |
        v
    extract_sections_universal(lang_data, lang_code)
        |
        +-- STEP 1: seo key present?
        |   yes --> SEO section with extract_fields_universal(seo)
        |
        +-- STEP 2: sections array present?
        |   yes --> for each section entry:
        |       |
        |       +-- _build_section_dict(section, lang_code)
        |           |
        |           +-- section.get("content", section) --> section_data
        |           |
        |           +-- extract_fields_universal(section_data)
        |           |   --> fields dict (scalars + counts, NO array flattening)
        |           |
        |           +-- detect_components_universal(section_type, section_data)
        |           |   |
        |           |   +-- for each list[dict] value found:
        |           |       +-- _singularize(key) --> component_type
        |           |       +-- resolve_display_name(item) --> display name
        |           |       +-- extract_fields_universal(item) --> component fields
        |           |       +-- read tags/salesFunnelId/salesFunnelLevel
        |           |
        |           +-- cascading metadata read:
        |               tags: section.get("tags") || section_data.get("tags")
        |               salesFunnelId: same cascading
        |               salesFunnelLevel: same cascading
        |
        +-- STEP 3: flat content keys present?
            |
            +-- dict values --> inline sections (e.g., hero in faq.yaml)
            |   +-- extract_fields_universal + detect_components_universal
            |
            +-- list[dict] values --> synthetic sections with components
                +-- each item becomes a component via resolve_display_name
```

---

## 6. Frontend Changes

### 6a. Core Rendering: NO Changes Needed

The existing frontend code is already universal:
- `renderFieldValue()` handles ANY type recursively (strings, numbers, arrays, objects)
- `createSectionBlock()` renders fields from `section.fields` generically
- `createComponentNode()` renders `component.fields` generically
- Metadata badges (tags, salesFunnelId, structured_data) render from section/component properties

**The frontend is NOT the bottleneck.** All problems are in the backend extraction.

### 6b. Minor Frontend Enhancements

**Enhancement 1: salesFunnelLevel display (P1 priority)**

Already documented in Stage 4. Combine with salesFunnelId badge:

```javascript
// In createSectionBlock() and createComponentNode():
let funnelText = `${section.salesFunnelId}`;
if (section.salesFunnelLevel) {
    funnelText += ` (${section.salesFunnelLevel})`;
}
funnelBadge.textContent = funnelText;
```

**Enhancement 2: Universal component colors (P2 priority)**

Replace hardcoded `componentColors` map (lines 1108-1119) with hash-based color:

```javascript
function getComponentColor(type) {
    const PALETTE = [
        '#2ecc71', '#9b59b6', '#f39c12', '#e74c3c',
        '#3498db', '#1abc9c', '#34495e', '#e67e22',
        '#27ae60', '#8e44ad', '#2980b9', '#c0392b',
    ];
    let hash = 0;
    for (let i = 0; i < type.length; i++) {
        hash = ((hash << 5) - hash) + type.charCodeAt(i);
        hash = hash & hash;
    }
    return PALETTE[Math.abs(hash) % PALETTE.length];
}
```

**Enhancement 3: source_key badge on components (P2 priority)**

Show which YAML key the component came from. Adds data provenance:

```javascript
if (component.source_key) {
    const sourceBadge = document.createElement('span');
    sourceBadge.style.cssText = `/* subtle gray badge */`;
    sourceBadge.textContent = component.source_key;
    metadata.appendChild(sourceBadge);
}
```

---

## 7. Edge Cases

| # | Edge Case | How Universal System Handles It |
|---|-----------|-------------------------------|
| 1 | Empty sections array | STEP 2 iterates empty list, produces nothing |
| 2 | No sections key (flat page) | STEP 3 detects inline dicts/arrays |
| 3 | Empty list values | `extract_fields_universal` -> `key_count: 0` |
| 4 | Nested dicts (cta, price) | `extract_fields_universal` recurses: `cta_text`, `price_amount` |
| 5 | Circular references | Frontend `renderFieldValue` already has `seen` set |
| 6 | Very long strings | Truncated at 200 chars in `extract_fields_universal` |
| 7 | Mixed list (dicts + primitives) | First-item check: `isinstance(value[0], dict)` |
| 8 | Content wrapper missing | `section.get("content", section)` fallback |
| 9 | Tags at section AND content level | Cascading: `section.get()` then `section_data.get()` |
| 10 | Unknown section type | `get_section_color` falls back to "default" |
| 11 | Deeply nested objects | Recursion with prefix (`key_subkey_subsubkey`) |
| 12 | Boolean values | Passed through as-is |
| 13 | Numeric values | Passed through as-is |
| 14 | None/null values | Included in fields, frontend renders styled "null" |
| 15 | 20+ items in array | Capped at 20 components |
| 16 | Array key singularization | `_singularize` handles standard English plurals |
| 17 | No name key on item | `resolve_display_name` fallback chain |
| 18 | Buttons array | Detected as components (correct: shows button text + URLs) |

### Buttons Edge Case Detail

Some sections have `buttons` as an array of objects:
```yaml
buttons:
  - type: "primary"
    text: "Get Started"
    url: "/contact/"
```

The universal detector will create components from these. This is **correct** behavior: buttons become visible as components with `name="Get Started"`, and users can see button text and URLs. If future requirements dictate this is undesirable, add `"buttons"` to the `SKIP_KEYS` set in `detect_components_universal()`.

---

## 8. Implementation Plan

### Phase 1: Core Backend Functions [P0] -- 4-6 hours

| # | Task | File | Lines |
|---|------|------|-------|
| 1.1 | Create `extract_fields_universal()` | main.py | +50 |
| 1.2 | Create `resolve_display_name()` | main.py | +30 |
| 1.3 | Create `detect_components_universal()` | main.py | +45 |
| 1.4 | Create `_singularize()` | main.py | +15 |
| 1.5 | Create `extract_sections_universal()` | main.py | +80 |
| 1.6 | Create `_build_section_dict()` | main.py | +30 |
| **Subtotal** | | | **+250 lines** |

### Phase 2: Refactor Callers [P0] -- 2-3 hours

| # | Task | File | Removed | Added |
|---|------|------|---------|-------|
| 2.1 | Refactor `extract_page_sections()` | main.py | -110 | +10 |
| 2.2 | Refactor `extract_collection_page_sections()` | main.py | -80 | +50 |
| 2.3 | Refactor `extract_collection_item_sections()` | main.py | -80 | +30 |
| 2.4 | DELETE `extract_components_from_section()` | main.py | -224 | 0 |
| 2.5 | DELETE inner `extract_all_fields()` | main.py | -33 | 0 |
| **Subtotal** | | | **-527** | **+90** |
| **Net reduction** | | | **-437 lines** | |

### Phase 3: Frontend Enhancements [P1/P2] -- 1-2 hours

| # | Task | File | Lines | Priority |
|---|------|------|-------|----------|
| 3.1 | salesFunnelLevel in section badges | graph-multilang.js | +9 | P1 |
| 3.2 | salesFunnelLevel in component badges | graph-multilang.js | +9 | P1 |
| 3.3 | Universal componentColors | graph-multilang.js | +15 / -12 | P2 |
| 3.4 | source_key badge | graph-multilang.js | +5 | P2 |
| 3.5 | Repeat 3.1-3.2 in graph-v2.js | graph-v2.js | +18 | P1 |
| 3.6 | Repeat 3.1-3.2 in site-builder.js | site-builder.js | +18 | P1 |

### Phase 4: Testing & Validation [P0] -- 2-3 hours

| # | Task | Method |
|---|------|--------|
| 4.1 | Unit test `extract_fields_universal` | pytest |
| 4.2 | Unit test `detect_components_universal` | pytest |
| 4.3 | Unit test `resolve_display_name` | pytest |
| 4.4 | Integration test: load all 19 pages | pytest + API |
| 4.5 | Visual regression comparison | manual |
| 4.6 | Performance benchmark | benchmark-runner.js |

### Total Effort

| Phase | Estimated Time | Risk Level |
|-------|---------------|------------|
| Phase 1: Core Backend | 4-6 hours | Low (pure new code) |
| Phase 2: Refactor Callers | 2-3 hours | Medium (replacing existing) |
| Phase 3: Frontend | 1-2 hours | Low (additive) |
| Phase 4: Testing | 2-3 hours | Low |
| **TOTAL** | **9-14 hours** | **Medium** |

### Recommended Implementation Order

```
Day 1 (6-8 hours):
  1. Phase 1: Write all new universal functions
  2. Phase 4.1-4.3: Unit tests for new functions
  3. Verify all unit tests pass before proceeding

Day 2 (3-6 hours):
  4. Phase 2: Refactor callers one at a time
     - extract_page_sections first (most used)
     - extract_collection_page_sections second
     - extract_collection_item_sections third
     - DELETE old functions LAST
  5. Phase 4.4: Load all 19 pages, verify output matches expectations

Day 3 (2-3 hours):
  6. Phase 3: Frontend enhancements
  7. Phase 4.5-4.6: Visual regression + performance testing
```

---

## 9. Validation Strategy

### Unit Tests

Complete test suite covering:
- `extract_fields_universal`: 10 test cases (all value types, truncation, skip keys)
- `resolve_display_name`: 7 test cases (all name keys, nested author, fallbacks)
- `detect_components_universal`: 6 test cases (detection, metadata, cap, skip keys)
- `_singularize`: 4 test cases (plurals, -ies, -items, no-change)

### Integration Tests

- Load all 19 pages from `config/tejl-agency/pages/` without errors
- Verify every page produces at least one SEO section
- Verify `home.yaml` feature_grid produces named components (not "Item 1")
- Verify `faq.yaml` flat structure produces hero + faq sections
- Verify no redundant flattened array keys in fields

### Validation Checklist

| # | Check | Pass Criteria |
|---|-------|---------------|
| 1 | All 19 pages load without error | 0 exceptions |
| 2 | Every page has SEO section | Count > 0 per page |
| 3 | Components have real names | No "Item N" or "Feature N" |
| 4 | FAQ flat structure detected | hero + faq sections present |
| 5 | No redundant fields | No features_1, features_2 keys |
| 6 | Component metadata present | tags, salesFunnelId values match |
| 7 | salesFunnelLevel visible in UI | Badge shows level value |
| 8 | Unknown types don't crash | Default color applied |
| 9 | Performance under 500ms for 19 pages | Benchmark passes |
| 10 | API response shape unchanged | Same JSON structure |

---

## 10. Backward Compatibility

### API Contract: UNCHANGED

The response structure from `/api/projects/{id}` and `/api/parse-folder` remains identical. All changes are:

| Change | Breaking? | Rationale |
|--------|-----------|-----------|
| `fields` no longer has `features_1`, `features_2` keys | NO | Frontend renders whatever fields exist |
| Components appear for 41 previously unhandled section types | NO | Frontend already renders component arrays |
| New `source_key` field on components | NO | Frontend ignores unknown properties |
| `salesFunnelLevel` now populated | NO | Frontend already has null-safety checks |
| Flat-structure page sections now appear | NO | Additive: new sections appear where none existed |

**VERDICT: Zero breaking changes.** The frontend's generic rendering functions (`renderFieldValue`, `createSectionBlock`, `createComponentNode`) handle any field shape without modification.

---

## 11. Performance Considerations

### Current Performance

The current system processes 19 pages in under 200ms. The hardcoded if/elif chain is fast but incomplete.

### Universal System Performance

- `extract_fields_universal`: O(n) where n = number of keys. Single pass, no regex.
- `detect_components_universal`: O(n * m) where n = number of keys, m = average array size. Capped at 20 items per array.
- `resolve_display_name`: O(1) -- checks fixed-size NAME_KEYS list.
- `_singularize`: O(1) -- string suffix checks.

**Expected impact:** Negligible. The universal functions perform similar work to the current functions, just in a generic way. The main cost (YAML parsing) is unchanged.

**Cap at 20 components** prevents runaway extraction from very large arrays (e.g., 100+ blog posts in a listing). This matches the current hardcoded behavior and prevents frontend rendering slowdowns.

### Memory

No additional memory allocation compared to current system. The same number of section/component dicts are created; the only difference is MORE of them are populated (because more section types get component extraction).

---

## Appendix A: Complete Section Type Coverage

### Before (10 types with component extraction)

```
feature_grid, testimonial_slider, stats_counter, pricing_cards,
menu_display, accordion, tabs, timeline, team_grid, portfolio_grid
```

### After (ALL types with component extraction)

Every section type that contains a `list[dict]` value automatically gets components. This includes:

```
feature_grid, testimonial_slider, stats_counter, pricing_cards,
menu_display, accordion, tabs, timeline, team_grid, portfolio_grid,
+ service_grid (services), software_showcase (applications),
+ event_listing (events), course_listing (courses),
+ job_listing (jobs), book_showcase (books),
+ product_showcase (products), hero (buttons),
+ contact_form (fields), faq (questions),
+ blog_listing (posts), hours_display (hours),
+ process (steps), features_with_icons (features),
+ lead_magnet (benefits), logo_cloud (logos),
+ breadcrumbs (items), image_gallery (images),
+ recipe_showcase (ingredients, instructions),
+ class_schedule (classes), team_showcase (members),
+ ... and ANY future section type with arrays
```

### Section Types That Produce NO Components (By Design)

These sections contain only scalar fields and no arrays of objects:
- `page_header` (title, subtitle, description)
- `newsletter_signup` (title, placeholder, button_text)
- `call_to_action_banner` (headline, button_text, button_url)
- `video_embed` (url, title, description)
- `rich_text_content` (content, heading)
- `map_embed` (latitude, longitude, zoom)
- `intro_section` (heading, text, image)

These will show all their fields in the section panel, with no component expansion needed.

---

## Appendix B: YAML Pattern Summary

| Pattern | Example | Detection | Handling |
|---------|---------|-----------|----------|
| **A: Content Wrapper** | home.yaml, contact.yaml | `section.get("content")` returns dict | `_build_section_dict` uses content dict |
| **B: Direct Fields** | services.yaml | `section.get("content")` returns None | `_build_section_dict` falls back to section dict |
| **C: Flat Structure** | faq.yaml | No `sections` key; dicts/arrays under lang | STEP 3 detects inline content |
| **D: Collection Page** | blog.yaml | `collection_type` in page_data | Metadata handled separately, then universal extraction |

---

**Research Stage Completion: STAGE 6 COMPLETE**

**Deliverables:**
1. Complete architectural design for universal extraction system
2. Full algorithm specifications with code
3. Refactored caller function designs
4. Data flow diagram
5. Edge case analysis (18 cases)
6. Implementation plan with effort estimates (9-14 hours)
7. Validation strategy with unit + integration tests
8. Backward compatibility assessment (zero breaking changes)
9. Performance analysis

**Next Stage:** Implementation (Phase 1 - Core Backend Functions)
