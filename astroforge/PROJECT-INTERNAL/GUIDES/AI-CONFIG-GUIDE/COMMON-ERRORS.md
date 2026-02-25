# Common Errors and Solutions

> Quick reference for fixing validation and generation errors in ASTROFORGE.

---

## Pydantic Validation Errors

These errors occur during `just web <project>` when YAML structure is invalid.

### Required Field Errors

| Error Message | Cause | Solution |
|--------------|-------|----------|
| `Field required` | Missing required field | Add the missing field to your YAML |
| `page_id: Field required` | Page config missing page_id | Add `page_id: "page-name"` at root level |
| `slug: Field required` | Language block missing slug | Add `slug: "url-path"` under language code |
| `title: Field required` | SEO block missing title | Add `seo.title` field |

### Pattern Validation Errors

| Error Message | Cause | Solution |
|--------------|-------|----------|
| `String should match pattern '^[a-z0-9_]+$'` | Invalid page_id format | Use snake_case: `my_page` not `my-page` |
| `String should match pattern '^[a-z0-9]+(?:-[a-z0-9]+)*$'` | Invalid section id format | Use kebab-case: `my-section` not `my_section` |
| `Invalid URL format` | URL doesn't match expected pattern | Ensure URLs start with `/` or `https://` |

### Type Errors

| Error Message | Cause | Solution |
|--------------|-------|----------|
| `Input should be a valid string` | Expected string, got number | Add quotes: `"123"` not `123` |
| `Input should be a valid list` | Expected array, got string | Use YAML list syntax with `-` |
| `Input should be a valid dictionary` | Expected object, got string | Use nested YAML with indentation |

---

## Translation Sync Errors

These are caught by `just validate <project>`.

### Section Count Mismatch

**Error**: `SECTION_COUNT_MISMATCH: en has 5 sections, hr has 4`

**Cause**: Languages have different number of sections.

**Solution**: Add missing section to the language with fewer sections:
```yaml
# Check which section is missing and add it
hr:
  sections:
    - type: "hero"          # Section 1
    - type: "feature_grid"  # Section 2
    - type: "testimonials"  # Section 3
    - type: "faq"           # Section 4
    # ADD: Missing section 5
    - type: "cta"           # Section 5 - was missing!
```

### Section Type Mismatch

**Error**: `SECTION_TYPE_MISMATCH at index 2: en='faq', hr='testimonials'`

**Cause**: Section types differ between languages at same position.

**Solution**: Ensure section types match in same order:
```yaml
en:
  sections:
    - type: "faq"           # Index 2

hr:
  sections:
    - type: "faq"           # Must also be "faq" at index 2
```

### Content Parity Errors

**Error**: `CONTENT_PARITY: questions has 5 in en but 3 in hr`

**Cause**: List-based content has different item counts.

**Solution**: Add missing items to match counts:
```yaml
en:
  content:
    questions:
      - question: "Q1?"
      - question: "Q2?"
      - question: "Q3?"
      - question: "Q4?"
      - question: "Q5?"

hr:
  content:
    questions:
      - question: "P1?"
      - question: "P2?"
      - question: "P3?"
      - question: "P4?"  # ADD
      - question: "P5?"  # ADD
```

---

## Collection Errors

### Author Not Found

**Error**: `Author 'john-doe' referenced in post but doesn't exist`

**Cause**: Blog post references an author that doesn't exist.

**Solution**: Either:
1. Create the author in `pages/authors-colllection/john-doe.yaml` (3 L's)
2. Or remove `author_slug` from the blog post

### Category Not Found

**Error**: `Category 'training' not found in _collection.yaml`

**Cause**: Post uses `category_id` that isn't defined.

**Solution**: Add category to `_collection.yaml`:
```yaml
categories:
  - id: training  # Must match category_id in posts
    en:
      name: "Training"
      slug: training
    hr:
      name: "Trening"
      slug: trening
```

### Collection Type Mismatch

**Error**: `Collection folder 'blog' doesn't match collection_type 'posts'`

**Cause**: Folder name doesn't match `collection_type` in `_collection.yaml`.

**Solution**: Either rename folder or fix `collection_type`:
```yaml
# If page is pages/blog.yaml and items in pages/blog-colllection/ (3 L's)
collection_type: blog  # Must match the name used in folder suffix
```

---

## URL Errors

### Missing Trailing Slash

**Error**: `URL '/about' missing trailing slash`

**Cause**: Internal URLs must end with `/`.

**Solution**:
```yaml
# Wrong
url: "/about"
button_url: "/services"

# Correct
url: "/about/"
button_url: "/services/"
```

### Invalid Anchor Format

**Error**: `Anchor URL path must end with '/' before '#'`

**Cause**: Path before anchor doesn't have trailing slash.

**Solution**:
```yaml
# Wrong
url: "/contact#form"

# Correct
url: "/contact/#form"
```

---

## Output Validation Errors

### Missing Styles

**Error**: `MISSING_STYLES: .feature-card not found in CSS`

**Cause**: Component uses CSS class not defined in `master.css`.

**Solution**: Add the missing class to `config/master.css`:
```css
.feature-card {
  /* Add required styles */
}
```

### Missing Page Output

**Error**: `Expected page /about/index.html not found in output`

**Cause**: Page config exists but wasn't generated.

**Solution**:
1. Check for Pydantic errors during `just web`
2. Ensure page has valid structure
3. Re-run `just web <project>`

### JSON-LD Errors

**Error**: `Missing @context in JSON-LD`

**Cause**: Structured data block is malformed.

**Solution**: This is usually a generator bug. Report it or check that your config has all required fields for the schema type.

---

## YAML Syntax Errors

### Mapping Values Not Allowed

**Error**: `mapping values are not allowed here`

**Cause**: Usually a string containing `:` without quotes.

**Solution**:
```yaml
# Wrong
title: About Us: Our Story

# Correct
title: "About Us: Our Story"
```

### Duplicate Key

**Error**: `found duplicate key`

**Cause**: Same key appears twice in same block.

**Solution**: Remove the duplicate:
```yaml
# Wrong
seo:
  title: "Page Title"
  title: "Another Title"  # Duplicate!

# Correct
seo:
  title: "Page Title"
```

### Indentation Errors

**Error**: `could not find expected ':'`

**Cause**: Incorrect indentation (tabs or wrong spaces).

**Solution**: Use exactly 2 spaces for indentation, no tabs:
```yaml
# Wrong (tabs or 4 spaces)
section:
    type: "hero"  # 4 spaces - wrong

# Correct (2 spaces)
section:
  type: "hero"    # 2 spaces - correct
```

---

## Quick Diagnostic Commands

```bash
# Check YAML syntax only
just ai-check <project>

# Full validation
just validate <project>

# Generate and validate
just web <project> && just validate <project>

# View full validation log
cat validation_report.log
```

---

*Last updated: 2026-01-17*
