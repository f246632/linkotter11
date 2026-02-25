# ASTROFORGE Major Redesign Plan

> **Status:** PARTIALLY IMPLEMENTED
> **Created:** 2026-01-16
> **Version:** 2.0
> **Last Updated:** 2026-01-17

## Implementation Status

| Component | Status | Notes |
|-----------|--------|-------|
| **Comprehensive Validation** | ✅ Complete | 12 validation checks implemented |
| **Demo Project Support** | ✅ Complete | `is_demo_project` flag |
| **Collection Validation** | ✅ Complete | ADR-004 rules enforced |
| **Universal Collection Processor** | ✅ Complete | Any collection type works |
| **Output Validator** | ✅ Complete | Verifies all config → output |
| **Precompiler Core** | ✅ Complete | Separated from generator, `just precompile` |
| **Universal Tag System** | ✅ Complete | Tags on pages, sections, AND section parts |
| **Opportunity Detection** | ✅ Complete | Precompiler detects and suggests interlinks |
| **AI-Precompiler Loop** | ✅ Complete | JSON output for AI consumption (`--json` flag) |
| **Recommendation Sections** | ✅ Complete | 3 new components: collection_tags_display, related_content, related_pages |
| **Requirements System** | ⏳ Not Started | Planned |
| **Content Separation** | ⏳ Not Started | Planned |
| **Reference Resolution** | ⏳ Not Started | Planned |
| **Draft System** | 🚧 Partial | Draft page detection implemented, draft content generation pending |

---

## Executive Summary

This document outlines a complete architectural redesign of the ASTROFORGE framework. The redesign introduces a **Precompiler Layer** that transforms a simplified authoring format into the full configuration required for site generation.

### Core Philosophy

| Principle | Description |
|-----------|-------------|
| **SEO FIRST** | Every decision optimizes for search engine visibility |
| **STRUCTURED DATA FIRST** | Schema.org markup is mandatory and validated |
| **MULTI-LINGUALITY FIRST** | Everything translates: URLs, IDs, structured data |
| **CONFIG DRIVEN** | No hidden behavior - everything explicit in config |
| **1:1 REPRESENTATION** | Config folder mirrors the generated website exactly |

### The New Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      AUTHORING LAYER                            │
│  (What content creators / AI work with)                         │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │  __content__/   │  │  pages/         │  │  collections/   │  │
│  │  (blog posts,   │  │  (page defs     │  │  (collection    │  │
│  │   events, etc.) │  │   with sections)│  │   definitions)  │  │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      PRECOMPILER (SEPARATE)                     │
│  Command: `just precompile <project>`                           │
│                                                                  │
│  Purpose: Resolve and flatten configs, create required pages    │
│                                                                  │
│  - Validates requirements and references                        │
│  - Creates required pages (as drafts)                           │
│  - Resolves cross-references (requirements → $ref)              │
│  - Distributes structured data                                  │
│  - Analyzes TAGS to generate OPPORTUNITIES                      │
│  - Notifies AI of all DRAFT pages needing content               │
│  - Generates content templates for collections                  │
│  - Backs up previous config (up to 10 versions)                 │
│  - Rewrites config folder with resolved configuration           │
│                                                                  │
│  Output: JSON report with drafts, opportunities, suggestions    │
└─────────────────────────────────────────────────────────────────┘
                              │
            ┌─────────────────┴─────────────────┐
            │                                   │
            ▼                                   ▼
┌───────────────────────────┐     ┌───────────────────────────────┐
│      AI LOOP (optional)    │     │        GENERATOR              │
│                            │     │  Command: `just web <project>`│
│  AI reads precompiler      │     │                               │
│  output and decides:       │     │  - ALWAYS runs precompiler    │
│  - Fill draft content      │     │    first (just in case)       │
│  - Create interlinks       │     │  - Reads resolved config      │
│  - Generate new pages      │     │  - Processes collections      │
│  - Accept opportunities    │     │  - Generates Astro templates  │
│                            │     │  - Builds static site         │
│  Then runs precompiler     │     │                               │
│  again → repeat loop       │     │                               │
└───────────────────────────┘     └───────────────────────────────┘
```

### CRITICAL: Precompiler vs Generator Separation

| Aspect | Precompiler | Generator |
|--------|-------------|-----------|
| **Command** | `just precompile <project>` | `just web <project>` |
| **Purpose** | Resolve/flatten configs | Build website |
| **Speed** | Fast (seconds) | Slower (full build) |
| **Run frequency** | Multiple times per session | Once when ready |
| **AI integration** | Yes - reports to AI | No - final build |
| **Creates files** | YAML configs (drafts) | HTML/CSS/JS |
| **Modifies configs** | Yes | No |

**The Generator ALWAYS runs precompiler first** - this ensures configs are resolved before building.

---

## Part 1: Finalized Decisions

### 1.1 Requirements vs References

**Requirements** are declarations in content/sections that a page MUST exist.

**References** are what requirements become AFTER precompilation.

```yaml
# BEFORE precompilation (requirement)
author:
  requirement:
    page_slug: john-smith
    page_level: 1
    requirement_type: person
    structured_data:
      "@type": Person
      name: "John Smith"

# AFTER precompilation (reference)
author:
  $ref: "pages/john-smith.yaml"
```

**Key Rules:**
- Requirements create pages as DRAFTS
- After precompilation, requirements become `$ref` links
- The created page exists independently (deleting reference doesn't delete page)
- Circular requirements allowed (both become drafts)
- Requirements must always specify `page_level`

---

### 1.2 Opportunities

**Opportunities** are optional link placeholders. If empty, no link rendered.

```yaml
# Feature card with opportunity
- type: feature_grid
  content:
    features:
      - name: "Personal Training"
        description: "One-on-one coaching"
        opportunity:
          page: services
          anchor: "#training"
          # If null or missing, no link rendered
```

---

### 1.3 Page Hierarchy Levels

| Level | URL Pattern | Example |
|-------|-------------|---------|
| L1 | `/slug/` | `/about/`, `/john-smith/` |
| L2 | `/parent/slug/` | `/blog/post-1/`, `/authors/john-smith/` |
| L3 | `/grandparent/parent/slug/` | `/blog/training/post-1/` |

**Rules:**
- Every URL segment MUST be a defined page (no hidden segments)
- Page level MUST always be specified in requirements
- First declaration sets level; later can LOWER (not raise)
- Level override applies to all languages equally

---

### 1.4 Draft System

```yaml
# Page definition
slug: about
draft: false  # Published
# or
draft: true   # Not generated
```

**Behavior:**
- Draft pages are NOT generated in output
- Draft status applies to ALL languages (one file = one page = all languages)
- Required links TO draft pages → render as homepage link
- Internally tracked as "broken link" with notice
- Content draft → All required pages become draft too
- Published content referencing draft pages → Warning raised

---

### 1.5 Content Separation

All content files live in `__content__/` with free naming:

```
config/<project>/
├── __content__/
│   ├── .templates/                 # Auto-generated by precompiler
│   │   ├── blog.template.yaml
│   │   ├── event.template.yaml
│   │   └── orphan.template.yaml
│   ├── my-first-post.yaml          # Free naming
│   ├── another-post.yaml
│   └── landing-page-summer.yaml    # Orphan content
```

**Rules:**
- File names must be unique (good practice)
- Global internal ID must be unique
- All complete URL paths (collection+slug) must be unique across ALL languages
- One content = one collection (no multi-collection content)
- Orphan content (no collection) = standalone page in `__content__/`

---

### 1.6 Collections Structure

Flat structure with nesting defined in config:

```
collections/
└── blog/
    ├── _collection.yaml    # Defines collection + all categories
    └── _listing.yaml       # Customizes listing page
