# Visual Reference: Metadata Display Locations

**Purpose:** Quick visual guide showing exactly where each metadata field appears in the graph visualization

---

## Full Page Hierarchy with Metadata Annotations

```
┌─────────────────────────────────────────────────────────────────┐
│ 📄 HOME PAGE                                          [page]     │ ← Page Node Header
│                                                                   │
│ ┌────────────────────────── DEFAULT LANGUAGE ────────────────┐  │
│ │                                                              │  │
│ │ ┌──────────────────────────────────────────────────────────┐ │  │
│ │ │ Hero Section                                     [hero]  │ │  │ ← Section Header
│ │ │                                                          │ │  │
│ │ │ title: "Welcome to Our Platform"                        │ │  │ ← Section Fields
│ │ │ description: "Transform your business today"            │ │  │
│ │ │ cta_text: "Get Started"                                 │ │  │
│ │ │ background_color: "#1a202c"                             │ │  │
│ │ │                                                          │ │  │
│ │ ├──────────────────────────────────────────────────────────┤ │  │ ← Separator
│ │ │ 🏷️ hero  🏷️ conversion  🎯 awareness  ❌ (TOFU)        │ │  │ ← METADATA ROW 1
│ │ │    ^          ^              ^            ^             │ │  │
│ │ │    │          │              │            │             │ │  │
│ │ │  tags       tags      salesFunnelId   MISSING!          │ │  │
│ │ │  (blue)     (blue)       (gold)     salesFunnelLevel    │ │  │
│ │ ├──────────────────────────────────────────────────────────┤ │  │ ← Separator
│ │ │ ✓ Provides Structured Data:                             │ │  │ ← METADATA ROW 2
│ │ │   WebPage  Organization                                 │ │  │
│ │ │     ^           ^                                        │ │  │
│ │ │     │           │                                        │ │  │
│ │ │  (green)     (green)                                    │ │  │
│ │ │  structured_data[0]  structured_data[1]                 │ │  │
│ │ ├──────────────────────────────────────────────────────────┤ │  │ ← Separator
│ │ │ 📦 Components (3)                       [Show ▼]        │ │  │ ← Collapsible Header
│ │ │                                                          │ │  │
│ │ │ ┌────────────────────────────────────────────────────┐  │ │  │
│ │ │ │ Primary CTA Button                                 │  │ │  │ ← Component Name
│ │ │ │ [feature]                                          │  │ │  │ ← Component Type
│ │ │ │                                                    │  │ │  │
│ │ │ │ 📋 Fields (4)                      [Show ▼]       │  │ │  │ ← Collapsible
│ │ │ │                                                    │  │ │  │
│ │ │ │ 🏷️ cta  🎯 awareness  ❌ (TOFU)  🔗 /signup       │  │ │  │ ← Component Metadata
│ │ │ │   ^         ^            ^            ^           │  │ │  │
│ │ │ │   │         │            │            │           │  │ │  │
│ │ │ │ tags  salesFunnelId  MISSING!       url          │  │ │  │
│ │ │ │ (blue)    (gold)   salesFunnelLevel (green)      │  │ │  │
│ │ │ └────────────────────────────────────────────────────┘  │ │  │
│ │ │                                                          │ │  │
│ │ │ ┌────────────────────────────────────────────────────┐  │ │  │
│ │ │ │ Secondary CTA Button                               │  │ │  │
│ │ │ │ [feature]                                          │  │ │  │
│ │ │ │ 📋 Fields (4)                      [Show ▼]       │  │ │  │
│ │ │ │ 🏷️ cta  🎯 consideration  ❌ (MOFU)  🔗 /demo     │  │ │  │
│ │ │ └────────────────────────────────────────────────────┘  │ │  │
│ │ └──────────────────────────────────────────────────────────┘ │  │
│ │                                                              │  │
│ │ ┌──────────────────────────────────────────────────────────┐ │  │
│ │ │ Features Section                              [features] │ │  │
│ │ │ title: "Why Choose Us"                                  │ │  │
│ │ │ subtitle: "Industry-leading platform"                   │ │  │
│ │ ├──────────────────────────────────────────────────────────┤ │  │
│ │ │ 🏷️ features  🏷️ benefits  🎯 consideration  ❌ (MOFU) │ │  │
│ │ ├──────────────────────────────────────────────────────────┤ │  │
│ │ │ ✓ Provides Structured Data:                             │ │  │
│ │ │   ItemList  ListItem                                    │ │  │
│ │ ├──────────────────────────────────────────────────────────┤ │  │
│ │ │ 📦 Components (6)                       [Show ▼]        │ │  │
│ │ └──────────────────────────────────────────────────────────┘ │  │
│ └──────────────────────────────────────────────────────────────┘  │
│                                                                   │
│ ┌────────────────────── ALTERNATIVE LANGUAGES ──────────────┐    │
│ │ 🌐 Español (ES)                                [Toggle ▼] │    │
│ │ (collapsed - same structure when expanded)                │    │
│ └───────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Zoomed View: Section-Level Metadata

```
┌────────────────────────────────────────────────────────┐
│ Section Title                                  [type]  │
│                                                        │
│ field1: "value1"                                       │
│ field2: "value2"                                       │
│ field3: "value3"                                       │
│                                                        │
├────────────────────────────────────────────────────────┤ ← border-top separator
│                                                        │   margin-top: 8px
│ 🏷️ tag1  🏷️ tag2  🏷️ tag3  🎯 awareness              │   padding-top: 8px
│   │       │       │          │                        │
│   │       │       │          └── salesFunnelId        │
│   │       │       │              (gold badge)         │
│   │       │       │              bg: rgba(241,196,15,0.2)
│   │       │       │              color: #f1c40f       │
│   │       │       │              border: 1px #f1c40f  │
│   │       │       │              font-size: 0.7rem    │
│   │       │       │              border-radius: 12px  │
│   │       │       │                                   │
│   └───────┴───────┴── tags (multiple)                 │
│                        (blue badges)                   │
│                        bg: rgba(52,152,219,0.2)        │
│                        color: #3498db                  │
│                        border: 1px #3498db             │
│                        font-size: 0.7rem               │
│                        border-radius: 12px             │
│                                                        │
│   ❌ MISSING: salesFunnelLevel                         │
│      Should appear as: 🎯 awareness (TOFU)            │
│                                                        │
├────────────────────────────────────────────────────────┤ ← border-top separator
│                                                        │   margin-top: 8px
│ ✓ Provides Structured Data:                           │   padding-top: 8px
│   BlogPosting  Article  WebPage                       │
│       │          │         │                          │
│       │          │         └── structured_data[2]     │
│       │          └── structured_data[1]               │
│       └── structured_data[0]                          │
│           (green badges)                              │
│           bg: #48bb7820                               │
│           color: #2F855A                              │
│           border: 1px #48bb7840                       │
│           font-size: 0.7rem                           │
│           border-radius: 4px                          │
│           display: inline-block                       │
│           margin: 2px 4px 2px 0                       │
│                                                        │
├────────────────────────────────────────────────────────┤
│ 📦 Components (4)                      [Show ▼]       │
└────────────────────────────────────────────────────────┘
```

---

## Zoomed View: Component-Level Metadata

```
┌────────────────────────────────────────────────────────┐
│ Component Name                                         │ ← font-weight: 600
│ [component_type]                                       │   font-size: 0.8rem
│   └── Type badge with colored background              │
│       bg: depends on type (green/purple/orange/etc)   │
│       font-size: 0.65rem                              │
│       padding: 2px 6px                                │
│       border-radius: 3px                              │
│                                                        │
├────────────────────────────────────────────────────────┤ ← border-top
│ 📋 Fields (5)                          [Show ▼]       │   margin-top: 6px
│ └── Collapsible field list (lazy-rendered)            │   padding-top: 6px
│                                                        │
│ 🏷️ tag1  🏷️ tag2  🎯 decision  🔗 /pricing           │ ← Metadata row
│   │       │        │              │                   │   margin-top: 6px
│   │       │        │              │                   │   display: flex
│   │       │        │              │                   │   flex-wrap: wrap
│   │       │        │              │                   │   gap: 4px
│   │       │        │              │                   │
│   │       │        │              └── url field       │
│   │       │        │                  (green badge)   │
│   │       │        │                  bg: rgba(46,204,113,0.2)
│   │       │        │                  color: #2ecc71  │
│   │       │        │                  border: 1px #2ecc71
│   │       │        │                  icon: 🔗        │
│   │       │        │                  cursor: pointer │
│   │       │        │                  font-size: 0.65rem
│   │       │        │                  border-radius: 10px
│   │       │        │                                  │
│   │       │        └── salesFunnelId                  │
│   │       │            (gold badge, same as section)  │
│   │       │            font-size: 0.65rem            │
│   │       │                                           │
│   │       │        ❌ MISSING: salesFunnelLevel       │
│   │       │           Should show: 🎯 decision (BOFU)│
│   │       │                                           │
│   └───────┴── tags (blue badges, same as section)    │
│                font-size: 0.65rem                     │
│                border-radius: 10px                    │
│                                                        │
└────────────────────────────────────────────────────────┘
```

---

## Metadata Badge Dimensions

### Section-Level Badges

```
┌────────────────────────────────┐
│ 🏷️ tag-name                    │  ← padding: 2px 8px
└────────────────────────────────┘     font-size: 0.7rem
     border-radius: 12px               border: 1px solid
     display: inline-block             margin included in flex gap

