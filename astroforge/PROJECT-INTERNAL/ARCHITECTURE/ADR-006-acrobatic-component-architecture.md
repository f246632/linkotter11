# ADR-006: Acrobatic Component Architecture

**Date:** `2026-01-20`
**Status:** `Accepted`

---

## 1. Context and Problem Statement

ASTROFORGE is a config-driven static site generator that aims to replicate the look and feel of any website through YAML configuration files. A naive approach would be to create dedicated components for each target website's design (e.g., `enterprise-hero`, `apple-hero`, `stripe-hero`). This leads to:

1. **Component explosion** - Dozens of functionally-identical components differing only in styling
2. **Maintenance burden** - Bug fixes and features must be applied to multiple component variants
3. **Pydantic model bloat** - Separate validation models for each style variant
4. **Inconsistent structured data** - Risk of some variants missing proper Schema.org markup
5. **Unclear extension path** - No guidance on when to create new vs. extend existing

The core question: **How do we achieve 100% visual likeness to any target website while maintaining a minimal, universal component library?**

## 2. Decision Drivers

*   **Driver 1:** Minimize component count - fewer components = less code = fewer bugs
*   **Driver 2:** Maintain SEO consistency - all variants must produce identical structured data
*   **Driver 3:** Enable rapid website cloning - new projects should require only CSS, not new components
*   **Driver 4:** Keep Pydantic models stable - validation logic should not change per visual style
*   **Driver 5:** Support incremental refinement - CSS can be improved over time toward 100% likeness

## 3. Considered Options

### Option 1: Style-Specific Components (Rejected)
Create dedicated components for each target website design (e.g., `enterprise-hero.astro`, `stripe-hero.astro`).

*   **Pros:**
    *   Complete control over HTML structure per design
    *   Simple mental model: one component per style
*   **Cons:**
    *   Component explosion (N websites × M sections = N×M components)
    *   Duplicated Pydantic validation logic
    *   Risk of structured data inconsistency
    *   Bug fixes must be applied multiple times
    *   No clear reuse strategy

### Option 2: Tailwind/Utility-Class Driven (Rejected)
Put all styling inline using Tailwind utility classes in the YAML config.

*   **Pros:**
    *   Maximum flexibility per-instance
    *   No CSS files needed
*   **Cons:**
    *   YAML becomes unreadable with long class strings
    *   Violates separation of content and presentation
    *   No theming support
    *   Requires Tailwind knowledge to configure sites
    *   Hard to maintain consistency across sections

### Option 3: Acrobatic Universal Components (Chosen)
Extend existing components with flexible props and CSS-driven variants. Achieve visual differentiation through project-specific CSS overrides.

*   **Pros:**
    *   Single source of truth per functional component
    *   Consistent structured data across all visual styles
    *   CSS-only changes for new target websites
    *   Props enable layout variations (columns, positions)
    *   `data-variant` attributes allow targeted CSS overrides
*   **Cons:**
    *   Requires disciplined CSS architecture
    *   Initial component enhancement investment
    *   CSS specificity management required

## 4. Decision Outcome

**Chosen option:** Acrobatic Universal Components

Components are designed to be "acrobatic" - capable of visually transforming into any style through:

1. **Layout props** in Pydantic models (e.g., `columns`, `layout`, `tab_position`)
2. **Variant identifiers** via `data-variant` attributes in templates
3. **CSS variable theming** for color/spacing customization
4. **Project-specific CSS overrides** for target-website-specific styling

### Positive Consequences
*   **Single Pydantic model per function** - HeroSectionContentModel works for enterprise, Stripe, Apple, etc.
*   **Guaranteed structured data** - All variants inherit the same JSON-LD generation
*   **CSS-only website cloning** - New projects require only a custom `master.css`
*   **Incremental improvement** - CSS can approach 100% likeness over multiple iterations
*   **Clear extension criteria** - Only create new components for genuinely new functionality

### Negative Consequences
*   **CSS complexity** - Project CSS must carefully override default styles
*   **Learning curve** - Developers must understand variant/prop system
*   **Initial overhead** - Existing components required enhancement

## 5. Implementation Plan

### 5.1 Component Enhancement Workflow

When cloning a target website:

1. **Analyze target sections** - Identify which existing components cover the functionality
2. **Check prop coverage** - Verify layout options exist (columns, positions, etc.)
3. **Add missing props** - Extend Pydantic model if layout flexibility is insufficient
4. **Update template** - Add `data-variant` and CSS variable support to Astro template
5. **Update master.css** - Add default (light theme) styling for new variants
6. **Create project CSS** - Override styles in `config/<project>/master.css` for target aesthetic

### 5.2 Two-Tier CSS Architecture

