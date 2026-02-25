# ADR-008: Universal Fingerprint System for Website Intelligence

**Date:** `2026-01-24`
**Status:** `Proposed`

---

## 1. Context and Problem Statement

ASTROFORGE aims to be a framework capable of generating **any kind of website** with **any visual style**. The current approach uses:

1. **Semantic variants** on components (e.g., `variant="enterprise"`, `variant="split"`)
2. **Component-specific props** that grow with each new design requirement
3. **Monolithic CSS blocks** that define each variant's complete styling

### The Scaling Problem

This approach fails to scale:

```
Current Reality:
More website designs → More props per component → More CSS variants → More documentation
Result: Exponential complexity growth
```

**Concrete issues:**

1. **Prop explosion:** Each new website style requires new props. The hero component already has 15+ props, many overlapping with variants.

2. **CSS bloat:** Each variant requires a monolithic CSS block. Adding "Stripe-style hero" means 100+ new CSS lines.

3. **Finite coverage:** No matter how many variants we add, there's always a design we can't express.

4. **Documentation overload:** Users must learn variant names and prop combinations. AI must guess correct combinations.

5. **Tight coupling:** Props and CSS are tightly coupled. Changing one requires changing the other.

### Beyond Visual Layout

The problem extends beyond section styling. ASTROFORGE currently lacks:

- A way to classify **what kind of website** this is (e-commerce, SaaS, documentation)
- A method to detect **what collections exist** (blog, products, team) from analysis
- Integration between layout system and **sales funnel** features (ADR-007)
- Connection between layout and **structured data** generation (ADR-001)
- **3D visualization** of website structure from different perspectives

### The Vision

We need a system that can:

1. **Describe** any UI element using dimensional primitives (not semantic variants)
2. **Extract** these dimensions from any existing website
3. **Generate** new designs by manipulating dimensions (AI creativity)
4. **Classify** entire websites by archetype and content structure
5. **Integrate** with existing ASTROFORGE features (funnels, schemas, interlinking)
6. **Visualize** the website from multiple analytical perspectives

---

## 2. Decision Drivers

*   **Driver 1: Infinite Flexibility** - Must support any website design without code changes
*   **Driver 2: AI-Native Interface** - AI must be able to manipulate designs efficiently (vectors > YAML)
*   **Driver 3: Human Simplicity** - Humans should only edit content, never layout
*   **Driver 4: CSS Stability** - CSS file size must not grow with new designs
*   **Driver 5: Feature Integration** - Must connect with funnels, schemas, and interlinking
*   **Driver 6: Analytical Power** - Must enable deep website analysis and visualization
*   **Driver 7: Bidirectional** - Must both create websites AND learn from existing websites

---

## 3. Considered Options

### Option 1: Extend Current Variant System (Rejected)

Continue adding variants and props to handle new designs.

*   **Pros:**
    *   No architectural change required
    *   Familiar pattern for developers
*   **Cons:**
    *   Exponential complexity growth
    *   CSS becomes unmaintainable
    *   Can never achieve 100% coverage
    *   AI must guess variant combinations
    *   No path to website-level intelligence

### Option 2: Tailwind-in-Config (Rejected)

Put Tailwind utility classes directly in YAML configuration.

*   **Pros:**
    *   Maximum flexibility per instance
    *   No custom CSS needed
*   **Cons:**
    *   YAML becomes unreadable (`class: "flex items-center justify-between px-4 py-2..."`)
    *   Violates separation of content and presentation
    *   Requires Tailwind knowledge to configure
    *   No semantic meaning for AI to understand
    *   No path to extraction or analysis

### Option 3: Universal Fingerprint System (Chosen)

Define **dimensional primitives** for every UI element. Components read dimensions and output data attributes. CSS uses atomic rules that compose. AI manipulates dimensions via vectors.