┌────────────────────────────────┐
│ 🎯 awareness                   │  ← padding: 2px 8px
└────────────────────────────────┘     font-size: 0.7rem
     border-radius: 12px               border: 1px solid
     Should be: 🎯 awareness (TOFU)

┌────────────────────────────────┐
│   BlogPosting                  │  ← padding: 3px 8px
└────────────────────────────────┘     font-size: 0.7rem
     border-radius: 4px                border: 1px solid
     margin: 2px 4px 2px 0             (less rounded than tags)
```

### Component-Level Badges

```
┌──────────────────────────┐
│ 🏷️ tag                   │  ← padding: 2px 6px (smaller)
└──────────────────────────┘     font-size: 0.65rem (smaller)
     border-radius: 10px         border: 1px solid

┌──────────────────────────┐
│ 🎯 consideration         │  ← padding: 2px 6px
└──────────────────────────┘     font-size: 0.65rem
     border-radius: 10px         Should be: 🎯 consideration (MOFU)

┌──────────────────────────┐
│ 🔗 /signup               │  ← padding: 2px 6px
└──────────────────────────┘     font-size: 0.65rem
     border-radius: 10px         cursor: pointer
     (green, same style)
```

---

## Color Palette with Hex Values

### Currently Implemented Colors

```
TAGS (Blue):
┌─────────────┐
│             │  Background: rgba(52, 152, 219, 0.2)
│   #3498db   │  Text: #3498db
│   ◼️        │  Border: 1px solid #3498db
└─────────────┘

