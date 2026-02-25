# Visualization Requirements - Website Model Dashboard

**Date:** 2026-01-29
**Status:** ACTIVE SPECIFICATION
**Related:** ADR-009 (Strategic Pivot - Config Models First)

---

## Purpose

Define comprehensive requirements for the **Website Model Visualization Dashboard** - the primary interface for viewing, understanding, and editing YAML config files (website models).

**Core Principle:** **SEE EVERYTHING**
> Every piece of data in the config must be visible in the dashboard. No hidden metadata. Complete transparency.

---

## Overview

The dashboard visualizes the hierarchical structure of website configs:

```
Site
 ├── Pages (multiple)
 │    ├── Sections (multiple per page)
 │    │    ├── Components (multiple per section)
 │    │    │    └── Metadata (tags, salesFunnelId, links)
 │    │    └── Section Metadata (tags, salesFunnelId, schema)
 │    └── Page Metadata (tags, language, slug)
 └── Collections (blog, team, portfolio, etc.)
      └── Items (posts, members, projects, etc.)
```

---

## Visualization Levels

### Level 1: Site Overview

**Display:**
- Site name and domain
- Primary language(s)
- Total pages count
- Total collections count
- Global navigation structure
- Site-wide tags (if any)

**Example:**
```
┌─────────────────────────────────────────────────┐
│ 🌐 TEJL Digital                                 │
│ https://www.tejl.hr                             │
│                                                 │
│ Languages: EN (primary), DE                     │
│ Pages: 7 | Collections: 2 (blog, team)          │
│                                                 │
│ Navigation:                                     │
│  • Home                                         │
│  • About                                        │
│  • Services                                     │
│  • Blog                                         │
│  • Contact                                      │
└─────────────────────────────────────────────────┘
```

---

### Level 2: Page List

**Display for Each Page:**
- Page ID (technical identifier)
- Page title (user-facing)
- Language code (en, de, etc.)
- Slug/URL path
- Number of sections
- Page-level tags (if any)
- Page-level salesFunnelId (if any)
- Associated language variants

**Example:**
```
┌─────────────────────────────────────────────────┐
│ 📄 Home Page (English)                          │
│ ID: home_en                                     │
│ URL: / (en)                                     │
│ Sections: 8                                     │
│ Tags: [homepage, conversion]                    │
│                                                 │
│ Variants:                                       │
│  🇬🇧 EN (current) | 🇩🇪 DE (home_de)            │
└─────────────────────────────────────────────────┘
```

---

### Level 3: Section List (Within Page)

**Display for Each Section:**
- Section type (hero, feature_grid, testimonial_slider, etc.)
- Section position/order on page
- Number of components (if applicable)
- Section-level tags
- Section-level salesFunnelId
- Schema.org mapping (what structured data this section provides)
- Visual indicator of section type (icon/color)

**CRITICAL:** Show if salesFunnelId is applied at **section level** vs **component level**

