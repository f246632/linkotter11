# ADR-007: Sales Funnel System for Conversion Optimization

## Status

Accepted

## Date

2026-01-18

## Context

Websites have a natural conversion funnel where visitors move from awareness to consideration to decision. Currently, ASTROFORGE has no way to:

1. Model this funnel hierarchy in configuration
2. Automatically detect when funnel stages are disconnected
3. Ensure high-value conversion paths are properly linked
4. Prioritize selling pages over informational content when creating internal links

### The Problem

On a typical agency website:
- Homepage features mention "Web Development" but link to a blog post instead of the services page
- Services page exists but individual service landing pages don't
- No clear path from awareness → consideration → conversion
- Precompiler can't detect these missed opportunities because it doesn't understand funnel intent

### Business Impact

Every broken or missing funnel link is a lost conversion opportunity. A visitor interested in "SEO services" who lands on a blog post instead of a pricing page may never convert.

## Decision

Implement a **Sales Funnel System** with three levels and automatic opportunity detection.

### Funnel Levels

| Level | Name | Purpose | Example |
|-------|------|---------|---------|
| **L3** | Awareness | Introduce topics, create interest | Homepage feature cards |
| **L2** | Consideration | Detailed information, build trust | Services page sections |
| **L1** | Decision | Clear CTA, pricing, conversion | Individual service landing page |

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          CONVERSION FUNNEL                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   LEVEL 3 (Awareness)                                                    │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                     │
│   │ Web Feature │  │ SEO Feature │  │Brand Feature│                     │
│   │ id: "web"   │  │ id: "seo"   │  │ id: "brand" │                     │
│   └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                     │
│          │                │                │                             │
│          ▼                ▼                ▼                             │
│   LEVEL 2 (Consideration)                                                │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                     │
│   │ Web Section │  │ SEO Section │  │Brand Section│                     │
│   │ on Services │  │ on Services │  │ on Services │                     │
│   │ id: "web"   │  │ id: "seo"   │  │ id: "brand" │                     │
│   └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                     │
│          │                │                │                             │
│          ▼                ▼                ▼                             │
│   LEVEL 1 (Decision)                                                     │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                     │
│   │ /web-dev/   │  │ /seo/       │  │ /branding/  │                     │
│   │ isConversion│  │ isConversion│  │ isConversion│                     │
│   │ id: "web"   │  │ id: "seo"   │  │ id: "brand" │                     │
│   └──────┬──────┘  └──────┬──────┘  └──────┬──────┘                     │
│          │                │                │                             │
│          ▼                ▼                ▼                             │
│   ┌─────────────────────────────────────────────────────────────────┐   │
│   │                    CONVERSION (Contact/Checkout)                 │   │
│   │                    isConversion: true (fallback)                 │   │
│   └─────────────────────────────────────────────────────────────────┘   │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### New Properties

#### 1. `salesFunnelLevel` (Section/Component Property)

```yaml
# On a section
- type: "feature_grid"
  id: "features-hr"
  salesFunnelLevel: 3  # All features inside are L3
  content:
    features:
      - name: "Web Development"
        # Inherits salesFunnelLevel: 3 from section
```

```yaml
# On individual component (overrides section)
- type: "feature_grid"
  id: "features-hr"
  salesFunnelLevel: 3
  content:
    features:
      - name: "Web Development"
        salesFunnelLevel: 2  # This specific feature is L2, overrides section
```

**Valid values:** `1`, `2`, or `3`

#### 2. `salesFunnelId` (Section/Component Property)

Identifies which funnel chain an item belongs to. Used to link L3 → L2 → L1.

```yaml
- type: "feature_grid"
  salesFunnelLevel: 3
  content:
    features:
      - name: "Web Development"
        salesFunnelId: "web"  # Explicit ID
        tags:
          - web-development
          - frontend
      - name: "SEO Optimization"
        # No explicit ID - will use first tag: "seo"
        tags:
          - seo
          - marketing
```

**Derivation rules:**
1. If `salesFunnelId` is explicitly set → use it
2. If not set but `tags` exist → use first tag as ID
3. If neither → precompiler suggests adding `salesFunnelId`

#### 3. `salesFunnelId` (Page-Level Property)

When set on a page with `isConversion: true`, this page becomes the **definitive L1 endpoint** for that funnel.

```yaml
# config/project/pages/web-development.yaml
page_id: "web_development"
isConversion: true
salesFunnelId: "web"  # This is THE conversion page for "web" funnel

hr:
  slug: "web-razvoj"
  # ...
```