SALES FUNNEL ID (Gold/Yellow):
┌─────────────┐
│             │  Background: rgba(241, 196, 15, 0.2)
│   #f1c40f   │  Text: #f1c40f
│   🟨        │  Border: 1px solid #f1c40f
└─────────────┘

STRUCTURED DATA (Green):
┌─────────────┐
│             │  Background: #48bb7820
│   #2F855A   │  Text: #2F855A (dark green)
│   🟩        │  Border: 1px solid #48bb7840
└─────────────┘

URL (Bright Green):
┌─────────────┐
│             │  Background: rgba(46, 204, 113, 0.2)
│   #2ecc71   │  Text: #2ecc71
│   🟢        │  Border: 1px solid #2ecc71
└─────────────┘
```

### Proposed Colors for Sales Funnel Level

```
TOFU (Purple):
┌─────────────┐
│             │  Background: rgba(155, 89, 182, 0.2)
│   #9b59b6   │  Text: #9b59b6
│   🟪        │  Border: 1px solid #9b59b6
└─────────────┘  Icon: 📊

MOFU (Orange):
┌─────────────┐
│             │  Background: rgba(230, 126, 34, 0.2)
│   #e67e22   │  Text: #e67e22
│   🟧        │  Border: 1px solid #e67e22
└─────────────┘  Icon: 📈

BOFU (Red):
┌─────────────┐
│             │  Background: rgba(231, 76, 60, 0.2)
│   #e74c3c   │  Text: #e74c3c
│   🟥        │  Border: 1px solid #e74c3c
└─────────────┘  Icon: 💰

RETENTION (Dark Gray):
┌─────────────┐
│             │  Background: rgba(52, 73, 94, 0.2)
│   #34495e   │  Text: #34495e
│   ⬛        │  Border: 1px solid #34495e
└─────────────┘  Icon: 🔄
```

---

## Layout Flow Diagram

```
SECTION BLOCK
│
├── Title Row (flex: space-between)
│   ├── Section Title (left)
│   └── Type Badge (right)
│
├── Fields (recursive rendering)
│   ├── field1: value
│   ├── field2: value
│   └── field3: value
│
├── METADATA ROW 1 (flex: wrap, gap: 4px)
│   ├── Tag 1 ────┐
│   ├── Tag 2     ├── Always visible
│   ├── Tag 3     │
│   ├── Funnel ID ┘
│   └── [Funnel Level - MISSING]
│
├── METADATA ROW 2 (separate container)
│   ├── Title: "✓ Provides Structured Data:"
│   ├── Schema 1 ──┐
│   ├── Schema 2   ├── Always visible
│   └── Schema 3 ──┘
│
└── COMPONENTS SECTION (collapsible)
    ├── Header (flex: space-between)
    │   ├── "📦 Components (N)" (left)
    │   └── [Show/Hide Button] (right)
    │
    └── Component List (max-height: 0 → 1000px)
        ├── Component 1
        │   ├── Name + Type Badge
        │   ├── Fields (collapsible)
        │   └── Metadata Row
        │       ├── Tags ─────┐
        │       ├── Funnel ID ├── Always visible
        │       └── URL ──────┘
        │       └── [Funnel Level - MISSING]
        │
        └── Component 2
            └── (same structure)
