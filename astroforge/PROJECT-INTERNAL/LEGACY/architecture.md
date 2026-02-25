# ASTROFORGE Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           CONTENT LAYER                                  │
│  config/<project>/                                                       │
│  ├── site_config.yaml    → Site identity, nav, languages                │
│  └── pages/*.yaml        → Page content, sections, SEO                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          VALIDATION LAYER                                │
│  src_py/config_models/                                                   │
│  ├── site.py             → SiteConfigModel                              │
│  ├── page.py             → PageConfigFileStructure, PageLangContent     │
│  ├── sections.py         → All section content models                   │
│  └── common.py           → Shared models (Button, FAQ, Language)        │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          GENERATION LAYER                                │
│  src_py/generator/                                                       │
│  ├── main.py             → Multi-tenant orchestrator                    │
│  ├── config_loader.py    → YAML → Pydantic model parsing                │
│  ├── data_preparer.py    → Models → Astro props + JSON-LD               │
│  ├── templating.py       → Jinja2 template rendering                    │
│  ├── build_utils.py      → npm/pnpm/astro build orchestration          │
│  └── path_utils.py       → URL slug generation                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         PRESENTATION LAYER                               │
│  templates_astro/                                                        │
│  └── src/                                                                │
│      ├── components/sections/   → Headless section components           │
│      ├── components/ui/         → Reusable UI elements                  │
│      ├── layouts/               → Page layouts with JSON-LD injection   │
│      └── pages/                 → Dynamic page templates                │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           OUTPUT LAYER                                   │
│  output/<project>/                                                       │
│  ├── dist/               → Static HTML, CSS, JS (deployable)            │
│  └── source_code/        → Full Astro project (for customization)       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Structured Data Architecture

### Knowledge Graph Strategy

Every page contributes to a site-wide knowledge graph:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         SITE-LEVEL SCHEMA                                │
│  WebSite, Organization, LocalBusiness                                    │
│  - Defined in site_config.yaml                                           │
│  - Injected into every page                                              │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
┌───────────────────────┐ ┌───────────────────────┐ ┌───────────────────────┐
│    LIST PAGES         │ │    DETAIL PAGES       │ │    UTILITY PAGES      │
│                       │ │                       │ │                       │
│  ItemList             │ │  Article/BlogPosting  │ │  WebPage              │
│  - numberOfItems      │ │  - author             │ │  - breadcrumb         │
│  - itemListElement[]  │ │  - datePublished      │ │  - mainEntity         │
│                       │ │  - isPartOf (←list)   │ │                       │
│  Examples:            │ │  Examples:            │ │  Examples:            │
│  - Blog index         │ │  - Blog post          │ │  - About              │
│  - Team page          │ │  - Team member        │ │  - Contact            │
│  - Service list       │ │  - Service detail     │ │  - FAQ                │
└───────────────────────┘ └───────────────────────┘ └───────────────────────┘
```

### Structured Data Inheritance

When navigating from list → detail:

```yaml
# Blog listing page generates:
{
  "@type": "ItemList",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "item": {
        "@type": "BlogPosting",
        "@id": "https://example.com/blog/post-1",
        "headline": "Post Title"
      }
    }
  ]
}

# Individual blog post extends with:
{
  "@type": "BlogPosting",
  "@id": "https://example.com/blog/post-1",  # Same ID - linked!
  "headline": "Post Title",
  "author": { "@type": "Person", "name": "..." },
  "datePublished": "2026-01-13",
  "articleBody": "...",
  "isPartOf": {
    "@type": "Blog",
    "@id": "https://example.com/blog"  # Back-reference to list
  }
}
```

### Section-Level Structured Data

Each section type maps to Schema.org:

| Section Type | Schema.org Type | Key Properties |
|--------------|-----------------|----------------|
| `hero` | `WebPageElement` | name, description, image |
| `faq` | `FAQPage` | mainEntity[].Question/Answer |
| `team-showcase` | `ItemList` of `Person` | member[].name, jobTitle |
| `testimonial-slider` | `ItemList` of `Review` | reviewBody, author, reviewRating |
| `contact-form` | `ContactPoint` | contactType, email, telephone |
| `contact-details` | `LocalBusiness` | address, geo, openingHours |
| `pricing-table` | `ItemList` of `Offer` | price, priceCurrency, description |
| `blog-listing` | `ItemList` of `BlogPosting` | itemListElement[] |
| `service-grid` | `ItemList` of `Service` | provider, serviceType |

---

## Multilingual Architecture

### URL Structure

```
site.com/
├── /                      # Default language (first in list)
├── /en/                   # English variant
│   ├── /en/about/
│   └── /en/contact/
├── /hr/                   # Croatian variant
│   ├── /hr/o-nama/        # Translated slug
│   └── /hr/kontakt/       # Translated slug
└── /it/                   # Italian variant
    ├── /it/chi-siamo/
    └── /it/contatti/
```

### Hreflang Implementation

Every page includes:

```html
<link rel="alternate" hreflang="en" href="https://site.com/en/about/" />
<link rel="alternate" hreflang="hr" href="https://site.com/hr/o-nama/" />
<link rel="alternate" hreflang="x-default" href="https://site.com/en/about/" />
```

### Structured Data Localization

```json
{
  "@type": "WebPage",
  "inLanguage": "hr",
  "name": "O nama",
  "url": "https://site.com/hr/o-nama/",
  "isPartOf": {
    "@type": "WebSite",
    "@id": "https://site.com/#website"
  }
}
```

---

## Multi-Tenancy Architecture

```
config/
├── master.css              # Shared design system
├── restaurant/             # Tenant 1
│   ├── site_config.yaml
│   └── pages/
├── yoga-studio/            # Tenant 2
│   ├── site_config.yaml
│   └── pages/
└── digital-agency/         # Tenant 3
    ├── site_config.yaml
    └── pages/

output/
├── restaurant_site/        # Generated tenant 1
├── yoga_site/              # Generated tenant 2
└── agency_site/            # Generated tenant 3
```

Each tenant:
- Has independent configuration
- Shares `master.css` design system
- Generates to isolated output directory
- Produces both `dist/` (deployable) and `source_code/` (customizable)

---

## Data Flow

### Config → Structured Data Flow

```
YAML Config                    Pydantic Model                 JSON-LD Output
─────────────────────────────────────────────────────────────────────────────
sections:                      class FAQSectionContent:       {
  - type: "faq"                  items: list[FAQItem]           "@type": "FAQPage",
    content:                                                     "mainEntity": [
      items:                   class FAQItem:                     {
        - question: "..."        question: str                      "@type": "Question",
          answer: "..."          answer: str                        "name": "...",
                                                                    "acceptedAnswer": {
                                                                      "@type": "Answer",
                                                                      "text": "..."
                                                                    }
                                                                  }
                                                                ]
                                                               }
```

### Generation Pipeline

1. **Discovery**: Scan `config/` for projects with `site_config.yaml`
2. **Load**: Parse YAML through Pydantic models (fail-fast validation)
3. **Prepare**: Convert models to Astro props + generate JSON-LD
4. **Render**: Jinja2 templates → Astro source files
5. **Build**: `pnpm install` + `astro build`
6. **Export**: Copy to `output/<project>/`