### Priority Resolution for L1 Target

When the precompiler needs to find an L1 target for a funnel:

```
Priority 1: Page with isConversion: true AND salesFunnelId matching the funnel
            → Strongest match, explicit conversion page for this funnel

Priority 2: Section/component with salesFunnelLevel: 1 AND matching salesFunnelId
            → Explicit L1 content for this funnel

Priority 3: Page with isConversion: true (no salesFunnelId)
            → Generic conversion page fallback (e.g., contact page)

Priority 4: No match found
            → Create OPPORTUNITY suggesting to add conversion page
```

### Inheritance Rules

```
┌─────────────────────────────────────────────────────────────────┐
│ Section: salesFunnelLevel: 3                                     │
│ ┌─────────────────────────────────────────────────────────────┐ │
│ │ Component A                    Component B                   │ │
│ │ (no override)                  salesFunnelLevel: 2          │ │
│ │ → inherits L3                  → uses L2 (override)         │ │
│ └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

1. **Section defines level** → All components inside inherit that level
2. **Component defines own level** → Overrides section level for that component only
3. **salesFunnelId** follows same inheritance pattern

### Precompiler Opportunity Detection

The precompiler analyzes all funnel items and detects:

#### Opportunity Type 1: Missing Link URL

```
OPPORTUNITY: Funnel "web" L3 component has no URL
  Location: home.yaml → feature_grid → "Web Development"
  Suggestion: Add url: "/usluge/#web" (L2 found)
  Or: Add url: "/web-razvoj/" (L1 found with isConversion)
```

#### Opportunity Type 2: Missing Funnel Level

```
OPPORTUNITY: Funnel "web" missing L2
  L3 found: home.yaml → feature_grid → "Web Development"
  L1 found: web-development.yaml (isConversion)
  Suggestion: Add salesFunnelLevel: 2 section to services.yaml
```

#### Opportunity Type 3: Missing salesFunnelId

```
SUGGESTION: Section has salesFunnelLevel but no salesFunnelId
  Location: services.yaml → pricing_table tier "SEO"
  Suggestion: Add salesFunnelId: "seo" (derived from first tag)
```

#### Opportunity Type 4: Orphaned Funnel

```
WARNING: Funnel "branding" has L3 but no L2 or L1
  L3: home.yaml → feature_grid → "Branding"
  No L2 or L1 found with salesFunnelId: "branding"
  Fallback: Will link to generic isConversion page (/contact/)
```

### Data Structures

#### Funnel Index (Built by Precompiler)

```python
@dataclass
class FunnelItem:
    funnel_id: str
    level: int  # 1, 2, or 3
    source_file: str
    source_path: str  # e.g., "sections[2].content.features[0]"
    current_url: Optional[str]  # URL this item currently links to
    page_url: Optional[str]  # URL of the page this item is on
    is_conversion_page: bool  # True if on a page with isConversion
    tags: List[str]

@dataclass
class FunnelChain:
    funnel_id: str
    l3_items: List[FunnelItem]
    l2_items: List[FunnelItem]
    l1_items: List[FunnelItem]
    conversion_page: Optional[str]  # Page with isConversion + salesFunnelId
    generic_conversion: Optional[str]  # Page with isConversion only
```

#### Opportunity Output

```python
@dataclass
class FunnelOpportunity:
    type: Literal["missing_url", "missing_level", "missing_id", "orphaned"]
    funnel_id: str
    severity: Literal["error", "warning", "suggestion"]
    location: str
    message: str
    suggested_fix: str
    suggested_url: Optional[str]
```

### Configuration Examples

#### Homepage with L3 Features

```yaml
# config/project/pages/home.yaml
page_id: "home"

hr:
  sections:
    - type: "feature_grid"
      id: "features-hr"
      salesFunnelLevel: 3  # All features are awareness-level
      content:
        features:
          - name: "Web Razvoj"
            salesFunnelId: "web"  # Explicit funnel ID
            description: "Moderne, brze web stranice"
            url: "/usluge/#web"  # Links to L2
            icon: "code"

          - name: "SEO Optimizacija"
            # salesFunnelId derived from first tag: "seo"
            tags:
              - seo
              - marketing
            description: "Organski rast prometa"
            url: "/usluge/#seo"
            icon: "search"
```

#### Services Page with L2 Sections

```yaml
# config/project/pages/services.yaml
page_id: "services"
salesFunnelLevel: 2  # Entire page is consideration-level