```

---

## Interaction States

### Non-Interactive Elements (Static Display)
- ✅ Tags badges (no hover, no click)
- ✅ Sales Funnel ID badges (no hover, no click)
- ✅ Structured Data badges (no hover, no click)
- ⚠️ URL badges (cursor: pointer, but no handler)

### Interactive Elements (Collapsible)
- ✅ Component list (Show/Hide button)
- ✅ Component fields (Show/Hide button)
- ✅ Alternative language sections (dropdown toggle)

### Visual Feedback on Interaction
```
COLLAPSED STATE:
┌────────────────────────────┐
│ 📦 Components (3) [Show ▼] │
└────────────────────────────┘
     max-height: 0
     button bg: rgba(255,255,255,0.1)

EXPANDED STATE:
┌────────────────────────────┐
│ 📦 Components (3) [Hide ▲] │
│                            │
│ ┌────────────────────────┐ │
│ │ Component 1            │ │
│ └────────────────────────┘ │
│ ┌────────────────────────┐ │
│ │ Component 2            │ │
│ └────────────────────────┘ │
└────────────────────────────┘
     max-height: 1000px
     button bg: rgba(52,152,219,0.2) (blue highlight)
     transition: max-height 0.3s ease
```

---

## Spacing and Padding Reference

```
SECTION BLOCK
┌────────────────────────────────┐
│ ← padding: 12px              → │
│ ↑                              │
│ margin: 4px 0                  │
│ ↓                              │
│ border-left: 4px solid (color) │
│ background: (color)15          │
│                                │
│ Fields area                    │
│                                │
│ ─────────────────────────────  │ ← border-top: 1px, margin-top: 8px
│ ↑ padding-top: 8px             │
│ Metadata Row 1                 │
│ (flex, gap: 4px)               │
│ ↓                              │
│ ─────────────────────────────  │ ← border-top: 1px, margin-top: 8px
│ ↑ padding-top: 8px             │
│ Metadata Row 2                 │
│ ↓                              │
│ ─────────────────────────────  │ ← border-top: 1px, margin-top: 8px
│ Components section             │
└────────────────────────────────┘

COMPONENT NODE
┌────────────────────────────────┐
│ ← padding: 8px 12px          → │
│ margin-bottom: 6px             │
│ border-left: 3px solid (color) │
│ background: rgba(0,0,0,0.05)   │
│                                │
│ Name (margin-bottom: 4px)      │
│ Type Badge (margin-bottom: 4px)│
│                                │
│ ─────────────────────────────  │ ← border-top: 1px, margin-top: 6px
│ Fields section (padding-top: 6px)
│                                │
│ Metadata Row (margin-top: 6px) │
│ (flex, gap: 4px)               │
└────────────────────────────────┘
```

---

## Quick Reference: Where Each Field Appears

| Field | Section-Level | Component-Level | Notes |
|-------|--------------|-----------------|-------|
| `tags` | ✅ Blue pills | ✅ Blue pills | Always visible, flex-wrap |
| `salesFunnelId` | ✅ Gold badge + 🎯 | ✅ Gold badge + 🎯 | Always visible |
| `salesFunnelLevel` | ❌ **MISSING** | ❌ **MISSING** | Should combine with ID |
| `structured_data` | ✅ Green badges + title | ❌ Not shown | Section-level only |
| `url` | ❌ Not applicable | ✅ Green badge + 🔗 | Component-level only |
| `type` | ✅ Type badge (header) | ✅ Type badge (colored) | Both levels |
| `title/name` | ✅ Section title | ✅ Component name | Both levels |
| `fields` | ✅ Inline render | ✅ Collapsible | Both levels |
| `components` | ✅ Collapsible list | N/A | Section contains components |

---

## File Reference

**Primary Implementation:** `editor/frontend/graph-multilang.js`

**Function Locations:**
- `createSectionBlock()` - Lines 856-1101
  - Metadata Row 1: Lines 922-970 (tags + salesFunnelId)
  - Metadata Row 2: Lines 972-1020 (structured_data)
- `createComponentNode()` - Lines 1104-1319
  - Metadata Row: Lines 1251-1316 (tags + salesFunnelId + url)

**Missing Implementation:**
- `salesFunnelLevel` at section-level (should be added around line 967)
- `salesFunnelLevel` at component-level (should be added around line 1293)

---

**Document Purpose:** Visual reference for developers and designers
**Last Updated:** 2026-02-12
**Status:** Complete - ready for implementation