*   **Pros:**
    *   Fixed CSS footprint (atomic rules compose infinitely)
    *   AI manipulates vectors efficiently
    *   Humans edit only content
    *   Bidirectional: create AND extract
    *   Integrates with all ASTROFORGE features
    *   Enables 3D visualization
    *   Hierarchical: Section → Page → Website
*   **Cons:**
    *   Significant architectural change
    *   Requires complete component refactor
    *   New mental model for framework
    *   MCP server development required

---

## 4. Decision Outcome

**Chosen option:** Universal Fingerprint System

We will implement a hierarchical fingerprint system operating at three levels:

```
┌─────────────────────────────────────────────────────────────────────┐
│  LEVEL 3: WEBSITE FINGERPRINT                                       │
│  What kind of website? (archetype, collections, navigation)         │
└───────────────────────────────┬─────────────────────────────────────┘
                                ↓ influences
┌───────────────────────────────────────────────────────────────────────┐
│  LEVEL 2: PAGE FINGERPRINT                                          │
│  What kind of page? (archetype, funnel position, linking role)      │
└───────────────────────────────┬─────────────────────────────────────┘
                                ↓ influences
┌───────────────────────────────────────────────────────────────────────┐
│  LEVEL 1: SECTION FINGERPRINT                                       │
│  How does it look/behave? (layout, visual, behavioral, semantic)    │
└─────────────────────────────────────────────────────────────────────┘
```

### 4.1 Three-Layer Configuration Architecture

Configuration separates into three files:

| Layer | File | Purpose | Editor |
|-------|------|---------|--------|
| **Content** | `pages/*.yaml` | Text, images, URLs | Human |
| **Fingerprint** | `fingerprints/*.yaml` | Dimensional layout | AI |
| **Theme** | `theme.css` | Visual tokens | AI |

**Content Layer (Human-Readable):**
```yaml
# pages/home.yaml
sections:
  - type: "hero"
    id: "hero-main"
    fingerprint: "hero-home"  # Reference to fingerprint
    content:
      headline: "Build the Better Web"
      subheadline: "AI-native static sites"
      buttons:
        - text: "Get Started"
          url: "/start/"
```

**Fingerprint Layer (Dimensional):**
```yaml
# fingerprints/hero-home.yaml
type: hero
dimensions:
  container:
    width: wide
    padding_y: xl
  text:
    position: center
    alignment: center
    max_width: two-thirds
  media:
    type: none
    position: behind
  background:
    type: gradient
    overlay: dark-50
  cta:
    count: 2
    layout: inline
    primary_style: solid
  funnel:
    role: entry
    stage: awareness
  structured_data:
    contributes_to: [WebPage]
```

**Theme Layer (CSS Tokens):**
```css
/* theme.css */
:root {
  --color-primary: #8b5cf6;
  --hero-bg: linear-gradient(135deg, #1a1a2e, #16213e);
  --hero-headline-size: clamp(2.5rem, 6vw, 4.5rem);
}
```

### 4.2 Atomic Dimensional CSS

CSS transforms from monolithic variants to atomic dimensions:

**Before (variant-based):**
```css
.hero-section[data-variant="enterprise"] {
  /* 100+ lines of everything */
}
```

**After (dimension-based):**
```css
/* Each rule handles ONE dimension */
[data-text-position="left"] { justify-content: flex-start; }
[data-text-position="center"] { justify-content: center; }
[data-text-position="right"] { justify-content: flex-end; }

[data-media-position="right"] { grid-template-columns: 1fr 1fr; }
[data-media-position="behind"] .section-media { position: absolute; inset: 0; }

[data-background-type="gradient"] { background: var(--section-bg-gradient); }
```

**Result:** Any combination of dimensions creates a unique layout. No new CSS for new designs.

### 4.3 AI Adapter via Model Context Protocol (MCP)

AI interacts through an MCP server with vector-based manipulation:

