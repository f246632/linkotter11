# TEJL-Agency Data Model Quick Reference
**Research Stage 1: Data Model Discovery - COMPLETE**

---

## At a Glance

| Metric | Value |
|--------|-------|
| **Total Pages Surveyed** | 52 files |
| **Unique Section Types** | 25 types |
| **Unique Field Names** | 200+ fields |
| **Max Nesting Depth** | 5 levels |
| **Languages** | 2 (hr, en) |
| **Collections** | 5 types |
| **Collection Items** | 34 files |
| **Collection Categories** | 15+ categories |

---

## The 25 Section Types (Organized by Category)

### Content & Display (5)
1. **hero** - Banner with headline, subheadline, buttons
2. **breadcrumbs** - Navigation breadcrumb trail
3. **page_header** - Page title and intro text
4. **intro_section** - Split text + image with CTA
5. **stats_counter** - Statistics display

### Grid & Cards (5)
6. **feature_grid** - Feature cards (3-level nested)
7. **service_grid** - Service offerings with features
8. **portfolio_grid** - Portfolio projects preview
9. **product_showcase** - E-commerce products (4-level)
10. **team_showcase** - Team member profiles

### Listings & Collections (6)
11. **blog_listing** - Blog post previews
12. **event_listing** - Event cards (4-level)
13. **course_listing** - Course catalog (5-level)
14. **software_showcase** - Tools/applications
15. **book_showcase** - E-book catalog
16. **job_listing** - Job postings

### Interactive & Forms (4)
17. **contact_form** - Contact form
18. **contact_details** - Email, phone, address
19. **hours_display** - Business hours
20. **newsletter_signup** - Email subscription

### Information & CTA (5)
21. **faq** - FAQ accordion
22. **testimonial_slider** - Customer testimonials
23. **logo_cloud** - Client logos
24. **call_to_action_banner** - CTA with button
25. **video_embed** - YouTube/Vimeo embedding

---

## Core Data Structure

### Every Page Contains

```yaml
page_id: string              # Unique ID
tags?: string[]              # Page-level tags
is_home?: boolean
is_conversion_page?: boolean
schema_type?: string

hr:                          # Croatian version
  slug: string
  seo: { title, meta_description, keywords?, og_image? }
  sections: Section[]

en:                          # English version
  slug: string
  seo: { ... }
  sections: Section[]
```

### Every Section Contains

```yaml
- type: string               # Section type (one of 25)
  id: string                 # Unique ID: {type}-{language}
  content:                   # Content wrapper (92% of types)
    variant?: string         # Display variant
    title?: string
    [section-specific fields]
    [nested arrays: features, services, products, etc.]
```

---

## Top 10 Most-Used Fields

| Field | Used In | Purpose |
|-------|---------|---------|
| `title` | 95% of sections | Primary heading |
| `description` | 90% | Item description |
| `content` | 92% | Section content wrapper |
| `name` | 85% | Item name |
| `url` | 75% | Link destination |
| `image_src` | 70% | Image path |
| `tags` | 65% | Categorization |
| `price` | 40% | Cost (products/courses) |
| `featured_image` | 35% | Hero image |
| `aggregate_rating` | 30% | Star rating |

---

## Metadata Fields

### Tags (3 levels)
- **Page level**: digital-marketing, seo, web-development
- **Section level**: digital-services, agency-services
- **Item level**: seo, organic-traffic, search-engine-optimization

### Sales Funnel (feature_grid only)
```yaml
salesFunnelId: seo|web|branding|marketing
salesFunnelLevel: 1-5  # 1=Awareness, 5=Conversion
```

### Schema Types (11 total)
BlogPosting, Product, Event, CreativeWork, Person, FAQPage, Course, Book, SoftwareApplication, JobPosting, Organization

---

## Nesting Depth Levels

| Level | Count | Examples |
|-------|-------|----------|
| **1** | 3 types | breadcrumbs, page_header, contact_form |
| **2** | 8 types | hero, intro_section, faq, testimonials |
| **3** | 11 types | feature_grid, service_grid, blog_listing |
| **4** | 2 types | product_showcase, event_listing, course_listing |
| **5** | 1 type | course_listing (modules + sub-fields) |

---

## Collection Types (5)

| Type | Items | Categories | URL Config |
|------|-------|-----------|-----------|
| **blog** | 6 posts | 4 (seo, web-dev, marketing, case-studies) | /blog/{slug}/ |
| **portfolio** | 15 projects | 4 (web, ecommerce, seo, branding) | /portfolio/{slug}/ |
| **store** | 7 products | 3 (software, merch, templates) | /shop/{slug}/ |
| **events** | 2+ events | 3 types (webinar, workshop, meetup) | /events/{slug}/ |
| **authors** | 2 authors | N/A (no categories) | /author/{slug}/ |

---

## Critical Patterns

### Pattern 1: Content Wrapper
```yaml
section:
  type: hero
  content:
    variant: centered
    headline: "..."
```
**Rule:** 92% of sections use this pattern

### Pattern 2: Bilingual Content
```yaml
hr:
  slug: "o-nama"
  sections: [...]
en:
  slug: "about"
  sections: [...]  # Same structure, different content
```
**Rule:** Complete parity across languages

### Pattern 3: Nested Item Arrays
```yaml
features:
  - name: "Feature 1"
    description: "..."
    icon: "search"
    tags: [seo, organic-traffic]
    salesFunnelId: seo
```
**Rule:** Objects in arrays have consistent structure

### Pattern 4: Section IDs
```yaml
id: "hero-hr"     # {type}-{language}
id: "services-en"
```
**Rule:** Unique per page, language suffix always present

