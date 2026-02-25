# ADR-003: Multilingual Structured Data Strategy

## Status

Accepted

## Date

2026-01-13

## Context

ASTROFORGE generates multilingual websites with translated URLs:
- `/en/about/` (English)
- `/hr/o-nama/` (Croatian)
- `/it/chi-siamo/` (Italian)

Structured data must reflect this multilingual architecture correctly for search engines to understand language variants and present appropriate results.

### Requirements

1. Each language variant has language-appropriate structured data
2. Search engines understand the relationship between language variants
3. Entities maintain identity across languages (same thing, different language)
4. No duplicate content penalties

## Decision

### 1. Separate @id per Language

Each language variant gets its own `@id`:

```json
// English page
{ "@type": "WebPage", "@id": "https://example.com/en/about", "inLanguage": "en" }

// Croatian page
{ "@type": "WebPage", "@id": "https://example.com/hr/o-nama", "inLanguage": "hr" }
```

### 2. Cross-Language Linking via Hreflang Only

We do NOT try to link language variants in structured data. Instead:
- Use standard `<link rel="alternate" hreflang="x">` tags
- Each page's structured data is self-contained
- Search engines use hreflang to understand variants

Rationale: Schema.org doesn't have a clean pattern for "same page in different language". Using `sameAs` could cause confusion.

### 3. Language-Specific Content

All text in structured data comes from language-specific YAML:

```yaml
# pages/about.yaml
en:
  seo:
    title: "About Us"
  sections:
    - type: "faq"
      content:
        items:
          - question: "What do you do?"
            answer: "We build websites."

hr:
  seo:
    title: "O nama"
  sections:
    - type: "faq"
      content:
        items:
          - question: "Čime se bavite?"
            answer: "Gradimo web stranice."
```

Generated structured data:

```json
// English
{
  "@type": "FAQPage",
  "inLanguage": "en",
  "mainEntity": [{
    "@type": "Question",
    "name": "What do you do?",
    "acceptedAnswer": { "@type": "Answer", "text": "We build websites." }
  }]
}

// Croatian
{
  "@type": "FAQPage",
  "inLanguage": "hr",
  "mainEntity": [{
    "@type": "Question",
    "name": "Čime se bavite?",
    "acceptedAnswer": { "@type": "Answer", "text": "Gradimo web stranice." }
  }]
}
```

### 4. Shared Organization Entity

The organization itself has a single identity, with translated properties:

```json
// On English pages
{
  "@type": "Organization",
  "@id": "https://example.com/#organization",
  "name": "Company Name",
  "description": "We build websites for clients worldwide."
}

// On Croatian pages
{
  "@type": "Organization",
  "@id": "https://example.com/#organization",
  "name": "Company Name",  // Name stays same (it's a proper noun)
  "description": "Gradimo web stranice za klijente diljem svijeta."
}
```

Note: Organization @id is language-agnostic (site root), but description is translated.

### 5. Date and Number Formatting

Use ISO formats in structured data (language-agnostic):
- Dates: `2026-01-13` (ISO 8601)
- Prices: `"price": "99.00", "priceCurrency": "EUR"`

Display formatting happens in Astro templates, not structured data.

## Consequences

### Positive
- Clean, self-contained structured data per language
- No risk of search engines misinterpreting cross-language links
- Relies on proven hreflang mechanism
- Simpler implementation

### Negative
- Some entity duplication across languages
- Can't express "this is the same FAQ in different languages" in structured data
- Organization description repeated per language

### Acceptable Tradeoffs
- Hreflang handles language variant discovery (proven mechanism)
- Entity duplication is minimal overhead
- Simplicity outweighs theoretical completeness

## Implementation Notes

1. Generator must pass `language` to all structured data functions
2. All text content comes from language-specific YAML section
3. Organization @id uses site root, not language path
4. WebPage @id uses full language-specific URL
5. Section @id uses full language-specific URL + fragment