```
┌─────────────────────────────────────────────────────────────────────┐
│                        AI ADAPTER (MCP Server)                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  VECTOR INTERFACE                                                   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ [0.5, 0.0, 0.66, 1.0, 0.5, 0.7, ...]                        │   │
│  │   ↓    ↓    ↓     ↓    ↓    ↓                               │   │
│  │  text media text  bg  cta  cta                              │   │
│  │  pos  pos  width type count layout                          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                              ↕                                      │
│  DIMENSION TRANSLATOR                                               │
│  Converts: vectors ↔ fingerprint YAML ↔ config files               │
│                              ↕                                      │
│  MCP TOOLS                                                          │
│  • get_section_schema(type) → dimensional schema                    │
│  • get_fingerprint(section_id) → current fingerprint                │
│  • set_fingerprint(section_id, fingerprint) → apply                 │
│  • set_dimension(section_id, dim, value) → single change            │
│  • extract_fingerprint(url, selector) → learn from URL              │
│  • preview() → render preview                                       │
│  • commit() → write to config                                       │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

**Why vectors?**
- AI can manipulate continuous spaces efficiently
- Enables interpolation between designs
- Supports gradient descent toward target design
- Random exploration within valid parameter space

### 4.4 Site-Wide Fingerprinting

Beyond sections, fingerprints describe entire websites:

**Website Archetype Dimensions:**
```yaml
archetype:
  primary: [e-commerce, saas, agency, blog, documentation, portfolio,
            directory, community, landing, corporate, educational, event]
  modifiers: [multilingual, multi-tenant, membership, marketplace]

structure:
  type: [single-page, multi-page, hybrid, documentation]
  depth: [flat, shallow, deep]
  navigation: [topnav, sidebar, megamenu, tabs, breadcrumb-driven]
```

**Collection Fingerprints:**
```yaml
collections:
  - type: blog
    aliases: [posts, articles, news]
    item_schema: BlogPosting
    has_categories: true
    has_tags: true

  - type: products
    aliases: [shop, store, catalog]
    item_schema: Product
    has_variants: true
    has_reviews: true
```

**Opinionated Presets:**
```yaml
preset: saas-product
inherits:
  archetype: saas
  collections: [blog, docs, changelog]
pages:
  required: [home, pricing, features, docs]
funnel:
  awareness: [home, blog, features]
  consideration: [features, pricing, docs]
  decision: [pricing, signup, demo]
```

### 4.5 Framework Feature Integration

Fingerprints connect with existing ASTROFORGE features:

**Sales Funnel Integration (ADR-007):**
```yaml
# Per-section funnel fingerprint
funnel:
  role: [entry, nurture, converter, retention, none]
  stage: [awareness, consideration, decision, retention]
  cta_targets:
    - { page: "/pricing/", stage: decision }
```

**Structured Data Integration (ADR-001):**
```yaml
# Per-section schema fingerprint
structured_data:
  primary_type: FAQPage
  contributes_to: [WebPage, Organization]
  entity_links:
    - { property: "author", target: "/team/john/" }
```

**Interlinking Integration:**
```yaml
# Per-page interlinking fingerprint
interlinking:
  page_role: [hub, spoke, gateway, orphan, bridge]
  semantic_relationships:
    - { type: "parent", target: "/services/" }
    - { type: "sibling", targets: ["/web-design/", "/seo/"] }
