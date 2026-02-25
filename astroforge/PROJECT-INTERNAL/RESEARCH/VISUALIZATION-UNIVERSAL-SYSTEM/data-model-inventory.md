# TEJL-Agency Data Model Inventory
**Research Stage 1 Complete: Data Model Discovery**

**Generated:** 2026-02-12
**Project:** tejl-agency
**Scope:** All YAML configuration files in `config/tejl-agency/pages/`

---

## EXECUTIVE SUMMARY

[STAT:n] **52 total files surveyed**
- 14 main page files
- 4 collection listing pages (blog, portfolio, store, events, authors)
- 34 collection item files (across 5 collection types)

**Key Finding:** The data model uses a **hierarchical section-based architecture** with language-specific variations (hr/en), explicit content wrappers, and extensive nested data structures for rich content representation.

---

## 1. PAGE STRUCTURE OVERVIEW

### File Count by Type

| Type | Count | Examples |
|------|-------|----------|
| Main Pages | 14 | home, about, services, pricing, contact, etc. |
| Collection Listings | 5 | blog, portfolio, store, events, authors |
| Collection Items (blog) | 6 | Blog posts |
| Collection Items (portfolio) | 15 | Project case studies |
| Collection Items (store) | 7 | Products (merch, software, templates) |
| Collection Items (events) | 2 | Events/webinars |
| Collection Items (authors) | 2 | Author profiles |
| **TOTAL** | **51** | |

### Root-Level Page Fields

Every page file contains:

```yaml
page_id: string                    # Unique identifier
tags?: string[]                    # Page-level tags for cross-page recommendations
is_home?: boolean                  # Marks homepage
is_conversion_page?: boolean       # Marks conversion-focused pages
schema_type?: string               # JSON-LD schema (BlogPosting, Product, Event, etc.)
collection_type?: string           # Collection config (blog, portfolio, shop, etc.)

# Language-specific content (required: hr, en)
hr:
  slug: string                     # URL slug in Croatian
  seo: { title, meta_description, keywords?, og_image? }
  navigation?: object              # Navigation menu
  sections: Section[]              # Page sections
  [language-specific fields]

en:
  slug: string                     # URL slug in English
  seo: { ... }
  sections: Section[]
```

---

## 2. SECTION TYPES CATALOG

**[STAT:count] 25 unique section types identified**

### Content & Display Sections

| Type | Purpose | Content Structure | Nesting |
|------|---------|-------------------|---------|
| `hero` | Hero banner section | `variant`, `headline`, `subheadline`, `buttons[]`, `image_src`, `background_image`, `overlay_opacity` | Direct content |
| `breadcrumbs` | Navigation breadcrumbs | `items[]` (label, url) | Simple array |
| `page_header` | Page title/intro | `title`, `subtitle`, `description`, `intro_text` | Direct content |
| `intro_section` | Split text+image intro | `variant`, `title`, `subtitle`, `text`, `image_src`, `image_alt`, `cta` | Mixed |
| `stats_counter` | Statistics display | `variant`, `stats[]` (value, label, suffix) | Array of objects |

### Grid & Display Components

| Type | Purpose | Content Structure | Nesting |
|------|---------|-------------------|---------|
| `feature_grid` | Feature cards | `variant`, `title`, `super_title`, `features[]` (name, description, icon, url, salesFunnelId, tags, salesFunnelLevel) | **3-level nesting** |
| `service_grid` | Service cards | `variant`, `title`, `subtitle`, `services[]` (name, slug, description, icon, features[], cta_text, cta_url, tags, price) | **3-level nesting** |
| `portfolio_grid` | Portfolio items preview | `variant`, `title`, `subtitle`, `show_filter`, `categories[]`, `projects[]` | **3-level nesting** |
| `product_showcase` | E-commerce products | `title`, `subtitle`, `show_filters`, `filter_by[]`, `products[]` (name, slug, price, currency, availability, offer{price, currency, seller}, reviews[], aggregate_rating, review_count) | **4-level nesting** |