```

**_collection.yaml example:**
```yaml
collection_type: blog
schema_type: BlogPosting

url_config:
  en:
    prefix: blog
  hr:
    prefix: blog

# All categories defined flat
categories:
  - id: training
    parent: null  # Top level category
    en: { name: Training, slug: training }
    hr: { name: Trening, slug: trening }
  - id: beginner
    parent: training  # Nested under training
    en: { name: Beginner, slug: beginner }
    hr: { name: Početnik, slug: pocetnik }

# Collection can reference other collections
author_collection: authors
tags_collection: tags
```

**Unlimited nesting** supported via `parent` field.

---

### 1.7 Listing Pages

Listing pages are auto-generated but fully customizable via `_listing.yaml`:

```yaml
# collections/blog/_listing.yaml

# Page content
title:
  en: "Our Blog"
  hr: "Naš Blog"
description:
  en: "Latest articles and insights"
  hr: "Najnoviji članci i uvidi"

# Sections on listing page
sections:
  - type: hero
    content:
      headline:
        en: "Blog"
        hr: "Blog"
  - type: filter_bar
    content:
      show_categories: true
      show_search: true
  - type: post_grid
    content:
      columns: 3

# Structured data overrides
structured_data:
  "@type": Blog
  name:
    en: "Our Blog"
    hr: "Naš Blog"

# Pagination
pagination:
  items_per_page: 9
  slug_pattern:
    en: "page/{n}/"
    hr: "stranica/{n}/"

# Layout props
layout_props:
  hide_breadcrumbs: false
```

---

### 1.8 Layout System

**One main Astro layout** with props-based customization:

```yaml
# In any page config
layout_props:
  hide_breadcrumbs: false
  hide_header: false
  hide_footer: false
  sticky_header: true
  is_conversion: false      # When true: hides footer, hides navbar CTA
  landing_navbar: false     # Minimal navbar for landing pages
  full_width: false
  noindex: false           # Adds noindex meta tag
```

New layouts only created when truly different (e.g., landing page with completely different structure).

---

### 1.9 Structured Data

**Pragmatic approach for now:**
- Simplified YAML schema templates for common types
- Basic validation (required fields, correct types)
- Inheritance with overrides supported
- Full Schema.org validation added later (backlog item)

```yaml
# schemas/person.template.yaml
"@type": Person
required_fields:
  - name
optional_fields:
  - jobTitle
  - image
  - url
  - sameAs
```

```yaml
# In content file
structured_data:
  $extends: "schemas/person.template"
  name: "John Smith"
  jobTitle: "Fitness Coach"
```

**Cross-page structured data:** Precompiler resolves and inlines all references.

**Strictness levels:**
- `strict`: All required fields, valid values, no warnings allowed
- `standard`: Required fields, warnings for incomplete (default)
- `lenient`: Basic structure only

---

### 1.10 Precompiler Behavior

**Trigger:** Automatically before every `just generate` / `just web`

**Process:**
1. Read all config files into memory
2. Detect all requirements
3. Validate requirements (no conflicts, valid levels)
4. Create required pages as drafts (in memory)
5. Resolve requirements → `$ref` links
6. Validate all references resolve
7. Validate structured data
8. If errors → STOP, don't modify anything
9. If success → Backup current config, write new config

**Backup location:** `config_backups/<project>/<timestamp>/`
- Up to 10 versions kept
- Timestamp format: `YYYY-MM-DD_HH-MM-SS`

**Config rewrite:**
- Adds new files (created from requirements)
- Updates existing files (requirements → references)
- Never deletes files
- Generates content templates when collection created

---

### 1.11 Requirement Location Rules

When a requirement creates a page, where does it go?

**Rule 1: Default path from requirement hierarchy**
```yaml
# Blog post requires author at /authors/john-smith/
requirement:
  path: authors/john-smith  # Creates in collections/authors/john-smith.yaml
  page_level: 2
```

**Rule 2: Level override changes location**
```yaml
# Blog post requires author but at L1
requirement:
  page_slug: john-smith
  page_level: 1  # Override to L1
# Creates pages/john-smith.yaml
# Also creates collections/authors/_listing.yaml with $ref to pages/john-smith.yaml
```

**Rule 3: No parent path = direct page**
```yaml
requirement:
  page_slug: john-smith
  page_level: 1
# Creates pages/john-smith.yaml
# No /authors/ page created (not required)
```

**Cross-language:** Behavior cannot differ between languages.

---

### 1.12 Requirement Type System

Requirements have type hints for structured data:

```yaml
requirement:
  page_slug: john-smith
  page_level: 1
  requirement_type: person  # Maps to Person schema
  structured_data:
    name: "John Smith"
    jobTitle: "Coach"
```

Common types:
- `person` → Person schema
- `organization` → Organization schema
- `event` → Event schema
- `product` → Product schema
- `article` → Article schema
- `page` → WebPage schema

---

### 1.13 Reference Syntax

After precompilation, requirements become references:

```yaml
# Reference to another page
author:
  $ref: "pages/john-smith.yaml"

# Reference with structured data inline (resolved by precompiler)
author:
  $ref: "pages/john-smith.yaml"
  _resolved:
    "@type": Person
    name: "John Smith"
    url: "/john-smith/"
```

---

## Part 1B: Universal Tag System (NEW)

> **Added:** 2026-01-17
> **Status:** Not Implemented

### 1B.1 Tag Architecture Overview

**Every section and every section part accepts tags.** This enables:
- Content recommendations
- Opportunity detection by precompiler
- Cross-linking between pages
- SEO topic clustering

```yaml
# Tags at SECTION level (apply to entire section)
- type: feature_grid
  tags: ["services", "web-development", "pricing"]  # Section-level tags
  content:
    features:
      # Tags at PART level (apply to individual feature)
      - name: "Web Design"
        tags: ["design", "ux", "responsive"]  # Feature-level tags
        description: "..."
      - name: "SEO Optimization"
        tags: ["seo", "marketing", "traffic"]  # Different tags per feature
```

### 1B.2 Tag Types

| Tag Type | Level | Purpose | Example |
|----------|-------|---------|---------|
| **Page Tags** | Page | Relate pages to each other | `["about", "team", "company"]` |
| **Section Tags** | Section | Topic clustering for SEO | `["pricing", "plans", "comparison"]` |
| **Part Tags** | Individual items | Fine-grained recommendations | `["beginner", "advanced", "tutorial"]` |
| **Collection Tags** | Collection items | Visible tag links (blog) | `["seo", "web-dev"]` |

### 1B.3 Tag Visibility

| Context | Visibility | Display |
|---------|------------|---------|
| Page tags | Hidden | Only in `<head>` for SEO/recommendations |
| Section tags | Hidden | Used for opportunity detection |
| Part tags | Hidden | Used for opportunity detection |
| Collection item tags | **Visible** | Displayed at bottom of collection pages |

### 1B.4 Components That Accept Tags

**Every section type and every sub-item accepts tags:**

```yaml
# Feature Grid - both section and features
- type: feature_grid
  tags: ["main-section-tag"]
  content:
    features:
      - name: "Feature 1"
        tags: ["feature-1-tag"]

# Team Section - both section and team members
- type: team_showcase
  tags: ["team", "about"]
  content:
    members:
      - name: "John Smith"
        tags: ["leadership", "tech"]

# Pricing Table - both section and tiers
- type: pricing_table
  tags: ["pricing", "plans"]
  content:
    tiers:
      - name: "Basic"
        tags: ["starter", "affordable"]

# Testimonials - both section and individual testimonials
- type: testimonial_slider
  tags: ["social-proof"]
  content:
    testimonials:
      - author: "Jane Doe"
        tags: ["enterprise", "b2b"]

