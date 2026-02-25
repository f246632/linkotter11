# RESEARCH STAGE 4: Metadata Display Audit

**Date:** 2026-02-12
**File:** `editor/frontend/graph-multilang.js`
**Objective:** Complete audit of where metadata fields are displayed in the visualization

---

## Executive Summary

This audit documents where each metadata field (tags, salesFunnelId, salesFunnelLevel, structured_data) is displayed in the graph visualization. The visualization uses a **three-level hierarchy**: Page → Section → Component.

**Key Findings:**
1. ✅ **Tags** are displayed at both section-level and component-level
2. ✅ **salesFunnelId** is displayed at both section-level and component-level
3. ❌ **salesFunnelLevel** is NOT displayed anywhere (missing from visualization)
4. ✅ **structured_data** is displayed at section-level only

---

## 1. Section-Level Metadata Display

### Location: `createSectionBlock()` function (lines 856-1101)

Section blocks are the **middle tier** in the three-level hierarchy (Page → **Section** → Component).

#### Visual Structure

```
┌─────────────────────────────────────┐
│ Section Title              [TYPE]   │ ← Title row with type badge
│                                     │
│ [Fields displayed here]             │ ← All section fields (recursive render)
│                                     │
├─────────────────────────────────────┤ ← Border separator
│ 🏷️ tag1  🏷️ tag2  🎯 funnel-1      │ ← METADATA BADGES (lines 922-970)
├─────────────────────────────────────┤ ← Border separator
│ ✓ Provides Structured Data:         │ ← STRUCTURED DATA (lines 972-1020)
│   BlogPosting  Article              │
└─────────────────────────────────────┘
```

### 1.1 Tags Display (Section-Level)

**Code Location:** Lines 933-950

```javascript
// Section-level tags
if (section.tags && section.tags.length > 0) {
    section.tags.forEach(tag => {
        const tagBadge = document.createElement('span');
        tagBadge.style.cssText = `
            display: inline-block;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.7rem;
            font-weight: 500;
            background: rgba(52, 152, 219, 0.2);  // Light blue background
            color: #3498db;                        // Blue text
            border: 1px solid #3498db;             // Blue border
        `;
        tagBadge.textContent = tag;
        metadataContainer.appendChild(tagBadge);
    });
}
```

**Visual Appearance:**
- **Background:** Light blue (`rgba(52, 152, 219, 0.2)`)
- **Text Color:** Blue (`#3498db`)
- **Border:** Blue 1px solid
- **Shape:** Rounded pill (border-radius: 12px)
- **Size:** 0.7rem font (small)
- **Location:** Below section fields, above structured_data
- **Visibility:** Always visible (not collapsible)

**Example:** `🏷️ seo` `🏷️ marketing` `🏷️ conversion`

---

### 1.2 Sales Funnel ID Display (Section-Level)

**Code Location:** Lines 952-968

```javascript
// Section-level sales funnel
if (section.salesFunnelId) {
    const funnelBadge = document.createElement('span');
    funnelBadge.style.cssText = `
        display: inline-block;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 500;
        background: rgba(241, 196, 15, 0.2);  // Light yellow/gold
        color: #f1c40f;                        // Yellow/gold text
        border: 1px solid #f1c40f;             // Yellow/gold border
    `;
    funnelBadge.textContent = `🎯 ${section.salesFunnelId}`;
    metadataContainer.appendChild(funnelBadge);
}
```

**Visual Appearance:**
- **Background:** Light yellow/gold (`rgba(241, 196, 15, 0.2)`)
- **Text Color:** Yellow/gold (`#f1c40f`)
- **Border:** Yellow/gold 1px solid
- **Shape:** Rounded pill (border-radius: 12px)
- **Prefix:** Target emoji (`🎯`)
- **Size:** 0.7rem font (small)
- **Location:** Same row as tags, after tags
- **Visibility:** Always visible (not collapsible)

**Example:** `🎯 awareness` `🎯 consideration` `🎯 decision`

---

### 1.3 Sales Funnel Level Display (Section-Level)

**Status:** ❌ **NOT DISPLAYED**

**Finding:** The `salesFunnelLevel` field is NOT rendered anywhere in the section-level metadata display.