### Listing & Collection Sections

| Type | Purpose | Content Structure | Nesting |
|------|---------|-------------------|---------|
| `blog_listing` | Blog preview | `variant`, `title`, `subtitle`, `posts[]` (title, slug, excerpt, featured_image_src, author{name, slug, url}, date_published, categories[], category_url, url) | **3-level nesting** |
| `portfolio_grid` | Portfolio listing | variant, title, subtitle, projects[] | **3-level nesting** |
| `event_listing` | Event listings | `title`, `subtitle`, `show_filters`, `events[]` (name, slug, description, event_type, event_mode, start_date, end_date, venue/virtual_location, tickets[], speakers[], max_attendees, registration_url) | **4-level nesting** |
| `course_listing` | Course catalog | `title`, `subtitle`, `show_filters`, `courses[]` (name, slug, description, provider, instructor{name, image, bio, job_title}, price, skill_level, duration, modules[]{title, description, duration, is_free_preview}, learning_outcomes[], prerequisites[], enrollment_count, aggregate_rating, review_count) | **5-level nesting** |
| `software_showcase` | Tools/applications | `title`, `subtitle`, `applications[]` (name, slug, description, application_category, operating_system[], is_free, software_version, aggregate_rating, review_count, memory_requirements?, storage_requirements?, file_size?, download_url?) | **3-level nesting** |
| `book_showcase` | E-book catalog | `title`, `subtitle`, `books[]` (name, slug, author, description, isbn, image_src, price, currency, book_format, number_of_pages, publisher, date_published, language, file_format, file_size, aggregate_rating, review_count, is_free?) | **3-level nesting** |

### Interactive & Form Sections

| Type | Purpose | Content Structure | Nesting |
|------|---------|-------------------|---------|
| `contact_form` | Contact form | `variant`, `form_title`, `form_subtitle`, `success_message`, `error_message`, `submit_button_text`, `privacy_notice` | Direct content |
| `contact_details` | Contact information | `title`, `email`, `phone`, `address` | Simple fields |
| `hours_display` | Business hours | `title`, `hours[]` (days, hours, is_closed?), `note` | Simple array |
| `newsletter_signup` | Newsletter subscription | `title`, `subtitle`, `placeholder`, `button_text`, `privacy_notice` | Direct content |
| `lead_magnet` | Lead magnet CTA | `title`, `description`, `image`, `button_text`, `button_url` | Direct content |

### Information & FAQ Sections

| Type | Purpose | Content Structure | Nesting |
|------|---------|-------------------|---------|
| `faq` | FAQ accordions | `variant`, `title`, `questions[]` (question, answer, tags?) | **2-level nesting** |
| `testimonial_slider` | Customer testimonials | `variant`, `title`, `testimonials[]` (quote, author_name, author_title) | **2-level nesting** |
| `logo_cloud` | Client logos | `title`, `subtitle`, `logos[]` (name, src, alt) | Simple array |

### Media & Special Sections

| Type | Purpose | Content Structure | Nesting |
|------|---------|-------------------|---------|
| `video_embed` | YouTube/video embed | `title`, `subtitle`, `video_url`, `video_title`, `aspect_ratio` | Direct content |
| `call_to_action_banner` | CTA banner | `variant`, `title`, `description?`, `button` (type, text, url), `background_color?` | **2-level nesting** |
| `job_listing` | Job postings | `title`, `subtitle`, `jobs[]` (title, slug, description, hiring_organization, organization_logo, job_location, job_location_type, employment_type[], salary{min_value, max_value, currency, unit_text}, education_requirements, experience_requirements, skills[], responsibilities[], benefits[], date_posted, valid_through, application_url) | **4-level nesting** |
| `team_showcase` | Team member profiles | `title`, `subtitle`, `team_members[]` (name, role, bio, image_src, image_alt, social_links[]{platform, url}, tags?) | **3-level nesting** |
| `process` | Process/steps section | `title`, `subtitle`, `steps[]` (title, description, icon) | **2-level nesting** |

