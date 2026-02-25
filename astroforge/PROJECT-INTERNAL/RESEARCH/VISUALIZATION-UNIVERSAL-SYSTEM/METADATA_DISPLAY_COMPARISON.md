# Metadata Display Comparison: Current vs. Expected

## Current State (What's Displayed)

### Section-Level Metadata
```
┌─────────────────────────────────────────────────┐
│ Hero Section                          [hero]    │
│                                                  │
│ title: "Welcome to Our Platform"                │
│ description: "Transform your business..."       │
│ cta_text: "Get Started"                         │
│                                                  │
├──────────────────────────────────────────────────┤
│ 🏷️ conversion  🏷️ hero  🎯 awareness          │  ✅ DISPLAYED
├──────────────────────────────────────────────────┤
│ ✓ Provides Structured Data:                     │  ✅ DISPLAYED
│   WebPage  Organization                         │
└──────────────────────────────────────────────────┘
```

**Missing:** `salesFunnelLevel` (e.g., "TOFU", "MOFU", "BOFU")

---

### Component-Level Metadata
```
┌─────────────────────────────────────────────────┐
│ Primary CTA Button                              │
│ [feature]                                       │
│                                                  │
│ 📋 Fields (3)                    [Show ▼]      │
│                                                  │
│ 🏷️ primary  🎯 awareness  🔗 /signup           │  ✅ DISPLAYED
└──────────────────────────────────────────────────┘
```

**Missing:** `salesFunnelLevel` (e.g., "TOFU")

---

## Expected State (With salesFunnelLevel)

### Option 1: Combined Badge (Recommended)

```
┌─────────────────────────────────────────────────┐
│ Hero Section                          [hero]    │
│                                                  │
│ title: "Welcome to Our Platform"                │
│ description: "Transform your business..."       │
│ cta_text: "Get Started"                         │
│                                                  │
├──────────────────────────────────────────────────┤
│ 🏷️ conversion  🏷️ hero  🎯 awareness (TOFU)   │  ← COMBINED
├──────────────────────────────────────────────────┤
│ ✓ Provides Structured Data:                     │
│   WebPage  Organization                         │
└──────────────────────────────────────────────────┘
```

**Advantage:** Compact, shows relationship between ID and level

---

### Option 2: Separate Badges

```
┌─────────────────────────────────────────────────┐
│ Hero Section                          [hero]    │
│                                                  │
│ title: "Welcome to Our Platform"                │
│ description: "Transform your business..."       │
│ cta_text: "Get Started"                         │
│                                                  │
├──────────────────────────────────────────────────┤
│ 🏷️ conversion  🏷️ hero                         │
│ 🎯 awareness  📊 TOFU                           │  ← SEPARATE BADGES
├──────────────────────────────────────────────────┤
│ ✓ Provides Structured Data:                     │
│   WebPage  Organization                         │
└──────────────────────────────────────────────────┘
```

**Advantage:** More visual prominence for funnel stage

**Suggested colors for salesFunnelLevel:**
- **TOFU** (Top of Funnel): Light purple `rgba(155, 89, 182, 0.2)` / `#9b59b6`
- **MOFU** (Middle): Light orange `rgba(230, 126, 34, 0.2)` / `#e67e22`
- **BOFU** (Bottom): Light red `rgba(231, 76, 60, 0.2)` / `#e74c3c`

---

### Option 3: Tooltip on Hover

```
┌─────────────────────────────────────────────────┐
│ Hero Section                          [hero]    │
│                                                  │
│ title: "Welcome to Our Platform"                │
│ description: "Transform your business..."       │
│ cta_text: "Get Started"                         │
│                                                  │
├──────────────────────────────────────────────────┤
│ 🏷️ conversion  🏷️ hero  🎯 awareness          │
│                              └─ Hover shows:    │
│                                 "TOFU (Top of   │
│                                  Funnel)"       │
├──────────────────────────────────────────────────┤
│ ✓ Provides Structured Data:                     │
│   WebPage  Organization                         │
└──────────────────────────────────────────────────┘
```

**Advantage:** No UI clutter, discoverable on interaction

**Disadvantage:** Less visible, requires interaction

---

## Color Palette Reference

### Current Metadata Colors
| Type | Background | Text | Border | Emoji |
|------|-----------|------|--------|-------|
| Tags | `rgba(52, 152, 219, 0.2)` | `#3498db` (blue) | `#3498db` | None |
| Funnel ID | `rgba(241, 196, 15, 0.2)` | `#f1c40f` (gold) | `#f1c40f` | 🎯 |
| Structured Data | `#48bb7820` | `#2F855A` (green) | `#48bb7840` | ✓ |
| URL | `rgba(46, 204, 113, 0.2)` | `#2ecc71` (green) | `#2ecc71` | 🔗 |

### Proposed Funnel Level Colors
| Level | Background | Text | Border | Emoji | Meaning |
|-------|-----------|------|--------|-------|---------|
| TOFU | `rgba(155, 89, 182, 0.2)` | `#9b59b6` (purple) | `#9b59b6` | 📊 | Top of Funnel |
| MOFU | `rgba(230, 126, 34, 0.2)` | `#e67e22` (orange) | `#e67e22` | 📈 | Middle of Funnel |
| BOFU | `rgba(231, 76, 60, 0.2)` | `#e74c3c` (red) | `#e74c3c` | 💰 | Bottom of Funnel |
| Retention | `rgba(52, 73, 94, 0.2)` | `#34495e` (dark gray) | `#34495e` | 🔄 | Post-Purchase |