# FAQ - both section and individual questions
- type: faq
  tags: ["support", "help"]
  content:
    questions:
      - question: "How do I...?"
        tags: ["getting-started", "beginner"]

# Timeline - both section and items
- type: timeline
  tags: ["history", "about"]
  content:
    items:
      - title: "Founded"
        tags: ["milestone", "origin"]

# Service Grid - both section and services
- type: service_grid
  tags: ["services"]
  content:
    services:
      - name: "Consulting"
        tags: ["consulting", "strategy"]
```

### 1B.5 Tag-Based Opportunity Detection

The precompiler analyzes tags and generates opportunities:

```
┌─────────────────────────────────────────────────────────────────┐
│                    OPPORTUNITY DETECTION                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Input: Feature with tags: ["seo", "marketing", "traffic"]      │
│                                                                  │
│  Precompiler detects:                                            │
│  ├── Tag "seo" matches blog category "seo"                      │
│  │   └── OPPORTUNITY: Link feature to /blog/seo/                │
│  ├── Tag "marketing" matches service page                       │
│  │   └── OPPORTUNITY: Link feature to /services/#marketing      │
│  └── Tag "traffic" has no existing page                         │
│      └── SUGGESTION: Create blog post about "traffic"           │
│                                                                  │
│  Output: opportunities.json                                      │
│  {                                                               │
│    "opportunities": [                                            │
│      { "type": "link", "from": "...", "to": "/blog/seo/" },     │
│      { "type": "link", "from": "...", "to": "/services/" }      │
│    ],                                                            │
│    "suggestions": [                                              │
│      { "type": "new_page", "topic": "traffic", "reason": "..." }│
│    ]                                                             │
│  }                                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Part 1C: AI-Precompiler Loop (NEW)

> **Added:** 2026-01-17
> **Status:** Not Implemented

### 1C.1 The Iterative Content Generation Loop

AI and precompiler work together in an endless loop:

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI-PRECOMPILER LOOP                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐                                            │
│  │ 1. AI CREATES    │                                            │
│  │    CONFIG        │◄─────────────────────────────────┐         │
│  └────────┬─────────┘                                  │         │
│           │                                            │         │
│           ▼                                            │         │
│  ┌──────────────────┐                                  │         │
│  │ 2. PRECOMPILER   │                                  │         │
│  │    RESOLVES      │                                  │         │
│  │    - Creates     │                                  │         │
│  │      drafts      │                                  │         │
│  │    - Finds       │                                  │         │
│  │      opportunities│                                 │         │
│  │    - Reports     │                                  │         │
│  │      status      │                                  │         │
│  └────────┬─────────┘                                  │         │
│           │                                            │         │
│           ▼                                            │         │
│  ┌──────────────────┐                                  │         │
│  │ 3. AI REVIEWS    │                                  │         │
│  │    OUTPUT        │                                  │         │
│  │    - Draft pages │                                  │         │
│  │    - Opportunities│                                 │         │
│  │    - Suggestions │                                  │         │
│  └────────┬─────────┘                                  │         │
│           │                                            │         │
│           ▼                                            │         │
│  ┌──────────────────┐                                  │         │
│  │ 4. AI DECIDES    │                                  │         │
│  │    - Fill drafts │───────────────────────────────────┘         │
│  │    - Accept opps │                                            │
│  │    - Create pages│                                            │
│  │    - STOP loop   │─────► 5. RUN GENERATOR                     │
│  └──────────────────┘                                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 1C.2 AI Operating Modes

The AI can focus on different goals each loop iteration:

| Mode | Focus | Actions |
|------|-------|---------|
| **EXPAND** | Create new content | Accept suggestions, create new pages |
| **INTERLINK** | Connect existing content | Accept opportunities, add links |
| **COMPLETE** | Fill missing content | Focus on draft pages |
| **FINALIZE** | Prepare for build | Validate, fix errors, stop loop |

### 1C.3 Precompiler Output Format

The precompiler outputs a JSON report for AI consumption:

```json
{
  "status": "success",
  "timestamp": "2026-01-17T14:30:00Z",
  "project": "tejl-agency",

  "drafts": [
    {
      "file": "pages/john-smith.yaml",
      "reason": "Required by blog post 'my-first-post'",
      "content_needed": ["title", "bio", "image", "structured_data"],
      "languages": ["en", "hr"]
    }
  ],

  "opportunities": [
    {
      "id": "opp-001",
      "type": "link",
      "from": {
        "file": "pages/home.yaml",
        "section": "feature_grid",
        "item": "SEO Optimization"
      },
      "to": "/blog/seo/",
      "reason": "Feature has tag 'seo' matching blog category",
      "action": "Add cta_url to feature"
    }
  ],

  "suggestions": [
    {
      "id": "sug-001",
      "type": "new_blog_post",
      "topic": "traffic optimization",
      "reason": "Tag 'traffic' used 5 times but no content exists",
      "priority": "medium",
      "suggested_category": "seo"
    },
    {
      "id": "sug-002",
      "type": "new_page",
      "topic": "pricing",
      "reason": "Pricing features found but no pricing page exists",
      "priority": "high"
    }
  ],

  "validation": {
    "errors": 0,
    "warnings": 2,
    "warnings_list": [
      "Image alt text missing: /images/team/john.jpg",
      "SEO title too short: pages/contact.yaml (28 chars)"
    ]
  }
}
```

### 1C.4 Loop Limiting Factors

To prevent infinite loops or overly large websites:

| Limit | Description | Default |
|-------|-------------|---------|
| **max_iterations** | Maximum loop cycles | 10 |
| **max_pages** | Maximum total pages | 100 |
| **max_suggestions_per_loop** | Accept at most N suggestions | 5 |
| **stop_on_no_drafts** | Stop when all drafts filled | true |

### 1C.5 Commands

```bash
# Run precompiler only (fast, for AI loop)
just precompile <project>

# Run precompiler with JSON output (for AI consumption)
just precompile <project> --json

# Run full build (precompiler + generator)
just web <project>

# Validate without building
just validate <project>
```

---

## Part 1D: Recommendation Sections (NEW)

> **Added:** 2026-01-17
> **Status:** Not Implemented

### 1D.1 Recommendation Architecture

Two types of recommendations based on page type:

```
┌─────────────────────────────────────────────────────────────────┐
│                 RECOMMENDATION SECTIONS                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  COLLECTION PAGES (blog posts, portfolio items, etc.):          │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ Page Content                                               │  │
│  ├───────────────────────────────────────────────────────────┤  │
│  │ COLLECTION TAGS (visible)                                  │  │
│  │ [SEO] [Marketing] [Web Development]  ← clickable tag links│  │
│  ├───────────────────────────────────────────────────────────┤  │
│  │ RELATED CONTENT (by collection tags)                       │  │
│  │ ┌─────────┐ ┌─────────┐ ┌─────────┐                       │  │
│  │ │ Post 2  │ │ Post 5  │ │ Post 8  │  ← same collection   │  │
│  │ │ [SEO]   │ │ [SEO]   │ │ [Mkt]   │                       │  │
│  │ └─────────┘ └─────────┘ └─────────┘                       │  │
│  ├───────────────────────────────────────────────────────────┤  │
│  │ RELATED PAGES (by page tags)                               │  │
│  │ ┌─────────┐ ┌─────────┐                                   │  │
│  │ │Services │ │ Pricing │  ← different pages, same topics  │  │
│  │ └─────────┘ └─────────┘                                   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                  │
│  REGULAR PAGES (about, contact, services, etc.):                │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │ Page Content                                               │  │
│  ├───────────────────────────────────────────────────────────┤  │
│  │ RELATED PAGES (by page tags only)                          │  │
│  │ ┌─────────┐ ┌─────────┐ ┌─────────┐                       │  │
│  │ │ About   │ │ Team    │ │ Contact │                       │  │
│  │ └─────────┘ └─────────┘ └─────────┘                       │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 1D.2 Tag Types Comparison

| Tag Type | Location | Visibility | Purpose |
|----------|----------|------------|---------|
| **Collection Tags** | Collection items | **Visible** at bottom | Link to tag archive pages |
| **Page Tags** | All pages | Hidden (head only) | Cross-page recommendations |
| **Section Tags** | Sections | Hidden | Opportunity detection |
| **Part Tags** | Section items | Hidden | Fine-grained detection |

### 1D.3 Collection Tags (Blog-style)

These are the traditional blog tags - visible, clickable, link to archive pages:

```yaml
# In blog post
hr:
  tags:
    - seo
    - marketing
    - optimizacija
