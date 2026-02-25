# ASTROFORGE AI Validation Workflow

> **⚠️ SECONDARY REFERENCE**: For the primary validation reference, see [ai-validation-functions.md](./ai-validation-functions.md).

> **Note**: These are **reference workflows**, NOT automated processes. Validation actually runs via Pydantic (during `just web`) and output validators (via `just validate`).

---

This document provides a step-by-step workflow for AI agents creating ASTROFORGE configurations. Use this as a mental checklist.

---

## Golden Rules

1. **Never create a page without all languages** - Every page must have content for ALL configured languages
2. **Validate after every page** - Don't batch pages; validate each one before moving to the next
3. **Reference language first** - Always complete the primary language first, then translate
4. **Same structure, different text** - Only text content differs between languages; structure is identical
5. **Fix immediately** - When validation fails, fix before continuing

---

## Phase 1: Project Setup

### Step 1.1: Create Site Configuration

```yaml
# config/<project>/site_config.yaml

project_name: my_website
site_domain: https://www.example.com
site_name: "My Website"
author: "Company Name"

languages:
  - code: en
    name: English
    og_locale: en_US
  - code: hr
    name: Hrvatski
    og_locale: hr_HR

# ... rest of config
```

### Step 1.2: Validate Site Config

```
Call: validate_site_config(config_path="config/my-website/site_config.yaml")
```

**Required Checks**:
- [ ] `project_name` is snake_case
- [ ] `site_domain` starts with `https://`
- [ ] At least one language defined
- [ ] All languages have `code`, `name`, `og_locale`
- [ ] `site_identity` has required fields
- [ ] Navigation defined for all languages

**If validation fails**: Fix issues before proceeding.

---

## Phase 2: Page Creation Workflow

### Step 2.1: Plan All Pages

Before creating any pages, list all pages needed:

```
Pages to create:
1. home.yaml (homepage)
2. about.yaml
3. services.yaml
4. contact.yaml
5. ... (any additional pages)
```

### Step 2.2: Create Each Page (One at a Time)

For EACH page, follow this exact sequence:

#### A. Create Primary Language First

```yaml
# config/<project>/pages/about.yaml

page_id: "about"
is_conversion_page: false
tags: ["informational"]

en:
  slug: "about"
  seo:
    title: "About Us | Company Name"
    meta_description: "Learn about our story, mission, and the team behind Company Name."

  sections:
    - type: "breadcrumbs"
      id: "breadcrumbs-en"
      variant: "default"
      content:
        items:
          - label: "Home"
            url: "/"
          - label: "About"
            url: null

    - type: "hero"
      id: "hero-en"
      variant: "split"
      content:
        headline: "Our Story"
        subheadline: "Building excellence since 2010"

    - type: "intro_section"
      id: "intro-en"
      variant: "default"
      content:
        title: "Who We Are"
        text: "Our story begins..."

    - type: "timeline"
      id: "timeline-en"
      variant: "alternating"
      content:
        title: "Our Journey"
        items:
          - title: "Founded"
            date: "2010"
            description: "Company established"
          - title: "Growth"
            date: "2015"
            description: "Expanded operations"
          - title: "Today"
            date: "2024"
            description: "Industry leader"

    - type: "faq"
      id: "faq-en"
      variant: "accordion"
      content:
        title: "Common Questions"
        questions:
          - question: "Question 1?"
            answer: "Answer 1"
          - question: "Question 2?"
            answer: "Answer 2"
          - question: "Question 3?"
            answer: "Answer 3"

    - type: "call_to_action_banner"
      id: "cta-en"
      variant: "highlight"
      content:
        title: "Ready to Get Started?"
        button:
          type: "primary"
          text: "Contact Us"
          url: "/contact/"
```

#### B. Copy Structure to Secondary Languages

**CRITICAL**: Copy the EXACT same structure for each additional language.