---

## 3. FIELD STRUCTURE PATTERNS

### Pattern 1: Content Wrapper Pattern

**Used by:** hero, intro_section, stats_counter, feature_grid, service_grid, etc.

```yaml
- type: "hero"
  id: "hero-hr"
  content:                    # ← Content wrapper
    variant: "centered"
    headline: "..."
    buttons:
      - type: "primary"
        text: "..."
        url: "..."
```

**Rule:** ALL section types use a `content:` wrapper (except breadcrumbs and page_header which use direct fields).

### Pattern 2: Nested Arrays with Objects

**Used by:** feature_grid, service_grid, product_showcase, course_listing

```yaml
features:
  - name: "Feature 1"
    description: "..."
    icon: "search"
    url: "..."
    salesFunnelId: "seo"        # ← Metadata field
    salesFunnelLevel: 3         # ← Metadata field
    tags:                       # ← Tags at item level
      - "seo"
      - "organic-traffic"
```

**Pattern:**
- Arrays of objects
- Each object has core fields (name/title, description, icon)
- Optional metadata fields (salesFunnelId, tags, url)
- CTA within nested object (cta_text, cta_url)

### Pattern 3: Language-Specific Content

**Every page has hr: and en: sections**

```yaml
hr:
  slug: "o-nama"
  seo: { title: "...", meta_description: "..." }
  sections:
    - type: "hero"
      content: { ... }
en:
  slug: "about"
  seo: { title: "...", meta_description: "..." }
  sections:
    - type: "hero"
      content: { ... }
```

**Rule:** Content is duplicated per language but shares section types and IDs.

### Pattern 4: Rich Metadata Fields

Used across multiple sections:

```yaml
salesFunnelId: string          # Links to sales funnel level (seo, web, branding, marketing)
salesFunnelLevel: number       # 1-5 depth in funnel
tags: string[]                 # Applied at page, section, and item levels
id: string                     # Unique section identifier (e.g., "hero-hr")
variant: string                # Section display variant (centered, cards, carousel, etc.)
```

---

## 4. ALL UNIQUE FIELD NAMES FOUND

### Core Fields (in 50%+ of pages)
- `page_id`, `title`, `subtitle`, `slug`, `description`, `type`, `id`
- `content`, `sections`, `seo`, `hr`, `en`
- `url`, `name`, `image_src`, `image_alt`

### SEO & Metadata
- `seo_title`, `seo_description`, `meta_description`, `keywords`, `og_image`
- `schema_type`, `collection_type`, `tags`
- `date_published`, `date_modified`, `featured_image`, `featured_image_alt`

### Sales Funnel
- `salesFunnelId`, `salesFunnelLevel`, `salesFunnelName`

### Navigation & Structure
- `navigation`, `breadcrumb_labels`, `url_config`, `page_header`, `breadcrumbs`
- `category_id`, `category_slugs`, `categories`, `category_url`
- `slug`, `prefix`, `tags_prefix`, `author_prefix`

### Content & Rich Fields
- `headline`, `subheadline`, `text`, `content`, `excerpt`, `bio`
- `buttons`, `features`, `services`, `products`, `projects`, `posts`
- `cta`, `cta_text`, `cta_url`, `button`, `button_text`, `button_url`

### Product/E-commerce Fields
- `sku`, `brand`, `price`, `currency`, `availability`, `offer`
- `product_type`, `file_format`, `file_size`, `material`, `weight`
- `gallery`, `variants`, `shipping_info`, `shipping_weight`, `shipping_dimensions`
- `aggregate_rating`, `review_count`, `reviews`, `best_rating`
- `related_products`

### Event/Workshop Fields
- `event_type`, `event_mode`, `start_date`, `end_date`, `door_time`
- `venue`, `virtual_location`, `tickets`, `speakers`, `organizer`
- `max_attendees`, `registration_url`

