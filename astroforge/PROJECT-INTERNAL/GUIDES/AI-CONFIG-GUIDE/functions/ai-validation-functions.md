# AI Validation Functions (MANDATORY)

> **CRITICAL**: You MUST execute these validation functions mentally before outputting ANY YAML. These functions replace our Python validators. If any function returns FAIL, fix the issue before proceeding.

---

## How to Use These Functions

1. **Before writing each file**: Run the relevant validation function mentally
2. **After writing each file**: Run `validate_file_complete()` on your output
3. **After writing all files**: Run `validate_project_complete()`
4. **If any validation fails**: Fix immediately, do not proceed

---

## Table of Contents

1. [Site Config Validation](#1-site-config-validation)
2. [Page Validation](#2-page-validation)
3. [Section Validation](#3-section-validation)
4. [Collection Validation](#4-collection-validation)
5. [Cross-File Validation](#5-cross-file-validation)
6. [Final Project Validation](#6-final-project-validation)

---

## 1. Site Config Validation

### Function: `validate_site_config(config)`

```
FUNCTION validate_site_config(config):
    errors = []

    # ===== REQUIRED FIELDS (MUST EXIST) =====

    IF "project_name" NOT IN config:
        errors.ADD("MISSING_REQUIRED: project_name")
    ELSE IF NOT MATCHES(config.project_name, "^[a-z0-9_]+$"):
        errors.ADD("INVALID_FORMAT: project_name must be snake_case (e.g., 'my_site')")

    IF "site_domain" NOT IN config:
        errors.ADD("MISSING_REQUIRED: site_domain")
    ELSE IF NOT STARTS_WITH(config.site_domain, "https://"):
        errors.ADD("INVALID_FORMAT: site_domain must start with https://")

    IF "site_name" NOT IN config:
        errors.ADD("MISSING_REQUIRED: site_name")

    IF "author" NOT IN config:
        errors.ADD("MISSING_REQUIRED: author")

    IF "languages" NOT IN config:
        errors.ADD("MISSING_REQUIRED: languages")
    ELSE IF LENGTH(config.languages) < 1:
        errors.ADD("INVALID_VALUE: languages must have at least 1 entry")
    ELSE:
        FOR EACH lang IN config.languages:
            IF "code" NOT IN lang:
                errors.ADD("MISSING_REQUIRED: languages[].code")
            IF "name" NOT IN lang:
                errors.ADD("MISSING_REQUIRED: languages[].name")
            IF "og_locale" NOT IN lang:
                errors.ADD("MISSING_REQUIRED: languages[].og_locale")

    IF "global_nav_links" NOT IN config:
        errors.ADD("MISSING_REQUIRED: global_nav_links")
    ELSE:
        lang_codes = [lang.code FOR lang IN config.languages]
        FOR EACH code IN lang_codes:
            IF code NOT IN config.global_nav_links:
                errors.ADD("MISSING_REQUIRED: global_nav_links." + code)

    # ===== CRITICAL: astro_config_defaults =====
    IF "astro_config_defaults" NOT IN config:
        errors.ADD("MISSING_REQUIRED: astro_config_defaults (CRITICAL - GENERATION WILL FAIL)")
    ELSE:
        IF "base_path" NOT IN config.astro_config_defaults:
            errors.ADD("MISSING_REQUIRED: astro_config_defaults.base_path")
        IF "output_mode" NOT IN config.astro_config_defaults:
            errors.ADD("MISSING_REQUIRED: astro_config_defaults.output_mode")

    # ===== NAVBAR CTA VALIDATION =====
    IF "navbar_ctas" IN config AND config.navbar_ctas IS NOT NULL:
        FOR EACH cta_key, cta IN config.navbar_ctas:
            IF "type" NOT IN cta:
                errors.ADD("MISSING_REQUIRED: navbar_ctas." + cta_key + ".type")
            ELSE IF cta.type NOT IN ["page_id", "external"]:
                errors.ADD("INVALID_VALUE: navbar_ctas." + cta_key + ".type must be 'page_id' or 'external', got '" + cta.type + "'")

            IF "value" NOT IN cta:
                errors.ADD("MISSING_REQUIRED: navbar_ctas." + cta_key + ".value")

            IF "default_text" NOT IN cta:
                errors.ADD("MISSING_REQUIRED: navbar_ctas." + cta_key + ".default_text")
            ELSE:
                lang_codes = [lang.code FOR lang IN config.languages]
                FOR EACH code IN lang_codes:
                    IF code NOT IN cta.default_text:
                        errors.ADD("MISSING_TRANSLATION: navbar_ctas." + cta_key + ".default_text." + code)

    # ===== SITE IDENTITY VALIDATION =====
    IF "site_identity" IN config AND config.site_identity IS NOT NULL:
        IF "type" NOT IN config.site_identity:
            errors.ADD("MISSING_REQUIRED: site_identity.type")

    RETURN errors
```

### Required site_config.yaml Template

**COPY THIS EXACTLY AND FILL IN VALUES:**

```yaml
# ============================================================
# SITE CONFIGURATION - ALL FIELDS BELOW ARE REQUIRED
# ============================================================

# REQUIRED: Project identifier (snake_case only)
project_name: my_project

# REQUIRED: Full domain with https://
site_domain: https://www.example.com

# REQUIRED: Display name
site_name: "My Website"

# REQUIRED: Site author/owner
author: "Company Name"

# REQUIRED: At least one language
languages:
  - code: en
    name: English
    og_locale: en_US
  # Add more languages as needed:
  # - code: de
  #   name: Deutsch
  #   og_locale: de_DE

# REQUIRED: Navigation links for EACH language
global_nav_links:
  en:
    home: Home
    # Add more nav items:
    # about:
    #   text: About
    #   page_id: about

# ============================================================
# CRITICAL: DO NOT FORGET THIS SECTION - GENERATION WILL FAIL
# ============================================================
astro_config_defaults:
  base_path: /
  output_mode: static

# ============================================================
# OPTIONAL BUT RECOMMENDED
# ============================================================

# Site identity for Schema.org structured data
site_identity:
  type: "Organization"        # Or: LocalBusiness, Restaurant, etc.
  name: "Company Name"
  description: "What we do"
  address:
    streetAddress: "123 Main St"
    addressLocality: "City"
    postalCode: "10000"
    addressCountry: "US"
  contact_point:
    telephone: "+1-555-000-0000"
    contactType: "customer service"
    email: "hello@example.com"

# Social profiles
social_profiles:
  facebook_url: https://facebook.com/example
  instagram_url: https://instagram.com/example

# Navbar CTA button (if you want one)
navbar_ctas:
  primary:
    type: page_id             # MUST be "page_id" or "external" (NOT "url"!)
    value: contact            # page_id if type=page_id, URL if type=external
    default_text:
      en: "Contact Us"        # MUST have entry for EACH language
```

---

## 2. Page Validation

### Function: `validate_page_config(page, languages)`

```
FUNCTION validate_page_config(page, languages):
    errors = []
    lang_codes = [lang.code FOR lang IN languages]

    # ===== REQUIRED ROOT FIELDS =====

    IF "page_id" NOT IN page:
        errors.ADD("MISSING_REQUIRED: page_id")
    ELSE IF NOT MATCHES(page.page_id, "^[a-z0-9_]+$"):
        errors.ADD("INVALID_FORMAT: page_id must be snake_case (letters, numbers, underscores only). Got: '" + page.page_id + "'")

    # ===== LANGUAGE BLOCKS =====

    FOR EACH lang_code IN lang_codes:
        IF lang_code NOT IN page:
            errors.ADD("MISSING_LANGUAGE_BLOCK: " + lang_code + " (every language in site_config must have a block)")
            CONTINUE

        lang_block = page[lang_code]

        # Check slug
        IF "slug" NOT IN lang_block:
            errors.ADD("MISSING_REQUIRED: " + lang_code + ".slug (use empty string '' for homepage)")
        ELSE IF lang_block.slug != "" AND NOT MATCHES(lang_block.slug, "^[a-z0-9]+(?:-[a-z0-9]+)*$"):
            errors.ADD("INVALID_FORMAT: " + lang_code + ".slug must be kebab-case (lowercase, hyphens) or empty string. Got: '" + lang_block.slug + "'")

        # Check SEO
        IF "seo" NOT IN lang_block:
            errors.ADD("MISSING_REQUIRED: " + lang_code + ".seo")
        ELSE:
            seo = lang_block.seo
            IF "title" NOT IN seo OR seo.title == "":
                errors.ADD("MISSING_REQUIRED: " + lang_code + ".seo.title (cannot be empty)")
            IF "meta_description" NOT IN seo OR seo.meta_description == "":
                errors.ADD("MISSING_REQUIRED: " + lang_code + ".seo.meta_description (cannot be empty)")
            ELSE IF LENGTH(seo.meta_description) > 320:
                errors.ADD("INVALID_LENGTH: " + lang_code + ".seo.meta_description exceeds 320 chars")

        # Check sections exist
        IF "sections" NOT IN lang_block:
            errors.ADD("MISSING_REQUIRED: " + lang_code + ".sections (must be a list, can be empty)")

    # ===== CROSS-LANGUAGE VALIDATION =====

    IF ALL lang_codes HAVE sections:
        section_counts = [LENGTH(page[code].sections) FOR code IN lang_codes]
        IF NOT ALL_EQUAL(section_counts):
            errors.ADD("SECTION_COUNT_MISMATCH: Languages have different section counts: " + STR(dict(zip(lang_codes, section_counts))))

        # Check section types match
        first_lang = lang_codes[0]
        first_types = [s.type FOR s IN page[first_lang].sections]

        FOR EACH other_lang IN lang_codes[1:]:
            other_types = [s.type FOR s IN page[other_lang].sections]
            IF first_types != other_types:
                errors.ADD("SECTION_TYPE_MISMATCH: Section types differ between " + first_lang + " and " + other_lang + ". " + first_lang + "=" + STR(first_types) + ", " + other_lang + "=" + STR(other_types))

        # Check section variants match
        FOR i IN RANGE(LENGTH(page[first_lang].sections)):
            first_variant = page[first_lang].sections[i].get("variant")
            FOR EACH other_lang IN lang_codes[1:]:
                other_variant = page[other_lang].sections[i].get("variant")
                IF first_variant != other_variant:
                    errors.ADD("VARIANT_MISMATCH at section " + STR(i) + ": " + first_lang + " has '" + STR(first_variant) + "', " + other_lang + " has '" + STR(other_variant) + "'")

    RETURN errors
```

### Required Page Template

**COPY THIS EXACTLY AND FILL IN VALUES:**

```yaml
# REQUIRED: Page identifier (snake_case)
page_id: "about"

# OPTIONAL
is_conversion_page: false
tags: []

# REQUIRED: One block for EACH language in site_config
en:
  # REQUIRED: URL slug (kebab-case, or "" for homepage)
  slug: "about"

  # REQUIRED: SEO metadata
  seo:
    title: "About Us | Site Name"           # REQUIRED, non-empty
    meta_description: "Description here."   # REQUIRED, max 320 chars

  # REQUIRED: Sections list (can be empty [])
  sections:
    - type: "page_header"
      id: "header-en"                       # kebab-case, unique
      content:
        title: "About Us"

# If you have German (de) in site_config, you MUST have:
de:
  slug: "ueber-uns"                         # Translated slug
  seo:
    title: "Über Uns | Site Name"
    meta_description: "Beschreibung hier."
  sections:                                 # MUST have same count and types as 'en'
    - type: "page_header"                   # MUST match 'en' section type
      id: "header-de"
      content:
        title: "Über Uns"
```

---

## 3. Section Validation

### Function: `validate_section(section, lang_code)`

```
FUNCTION validate_section(section, lang_code):
    errors = []

    # ===== REQUIRED FIELDS =====

    IF "type" NOT IN section:
        errors.ADD("MISSING_REQUIRED: section.type")

    IF "id" NOT IN section:
        errors.ADD("MISSING_REQUIRED: section.id")
    ELSE IF NOT MATCHES(section.id, "^[a-z0-9]+(?:-[a-z0-9]+)*$"):
        errors.ADD("INVALID_FORMAT: section.id must be kebab-case (lowercase letters, numbers, hyphens). Got: '" + section.id + "'")

    IF "content" NOT IN section:
        errors.ADD("MISSING_REQUIRED: section.content")

    RETURN errors
```

### Function: `validate_content_parity(sections_by_lang)`

```
FUNCTION validate_content_parity(sections_by_lang):
    errors = []
    lang_codes = KEYS(sections_by_lang)

    # Fields that MUST have equal counts across languages
    PARITY_FIELDS = [
        "questions",      # FAQ
        "features",       # Feature grid
        "testimonials",   # Testimonials
        "items",          # Timeline, Accordion, Tabs
        "stats",          # Stats counter
        "services",       # Service grid
        "tiers",          # Pricing table
        "buttons",        # CTA buttons
        "hours",          # Hours display
        "links",          # Social links
        "logos",          # Logo cloud
        "categories",     # Menu categories
        "team_members",   # Team showcase
    ]

    FOR i IN RANGE(LENGTH(sections_by_lang[lang_codes[0]])):
        FOR EACH field IN PARITY_FIELDS:
            counts = {}
            FOR EACH lang IN lang_codes:
                section = sections_by_lang[lang][i]
                IF field IN section.content:
                    counts[lang] = LENGTH(section.content[field])

            IF LENGTH(counts) > 0:
                IF NOT ALL_EQUAL(VALUES(counts)):
                    errors.ADD("CONTENT_PARITY_ERROR at section " + STR(i) + ": '" + field + "' counts differ: " + STR(counts))

    RETURN errors
```

### Section Template

```yaml
- type: "hero"                    # REQUIRED - component type (see COMPONENT-CATALOG.md)
  id: "hero-section"              # REQUIRED - kebab-case, unique within page
  variant: "centered"             # OPTIONAL - must match across languages if used
  content:                        # REQUIRED - fields vary by type
    headline: "Welcome"
```

---

## 4. Collection Validation

### Function: `validate_collection_config(collection)`

```
FUNCTION validate_collection_config(collection):
    errors = []

    IF "collection_type" NOT IN collection:
        errors.ADD("MISSING_REQUIRED: collection_type (must match folder name)")

    IF "schema_type" NOT IN collection:
        errors.ADD("MISSING_REQUIRED: schema_type (Schema.org type like 'Course', 'Product')")

    IF "url_config" NOT IN collection:
        errors.ADD("MISSING_REQUIRED: url_config")
    ELSE:
        FOR EACH lang_code, config IN collection.url_config:
            IF "prefix" NOT IN config:
                errors.ADD("MISSING_REQUIRED: url_config." + lang_code + ".prefix")

    RETURN errors
```

### Function: `validate_collection_item(item, collection_type, languages)`

```
FUNCTION validate_collection_item(item, collection_type, languages):
    errors = []

    # Determine ID field name: "courses" -> "course_id"
    id_field = collection_type.RSTRIP("s") + "_id"

    IF id_field NOT IN item:
        errors.ADD("MISSING_REQUIRED: " + id_field + " (e.g., course_id for courses collection)")

    FOR EACH lang IN languages:
        IF lang.code NOT IN item:
            errors.ADD("MISSING_LANGUAGE_BLOCK: " + lang.code)
            CONTINUE

        lang_block = item[lang.code]

        IF "slug" NOT IN lang_block:
            errors.ADD("MISSING_REQUIRED: " + lang.code + ".slug")

        IF "title" NOT IN lang_block:
            errors.ADD("MISSING_REQUIRED: " + lang.code + ".title")

        IF "description" NOT IN lang_block:
            errors.ADD("MISSING_REQUIRED: " + lang.code + ".description")

    RETURN errors
```

### Collection Config Template (`_collection.yaml`)

```yaml
# REQUIRED: Must match folder name
collection_type: courses

# REQUIRED: Schema.org type for structured data
schema_type: Course

# REQUIRED: URL prefix for each language
url_config:
  en:
    prefix: courses               # /courses/item-slug/
  de:
    prefix: kurse                 # /de/kurse/item-slug/

# RECOMMENDED: Breadcrumb labels
breadcrumb_labels:
  en:
    home: "Home"
    courses: "Courses"
  de:
    home: "Startseite"
    courses: "Kurse"
```

### Collection Item Template

```yaml
# REQUIRED: ID field = collection_type (singular) + "_id"
course_id: "my-course"

# REQUIRED: Block for each language
en:
  slug: "my-course"               # REQUIRED
  title: "My Course"              # REQUIRED
  description: "Course desc."     # REQUIRED
  # Additional fields based on schema_type...
  price: 299
  currency: "EUR"
  duration: "PT40H"

de:
  slug: "mein-kurs"
  title: "Mein Kurs"
  description: "Kursbeschreibung."
  price: 299
  currency: "EUR"
  duration: "PT40H"
```

---

## 5. Cross-File Validation

### Function: `validate_internal_links(all_pages, site_config)`

```
FUNCTION validate_internal_links(all_pages, site_config):
    errors = []

    # Build list of valid page_ids
    valid_page_ids = [page.page_id FOR page IN all_pages]

    # Check navbar_ctas references
    IF site_config.navbar_ctas:
        FOR EACH cta_key, cta IN site_config.navbar_ctas:
            IF cta.type == "page_id":
                IF cta.value NOT IN valid_page_ids:
                    errors.ADD("INVALID_REFERENCE: navbar_ctas." + cta_key + ".value references non-existent page_id '" + cta.value + "'. Valid page_ids: " + STR(valid_page_ids))

    # Check global_nav_links references
    FOR EACH lang, nav_items IN site_config.global_nav_links:
        FOR EACH key, item IN nav_items:
            IF IS_OBJECT(item) AND "page_id" IN item:
                IF item.page_id NOT IN valid_page_ids:
                    errors.ADD("INVALID_REFERENCE: global_nav_links." + lang + "." + key + ".page_id references non-existent page_id '" + item.page_id + "'")

    RETURN errors
```

### Function: `validate_url_format(url)`

```
FUNCTION validate_url_format(url):
    errors = []

    # Skip external URLs
    IF STARTS_WITH(url, "http://") OR STARTS_WITH(url, "https://"):
        RETURN errors

    # Skip anchor-only
    IF STARTS_WITH(url, "#"):
        RETURN errors

    # Internal URLs must start with /
    IF NOT STARTS_WITH(url, "/"):
        errors.ADD("INVALID_URL: Internal URL must start with '/' (got '" + url + "')")
        RETURN errors

    # Check trailing slash (except for anchors)
    IF "#" IN url:
        path_part = url.SPLIT("#")[0]
        IF NOT ENDS_WITH(path_part, "/"):
            errors.ADD("INVALID_URL: Path before anchor must end with '/' (got '" + url + "', should be '" + path_part + "/#...')")
    ELSE:
        IF NOT ENDS_WITH(url, "/"):
            errors.ADD("INVALID_URL: Internal URL must end with '/' (got '" + url + "', should be '" + url + "/')")

    RETURN errors
```

### Function: `validate_all_urls_have_pages(all_pages, all_collections)`

**CRITICAL**: Every internal URL in your config must have a corresponding page. If you link to a page, you MUST create it.

```
FUNCTION validate_all_urls_have_pages(all_pages, all_collections):
    errors = []
    missing_pages = []

    # Build set of all valid URLs that will exist
    valid_urls = SET()

    # Add page URLs
    FOR EACH page IN all_pages:
        FOR EACH lang IN page.languages:
            slug = page[lang].slug
            IF page.page_id == "home":
                IF lang == default_language:
                    valid_urls.ADD("/")
                ELSE:
                    valid_urls.ADD("/" + lang + "/")
            ELSE:
                IF lang == default_language:
                    valid_urls.ADD("/" + slug + "/")
                ELSE:
                    valid_urls.ADD("/" + lang + "/" + slug + "/")

    # Add collection listing URLs
    FOR EACH collection IN all_collections:
        FOR EACH lang IN collection.url_config:
            prefix = collection.url_config[lang].prefix
            IF lang == default_language:
                valid_urls.ADD("/" + prefix + "/")
            ELSE:
                valid_urls.ADD("/" + lang + "/" + prefix + "/")

    # Add collection item URLs
    FOR EACH collection IN all_collections:
        FOR EACH item IN collection.items:
            FOR EACH lang IN collection.url_config:
                prefix = collection.url_config[lang].prefix
                slug = item[lang].slug
                IF lang == default_language:
                    valid_urls.ADD("/" + prefix + "/" + slug + "/")
                ELSE:
                    valid_urls.ADD("/" + lang + "/" + prefix + "/" + slug + "/")

    # Collect all internal URLs from CTAs, buttons, and links
    all_internal_urls = collect_all_urls_from_config(all_pages)

    # Check each URL exists
    FOR EACH url IN all_internal_urls:
        IF IS_INTERNAL_URL(url):
            # Extract path (remove anchor)
            path = url.SPLIT("#")[0]
            IF path NOT IN valid_urls:
                missing_pages.ADD(path)

    IF missing_pages.LENGTH > 0:
        errors.ADD("MISSING_PAGES: The following URLs are linked but no page exists for them:")
        FOR EACH url IN missing_pages:
            errors.ADD("  - " + url + " → CREATE THIS PAGE")

    RETURN errors
```

**ACTION REQUIRED**: If this function reports missing pages, you MUST:
1. Create a new page YAML file for each missing URL
2. Add appropriate sections to the page
3. Ensure the page's slug matches the expected URL

**REMEMBER**: You determine what pages the site needs. If you're linking to `/contact/`, create `pages/contact.yaml`.

---

## 6. Final Project Validation

### Function: `validate_project_complete()`

**Run this BEFORE submitting your output.**

```
FUNCTION validate_project_complete():
    errors = []

    # ===== FILE EXISTENCE =====

    REQUIRED_FILES = [
        "site_config.yaml"
    ]

    FOR EACH file IN REQUIRED_FILES:
        IF NOT FILE_EXISTS(file):
            errors.ADD("MISSING_FILE: " + file)

    IF NOT DIRECTORY_EXISTS("pages/"):
        errors.ADD("MISSING_DIRECTORY: pages/")

    IF errors NOT EMPTY:
        RETURN errors  # Cannot continue without required files

    # ===== VALIDATE SITE CONFIG =====

    site_config = YOUR_SITE_CONFIG_YAML
    site_errors = validate_site_config(site_config)
    errors.EXTEND(site_errors)

    IF site_errors NOT EMPTY:
        RETURN errors  # Fix site_config first

    # ===== VALIDATE ALL PAGES =====

    FOR EACH page_file IN pages/:
        page = YOUR_PAGE_YAML
        page_errors = validate_page_config(page, site_config.languages)
        errors.EXTEND(["pages/" + page_file + ": " + e FOR e IN page_errors])

        # Validate each section
        FOR EACH lang IN site_config.languages:
            IF lang.code IN page:
                FOR EACH section IN page[lang.code].sections:
                    section_errors = validate_section(section, lang.code)
                    errors.EXTEND(section_errors)

        # Content parity
        sections_by_lang = {l.code: page[l.code].sections FOR l IN site_config.languages}
        parity_errors = validate_content_parity(sections_by_lang)
        errors.EXTEND(parity_errors)

    # ===== VALIDATE COLLECTIONS =====

    IF DIRECTORY_EXISTS("collections/"):
        FOR EACH collection_dir IN collections/:
            # Check _collection.yaml
            IF NOT FILE_EXISTS(collection_dir + "/_collection.yaml"):
                errors.ADD("MISSING_FILE: " + collection_dir + "/_collection.yaml")
                CONTINUE

            collection = YOUR_COLLECTION_YAML
            coll_errors = validate_collection_config(collection)
            errors.EXTEND(coll_errors)

            # Validate items
            FOR EACH item_file IN collection_dir/*.yaml:
                IF item_file == "_collection.yaml":
                    CONTINUE
                item = YOUR_ITEM_YAML
                item_errors = validate_collection_item(item, collection.collection_type, site_config.languages)
                errors.EXTEND([item_file + ": " + e FOR e IN item_errors])

    # ===== CROSS-FILE VALIDATION =====

    all_pages = [load each page]
    link_errors = validate_internal_links(all_pages, site_config)
    errors.EXTEND(link_errors)

    # ===== URL VALIDATION =====

    FOR EACH page IN all_pages:
        FOR EACH lang IN site_config.languages:
            IF lang.code IN page:
                FOR EACH section IN page[lang.code].sections:
                    urls = EXTRACT_ALL_URLS(section.content)
                    FOR EACH url IN urls:
                        url_errors = validate_url_format(url)
                        errors.EXTEND(url_errors)

    RETURN errors
```

---

## Quick Reference: Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `MISSING_REQUIRED: astro_config_defaults` | Forgot required section | Add `astro_config_defaults:` with `base_path: /` and `output_mode: static` |
| `INVALID_VALUE: navbar_ctas.*.type` | Used "url" instead of valid type | Change to `type: page_id` or `type: external` |
| `SECTION_COUNT_MISMATCH` | Different section counts per language | Add missing sections to match |
| `SECTION_TYPE_MISMATCH` | Different section types per language | Use same types in same order |
| `CONTENT_PARITY_ERROR` | Different item counts in lists | Add missing items (FAQs, features, etc.) |
| `INVALID_FORMAT: page_id` | Used kebab-case | Use snake_case: `my_page` not `my-page` |
| `INVALID_FORMAT: section.id` | Used snake_case | Use kebab-case: `my-section` not `my_section` |
| `INVALID_URL: missing trailing slash` | URL without `/` | Add trailing slash: `/about/` not `/about` |
| `MISSING_LANGUAGE_BLOCK` | Page missing a language | Add block for each language in site_config |

---

## Validation Checklist (EXECUTE BEFORE SUBMITTING)

```
□ site_config.yaml
  □ project_name exists and is snake_case (a-z, 0-9, _ only)
  □ site_domain exists and starts with https://
  □ site_name exists
  □ author exists
  □ languages has at least 1 entry with code, name, og_locale
  □ global_nav_links has entry for EACH language code
  □ astro_config_defaults EXISTS with base_path: / and output_mode: static
  □ If navbar_ctas present: type is "page_id" or "external" (NOT "url")
  □ If navbar_ctas present: default_text has entry for EACH language

□ Each page file
  □ page_id exists and is snake_case
  □ EVERY language in site_config has a block (en:, de:, etc.)
  □ Each language block has slug (can be "" for homepage only)
  □ Each language block has seo.title (non-empty)
  □ Each language block has seo.meta_description (non-empty, ≤320 chars)
  □ Each language block has sections (list, can be empty)
  □ Section COUNT matches across ALL languages
  □ Section TYPES match across ALL languages (same order)
  □ Section VARIANTS match across ALL languages

□ Each section
  □ type exists (valid component type)
  □ id exists and is kebab-case (a-z, 0-9, - only)
  □ content exists

□ Content parity (list items)
  □ questions count matches across languages (FAQ)
  □ features count matches across languages (feature_grid)
  □ testimonials count matches across languages
  □ items count matches across languages
  □ buttons count matches across languages
  □ ALL list-based content has EQUAL counts

□ Collections (if any)
  □ _collection.yaml exists in each collection folder
  □ collection_type matches folder name
  □ schema_type is valid Schema.org type
  □ url_config has prefix for EACH language
  □ Each item has {type_singular}_id field (courses → course_id)
  □ Each item has block for EACH language
  □ Each item language block has slug, title, description

□ URLs
  □ All internal URLs start with /
  □ All internal URLs end with /
  □ Anchor URLs have / before # (e.g., /contact/#form)

□ References
  □ navbar_ctas.*.value references existing page_id (if type=page_id)
  □ global_nav_links.*.*.page_id references existing page_id
```

---

*Last updated: 2026-01-17*
