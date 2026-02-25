# Collections, Tags & Related Content System - Implementation Plan

## Overview

This document outlines the implementation of a comprehensive content management system including:
- Tags on all pages (except homepage)
- Related pages component with structured data
- Collections system for blog posts, products, events, authors
- Author pages with Person schema
- Static pagination for listings
- Tag index and tag-specific pages
- Multiple blog post types with different schemas

---

## 1. Tags Property on Pages

### Requirements
- All pages except homepage can have a `tags` array
- Tags are used for:
  - Related content discovery
  - Tag archive pages
  - SEO (keywords)

### Implementation
- Add `tags: List[str]` to PageLangContentModel (already exists)
- Ensure tags flow through to structured data
- Create tag index/archive system

---

## 2. Related Pages Section Component

### Section Type: `related_pages`

### Variants
1. **`footer`** - Horizontal row above footer
   - 3-4 cards in a row
   - Shows title, excerpt, thumbnail

2. **`sidebar`** - Vertical stack for sidebars
   - Compact cards
   - Good for blog post sidebars

3. **`product-grid`** - Product-style grid
   - Image-heavy
   - Price/CTA visible

### Props
```yaml
- type: "related_pages"
  id: "related-posts"
  variant: "footer"
  content:
    title: "Related Articles"
    subtitle: "You might also like"
    # Option 1: Manual selection
    pages:
      - page_id: "blog-post-1"
        lang: "en"
      - page_id: "blog-post-2"
        lang: "en"
    # Option 2: Auto by tags (generator fills this)
    auto_by_tags: true
    max_items: 4
    exclude_current: true
```

### Structured Data
- ItemList containing references to related content
- Each item typed correctly (BlogPosting, Product, Event, WebPage)

---

## 3. Collections System

### Folder Structure
```
config/<project>/
├── site_config.yaml
├── pages/              # Regular pages
│   ├── home.yaml
│   ├── about.yaml
│   └── contact.yaml
└── collections/        # Collection content
    ├── blog/           # Blog posts
    │   ├── _collection.yaml  # Collection config
    │   ├── progressive-overload.yaml
    │   ├── diet-plans-fail.yaml
    │   └── protein-guide.yaml
    ├── authors/        # Author profiles
    │   ├── _collection.yaml
    │   └── marcus-wolf.yaml
    ├── products/       # Products (if e-commerce)
    │   └── _collection.yaml
    └── events/         # Events
        └── _collection.yaml
```

### Collection Config (_collection.yaml)
```yaml
collection_type: "blog"  # blog, author, product, event
slug_prefix: "blog"      # URL prefix: /blog/{slug}/
default_layout: "blog-post"  # Layout template
schema_type: "BlogPosting"   # Default Schema.org type
generate_listing: true       # Create listing page
listing_page_id: "blog"      # Page ID for listing
pagination:
  enabled: true
  items_per_page: 9
  slug_pattern: "page/{n}/"  # /blog/page/2/
```

### Collection Item (blog post example)
```yaml
slug: "progressive-overload"
date_published: "2024-01-15"
date_modified: "2024-01-20"

# Post type affects schema
post_type: "article"  # article, product_announcement, event_announcement, news

# Content
en:
  title: "The Beginner's Guide to Progressive Overload"
  excerpt: "The most important principle..."
  featured_image: "/images/blog/progressive-overload.jpg"
  content: |
    Full markdown content here...

  # Author reference
  author: "marcus-wolf"  # References authors collection

  # Tags for discovery
  tags:
    - "training"
    - "beginners"
    - "strength"

  # Optional sections
  sections:
    - type: "lead_magnet"
      content:
        title: "Free Training Guide"
        description: "Download our complete beginner's guide"
        button_text: "Get Free Guide"
        button_url: "/guides/beginners/"

    - type: "cta_banner"
      content:
        title: "Ready to start training?"
        button_text: "Book Consultation"
        button_url: "/contact/"

  # For product announcements
  related_product:
    page_id: "programs"
    anchor: "#online"

  # For event announcements
  event:
    name: "Summer Transformation Challenge"
    start_date: "2024-06-01"
    end_date: "2024-08-31"
    location: "Online"

hr:
  title: "Vodič za Početnike: Progresivno Opterećenje"
  # ... Croatian content
```

---

## 4. Blog Post Detail Pages

### URL Structure
- `/blog/{slug}/` - Individual post
- `/blog/` - Listing page 1
- `/blog/page/2/` - Listing page 2

### Layout Template: `blog-post-layout.astro.j2`
Features:
- Hero with featured image
- Author byline with link to author page
- Publication date
- Reading time
- Tags list (clickable to tag pages)
- Content area
- Related posts sidebar or footer
- CTA section (optional)
- Author bio box

### Blog Card Component Updates
- Entire card is clickable link to post
- Author name/avatar links to author page (stops propagation)
- Category badges link to tag pages

---

## 5. Author Pages

### URL Structure
- `/authors/` - All authors listing
- `/authors/{slug}/` - Individual author

### Author Collection Item
```yaml
slug: "marcus-wolf"

en:
  name: "Marcus Wolf"
  title: "Elite Personal Trainer & Body Transformation Specialist"
  bio: |
    Marcus Wolf is a NASM-CPT certified personal trainer...

  image: "/images/authors/marcus-wolf.jpg"

  # Credentials for Person schema
  credentials:
    - type: "certification"
      name: "NASM Certified Personal Trainer"
      issuer: "NASM"
    - type: "certification"
      name: "CSCS"
      issuer: "NSCA"

  # Social profiles
  social:
    twitter: "ironwolffit"
    instagram: "ironwolffitness"
    linkedin: "marcuswolf"

  # Works for (connects to Organization)
  employer:
    name: "Iron Wolf Fitness"
    url: "https://www.ironwolffitness.com/"

  # Expertise areas
  knows_about:
    - "Personal Training"
    - "Body Transformation"
    - "Nutrition Coaching"
```