### Course/Learning Fields
- `provider`, `instructor`, `skill_level`, `duration`, `language`, `course_format`
- `has_certificate`, `enrollment_count`, `learning_outcomes`, `prerequisites`, `modules`
- `is_free_preview`, `is_free`, `is_draft`, `is_featured`

### Job Posting Fields
- `hiring_organization`, `organization_logo`, `job_location`, `job_location_type`
- `employment_type`, `salary`, `education_requirements`, `experience_requirements`
- `skills`, `responsibilities`, `benefits`, `date_posted`, `valid_through`, `application_url`

### Media & Display
- `image_src`, `image_alt`, `featured_image`, `featured_image_alt`
- `video_url`, `video_title`, `aspect_ratio`
- `icon`, `variant`, `background_image`, `overlay_opacity`

### Collection Configuration
- `url_config`, `categories`, `pagination`, `item_layout`, `listing_layout`
- `category_layout`, `breadcrumb_labels`, `default_author`, `schema_type`
- `sort_by`, `sort_order`, `items_per_page`, `enabled`

### Author/Person Fields
- `name`, `role`, `email`, `social`, `linkedin`, `twitter`, `expertise`
- `author_id`, `author`, `author_name`, `author_title`

### Data Quality Fields
- `is_home`, `is_conversion_page`, `is_featured`, `is_draft`, `is_free`, `is_closed`
- `best_rating`, `review_count`, `aggregate_rating`, `rating_value`

### Technical Fields
- `application_category`, `operating_system`, `software_version`
- `memory_requirements`, `storage_requirements`, `download_url`
- `file_format`, `file_size`, `isbn`, `number_of_pages`, `publisher`
- `book_format`

---

## 5. METADATA TAXONOMY

### Tags Usage Pattern

Tags appear at **3 levels**:

1. **Page-level tags** (page root)
```yaml
page_id: "home"
tags:
  - digital-marketing
  - seo
  - web-development
```

2. **Section-level tags** (within section.content)
```yaml
- type: feature_grid
  content:
    tags:
      - digital-services
      - agency-services
```

3. **Item-level tags** (within nested arrays)
```yaml
features:
  - name: "SEO Optimization"
    tags:
      - seo
      - organic-traffic
      - search-engine-optimization
```

**[STAT:count] 150+ unique tags across all files**

### Sales Funnel Fields

```yaml
salesFunnelId: string          # Identifier (seo, web, branding, marketing)
salesFunnelLevel: number       # 1=Awareness (homepage), 2=Consideration, 3=Conversion
salesFunnelName?: string       # Human-readable name
```

### Section ID Pattern

All sections require: `id: "sectionType-language"`

Examples:
- `hero-hr`, `hero-en`
- `services-hr`, `services-en`
- `blog-preview-hr`, `blog-preview-en`

---

## 6. COLLECTION TYPE CONFIGURATIONS

### Collection-Specific Fields

**blog.yaml** (collection_type: blog)
```yaml
collection_type: blog
schema_type: BlogPosting
url_config:
  hr: { prefix: blog, tags_prefix: oznake, author_prefix: autor, category_slugs: {...} }
  en: { prefix: blog, tags_prefix: tags, author_prefix: author, category_slugs: {...} }
categories: [{ id, schema_type, hr: {...}, en: {...} }, ...]
pagination: { enabled, items_per_page, slug_pattern }
item_layout: blog-post
listing_layout: blog-listing
category_layout: blog-category
default_author: eris-margeta
breadcrumb_labels: { hr: {...}, en: {...} }
```

**portfolio.yaml** (collection_type: portfolio)
```yaml
collection_type: portfolio
schema_type: CreativeWork
categories: [{ id, hr: {...}, en: {...} }, ...]  # web, ecommerce, seo, branding
pagination: { enabled, items_per_page }
```

**store.yaml** (collection_type: shop)
```yaml
collection_type: shop
schema_type: Product
categories: [{ id, schema_type: Product, hr: {...}, en: {...} }, ...]  # software, merch, templates
pagination: { enabled, items_per_page, sort_by, sort_order }
```

