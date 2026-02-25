# ASTROFORGE AI Config Creation Guide

> **Your Mission**: Create any type of website by writing YAML configuration files. No code required.

This guide is specifically for **AI agents creating website configurations**. For developing the ASTROFORGE framework itself, see the [Developer Guide](../developer-guide/README.md).

## Quick Start

1. Create a project folder in `config/<project-name>/`
2. Create `site_config.yaml` with site identity
3. Create page files in `config/<project-name>/pages/`
4. Run `just web` to generate the site

---

## Table of Contents

1. [Framework Overview](#framework-overview)
2. [Project Structure](#project-structure)
3. [Site Configuration](#site-configuration)
4. [Page Configuration](#page-configuration)
5. [Component Reference](#component-reference)
6. [Multilingual Support](#multilingual-support)
7. [SEO & Structured Data](#seo--structured-data)
8. [Collections & Blog](#collections--blog)
9. [**Validation System**](#validation-system) ← **CRITICAL**
10. [Common Patterns](#common-patterns)
11. [Troubleshooting](#troubleshooting)

> **⚠️ CRITICAL READING**: Before creating configs, read these documents in order:
> 1. [**SYNTAX-RULES.md**](./SYNTAX-RULES.md) - Avoid common syntax errors
> 2. [**PRECOMPILER-WORKFLOW.md**](./PRECOMPILER-WORKFLOW.md) - Understand how the generator works
> 3. [**UNIVERSAL-COLLECTIONS.md**](./UNIVERSAL-COLLECTIONS.md) - Create any collection type
> 4. [**SALES-FUNNEL-GUIDE.md**](./SALES-FUNNEL-GUIDE.md) - Configure conversion paths

---

## Framework Overview

ASTROFORGE is a **config-driven static site generator** that produces:
- SEO-optimized websites with Schema.org structured data
- Multilingual sites with proper hreflang tags
- Fast, accessible Astro-based static sites

### Architecture

```
YAML Config → Python Validation → Jinja2 Templates → Astro Site → Static HTML
```

### Key Principles

1. **Zero Hardcoded Strings**: All text comes from YAML per language
2. **Structured Data First**: Every component generates Schema.org JSON-LD
3. **Variant-Based Styling**: Same component serves different industries via `variant` attribute
4. **Headless UI**: Components are styling-agnostic; all CSS in `master.css`
5. **Trailing Slash URLs**: All internal links MUST end with a trailing slash
6. **Create What You Need**: You can create ANY page the site requires - there are no predefined pages

### AI Page Creation Principle

**IMPORTANT**: When building a website, you determine what pages are needed based on the requirements. If a page doesn't exist and you need to link to it, **create that page** rather than linking to a non-existent URL.

For example, if you're creating a home page with a "Contact Us" CTA button:
- **DON'T**: Link to `/contact/` without creating the contact page
- **DO**: Create `pages/contact.yaml` with the contact page configuration

**You are responsible for creating the complete site structure.** This includes:
- All pages mentioned in navigation links
- All pages linked from CTAs and buttons
- Listing pages for any collections (required by ADR-004)
- Any supporting pages the business needs

### URL Conventions

**IMPORTANT**: All internal URLs must end with a trailing slash `/`.

```yaml
# ✅ CORRECT - with trailing slash
url: "/about/"
url: "/services/"
url: "/blog/"
url: "/contact/#form"

# ❌ WRONG - no trailing slash
url: "/about"
url: "/services"
url: "/blog"
```

This applies to:
- All CTA button URLs
- Navigation links
- Breadcrumb URLs
- Any internal link in content

**Exception**: Anchor links use the full path with trailing slash before the `#`:
```yaml
url: "/contact/#apply"    # ✅ Correct
url: "/programs/#pricing" # ✅ Correct
```

### Multilingual URL Translation

**CRITICAL**: Every URL segment must be translated per language. This includes:
- Collection prefixes (blog, tags, author)
- Category slugs
- Post slugs

| English URL | Croatian URL |
|-------------|--------------|
| `/en/blog/` | `/hr/blog/` |
| `/en/tags/` | `/hr/oznake/` |
| `/en/author/john-smith/` | `/hr/autor/john-smith/` |
| `/en/blog/training/my-post/` | `/hr/blog/trening/moj-post/` |

See [Collections & Blog](#collections--blog) for implementation details.

---

## Project Structure

```
config/
└── <project-name>/
    ├── site_config.yaml      # Site-wide configuration
    └── pages/
        ├── home.yaml         # Homepage
        ├── about.yaml        # About page
        ├── services.yaml     # Services page
        ├── contact.yaml      # Contact page
        ├── blog.yaml         # Collection page (has collection_type field)
        ├── blog-colllection/ # Collection items (3 L's, not 2)
        │   ├── post-1.yaml
        │   └── post-2.yaml
        └── ...               # Additional pages
```

**Note**: Collections are defined as pages with `collection_type` field. Collection items live in `pages/<name>-colllection/` folders (3 L's, not 2).

### Example Projects

| Project Type | Folder | Key Pages |
|--------------|--------|-----------|
| Digital Agency | `digital-agency/` | home, services, portfolio, blog, contact, pricing |
| Restaurant | `restaurant/` | home, menu, contact, about |
| Yoga Studio | `yoga-studio/` | home, classes, schedule, instructors, contact |
| Fitness Coach | `fitness-coach/` | home, services, about, contact |

---

## Site Configuration

File: `config/<project>/site_config.yaml`

### Required Fields

> **CRITICAL**: All fields marked REQUIRED must be present or generation will fail.

```yaml
# ============================================================
# REQUIRED FIELDS - GENERATION WILL FAIL WITHOUT THESE
# ============================================================

# Basic Identity (REQUIRED)
project_name: my_website          # Internal identifier (snake_case only!)
site_domain: https://example.com  # Full domain with https://
site_name: "My Website"           # Display name
author: "Company Name"            # Site author/owner

# Languages (REQUIRED - at least one)
languages:
  - code: en                      # REQUIRED per language
    name: English                 # REQUIRED per language
    og_locale: en_US              # REQUIRED per language
  - code: hr
    name: Hrvatski
    og_locale: hr_HR

# Navigation (REQUIRED - must have entry for EACH language)
global_nav_links:
  en:
    home: Home
  hr:
    home: Početna

# ============================================================
# CRITICAL: DO NOT FORGET THIS SECTION
# ============================================================
# Generation will fail with "Field required" error without this!
astro_config_defaults:
  base_path: /
  output_mode: static
```

### Site Identity (for Schema.org)

```yaml
site_identity:
  type: "LocalBusiness"           # Schema.org type (see options below)
  name: "Business Name"
  description: "What we do"
  address:
    streetAddress: "123 Main St"
    addressLocality: "City"
    postalCode: "10000"
    addressCountry: "US"
  contact_point:
    telephone: "+1-555-123-4567"
    contactType: "customer service"
    email: "hello@example.com"
  geo:
    latitude: 45.8150
    longitude: 15.9819
  priceRange: "$$"                # Optional: $, $$, $$$, $$$$
```

### Schema.org Business Types

| Type | Use For |
|------|---------|
| `LocalBusiness` | Physical location businesses |
| `Restaurant` | Restaurants, cafes, bars |
| `HealthAndBeautyBusiness` | Spas, salons, yoga studios |
| `ProfessionalService` | Agencies, consultants |
| `SportsActivityLocation` | Gyms, fitness centers |
| `Organization` | Generic organization |

### Navigation (Optional CTA)

```yaml
# Primary CTA button in header (OPTIONAL but recommended)
navbar_ctas:
  primary:
    # CRITICAL: type must be "page_id" or "external" (NOT "url"!)
    type: page_id              # "page_id" = link to page, "external" = external URL
    value: contact             # If type=page_id: use page_id; if type=external: use full URL
    default_text:              # MUST have entry for EACH language in site_config
      en: "Contact Us"
      hr: "Kontakt"

# Example with external link:
# navbar_ctas:
#   primary:
#     type: external
#     value: "https://booking.example.com"
#     default_text:
#       en: "Book Now"
#       hr: "Rezerviraj"

# Navigation links (already covered in Required Fields above)
global_nav_links:
  en:
    home: Home
    services:
      text: Services
      page_id: services        # References page_id from pages/*.yaml
    about:
      text: About
      page_id: about
  hr:
    home: Početna
    services:
      text: Usluge
      page_id: services
```

### Social Profiles

```yaml
social_profiles:
  facebook_url: https://facebook.com/example
  instagram_url: https://instagram.com/example
  linkedin_company_url: https://linkedin.com/company/example
  twitter_url: https://twitter.com/example
  youtube_url: https://youtube.com/@example
```

---

## Page Configuration

File: `config/<project>/pages/<page-name>.yaml`

### Basic Structure

```yaml
page_id: "about"                  # Unique page identifier
is_conversion_page: false         # true for contact, pricing, etc.
tags: ["informational"]           # Optional categorization

# English version
en:
  slug: "about"                   # URL path segment
  seo:
    title: "About Us | Company Name"
    meta_description: "Learn about our story and mission."
  sections:
    - type: "page_header"
      id: "header-en"
      content:
        title: "About Us"
        subtitle: "Our story and values"

    - type: "rich_text_content"
      id: "content-en"
      content:
        text: "Your content here..."

# Croatian version
hr:
  slug: "o-nama"
  seo:
    title: "O Nama | Ime Tvrtke"
    meta_description: "Saznajte više o našoj priči i misiji."
  sections:
    - type: "page_header"
      id: "header-hr"
      content:
        title: "O Nama"
        subtitle: "Naša priča i vrijednosti"
```

### Section Structure

Every section follows this pattern:

```yaml
- type: "component_type"          # Component name (see catalog)
  id: "unique-id"                 # Unique kebab-case ID
  variant: "variant_name"         # Optional: styling variant
  content:
    # Component-specific fields
    title: "Section Title"
    # ... more fields
```

### Homepage Special Case

For homepages, use empty slug:

```yaml
page_id: "home"
en:
  slug: ""                        # Empty = root URL
  seo:
    title: "Company Name | Tagline"
```

---

## Component Reference

**See [COMPONENT-CATALOG.md](./COMPONENT-CATALOG.md) for the complete component reference.**

### Quick Component Overview

| Category | Components |
|----------|------------|
| **Navigation** | header, footer, breadcrumbs |
| **Hero/Intro** | hero, page_header, intro_section |
| **Content** | rich_text_content, feature_grid, stats_counter, timeline, accordion, tabs |
| **Media** | image_gallery, video_embed, logo_cloud |
| **Products/Services** | pricing_table, service_grid, menu_display |
| **Blog** | blog_listing |
| **Portfolio** | portfolio_grid |
| **Scheduling** | class_schedule, hours_display |
| **Social Proof** | testimonial_slider |
| **Contact** | contact_form, contact_details, map_embed |
| **CTA** | call_to_action_banner, newsletter_signup |
| **FAQ** | faq |
| **Social** | social_links |

---

## Multilingual Support

### Language Configuration

In `site_config.yaml`:

```yaml
languages:
  - code: en          # ISO 639-1 code
    name: English     # Display name
    og_locale: en_US  # Open Graph locale
  - code: hr
    name: Hrvatski
    og_locale: hr_HR
  - code: de
    name: Deutsch
    og_locale: de_DE
```

### Page Translations

Each page file contains all language versions:

```yaml
page_id: "services"

en:
  slug: "services"
  seo:
    title: "Our Services"
  sections:
    - type: "page_header"
      id: "header-en"
      content:
        title: "Services"

hr:
  slug: "usluge"
  seo:
    title: "Naše Usluge"
  sections:
    - type: "page_header"
      id: "header-hr"
      content:
        title: "Usluge"

de:
  slug: "dienstleistungen"
  seo:
    title: "Unsere Dienstleistungen"
  sections:
    - type: "page_header"
      id: "header-de"
      content:
        title: "Dienstleistungen"
```

### URL Structure

| Language | URL Pattern |
|----------|-------------|
| Primary (first in list) | `/services/` |
| Secondary | `/hr/usluge/` |
| Tertiary | `/de/dienstleistungen/` |

---

## SEO & Structured Data

### Page SEO

```yaml
seo:
  title: "Page Title | Site Name"              # 50-60 chars
  meta_description: "Compelling description"    # 150-160 chars
  canonical_url: "https://example.com/page/"   # Optional override
  noindex: false                               # Optional: hide from search
  og_image: "/images/og-image.jpg"             # Optional: social image
```

### Automatic Structured Data

The framework automatically generates Schema.org JSON-LD for:

**Section Components:**
| Component | Schema Type |
|-----------|-------------|
| Site | Organization/LocalBusiness |
| Page | WebPage |
| breadcrumbs | BreadcrumbList |
| pricing_table | ItemList of Offer |
| pricing | ItemList of Offer |
| service_grid | ItemList of Service |
| blog_listing | Blog + BlogPosting |
| menu_display | Menu + MenuItem |
| class_schedule | Schedule + Event |
| portfolio_grid | ItemList of CreativeWork |
| faq | FAQPage |
| testimonial_slider | Review + AggregateRating |
| product_showcase | ItemList of Product |
| course_listing | ItemList of Course |
| event_listing | ItemList of Event |
| job_listing | ItemList of JobPosting |
| book_showcase | ItemList of Book |
| recipe_showcase | ItemList of Recipe |
| software_showcase | ItemList of SoftwareApplication |

**Collection schema_type Values:**

When creating collections, use these `schema_type` values:

| Collection Type | schema_type | Use Case |
|-----------------|-------------|----------|
| Blog/Articles | `BlogPosting` | Blog posts, news articles |
| News | `NewsArticle` | Time-sensitive news |
| Portfolio | `CreativeWork` | Design work, case studies |
| Authors | `Person` | Team members, authors |
| Courses | `Course` | Educational courses |
| Events | `Event` | Conferences, workshops |
| Products | `Product` | E-commerce products |
| Jobs | `JobPosting` | Career opportunities |
| Recipes | `Recipe` | Food and cooking |
| Books | `Book` | Publications |
| Software | `SoftwareApplication` | Apps and software |
| Tags | `ItemList` | Tag collections |

**Site Identity Types:**

For `site_identity.type` in site_config.yaml:

| Type | Use Case |
|------|----------|
| `Organization` | Generic company |
| `LocalBusiness` | Business with physical location |
| `Restaurant` | Food service |
| `EducationalOrganization` | Schools, training |
| `MedicalOrganization` | Healthcare |
| `ProfessionalService` | Consultants, lawyers |
| `SportsActivityLocation` | Gyms, fitness |
| `Store` | Retail business |

---

## Collections & Blog

Collections (like blogs) are defined as pages with collection fields:
- **Translated URL segments** - All URL parts translate per language
- **Categories with hierarchy** - Posts organized and linked to categories
- **Tag support** - Tags are simple metadata fields on items
- **Breadcrumbs** - Auto-generated with BreadcrumbList schema

### Collection Structure

```
config/<project>/pages/
├── blog.yaml              # Collection page (has collection_type field)
└── blog-colllection/      # Collection items (3 L's, not 2)
    ├── post-1.yaml
    ├── post-2.yaml
    └── ...
```

### Collection Page Configuration (in `pages/blog.yaml`)

```yaml
page_id: "blog"

# Collection fields (what makes this a collection page)
collection_type: blog
schema_type: BlogPosting         # Schema.org type for items
item_template: blog-post         # Template for rendering items

# Pagination
pagination:
  items_per_page: 6
  en:
    slug_pattern: "page"        # /blog/page/2/
  hr:
    slug_pattern: "stranica"    # /hr/blog/stranica/2/

# URL Translation (CRITICAL)
url_config:
  en:
    prefix: blog                # Main collection prefix
    tags_prefix: tags           # /tags/
    author_prefix: author       # /author/
    category_slugs:             # Category URL translations
      training: training
      nutrition: nutrition
      news: news
  hr:
    prefix: blog
    tags_prefix: oznake         # /hr/oznake/
    author_prefix: autor        # /hr/autor/
    category_slugs:
      training: trening         # /hr/blog/trening/
      nutrition: prehrana
      news: vijesti

# Breadcrumb Labels (for auto-generated breadcrumbs)
breadcrumb_labels:
  en:
    home: "Home"
    blog: "Blog"
    tags: "Tags"
  hr:
    home: "Početna"
    blog: "Blog"
    tags: "Oznake"

# Category Definitions
categories:
  - id: training                # Used in blog posts as category_id
    schema_type: BlogPosting
    en:
      name: "Training"
      slug: training
      description: "Exercise and workout tips"
    hr:
      name: "Trening"
      slug: trening
      description: "Savjeti za vježbanje"

  - id: nutrition
    schema_type: BlogPosting
    en:
      name: "Nutrition"
      slug: nutrition
    hr:
      name: "Prehrana"
      slug: prehrana

  - id: news
    schema_type: BlogPosting
    en:
      name: "News"
      slug: news
    hr:
      name: "Vijesti"
      slug: vijesti

# Authors
authors:
  - slug: john-smith
    en:
      name: "John Smith"
      bio: "Fitness expert and certified trainer."
    hr:
      name: "John Smith"
      bio: "Fitness stručnjak i certificirani trener."
    image: "/images/authors/john.jpg"
    social:
      instagram: "johnsmith"
      twitter_username: "johnsmith"
```

### Blog Post Configuration

Each blog post file supports per-language slugs:

```yaml
# Required at root level
category_id: training            # References categories defined in collection page (auto-linked)
date_published: "2024-01-15"
date_modified: "2024-01-16"
author_slug: john-smith

# English content
en:
  slug: 5-exercises-for-beginners    # English URL slug
  title: "5 Exercises for Beginners"
  excerpt: "Start your fitness journey..."
  featured_image: "/images/blog/exercises-en.jpg"
  tags:
    - fitness
    - beginners
  content: |
    # Introduction

    Your markdown content here...

# Croatian content
hr:
  slug: 5-vjezbi-za-pocetnike         # Croatian URL slug
  title: "5 vježbi za početnike"
  excerpt: "Započnite svoju fitness avanturu..."
  featured_image: "/images/blog/exercises-hr.jpg"
  tags:
    - fitness
    - pocetnici
  content: |
    # Uvod

    Vaš markdown sadržaj ovdje...
```

> **Automatic Category Linking**: When a post has a `category_id`, the category name is automatically displayed as a clickable link to the category page on blog listings, author pages, and tag archives.

### Generated URL Examples

With the configuration above, the generator creates:

| Page Type | English URL | Croatian URL |
|-----------|-------------|--------------|
| Blog listing | `/en/blog/` | `/hr/blog/` |
| Blog page 2 | `/en/blog/page/2/` | `/hr/blog/stranica/2/` |
| Category page | `/en/blog/training/` | `/hr/blog/trening/` |
| Blog post | `/en/blog/training/5-exercises-for-beginners/` | `/hr/blog/trening/5-vjezbi-za-pocetnike/` |
| Tags index | `/en/tags/` | `/hr/oznake/` |
| Tag archive | `/en/tags/fitness/` | `/hr/oznake/fitness/` |
| Author page | `/en/author/john-smith/` | `/hr/autor/john-smith/` |

### Auto-Generated Breadcrumbs

The generator automatically creates breadcrumbs for all collection pages:

**Blog Post Breadcrumbs:**
```
Home → Blog → Training → Post Title
```

**Category Page Breadcrumbs:**
```
Home → Blog → Category Name
```

**Tag Archive Breadcrumbs:**
```
Home → Tags → Tag Name
```

All breadcrumbs include `BreadcrumbList` Schema.org structured data.

### Structured Data on Collection Pages

| Page Type | Schema.org Types |
|-----------|------------------|
| Blog listing | `CollectionPage`, `ItemList` of `BlogPosting` |
| Blog post | `BlogPosting`, `BreadcrumbList` |
| Category page | `CollectionPage`, `ItemList` of `BlogPosting` |
| Tag archive | `CollectionPage`, `ItemList` of `BlogPosting` |
| Author page | `ProfilePage`, `Person` |
| Tags index | `CollectionPage`, `ItemList` |

---

## Validation System

> **CRITICAL**: AI agents should mentally validate configs during creation, then run actual validation after.

### How Validation Actually Works

ASTROFORGE has a **two-phase validation system**:

| Phase | What It Does | When It Runs |
|-------|--------------|--------------|
| **1. Pydantic Validation** | Validates YAML structure, required fields, data types | During `just web <project>` |
| **2. Output Validation** | Validates generated HTML, structured data, styles | Via `just validate <project>` |

**There is NO pre-generation validation API.** AI agents should:
1. Follow the rules in this guide when writing configs
2. Run `just web <project>` to catch Pydantic errors
3. Run `just validate <project>` for full validation
4. Fix errors and repeat

### Validation Reference Documentation

| Document | Purpose |
|----------|---------|
| [**AI Validation Functions**](./functions/ai-validation-functions.md) | **Primary reference** - Pseudocode checklists for AI agents |
| [**Common Errors**](./COMMON-ERRORS.md) | Error messages and how to fix them |
| [**Schema Reference**](./SCHEMA-REFERENCE.md) | Schema.org types and field mappings |

> **Note**: The validation functions in the docs are **reference pseudocode** for mental checklists, not callable Python functions.

### Key Validation Rules

#### 1. Translation Synchronization

All languages must have **identical structure**:

```yaml
# ✅ CORRECT: Same sections, same order, same variants
en:
  sections:
    - type: "hero"
      variant: "centered"
    - type: "feature_grid"
      variant: "cards"
    - type: "faq"
      variant: "accordion"

hr:
  sections:
    - type: "hero"          # Same type
      variant: "centered"   # Same variant
    - type: "feature_grid"  # Same type
      variant: "cards"      # Same variant
    - type: "faq"           # Same type
      variant: "accordion"  # Same variant
```

```yaml
# ❌ WRONG: Different structure
en:
  sections:
    - type: "hero"
    - type: "feature_grid"
    - type: "faq"

hr:
  sections:
    - type: "hero"
    - type: "stats_counter"  # Different type!
    # Missing faq section!
```

#### 2. Content Parity

List-based content must have the **same count** in all languages:

```yaml
# ✅ CORRECT: Same number of items
en:
  content:
    questions:
      - question: "Q1?"
      - question: "Q2?"
      - question: "Q3?"

hr:
  content:
    questions:
      - question: "P1?"
      - question: "P2?"
      - question: "P3?"  # Same count!
```

```yaml
# ❌ WRONG: Different counts
en:
  content:
    questions:
      - question: "Q1?"
      - question: "Q2?"
      - question: "Q3?"

hr:
  content:
    questions:
      - question: "P1?"
      - question: "P2?"
      # Missing 3rd question!
```

**Fields that require parity**:
- `testimonials` - Testimonial sliders
- `questions` - FAQ sections
- `items` - Timelines, accordions
- `features` - Feature grids
- `stats` - Stats counters
- `services` - Service grids
- `tiers` - Pricing tables
- `links` - Social links
- `hours` - Hours displays
- `buttons` - CTAs

#### 3. Slug Translation

Non-home pages should have translated URL slugs:

```yaml
# ✅ CORRECT: Translated slugs
en:
  slug: "about"
hr:
  slug: "o-nama"

# ⚠️ WARNING: Same slug (acceptable but not ideal)
en:
  slug: "blog"
hr:
  slug: "blog"
```

#### 4. Trailing Slashes

All internal URLs must end with `/`:

```yaml
# ✅ CORRECT
url: "/contact/"
url: "/services/"
url: "/blog/my-post/"

# ❌ WRONG
url: "/contact"
url: "/services"
```

### Validation Workflow Summary

```
For each page:
  1. Create with ALL languages
  2. validate_page_structure() → Fix if errors
  3. validate_translation_sync() → Fix if errors
  4. validate_content_parity() → Fix if errors
  5. validate_slugs() → Fix if warnings
  6. Proceed to next page only when valid

Final:
  validate_full_project() → All checks pass
```

### Running Validation

After creating configs, run the actual validation:

```bash
just validate <project-name>
```

This runs the Python validation system that checks:
- Config structure and required fields
- Translation synchronization
- Content parity across languages
- Slug translations
- Output HTML (if generated)
- Structured data completeness

### Common Validation Errors

| Error | Meaning | Fix |
|-------|---------|-----|
| `SECTION_COUNT_MISMATCH` | Languages have different number of sections | Add missing sections |
| `SECTION_TYPE_MISMATCH` | Section types differ between languages | Use same types |
| `CONTENT_PARITY` | List item counts differ | Add missing items |
| `MISSING_SLUG` | Language block has no slug | Add slug field |
| `UNTRANSLATED_SLUG` | Same slug in all languages | Translate the slug |
| `MISSING_LANGUAGE` | Page doesn't have all languages | Add language block |

See [Validation Functions](./functions/validation-functions.md) for complete error codes and repair functions.

---

## Common Patterns

### Landing Page

```yaml
page_id: "home"
is_conversion_page: true

en:
  slug: ""
  sections:
    - type: "hero"
      id: "hero"
      variant: "centered"
      content:
        headline: "Main Value Proposition"
        subheadline: "Supporting statement"
        buttons:
          - type: "primary"
            text: "Get Started"
            url: "/contact/"

    - type: "logo_cloud"
      id: "clients"
      content:
        title: "Trusted By"
        logos: [...]

    - type: "feature_grid"
      id: "features"
      content:
        title: "Why Choose Us"
        features: [...]

    - type: "testimonial_slider"
      id: "testimonials"
      content:
        testimonials: [...]

    - type: "call_to_action_banner"
      id: "cta"
      content:
        title: "Ready to Start?"
        button:
          text: "Contact Us"
          url: "/contact/"
```

### Services Page

```yaml
page_id: "services"

en:
  slug: "services"
  sections:
    - type: "breadcrumbs"
      id: "breadcrumbs"
      content:
        items:
          - label: "Home"
            url: "/"
          - label: "Services"

    - type: "page_header"
      id: "header"
      content:
        title: "Our Services"
        subtitle: "What we offer"

    - type: "service_grid"
      id: "services"
      variant: "cards"
      content:
        services:
          - name: "Service Name"
            slug: "service-name"
            description: "Description"
            icon: "icon-name"
            cta_text: "Learn More"
            cta_url: "/services/service-name/"
```

### Restaurant Menu

```yaml
page_id: "menu"

hr:
  slug: "jelovnik"
  sections:
    - type: "breadcrumbs"
      id: "breadcrumbs"
      content:
        items:
          - label: "Početna"
            url: "/hr"
          - label: "Jelovnik"

    - type: "page_header"
      id: "header"
      content:
        title: "Naš Jelovnik"

    - type: "menu_display"
      id: "menu"
      variant: "categories"
      content:
        currency: "EUR"
        categories:
          - name: "Predjela"
            items:
              - name: "Bruschetta"
                description: "Description"
                price: 8.50
                dietary: ["vegetarian"]
```

### Contact Page

```yaml
page_id: "contact"
is_conversion_page: true

en:
  slug: "contact"
  sections:
    - type: "breadcrumbs"
      id: "breadcrumbs"
      content:
        items:
          - label: "Home"
            url: "/"
          - label: "Contact"

    - type: "page_header"
      id: "header"
      content:
        title: "Contact Us"

    - type: "contact_form"
      id: "form"
      content:
        form_title: "Send a Message"
        submit_button_text: "Send"
        success_message: "Thank you!"
        error_message: "Please try again."

    - type: "contact_details"
      id: "details"
      content:
        title: "Get in Touch"
        email: "hello@example.com"
        phone: "+1-555-123-4567"
        address: "123 Main St, City"

    - type: "map_embed"
      id: "map"
      content:
        map_description: "Find us here"
```

---

## Troubleshooting

### Common Config Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "page_id required" | Missing page_id field | Add `page_id: "name"` to top of page file |
| "Invalid section type" | Unknown component type | Check COMPONENT-CATALOG.md for valid types |
| "slug required" | Missing slug in language block | Add `slug: "url-path"` under language code |
| "id pattern invalid" | ID not kebab-case | Use lowercase with hyphens: `my-section-id` |

### Translation Sync Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "Section count mismatch" | Languages have different sections | Add missing sections to match |
| "Section type mismatch" | Different section types | Use same types in same order |
| "Content parity error" | Different list item counts | Add missing FAQ questions, testimonials, etc. |
| "Variant mismatch" | Different variants used | Use same variant for all languages |

### Validation Commands

```bash
# Validate a specific project
just validate fitness-coach

# Validate all projects
just validate

# Generate site (includes validation)
just web fitness-coach
```

### Validation Phases

The validation system runs in phases:

1. **Config Validation** - YAML structure, required fields
2. **Translation Sync** - Section structure across languages
3. **Content Parity** - List item counts match
4. **Output Validation** - Generated HTML correctness
5. **Structured Data** - JSON-LD completeness

### Debugging Validation Failures

1. Read the full validation log:
   ```bash
   cat validation_report.log
   ```

2. Fix errors in order (config first, then output issues)

3. Re-run validation after each fix

4. See [Common Errors](./COMMON-ERRORS.md) for error messages and fixes

---

## Next Steps

1. Review [SYNTAX-RULES.md](./SYNTAX-RULES.md) - Critical syntax rules
2. Review [COMPONENT-CATALOG.md](./COMPONENT-CATALOG.md) for all available components
3. Check [SCHEMA-REFERENCE.md](./SCHEMA-REFERENCE.md) for Schema.org field mappings
4. Check [COMMON-ERRORS.md](./COMMON-ERRORS.md) when you encounter errors
5. Start with a simple project and expand

---

## Document Index

### Core Documentation (Read in Order)

| Document | Description |
|----------|-------------|
| [README.md](./README.md) | This file - main AI guide |
| [**SYNTAX-RULES.md**](./SYNTAX-RULES.md) | **Critical syntax rules - READ FIRST** |
| [**PRECOMPILER-WORKFLOW.md**](./PRECOMPILER-WORKFLOW.md) | **How the generator works - READ SECOND** |
| [**UNIVERSAL-COLLECTIONS.md**](./UNIVERSAL-COLLECTIONS.md) | **Creating any collection type - READ THIRD** |
| [**SALES-FUNNEL-GUIDE.md**](./SALES-FUNNEL-GUIDE.md) | **Configure conversion paths - READ FOURTH** |

### Reference Documentation

| Document | Description |
|----------|-------------|
| [COMPONENT-CATALOG.md](./COMPONENT-CATALOG.md) | All available section components |
| [SCHEMA-REFERENCE.md](./SCHEMA-REFERENCE.md) | Schema.org types and field mappings |
| [**EXTENDED-SCHEMAS.md**](./EXTENDED-SCHEMAS.md) | **NEW** - 12 new specialized schema domains |
| [**ENTERPRISE-COMPONENTS.md**](./ENTERPRISE-COMPONENTS.md) | **NEW** - Enterprise navigation & content components |
| [COMMON-ERRORS.md](./COMMON-ERRORS.md) | Error messages and how to fix them |

### Validation Reference (Pseudocode)

| Document | Description |
|----------|-------------|
| [functions/ai-validation-functions.md](./functions/ai-validation-functions.md) | **Primary** - AI validation pseudocode checklists |
| [functions/validation-functions.md](./functions/validation-functions.md) | Detailed validation function specs |
| [functions/validation-workflow.md](./functions/validation-workflow.md) | Step-by-step validation workflow |

> **Note**: The functions/ docs are reference pseudocode, not callable Python functions. See [How Validation Works](#how-validation-actually-works).

## AI Validation Commands

```bash
# Quick syntax check (run FIRST)
just ai-check <project-name>

# Full validation (after generation)
just validate <project-name>

# Generate site
just web <project-name>
```

---

*Last updated: 2026-01-18*
