# ASTROFORGE AI Validation Functions

> **⚠️ SECONDARY REFERENCE**: For the primary validation reference, see [ai-validation-functions.md](./ai-validation-functions.md).

> **Note**: These are **reference pseudocode**, NOT callable Python functions. The actual validation runs via Pydantic (during `just web`) and output validators (via `just validate`).

---

This document provides detailed validation function specifications for reference. AI agents should use these as mental checklists when creating configurations.

---

## Table of Contents

1. [Validation Workflow](#validation-workflow)
2. [Core Validation Functions](#core-validation-functions)
3. [Repair Functions](#repair-functions)
4. [Helper Functions](#helper-functions)
5. [Usage Examples](#usage-examples)

---

## Validation Workflow

### When Creating a New Website

```
1. Create site_config.yaml
   └── Call: validate_site_config()

2. For each page:
   a. Create page config with ALL languages
   b. Call: validate_page_structure()
   c. Call: validate_translation_sync()
   d. Call: validate_content_parity()
   e. Call: validate_slugs()
   f. If errors → Call appropriate repair function
   g. Re-validate until all checks pass

3. For collections (blog, etc.):
   a. Create _collection.yaml
   b. Call: validate_collection_config()
   c. For each item, call: validate_collection_item()

4. Final validation:
   └── Call: validate_full_project()
```

### Validation Checklist

Before considering any config file complete, ensure:

- [ ] All configured languages have content
- [ ] Section types match across all languages
- [ ] Section order is identical across all languages
- [ ] List content counts match (FAQs, testimonials, features, etc.)
- [ ] Slugs are translated appropriately
- [ ] All required fields are present
- [ ] URLs end with trailing slashes
- [ ] IDs are unique and follow kebab-case pattern

---

## Core Validation Functions

### `validate_site_config()`

**Purpose**: Validate the site_config.yaml file structure and required fields.

**Input**:
```yaml
config_path: "config/<project>/site_config.yaml"
```

**Checks**:
| Check | Requirement |
|-------|-------------|
| `project_name` | Present, snake_case |
| `site_domain` | Present, starts with https:// |
| `languages` | At least one language defined |
| `languages[].code` | Valid ISO 639-1 code |
| `languages[].og_locale` | Valid locale format (xx_XX) |
| `site_identity` | Present with required fields |
| `navbar_ctas` | CTAs defined for all languages |
| `global_nav_links` | Navigation for all languages |

**Returns**:
```yaml
valid: true|false
errors:
  - field: "languages"
    message: "At least one language required"
    severity: "error"
warnings:
  - field: "social_profiles"
    message: "No social profiles defined"
    severity: "warning"
```

**Example Call**:
```
validate_site_config(
  config_path="config/my-website/site_config.yaml"
)
```

---

### `validate_page_structure()`

**Purpose**: Validate basic page file structure and required fields.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
languages: ["en", "hr"]  # From site_config
```

**Checks**:
| Check | Requirement |
|-------|-------------|
| `page_id` | Present at root level |
| Language blocks | All configured languages present |
| `slug` | Present in each language block |
| `seo.title` | Present and 50-60 chars |
| `seo.meta_description` | Present and 150-160 chars |
| `sections` | At least one section defined |
| Section IDs | Unique, kebab-case format |
| Section types | Valid component types |

**Returns**:
```yaml
valid: true|false
errors:
  - section: "hero"
    language: "hr"
    message: "Missing required field 'headline'"
page_id: "about"
languages_found: ["en", "hr"]
section_count:
  en: 8
  hr: 8
```

---

### `validate_translation_sync()`

**Purpose**: Ensure all languages have identical section structure.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
languages: ["en", "hr"]
```

**Checks**:
| Check | Requirement |
|-------|-------------|
| Section count | Same number of sections in all languages |
| Section types | Same types in same order |
| Section variants | Same variants used |
| Section IDs | Present for each section |

**Returns**:
```yaml
valid: true|false
errors:
  - type: "section_count_mismatch"
    details:
      en: 8
      hr: 6
    message: "Language 'hr' has 6 sections but 'en' has 8"
  - type: "section_type_mismatch"
    position: 3
    details:
      en: "feature_grid"
      hr: "stats_counter"
    message: "Section 3: en has 'feature_grid', hr has 'stats_counter'"
  - type: "variant_mismatch"
    section: "hero"
    position: 0
    details:
      en: "centered"
      hr: "split"
    message: "Hero section: en uses 'centered', hr uses 'split'"
```

**Example Call**:
```
validate_translation_sync(
  page_path="config/fitness-coach/pages/about.yaml",
  languages=["en", "hr"]
)
```

---

### `validate_content_parity()`

**Purpose**: Ensure list-based content has the same count across all languages.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
languages: ["en", "hr"]
```

**Checked List Fields**:
| Field | Component Types |
|-------|-----------------|
| `testimonials` | testimonial_slider |
| `questions` | faq |
| `items` | timeline, accordion, tabs |
| `features` | feature_grid |
| `stats` | stats_counter |
| `services` | service_grid |
| `tiers` | pricing_table |
| `logos` | logo_cloud |
| `links` | social_links |
| `hours` | hours_display |
| `buttons` | hero, call_to_action_banner |
| `projects` | portfolio_grid |
| `categories` | menu_display |

**Returns**:
```yaml
valid: true|false
errors:
  - section_type: "faq"
    section_position: 5
    field: "questions"
    counts:
      en: 5
      hr: 3
    message: "FAQ section: en has 5 questions, hr has 3"
  - section_type: "timeline"
    section_position: 2
    field: "items"
    counts:
      en: 6
      hr: 5
    message: "Timeline section: en has 6 items, hr has 5"
```

**Example Call**:
```
validate_content_parity(
  page_path="config/fitness-coach/pages/contact.yaml",
  languages=["en", "hr"]
)
```

---

### `validate_slugs()`

**Purpose**: Ensure URL slugs are properly translated.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
languages: ["en", "hr"]
```

**Checks**:
| Check | Requirement |
|-------|-------------|
| Slug presence | Each language has a slug |
| Slug format | Lowercase, hyphens only, no special chars |
| Slug translation | Non-home pages should have translated slugs |
| Home slug | Empty string for homepage only |

**Returns**:
```yaml
valid: true|false
slugs:
  en: "about"
  hr: "o-meni"
translated: true
warnings:
  - message: "Slugs are identical across languages - consider translating"
    slugs: { en: "blog", hr: "blog" }
```

---

### `validate_collection_config()`

**Purpose**: Validate collection _collection.yaml file.

**Input**:
```yaml
collection_path: "config/<project>/collections/<name>/_collection.yaml"
languages: ["en", "hr"]
```

**Checks**:
| Check | Requirement |
|-------|-------------|
| `collection_type` | Present (blog, portfolio, etc.) |
| `url_config` | All languages have URL prefixes |
| `url_config.*.tags_prefix` | Present for all languages |
| `url_config.*.author_prefix` | Present for all languages |
| `category_slugs` | All categories have slugs for all languages |
| `categories` | Same categories with translations |
| `breadcrumb_labels` | All languages have labels |

**Returns**:
```yaml
valid: true|false
errors:
  - field: "url_config.hr.tags_prefix"
    message: "Missing tags_prefix for language 'hr'"
```

---

### `validate_collection_item()`

**Purpose**: Validate individual collection item (blog post, etc.).

**Input**:
```yaml
item_path: "config/<project>/collections/<name>/<item>.yaml"
languages: ["en", "hr"]
collection_config: { ... }  # From _collection.yaml
```

**Checks**:
| Check | Requirement |
|-------|-------------|
| `category_id` | Present and matches collection categories |
| `date_published` | Valid ISO date format |
| Language blocks | All languages present |
| `slug` | Present and translated in each language |
| `title` | Present in each language |
| `content` | Present in each language |
| Tags | Same tag count in each language |

**Returns**:
```yaml
valid: true|false
errors:
  - field: "hr.slug"
    message: "Missing slug for Croatian version"
```

---

### `validate_full_project()`

**Purpose**: Run all validations on entire project.

**Input**:
```yaml
project_path: "config/<project>/"
```

**Runs**:
1. `validate_site_config()`
2. `validate_page_structure()` for each page
3. `validate_translation_sync()` for each page
4. `validate_content_parity()` for each page
5. `validate_slugs()` for each page
6. `validate_collection_config()` for each collection
7. `validate_collection_item()` for each item

**Returns**:
```yaml
valid: true|false
summary:
  total_checks: 156
  passed: 152
  failed: 4
  warnings: 8
errors:
  - file: "pages/about.yaml"
    errors: [...]
  - file: "pages/contact.yaml"
    errors: [...]
warnings:
  - file: "collections/blog/_collection.yaml"
    warnings: [...]
```

---

## Repair Functions

### `repair_missing_language()`

**Purpose**: Add missing language block to a page by translating from existing language.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
source_language: "en"
target_language: "hr"
```

**Actions**:
1. Copy section structure from source language
2. Update section IDs to include target language suffix
3. Mark text content as `[TRANSLATE]` placeholders
4. Generate appropriate slug suggestion

**Returns**:
```yaml
success: true|false
added_language: "hr"
sections_created: 8
placeholders_needing_translation: 24
suggested_slug: "o-nama"
```

---

### `repair_section_mismatch()`

**Purpose**: Fix section structure differences between languages.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
reference_language: "en"  # Language to use as template
target_language: "hr"     # Language to fix
```

**Actions**:
1. Get section structure from reference language
2. Add missing sections to target language
3. Reorder sections to match reference
4. Mark new content as `[TRANSLATE]` placeholders

**Returns**:
```yaml
success: true|false
sections_added: 2
sections_reordered: true
changes:
  - action: "added"
    section_type: "feature_grid"
    position: 3
  - action: "added"
    section_type: "faq"
    position: 7
```

---

### `repair_content_parity()`

**Purpose**: Fix list content count mismatches between languages.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
reference_language: "en"
target_language: "hr"
section_position: 5
field: "questions"
```

**Actions**:
1. Get list items from reference language
2. Add missing items to target language with `[TRANSLATE]` placeholders
3. Preserve existing translated items

**Returns**:
```yaml
success: true|false
items_added: 2
field: "questions"
section_type: "faq"
new_items:
  - position: 4
    placeholder: "[TRANSLATE] What's the application process?"
  - position: 5
    placeholder: "[TRANSLATE] Do you offer guarantees?"
```

---

### `repair_slugs()`

**Purpose**: Generate translated slug suggestions.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
language: "hr"
current_slug: "about"
page_title: "O Nama"
```

**Actions**:
1. Analyze page title in target language
2. Generate slug from title (lowercase, hyphenated)
3. Ensure uniqueness

**Returns**:
```yaml
success: true|false
current_slug: "about"
suggested_slug: "o-nama"
generated_from: "page_title"
```

---

### `repair_missing_field()`

**Purpose**: Add missing required field with placeholder.

**Input**:
```yaml
file_path: "config/<project>/pages/<page>.yaml"
language: "hr"
section_position: 2
field_path: "content.subtitle"
reference_value: "Our story and values"
```

**Actions**:
1. Navigate to specified location
2. Add field with `[TRANSLATE: <reference_value>]` placeholder

**Returns**:
```yaml
success: true|false
field_added: "content.subtitle"
placeholder_value: "[TRANSLATE: Our story and values]"
```

---

## Helper Functions

### `get_configured_languages()`

**Purpose**: Get list of configured languages from site_config.

**Input**:
```yaml
project_path: "config/<project>/"
```

**Returns**:
```yaml
languages:
  - code: "en"
    name: "English"
    is_default: true
  - code: "hr"
    name: "Hrvatski"
    is_default: false
```

---

### `get_valid_section_types()`

**Purpose**: Get list of all valid section component types.

**Returns**:
```yaml
section_types:
  - "hero"
  - "page_header"
  - "intro_section"
  - "breadcrumbs"
  - "feature_grid"
  - "stats_counter"
  - "timeline"
  - "accordion"
  - "tabs"
  - "faq"
  - "testimonial_slider"
  - "portfolio_grid"
  - "service_grid"
  - "pricing_table"
  - "menu_display"
  - "class_schedule"
  - "hours_display"
  - "contact_form"
  - "contact_details"
  - "map_embed"
  - "social_links"
  - "newsletter_signup"
  - "call_to_action_banner"
  - "logo_cloud"
  - "video_embed"
  - "image_gallery"
  - "rich_text_content"
  - "blog_listing"
```

---

### `get_section_required_fields()`

**Purpose**: Get required content fields for a section type.

**Input**:
```yaml
section_type: "hero"
```

**Returns**:
```yaml
section_type: "hero"
required_fields:
  - "content.headline"
optional_fields:
  - "content.subheadline"
  - "content.buttons"
  - "content.image_src"
  - "content.image_alt"
list_fields:
  - field: "buttons"
    item_required: ["text", "url"]
```

---

### `compare_sections()`

**Purpose**: Compare sections between two languages.

**Input**:
```yaml
page_path: "config/<project>/pages/<page>.yaml"
lang_a: "en"
lang_b: "hr"
```

**Returns**:
```yaml
match: false
differences:
  - type: "count"
    lang_a_count: 8
    lang_b_count: 6
  - type: "section_type"
    position: 3
    lang_a: "feature_grid"
    lang_b: "stats_counter"
  - type: "content_count"
    position: 5
    section_type: "faq"
    field: "questions"
    lang_a_count: 5
    lang_b_count: 3
```

---

## Usage Examples

### Example 1: Creating a New Page

```python
# 1. Create the page config with all languages
create_page_config("config/my-site/pages/about.yaml", {
    "page_id": "about",
    "en": { ... },
    "hr": { ... }
})

# 2. Validate structure
result = validate_page_structure(
    page_path="config/my-site/pages/about.yaml",
    languages=["en", "hr"]
)

if not result.valid:
    for error in result.errors:
        print(f"Error: {error.message}")
    # Fix issues...

# 3. Validate translation sync
result = validate_translation_sync(
    page_path="config/my-site/pages/about.yaml",
    languages=["en", "hr"]
)

if not result.valid:
    # Auto-repair section mismatches
    repair_section_mismatch(
        page_path="config/my-site/pages/about.yaml",
        reference_language="en",
        target_language="hr"
    )

# 4. Validate content parity
result = validate_content_parity(
    page_path="config/my-site/pages/about.yaml",
    languages=["en", "hr"]
)

if not result.valid:
    for error in result.errors:
        # Auto-repair content count mismatches
        repair_content_parity(
            page_path="config/my-site/pages/about.yaml",
            reference_language="en",
            target_language="hr",
            section_position=error.section_position,
            field=error.field
        )

# 5. Validate slugs
result = validate_slugs(
    page_path="config/my-site/pages/about.yaml",
    languages=["en", "hr"]
)

if result.warnings:
    # Generate translated slug
    suggestion = repair_slugs(
        page_path="config/my-site/pages/about.yaml",
        language="hr",
        current_slug="about",
        page_title="O Nama"
    )
    print(f"Suggested slug: {suggestion.suggested_slug}")
```

### Example 2: Full Project Validation

```python
# Run complete validation
result = validate_full_project(project_path="config/my-site/")

if not result.valid:
    print(f"Validation failed: {result.summary.failed} errors")

    for file_errors in result.errors:
        print(f"\nFile: {file_errors.file}")
        for error in file_errors.errors:
            print(f"  - {error.message}")

    # Attempt auto-repair
    for file_errors in result.errors:
        for error in file_errors.errors:
            if error.type == "section_mismatch":
                repair_section_mismatch(...)
            elif error.type == "content_parity":
                repair_content_parity(...)
            elif error.type == "missing_slug":
                repair_slugs(...)

    # Re-validate
    result = validate_full_project(project_path="config/my-site/")

    if result.valid:
        print("All issues resolved!")
    else:
        print("Manual intervention required")
```

### Example 3: Creating Synchronized Translations

```python
# When adding a new section to an existing page:

# 1. Add section to reference language (e.g., English)
add_section_to_page("config/my-site/pages/home.yaml", "en", {
    "type": "testimonial_slider",
    "id": "testimonials-en",
    "content": {
        "title": "What Our Clients Say",
        "testimonials": [
            { "quote": "...", "author_name": "..." },
            { "quote": "...", "author_name": "..." },
            { "quote": "...", "author_name": "..." }
        ]
    }
})

# 2. Validate - will detect missing section in other languages
result = validate_translation_sync(
    page_path="config/my-site/pages/home.yaml",
    languages=["en", "hr"]
)

# 3. Auto-repair to add section to all languages
if not result.valid:
    repair_section_mismatch(
        page_path="config/my-site/pages/home.yaml",
        reference_language="en",
        target_language="hr"
    )

# 4. Now manually translate the placeholder content
# The repair function will have added:
# {
#     "type": "testimonial_slider",
#     "id": "testimonials-hr",
#     "content": {
#         "title": "[TRANSLATE: What Our Clients Say]",
#         "testimonials": [
#             { "quote": "[TRANSLATE]", "author_name": "[TRANSLATE]" },
#             ...
#         ]
#     }
# }
```

---

## Validation Error Codes

| Code | Description | Repair Function |
|------|-------------|-----------------|
| `MISSING_LANGUAGE` | Language block missing from page | `repair_missing_language()` |
| `SECTION_COUNT_MISMATCH` | Different number of sections | `repair_section_mismatch()` |
| `SECTION_TYPE_MISMATCH` | Different section types | `repair_section_mismatch()` |
| `SECTION_ORDER_MISMATCH` | Sections in different order | `repair_section_mismatch()` |
| `VARIANT_MISMATCH` | Different variants used | Manual fix required |
| `CONTENT_PARITY` | List item count mismatch | `repair_content_parity()` |
| `MISSING_SLUG` | No slug defined | `repair_slugs()` |
| `UNTRANSLATED_SLUG` | Same slug all languages | `repair_slugs()` |
| `MISSING_FIELD` | Required field missing | `repair_missing_field()` |
| `INVALID_SECTION_TYPE` | Unknown component type | Manual fix required |
| `INVALID_ID_FORMAT` | ID not kebab-case | Manual fix required |
| `URL_NO_TRAILING_SLASH` | URL missing trailing slash | Manual fix required |

---

## Integration with Validation System

These function definitions map to the actual Python validation in `scripts/validators/`:

| Function | Python Implementation |
|----------|----------------------|
| `validate_site_config()` | `config_validator.py:_validate_site_config()` |
| `validate_translation_sync()` | `config_validator.py:_validate_translation_sync()` |
| `validate_content_parity()` | `config_validator.py:_validate_content_parity()` |
| `validate_slugs()` | `config_validator.py:_validate_slug_translations()` |
| `validate_full_project()` | `config_validator.py:validate_all()` + `comprehensive_validator.py` |

### Comprehensive Validation (New in 2026-01-16)

The comprehensive validator (`scripts/validators/comprehensive_validator.py`) adds 12 additional checks:

| Check | What It Validates |
|-------|-------------------|
| `validate_slug_uniqueness()` | No duplicate slugs per language |
| `validate_url_collisions()` | No two pages resolve to same URL |
| `validate_tag_references()` | Tags in posts exist in tags collection |
| `validate_author_references()` | Author slugs exist in authors collection |
| `validate_category_ids()` | category_id exists in _collection.yaml |
| `validate_tag_count_parity()` | Same number of tags across languages |
| `validate_required_fields()` | date_published, title, excerpt, slug present |
| `validate_internal_links()` | URLs in config point to valid pages |
| `validate_language_prefix_urls()` | Default language doesn't use /en/ prefix |
| `validate_collection_folder_type()` | Folder name matches collection_type |
| `validate_seo_fields()` | Title 30-70 chars, meta_description 50-160 |
| `validate_image_references()` | Images have alt text |

Run the real validation with:
```bash
just validate <project-name>
```

---

*Last updated: 2026-01-16*