```

**Displayed as:**
```html
<div class="collection-tags">
  <span class="tag-label">Oznake:</span>
  <a href="/hr/oznake/seo/" class="tag">SEO</a>
  <a href="/hr/oznake/marketing/" class="tag">Marketing</a>
  <a href="/hr/oznake/optimizacija/" class="tag">Optimizacija</a>
</div>
```

### 1D.4 Page Tags (Hidden, for Recommendations)

These are internal tags for cross-page recommendations:

```yaml
# In page config
page_id: services
page_tags: ["business", "professional", "b2b"]  # Hidden, for recommendations

en:
  slug: services
  # ...
```

**Used in Related Pages section:**
```html
<section data-component="related-pages">
  <h3>You might also be interested in</h3>
  <div class="related-grid">
    <!-- Pages with matching page_tags -->
    <a href="/pricing/">Pricing</a>  <!-- also has "business" tag -->
    <a href="/contact/">Contact</a>  <!-- also has "professional" tag -->
  </div>
</section>
```

### 1D.5 Recommendation Components

| Component | Use On | Data Source |
|-----------|--------|-------------|
| `collection_tags_display` | Collection pages | Collection item tags |
| `related_content` | Collection pages | Same collection, matching tags |
| `related_pages` | All pages | Page tags matching other pages |

### 1D.6 Configuration

```yaml
# In site_config.yaml
recommendations:
  enabled: true
  max_related_content: 3      # Max items in "Related Content"
  max_related_pages: 3        # Max items in "Related Pages"
  min_tag_overlap: 1          # Minimum matching tags to show

  labels:
    en:
      tags_label: "Tags"
      related_content_title: "Related Articles"
      related_pages_title: "You Might Also Like"
    hr:
      tags_label: "Oznake"
      related_content_title: "Povezani članci"
      related_pages_title: "Možda vas zanima"
```

---

## Part 2: Project Structure

### 2.1 Config Folder Structure

```
config/<project>/
├── site_config.yaml              # Site-wide settings
├── __content__/                  # All content items
│   ├── .templates/               # Auto-generated by precompiler
│   │   ├── blog.template.yaml
│   │   ├── event.template.yaml
│   │   └── orphan.template.yaml
│   ├── my-first-post.yaml        # Blog post
│   ├── summer-event.yaml         # Event
│   └── landing-promo.yaml        # Orphan (standalone page)
├── pages/                        # L1 page definitions
│   ├── _defaults.yaml            # Default page settings
│   ├── home.yaml                 # / (homepage)
│   ├── about.yaml                # /about/
│   ├── contact.yaml              # /contact/
│   └── john-smith.yaml           # /john-smith/ (L1 author)
├── collections/                  # Collection definitions
│   ├── blog/
│   │   ├── _collection.yaml      # Collection config + categories
│   │   ├── _listing.yaml         # Listing page customization
│   │   └── training/             # Category folder (auto-created)
│   │       └── _category.yaml    # Category page customization
│   ├── authors/
│   │   ├── _collection.yaml
│   │   ├── _listing.yaml
│   │   └── jane-doe.yaml         # L2 author: /authors/jane-doe/
│   ├── tags/
│   │   ├── _collection.yaml
│   │   └── _listing.yaml
│   └── events/
│       ├── _collection.yaml
│       └── _listing.yaml
└── schemas/                      # Structured data templates
    ├── person.template.yaml
    ├── article.template.yaml
    └── event.template.yaml
```

### 2.2 Backup Folder Structure

```
config_backups/
└── <project>/
    ├── 2026-01-16_14-30-00/       # Full config snapshot
    │   ├── site_config.yaml
    │   ├── __content__/
    │   ├── pages/
    │   └── collections/
    ├── 2026-01-16_15-45-00/
    └── ... (up to 10 versions)
```

---

## Part 3: File Formats

### 3.1 site_config.yaml

```yaml
site_name: "My Website"
site_domain: "https://example.com"

languages:
  - code: en
    name: English
    default: true
  - code: hr
    name: Hrvatski

# Global page defaults
page_defaults:
  draft: false
  noindex: false
  layout_props:
    sticky_header: true
    hide_breadcrumbs: false

# Precompiler settings
precompiler:
  strictness: standard  # strict | standard | lenient
  max_backups: 10

# Structured data defaults
structured_data_defaults:
  organization:
    "@type": Organization
    name: "My Company"
    url: "https://example.com"
```

### 3.2 Content File Format

```yaml
# __content__/my-first-post.yaml

# Metadata
_meta:
  id: post-001                    # Unique global ID
  collection: blog
  category: training
  created: 2024-01-15
  modified: 2024-01-16
  draft: false

# Requirements (become $ref after precompilation)
_requirements:
  - requirement_type: person
    page_slug: john-smith
    page_level: 1
    structured_data:
      $extends: "schemas/person.template"
      name: "John Smith"
      jobTitle: "Fitness Coach"
    translations:
      hr:
        slug: ivan-kovac
        structured_data:
          name: "Ivan Kovač"
          jobTitle: "Fitness Trener"

  - requirement_type: tag
    items:
      - id: fitness
        page_level: 2
        path: tags/fitness
        translations:
          en: { slug: fitness, name: Fitness }
          hr: { slug: fitness, name: Fitness }

# Content per language
en:
  slug: my-first-post
  title: "My First Post"
  excerpt: "This is my first blog post"
  content: |
    # Introduction
    Content here...

  structured_data:
    $extends: "schemas/article.template"
    headline: "My First Post"
    # author resolved from requirements

hr:
  slug: moj-prvi-post
  title: "Moj prvi post"
  excerpt: "Ovo je moj prvi post"
  content: |
    # Uvod
    Sadržaj ovdje...
```

### 3.3 Page Definition Format

```yaml
# pages/about.yaml

page_id: about
draft: false

slugs:
  en: about
  hr: o-nama

# Layout customization
layout_props:
  hide_breadcrumbs: false
  is_conversion: false
  noindex: false

# Structured data
structured_data:
  "@type": AboutPage
  name:
    en: "About Us"
    hr: "O nama"

# Sections
sections:
  - type: hero
    content:
      en:
        headline: "About Us"
        subheadline: "Our story"
      hr:
        headline: "O nama"
        subheadline: "Naša priča"

  - type: team_showcase
    content:
      title:
        en: "Our Team"
        hr: "Naš tim"
      members:
        - name: "John Smith"
          role:
            en: "Founder"
            hr: "Osnivač"
          # This becomes $ref after precompilation
          requirement:
            page_slug: john-smith
            page_level: 1
            requirement_type: person
```

### 3.4 Collection Config Format

```yaml
# collections/blog/_collection.yaml

collection_type: blog
schema_type: BlogPosting

url_config:
  en:
    prefix: blog
  hr:
    prefix: blog

