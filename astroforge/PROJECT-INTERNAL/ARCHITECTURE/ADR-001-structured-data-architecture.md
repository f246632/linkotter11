# ADR-001: Structured Data Architecture

## Status

Proposed

## Date

2026-01-13

## Context

ASTROFORGE generates static websites with SEO as a primary concern. We need a consistent approach to generating Schema.org structured data (JSON-LD) that:

1. Creates an interconnected knowledge graph across all pages
2. Supports multilingual content with proper `inLanguage` attributes
3. Enables list→detail inheritance (e.g., blog index → blog post)
4. Allows sections to contribute their own structured data
5. Validates during build to catch errors early

## Decision

### 1. Page-Level @graph Pattern

Each page will have a single `<script type="application/ld+json">` in the `<head>` containing a `@graph` array:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "WebSite", "@id": "https://example.com/#website", ... },
    { "@type": "WebPage", "@id": "https://example.com/about", ... },
    { "@type": "FAQPage", "@id": "https://example.com/about#faq", ... },
    { "@type": "ItemList", "@id": "https://example.com/about#team", ... }
  ]
}
```

### 2. @id URI Strategy

Entities use fragment identifiers for sub-page granularity:

| Entity Level | URI Pattern | Example |
|--------------|-------------|---------|
| Site | `{domain}/#website` | `https://example.com/#website` |
| Organization | `{domain}/#organization` | `https://example.com/#organization` |
| Page | `{page_url}` | `https://example.com/about` |
| Section | `{page_url}#{section_id}` | `https://example.com/about#faq` |
| Item | `{page_url}#{section_id}-{item_slug}` | `https://example.com/about#team-john` |
| Detail Page | `{page_url}` (own page) | `https://example.com/team/john` |

### 3. Language Handling

All entities include `inLanguage` with ISO 639-1 code:

```json
{
  "@type": "WebPage",
  "inLanguage": "hr",
  "name": "O nama"
}
```

### 4. List→Detail Inheritance

List pages reference items with basic info:
```json
{
  "@type": "ItemList",
  "itemListElement": [{
    "@type": "ListItem",
    "position": 1,
    "item": {
      "@type": "BlogPosting",
      "@id": "https://example.com/blog/post-1",
      "headline": "Post Title"
    }
  }]
}
```

Detail pages include full entity with back-reference:
```json
{
  "@type": "BlogPosting",
  "@id": "https://example.com/blog/post-1",
  "headline": "Post Title",
  "articleBody": "...",
  "isPartOf": {
    "@type": "Blog",
    "@id": "https://example.com/blog"
  }
}
```

### 5. Generation Flow

1. `data_preparer.py` generates structured data per section
2. Sections return structured data dict (or None)
3. Page template aggregates all section data into @graph
4. Site-level entities (WebSite, Organization) added
5. Page-level entity (WebPage) added
6. Single JSON-LD rendered in `<head>`

## Consequences

### Positive
- Single JSON-LD block per page (cleaner, easier to debug)
- Consistent @id strategy enables cross-referencing
- Multilingual support built-in
- Knowledge graph connectivity across site

### Negative
- More complex aggregation logic in templates
- All section types need structured data mapping
- Larger JSON-LD payload per page

### Neutral
- Requires documentation of @id conventions
- Need to validate structured data in build

## Implementation Notes

- See `.claude/context/conventions.md` for structured data patterns
- See `.claude/memory/component-registry.md` for per-component Schema.org types
- Validation script: `scripts/validate_structured_data.py` (to be created)