```yaml
# Add Croatian version to the same file

hr:
  slug: "o-nama"  # Translated slug
  seo:
    title: "O Nama | Ime Tvrtke"
    meta_description: "Saznajte više o našoj priči, misiji i timu iza Ime Tvrtke."

  sections:
    # MUST match English structure exactly
    - type: "breadcrumbs"  # Same type
      id: "breadcrumbs-hr"  # Different ID (language suffix)
      variant: "default"    # Same variant
      content:
        items:              # Same number of items
          - label: "Početna"
            url: "/hr/"
          - label: "O Nama"
            url: null

    - type: "hero"         # Same type as English
      id: "hero-hr"
      variant: "split"     # Same variant as English
      content:
        headline: "Naša Priča"
        subheadline: "Gradimo izvrsnost od 2010."

    - type: "intro_section"
      id: "intro-hr"
      variant: "default"
      content:
        title: "Tko Smo Mi"
        text: "Naša priča počinje..."

    - type: "timeline"     # Same type
      id: "timeline-hr"
      variant: "alternating"  # Same variant
      content:
        title: "Naše Putovanje"
        items:              # MUST have same number of items
          - title: "Osnivanje"
            date: "2010"
            description: "Tvrtka osnovana"
          - title: "Rast"
            date: "2015"
            description: "Proširenje poslovanja"
          - title: "Danas"
            date: "2024"
            description: "Lider u industriji"

    - type: "faq"
      id: "faq-hr"
      variant: "accordion"
      content:
        title: "Česta Pitanja"
        questions:          # MUST have same number of questions
          - question: "Pitanje 1?"
            answer: "Odgovor 1"
          - question: "Pitanje 2?"
            answer: "Odgovor 2"
          - question: "Pitanje 3?"
            answer: "Odgovor 3"

    - type: "call_to_action_banner"
      id: "cta-hr"
      variant: "highlight"
      content:
        title: "Spremni Početi?"
        button:
          type: "primary"
          text: "Kontaktirajte Nas"
          url: "/hr/kontakt/"
```

#### C. Validate the Page

Run all validation functions:

```
# 1. Structure validation
validate_page_structure(
  page_path="config/my-website/pages/about.yaml",
  languages=["en", "hr"]
)

# 2. Translation sync validation
validate_translation_sync(
  page_path="config/my-website/pages/about.yaml",
  languages=["en", "hr"]
)

# 3. Content parity validation
validate_content_parity(
  page_path="config/my-website/pages/about.yaml",
  languages=["en", "hr"]
)

# 4. Slug validation
validate_slugs(
  page_path="config/my-website/pages/about.yaml",
  languages=["en", "hr"]
)
```

#### D. Handle Validation Errors

If any validation fails:

| Error Type | Action |
|------------|--------|
| Section count mismatch | Add missing sections to target language |
| Section type mismatch | Fix section types to match |
| Content parity error | Add missing list items |
| Missing slug | Add translated slug |
| Missing field | Add required field |

**Example Fix for Content Parity**:

```
Error: FAQ section has 5 questions in English but only 3 in Croatian

Action: Add 2 missing questions to Croatian:
  - question: "Pitanje 4?"
    answer: "Odgovor 4"
  - question: "Pitanje 5?"
    answer: "Odgovor 5"
```

#### E. Re-validate Until Pass

After fixes, re-run all validations. Do not proceed until all checks pass.

### Step 2.3: Repeat for All Pages

Follow Steps 2.2 A-E for every page in your project.

---

## Phase 3: Collection Creation (Optional)

### Step 3.1: Create Collection Config

```yaml
# config/<project>/collections/blog/_collection.yaml

collection_type: blog
schema_type: BlogPosting

url_config:
  en:
    prefix: blog
    tags_prefix: tags
    author_prefix: author
    category_slugs:
      news: news
      tutorials: tutorials
  hr:
    prefix: blog
    tags_prefix: oznake
    author_prefix: autor
    category_slugs:
      news: vijesti
      tutorials: tutoriali

# ... rest of config
```

### Step 3.2: Validate Collection Config

```
validate_collection_config(
  collection_path="config/my-website/collections/blog/_collection.yaml",
  languages=["en", "hr"]
)
```

### Step 3.3: Create Collection Items

For each item (blog post, portfolio item, etc.):

```yaml
# config/<project>/collections/blog/my-first-post.yaml

category_id: news
date_published: "2024-01-15"
author_slug: john-smith

en:
  slug: my-first-post
  title: "My First Post"
  excerpt: "Introduction to..."
  content: |
    # Introduction
    Your content here...
  tags:
    - announcement
    - news

hr:
  slug: moj-prvi-post
  title: "Moj Prvi Post"
  excerpt: "Uvod u..."
  content: |
    # Uvod
    Vaš sadržaj ovdje...
  tags:
    - objava
    - vijesti
```

### Step 3.4: Validate Each Item

```
validate_collection_item(
  item_path="config/my-website/collections/blog/my-first-post.yaml",
  languages=["en", "hr"],
  collection_config={ ... }
)
```

---

## Phase 4: Final Validation