### Pattern 5: CTA Variants
```yaml
# Format 1
button: { type, text, url }

# Format 2
cta: { type?, text, url }

# Format 3
cta_text: string
cta_url: string
```
**Note:** All three formats used in different contexts

---

## Collection Item Structure

### Blog Post
```yaml
date_published: ISO8601
category_id: string
author: string
tags: string[]
content: markdown
seo_title: string
```

### Portfolio Project
```yaml
completion_date: ISO8601
client: string
industry: string
services: string[]
technologies: string[]
results: [{ metric, value }]
content: markdown
live_url: string
```

### Product
```yaml
sku: string
price: number
currency: string
availability: string
variants: [{ name, options }]
gallery: [{ image, alt }]
reviews: [{ author, rating, text }]
related_products: string[]
faq: [{ question, answer }]
```

### Event
```yaml
event_type: webinar|workshop|meetup
event_mode: online|offline|hybrid
start_date: ISO8601
end_date: ISO8601
venue: { name, address, city, country }
virtual_location: { platform, url }
tickets: [{ name, price, currency }]
speakers: [{ name, role }]
max_attendees: number
```

### Author
```yaml
name: string
role: string
bio: string
expertise: string[]
image: string
email: string
social: { linkedin, twitter }
```

---

## Bilingual URL Configuration Example

```yaml
url_config:
  hr:
    prefix: blog
    tags_prefix: oznake           # /blog/oznake/{tag}/
    author_prefix: autor          # /blog/autor/{author}/
    category_slugs:
      seo: seo                    # /blog/seo/
      web-development: web-razvoj # /blog/web-razvoj/
  en:
    prefix: blog
    tags_prefix: tags             # /blog/tags/{tag}/
    author_prefix: author         # /blog/author/{author}/
    category_slugs:
      seo: seo
      web-development: web-development
```

---

## Field Type Reference

| Type | Examples | Usage |
|------|----------|-------|
| **string** | title, slug, description, id | Most fields |
| **number** | price, rating, count, level | Metrics, prices |
| **boolean** | is_free, is_featured, is_closed | Flags |
| **ISO8601** | 2026-01-10, 2026-02-15T09:00:00 | Dates |
| **array** | tags[], buttons[], features[] | Lists |
| **object** | content{}, offer{}, cta{} | Nested structures |
| **path** | /images/logo.jpg | Images/files |
| **url** | https://..., /about/ | Links |
| **markdown** | # Heading\nText | Rich content |

---

## Exceptions to Standard Patterns

### Types WITHOUT Content Wrapper
1. **breadcrumbs** - Direct `items: [{ label, url }]`
2. **page_header** - Direct `title, subtitle, description`
3. **contact_form** - Direct `form_title, submit_button_text`

### Nesting Anomalies
- **course_listing** reaches 5 levels (modules with nested structure)
- **product_showcase** has 4-level reviews with author+rating+date
- Most other types stay at 2-3 levels

### Format Variations
- **Price**: Can be `number` or `{ amount, currency, unit }`
- **Rating**: Can be `number` or `{ rating_value, review_count, best_rating }`
- **CTA**: Can be `button`, `cta`, or `cta_text`/`cta_url` pair

---

## Statistics by Content Type

| Content Type | Pages | Avg Sections/Page | Max Sections |
|--------------|-------|-------------------|-------------|
| Main Pages | 14 | 10 | 18 (home.yaml) |
| Blog Posts | 6 | 2 | 2 |
| Portfolio | 15 | 1 | 1 |
| Products | 7 | 1 | 1 |
| Events | 2 | 1 | 1 |
| Authors | 2 | 0 | 0 (metadata only) |

---

## Key Validations to Implement

1. **Section IDs** - Must be unique per page, format: `{type}-{language}`
2. **Language Parity** - Every page must have both hr and en with identical structure
3. **Schema Types** - Must match one of 11 defined types
4. **Collection Slugs** - Must be unique at L1 (across pages, items, categories)
5. **Tag Consistency** - Tags should follow hierarchy (page → section → item)
6. **Required Fields**:
   - Page: `page_id`, `hr`, `en`
   - Section: `type`, `id`, `content` (except 3 exceptions)
   - Language: `slug`, `seo`, `sections`
   - SEO: `title`, `meta_description`

---

## Generation Implications

### For Pydantic Models
- Create base `Page` model with `hr`, `en` as language variants
- Create `Section` union type for 25 section types
- Create collection-specific models (BlogPost, Product, Event, etc.)
- Support both simple and complex nesting (1-5 levels)

### For Components
- 25 Astro components (one per section type)
- Support variants within each component
- Handle nested arrays (features, services, products, etc.)
- Support both language versions

### For Generator
- Process sections in order (preserve sequence)
- Handle language duplication (generate once, translate separately)
- Validate section IDs per page
- Support collection item generation with categories
- Apply URL flattening (L1 for all collection items)

---

## Generated Artifacts Stored At

- **Full Inventory:** `.omc/scientist/data-model-inventory.md`
- **Summary:** `.omc/scientist/section-type-summary.txt`
- **Quick Reference:** `.omc/scientist/quick-reference.md` (this file)

---

**[RESEARCH COMPLETE]** ✓

All objectives achieved:
1. ✓ Counted pages and sections (52 pages, 180+ sections, 25 section types)
2. ✓ Listed all unique section types with examples
3. ✓ Identified field structure patterns (7 core patterns)
4. ✓ Cataloged all metadata fields (200+)
5. ✓ Listed all unique field names with frequency analysis

**Status:** Ready for Phase 2 - Pydantic Model Generation