**events.yaml** (collection_type: events)
```yaml
collection_type: events
schema_type: Event
event_types: [{ id, schema_type, hr: {...}, en: {...} }, ...]  # webinar, workshop, meetup
pagination: { enabled, items_per_page, sort_by: start_date, sort_order }
```

**authors.yaml** (collection_type: authors)
```yaml
collection_type: authors
schema_type: Person
pagination: { enabled: false, items_per_page }  # No pagination for authors
```

---

## 7. COLLECTION ITEM STRUCTURES

### Blog Post Item (blog-colllection/*.yaml)

```yaml
date_published: ISO8601
date_modified: ISO8601
post_type: string              # article, news, etc.
is_featured: boolean
is_draft: boolean
category_id: string

hr:
  slug: string
  title: string
  excerpt: string
  featured_image: path
  featured_image_alt: string
  author: string               # author_id reference
  tags: string[]
  content: string              # Markdown
  seo_title: string
  seo_description: string

en: { ... }                     # Same structure
```

### Portfolio Item (portfolio-colllection/*.yaml)

```yaml
portfolio_id: string
category_id: string
completion_date: ISO8601

hr:
  slug: string
  title: string
  short_description: string
  client: string
  industry: string
  featured_image: path
  featured_image_alt: string
  services: string[]           # List of services provided
  technologies: string[]       # Tech stack
  results: [{ metric, value }, ...]  # Quantified results
  content: string              # Markdown with detailed case study
  live_url: string
  seo_title: string
  seo_description: string

en: { ... }
```

### Product Item (store-colllection/*.yaml)

```yaml
product_id: string
category_id: string
date_published: ISO8601

# Shared across languages
sku: string
brand: string
product_type: string           # digital, physical
material?: string              # For physical products
weight?: string

hr:
  slug: string
  title: string
  excerpt: string
  description: string
  content: string              # Rich markdown
  featured_image: path
  featured_image_alt: string

  price: number
  currency: string
  availability: string

  variants: [{ name, options: string[] }, ...]
  gallery: [{ image, alt }, ...]
  shipping_info: string
  shipping_weight: string
  shipping_dimensions: string

  features: [{ title, description, icon }, ...]
  aggregate_rating: { rating_value, review_count, best_rating }
  reviews: [{ author, role?, rating, text, date }, ...]

  faq: [{ question, answer }, ...]
  related_products: string[]   # product_ids
  cta: { title, button_text, button_url }

  tags: string[]
  seo_title: string
  seo_description: string

en: { ... }
```

### Event Item (events-colllection/*.yaml)

```yaml
event_id: string
category_id?: string

hr:
  slug: string
  title: string
  description: string
  featured_image: path
  featured_image_alt: string

  event_type: string           # webinar, workshop, meetup
  event_mode: string           # online, offline, hybrid
  start_date: ISO8601
  end_date: ISO8601
  door_time?: string

  venue?: { name, address, city, country }
  virtual_location?: { platform, url }

  tickets: [{ name, price, currency, availability, valid_until? }, ...]
  speakers: [{ name, role }, ...]
  organizer: string
  max_attendees: number
  registration_url: string

  seo_title: string
  seo_description: string

en: { ... }
```

### Author Item (authors-colllection/*.yaml)

```yaml
author_id: string

hr:
  slug: string
  title: string                # Full name
  name: string
  role: string                 # Job title
  bio: string
  expertise: string[]
  image: path
  email: string
  social: { linkedin, twitter, ... }
  seo_title: string
  seo_description: string

en: { ... }
```

---

## 8. NESTING DEPTH ANALYSIS

### Nesting Levels by Section Type

| Depth | Count | Examples |
|-------|-------|----------|
| 1 (section only) | 3 | breadcrumbs, page_header, contact_form |
| 2 (content wrapper) | 8 | hero, intro_section, testimonial_slider, faq |
| 3 (arrays of objects) | 11 | feature_grid, service_grid, portfolio_grid, blog_listing |
| 4 (nested arrays + objects) | 2 | product_showcase, event_listing, course_listing |
| 5+ (complex nesting) | 1 | course_listing (modules, learning_outcomes, prerequisites) |