hr:
  sections:
    - type: "pricing_table"
      id: "services-hr"
      # Inherits salesFunnelLevel: 2 from page
      content:
        tiers:
          - name: "Web Razvoj"
            slug: "web"
            salesFunnelId: "web"
            cta_url: "/web-razvoj/"  # Links to L1

          - name: "SEO Optimizacija"
            slug: "seo"
            salesFunnelId: "seo"
            cta_url: "/seo-optimizacija/"
```

#### L1 Conversion Page

```yaml
# config/project/pages/web-development.yaml
page_id: "web_development"
isConversion: true
salesFunnelId: "web"  # THE conversion page for "web" funnel

hr:
  slug: "web-razvoj"
  seo:
    title: "Web Razvoj - Zatražite Ponudu"

  sections:
    - type: "hero"
      id: "hero-hr"
      salesFunnelLevel: 1  # Explicit L1 content
      content:
        headline: "Zatražite besplatnu ponudu za web razvoj"
        cta:
          text: "Kontaktirajte nas"
          url: "/kontakt/"
```

### Precompiler Output Example

```
$ just precompile tejl-agency

🔧 Running precompiler for project: tejl-agency
📊 Analyzing sales funnels...

FUNNEL ANALYSIS
═══════════════════════════════════════════════════════════════

Funnel: "web"
├── L3: home.yaml → feature_grid → "Web Razvoj" ✓
├── L2: services.yaml → pricing_table → "Web Razvoj" ✓
└── L1: web-development.yaml (isConversion + salesFunnelId) ✓
Status: COMPLETE ✅

Funnel: "seo"
├── L3: home.yaml → feature_grid → "SEO Optimizacija" ✓
├── L2: services.yaml → pricing_table → "SEO" ✓
└── L1: ❌ MISSING
Status: INCOMPLETE ⚠️
  → Suggestion: Create seo.yaml with isConversion: true, salesFunnelId: "seo"
  → Fallback: Currently links to /kontakt/ (generic conversion)

Funnel: "branding"
├── L3: home.yaml → feature_grid → "Brendiranje" ✓
├── L2: ❌ MISSING
└── L1: ❌ MISSING
Status: ORPHANED ⚠️
  → Suggestion: Add salesFunnelId: "branding" to services.yaml section
  → Fallback: Currently links to /kontakt/ (generic conversion)

OPPORTUNITIES
═══════════════════════════════════════════════════════════════

1. [WARNING] Funnel "seo" missing L1 conversion page
   Create: config/tejl-agency/pages/seo.yaml
   With: isConversion: true, salesFunnelId: "seo"

2. [WARNING] Funnel "branding" missing L2 and L1
   Add to services.yaml: salesFunnelId: "branding" on branding section
   Create: config/tejl-agency/pages/branding.yaml

3. [SUGGESTION] Feature "Digitalni Marketing" has no salesFunnelId
   Location: home.yaml:45
   Add: salesFunnelId: "marketing" or add tags

═══════════════════════════════════════════════════════════════
✅ Precompiler completed: 3 funnel opportunities detected
```

## Consequences

### Positive

1. **Automatic funnel validation** - Precompiler catches disconnected funnels
2. **Clear conversion paths** - Every awareness item has a path to conversion
3. **Priority linking** - Selling pages prioritized over informational content
4. **Inheritance reduces config** - Set once at section level, all items inherit
5. **Graceful fallback** - Generic conversion page used when specific L1 missing
6. **Tag-based derivation** - salesFunnelId auto-derived from tags reduces manual config

### Negative

1. **Learning curve** - New concept for config authors to understand
2. **More config options** - Three new properties to potentially set
3. **Precompiler complexity** - Funnel analysis adds processing time

### Mitigations

- Funnel properties are optional - existing configs work unchanged
- salesFunnelId auto-derived from tags minimizes manual work
- Clear precompiler output explains what's missing and how to fix

## Implementation Plan

### Phase 1: Model Updates
- Add `salesFunnelLevel` and `salesFunnelId` to `BaseSectionContent`
- Add `salesFunnelId` to `PageConfigFileStructure`
- Update component models that need individual funnel properties (features, pricing tiers)

### Phase 2: Precompiler Updates
- Build funnel index from all pages/sections
- Implement opportunity detection logic
- Add funnel analysis to precompiler output

### Phase 3: Documentation & Testing
- Update AI config creation guide
- Add funnel configuration examples
- Test with tejl-agency project

## References

- Marketing funnel theory: AIDA model (Awareness, Interest, Desire, Action)
- Related: ADR-004 Universal Collection Handling (page hierarchy concepts)
- Related: isConversion property (existing page-level property)