# Categories (flat with parent references)
categories:
  - id: training
    parent: null
    en: { name: Training, slug: training, description: "Training tips" }
    hr: { name: Trening, slug: trening, description: "Savjeti za trening" }

  - id: beginner
    parent: training
    en: { name: Beginner, slug: beginner }
    hr: { name: Početnik, slug: pocetnik }

  - id: nutrition
    parent: null
    en: { name: Nutrition, slug: nutrition }
    hr: { name: Prehrana, slug: prehrana }

# Related collections
author_collection: authors
tags_collection: tags

# Layouts
layouts:
  item: blog-post
  listing: blog-listing
  category: blog-category

# Pagination defaults
pagination:
  items_per_page: 9
  slug_pattern:
    en: "page/{n}/"
    hr: "stranica/{n}/"
```

### 3.5 Orphan Content Format

```yaml
# __content__/landing-summer-promo.yaml

_meta:
  id: landing-summer-promo
  collection: null                # Orphan - no collection
  created: 2024-06-01
  draft: false

# This creates a standalone page
page_config:
  page_level: 1                   # Creates at /summer-promo/
  layout_props:
    is_conversion: true
    landing_navbar: true
    hide_footer: true

slugs:
  en: summer-promo
  hr: ljetna-promocija

structured_data:
  "@type": WebPage
  name:
    en: "Summer Promotion"
    hr: "Ljetna Promocija"

sections:
  - type: hero
    content:
      en:
        headline: "Summer Sale!"
      hr:
        headline: "Ljetna Rasprodaja!"

  - type: pricing_table
    content:
      # ... pricing content