### Person Structured Data
```json
{
  "@type": "Person",
  "@id": "https://example.com/authors/marcus-wolf/#person",
  "name": "Marcus Wolf",
  "jobTitle": "Elite Personal Trainer",
  "image": "/images/authors/marcus-wolf.jpg",
  "description": "...",
  "worksFor": { "@id": "https://example.com/#organization" },
  "hasCredential": [...],
  "sameAs": [...social links...],
  "knowsAbout": [...]
}
```

---

## 6. Static Pagination

### Implementation
Generator creates multiple static pages:
- `/blog/index.html` (page 1)
- `/blog/page/2/index.html`
- `/blog/page/3/index.html`

### Pagination Component
```astro
<nav class="pagination" aria-label="Blog pagination">
  {currentPage > 1 && (
    <a href={prevPageUrl} class="pagination-prev">← Previous</a>
  )}

  <span class="pagination-info">
    Page {currentPage} of {totalPages}
  </span>

  {currentPage < totalPages && (
    <a href={nextPageUrl} class="pagination-next">Next →</a>
  )}
</nav>
```

### Generator Logic
```python
def generate_paginated_listing(collection, items_per_page):
    total_items = len(collection.items)
    total_pages = ceil(total_items / items_per_page)

    for page_num in range(1, total_pages + 1):
        start_idx = (page_num - 1) * items_per_page
        end_idx = start_idx + items_per_page
        page_items = collection.items[start_idx:end_idx]

        # Generate page
        if page_num == 1:
            output_path = f"/{collection.slug_prefix}/"
        else:
            output_path = f"/{collection.slug_prefix}/page/{page_num}/"

        render_listing_page(page_items, page_num, total_pages, output_path)
```

---

## 7. Tags System

### Tag Index Page: `/tags/`
- Lists all unique tags across the site
- Shows count of items per tag
- Alphabetically sorted

### Tag Archive Page: `/tags/{tag-slug}/`
- Shows all content with that tag
- Paginated if many items
- Mixed content types (blog, products, events)

### Generator Logic
```python
def collect_all_tags(all_pages, all_collections):
    tags = {}
    for item in all_content:
        for tag in item.tags:
            tag_slug = slugify(tag)
            if tag_slug not in tags:
                tags[tag_slug] = {
                    "name": tag,
                    "slug": tag_slug,
                    "items": []
                }
            tags[tag_slug]["items"].append(item)
    return tags
```

---

## 8. Blog Post Types

### Type: `article` (default)
Schema: BlogPosting
Standard blog article.

### Type: `news`
Schema: NewsArticle
For timely news/announcements.

### Type: `product_announcement`
Schema: BlogPosting + Product reference
Introduces a product/service with CTA.

### Type: `event_announcement`
Schema: BlogPosting + Event
Announces an event with event details.

### Type: `how_to`
Schema: HowTo
Step-by-step guide with HowTo schema.

### Type: `review`
Schema: Review
Product or service review with rating.

---

## Implementation Order

1. **Phase 1: Foundation**
   - [ ] Update page models with tags
   - [ ] Create collection config models
   - [ ] Update generator to scan collections folder

2. **Phase 2: Collections**
   - [ ] Implement blog collection
   - [ ] Create blog post layout template
   - [ ] Generate individual blog post pages

3. **Phase 3: Authors**
   - [ ] Implement author collection
   - [ ] Create author page layout
   - [ ] Link blog posts to authors

4. **Phase 4: Pagination**
   - [ ] Implement static pagination in generator
   - [ ] Create pagination component

5. **Phase 5: Tags**
   - [ ] Implement tag collection logic
   - [ ] Create tag index page
   - [ ] Create tag archive pages

6. **Phase 6: Related Pages**
   - [ ] Create related_pages section component
   - [ ] Implement auto-discovery by tags
   - [ ] Add structured data

7. **Phase 7: Blog Post Types**
   - [ ] Implement different post types
   - [ ] Add appropriate schemas per type
   - [ ] Create lead magnet section

8. **Phase 8: Testing**
   - [ ] Validate all structured data
   - [ ] Test pagination
   - [ ] Test tag pages
   - [ ] Test related content

---

## Files to Create/Modify

### New Files
- `src_py/config_models/collections.py` - Collection models
- `templates_astro/src/layouts/blog-post-layout.astro.j2` - Blog post layout
- `templates_astro/src/layouts/author-layout.astro.j2` - Author page layout
- `templates_astro/src/layouts/tag-archive-layout.astro.j2` - Tag archive layout
- `templates_astro/src/components/sections/related-pages.astro.j2` - Related pages component
- `templates_astro/src/components/sections/lead-magnet.astro.j2` - Lead magnet component
- `templates_astro/src/components/blog-card.astro.j2` - Reusable blog card
- `templates_astro/src/components/pagination.astro.j2` - Pagination component

### Modified Files
- `src_py/config_models/sections.py` - Add related_pages, lead_magnet models
- `src_py/config_models/page.py` - Ensure tags work correctly
- `src_py/generator/main.py` - Add collection processing
- `src_py/generator/data_preparer.py` - Add collection schema generation
- `config/master.css` - Add new component styles