```
config/
├── master.css                      # DEFAULT: Light/blue theme, all variants
└── <project>/
    └── master.css                  # PROJECT: Overrides for target website aesthetic
```

**Generator behavior** (in `build_utils.py`):
1. Check for `config/<project>/master.css`
2. If exists → use project-specific CSS
3. If not → fall back to global `config/master.css`

### 5.3 Variant Naming Convention

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `data-variant` | Visual style variant | `enterprise`, `minimal`, `showcase` |
| `data-layout` | Structural layout | `split`, `centered`, `grid` |
| `data-background` | Background style | `dark`, `light`, `gradient` |
| `style="--var: value"` | Dynamic values | `--feature-columns: 4` |

### 5.4 Decision Tree: Extend vs. Create New

```
Is the section functionally different from existing components?
│
├─ NO → Extend existing component
│       ├─ Add layout prop if needed
│       ├─ Add data-variant for CSS targeting
│       └─ Style via project CSS
│
└─ YES → Consider new universal component
         ├─ Must serve multiple use cases (not project-specific)
         ├─ Must include Pydantic model
         ├─ Must include structured data support
         └─ Must have default styling in master.css
```

### 5.5 Example: Hero Section Acrobatics

**Single Pydantic Model:**
```python
class HeroSectionContentModel(BaseSectionContent):
    headline: str
    subheadline: Optional[str]
    buttons: List[ButtonModel]
    stats: List[HeroStatModel] = []  # Optional stats bar
    layout: Literal["default", "centered", "split", "enterprise"] = "default"
    background_color: Optional[str] = None
```

**Template with Variant Support:**
```astro
<section
  class="hero-section"
  data-variant={content.layout}
  data-background={content.background_color ? "custom" : "default"}
>
```

**Default master.css (light theme):**
```css
.hero-section[data-variant="enterprise"] {
  padding: 8rem 0;
  background: var(--color-primary);
}
```

**Project CSS (enterprise dark theme):**
```css
.hero-section[data-variant="enterprise"] {
  background: linear-gradient(135deg, var(--brand-primary) 0%, var(--brand-primary-dark) 100%);
}
```

## 6. Architectural Principles

### 6.1 Static Routes Over JavaScript Routing

**Principle:** We always favor static routes for every component. JavaScript routing should only be used when absolutely necessary.

**Rationale:**
- Static routes are SEO-friendly and crawlable
- Better Core Web Vitals (no JS execution needed for navigation)
- Works without JavaScript enabled
- Each route has its own URL for bookmarking and sharing
- Supports proper browser history navigation

**When to Use Static Routes:**
- Tab sections that display different content categories → Each tab should be a separate static page
- Blog category filters → Each category gets its own `/blog/category/<name>/` route
- Product filters → Each filter combination gets its own route
- Pagination → Each page gets its own route (`/blog/page/2/`, etc.)

**When JavaScript Routing is Acceptable:**
- Real-time data updates that must happen without page reload
- Client-side state that doesn't need to be shareable via URL
- Smooth transitions between states where full page reload is jarring

**When JavaScript Routing is Used, Requirements:**
1. Must include proper navigation structured data (BreadcrumbList)
2. Must update URL via History API for shareability
3. Must provide fallback for no-JS scenarios

### 6.2 Automatic Navigation Structured Data

**Principle:** Navigation structured data (BreadcrumbList, SiteNavigationElement) should be automatically generated for all navigation components on the page.

**Implementation:**
- The base layout should automatically inject `SiteNavigationElement` structured data from the site config
- Page-level breadcrumbs should automatically generate `BreadcrumbList` structured data
- Any in-page navigation (tabs, sub-navigation) that links to real URLs should include navigation structured data

**Scope:**
- Main navbar → `SiteNavigationElement`
- Breadcrumbs → `BreadcrumbList`
- Footer navigation → `SiteNavigationElement` (secondary)
- Tab navigation with static routes → `SiteNavigationElement` (tertiary)

## 7. Validation

This decision is validated when:

1. **Component count stability** - New website clones require 0 new section components
2. **CSS-only differentiation** - Visual likeness achieved through CSS changes only
3. **Structured data consistency** - All projects pass JSON-LD validation regardless of styling
4. **Iteration velocity** - Time to achieve 90% visual likeness decreases with each clone
5. **Model stability** - Pydantic models remain unchanged across multiple projects

**Success metrics:**
- Clone a new website design in < 1 day using only CSS
- Zero Pydantic model changes for purely visual differences
- 100% structured data test pass rate across all project variants

---

## References

- Previous approach (rejected): Style-specific components created in initial attempt
- Component registry pattern: [ADR-002](./ADR-002-component-registry-pattern.md)
- CSS architecture: `config/master.css` and `config/<project>/master.css`
- Build system: `src_py/generator/build_utils.py` lines 108-139