**Expected Location:** Should appear alongside `salesFunnelId` in the metadata container (lines 922-970).

**Gap:** While `salesFunnelId` is displayed with a yellow badge, there is no corresponding display for `salesFunnelLevel` (which would indicate the stage: awareness, consideration, decision, retention, etc.).

**Recommendation:** Add `salesFunnelLevel` badge next to `salesFunnelId` or combine them into a single badge.

---

### 1.4 Structured Data Display (Section-Level)

**Code Location:** Lines 972-1020

```javascript
// Add structured data badges if available
if (section.structured_data && section.structured_data.length > 0) {
    const sdContainer = document.createElement('div');
    // ... styling with border-top separator

    const sdTitle = document.createElement('div');
    sdTitle.textContent = '✓ Provides Structured Data:';

    section.structured_data.forEach(sdType => {
        const badge = document.createElement('div');
        badge.style.cssText = `
            display: inline-block;
            font-size: 0.7rem;
            padding: 3px 8px;
            margin: 2px 4px 2px 0;
            background: #48bb7820;      // Light green background
            color: #2F855A;             // Dark green text
            border-radius: 4px;
            border: 1px solid #48bb7840;
        `;
        badge.textContent = sdType;
        sdContainer.appendChild(badge);
    });
} else if (section.type && section.type !== 'page_meta') {
    // Show "No structured data" for page sections
    const noSD = document.createElement('div');
    noSD.textContent = '○ No structured data';
}
```

**Visual Appearance:**
- **Background:** Light green (`#48bb7820`)
- **Text Color:** Dark green (`#2F855A`)
- **Border:** Semi-transparent green
- **Shape:** Slightly rounded (border-radius: 4px)
- **Title:** "✓ Provides Structured Data:" (gray text, small)
- **Size:** 0.7rem font (small)
- **Location:** Below tags/salesFunnelId, separated by border-top
- **Visibility:** Always visible (not collapsible)
- **Negative State:** Shows "○ No structured data" if array is empty

**Example:**
```
✓ Provides Structured Data:
  BlogPosting  Article  WebPage
```

---

## 2. Component-Level Metadata Display

### Location: `createComponentNode()` function (lines 1104-1319)

Components are the **lowest tier** in the three-level hierarchy (Page → Section → **Component**).

#### Visual Structure

```
┌─────────────────────────────────────┐
│ Component Name                      │ ← Name (bold, 0.8rem)
│ [feature]                           │ ← Type badge (colored)
│                                     │
│ 📋 Fields (5)         [Show ▼]     │ ← Collapsible fields section
│                                     │
│ 🏷️ tag1  🎯 funnel-1  🔗 /url      │ ← METADATA BADGES (lines 1251-1316)
└─────────────────────────────────────┘
```

### 2.1 Tags Display (Component-Level)

**Code Location:** Lines 1260-1277

```javascript
// Tags
if (component.tags && component.tags.length > 0) {
    component.tags.forEach(tag => {
        const tagBadge = document.createElement('span');
        tagBadge.style.cssText = `
            display: inline-block;
            padding: 2px 6px;
            border-radius: 10px;
            font-size: 0.65rem;
            font-weight: 500;
            background: rgba(52, 152, 219, 0.2);  // Light blue
            color: #3498db;                        // Blue text
            border: 1px solid #3498db;
        `;
        tagBadge.textContent = tag;
        metadata.appendChild(tagBadge);
    });
}
```

**Visual Appearance:**
- **Same styling as section-level tags** (blue, pill-shaped)
- **Slightly smaller:** 0.65rem vs 0.7rem, padding 2px 6px vs 2px 8px
- **Border-radius:** 10px (slightly less rounded than section tags)
- **Location:** Below component fields, at bottom of component node
- **Visibility:** Always visible (not collapsible)
- **Groups with:** salesFunnelId and URL badges in flex container

---

### 2.2 Sales Funnel ID Display (Component-Level)

**Code Location:** Lines 1279-1294