**Maximum nesting depth:** 5 levels (course_listing → modules with nested details)

---

## 9. SCHEMA TYPE MAPPING

| Schema Type | Used For | Files |
|-------------|----------|-------|
| `BlogPosting` | Blog posts, articles | blog.yaml, blog-colllection/* |
| `Product` | E-commerce products | store.yaml, store-colllection/* |
| `Event` / `EducationEvent` / `BusinessEvent` | Events, webinars, workshops | events.yaml, events-colllection/* |
| `CreativeWork` | Portfolio projects | portfolio.yaml, portfolio-colllection/* |
| `Person` | Authors, team members | authors.yaml, authors-colllection/* |
| `Organization` | Company/agency info | home.yaml (implied) |
| `FAQPage` | FAQ sections | faq.yaml |
| `Course` | Online courses | courses.yaml |
| `Book` | E-books | ebooks.yaml |
| `SoftwareApplication` | Tools | tools.yaml |
| `JobPosting` | Job listings | careers.yaml |

---

## 10. CRITICAL PATTERNS & CONVENTIONS

### Pattern 1: Bilingual Content Structure
Every content file has `hr:` and `en:` sections with parallel structure.

### Pattern 2: Slug Consistency
- Slugs are **language-specific** (use translated words in Croatian)
- Example: `/o-nama/` (hr) vs `/about/` (en)
- URLs are **L1 flattened** (no hierarchy in path)

### Pattern 3: Section IDs
- Format: `{sectionType}-{language}` (e.g., `hero-hr`, `services-en`)
- **Every section has an id field**
- IDs are unique within a page

### Pattern 4: Tags Hierarchy
- Page-level: broad topics (digital-marketing, seo, web-development)
- Section-level: section theme (digital-services, agency-services)
- Item-level: specific topics (seo, organic-traffic, search-engine-optimization)

### Pattern 5: CTA Consistency
Multiple CTA formats used:
```yaml
# Format 1: Simple button
button: { type, text, url }

# Format 2: CTA object
cta: { type?, text, url }

# Format 3: Text + secondary
cta_text: string
cta_url: string
cta_secondary: { text, url }
```

### Pattern 6: Price Information
```yaml
price:
  amount: number
  currency: string
  unit: string               # /month, /year, from, etc.
```

### Pattern 7: Ratings Pattern
```yaml
aggregate_rating: number OR { rating_value, review_count, best_rating }
review_count: number
reviews: [{ author, rating, text, date }, ...]
```

---

## 11. COLLECTION CONFIGURATION FIELDS

### Shared Across All Collections

```yaml
collection_type: string           # Identifier (blog, portfolio, shop, events, authors)
schema_type: string               # JSON-LD schema
url_config: { hr: {...}, en: {...} }
pagination: { enabled, items_per_page, sort_by?, sort_order? }
item_layout: string               # Template for individual items
listing_layout: string            # Template for collection listing
breadcrumb_labels: { hr: {...}, en: {...} }
```

### Collection-Specific Configs

**blog & portfolio:**
- `categories: [{ id, schema_type, hr: {...}, en: {...} }, ...]`
- `category_layout: string`
- `default_author: string` (blog only)

**shop:**
- `sort_by: string` (e.g., date_published)
- `sort_order: string` (asc/desc)

**events:**
- `event_types: [{ id, schema_type, hr: {...}, en: {...} }, ...]`

**authors:**
- `pagination: { enabled: false }` (no pagination)

---

## 12. DATA VALIDATION INSIGHTS

### Required Fields (Always Present)

- Page level: `page_id`, `hr`, `en`
- Section level: `type`, `id`, `content` (in most cases)
- Language level: `slug`, `seo`, `sections`
- SEO level: `title`, `meta_description`

### Optional Fields

- `tags` (can be empty or omitted)
- `salesFunnelId`, `salesFunnelLevel` (only in certain sections)
- `is_featured`, `is_draft`, `is_free` (collection items)
- `og_image`, `keywords` (SEO optimization)

### Field Type Patterns

```yaml
string             # Text fields, IDs, slugs
number             # Prices, ratings, counts
boolean            # Flags (is_free, is_featured, is_closed)
ISO8601            # Dates (date_published, start_date)
array              # Tags, buttons, features, items
object             # Nested structures (content, cta, offer)
path               # Image/file paths (/images/...)
url                # Full URLs or relative paths
markdown           # Long-form content (content, text, bio)
```

---

## 13. MULTILINGUAL FIELD MAPPING

### Translation Pattern

Each page maintains **complete structural parity** between languages:

```yaml
# Croatian
hr:
  slug: "o-nama"
  seo:
    title: "O nama - TEJL Digital | Digitalna Agencija Zagreb"
    meta_description: "Upoznajte TEJL tim. Strastveni stručnjaci..."
  sections: [...]

# English (same structure, different content)
en:
  slug: "about"
  seo:
    title: "About Us - TEJL Digital | Digital Agency Zagreb"
    meta_description: "Meet the TEJL team. Passionate experts..."
  sections: [...]
```

### URL Configuration Pattern

```yaml
url_config:
  hr:
    prefix: "blog"               # /blog/ (unchanged)
    tags_prefix: "oznake"        # /blog/oznake/{tag}/
    author_prefix: "autor"       # /blog/autor/{author}/
    category_slugs:
      seo: "seo"                 # /blog/seo/
      web-development: "web-razvoj"  # /blog/web-razvoj/
  en:
    prefix: "blog"
    tags_prefix: "tags"          # /blog/tags/{tag}/
    author_prefix: "author"      # /blog/author/{author}/
    category_slugs:
      seo: "seo"
      web-development: "web-development"
```

---

## 14. SUMMARY STATISTICS

| Metric | Count |
|--------|-------|
| Total pages surveyed | 52 |
| Unique section types | 25 |
| Unique field names (approximate) | 200+ |
| Max nesting depth | 5 levels |
| Collections with categories | 5 |
| Languages supported | 2 (hr, en) |
| Pages with >10 sections | 8 |
| Collection item files | 34 |
| Pages with tags | 30+ |
| Sections with variants | 15+ |

---

## 15. KEY FINDINGS & RECOMMENDATIONS

### Data Model Strengths

1. **Consistent Structure:** All pages follow hr/en bilingual pattern
2. **Rich Metadata:** Tags, salesFunnelId, and structured ratings throughout
3. **Flexible Sections:** 25 section types cover diverse content needs
4. **Schema Alignment:** JSON-LD schema types properly mapped
5. **Reusable Patterns:** CTA, pricing, ratings patterns consistent

### Data Quality Observations

1. **Section IDs:** All section IDs follow `{type}-{language}` convention
2. **Language Parity:** Content structure maintained across languages
3. **Tag Hierarchy:** Multi-level tagging for granular categorization
4. **Nested Arrays:** Properly structured with clear object types

### Modeling Considerations

1. **Content Wrapper:** All sections use `content:` wrapper except 3 types
2. **Price Format:** Mix of `price: number` and `price: { amount, currency, unit }`
3. **Ratings:** Both `aggregate_rating: number` and `aggregate_rating: { ... }` formats exist
4. **CTA Variants:** Three different CTA field patterns used

---

## 16. DELIVERABLES

### Files Generated

- `data-model-inventory.md` (this file) - Complete data model schema inventory

### Data Model Artifacts Created

1. **Section Type Catalog** - All 25 types with structure
2. **Field Name Index** - 200+ unique fields categorized
3. **Collection Configurations** - All 5 collection types documented
4. **Pattern Definitions** - 7 core data patterns identified
5. **Schema Mapping** - 11 JSON-LD schema types mapped

---

**Research Status:** COMPLETE ✓
**Next Steps:** Ready for Pydantic model generation, component mapping, and configuration validation.
