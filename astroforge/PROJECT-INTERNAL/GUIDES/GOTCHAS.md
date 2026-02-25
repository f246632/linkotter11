# ASTROFORGE Gotchas & Pitfalls

Common issues and how to avoid them when developing the ASTROFORGE framework.

---

## Table of Contents

1. [Pydantic / Validation](#pydantic--validation)
2. [Structured Data](#structured-data)
3. [Astro / Templates](#astro--templates)
4. [CSS / Styling](#css--styling)
5. [Generator / Build](#generator--build)
6. [Multilingual](#multilingual)
7. [Identifiers & Patterns](#identifiers--patterns)
8. [Content Serialization](#content-serialization)
9. [AI Agent Validation](#ai-agent-validation)
10. [Debugging Commands](#debugging-commands)

---

## Pydantic / Validation

### 1. Forgetting to Add Type to Union

**Symptom**: New section type fails validation with "invalid discriminator"

**Cause**: Added model but forgot to add to `SectionContentType` union

**Fix**: Always add new content models to the union in `sections.py`:
```python
SectionContentType = Union[
    HeroContent,
    FAQSectionContent,
    YourNewContent,  # Don't forget this!
]
```

Also add to `type_to_content_model_map`:
```python
type_to_content_model_map = {
    # ...
    "your_new_type": YourNewContent,
}
```

---

### 2. Field Order in Pydantic v2

**Symptom**: Validation errors about required fields

**Cause**: In Pydantic v2, fields with defaults must come after required fields

**Fix**:
```python
# WRONG
class Model(BaseModel):
    optional: str = "default"
    required: str  # Error!

# RIGHT
class Model(BaseModel):
    required: str
    optional: str = "default"
```

---

### 3. List Default Factory

**Symptom**: Mutable default argument warning or shared state

**Cause**: Using `[]` as default instead of `default_factory`

**Fix**:
```python
# WRONG
items: list[Item] = []

# RIGHT
items: list[Item] = Field(default_factory=list)
```

---

## Structured Data

### 4. Missing @id for Cross-References

**Symptom**: Rich Results Test shows unlinked entities

**Cause**: Entities referenced elsewhere don't have `@id`

**Fix**: Always include `@id` for entities that may be referenced:
```json
{
  "@type": "Person",
  "@id": "https://example.com/about#team-john",
  "name": "John"
}
```

---

### 5. Wrong inLanguage Value

**Symptom**: Google shows wrong language in search results

**Cause**: Using locale format instead of language code

**Fix**:
```json
// WRONG
"inLanguage": "en_US"

// RIGHT
"inLanguage": "en"
```

---

### 6. Structured Data Not in <head>

**Symptom**: Search engines may not find structured data

**Cause**: JSON-LD script placed in wrong location

**Fix**: JSON-LD can be anywhere in HTML, but prefer:
- Page-level: in `<head>` via layout
- Section-level: immediately after section element

---

## Astro / Templates

### 7. Props Interface Mismatch

**Symptom**: TypeScript errors or undefined props

**Cause**: Astro Props interface doesn't match what Python sends

**Fix**: Ensure `data_preparer.py` output matches Astro interface exactly

---

### 8. set:html XSS Risk

**Symptom**: HTML not rendering or security concerns

**Cause**: Using `set:html` with user content

**Fix**: Only use `set:html` for:
- Trusted JSON-LD
- Markdown-rendered content (sanitized)

Never for raw user input.

---

### 9. Missing Fragment in Dynamic Routes

**Symptom**: 404 on generated pages

**Cause**: Astro page not generating all language variants

**Fix**: Ensure `getStaticPaths()` returns all language/slug combinations

---

## CSS / Styling

### 10. Styles Not Applied

**Symptom**: Component renders but has no styling

**Cause**: Selector doesn't match `data-component` attribute

**Fix**: Check exact match:
```css
/* Component has data-component="hero-section" */

/* WRONG */
[data-component="hero"] { }

/* RIGHT */
[data-component="hero-section"] { }
```

---

### 11. Variant Styles Not Working

**Symptom**: Variant attribute present but styles don't apply

**Cause**: Specificity issue or typo in variant name

**Fix**: Check both attribute value and CSS selector:
```astro
<section data-variant={variant}>  <!-- Check this value -->
```
```css
[data-variant="alt"] { }  /* Must match exactly */
```

---

### 12. Tailwind v4 Breaking Changes

**Symptom**: Classes that worked in v3 don't work

**Cause**: Tailwind v4 syntax changes

**Fix**: Check Tailwind v4 migration guide, especially:
- `@theme` instead of `theme.extend`
- New color syntax
- Container queries

---

## Generator / Build

### 13. Jinja2 Undefined Variable

**Symptom**: Build fails with UndefinedError

**Cause**: Template variable not passed from Python

**Fix**: Check `data_preparer.py` includes all required variables:
```python
return {
    "content": content,
    "seo": seo,
    "structured_data": structured_data,  # Don't forget!
}
```

---

### 14. pnpm Install Fails

**Symptom**: Build fails at dependency installation

**Cause**: Node version mismatch or lockfile issue

**Fix**:
```bash
# In generated project directory
rm -rf node_modules pnpm-lock.yaml
pnpm install
```

---

### 15. Output Directory Conflicts

**Symptom**: Old files persist after regeneration

**Cause**: Generator doesn't clean output directory

**Fix**: Run `just clean` before `just web`:
```bash
just clean && just web
```

---

## Multilingual

### 16. Missing Language Variant

**Symptom**: Page 404s for one language

**Cause**: YAML config missing language key

**Fix**: Ensure all languages defined in `site_config.yaml` have content:
```yaml
# site_config.yaml has: languages: [en, hr]
# Page must have both:
en:
  slug: "about"
hr:
  slug: "o-nama"
```

---

### 17. Hreflang Self-Reference

**Symptom**: SEO warnings about hreflang

**Cause**: Page doesn't include self-referencing hreflang

**Fix**: Every page must include hreflang for itself:
```html
<!-- On /en/about/ -->
<link rel="alternate" hreflang="en" href="https://example.com/en/about/" />
<link rel="alternate" hreflang="hr" href="https://example.com/hr/o-nama/" />
```

---

### 18. Hardcoded Strings in Components

**Symptom**: Text not translating

**Cause**: String directly in Astro template

**Fix**: All text must come from content prop:
```astro
<!-- WRONG -->
<button>Submit</button>

<!-- RIGHT -->
<button>{content.submit_button_text}</button>
```

---

### 19. Default Language URL Prefix

**Symptom**: Default language pages have `/en/` prefix when they shouldn't

**Cause**: URL generation always adding language prefix

**Fix**: Check if current language is default before adding prefix:
```python
if lang_code == default_lang_code:
    output_path = f"/{prefix}/{slug}/"
else:
    output_path = f"/{lang_code}/{prefix}/{slug}/"
```

**Validation**: The comprehensive validator now catches this with the `LANG_PREFIX_URL` error.

---

### 19a. Language Prefix in Content URLs (NEW)

**Symptom**: Validation error `LANG_PREFIX_URL` on internal links

**Cause**: Content (blog posts, pages) uses `/en/contact/` instead of `/contact/` for default language

**Example**:
```yaml
# WRONG - English content (default language) using /en/ prefix
en:
  content: |
    Contact us at [this page](/en/contact/).

# RIGHT - Default language uses no prefix
en:
  content: |
    Contact us at [this page](/contact/).
```

**Fix**:
- Default language content: Use URLs without language prefix (`/contact/`)
- Non-default language content: Use URLs with language prefix (`/hr/kontakt/`)

**Validation**: The comprehensive validator catches this automatically.

---

### 20. Double Slashes in Absolute URLs

**Symptom**: URLs like `https://example.com//hr/page/`

**Cause**: `site_domain` ends with `/` and path starts with `/`

**Fix**: Always strip trailing slash from domain:
```python
site_domain = str(site_config.site_domain).rstrip('/')
url = f"{site_domain}/{lang}/page/"
```

---

### 21. Nested Config Slug Lookup

**Symptom**: Slug is `None` in generated content

**Cause**: Collection item has slug inside language content, not at root

**Fix**: Check both levels:
```python
slug = item.get("slug")
if not slug:
    slug = item.get(default_lang, {}).get("slug")
```

---

### 22. Validation False Positives for Translated Slugs

**Symptom**: Validator reports "page missing language versions" for pages that exist

**Cause**: Validator grouping by URL path, not recognizing `/tags/` and `/oznake/` as same page

**Fix**: Use hreflang tags to group pages, not URL paths

---

### 23. Missing SEO Props in Collection Templates

**Symptom**: Tag/author pages missing hreflang, wrong canonical

**Cause**: Template not receiving `alternate_urls`, `canonical_url`, `x_default_href`

**Fix**: Generator must compute and pass all SEO props:
```python
context = {
    "alternate_urls": alternate_urls,
    "canonical_url": canonical_url,
    "x_default_href": x_default_href,
}
```

---

## Identifiers & Patterns

### 24. Hyphen in page_id

**Symptom**: Validation error `String should match pattern '^[a-z0-9_]+$'`

**Cause**: Using hyphens instead of underscores in `page_id`

**Fix**: `page_id` must use underscores only:
```yaml
# WRONG
page_id: "about-us"
page_id: "content-sections"

# RIGHT
page_id: "about_us"
page_id: "content_sections"
```

---

### 25. Underscore in Section ID

**Symptom**: Validation error about section ID pattern

**Cause**: Using underscores instead of hyphens in section `id`

**Fix**: Section IDs use kebab-case (hyphens):
```yaml
# WRONG
id: "hero_main"
id: "faq_section"

# RIGHT
id: "hero-main"
id: "faq-section"
```

---

## Content Serialization

### 26. Code Blocks in FAQ/Content Break JSON-LD

**Symptom**: Astro build error `';' expected` or `Missing @context in block`

**Cause**: Content containing backticks or code blocks gets serialized to JSON-LD and breaks JavaScript parsing

**Fix**: Use plain text descriptions instead of code examples:
```yaml
# WRONG - breaks JSON-LD
- question: "How to configure?"
  answer: |
    Use this code:
    ```yaml
    config: value
    ```

# RIGHT - plain text
- question: "How to configure?"
  answer: "Add a config section to your YAML file with the required settings."
```

---

### 27. Special Characters in Content

**Symptom**: JSON-LD validation errors or malformed structured data

**Cause**: Unescaped special characters in content fields

**Fix**: Avoid or escape special characters:
```yaml
# PROBLEMATIC
text: "Use `code` for inline snippets"
text: "See **bold** and *italic*"

# SAFER
text: "Use the code command for inline snippets"
text: "See the bold and italic formatting options"
```

---

## AI Agent Validation

### 28. Not Running Pre-flight Check

**Symptom**: Errors discovered only after full generation

**Cause**: Skipping the quick validation step

**Fix**: Always run pre-flight check before generating:
```bash
just ai-check <project-name>  # Quick syntax check
just validate <project-name>  # Full validation
just web <project-name>       # Generate
```

---

### 29. Identifier Pattern Confusion

**Symptom**: Mixing up which fields use underscores vs hyphens

**Cause**: Not knowing the different patterns for different fields

**Fix**: Remember the rule:

| Field | Separator | Example |
|-------|-----------|---------|
| `page_id` | Underscore | `my_page` |
| Section `id` | Hyphen | `my-section` |
| `slug` | Hyphen | `my-page` |

---

## Debugging Commands

```bash
# Validate configs only (fast)
just validate

# Full build with verbose output
just web 2>&1 | tee build.log

# Check generated JSON-LD
grep -A 20 "application/ld+json" output/*/dist/**/*.html

# Find all section types in use
grep -r "type:" config/*/pages/*.yaml | grep -v "#"

# Check for hardcoded strings in components
grep -r ">[A-Z][a-z]" templates_astro/src/components/

# Run AI pre-flight check
just ai-check <project-name>

# Run comprehensive validation on specific project
just validate <project-name>

# Check for language prefix issues in content
grep -r "/en/" config/*/collections/**/*.yaml
```

---

*Last updated: 2026-01-16*
