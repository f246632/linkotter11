# Quick Reference: Metadata Display Issue

**TL;DR:** The `salesFunnelLevel` field is missing from the visualization. Here's how to fix it in 30 minutes.

---

## The Problem

```yaml
# In your YAML config:
sections:
  - type: hero
    salesFunnelId: awareness
    salesFunnelLevel: TOFU    # ← This field exists in data...
```

```
Current Display:
🎯 awareness

Expected Display:
🎯 awareness (TOFU)          # ← ...but doesn't show in UI
```

---

## The Fix (Copy-Paste Ready)

### File 1: `editor/frontend/graph-multilang.js`

#### Location A: Lines 952-968 (Section-Level)

**Find this:**
```javascript
funnelBadge.textContent = `🎯 ${section.salesFunnelId}`;
metadataContainer.appendChild(funnelBadge);
```

**Replace with:**
```javascript
// Combine ID and level if available
let funnelText = `🎯 ${section.salesFunnelId}`;
if (section.salesFunnelLevel) {
    funnelText += ` (${section.salesFunnelLevel})`;
}
funnelBadge.textContent = funnelText;

// Add ARIA label for accessibility
const ariaLabel = section.salesFunnelLevel
    ? `Sales funnel: ${section.salesFunnelId}, Stage: ${section.salesFunnelLevel}`
    : `Sales funnel: ${section.salesFunnelId}`;
funnelBadge.setAttribute('aria-label', ariaLabel);

metadataContainer.appendChild(funnelBadge);
```

---

#### Location B: Lines 1279-1294 (Component-Level)

**Find this:**
```javascript
funnelBadge.textContent = `🎯 ${component.salesFunnelId}`;
metadata.appendChild(funnelBadge);
```

**Replace with:**
```javascript
// Combine ID and level if available
let funnelText = `🎯 ${component.salesFunnelId}`;
if (component.salesFunnelLevel) {
    funnelText += ` (${component.salesFunnelLevel})`;
}
funnelBadge.textContent = funnelText;

// Add ARIA label for accessibility
const ariaLabel = component.salesFunnelLevel
    ? `Sales funnel: ${component.salesFunnelId}, Stage: ${component.salesFunnelLevel}`
    : `Sales funnel: ${component.salesFunnelId}`;
funnelBadge.setAttribute('aria-label', ariaLabel);

metadata.appendChild(funnelBadge);
```

---

### File 2: `editor/frontend/graph-v2.js`

**Repeat the same changes as above** in similar locations (search for `salesFunnelId`)

---

### File 3: `editor/frontend/site-builder.js`

**Repeat the same changes as above** in similar locations (search for `salesFunnelId`)

---

## Testing Checklist

```bash
# 1. Open the dashboard
open editor/index.html

# 2. Load a page with salesFunnelLevel defined
# Check: Does badge show "🎯 awareness (TOFU)"? ✅

# 3. Load a page WITHOUT salesFunnelLevel
# Check: Does badge still show "🎯 awareness"? ✅

# 4. Check component-level display
# Expand a component, check metadata badges ✅

# 5. Test responsiveness
# Narrow the browser window, check wrapping ✅
```

---

## Before/After Comparison

### Section-Level

**BEFORE:**
```
┌─────────────────────────────────────┐
│ Hero Section                [hero]  │
│ ...fields...                        │
├─────────────────────────────────────┤
│ 🏷️ hero  🎯 awareness              │  ← Missing level info
└─────────────────────────────────────┘
```

**AFTER:**
```
┌─────────────────────────────────────┐
│ Hero Section                [hero]  │
│ ...fields...                        │
├─────────────────────────────────────┤
│ 🏷️ hero  🎯 awareness (TOFU)       │  ← Level now visible!
└─────────────────────────────────────┘
```

---

### Component-Level

**BEFORE:**
```
┌─────────────────────────────────────┐
│ CTA Button              [feature]   │
│ 📋 Fields (3)          [Show ▼]    │
│ 🏷️ cta  🎯 decision               │  ← Missing level
└─────────────────────────────────────┘
```

**AFTER:**
```
┌─────────────────────────────────────┐
│ CTA Button              [feature]   │
│ 📋 Fields (3)          [Show ▼]    │
│ 🏷️ cta  🎯 decision (BOFU)        │  ← Level visible!
└─────────────────────────────────────┘
```

---

## Common Funnel Levels

| Level | Meaning | Example Use |
|-------|---------|-------------|
| **TOFU** | Top of Funnel | Blog posts, educational content |
| **MOFU** | Middle of Funnel | Product pages, comparisons |
| **BOFU** | Bottom of Funnel | Pricing, checkout, CTAs |
| **Retention** | Post-Purchase | Account pages, upsells |

---

## Files Modified

| File | Changes | Lines |
|------|---------|-------|
| `editor/frontend/graph-multilang.js` | 2 locations | +18 lines |
| `editor/frontend/graph-v2.js` | 2 locations | +18 lines |
| `editor/frontend/site-builder.js` | 2 locations | +18 lines |
| **Total** | **6 locations** | **+54 lines** |

---

## Estimated Time

- **Reading this guide:** 2 minutes
- **Making changes:** 15 minutes (copy-paste to 6 locations)
- **Testing:** 10 minutes
- **Total:** ~30 minutes

---

## What If Something Breaks?

### Symptom 1: "salesFunnelLevel is undefined" error

**Cause:** Trying to access field before null check
**Fix:** Make sure `if (section.salesFunnelLevel)` check is present

### Symptom 2: Badge shows "awareness (undefined)"

**Cause:** Concatenating before checking if field exists
**Fix:** Move null check BEFORE concatenation

### Symptom 3: Badge text too long, layout breaks

**Cause:** Long level names on narrow screens
**Solution:** Add CSS `max-width` or truncation

---

## Need More Details?

| Question | Read This Document |
|----------|-------------------|
| "What exactly is missing?" | `RESEARCH_STAGE_4_METADATA_DISPLAY_AUDIT.md` |
| "Show me visual examples" | `VISUAL_REFERENCE_METADATA_LOCATIONS.md` |
| "What are my implementation options?" | `METADATA_DISPLAY_COMPARISON.md` |
| "I want the full guide" | `STAGE_4_SUMMARY_AND_RECOMMENDATIONS.md` |
| "Overview of all research" | `README.md` |

---

## One-Liner Summary

**Add `salesFunnelLevel` display by concatenating it to existing `salesFunnelId` badges in 6 locations across 3 files.**

---

**Status:** Ready to implement
**Difficulty:** Low
**Risk:** Low (backward compatible)
**Value:** Medium (UI completeness)