---

## Side-by-Side Comparison

### Current Display
```
🏷️ tag1  🏷️ tag2  🎯 awareness
```
**Data shown:** tags, funnel ID
**Data missing:** funnel level

### Option 1: Combined
```
🏷️ tag1  🏷️ tag2  🎯 awareness (TOFU)
```
**Change:** Added level in parentheses

### Option 2: Separate Badges
```
🏷️ tag1  🏷️ tag2  🎯 awareness  📊 TOFU
```
**Change:** Added separate badge with distinct color

### Option 3: Enhanced Tooltip
```
🏷️ tag1  🏷️ tag2  🎯 awareness*
                            └─ *Hover for stage info
```
**Change:** Added hover interaction

---

## Implementation Complexity

| Option | Complexity | Lines of Code | Visual Impact | Discoverability |
|--------|-----------|---------------|---------------|-----------------|
| **Option 1: Combined** | Low | ~5 lines | Medium | High ✅ |
| **Option 2: Separate** | Medium | ~20 lines | High | High ✅ |
| **Option 3: Tooltip** | High | ~50 lines | Low | Low ⚠️ |

**Recommendation:** **Option 1 (Combined Badge)** for fastest implementation with good UX.

---

## Code Change Preview

### Current Code (Lines 952-968)
```javascript
// Section-level sales funnel
if (section.salesFunnelId) {
    const funnelBadge = document.createElement('span');
    funnelBadge.style.cssText = `
        /* ... styling ... */
    `;
    funnelBadge.textContent = `🎯 ${section.salesFunnelId}`;
    metadataContainer.appendChild(funnelBadge);
}
```

### Proposed Change (Option 1: Combined)
```javascript
// Section-level sales funnel (with level)
if (section.salesFunnelId) {
    const funnelBadge = document.createElement('span');
    funnelBadge.style.cssText = `
        /* ... styling ... */
    `;

    // Combine ID and level if available
    let funnelText = `🎯 ${section.salesFunnelId}`;
    if (section.salesFunnelLevel) {
        funnelText += ` (${section.salesFunnelLevel})`;
    }

    funnelBadge.textContent = funnelText;
    metadataContainer.appendChild(funnelBadge);
}
```

**Change:** 4 additional lines, backward compatible

---

## Real-World Examples

### E-commerce Product Page

**Current:**
```
🏷️ product  🏷️ ecommerce  🎯 purchase-intent
```

**With Level:**
```
🏷️ product  🏷️ ecommerce  🎯 purchase-intent (BOFU)
```
**Insight:** Immediately clear this is a bottom-funnel conversion page.

---

### Blog Post

**Current:**
```
🏷️ blog  🏷️ seo  🎯 awareness
```

**With Level:**
```
🏷️ blog  🏷️ seo  🎯 awareness (TOFU)
```
**Insight:** Clearly identifies this as top-funnel educational content.

---

### Pricing Page

**Current:**
```
🏷️ pricing  🎯 decision
```

**With Level:**
```
🏷️ pricing  🎯 decision (BOFU)
```
**Insight:** Shows this is a late-stage conversion page.

---

## Accessibility Considerations

### Current Implementation
- Visual only (colored badges)
- No ARIA labels
- No screen reader support

### Recommended Additions
```javascript
funnelBadge.setAttribute('role', 'status');
funnelBadge.setAttribute('aria-label', `Sales funnel stage: ${section.salesFunnelId} - ${section.salesFunnelLevel}`);
```

---

## Testing Checklist

When implementing salesFunnelLevel display:

- [ ] Display shows when `salesFunnelLevel` is defined
- [ ] Display gracefully omitted when field is null/undefined
- [ ] Styling matches existing metadata badges
- [ ] Color differentiation clear (if using separate badge)
- [ ] Text readable at 0.65rem - 0.7rem font size
- [ ] Works in both section-level and component-level contexts
- [ ] No layout breaks with long level names
- [ ] Responsive on narrow viewports
- [ ] ARIA labels present for accessibility
- [ ] Tooltip works (if implementing Option 3)

---

## Migration Path

### Phase 1: Add Display (No Breaking Changes)
- Add salesFunnelLevel rendering
- Backward compatible (works with/without field)
- Default to existing behavior if field missing

### Phase 2: Update Sample Data
- Add salesFunnelLevel to demo configs
- Update documentation
- Show examples in editor

### Phase 3: Validation
- Add schema validation for valid level values
- Warn if ID and level mismatch (e.g., "retention" + "TOFU")
- Suggest level based on ID if missing

---

**Document Status:** Complete comparison of current vs. expected state
**Recommendation:** Implement Option 1 (Combined Badge) for immediate value
**Files to Modify:**
- `editor/frontend/graph-multilang.js` (lines 952-968, 1279-1294)
- `editor/frontend/graph-v2.js` (similar changes)
- `editor/frontend/site-builder.js` (similar changes)