```javascript
// Sales Funnel ID
if (component.salesFunnelId) {
    const funnelBadge = document.createElement('span');
    funnelBadge.style.cssText = `
        display: inline-block;
        padding: 2px 6px;
        border-radius: 10px;
        font-size: 0.65rem;
        font-weight: 500;
        background: rgba(241, 196, 15, 0.2);  // Light yellow/gold
        color: #f1c40f;                        // Yellow/gold text
        border: 1px solid #f1c40f;
    `;
    funnelBadge.textContent = `🎯 ${component.salesFunnelId}`;
    metadata.appendChild(funnelBadge);
}
```

**Visual Appearance:**
- **Same styling as section-level salesFunnelId** (yellow/gold, pill-shaped)
- **Slightly smaller:** 0.65rem vs 0.7rem
- **Prefix:** Target emoji (`🎯`)
- **Location:** Same row as tags and URL badges
- **Visibility:** Always visible (not collapsible)

---

### 2.3 Sales Funnel Level Display (Component-Level)

**Status:** ❌ **NOT DISPLAYED**

**Finding:** The `salesFunnelLevel` field is NOT rendered anywhere in the component-level metadata display.

**Expected Location:** Should appear alongside `salesFunnelId` in the metadata container (lines 1251-1316).

**Gap:** Same as section-level - no display for `salesFunnelLevel`.

---

### 2.4 Structured Data Display (Component-Level)

**Status:** ❌ **NOT DISPLAYED**

**Finding:** Components do not display structured_data at all.

**Rationale:** This is likely intentional, as structured data is typically defined at the section level (which represents the entire semantic unit), not at the individual component level.

---

### 2.5 URL/Link Display (Component-Level)

**Code Location:** Lines 1296-1312

**Additional Metadata:** Components also display URL fields as badges.

```javascript
// Links
if (component.fields && component.fields.url) {
    const linkBadge = document.createElement('span');
    linkBadge.style.cssText = `
        display: inline-block;
        padding: 2px 6px;
        border-radius: 10px;
        font-size: 0.65rem;
        font-weight: 500;
        background: rgba(46, 204, 113, 0.2);  // Light green
        color: #2ecc71;                        // Green text
        border: 1px solid #2ecc71;
        cursor: pointer;
    `;
    linkBadge.textContent = `🔗 ${component.fields.url}`;
    metadata.appendChild(linkBadge);
}
```

**Visual Appearance:**
- **Background:** Light green (`rgba(46, 204, 113, 0.2)`)
- **Text Color:** Green (`#2ecc71`)
- **Border:** Green 1px solid
- **Prefix:** Link emoji (`🔗`)
- **Interactive:** Cursor pointer (clickable)

---

## 3. Summary Table: Metadata Display by Level

| Metadata Field | Section-Level Display | Component-Level Display | Visibility |
|----------------|----------------------|-------------------------|------------|
| **tags** | ✅ Blue pills, always visible | ✅ Blue pills, always visible | Non-collapsible |
| **salesFunnelId** | ✅ Yellow badge with 🎯 | ✅ Yellow badge with 🎯 | Non-collapsible |
| **salesFunnelLevel** | ❌ NOT DISPLAYED | ❌ NOT DISPLAYED | N/A |
| **structured_data** | ✅ Green badges with title | ❌ NOT DISPLAYED | Non-collapsible |
| **url** (bonus) | N/A | ✅ Green badge with 🔗 | Non-collapsible |

---

## 4. Color Coding Reference

| Metadata Type | Background Color | Text Color | Border | Emoji |
|--------------|------------------|------------|--------|-------|
| **Tags** | Light blue (`rgba(52, 152, 219, 0.2)`) | Blue (`#3498db`) | Blue 1px | None |
| **Sales Funnel** | Light yellow (`rgba(241, 196, 15, 0.2)`) | Gold (`#f1c40f`) | Gold 1px | 🎯 |
| **Structured Data** | Light green (`#48bb7820`) | Dark green (`#2F855A`) | Green 1px | ✓ |
| **URL** | Light green (`rgba(46, 204, 113, 0.2)`) | Green (`#2ecc71`) | Green 1px | 🔗 |

---

## 5. Visibility & Interaction States

### Always Visible (Non-Collapsible)
- Section-level tags
- Section-level salesFunnelId
- Section-level structured_data
- Component-level tags
- Component-level salesFunnelId
- Component-level URL

