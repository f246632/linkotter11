# Sales Funnel Configuration Guide

> Practical guide for implementing sales funnels in ASTROFORGE. For architecture details, see [ADR-007](../adr/ADR-007-sales-funnel-system.md).

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Understanding Funnel Levels](#understanding-funnel-levels)
3. [Configuration Properties](#configuration-properties)
4. [Complete Example](#complete-example)
5. [Checking Your Funnels](#checking-your-funnels)
6. [Fixing Common Issues](#fixing-common-issues)

---

## Quick Start

### 1. Add Funnel Level to Homepage Features

```yaml
# config/project/pages/home.yaml
hr:
  sections:
    - type: "feature_grid"
      id: "services-hr"
      salesFunnelLevel: 3  # All features are L3 (Awareness)
      content:
        features:
          - name: "Web Razvoj"
            salesFunnelId: "web"       # Links this to "web" funnel
            url: "/usluge/#web"        # Link to L2
            icon: "code"

          - name: "SEO Optimizacija"
            salesFunnelId: "seo"       # Links this to "seo" funnel
            url: "/usluge/#seo"
            icon: "search"
```

### 2. Add Funnel Level to Services Page

```yaml
# config/project/pages/services.yaml
salesFunnelLevel: 2  # Entire page is L2 (Consideration)

hr:
  sections:
    - type: "pricing_table"
      id: "services-hr"
      content:
        tiers:
          - name: "Web Razvoj"
            slug: "web"
            salesFunnelId: "web"       # Same ID as L3 feature
            cta_url: "/web-razvoj/"    # Link to L1

          - name: "SEO Optimizacija"
            slug: "seo"
            salesFunnelId: "seo"
            cta_url: "/seo/"
```

### 3. Mark Conversion Pages

```yaml
# config/project/pages/contact.yaml
is_conversion_page: true  # Generic conversion fallback

hr:
  slug: "kontakt"
  # ...
```

### 4. Check Your Funnels

```bash
just funnels project-name
```

---

## Understanding Funnel Levels

The sales funnel has three levels representing the customer journey:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                       AWARENESS → CONSIDERATION → DECISION              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  LEVEL 3 (Awareness)          LEVEL 2 (Consideration)   LEVEL 1 (Decision)  │
│  ════════════════════         ═══════════════════════   ═══════════════════  │
│                                                                          │
│  Homepage features            Services page details     Landing pages       │
│  Brief introductions          Detailed information      Pricing, forms      │
│  "What we do"                 "How we do it"            "Get started"       │
│                                                                          │
│  Goal: Create Interest        Goal: Build Trust         Goal: Convert       │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Level 3: Awareness

- **Purpose**: Introduce topics, create interest
- **Location**: Homepage feature cards, intro sections
- **Content**: Brief descriptions, icons, catchy headlines
- **Links to**: L2 content (services page sections)

### Level 2: Consideration

- **Purpose**: Provide detailed information, build trust
- **Location**: Services pages, detailed sections
- **Content**: Features, pricing, testimonials
- **Links to**: L1 content (landing pages, contact)

### Level 1: Decision

- **Purpose**: Clear CTA, enable conversion
- **Location**: Landing pages, pricing pages, contact
- **Content**: Forms, pricing tables, testimonials
- **Links to**: Conversion action (form submit, checkout)

---

## Configuration Properties

### `salesFunnelLevel`

Position in funnel (required for funnel tracking):

| Value | Level | Purpose |
|-------|-------|---------|
| `3` | Awareness | Introduce topics |
| `2` | Consideration | Build trust |
| `1` | Decision | Enable conversion |

Can be set on:
- **Page level**: All sections/items inherit
- **Section level**: Overrides page, items inherit
- **Item level**: Overrides section for that item only

### `salesFunnelId`

Links items across funnel levels (e.g., "web", "seo", "marketing"):

```yaml
# On L3 feature
- name: "SEO Optimizacija"
  salesFunnelId: "seo"

# On L2 service tier
- name: "SEO Optimizacija"
  salesFunnelId: "seo"  # Same ID creates link
```

**Derivation rules** (if not explicitly set):
1. Uses first tag if `tags` array exists
2. Falls back to item slug
3. Falls back to section/page ID

### `is_conversion_page`

Marks a page as a conversion endpoint:

```yaml
# Specific conversion page for "seo" funnel
is_conversion_page: true
salesFunnelId: "seo"

# Generic conversion page (fallback for all funnels)
is_conversion_page: true
# No salesFunnelId = generic fallback
```

---

## Complete Example

### Homepage (L3)

```yaml
# config/tejl-agency/pages/home.yaml
page_id: "home"

hr:
  slug: ""
  sections:
    - type: "feature_grid"
      id: "features-hr"
      salesFunnelLevel: 3  # All features are L3
      content:
        variant: "cards"
        title: "Naše Usluge"
        features:
          - name: "Web Razvoj"
            salesFunnelId: "web"
            description: "Moderne, brze web stranice"
            url: "/usluge/#web"
            icon: "code"
            tags:
              - web-development

          - name: "SEO Optimizacija"
            salesFunnelId: "seo"
            description: "Organski rast prometa"
            url: "/usluge/#seo"
            icon: "search"
            tags:
              - seo

          - name: "Digitalni Marketing"
            salesFunnelId: "marketing"
            description: "Kampanje koje konvertiraju"
            url: "/usluge/#marketing"
            icon: "megaphone"
            tags:
              - marketing
```

### Services Page (L2)

```yaml
# config/tejl-agency/pages/services.yaml
page_id: "services"
salesFunnelLevel: 2  # Page-wide L2

hr:
  slug: "usluge"
  sections:
    - type: "pricing_table"
      id: "services-hr"
      content:
        tiers:
          - name: "Web Razvoj"
            id: "web"
            slug: "web"
            salesFunnelId: "web"
            description: "Od dizajna do implementacije"
            cta_text: "Zatražite ponudu"
            cta_url: "/web-razvoj/"
            features:
              - "Responsive dizajn"
              - "SEO optimizacija"
              - "CMS integracija"

          - name: "SEO Optimizacija"
            id: "seo"
            slug: "seo"
            salesFunnelId: "seo"
            description: "Povećajte organski promet"
            cta_text: "Besplatna analiza"
            cta_url: "/seo/"
            features:
              - "Tehnički SEO audit"
              - "Keyword istraživanje"
              - "Link building"
```

### Landing Page (L1)

```yaml
# config/tejl-agency/pages/web-development.yaml
page_id: "web_development"
is_conversion_page: true
salesFunnelId: "web"  # THE conversion page for "web" funnel

hr:
  slug: "web-razvoj"
  seo:
    title: "Web Razvoj - Zatražite Ponudu | TEJL"

  sections:
    - type: "hero"
      id: "hero-hr"
      salesFunnelLevel: 1
      content:
        headline: "Zatražite besplatnu ponudu za web razvoj"
        subheadline: "Odgovaramo u 24 sata"
        cta:
          text: "Kontaktirajte nas"
          url: "/kontakt/"

    - type: "contact_form"
      id: "form-hr"
      salesFunnelLevel: 1
      content:
        title: "Ispunite formu"
        fields:
          - type: "text"
            name: "name"
            label: "Ime"
          - type: "email"
            name: "email"
            label: "Email"
```

### Generic Conversion Page (Fallback)

```yaml
# config/tejl-agency/pages/contact.yaml
page_id: "contact"
is_conversion_page: true  # Generic fallback for all funnels

hr:
  slug: "kontakt"
  # ...
```

---

## Checking Your Funnels

### View Funnel Analysis

```bash
just funnels tejl-agency
```

Output:
```
📊 FUNNEL ANALYSIS for tejl-agency:
======================================================================

Funnel: "web"
├── L3 (Awareness): ✓ 1 item(s)
│   └── Web Razvoj in pages/home.yaml
├── L2 (Consideration): ✓ 1 item(s)
│   └── Web Razvoj in pages/services.yaml
└── L1 (Decision): ✓ Conversion page: web_development
Status: ✅ COMPLETE

Funnel: "seo"
├── L3 (Awareness): ✓ 1 item(s)
│   └── SEO Optimizacija in pages/home.yaml
├── L2 (Consideration): ✓ 1 item(s)
│   └── SEO Optimizacija in pages/services.yaml
└── L1 (Decision): ⚠️  Using fallback: contact
Status: ⚠️  INCOMPLETE

Funnel: "marketing"
├── L3 (Awareness): ✓ 1 item(s)
│   └── Digitalni Marketing in pages/home.yaml
├── L2 (Consideration): ❌ MISSING
└── L1 (Decision): ⚠️  Using fallback: contact
Status: ❌ ORPHANED

🎯 Generic conversion pages (fallback for all funnels):
   └── contact
```

### View Funnel Opportunities

```bash
just funnel-opportunities tejl-agency
```

---

## Fixing Common Issues

### Orphaned Funnel (L3 only)

**Problem**: Funnel has L3 but no L2 or L1

**Solution**: Add L2 content with matching `salesFunnelId`:

```yaml
# In services.yaml
- name: "Marketing"
  salesFunnelId: "marketing"  # Match the L3 feature
```

### Incomplete Funnel (Missing L1)

**Problem**: Funnel has L3 and L2 but no specific L1

**Options**:
1. Create dedicated landing page with `is_conversion_page: true` and `salesFunnelId`
2. Accept fallback to generic conversion page (contact)

### Items Not Tracked

**Problem**: Funnel analysis doesn't show your items

**Solution**: Ensure both `salesFunnelLevel` AND `salesFunnelId` are set:

```yaml
# WRONG - missing level
- name: "SEO"
  salesFunnelId: "seo"

# WRONG - missing ID
- name: "SEO"
  salesFunnelLevel: 3

# CORRECT
- name: "SEO"
  salesFunnelLevel: 3
  salesFunnelId: "seo"
```

### IDs Not Matching

**Problem**: L3, L2, L1 not connected

**Solution**: Use identical `salesFunnelId` across all levels:

```yaml
# L3 feature
salesFunnelId: "seo"  # Must match exactly

# L2 tier
salesFunnelId: "seo"  # Must match exactly

# L1 page
salesFunnelId: "seo"  # Must match exactly
```

---

## Best Practices

1. **Start with L3**: Define awareness content on homepage first
2. **Use consistent IDs**: Keep `salesFunnelId` identical across levels
3. **Link everything**: Every L3 should link to L2, every L2 to L1
4. **Have a fallback**: Always have a generic `is_conversion_page` (contact)
5. **Check regularly**: Run `just funnels` after config changes
6. **Use tags**: If you don't set `salesFunnelId`, it derives from first tag

---

*Last updated: 2026-01-18*
