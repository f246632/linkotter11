# ASTROFORGE YAML Syntax Rules

> **CRITICAL**: AI agents MUST follow these rules to avoid config validation failures.

This document contains syntax rules learned from common errors. Read this BEFORE creating any config files.

---

## Table of Contents

1. [**CRITICAL: site_config.yaml Required Fields**](#critical-site_configyaml-required-fields)
2. [Identifier Patterns](#identifier-patterns)
3. [Content Text Rules](#content-text-rules)
4. [URL Rules](#url-rules)
5. [YAML Formatting](#yaml-formatting)
6. [Validation Checklist](#validation-checklist)

---

## CRITICAL: site_config.yaml Required Fields

> **WARNING**: Missing any of these fields will cause generation to FAIL with "Field required" error.

### Minimum Required site_config.yaml

Every site_config.yaml MUST contain ALL of these fields:

```yaml
# ============================================================
# REQUIRED FIELDS - COPY THIS TEMPLATE
# ============================================================

project_name: my_project          # REQUIRED: snake_case only
site_domain: https://example.com  # REQUIRED: full URL with https://
site_name: "My Website"           # REQUIRED: display name
author: "Company Name"            # REQUIRED: author name

# REQUIRED: At least one language
languages:
  - code: en                      # REQUIRED per language
    name: English                 # REQUIRED per language
    og_locale: en_US              # REQUIRED per language

# REQUIRED: Navigation for each language in languages list
global_nav_links:
  en:                             # MUST match language codes above
    home: Home

# ============================================================
# CRITICAL: DO NOT FORGET THIS SECTION
# ============================================================
astro_config_defaults:            # REQUIRED - GENERATION WILL FAIL WITHOUT THIS
  base_path: /                    # REQUIRED
  output_mode: static             # REQUIRED
```

### navbar_ctas Valid Values

If you include `navbar_ctas`, the `type` field has ONLY two valid values:

```yaml
navbar_ctas:
  primary:
    type: page_id        # Links to internal page by page_id
    # OR
    type: external       # Links to external URL

    # ❌ WRONG - This will fail:
    # type: url          # "url" is NOT a valid value!
```

**Examples:**

```yaml
# ✅ CORRECT - Link to internal page
navbar_ctas:
  primary:
    type: page_id
    value: contact              # References page_id from pages/contact.yaml
    default_text:
      en: "Contact Us"

# ✅ CORRECT - Link to external URL
navbar_ctas:
  primary:
    type: external
    value: "https://booking.example.com"
    default_text:
      en: "Book Now"

# ❌ WRONG - Invalid type
navbar_ctas:
  primary:
    type: url                   # INVALID! Use "external" instead
    value: "/contact/"
```

---

## Identifier Patterns

### `page_id` - UNDERSCORES ONLY

**Pattern**: `^[a-z0-9_]+$`

The `page_id` field MUST use:
- Lowercase letters (a-z)
- Numbers (0-9)
- Underscores (_)

**NEVER use hyphens in page_id!**

```yaml
# ✅ CORRECT
page_id: "about"
page_id: "contact_us"
page_id: "services_page"
page_id: "blog_listing"
page_id: "content_sections"

# ❌ WRONG - Will fail validation
page_id: "about-us"        # Hyphen not allowed
page_id: "content-sections" # Hyphen not allowed
page_id: "Contact"         # Uppercase not allowed
page_id: "my page"         # Space not allowed
```

### Section `id` - KEBAB-CASE

**Pattern**: `^[a-z0-9]+(?:-[a-z0-9]+)*$`

Section IDs use kebab-case (hyphens):
- Lowercase letters
- Numbers
- Hyphens between words

```yaml
# ✅ CORRECT
id: "hero-main"
id: "faq-section"
id: "contact-form-1"
id: "stats-counter"

# ❌ WRONG
id: "hero_main"      # Underscore not allowed
id: "HeroMain"       # Uppercase not allowed
id: "hero main"      # Space not allowed
id: "-hero"          # Cannot start with hyphen
id: "hero-"          # Cannot end with hyphen
```

### Summary Table

| Field | Pattern | Separator | Example |
|-------|---------|-----------|---------|
| `page_id` | `^[a-z0-9_]+$` | Underscore | `content_sections` |
| Section `id` | `^[a-z0-9]+(?:-[a-z0-9]+)*$` | Hyphen | `content-section` |
| `slug` | lowercase + hyphens | Hyphen | `about-us` |

---

## Content Text Rules

### Avoid Code Blocks in FAQ/Content

Content that gets serialized to JSON-LD should NOT contain:
- Triple backticks (```)
- Inline backticks (`)
- Complex markdown that includes special characters

**Why**: When content is embedded in JSON-LD structured data, special characters can break the JavaScript parsing.

```yaml
# ❌ WRONG - Will break JSON-LD
- type: "faq"
  content:
    questions:
      - question: "How do I configure this?"
        answer: |
          Use the following code:
          ```yaml
          config:
            setting: value
          ```

# ✅ CORRECT - Plain text works
- type: "faq"
  content:
    questions:
      - question: "How do I configure this?"
        answer: "Add a config section to your YAML file with the setting and value properties. The framework handles the rest automatically."
```

### Markdown Formatting Guidelines

For content that may be embedded in structured data:

| Formatting | Safe | Avoid |
|------------|------|-------|
| Plain text | ✅ | - |
| Simple sentences | ✅ | - |
| Lists (bullet points) | ⚠️ Use sparingly | Nested lists |
| Bold/italic | ⚠️ May work | Heavy markdown |
| Code blocks | ❌ | Always |
| Backticks | ❌ | Always |
| Special chars | ❌ | `<`, `>`, `"` |

### Content in rich_text_content

The `rich_text_content` section is safer for markdown because it renders directly to HTML, not JSON-LD. However, still avoid:

```yaml
# ⚠️ AVOID in any content field
text: |
  Here is some `code` with backticks

  ```json
  { "key": "value" }
  ```

# ✅ SAFER approach
text: |
  The configuration uses a JSON format with key-value pairs.
  See the documentation for complete examples.
```

### Escaping Special Characters

If you MUST include special characters, escape them:

```yaml
# For quotes in YAML strings
text: "He said \"Hello\" to everyone"

# For colons at start of value
text: ": This starts with a colon"  # Wrap in quotes

# For special YAML characters
text: "Price: $100 (50% off)"  # Safe in quotes
```

---

## URL Rules

### Trailing Slashes REQUIRED

All internal URLs MUST end with a trailing slash:

```yaml
# ✅ CORRECT
url: "/"
url: "/about/"
url: "/services/"
url: "/blog/post-name/"
url: "/contact/#form"

# ❌ WRONG
url: "/about"
url: "/services"
url: "/blog/post-name"
```

### Anchor Links

For anchor links, add the slash BEFORE the hash:

```yaml
# ✅ CORRECT
url: "/contact/#form"
url: "/pricing/#enterprise"
url: "/#features"

# ❌ WRONG
url: "/contact#form"
url: "/pricing#enterprise"
```

### External URLs

External URLs are exempt from trailing slash rule:

```yaml
# ✅ External URLs - any format OK
url: "https://github.com/example"
url: "https://twitter.com/example"
is_external: true
```

### URL Construction for Multilingual

| Language | Default | Non-default |
|----------|---------|-------------|
| English (default) | `/about/` | - |
| Croatian | - | `/hr/o-nama/` |
| German | - | `/de/uber-uns/` |

```yaml
# Default language: NO prefix
en:
  slug: "about"  # Results in /about/

# Non-default language: WITH prefix
hr:
  slug: "o-nama"  # Results in /hr/o-nama/
```

---

## YAML Formatting

### String Quoting

Quote strings that contain special characters:

```yaml
# ✅ CORRECT - quoted strings
title: "Welcome to Our Site!"
description: "We're the #1 choice for quality."
price: "$99.00"

# ⚠️ May cause issues - unquoted
title: Welcome to Our Site!  # OK but risky
description: We're #1  # YAML comment issue!
```

### Multiline Strings

Use `|` for multiline content (preserves newlines):

```yaml
# ✅ CORRECT - literal block
text: |
  This is the first paragraph.

  This is the second paragraph with a blank line above.

# ✅ CORRECT - folded block (joins lines)
text: >
  This is a long sentence that
  will be joined into one line.
```

### List Formatting

Consistent indentation:

```yaml
# ✅ CORRECT
sections:
  - type: "hero"
    id: "hero-main"
    content:
      headline: "Welcome"
      buttons:
        - type: "primary"
          text: "Get Started"
          url: "/contact/"

# ❌ WRONG - inconsistent indentation
sections:
- type: "hero"  # Should be indented
  id: "hero-main"
   content:     # Extra space
```

---

## Validation Checklist

### Before Creating site_config.yaml (CRITICAL)

- [ ] `project_name` exists and uses snake_case only
- [ ] `site_domain` exists and starts with `https://`
- [ ] `site_name` exists
- [ ] `author` exists
- [ ] `languages` has at least 1 entry with `code`, `name`, `og_locale`
- [ ] `global_nav_links` has entry for EACH language code
- [ ] **`astro_config_defaults`** exists with `base_path: /` and `output_mode: static`
- [ ] If `navbar_ctas` present: `type` is `"page_id"` or `"external"` (NOT `"url"`)

### Before Creating a Page Config

- [ ] `page_id` uses only lowercase letters, numbers, underscores
- [ ] Section `id` values use kebab-case (hyphens)
- [ ] All URLs end with trailing slash
- [ ] No code blocks in FAQ answers or content that becomes JSON-LD
- [ ] All strings with special chars are properly quoted
- [ ] All languages have identical section structure

### Quick Pre-Flight Check

Run this mental checklist for each page:

1. **page_id format**: `my_page_name` ✓ or `my-page-name` ✗
2. **Section IDs**: `my-section-id` ✓ or `my_section_id` ✗
3. **URLs**: End with `/` ✓
4. **Content**: Plain text, no backticks ✓
5. **Languages**: Same sections, same order ✓

### Common Mistakes Quick Reference

| Mistake | Example | Fix |
|---------|---------|-----|
| Hyphen in page_id | `page_id: "about-us"` | `page_id: "about_us"` |
| Underscore in section id | `id: "hero_main"` | `id: "hero-main"` |
| Missing trailing slash | `url: "/contact"` | `url: "/contact/"` |
| Code in FAQ | `answer: "Use \`code\`"` | `answer: "Use the code command"` |
| Unquoted special chars | `title: We're #1` | `title: "We're #1"` |

---

## Validation Commands

After creating configs, validate with:

```bash
# Quick config validation (fast)
just validate-quick

# Full validation including output
just validate <project-name>

# Generate and validate
just web <project-name>
```

### Understanding Validation Errors

| Error Message | Likely Cause | Fix |
|---------------|--------------|-----|
| `String should match pattern '^[a-z0-9_]+$'` | Hyphen in page_id | Change to underscore |
| `String should match pattern '^[a-z0-9]+(?:-[a-z0-9]+)*$'` | Invalid section ID | Use kebab-case |
| `';' expected` in Astro file | Special chars in content broke JSON | Remove backticks/code blocks |
| `Missing @context in block` | JSON-LD parsing failed | Check content for special chars |

For a complete list of errors and solutions, see [COMMON-ERRORS.md](./COMMON-ERRORS.md).

---

*Last updated: 2026-01-17*