```

### 4.6 3D Visualization Views

Fingerprint data enables four analytical visualizations:

| View | Purpose | Data Source |
|------|---------|-------------|
| **Sales Funnel** | Conversion paths through website | Funnel fingerprints |
| **Conversion Terrain** | 3D landscape where height = conversion potential | Page conversion roles |
| **Interlinking Galaxy** | Network graph of all internal links | Interlinking fingerprints |
| **Structured Data Graph** | Schema.org knowledge graph | Schema fingerprints |

**Combined Dashboard:** All four views in a single interface with filtering, drill-down, and metrics bar.

### Positive Consequences

*   **Infinite flexibility** without code changes - any design via dimension combinations
*   **Fixed CSS footprint** - atomic rules compose infinitely
*   **AI efficiency** - vector manipulation faster than YAML editing
*   **Human simplicity** - content-only editing
*   **Bidirectional** - create websites AND learn from existing ones
*   **Deep analytics** - 3D visualization from multiple perspectives
*   **Feature unity** - funnels, schemas, linking all connected through fingerprints

### Negative Consequences

*   **Major refactor** - all 50+ components must be updated
*   **New mental model** - team must learn dimensional thinking
*   **MCP development** - significant new infrastructure
*   **Migration path** - existing projects need conversion strategy
*   **Initial overhead** - more files (content + fingerprint + theme)

---

## 5. Implementation Plan

### Phase A: Section-Level Fingerprints
1. Define dimensional schemas for all 50+ section types
2. Document valid values for each dimension
3. Create vector encoding specification
4. Add funnel and schema dimensions

### Phase B: Atomic CSS Refactor
1. Convert `master.css` from variants to dimensions
2. Implement cascading theme token system
3. Validate all dimension combinations work correctly
4. Achieve zero CSS growth for new designs

### Phase C: Component Refactor
1. Update Astro components to read fingerprint dimensions
2. Output `data-*` attributes for each dimension
3. Remove all variant-based conditional logic
4. Add funnel and schema contribution metadata

### Phase D: Page-Level Fingerprints
1. Define page archetype schemas
2. Implement funnel position detection
3. Create section composition fingerprints
4. Build interlinking role classification

### Phase E: Website-Level Fingerprints
1. Define website archetype schemas
2. Create collection type fingerprints
3. Build preset system for common website types
4. Implement navigation pattern detection

### Phase F: AI Adapter (MCP)
1. Build MCP server with fingerprint tools
2. Implement vector ↔ YAML translation
3. Create preview generation
4. Support all three hierarchy levels
5. Add bulk operations

### Phase G: Fingerprint Extraction
1. Build screenshot analysis pipeline
2. Develop vision model prompts for dimension detection
3. CSS value extraction and token mapping
4. Website archetype detection from homepage
5. Collection type inference from navigation

### Phase H: 3D Visualization Engine
1. Build sales funnel view renderer
2. Build conversion terrain view
3. Build interlinking galaxy view
4. Build structured data knowledge graph
5. Create combined dashboard
6. Add interactive filtering and drill-down

### Phase I: Knowledge Base
1. Analyze 1000+ websites for dimensional coverage
2. Discover new dimensions from patterns
3. Expand schemas based on findings
4. Build preset library from common patterns

---

## 6. Validation

This decision is validated when:

### Section Level
| Metric | Target | Validation Method |
|--------|--------|-------------------|
| New layouts requiring new CSS | 0 | Attempt 10 random website clones |
| Dimension coverage | 95%+ | Test against 100 random sections |
| Clone time | < 1 minute per section | Time trial |

### Page Level
| Metric | Target | Validation Method |
|--------|--------|-------------------|
| Page archetype detection | 90%+ accuracy | Test against labeled dataset |
| Funnel position detection | 85%+ accuracy | Manual review of 50 pages |

### Website Level
| Metric | Target | Validation Method |
|--------|--------|-------------------|
| Website archetype detection | 90%+ accuracy | Test against 100 websites |
| Collection type inference | 95%+ accuracy | Navigation analysis test |

### AI & Visualization
| Metric | Target | Validation Method |
|--------|--------|-------------------|
| AI creative capability | Full dimensional freedom | Generate 10 original designs |
| Visualization render time | < 2 seconds | Performance test |
| Maximum graph nodes | 10,000+ | Stress test |

### Ultimate Tests

1. **Layout Replication:** AI recreates any screenshot with 95%+ fidelity, no new code
2. **Website Classification:** System identifies archetype, collections, navigation in 30 seconds
3. **Funnel Analysis:** 3D view correctly shows top 3 conversion contributors
4. **Creative Generation:** "SaaS website, dark aesthetic" produces valid fingerprints at all levels

---

## References

- [VISION.md Section 11: The Fingerprint System](../DOCUMENTS/VISION.md#11-the-fingerprint-system-universal-layout-intelligence)
- [ADR-001: Structured Data Architecture](./ADR-001-structured-data-architecture.md)
- [ADR-006: Acrobatic Component Architecture](./ADR-006-acrobatic-component-architecture.md)
- [ADR-007: Sales Funnel System](./ADR-007-sales-funnel-system.md)
- Model Context Protocol (MCP) specification
- Shazam audio fingerprinting algorithm (conceptual inspiration)

---

## Appendix A: Hero Section Dimensional Schema

Complete schema for reference (other sections follow similar pattern):

```yaml
hero:
  container:
    width: [narrow, medium, wide, full]
    padding_y: [none, sm, md, lg, xl, 2xl, 3xl]
    padding_x: [none, sm, md, lg, xl]

  text:
    position: [left, center, right]
    alignment: [start, center, end]
    max_width: [narrow, half, two-thirds, three-quarters, full]
    vertical_align: [top, center, bottom]

  media:
    type: [none, image, video, illustration, code, mockup]
    position: [none, left, right, behind, below, above, floating]
    size: [small, medium, half, large, full]
    aspect: [auto, square, landscape, portrait, wide, ultrawide]
    frame: [none, browser, phone, tablet, shadow, rounded]

  background:
    type: [none, solid, gradient, image, video, pattern]
    overlay: [none, dark-25, dark-50, dark-75, light-25, light-50, gradient-bottom]
    blur: [true, false]
    fixed: [true, false]

  eyebrow:
    show: [true, false]
    style: [text, pill, outlined, tag, icon-left, icon-right]

  headline:
    size: [md, lg, xl, 2xl, 3xl, massive]
    weight: [normal, medium, semibold, bold, extrabold, black]
    effect: [none, gradient, highlight, underline, typewriter]

  cta:
    count: [0, 1, 2, 3, 4]
    layout: [inline, stacked, spaced, with-input]
    primary_style: [solid, gradient, outline, ghost, glow]
    secondary_style: [solid, outline, ghost, text, arrow]
    size: [sm, md, lg, xl]

  stats:
    show: [true, false]
    position: [inline, below, sidebar, bottom-bar]
    style: [minimal, cards, bordered, icons]

  trust:
    logos: [true, false]
    rating: [true, false]
    users: [true, false]

  animation:
    entrance: [none, fade, slide-up, slide-down, scale, stagger]
    background_motion: [none, gradient-shift, particles, waves, parallax]

  funnel:
    role: [entry, nurture, converter, retention, none]
    stage: [awareness, consideration, decision, retention]

  structured_data:
    contributes_to: [WebPage, Organization, Product, Service, ...]
```

---

## Appendix B: Website Archetype Reference

| Archetype | Collections | Key Pages | Navigation |
|-----------|-------------|-----------|------------|
| **e-commerce** | products, categories, reviews | home, products, cart, checkout | topnav + categories |
| **saas** | blog, docs, changelog | home, pricing, features, signup | topnav + docs sidebar |
| **agency** | portfolio, team, blog | home, services, work, about, contact | topnav |
| **blog** | posts, authors, categories | home, archive, post, author | topnav + categories |
| **documentation** | docs, api, guides | home, getting-started, reference | sidebar |
| **portfolio** | projects, skills | home, work, about, contact | minimal topnav |
| **directory** | listings, categories | home, search, listing | search-focused |
| **educational** | courses, instructors | home, catalog, course, dashboard | topnav + dashboard |

---

*ADR Created: 2026-01-24*
*Authors: ASTROFORGE Team*