### Step 4.1: Full Project Validation

```
validate_full_project(project_path="config/my-website/")
```

### Step 4.2: Review Summary

```yaml
# Expected output for valid project:
valid: true
summary:
  total_checks: 156
  passed: 156
  failed: 0
  warnings: 2
warnings:
  - file: "collections/blog/_collection.yaml"
    message: "Author slug not translated"
```

### Step 4.3: Address Warnings

While warnings don't block generation, review and address if possible:

| Warning | Recommended Action |
|---------|-------------------|
| Untranslated slug | Translate unless intentionally same |
| Missing optional field | Add if relevant |
| Same content all languages | Verify intentional |

---

## Validation Checklist

Use this checklist for every page:

### Structure
- [ ] `page_id` present at root level
- [ ] All configured languages have content blocks
- [ ] Each language has `slug` and `seo` fields
- [ ] `seo.title` is 50-60 characters
- [ ] `seo.meta_description` is 150-160 characters

### Section Sync
- [ ] Same number of sections in all languages
- [ ] Same section types in same order
- [ ] Same variants used
- [ ] All section IDs are unique (with language suffix)

### Content Parity
- [ ] Same number of FAQ questions
- [ ] Same number of testimonials
- [ ] Same number of features/services
- [ ] Same number of timeline items
- [ ] Same number of pricing tiers
- [ ] Same number of social links
- [ ] Same number of buttons

### URLs
- [ ] All slugs present and translated
- [ ] All internal URLs end with `/`
- [ ] Breadcrumb URLs are correct for language

### IDs
- [ ] All IDs are kebab-case
- [ ] All IDs are unique within the file
- [ ] IDs include language suffix

---

## Quick Reference: Common Mistakes

### Mistake 1: Different Section Counts

```yaml
# WRONG
en:
  sections:
    - type: "hero"
    - type: "features"
    - type: "faq"        # 3 sections
hr:
  sections:
    - type: "hero"
    - type: "features"   # Only 2 sections!
```

**Fix**: Add missing sections to Croatian.

### Mistake 2: Different Section Types

```yaml
# WRONG
en:
  sections:
    - type: "stats_counter"
hr:
  sections:
    - type: "feature_grid"  # Different type!
```

**Fix**: Use same section type.

### Mistake 3: Different List Counts

```yaml
# WRONG
en:
  content:
    questions:
      - question: "Q1?"
      - question: "Q2?"
      - question: "Q3?"  # 3 questions
hr:
  content:
    questions:
      - question: "P1?"
      - question: "P2?"  # Only 2 questions!
```

**Fix**: Add missing questions to Croatian.

### Mistake 4: Missing Slug Translation

```yaml
# WRONG (same slug both languages)
en:
  slug: "about"
hr:
  slug: "about"  # Should be translated!
```

**Fix**: Translate slug to "o-nama".

### Mistake 5: URLs Without Trailing Slash

```yaml
# WRONG
url: "/contact"

# CORRECT
url: "/contact/"
```

---

## Automated Repair Workflow

When validation fails, use repair functions:

```
# 1. Get validation result
result = validate_full_project(project_path="config/my-website/")

# 2. For each error, apply appropriate repair
for error in result.errors:
    if error.code == "SECTION_COUNT_MISMATCH":
        repair_section_mismatch(
            page_path=error.file,
            reference_language="en",
            target_language=error.target_language
        )

    elif error.code == "CONTENT_PARITY":
        repair_content_parity(
            page_path=error.file,
            reference_language="en",
            target_language=error.target_language,
            section_position=error.section_position,
            field=error.field
        )

    elif error.code == "UNTRANSLATED_SLUG":
        suggestion = repair_slugs(
            page_path=error.file,
            language=error.language,
            current_slug=error.current_slug,
            page_title=error.page_title
        )
        # Apply suggestion

# 3. Re-validate
result = validate_full_project(project_path="config/my-website/")

# 4. Repeat until valid
```

---

## Summary

1. **Create site_config.yaml** → Validate
2. **For each page**:
   - Create with ALL languages
   - Same sections, same order, same variants
   - Same content counts
   - Translated slugs
   - Validate → Fix → Re-validate
3. **For collections**:
   - Create _collection.yaml → Validate
   - Create each item with ALL languages → Validate
4. **Final validation** of entire project
5. **Address warnings** if needed

Following this workflow ensures your configurations will pass the Python validation system (`just validate`) without errors.

---

*Last updated: 2026-01-14*
