# Universal Collection Processing Guide

> **Key Concept**: ASTROFORGE supports ANY collection type. Collections are pages with `collection_type` fields - no hardcoded names.

---

## Table of Contents

1. [How Universal Collections Work](#how-universal-collections-work)
2. [Creating a New Collection Type](#creating-a-new-collection-type)
3. [Schema.org Type Mapping](#schemaorg-type-mapping)
4. [URL Configuration](#url-configuration)
5. [Collection Item Structure](#collection-item-structure)
6. [Common Collection Examples](#common-collection-examples)
7. [Requirements and Dependencies](#requirements-and-dependencies)

---

## How Universal Collections Work

### The Unified Structure (Updated 2026-01-29)

Collections are **pages with collection fields**. Any page with a `collection_type` field becomes a collection:

```
config/<project>/pages/
├── home.yaml
├── about.yaml
├── blog.yaml                  # Collection page (has collection_type: blog)
├── blog-colllection/          # 3 L's - collection items folder
│   ├── post-1.yaml
│   └── post-2.yaml
├── authors.yaml               # Collection page (has collection_type: authors)
├── authors-colllection/       # 3 L's - author items
│   └── john.yaml
├── portfolio.yaml             # Collection page (custom!)
├── portfolio-colllection/     # 3 L's
│   └── project-1.yaml
├── events.yaml                # Collection page (custom!)
├── events-colllection/        # 3 L's
│   └── event-1.yaml
├── products.yaml              # Collection page (custom!)
├── products-colllection/      # 3 L's
│   └── product-1.yaml
├── recipes.yaml               # Collection page (custom!)
└── recipes-colllection/       # 3 L's
    └── recipe-1.yaml
```

**No code changes needed to add new collection types!**
**No separate `collections/` folder - everything in `pages/`!**

### The Processing Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    UNIVERSAL COLLECTION PROCESSING                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  1. DISCOVERY                                                                │
│     └── Scan pages/*.yaml → Find pages with collection_type field          │
│                                                                              │
│  2. LOAD COLLECTION CONFIG                                                   │
│     └── Load page file → Get schema_type, url_config, categories, etc.     │
│                                                                              │
│  3. LOAD ITEMS                                                               │
│     └── Load pages/<collection_type>-colllection/*.yaml → Items (3 L's)    │
│                                                                              │
│  4. GENERATE ITEM PAGES                                                      │
│     For each item:                                                           │
│     ├── Generate URL from url_config + item slug                            │
│     ├── Generate JSON-LD based on schema_type                               │
│     ├── Generate breadcrumbs                                                 │
│     └── Render using item_template (default: collection-item)              │
│                                                                              │
│  5. GENERATE LISTING PAGE                                                    │
│     └── The page itself IS the listing (automatic)                          │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Creating a New Collection Type

### Step 1: Create Collection Page

File: `config/<project>/pages/recipes.yaml`

```yaml
page_id: "recipes"

# Collection fields (what makes this a collection page)
collection_type: recipes          # Identifies this as a collection
schema_type: Recipe               # Schema.org type for items
item_template: collection-item    # Template for rendering items (default)

# URL configuration per language
url_config:
  en:
    prefix: recipes               # /recipes/
  hr:
    prefix: recepti               # /hr/recepti/

# Optional: Pagination
pagination:
  enabled: true
  items_per_page: 12
  en:
    slug_pattern: page            # /recipes/page/2/
  hr:
    slug_pattern: stranica        # /hr/recepti/stranica/2/

# Optional: Breadcrumb labels
breadcrumb_labels:
  en:
    home: "Home"
    recipes: "Recipes"
  hr:
    home: "Početna"
    recipes: "Recepti"

# Regular page content (listing page)
en:
  slug: recipes
  seo:
    title: "Recipes | My Site"
    meta_description: "Browse our collection of delicious recipes."
  sections:
    - type: breadcrumbs
      id: breadcrumbs-recipes
      content:
        items:
          - label: Home
            url: /
          - label: Recipes

    - type: page_header
      id: recipes-header
      content:
        title: "Our Recipes"
        subtitle: "Discover delicious meals to make at home."

hr:
  slug: recepti
  seo:
    title: "Recepti | Moja Stranica"
    meta_description: "Pregledajte našu kolekciju ukusnih recepata."
  sections:
    - type: breadcrumbs
      id: breadcrumbs-recipes
      content:
        items:
          - label: Početna
            url: /hr/
          - label: Recepti

    - type: page_header
      id: recipes-header
      content:
        title: "Naši Recepti"
        subtitle: "Otkrijte ukusna jela za pripremu kod kuće."
```

**CRITICAL: item_template for Non-Blog Collections**

The `item_template` field determines which template renders collection items:

| Collection Type | item_template | Template |
|-----------------|---------------|----------|
| Blog/Articles | `blog-post` (default) | `blog-post.astro.j2` |
| Courses, Products, Recipes, etc. | `collection-item` | `collection-item.astro.j2` |
| Portfolio | `portfolio-item` | `portfolio-item.astro.j2` |
| Authors | `author-page` | `author-page.astro.j2` |

**NOTE**: The page itself IS the listing page - no separate listing page needed!

### Step 2: Create Collection Items

The generator automatically creates `pages/recipes-colllection/` (3 L's) if it doesn't exist.

File: `config/<project>/pages/recipes-colllection/chocolate-cake.yaml` (3 L's)

```yaml
# Item identifier
recipe_id: chocolate-cake         # Unique ID for this item

# Common fields
is_draft: false                   # Set true to exclude from build
date_published: "2024-01-15"
date_modified: "2024-01-20"

# English content
en:
  slug: chocolate-cake            # URL: /recipes/chocolate-cake/
  title: "Classic Chocolate Cake"
  description: "Rich and moist chocolate cake recipe"

  # Schema.org Recipe-specific fields
  prep_time: "PT30M"              # ISO 8601 duration
  cook_time: "PT45M"
  total_time: "PT1H15M"
  yield: "12 servings"

  ingredients:
    - "2 cups all-purpose flour"
    - "2 cups sugar"
    - "3/4 cup cocoa powder"

  instructions:
    - "Preheat oven to 350°F (175°C)"
    - "Mix dry ingredients in large bowl"
    - "Add wet ingredients and combine"

  featured_image: "/images/recipes/chocolate-cake.jpg"

  content: |
    # About This Recipe

    This chocolate cake is a family favorite...

# Croatian content
hr:
  slug: cokoladna-torta           # URL: /hr/recepti/cokoladna-torta/
  title: "Klasična Čokoladna Torta"
  description: "Bogata i sočna čokoladna torta"

  prep_time: "PT30M"
  cook_time: "PT45M"
  total_time: "PT1H15M"
  yield: "12 porcija"

  ingredients:
    - "2 šalice brašna"
    - "2 šalice šećera"
    - "3/4 šalice kakao praha"

  instructions:
    - "Zagrijte pećnicu na 175°C"
    - "Pomiješajte suhe sastojke u velikoj zdjeli"
    - "Dodajte mokre sastojke i pomiješajte"

  featured_image: "/images/recipes/chocolate-cake.jpg"

  content: |
    # O ovom receptu

    Ova čokoladna torta je obiteljski favorit...
```

### Step 3: Run Generator

```bash
just web <project>
```

The generator automatically:
- Creates `/recipes/chocolate-cake/`
- Creates `/hr/recepti/cokoladna-torta/`
- Generates Recipe JSON-LD structured data
- Adds BreadcrumbList structured data
- Creates listing page at `/recipes/`

---

## Schema.org Type Mapping

The `schema_type` in the collection page file determines which JSON-LD is generated.

### Supported Schema Types

| schema_type | Use For | Key Properties |
|-------------|---------|----------------|
| `BlogPosting` | Blog posts, articles | author, datePublished, image |
| `Person` | Author profiles, team members | name, jobTitle, image |
| `CreativeWork` | Portfolio, projects | name, description, image |
| `Product` | E-commerce products | offers, price, availability |
| `Event` | Events, conferences | startDate, location, performer |
| `Course` | Online courses | provider, courseMode, offers |
| `Recipe` | Food recipes | ingredients, instructions, cookTime |
| `JobPosting` | Job listings | datePosted, employmentType, salary |
| `Service` | Services offered | provider, serviceType, areaServed |
| `SoftwareApplication` | Apps, software | applicationCategory, operatingSystem |
| `Book` | Books, publications | author, isbn, publisher |
| `LocalBusiness` | Business locations | address, geo, openingHours |
| `Organization` | Organizations | foundingDate, numberOfEmployees |
| `FAQPage` | FAQ collections | mainEntity of Question/Answer |
| `HowTo` | How-to guides | step, tool, supply |
| `Review` | Reviews | reviewRating, itemReviewed |

### Custom Schema Properties

Each schema type expects specific fields in the item YAML. The generator maps YAML fields to Schema.org properties:

```yaml
# Recipe example - Generator maps these to Recipe schema
prep_time: "PT30M"        → prepTime
cook_time: "PT45M"        → cookTime
ingredients: [...]        → recipeIngredient
instructions: [...]       → recipeInstructions
yield: "12 servings"      → recipeYield

# Event example - Generator maps these to Event schema
start_date: "2024-06-15"  → startDate
end_date: "2024-06-17"    → endDate
location: {...}           → location
price: 99.00              → offers.price
```

---

## URL Configuration

### Basic URL Structure

```yaml
url_config:
  en:
    prefix: events                # Base URL: /events/
  hr:
    prefix: dogadaji              # Base URL: /hr/dogadaji/
  de:
    prefix: veranstaltungen       # Base URL: /de/veranstaltungen/
```

### With Categories

For collections that use categories:

```yaml
url_config:
  en:
    prefix: blog
    category_slugs:
      training: training          # /blog/training/post-slug/
      nutrition: nutrition        # /blog/nutrition/post-slug/
      news: news                  # /blog/news/post-slug/
  hr:
    prefix: blog
    category_slugs:
      training: trening           # /hr/blog/trening/post-slug/
      nutrition: prehrana         # /hr/blog/prehrana/post-slug/
      news: vijesti               # /hr/blog/vijesti/post-slug/
```

### Generated URL Examples

| Collection | Item Slug | English URL | Croatian URL |
|------------|-----------|-------------|--------------|
| events | summer-conf | `/events/summer-conf/` | `/hr/dogadaji/summer-conf/` |
| recipes | chocolate-cake | `/recipes/chocolate-cake/` | `/hr/recepti/cokoladna-torta/` |
| products | widget-pro | `/products/widget-pro/` | `/hr/proizvodi/widget-pro/` |

---

## Collection Item Structure

### Required Fields

Every collection item MUST have:

```yaml
# At root level
<collection_type>_id: unique-id    # e.g., recipe_id, event_id, product_id

# Per language
<lang>:
  slug: url-slug                   # URL path segment
  title: "Item Title"              # Display title
```

### Common Optional Fields

```yaml
# At root level
is_draft: false                    # Exclude from build if true
date_published: "2024-01-15"       # ISO date
date_modified: "2024-01-20"        # ISO date
featured_image: "/images/item.jpg" # Main image

# Per language
<lang>:
  description: "Short description"
  excerpt: "Brief summary"
  content: |
    # Markdown content
    Full item content here...
  tags:
    - tag1
    - tag2
  seo:
    title: "SEO Title Override"
    meta_description: "SEO description"
```

### Schema-Specific Fields

Add fields based on your `schema_type`:

**Product:**
```yaml
en:
  price: 29.99
  currency: "USD"
  availability: "InStock"         # InStock, OutOfStock, PreOrder
  sku: "PROD-001"
```

**Event:**
```yaml
en:
  start_date: "2024-06-15T09:00:00"
  end_date: "2024-06-15T17:00:00"
  location:
    name: "Convention Center"
    address: "123 Main St"
    city: "New York"
  price: 99.00
  currency: "USD"
```

**Course:**
```yaml
en:
  duration: "PT10H"               # ISO 8601 duration
  course_mode: "online"           # online, onsite, blended
  skill_level: "beginner"         # beginner, intermediate, advanced
  price: 199.00
```

---

## Common Collection Examples

### Events Collection

File: `config/<project>/pages/events.yaml`

```yaml
page_id: "events"

# Collection fields
collection_type: events
schema_type: Event
item_template: collection-item

url_config:
  en:
    prefix: events
  hr:
    prefix: dogadaji

breadcrumb_labels:
  en:
    home: "Home"
    events: "Events"
  hr:
    home: "Početna"
    events: "Događaji"

# Page content (listing page)
en:
  slug: events
  seo:
    title: "Events | My Site"
  sections:
    - type: page_header
      id: header
      content:
        title: "Upcoming Events"
```

File: `config/<project>/pages/events-colllection/summer-conference.yaml` (3 L's)

```yaml
event_id: summer-conference

en:
  slug: summer-conference
  title: "Summer Tech Conference 2024"
  description: "Annual technology conference featuring the latest innovations"
  start_date: "2024-06-15T09:00:00"
  end_date: "2024-06-17T18:00:00"
  location:
    name: "Tech Convention Center"
    address: "500 Innovation Drive"
    city: "San Francisco"
    country: "USA"
  price: 299.00
  currency: "USD"
  featured_image: "/images/events/summer-conf.jpg"

hr:
  slug: ljetna-konferencija
  title: "Ljetna Tech Konferencija 2024"
  description: "Godišnja tehnološka konferencija s najnovijim inovacijama"
  # Same dates, location, etc.
```

### Products Collection

File: `config/<project>/pages/products.yaml`

```yaml
page_id: "products"

# Collection fields
collection_type: products
schema_type: Product
item_template: collection-item

url_config:
  en:
    prefix: products
  hr:
    prefix: proizvodi

categories:
  - id: electronics
    en:
      name: "Electronics"
      slug: electronics
    hr:
      name: "Elektronika"
      slug: elektronika
  - id: accessories
    en:
      name: "Accessories"
      slug: accessories
    hr:
      name: "Dodaci"
      slug: dodaci

# Page content
en:
  slug: products
  seo:
    title: "Products | My Site"
  sections:
    - type: page_header
      id: header
      content:
        title: "Our Products"
```

File: `config/<project>/pages/products-colllection/wireless-headphones.yaml` (3 L's)

```yaml
product_id: wireless-headphones
category_id: electronics

en:
  slug: wireless-headphones
  title: "Premium Wireless Headphones"
  description: "High-fidelity Bluetooth headphones with noise cancellation"
  price: 199.99
  currency: "USD"
  availability: "InStock"
  sku: "WH-001"
  brand: "AudioTech"
  features:
    - "Active noise cancellation"
    - "40-hour battery life"
    - "Premium sound quality"
  featured_image: "/images/products/headphones.jpg"

hr:
  slug: bezicne-slusalice
  title: "Premium Bežične Slušalice"
  description: "High-fidelity Bluetooth slušalice s poništavanjem buke"
  price: 179.99
  currency: "EUR"
  # Same other fields...
```

### Team/Staff Collection

File: `config/<project>/pages/team.yaml`

```yaml
page_id: "team"

# Collection fields
collection_type: team
schema_type: Person
item_template: author-page

url_config:
  en:
    prefix: team
  hr:
    prefix: tim

# Page content
en:
  slug: team
  seo:
    title: "Our Team | My Site"
  sections:
    - type: page_header
      id: header
      content:
        title: "Meet Our Team"
```

File: `config/<project>/pages/team-colllection/john-smith.yaml` (3 L's)

```yaml
person_id: john-smith

en:
  slug: john-smith
  name: "John Smith"
  job_title: "Chief Technology Officer"
  description: "John leads our technology strategy with 15 years of experience."
  email: "john@company.com"
  image: "/images/team/john.jpg"
  social:
    linkedin: "johnsmith"
    twitter: "johnsmith"

hr:
  slug: john-smith
  name: "John Smith"
  job_title: "Glavni Tehnički Direktor"
  description: "John vodi našu tehnološku strategiju s 15 godina iskustva."
```

---

## Requirements and Dependencies

### The Requirement Chain

Some collections have dependencies on other collections or data:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        REQUIREMENT CHAINS                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  Blog Posts require:                                                     │
│  ├── Authors (if author_slug is used)                                   │
│  ├── Categories (if category_id is used)                                │
│  └── Tags collection (if tags are used)                                  │
│                                                                          │
│  Portfolio Items require:                                                │
│  ├── Categories (if category_id is used)                                │
│  └── Team members (if team_member_id is used)                           │
│                                                                          │
│  Products require:                                                       │
│  └── Categories (if category_id is used)                                │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Order of Creation

**ALWAYS create dependencies BEFORE dependents:**

```bash
# 1. Create the authors collection page
config/project/pages/authors.yaml

# 2. Create the author item
config/project/pages/authors-colllection/john-smith.yaml

# 3. Run generator to create author pages
just web project

# 4. NOW create blog post that references author
config/project/pages/blog-colllection/my-post.yaml  # Uses author_slug: john-smith

# 5. Run generator again
just web project
```

### What Happens If Dependencies Are Missing

| Missing Dependency | Result |
|--------------------|--------|
| Author doesn't exist | Validation error OR broken author link |
| Category not defined | Post won't appear in category pages |
| Tags collection missing | Tag links may 404 |

### The "Wait for Precompiler" Rule

After creating required content, you MUST run the generator before creating dependent content:

```
1. Create author YAML
2. RUN: just web project    ← Precompiler creates author page
3. Create blog post with that author
4. RUN: just web project    ← Precompiler links post to author
```

This ensures all cross-references resolve correctly.

---

## Summary

1. **Any collection name works** - Just create a page with `collection_type` field
2. **schema_type controls JSON-LD** - Use the right Schema.org type for your content
3. **url_config is per-language** - Translate URL prefixes for each language
4. **Dependencies must exist first** - Create authors before blog posts that reference them
5. **Run generator between dependent creations** - The precompiler must process requirements before dependents

---

*Last updated: 2026-01-17*