**Example:**
```
┌─────────────────────────────────────────────────┐
│ Page: Home (EN) - Sections                     │
├─────────────────────────────────────────────────┤
│                                                 │
│ 1. [HERO] Hero Banner                          │
│    Schema: WebPageElement                      │
│    Tags: [above-fold]                           │
│    Components: 1 (CTA button)                   │
│                                                 │
│ 2. [FEATURE_GRID] Our Services                 │
│    Schema: ItemList                            │
│    salesFunnelId: funnel-services              │
│    Tags: [conversion, services]                 │
│    Components: 6 features                       │
│    └─ [EXPAND TO SEE FEATURES]                  │
│                                                 │
│ 3. [TESTIMONIAL_SLIDER] Client Reviews         │
│    Schema: Review                              │
│    Tags: [social-proof]                         │
│    Components: 4 testimonials                   │
│    └─ [EXPAND TO SEE TESTIMONIALS]              │
│                                                 │
│ 4. [PRICING_CARDS] Pricing Plans               │
│    Schema: Offer                               │
│    Tags: [pricing, conversion]                  │
│    Components: 3 pricing tiers                  │
│    └─ (Each tier has individual funnel IDs)     │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

### Level 4: Component List (Within Section)

**CRITICAL REQUIREMENT:** This is where we see **individual components** within sections.

**Display for Each Component:**
- Component type (feature, testimonial, pricing tier, etc.)
- Component title/name
- Component-level tags
- Component-level salesFunnelId
- Component-level links (if any)
- Any other component-specific metadata

**Example 1: Feature Grid Section (Expanded)**
```
┌─────────────────────────────────────────────────┐
│ Section: [FEATURE_GRID] Our Services           │
│ salesFunnelId: funnel-services (SECTION-LEVEL) │
├─────────────────────────────────────────────────┤
│                                                 │
│ Feature 1: "Lightning Fast Development"        │
│  │ icon: ⚡ rocket                              │
│  │ tags: [speed, performance]                  │
│  │ salesFunnelId: (inherits from section)      │
│  └─ link: /services/development                │
│                                                 │
│ Feature 2: "Rock-Solid Security"               │
│  │ icon: 🛡️ shield                             │
│  │ tags: [security, enterprise]                │
│  │ salesFunnelId: funnel-security (COMPONENT)  │
│  └─ link: /services/security                   │
│                                                 │
│ Feature 3: "24/7 Support"                      │
│  │ icon: 🎧 headphones                         │
│  │ tags: [support, premium]                    │
│  │ salesFunnelId: funnel-support (COMPONENT)   │
│  └─ link: /contact                             │
│                                                 │
│ Feature 4: "Scalable Infrastructure"           │
│  │ icon: 📈 chart-up                           │
│  │ tags: [scalability, cloud]                  │
│  │ salesFunnelId: (inherits from section)      │
│  └─ link: /services/infrastructure             │
│                                                 │
│ Feature 5: "Modern Tech Stack"                 │
│  │ icon: ⚙️ cog                                │
│  │ tags: [technology, innovation]              │
│  │ salesFunnelId: (inherits from section)      │
│  └─ link: /about/technology                    │
│                                                 │
│ Feature 6: "Cost-Effective Solutions"          │
│  │ icon: 💰 dollar                             │
│  │ tags: [pricing, value]                      │
│  │ salesFunnelId: funnel-pricing (COMPONENT)   │
│  └─ link: /pricing                             │
│                                                 │
└─────────────────────────────────────────────────┘
```

**Example 2: Pricing Section (Expanded)**
```
┌─────────────────────────────────────────────────┐
│ Section: [PRICING_CARDS] Choose Your Plan      │
│ Schema: Offer                                  │
│ Tags: [pricing, conversion]                     │
├─────────────────────────────────────────────────┤
│                                                 │
│ Tier 1: "Starter"                              │
│  │ price: $49/mo                               │
│  │ tags: [entry-level, small-business]         │
│  │ salesFunnelId: funnel-starter (COMPONENT)   │
│  │ features: [5 pages, 1GB storage, Email]     │
│  └─ CTA: "Start Free Trial" → /signup/starter  │
│                                                 │
│ Tier 2: "Professional" (FEATURED)              │
│  │ price: $99/mo                               │
│  │ tags: [featured, popular, recommended]      │
│  │ salesFunnelId: funnel-pro (COMPONENT)       │
│  │ features: [20 pages, 10GB, Priority Support]│
│  └─ CTA: "Get Started" → /signup/pro           │
│                                                 │
│ Tier 3: "Enterprise"                           │
│  │ price: Custom                               │
│  │ tags: [enterprise, custom]                  │
│  │ salesFunnelId: funnel-enterprise (COMPONENT)│
│  │ features: [Unlimited, Custom, Dedicated]    │
│  └─ CTA: "Contact Sales" → /contact/sales      │
│                                                 │
└─────────────────────────────────────────────────┘
```

**Example 3: Testimonial Slider (Expanded)**
```
┌─────────────────────────────────────────────────┐
│ Section: [TESTIMONIAL_SLIDER] What Clients Say │
│ Schema: Review                                 │
│ Tags: [social-proof, conversion]                │
├─────────────────────────────────────────────────┤
│                                                 │
│ Testimonial 1:                                 │
│  │ author: "John Smith, CEO at TechCorp"       │
│  │ rating: 5 stars                             │
│  │ tags: [enterprise, case-study]              │
│  │ salesFunnelId: (none)                       │
│  └─ quote: "ASTROFORGE transformed our..."     │
│                                                 │
│ Testimonial 2:                                 │
│  │ author: "Jane Doe, Marketing Director"      │
│  │ rating: 5 stars                             │
│  │ tags: [conversion, success-story]           │
│  │ salesFunnelId: funnel-case-study (COMPONENT)│
│  │ link: /case-studies/acme-corp               │
│  └─ quote: "Our traffic increased 300%..."     │
│                                                 │
│ Testimonial 3:                                 │
│  │ author: "Bob Johnson, Founder"              │
│  │ rating: 4 stars                             │
│  │ tags: [small-business]                      │
│  │ salesFunnelId: (none)                       │
│  └─ quote: "Easy to use and affordable..."     │
│                                                 │
│ Testimonial 4:                                 │
│  │ author: "Alice Williams, Product Manager"   │
│  │ rating: 5 stars                             │
│  │ tags: [product, innovation]                 │
│  │ salesFunnelId: (none)                       │
│  └─ quote: "The Schema.org integration is..."  │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

