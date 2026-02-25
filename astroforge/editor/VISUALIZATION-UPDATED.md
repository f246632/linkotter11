# Updated Visualization: Horizontal Scrollable Layout

**Date:** 2026-01-28
**Status:** ✅ IMPLEMENTED

---

## New Layout Design

### Previous Layout (Grid)
```
Config

[Home]   [About]  [Contact]
[Page4]  [Page5]  [Page6]
```

### New Layout (Horizontal Scrollable)
```
Config

[Home - full height] [About - full height] [Contact - full height] [Page4 - full height] ...
← ──────────────────── Scroll horizontally ──────────────────── →
```

---

## Key Changes

### 1. Horizontal Page Row
- **All L1 pages** displayed in a single horizontal row
- Each page shows at **full vertical height** (no constraints)
- Pages positioned side-by-side with 50px gap

### 2. Scrollable Canvas
- Canvas expands horizontally to fit all pages
- `min-width` set dynamically based on number of pages
- Users can scroll horizontally to see all pages

### 3. Layout Algorithm

```javascript
// Config at top-left
configX = 50
configY = 50

// All pages in horizontal row below config
pagesY = configY + configHeight + 50

pageX[0] = 50
pageX[1] = 50 + 400 + 50 = 500
pageX[2] = 500 + 400 + 50 = 950
pageX[n] = 50 + (n * (400 + 50))

// Canvas min-width
canvasWidth = (pageCount * 450) + 100
```

### 4. Positioning

| Element | X Position | Y Position |
|---------|------------|------------|
| Config | 50px | 50px |
| Page 1 (Home) | 50px | configY + configHeight + 50px |
| Page 2 (About) | 500px | same as Page 1 |
| Page 3 (Contact) | 950px | same as Page 1 |
| Page N | 50 + (N-1) × 450 | same as Page 1 |

---

## Visual Example

```
┌─────────────────────────────────────────────────────────────────────────┐
│ CANVAS (Scrollable)                                                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│ ┌─────────────────────────┐                                            │
│ │  GLOBAL CONFIG          │                                            │
│ │  ├── PROJECT METADATA   │                                            │
│ │  ├── LANGUAGES          │                                            │
│ │  ├── NAVIGATION         │                                            │
│ │  └── ...                │                                            │
│ └─────────────────────────┘                                            │
│                                                                         │
│ ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │
│ │ HOME        │  │ ABOUT       │  │ CONTACT     │  │ PRODUCTS    │  │
│ │             │  │             │  │             │  │             │  │
│ │ ├─ Hero     │  │ ├─ Header   │  │ ├─ Header   │  │ ├─ Header   │  │
│ │ ├─ Products │  │ ├─ Intro    │  │ ├─ Form     │  │ ├─ Showcase │  │
│ │ ├─ Hours    │  │ ├─ Features │  │ ├─ Details  │  │ ├─ Filters  │  │
│ │ ├─ Reviews  │  │ ├─ Timeline │  │ └─ Map      │  │ ├─ Grid     │  │
│ │ └─ Contact  │  │ └─ CTA      │  │             │  │ └─ CTA      │  │
│ │             │  │             │  │             │  │             │  │
│ │ (500px      │  │ (400px      │  │ (350px      │  │ (450px      │  │
│ │  tall)      │  │  tall)      │  │  tall)      │  │  tall)      │  │
│ └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  │
│                                                                         │
│ ← ──────────────────────── Scroll ─────────────────────────── →       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Implementation Details

### Files Modified

**1. `/editor/frontend/site-builder.js`**

Changed `visualizeSite()` function:
- Removed grid layout calculation (rows/cols)
- Changed to horizontal positioning: `x = startX + (index * (nodeWidth + gap))`
- All pages at same Y position: `y = pagesY`
- Dynamic canvas width: `graphCanvas.style.minWidth = totalWidth + 'px'`

**Before:**
```javascript
const cols = 3;
const row = Math.floor(index / cols);
const col = index % cols;
const x = startX + (col * (nodeWidth + gap));
const y = currentY + (row * 300);
```

**After:**
```javascript
const x = startX + (index * (nodeWidth + gap));
const y = pagesY; // All pages at same Y
currentX += nodeWidth + gap; // Track total width
graphCanvas.style.minWidth = totalWidth + 'px'; // Enable horizontal scroll
```

**2. `/editor/frontend/site-builder.html`**

Updated canvas styles:
- Increased `min-height` to 1200px (more room for tall pages)
- Added explicit `min-width: 100%` to ensure proper scrolling

---

## Benefits

### 1. Better for Long Pages
Pages with many sections (10+ sections) can now display fully without being constrained by grid row height

### 2. Natural Reading Flow
Horizontal scrolling feels more natural for viewing multiple "documents" side-by-side

### 3. Easy Comparison
Users can easily scroll between pages to compare their structure

### 4. No Layout Calculations
No need to estimate row heights or calculate grid positions

---

## Test Cases

### Test 1: Simple Site (3 pages)
```
Config: ~250px tall
Home: ~600px tall (5 sections)
About: ~400px tall (3 sections)
Contact: ~350px tall (3 sections)

Canvas width: ~1500px (3 pages × 450px + padding)
Canvas height: ~850px (max page height + gaps)
```

### Test 2: Large Site (8 pages)
```
Config: ~250px tall
8 Pages: varying heights (300-800px)

Canvas width: ~3700px (8 pages × 450px + padding)
Canvas height: ~1050px (tallest page + gaps)
Horizontal scrollbar appears automatically
```

---

## User Experience

**Navigation:**
1. View config at top (always visible)
2. Scroll horizontally to browse pages
3. Each page shows at full height (no cropping)
4. All sections visible inline

**Scrolling:**
- Horizontal scroll: See all pages
- Vertical scroll: See tall pages completely
- Both scrollbars work independently

---

## Collections Support (Future)

When collections are added, they will appear in a third row:

```
Config

[Pages row - horizontal scrollable]

[Collections row - horizontal scrollable]
```

Each collection can also scroll horizontally if there are many collection items.

---

**Status:** ✅ Ready for testing

**Test:** Open http://localhost:7420 and generate a multi-page site to see the new horizontal layout