```

---

## Part 4: Implementation Phases

### Phase 0: Documentation & Architecture
- [x] 0.1 Answer all clarification questions
- [x] 0.2 Finalize this design document
- [x] 0.3 Document precompiler/generator separation
- [x] 0.4 Document universal tag system
- [x] 0.5 Document AI-precompiler loop
- [x] 0.6 Document recommendation sections
- [ ] 0.7 Create ADR-005: Precompiler Architecture
- [ ] 0.8 Add Schema.org full validation to backlog

### Phase 0.5: Universal Collection Processing (COMPLETE)
- [x] 0.5.1 Create `src_py/generator/collection_processor.py`
- [x] 0.5.2 Implement `generate_json_ld_for_schema_type()` - routes to schema generators
- [x] 0.5.3 Implement JSON-LD generators for all major types
- [x] 0.5.4 Create `templates_astro/src/pages/collection-item.astro.j2`
- [x] 0.5.5 Add universal fallback in `main.py` for non-legacy collections
- [x] 0.5.6 Create `src_py/validator/output_validator.py`
- [x] 0.5.7 Document in PRECOMPILER-WORKFLOW.md and UNIVERSAL-COLLECTIONS.md

### Phase 1: Precompiler Core (Separate from Generator)
- [ ] 1.1 Create `src_py/precompiler/` module structure
  - [ ] `__init__.py`
  - [ ] `main.py` - Entry point
  - [ ] `parser.py` - Config parsing
  - [ ] `requirements.py` - Requirement detection/resolution
  - [ ] `references.py` - Reference resolution
  - [ ] `drafts.py` - Draft page creation
  - [ ] `templates.py` - Content template generation
  - [ ] `structured_data.py` - Schema handling
  - [ ] `backup.py` - Backup management
  - [ ] `writer.py` - Config rewriting
- [ ] 1.2 Implement config parsing for new format
- [ ] 1.3 Implement requirement detection
- [ ] 1.4 Implement requirement resolution (→ references)
- [ ] 1.5 Implement draft page creation
- [ ] 1.6 Implement structured data distribution
- [ ] 1.7 Implement content template generation
- [ ] 1.8 Implement backup system
- [ ] 1.9 Implement config rewriting
- [ ] 1.10 Add to justfile: integrate with `just web`

### Phase 2: Config Models Update
- [ ] 2.1 Update `src_py/config_models/` for new format
  - [ ] `pages.py` - Page definition models
  - [ ] `content.py` - Content file models
  - [ ] `collections.py` - Collection config models
  - [ ] `requirements.py` - Requirement models
  - [ ] `references.py` - Reference models
  - [ ] `structured_data.py` - Schema template models
- [ ] 2.2 Create schema template files
- [ ] 2.3 Add layout_props to page models

### Phase 3: Validation Updates
- [ ] 3.1 Update validators for new config format
- [ ] 3.2 Add requirement validation
- [ ] 3.3 Add reference validation
- [ ] 3.4 Add structured data validation (basic)
- [ ] 3.5 Add URL uniqueness validation
- [ ] 3.6 Add draft consistency validation
- [ ] 3.7 Add "broken link" tracking for draft references

### Phase 4: Generator Updates
- [ ] 4.1 Update generator to read resolved config
- [ ] 4.2 Remove ALL hardcoded collection lookups
- [ ] 4.3 Implement universal collection processing
- [ ] 4.4 Update draft handling (homepage links)
- [ ] 4.5 Update structured data generation
- [ ] 4.6 Update link generation

### Phase 5: Astro Template Updates
- [ ] 5.1 Add layout_props support to base layout
- [ ] 5.2 Implement `is_conversion` behavior
- [ ] 5.3 Implement `landing_navbar` option
- [ ] 5.4 Implement `noindex` meta tag
- [ ] 5.5 Update components to use resolved references
- [ ] 5.6 Add draft link fallback (→ homepage)

### Phase 5.5: Universal Tag System ✅ COMPLETE
- [x] 5.5.1 Update ALL section Pydantic models to accept `tags: list[str]`
- [x] 5.5.2 Update ALL section sub-item models to accept `tags: list[str]`
- [x] 5.5.3 Add `page_tags` field to page config model
- [x] 5.5.4 Create tag indexer in precompiler
- [x] 5.5.5 Create opportunity detector based on tags
- [x] 5.5.6 Create suggestion generator based on unused tags
- [ ] 5.5.7 Update validators to check tag format
- [ ] 5.5.8 Document tag usage in AI config guide

### Phase 5.6: Recommendation Sections ✅ COMPLETE
- [x] 5.6.1 Create `collection_tags_display` component
- [x] 5.6.2 Create `related_content` component (by collection tags)
- [x] 5.6.3 Create `related_pages` component (by page tags)
- [ ] 5.6.4 Add recommendation config to site_config model
- [x] 5.6.5 Implement tag-based content matching algorithm (in precompiler)
- [ ] 5.6.6 Add recommendations to collection item layouts
- [ ] 5.6.7 Add related pages to regular page layouts
- [ ] 5.6.8 Add structured data (ItemList) for recommendations

### Phase 5.7: AI-Precompiler Integration ✅ COMPLETE
- [x] 5.7.1 Create precompiler JSON output format
- [x] 5.7.2 Implement `--json` flag for precompiler
- [x] 5.7.3 Create draft notification system (draft pages detection)
- [x] 5.7.4 Create opportunity output format
- [x] 5.7.5 Create suggestion output format
- [x] 5.7.6 Document AI loop workflow (in MAJOR-REDESIGN-PLAN.md)
- [ ] 5.7.7 Add loop limiting configuration
- [x] 5.7.8 Test AI integration with sample workflow (tested with tejl-agency)

### Phase 6: Documentation Rewrite
- [ ] 6.1 Rewrite `docs/ai-config-creation-guide/` completely
  - [ ] New README.md with updated concepts
  - [ ] New COMPONENT-CATALOG.md
  - [ ] New SYNTAX-RULES.md
  - [ ] New functions/ documentation
  - [ ] New sample-configs/
- [ ] 6.2 Update `docs/developer-guide/`
  - [ ] PATTERNS.md
  - [ ] GOTCHAS.md
- [ ] 6.3 Update `.claude/CLAUDE.md`
- [ ] 6.4 Update `README.md`
- [ ] 6.5 Update `docs/WHITEPAPER.md`
- [ ] 6.6 Create `docs/migration-guide.md`
- [ ] 6.7 Update `docs/adr/` with ADR-005

### Phase 7: Migration
- [ ] 7.1 Create `config_backup_old/` with current configs
- [ ] 7.2 Manually migrate `fitness-coach` project
  - [ ] Create new site_config.yaml
  - [ ] Create pages/ structure
  - [ ] Create collections/ structure
  - [ ] Move content to __content__/
  - [ ] Create schema templates
  - [ ] Test precompilation
  - [ ] Test generation
- [ ] 7.3 Manually migrate `component-showcase` project
- [ ] 7.4 Validate both projects fully working
- [ ] 7.5 Archive old config format documentation

### Phase 8: Testing & Refinement
- [ ] 8.1 End-to-end testing
- [ ] 8.2 Edge case testing
  - [ ] Circular requirements
  - [ ] Deep nesting
  - [ ] Orphan content
  - [ ] Draft cascading
- [ ] 8.3 Multi-language testing
- [ ] 8.4 Structured data validation testing
- [ ] 8.5 Performance testing
- [ ] 8.6 Documentation review
- [ ] 8.7 Final validation

---

## Part 5: File Changes Summary

### New Files to Create

| File | Purpose |
|------|---------|
| `src_py/precompiler/__init__.py` | Module init |
| `src_py/precompiler/main.py` | Entry point |
| `src_py/precompiler/parser.py` | Config parsing |
| `src_py/precompiler/requirements.py` | Requirement handling |
| `src_py/precompiler/references.py` | Reference resolution |
| `src_py/precompiler/drafts.py` | Draft creation |
| `src_py/precompiler/templates.py` | Template generation |
| `src_py/precompiler/structured_data.py` | Schema handling |
| `src_py/precompiler/backup.py` | Backup management |
| `src_py/precompiler/writer.py` | Config writing |
| `docs/adr/ADR-005-precompiler-architecture.md` | Architecture decision |
| `docs/migration-guide.md` | Migration instructions |

### Files to Significantly Modify

| File | Changes |
|------|---------|
| `justfile` | Add precompile integration |
| `src_py/config_models/*.py` | New config format models |
| `src_py/generator/main.py` | Universal collection processing |
| `src_py/generator/config_loader.py` | Read new format |
| `src_py/validator/*.py` | New validation rules |
| `templates_astro/src/layouts/*.astro.j2` | Layout props |
| `docs/ai-config-creation-guide/*` | Complete rewrite |
| `docs/developer-guide/*` | Major updates |
| `.claude/CLAUDE.md` | Updated workflow |
| `README.md` | Updated structure/commands |
| `docs/WHITEPAPER.md` | Updated architecture |

### Files to Archive

| File | Action |
|------|--------|
| `config/fitness-coach/` | Move to `config_backup_old/` |
| `config/component-showcase/` | Move to `config_backup_old/` |

---

## Part 6: Risk Assessment

### High Risk
1. **Breaking Changes** - Complete config format change
   - Mitigation: Manual migration with validation

2. **Complexity** - Precompiler adds processing layer
   - Mitigation: Clear documentation, good error messages

### Medium Risk
1. **Edge Cases** - Circular requirements, deep nesting
   - Mitigation: Comprehensive validation

2. **Structured Data** - Complex cross-references
   - Mitigation: Pragmatic approach now, strict later

### Low Risk
1. **Performance** - Additional processing step
   - Mitigation: Always full recompile ensures consistency

2. **Learning Curve** - New concepts
   - Mitigation: Templates, examples, guides

---

## Part 7: Success Criteria

The redesign is successful when:

### Core Architecture
- [x] Any collection name works without code changes (ADR-004)
- [x] No hidden/auto-generated pages exist (ADR-004 validation)
- [x] Universal collection processor handles all collection types
- [x] Output validator verifies config → output mapping
- [ ] Config folder is 1:1 with generated site
- [ ] All cross-references explicitly declared
- [ ] Draft system works correctly

### Precompiler Separation
- [ ] `just precompile` runs precompiler independently
- [ ] `just web` always runs precompiler first
- [ ] Precompiler outputs JSON report for AI
- [ ] Draft pages tracked and reported
- [ ] Opportunities detected and reported
- [ ] Suggestions generated from unused tags

### Universal Tag System
- [ ] All section types accept `tags` field
- [ ] All section sub-items accept `tags` field
- [ ] Pages accept `page_tags` field
- [ ] Tags indexed by precompiler
- [ ] Opportunities generated from tag matches

### Recommendation Sections
- [ ] Collection pages show visible collection tags
- [ ] Collection pages show related content section
- [ ] Collection pages show related pages section
- [ ] Regular pages show related pages section
- [ ] Recommendations use tag-based matching

### Validation & Quality
- [x] Structured data complete and valid (warnings only)
- [x] Both example projects migrated and working
- [x] Documentation complete and accurate
- [x] **Validation catches all configuration errors** ✅ (12 comprehensive checks)
- [ ] Generator has zero hardcoded collection names
- [x] Backup system preserves config history

---

## Appendix A: Glossary

| Term | Definition |
|------|------------|
| **Opportunity** | Detected link possibility based on tag matching |
| **Suggestion** | Proposed new page based on unlinked tags |
| **Requirement** | Mandatory page reference that must exist (becomes $ref) |
| **Reference** | `$ref` link to another config file (post-precompilation) |
| **Page Level** | URL depth (L1 = /slug/, L2 = /parent/slug/) |
| **Precompiler** | Separate tool that resolves configs, creates drafts, detects opportunities |
| **Generator** | Tool that builds website from resolved configs |
| **Draft** | Page that exists in config but is not generated |
| **Content** | Blog posts, events, etc. in `__content__/` |
| **Orphan Content** | Content without collection (standalone page) |
| **Collection** | Group of related content (blog, events, authors) |
| **Listing Page** | Page that lists all items in collection |
| **Page Tags** | Hidden tags on pages for cross-page recommendations |
| **Section Tags** | Tags on sections for opportunity detection |
| **Part Tags** | Tags on individual section items (features, team members) |
| **Collection Tags** | Visible tags on collection items (blog tags) |
| **Related Content** | Recommendation section showing same-collection items |
| **Related Pages** | Recommendation section showing cross-page matches |
| **AI Loop** | Iterative cycle of AI → precompiler → AI |

---

## Appendix B: Backlog Items

Items to implement after initial redesign:

1. **Full Schema.org Validation** - Complete spec validation, not just required fields
2. **Incremental Precompilation** - Only process changed files (optimization)
3. **Watch Mode** - Auto-recompile on file changes
4. **Visual Config Editor** - GUI for editing config files
5. **Import/Export** - Migrate from other CMS formats

---

## Appendix C: Example Workflow

### Creating a Blog Post

1. **Copy template:**
   ```bash
   cp config/mysite/__content__/.templates/blog.template.yaml \
      config/mysite/__content__/my-new-post.yaml
   ```

2. **Edit content file:**
   - Set `_meta.id`, `_meta.collection`, `_meta.category`
   - Add requirements (author, tags)
   - Write content for each language

3. **Run generation:**
   ```bash
   just web mysite
   ```

4. **Precompiler runs automatically:**
   - Detects requirement for author `/john-smith/`
   - Checks if page exists → No
   - Creates `pages/john-smith.yaml` with `draft: true`
   - Converts requirement to `$ref`
   - Backs up previous config
   - Writes updated config

5. **Review drafts:**
   - See "1 draft page created: john-smith"
   - Edit `pages/john-smith.yaml` to add content
   - Set `draft: false`

6. **Run generation again:**
   - All requirements satisfied
   - Site builds with all pages

---

## Appendix D: Implementation Feedback Loop Prompt

> **For Claude Code:** Use this prompt to autonomously implement the redesign.

### Prompt

```
AUTONOMOUS IMPLEMENTATION MODE - MAJOR REDESIGN

OBJECTIVE: Transform ASTROFORGE to the new precompiler architecture and migrate all existing sites.

SETUP (do this ONCE at the start):
1. Rename `output/` to `output-old/` (this is your reference for what the sites should look like)
2. Rename `config/` to `config-old/` (this contains the old format configs to migrate)
3. Create a new empty `config/` folder
4. Create a new empty `output/` folder

SUCCESS CRITERIA (you are ONLY done when ALL of these are true):
- [ ] NEW `config/` folder exists with configs for TWO sites: `fitness-coach` and `component-showcase`
- [ ] Configs follow the NEW format defined in MAJOR-REDESIGN-PLAN.md
- [ ] Running `just web fitness-coach` generates a site that functions identically to `output-old/iron_wolf_fitness/`
- [ ] Running `just web component-showcase` generates a site that functions identically to `output-old/component_showcase/`
- [ ] Precompiler runs automatically before generation
- [ ] All validation passes: `just validate`
- [ ] No hardcoded collection names in generator code

IMPLEMENTATION LOOP:

while (success_criteria not met):
    1. READ current state:
       - Check what's in config/, output/, config-old/, output-old/
       - Read relevant code files (generator, precompiler, templates)
       - Read MAJOR-REDESIGN-PLAN.md for specifications

    2. IDENTIFY next task:
       - What's the current blocker?
       - What's the next item in the implementation phases?
       - What error/mismatch needs fixing?

    3. IMPLEMENT the change:
       - Write/update Python code (precompiler, generator, models)
       - Write/update YAML configs (new format)
       - Write/update Astro templates
       - Update justfile if needed

    4. TEST the change:
       - Run `just web <project>`
       - Compare output/ with output-old/
       - Check for errors in console
       - Visually compare generated HTML

    5. EVALUATE results:
       - Did it work? Continue to next task
       - Did it fail? Debug and fix
       - Is output different from reference? Investigate why

RULES:
- NEVER modify files in `output-old/` - this is your reference
- NEVER modify files in `config-old/` - this is your source material
- DO modify files in `config/`, `src_py/`, `templates_astro/`, `justfile`
- ALWAYS compare your output to output-old for correctness
- ALWAYS run validation before considering a task complete
- UPDATE this document's checklist as you complete phases
- LOG your progress in docs/project-management/CURRENT-SPRINT.md

DEBUGGING TIPS:
- If generation fails, check Python error traceback
- If site looks wrong, compare specific HTML files
- If validation fails, read the error messages carefully
- Use `just validate <project>` for project-specific checks
- The old sites in output-old/ are your source of truth

START NOW:
Begin with Phase 1 from the Implementation Phases section.
Track your progress by checking off items in this document.
Do not stop until all success criteria are met.
```

### Checklist for Implementation

**Phase 1: Precompiler Core**
- [x] Module structure created (`src_py/precompiler/`)
- [x] Config parsing working
- [ ] Requirement detection working
- [ ] Requirement → reference resolution working
- [ ] Draft page creation working
- [ ] Structured data distribution working
- [x] Backup system working
- [ ] Config rewriting working
- [ ] Integrated with `just web`

**Phase 2-4: Config, Validation, Generator**
- [x] New config models defined
- [x] Validators updated
- [x] **Comprehensive validator with 12 checks** ✅
- [x] **Demo project support** ✅
- [x] **URL collision detection** ✅
- [x] **Tag/author/category reference validation** ✅
- [x] **SEO field validation** ✅
- [x] Generator reads current format
- [x] Universal collection processing (ADR-004)

**Phase 5: Templates**
- [x] Layout props working
- [x] Components use data attributes

**Phase 7: Migration**
- [x] fitness-coach working and passing validation
- [x] component-showcase working and passing validation

**Final Validation**
- [x] `just validate` passes for both projects
- [x] Sites generate correctly
- [x] All links work correctly (broken links fixed)
- [x] All languages work correctly
- [x] Structured data present (warnings for some missing types)

---

## Part 5: Schema.org Complete Implementation (NEW)

> **Added:** 2026-01-17
> **Status:** In Progress

### 5.1 JSON-LD Strictness Levels

Three levels of structured data validation strictness:

| Level | Name | Description | Use Case |
|-------|------|-------------|----------|
| **1** | Lenient | Basic validation - @type exists, @id present | Demo/showcase sites |
| **2** | Standard | Required properties present, cross-references valid | Production sites |
| **3** | Strict | Full Schema.org compliance, all recommended properties | SEO-critical sites |

**Configuration in site_config.yaml:**
```yaml
structured_data:
  strictness: 3  # 1=lenient, 2=standard, 3=strict
  validate_cross_references: true
  require_all_recommended: true
```

### 5.2 Schema.org Type Registry

Complete mapping of components to Schema.org types:

#### Organization & Identity
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `organization_info` | Organization | name, url, logo, contactPoint |
| `local_business` | LocalBusiness | name, address, telephone, openingHours |
| `person_profile` | Person | name, jobTitle, image, sameAs |

#### Products & Commerce
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `product_card` | Product | name, description, offers, image |
| `product_listing` | ItemList + Product | itemListElement |
| `offer_display` | Offer | price, priceCurrency, availability |
| `shopping_cart` | Order | orderStatus, orderedItem |
| `subscription_plan` | Service + Offer | serviceType, offers |

#### Events & Scheduling
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `event_card` | Event | name, startDate, location, organizer |
| `event_listing` | ItemList + Event | itemListElement |
| `event_series` | EventSeries | name, startDate, endDate |
| `schedule_display` | Schedule | repeatFrequency, byDay |

#### Education & Courses
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `course_card` | Course | name, description, provider |
| `course_listing` | ItemList + Course | itemListElement |
| `course_instance` | CourseInstance | courseMode, instructor |
| `learning_resource` | LearningResource | learningResourceType |

#### Content & Media
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `article_content` | Article | headline, author, datePublished |
| `blog_post` | BlogPosting | headline, author, datePublished |
| `news_article` | NewsArticle | headline, dateline |
| `scholarly_article` | ScholarlyArticle | author, abstract |
| `video_object` | VideoObject | name, uploadDate, thumbnailUrl |
| `image_object` | ImageObject | contentUrl, caption |
| `audio_object` | AudioObject | contentUrl, duration |

#### Downloads & Documents
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `digital_download` | DigitalDocument | name, fileFormat |
| `dataset_download` | Dataset | name, distribution |
| `software_download` | SoftwareApplication | name, operatingSystem |
| `whitepaper` | Report | name, author, datePublished |

#### Services & Business
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `service_card` | Service | name, provider, serviceType |
| `professional_service` | ProfessionalService | name, areaServed |
| `financial_product` | FinancialProduct | name, feesAndCommissionsSpecification |

#### Reviews & Ratings
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `review_card` | Review | reviewBody, author, itemReviewed |
| `aggregate_rating` | AggregateRating | ratingValue, reviewCount |

#### Places & Locations
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `place_card` | Place | name, address, geo |
| `restaurant_info` | Restaurant | name, servesCuisine, menu |
| `hotel_info` | Hotel | name, starRating, amenityFeature |

#### Creative Works & Portfolio
| Component | Schema.org Type | Required Properties |
|-----------|-----------------|---------------------|
| `creative_work` | CreativeWork | name, author, dateCreated |
| `website_showcase` | WebSite | name, url, publisher |
| `software_project` | SoftwareSourceCode | codeRepository, programmingLanguage |

### 5.3 TEJL Digital Agency Website Requirements

**Primary Language:** Croatian (hr)
**Secondary Language:** English (en)
**Strictness Level:** 3 (Strict)

#### Site Structure

```
tejl.hr/
├── / (home)
├── /usluge/ (services)
├── /portfolio/ (portfolio listing)
│   ├── /portfolio/yoga-studio/
│   ├── /portfolio/restoran/
│   ├── /portfolio/webshop/
│   ├── /portfolio/saas/
│   ├── /portfolio/salon-za-pse/
│   └── /portfolio/interijer/
├── /blog/ (blog listing)
│   ├── /blog/seo/ (SEO category)
│   ├── /blog/web-development/
│   └── /blog/[slug]/
├── /dogadaji/ (events listing)
│   └── /dogadaji/[slug]/
├── /eris-margeta/ (L1 author)
├── /nikola-milovic/ (L1 author)
├── /kontakt/ (contact)
├── /tecajevi/ (courses)
├── /resursi/ (resources/downloads)
└── /proizvodi/ (products)
```

#### Collections Required

1. **blog/** - Blog posts with categories (SEO, Web Development, Marketing)
2. **events/** - Events with different layout
3. **portfolio/** - Portfolio case studies
4. **courses/** - Educational courses
5. **products/** - Digital and physical products
6. **downloads/** - Lead magnets, whitepapers
7. **authors/** - Team members (but Eris & Nikola at L1)

#### Portfolio Sub-Sites (Multi-lingual)

Each portfolio item is a complete mini-site demonstration:

| Site | Type | Schema.org Types |
|------|------|------------------|
| Yoga Studio | HealthAndBeautyBusiness | LocalBusiness, Event, Course |
| Restaurant | Restaurant | Restaurant, Menu, MenuItem, Review |
| E-commerce | Store | Product, Offer, Organization |
| SaaS | SoftwareApplication | SoftwareApplication, Service, Offer |
| Dog Saloon | PetStore | LocalBusiness, Service, Review |
| Interior Contractor | HomeAndConstructionBusiness | LocalBusiness, Service, CreativeWork |

### 5.4 E-Commerce Components Required

| Component | Purpose | Schema.org |
|-----------|---------|------------|
| `product_card` | Single product display | Product |
| `product_grid` | Product listing | ItemList |
| `product_detail` | Full product page | Product + Offer |
| `price_display` | Price with currency | Offer |
| `add_to_cart_button` | CTA button | (no schema) |
| `cart_summary` | Cart overview | Order |
| `checkout_form` | Checkout page | Order |
| `order_confirmation` | Success page | Order |
| `subscription_card` | Subscription plan | Service + Offer |
| `subscription_comparison` | Compare plans | ItemList + Offer |

### 5.5 Education Components Required

| Component | Purpose | Schema.org |
|-----------|---------|------------|
| `course_card` | Single course | Course |
| `course_grid` | Course listing | ItemList |
| `course_detail` | Full course page | Course + CourseInstance |
| `lesson_list` | Course curriculum | ItemList |
| `instructor_card` | Instructor info | Person |
| `enrollment_form` | Sign up form | (no schema) |
| `certificate_display` | Completion cert | EducationalOccupationalCredential |

### 5.6 Lead Magnet / Download Components

| Component | Purpose | Schema.org |
|-----------|---------|------------|
| `lead_magnet_card` | Download CTA | DigitalDocument |
| `lead_magnet_form` | Email capture | (no schema) |
| `resource_library` | Resource listing | ItemList |
| `whitepaper_card` | Research paper | Report |
| `ebook_card` | Book download | Book |
| `toolkit_card` | Tool collection | SoftwareApplication |

### 5.7 Event Components Required

| Component | Purpose | Schema.org |
|-----------|---------|------------|
| `event_card` | Single event | Event |
| `event_grid` | Event listing | ItemList |
| `event_detail` | Full event page | Event |
| `event_schedule` | Multi-day schedule | EventSeries |
| `speaker_card` | Speaker info | Person |
| `venue_info` | Location details | Place |
| `registration_form` | Event signup | (no schema) |
| `event_countdown` | Timer display | (no schema) |

### 5.8 Additional Page Types Needed

| Page Type | Purpose | Primary Schema |
|-----------|---------|----------------|
| Landing Page | Conversion-focused | WebPage + Offer |
| Product Page | E-commerce | Product |
| Course Page | Education | Course |
| Event Page | Events | Event |
| Author Page (L1) | Team member | Person |
| Whitepaper Page | Research | Report |
| Case Study Page | Portfolio | CreativeWork |
| Comparison Page | Product compare | ItemList |
| Pricing Page | Plans display | ItemList + Offer |
| Download Page | Lead magnet | DigitalDocument |
| Software Page | Open source | SoftwareSourceCode |

### 5.9 Complete Schema.org Coverage Goals

#### Priority 1: Implement These Types
- [x] WebPage, WebSite
- [x] Organization, LocalBusiness
- [x] Person
- [x] BlogPosting, Article
- [x] FAQPage, Question, Answer
- [x] Product, Offer
- [x] Service
- [x] Event
- [ ] Course, CourseInstance
- [ ] Review, AggregateRating
- [ ] ItemList (for all listings)
- [ ] BreadcrumbList

#### Priority 2: Expand Coverage
- [ ] Restaurant, Menu, MenuItem
- [ ] SoftwareApplication, SoftwareSourceCode
- [ ] Book, Report, ScholarlyArticle
- [ ] DigitalDocument, Dataset
- [ ] VideoObject, AudioObject, ImageObject
- [ ] HowTo, HowToStep
- [ ] Recipe (for restaurant)
- [ ] JobPosting

#### Priority 3: Advanced Types
- [ ] Order, Invoice
- [ ] Reservation
- [ ] EducationalOccupationalCredential
- [ ] Schedule, EventSeries
- [ ] FinancialProduct
- [ ] MedicalEntity (if needed)

### 5.10 Validation Requirements by Strictness

#### Level 1 (Lenient)
- @type is a valid Schema.org type
- @id is present (if entity might be referenced)
- name or headline is present

#### Level 2 (Standard)
All of Level 1, plus:
- All required properties for the type are present
- Cross-references (@id) resolve to existing entities
- datePublished/dateModified in ISO 8601 format
- URLs are valid and use HTTPS
- Images have alt text

#### Level 3 (Strict)
All of Level 2, plus:
- All recommended properties for the type are present
- inLanguage matches page language
- All cross-language references are valid
- Nested types are fully valid
- No deprecated properties used
- URL in structured data matches canonical URL

### 5.11 Implementation Phases

**Phase A: Schema Registry & Validation**
- [ ] Create `src_py/schema_registry/` module
- [ ] Define all Schema.org types with required/recommended properties
- [ ] Implement 3-level validation
- [ ] Update `just validate` to use strictness levels

**Phase B: Core Components**
- [ ] Product components (card, grid, detail)
- [ ] Course components (card, grid, detail)
- [ ] Event components (card, grid, detail)
- [ ] Download components (lead magnet, whitepaper)

**Phase C: TEJL Site**
- [ ] Create site_config.yaml with Croatian primary
- [ ] Create all page configs
- [ ] Create all collections
- [ ] Create portfolio sub-sites

**Phase D: Portfolio Sites**
- [ ] Yoga Studio site
- [ ] Restaurant site
- [ ] E-commerce site
- [ ] SaaS site
- [ ] Dog Saloon site
- [ ] Interior Contractor site

**Phase E: Final Validation**
- [ ] Level 1 validation passes for component-showcase
- [ ] Level 2 validation passes for fitness-coach
- [ ] Level 3 validation passes for TEJL

---

*Document last updated: 2026-01-17 (v2.0 - Added precompiler separation, universal tags, AI loop, recommendations)*