## Metadata Display Rules

### Tags

**Where Tags Appear:**
- Page-level tags
- Section-level tags
- Component-level tags

**Display Requirements:**
- Show tags as colored badges/chips
- Indicate tag inheritance (if applicable)
- Allow filtering by tag
- Show tag count per level

**Example:**
```
Tags: [conversion] [premium] [above-fold]
      ^^^^^^^^^^^  ^^^^^^^^^  ^^^^^^^^^^^
      Primary tag  Secondary  Context tag
```

---

### Sales Funnel IDs

**CRITICAL:** Show where salesFunnelId is applied

**Rules:**
1. **Section-level funnel ID:** All components in that section inherit it (unless overridden)
2. **Component-level funnel ID:** Specific to that component only
3. **No funnel ID:** Component is not part of a sales funnel

**Display:**
```
salesFunnelId: funnel-services (SECTION-LEVEL)
salesFunnelId: funnel-security (COMPONENT-LEVEL)
salesFunnelId: (inherits from section)
salesFunnelId: (none)
```

**Visual Indicators:**
- 🔗 Section-level funnel (affects all children)
- 🎯 Component-level funnel (specific to this item)
- ⬆️ Inherited funnel (from parent section)
- ⚪ No funnel assignment

---

### Links

**Display All Links:**
- Internal page links (`/about`, `/services`)
- Internal anchors (`#pricing`, `#contact`)
- External links (`https://example.com`)
- Email links (`mailto:hello@example.com`)
- Phone links (`tel:+1234567890`)

**Show Link Context:**
- What component contains the link
- Link text/label
- Link target
- Link type (internal/external)

**Example:**
```
Links in this component:
 • "Learn More" → /services/development (internal page)
 • "View Demo" → https://demo.example.com (external)
 • "Contact Us" → /contact#form (internal anchor)
```

---

### Schema.org Mappings

**Display Schema Types:**
- Show which Schema.org types this section provides
- Link to schema documentation
- Indicate completeness (if applicable)

**Example:**
```
Schema.org Types:
 • ItemList (complete)
 • Service (partial - missing pricing)
 • Offer (complete)
```

---

## Visual Design Requirements

### Hierarchical Tree View

**Structure:**
```
Site
 └─ 📄 Page 1
     ├─ 🧩 Section 1
     │   ├─ ⭐ Component 1.1
     │   └─ ⭐ Component 1.2
     └─ 🧩 Section 2
         ├─ ⭐ Component 2.1
         ├─ ⭐ Component 2.2
         └─ ⭐ Component 2.3
```

**Icons:**
- 🌐 Site
- 📄 Page
- 🧩 Section
- ⭐ Component
- 🏷️ Tag
- 🎯 Sales Funnel
- 🔗 Link
- 📊 Schema.org

---

### Expand/Collapse

**Behavior:**
- Pages collapsed by default (show list of pages)
- Click page → expand to show sections
- Click section → expand to show components
- Remember expansion state

**Visual Indicator:**
```
▶ Section (collapsed - hides components)
▼ Section (expanded - shows components)
```

---

### Color Coding