### Collapsible Sections
- Component fields (collapsed by default, expand with "Show ▼" button)
- Component list within sections (collapsed by default)
- Alternative language sections (collapsed by default)

### No Toggle/Interaction
All metadata badges are **static display elements** with no hover states, tooltips, or click interactions (except URL badges which show cursor: pointer but no handler is attached).

---

## 6. Critical Findings

### 6.1 Missing Display: salesFunnelLevel

**Issue:** The `salesFunnelLevel` field exists in the data model but is completely absent from the visualization.

**Impact:** Users cannot see what stage of the funnel a section/component targets.

**Expected Behavior:** Should display alongside `salesFunnelId` with a distinct visual treatment.

**Suggested Solutions:**
1. **Combined Badge:** Show as `🎯 awareness (TOFU)` instead of just `🎯 awareness`
2. **Separate Badge:** Add a second badge with different color/icon
3. **Tooltip:** Show on hover of salesFunnelId badge

---

### 6.2 Inconsistent Display: structured_data

**Observation:** `structured_data` is shown at section-level but not component-level.

**Rationale:** This is likely correct by design, as structured data typically applies to the semantic unit (section), not individual sub-components.

**Validation Needed:** Confirm whether components should/can have their own structured_data.

---

### 6.3 URL Field Special Case

**Observation:** The `url` field is extracted from `component.fields.url` and displayed as a special badge.

**Question:** Are there other fields that should receive similar treatment?
- `image`, `icon`, `video` fields?
- `cta_text`, `button_label` fields?

---

## 7. Visual Hierarchy

```
PAGE NODE
├── Default Language Sections (always expanded)
│   ├── SECTION BLOCK (colored border-left)
│   │   ├── Section Title + Type Badge
│   │   ├── Section Fields (recursive render)
│   │   ├── ─────────────────────────────── (separator)
│   │   ├── 🏷️ Tags  🎯 Sales Funnel ID     ← METADATA ROW 1
│   │   ├── ─────────────────────────────── (separator)
│   │   ├── ✓ Structured Data: [schemas]    ← METADATA ROW 2
│   │   └── 📦 Components (collapsed)
│   │       └── COMPONENT NODE
│   │           ├── Component Name
│   │           ├── [Type Badge]
│   │           ├── 📋 Fields (collapsed)
│   │           └── 🏷️ Tags  🎯 Funnel  🔗 URL  ← METADATA ROW
│   │
├── Alternative Language Dropdown (collapsed)
│   └── (same structure as above for each language)
```

---

## 8. Recommendations

### 8.1 High Priority
1. **Add `salesFunnelLevel` display** at both section and component levels
2. **Consistency check:** Confirm whether components should display structured_data
3. **Tooltip/Hover states:** Add tooltips to explain metadata fields

### 8.2 Medium Priority
4. **Make URL clickable:** Add actual click handler to URL badges
5. **Visual grouping:** Consider grouping related metadata (e.g., both funnel fields together)
6. **Accessibility:** Add ARIA labels to metadata badges

### 8.3 Low Priority
7. **Expand special badges:** Consider if other fields (image, video) need badge treatment
8. **Customizable display:** Allow users to show/hide certain metadata types
9. **Search/Filter:** Add ability to filter sections by tag or funnel stage

---

## 9. Code References

### Functions Analyzed
- `createSectionBlock(section, collapsed)` - Lines 856-1101
- `createComponentNode(component, idx, sectionColor)` - Lines 1104-1319
- `renderFieldValue(key, value, depth, isFirst)` - Referenced but not audited (recursive renderer)

### Files
- **Primary:** `editor/frontend/graph-multilang.js`
- **Related:** `editor/frontend/graph-v2.js` (similar structure)
- **Related:** `editor/frontend/site-builder.js` (similar structure)

---

## 10. Next Steps

1. ✅ **STAGE 4 COMPLETE:** Full audit documented
2. ⏭️ **STAGE 5:** Create visualization showing missing salesFunnelLevel
3. ⏭️ **STAGE 6:** Propose fixes/enhancements to metadata display

---

**Audit Completed:** 2026-02-12
**Status:** ✅ All metadata display locations documented
**Missing Fields Identified:** salesFunnelLevel (both levels), structured_data (component-level, may be by design)
