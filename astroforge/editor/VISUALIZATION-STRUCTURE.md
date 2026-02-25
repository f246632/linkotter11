# Site Builder Visualization Structure

## Simple Config File Visualization

The site structure displays each config file as a detailed node showing all internal data.

```
┌──────────────────────────────────────┐
│  GLOBAL CONFIG                       │  ← Position (50, 50)
│  ┌────────────────────────────────┐  │
│  │ [BLUE] PROJECT METADATA        │  │  ← Full data visible
│  │   project_name: "sweet_dreams" │  │
│  │   site_domain: "example.com"   │  │
│  │ [PURPLE] LANGUAGES             │  │
│  │   - en: English                │  │
│  │   - hr: Croatian               │  │
│  └────────────────────────────────┘  │
└──────────────────────────────────────┘

┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  HOMEPAGE        │  │  ABOUT US        │  │  PRODUCTS        │
│  ┌────────────┐  │  │  ┌────────────┐  │  │  ┌────────────┐  │
│  │ [GREEN]    │  │  │  │ [GREEN]    │  │  │  │ [GREEN]    │  │
│  │ PAGE INFO  │  │  │  │ PAGE INFO  │  │  │  │ PAGE INFO  │  │
│  │   path: /  │  │  │  │ path:/about│  │  │  │path:/product│  │
│  └────────────┘  │  │  └────────────┘  │  │  └────────────┘  │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

**Key Features:**
- Each node = one config file (config, page, or collection)
- All internal data shown inline (like /config-canvas)
- Simple grid layout: config at top, pages in rows below
- No isometric views, no language planes, no popups
- Just plain config file visualization

---

## Visual Hierarchy

### Level 1: Global Config (Top)
**Position:** Top center
**Width:** 400px
**Color:** Blue border (#667eea)

**Contains (as colored sections):**
- 🔵 **PROJECT METADATA** (#4A90E2)
  - project_name, site_domain, site_name, author
- 🟣 **LANGUAGES** (#7B68EE)
  - Languages count, default language
- 🟢 **NAVIGATION** (#50C878)
  - Nav items count
- 🔴 **SOCIAL PROFILES** (#FF6B6B)
  - Active profiles, platform checks
- 🟠 **SEO & SCHEMA.ORG** (#FFB84D)
  - Schema type, name, address/geo checks
- ⚪ **ASTRO CONFIG** (#95A5A6)
  - base_path, output_mode

**Connections:** Lines to Homepage

---

### Level 2: Homepage (Middle)
**Position:** Below config, centered
**Width:** 400px
**Color:** Green border (#48bb78)

**Contains:**
- 🟢 **PAGE INFO** (#48bb78)
  - page_id, path, languages

**Connections:**
- ↑ Line from Global Config
- ↓ Lines to other pages

---

### Level 3: Other Pages (Bottom)
**Position:** Below homepage, spread horizontally
**Width:** 400px each
**Color:** Green border (#48bb78)

**Contains:**
- 🟢 **PAGE INFO** (#48bb78)
  - page_id, path, languages

**Connections:**
- ↑ Line from Homepage

---

## Section Visualization

Each node contains **colored section blocks** showing its internal structure:

### Section Block Structure
```
┌──────────────────────────────┐
│ ├── [COLOR] SECTION TITLE    │  ← Color bar (4px left border)
│ │   3 fields                 │  ← Field count
└──────────────────────────────┘
```

### Example: Config Node
```
┌────────────────────────────────────┐
│ GLOBAL CONFIG                      │
│ Site: Sweet Dreams                 │
├────────────────────────────────────┤
│ ├── [#4A90E2] PROJECT METADATA     │
│ │   4 fields                       │
│                                    │
│ ├── [#7B68EE] LANGUAGES            │
│ │   2 fields                       │
│                                    │
│ ├── [#50C878] NAVIGATION           │
│ │   2 fields                       │
│                                    │
│ ├── [#FF6B6B] SOCIAL PROFILES      │
│ │   3 fields                       │
│                                    │
│ ├── [#FFB84D] SEO & SCHEMA.ORG     │
│ │   4 fields                       │
│                                    │
│ ├── [#95A5A6] ASTRO CONFIG         │
│ │   2 fields                       │
└────────────────────────────────────┘
```

---

## Color Coding

### Node Border Colors
| Type | Color | Hex |
|------|-------|-----|
| Config | Blue | #667eea |
| Page | Green | #48bb78 |
| Collection | Orange | #ed8936 |

### Section Colors (Inside Nodes)
| Section | Color | Hex |
|---------|-------|-----|
| PROJECT METADATA | Blue | #4A90E2 |
| LANGUAGES | Purple | #7B68EE |
| NAVIGATION | Green | #50C878 |
| SOCIAL PROFILES | Red | #FF6B6B |
| SEO & SCHEMA.ORG | Orange | #FFB84D |
| ASTRO CONFIG | Gray | #95A5A6 |
| PAGE INFO | Green | #48bb78 |

---

## Connection Lines

**Type:** 2px solid gray (#cbd5e0)

**Connections:**
- Config → Homepage (vertical)
- Homepage → Other pages (diagonal spread)

**Layout:**
- Vertical lines for direct parent-child
- Diagonal lines for spread distribution

---

## Interaction

### Display
- All data shown inline - no hover/click interactions
- Each node expands to fit its content
- Sections always expanded (not collapsed)
- Full field key-value pairs visible

### Scroll
- Canvas scrolls horizontally and vertically
- Min height: 1000px
- Grows dynamically with content based on number of nodes

---

## Node Sizes

| Type | Width | Min Height | Max Height |
|------|-------|------------|------------|
| Config | 400px | 300px | 400px |
| Page | 400px | 150px | 400px |
| Collection | 400px | 150px | 400px |

**Overflow:** Vertical scroll in node body

---

## Layout Algorithm (Simple Grid)

```javascript
const startX = 50;
const startY = 50;
const nodeWidth = 400;
const horizontalGap = 50;
const verticalGap = 50;
const cols = 3;  // Max 3 columns

let currentY = startY;

// 1. Config at top
configNode at (startX, currentY)
currentY += configHeight + verticalGap

// 2. Pages in grid below config
pageComponents.forEach((page, index) => {
  const row = Math.floor(index / cols);
  const col = index % cols;

  const x = startX + (col * (nodeWidth + horizontalGap));
  const y = currentY + (row * 300);  // Estimate 300px per row

  pageNode at (x, y)
});

// 3. Collections below pages (if any)
currentY += (totalPageRows * 300) + verticalGap
// Same grid layout for collections
```

---

## Data Structure

### Component Object
```json
{
  "type": "config|page|collection",
  "id": "unique_id",
  "name": "Display Name",
  "structure": {
    "sections": [
      {
        "id": "section_id",
        "title": "SECTION TITLE",
        "color": "#HEX",
        "fields": {
          "field1": "value1",
          "field2": "value2"
        }
      }
    ]
  }
}
```

---

## Responsive Behavior

- **Min canvas width:** 400px (single node)
- **Canvas grows:** With number of pages
- **Horizontal scroll:** When pages overflow
- **Vertical scroll:** When hierarchy is tall

---

## Current Limitations

- ❌ Pages don't have actual section content yet (Phase 2)
- ❌ No collections visualization
- ❌ No section-level nodes (Phase 2)
- ❌ Can't edit inline
- ❌ Can't drag/rearrange

---

## Future Enhancements

### Phase 2: Page Sections
```
┌─────────────────────┐
│  HOMEPAGE           │
│  ┌───────────────┐  │
│  │ [HERO]        │  │
│  │ [FEATURES]    │  │
│  │ [CTA]         │  │
│  └───────────────┘  │
└─────────────────────┘
```

### Phase 3: Expandable Nodes
- Click to expand/collapse
- Show full field values
- Edit mode inline

### Phase 4: Drag & Drop
- Reorder pages
- Move sections between pages
- Visual hierarchy editing

---

**Status:** ✅ Simple config file visualization implemented

**Test:** http://localhost:7420

**Features Implemented:**
- ✅ Each node = one config file (config, page, or collection)
- ✅ All sections expanded showing full data (like /config-canvas)
- ✅ Simple grid layout: config at top, pages below in 3 columns
- ✅ No isometric views, no language planes, no popups
- ✅ Nodes auto-expand to fit their content
- ✅ Clean, simple visualization of YAML structure

**Ready for Testing:**
1. Server running at: http://localhost:7420
2. Enter a prompt (e.g., "Create a bakery website with home and about pages")
3. Click "Generate Site"
4. See all config files visualized with their full internal data