**Section Types:**
- Hero: Blue (#4A90E2)
- Feature Grid: Green (#50C878)
- Testimonials: Purple (#7B68EE)
- Pricing: Orange (#FF8C42)
- Contact: Red (#E74C3C)
- Content: Gray (#95A5A6)

**Metadata:**
- Tags: Light blue badges
- Sales Funnel: Gold/yellow badges
- Links: Underlined text
- Schema: Green checkmark (complete) / yellow warning (partial)

---

### Search and Filtering

**Search Capabilities:**
- Search by page name
- Search by section type
- Search by tag
- Search by salesFunnelId
- Search by component content

**Filters:**
- Filter by page
- Filter by section type
- Filter by tags
- Filter by funnel assignment
- Filter by language

**Example:**
```
Search: [                    ] 🔍
Filters:
 ☑ Show only sections with salesFunnelId
 ☑ Show only components tagged "conversion"
 ☐ Show only external links
```

---

## Interactive Features

### Click Actions

**On Page Click:**
- Expand/collapse sections list
- Show page metadata panel

**On Section Click:**
- Expand/collapse components list
- Show section metadata panel
- Highlight related schemas

**On Component Click:**
- Show full component details
- Show all metadata
- Show related links/funnels

---

### Editing (Future Phase)

**Inline Editing:**
- Click to edit component text
- Add/remove tags
- Change salesFunnelId
- Update links

**Validation:**
- Real-time validation as you edit
- Show errors immediately
- Prevent invalid changes

---

## Dashboard Layout

**Main Layout:**
```
┌─────────────────────────────────────────────────┐
│ ASTROFORGE - Website Model Dashboard           │
├─────────────────────────────────────────────────┤
│ 📂 Project: TEJL Digital                       │
│ ├─ Site Overview                                │
│ ├─ Pages (7)                                    │
│ └─ Collections (2)                              │
├─────────────────────────────────────────────────┤
│                                                 │
│ [TREE VIEW]          │ [DETAIL PANEL]           │
│                      │                          │
│ 🌐 Site              │ Selected: Feature Grid   │
│  └─ 📄 Home (EN)     │                          │
│      ├─ 🧩 Hero      │ Section Type: feature_grid│
│      ├─▼🧩 Features  │ Schema: ItemList         │
│      │  ├─⭐ Fast    │ Tags: [conversion]       │
│      │  ├─⭐ Secure  │ salesFunnelId: funnel-A  │
│      │  └─⭐ Support │                          │
│      └─ 🧩 Pricing   │ Components: 6 features   │
│                      │  - Lightning Fast (⚡)   │
│                      │  - Rock-Solid (🛡️)      │
│                      │  - 24/7 Support (🎧)    │
│                      │  - Scalable (📈)        │
│                      │  - Modern Tech (⚙️)     │
│                      │  - Cost-Effective (💰)  │
│                      │                          │
└─────────────────────────────────────────────────┘
```

---

## Technical Requirements

### Data Source

**Input:** YAML config files
**Parser:** PyYAML + Pydantic validation
**Output:** JSON for dashboard consumption

**API Endpoint:**
```
GET /api/config/{project_id}
→ Returns full config as JSON
```

---

### Real-Time Updates

**Requirement:** Dashboard updates when config files change

**Implementation Options:**
1. File watcher (detect YAML changes)
2. WebSocket connection (push updates)
3. Polling (check for changes every N seconds)

---

### Performance

**Requirements:**
- Load configs < 1 second
- Render tree view < 500ms
- Smooth expand/collapse animations
- Support configs with 100+ pages

---

## Success Criteria

### MVP Requirements:
- [ ] Display site overview
- [ ] Display page list with metadata
- [ ] Display section list per page
- [ ] Display component list per section (CRITICAL)
- [ ] Show all tags (page, section, component levels)
- [ ] Show salesFunnelId (section vs component level)
- [ ] Show all links
- [ ] Show Schema.org mappings
- [ ] Expand/collapse functionality
- [ ] Search by text
- [ ] Filter by tags

### Full Version:
- [ ] All MVP features
- [ ] Inline editing
- [ ] Real-time validation
- [ ] Advanced filtering
- [ ] Export/import configs
- [ ] Version history
- [ ] Collaboration features

---

## Related Documents

- ADR-009: Strategic Pivot - Config Models First
- AI-CONFIG-GUIDE: How to create valid configs
- Pydantic Models: `src_py/config_models/`

---

**Status:** ACTIVE SPECIFICATION
**Version:** 1.0
**Last Updated:** 2026-01-29
**Owner:** AI Development Team
