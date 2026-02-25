# ASTROFORGE Developer Guide

**`[AI Assistant Instruction: Purpose and Maintenance of This Document]`**

> `(1) **Purpose:** Your purpose is to maintain this DEVELOPER-GUIDE.md as the primary onboarding document for *human developers* and AI agents. The language and content must be clear, direct, and focused on helping understand the ASTROFORGE project's architecture and workflow.`
>
> `(2) **Structure Mandate:** You must preserve the existing structure of this document. The main sections (Architecture Overview, Coding Conventions, Common Gotchas, Validation System, Commands Reference) are binding.`
>
> `(3) **Content Maintenance:** When the framework architecture, component system, or core development processes change, you MUST update this document to reflect the current state.`
>
> `(4) **Synchronization Rule:** This document must stay synchronized with: (a) The actual codebase structure, (b) COMPONENT-CATALOG.md for section types, (c) ADRs for architectural decisions.`

---

> **For developers and AI agents working on the ASTROFORGE framework codebase.**

This guide covers coding conventions, architecture patterns, common pitfalls, and best practices for developing the ASTROFORGE framework itself. For creating websites using ASTROFORGE (via YAML configs), see the [AI Config Creation Guide](../ai-config-creation-guide/README.md).

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Coding Conventions](#coding-conventions)
3. [Common Gotchas](#common-gotchas)
4. [Learned Patterns](#learned-patterns)
5. [Validation System](#validation-system)
6. [Commands Reference](#commands-reference)

---

## Architecture Overview

### System Layers

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           CONTENT LAYER                                  │
│  config/<project>/                                                       │
│  ├── site_config.yaml    → Site identity, nav, languages                │
│  └── pages/*.yaml        → Page content, sections, SEO                  │
└─────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          VALIDATION LAYER                                │
│  src_py/config_models/                                                   │
│  ├── site.py             → SiteConfigModel                              │
│  ├── page.py             → PageConfigFileStructure, PageLangContent     │
│  ├── sections/           → Section models (organized by category)       │
│  │   ├── base.py         → StrictModel, BaseSectionContent              │
│  │   ├── core.py         → Hero, Features, FAQ, Contact, etc.           │
│  │   ├── commerce.py     → Pricing, Products, Services                  │
│  │   ├── content.py      → Blog, Portfolio, Gallery, Video, etc.        │
│  │   ├── navigation.py   → Breadcrumbs, Header, Footer                  │
│  │   ├── venue.py        → Menu, Class Schedule, Hours                  │
│  │   ├── schema_rich.py  → Course, Book, Event, Job, Recipe, etc.       │
│  │   ├── engagement.py   → Stats, Intro, Newsletter, Lead Magnet        │
│  │   ├── recommendations.py → Related Content, Related Pages            │
│  │   └── section.py      → SectionModel, TYPE_TO_CONTENT_MODEL_MAP      │
│  └── common.py           → Shared models (Button, FAQ, Language)        │
└─────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          GENERATION LAYER                                │
│  src_py/generator/                                                       │
│  ├── main.py             → Multi-tenant orchestrator                    │
│  ├── config_loader.py    → YAML → Pydantic model parsing                │
│  ├── data_preparer.py    → Models → Astro props + JSON-LD               │
│  ├── jsonld_wrappers.py  → High-level JSON-LD generation wrappers       │
│  ├── collection_processor.py → Universal collection JSON-LD            │
│  ├── templating.py       → Jinja2 template rendering                    │
│  ├── build_utils.py      → npm/pnpm/astro build orchestration          │
│  └── path_utils.py       → URL slug generation                          │
│  src_py/constants.py     → Path constants and environment detection     │
│  src_py/jsonld/          → JSON-LD schema builders with @id linking     │
└─────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         PRESENTATION LAYER                               │
│  templates_astro/                                                        │
│  └── src/                                                                │
│      ├── components/sections/   → Headless section components           │
│      ├── components/ui/         → Reusable UI elements                  │
│      ├── layouts/               → Page layouts with JSON-LD injection   │
│      └── pages/                 → Dynamic page templates                │
└─────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           OUTPUT LAYER                                   │
│  output/<project>/                                                       │
│  ├── dist/               → Static HTML, CSS, JS (deployable)            │
│  └── source_code/        → Full Astro project (for customization)       │
└─────────────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
YAML Config → Pydantic Validation → Jinja2 Templating → Astro Build → Static HTML
```

1. **Discovery**: Scan `config/` for projects with `site_config.yaml`
2. **Load**: Parse YAML through Pydantic models (fail-fast validation)
3. **Prepare**: Convert models to Astro props + generate JSON-LD
4. **Render**: Jinja2 templates → Astro source files
5. **Build**: `pnpm install` + `astro build`
6. **Export**: Copy to `output/<project>/`

### Key Files

| Purpose | Location |
|---------|----------|
| Site configs | `config/<project>/site_config.yaml` |
| Page content | `config/<project>/pages/*.yaml` |
| Collection pages | `config/<project>/pages/<name>.yaml` (with `collection_type` field) |
| Collection items | `config/<project>/pages/<name>-colllection/*.yaml` (3 L's) |
| Path constants | `src_py/constants.py` |
| Pydantic models | `src_py/config_models/` |
| Section models | `src_py/config_models/sections/` (organized by category) |
| Generator logic | `src_py/generator/` |
| JSON-LD wrappers | `src_py/generator/jsonld_wrappers.py` |
| Collection processor | `src_py/generator/collection_processor.py` |
| Data preparation | `src_py/generator/data_preparer.py` |
| JSON-LD builders | `src_py/jsonld/` (with @id linking) |
| Output validator | `src_py/validator/output_validator.py` |
| Astro components | `templates_astro/src/components/sections/` |
| Universal collection template | `templates_astro/src/pages/collection-item.astro.j2` |
| Global styles | `config/master.css` |

### Universal Collection Processor

The framework uses a universal collection processor that handles **any collection type** dynamically:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    COLLECTION PROCESSING ARCHITECTURE                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  src_py/jsonld/                            → Schema.org JSON-LD library │
│  ├── builder.py                            → JsonLdBuilder (main API)   │
│  ├── id_generator.py                       → @id generation for linking │
│  └── types/                                → 30+ schema type builders   │
│      ├── article.py                        → BlogPosting, NewsArticle   │
│      ├── person.py                         → Person schema              │
│      ├── organization.py                   → Organization schema        │
│      ├── webpage.py                        → WebPage, WebSite schemas   │
│      ├── breadcrumbs.py                    → BreadcrumbList schema      │
│      └── ...                               → Product, Event, etc.       │
│                                                                          │
│  src_py/generator/collection_processor.py  → Universal JSON-LD routing  │
│  ├── generate_json_ld_for_schema_type()    → Routes to JsonLdBuilder    │
│  ├── generate_breadcrumb_json_ld()         → BreadcrumbList generation  │
│  └── generate_collection_page_json_ld()    → CollectionPage listings    │
│                                                                          │
│  src_py/generator/jsonld_wrappers.py       → High-level wrapper funcs   │
│  ├── generate_blog_post_jsonld()           → Blog post JSON-LD          │
│  ├── generate_author_jsonld()              → Author page JSON-LD        │
│  └── generate_jsonld_for_schema_type()     → Generic schema routing     │
│                                                                          │
│  src_py/generator/main.py                                               │
│  └── process_collection_items_universal()  → Universal page generation  │
│                                                                          │
│  templates_astro/src/pages/collection-item.astro.j2                     │
│  └── Adapts layout based on schema_type    → Blog-like, portfolio-like  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

**No hardcoded collection names** - The generator discovers and processes any collection folder automatically. See [Universal Collections Guide](../ai-config-creation-guide/UNIVERSAL-COLLECTIONS.md) for details.

---

## Coding Conventions

### Adding a New Section Type

This is the most common task. Follow this checklist exactly:

#### Step 1: Define in Component Registry

First, document the new section in `docs/ai-config-creation-guide/COMPONENT-CATALOG.md`:

```markdown
### `new-section`

**Type**: `new_section`
**Status**: planned
**Schema.org**: Thing

**Variants**: `default`, `alt`

**YAML Example**:
```yaml
- type: "new_section"
  variant: "default"
  content:
    title: "Section Title"
    items: []
```
```

#### Step 2: Create Pydantic Model

Choose the appropriate module in `src_py/config_models/sections/` based on category:
- `core.py` - Hero, Features, FAQ, Contact, Team
- `commerce.py` - Pricing, Products, Services
- `content.py` - Blog, Portfolio, Gallery, Video, Timeline
- `navigation.py` - Breadcrumbs, Header, Footer
- `venue.py` - Menu, Class Schedule, Hours
- `schema_rich.py` - Course, Book, Event, Job, Recipe
- `engagement.py` - Stats, Intro, Newsletter, Lead Magnet
- `recommendations.py` - Related Content, Related Pages

Example in `src_py/config_models/sections/core.py`:

```python
class NewSectionContentModel(BaseSectionContent):
    """Content model for new-section component.

    Schema.org mapping: Thing
    """
    title: str = Field(..., min_length=1, description="Section heading")
    items: list[ItemModel] = Field(default_factory=list)

    # Optional fields use None default
    subtitle: Optional[str] = None
```

#### Step 3: Register in Type Map

In `src_py/config_models/sections/section.py`:

1. Import the new model at the top
2. Add to `SectionContentType` union
3. Add to `TYPE_TO_CONTENT_MODEL_MAP`:

```python
TYPE_TO_CONTENT_MODEL_MAP: Dict[str, type[BaseModel]] = {
    # ...
    "new_section": NewSectionContentModel,
}
```

#### Step 4: Export from Package

In `src_py/config_models/sections/__init__.py`:
1. Import from the appropriate module
2. Add to `__all__` list

#### Step 5: Create Astro Component

In `templates_astro/src/components/sections/new-section.astro` (or `.astro.j2` if Jinja2):

```astro
---
/**
 * NewSection Component
 *
 * Schema.org: Thing
 * Variants: default, alt
 */

interface Props {
  variant?: 'default' | 'alt';
  content: {
    title: string;
    subtitle?: string;
    items: Array<{
      // item properties
    }>;
  };
  structuredData?: object;
}

const { variant = 'default', content, structuredData } = Astro.props;
---

<section data-component="new-section" data-variant={variant}>
  <h2>{content.title}</h2>
  {content.subtitle && <p>{content.subtitle}</p>}

  <div class="items">
    {content.items.map((item) => (
      <div class="item">
        <!-- Item content -->
      </div>
    ))}
  </div>
</section>

{structuredData && (
  <script type="application/ld+json" set:html={JSON.stringify(structuredData)} />
)}
```

#### Step 6: Add Structured Data Generation

In `src_py/generator/data_preparer.py`:

```python
def prepare_new_section_structured_data(
    content: NewSectionContent,
    page_url: str,
    language: str
) -> dict:
    """Generate Schema.org structured data for new-section."""
    return {
        "@type": "Thing",
        "name": content.title,
        "description": content.subtitle,
        "inLanguage": language,
    }
```

#### Step 7: Add Styles

In `config/master.css`:

```css
/* ============================================
   NEW-SECTION
   ============================================ */

[data-component="new-section"] {
  /* Base styles */
}

[data-component="new-section"][data-variant="default"] {
  /* Default variant */
}

[data-component="new-section"][data-variant="alt"] {
  /* Alt variant */
}
```

#### Step 8: Update Documentation

Update `docs/ai-config-creation-guide/COMPONENT-CATALOG.md` status to `implemented`.

---

### Pydantic Model Conventions

#### Field Definitions

```python
# Required field
title: str = Field(..., min_length=1, description="Human-readable description")

# Optional field
subtitle: str | None = Field(default=None)

# List with default
items: list[ItemModel] = Field(default_factory=list)

# Constrained string
slug: str = Field(..., pattern=r'^[a-z0-9-]+$')

# URL validation
url: HttpUrl = Field(...)

# Email validation
email: EmailStr = Field(...)
```

#### Field Order Rule

In Pydantic v2, fields with defaults must come after required fields:

```python
# WRONG
class Model(BaseModel):
    optional: str = "default"
    required: str  # Error!

# RIGHT
class Model(BaseModel):
    required: str
    optional: str = "default"
```

---

### Astro Component Conventions

#### File Structure

```astro
---
/**
 * Component Name
 *
 * Brief description of purpose.
 * Schema.org: TypeName
 * Variants: list, of, variants
 */

// TypeScript interface
interface Props {
  variant?: 'default' | 'variant2';
  content: ContentType;
  structuredData?: object;
}

// Destructure with defaults
const { variant = 'default', content, structuredData } = Astro.props;

// Any logic/computation
---

<!-- Template: headless, uses data-* attributes -->
<section data-component="component-name" data-variant={variant}>
  <!-- Content -->
</section>

<!-- Structured data injection -->
{structuredData && (
  <script type="application/ld+json" set:html={JSON.stringify(structuredData)} />
)}
```

#### Naming Conventions

- **Files**: `kebab-case.astro` (e.g., `hero-section.astro`)
- **data-component**: matches filename without extension
- **data-variant**: lowercase, hyphenated

#### No Hardcoded Text

```astro
<!-- WRONG -->
<button>Submit</button>

<!-- RIGHT -->
<button>{content.buttonText}</button>
```

All user-facing text comes from YAML config for i18n.

---

### CSS Conventions in master.css

#### Structure

```css
/* ============================================
   COMPONENT-NAME
   ============================================ */

/* Base styles (all variants) */
[data-component="component-name"] {
  /* Layout, spacing, typography */
}

/* Variant: default */
[data-component="component-name"][data-variant="default"] {
  /* Default-specific styles */
}

/* Variant: alt */
[data-component="component-name"][data-variant="alt"] {
  /* Alt-specific styles */
}

/* Responsive */
@media (max-width: 768px) {
  [data-component="component-name"] {
    /* Mobile styles */
  }
}
```

---

### Git Conventions

#### Commit Messages

```
<type>(<scope>): <description>

[optional body]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

Example:
```
feat(sections): add pricing-table component

- Pydantic model with tier validation
- Astro component with 3 variants
- Schema.org Offer structured data
- Styles in master.css
```

#### Branch Naming

```
feat/add-pricing-table
fix/faq-structured-data
docs/update-readme
refactor/data-preparer
```

---

## Common Gotchas

See [GOTCHAS.md](./GOTCHAS.md) for the complete list of common pitfalls and their solutions.

---

## Learned Patterns

See [PATTERNS.md](./PATTERNS.md) for code patterns and best practices discovered during development.

---

## Validation System

### Available Commands

| Command | Description |
|---------|-------------|
| `just validate` | Full validation (config + output + structured data + styles) |
| `just validate <project>` | Validate specific project |
| `just validate-quick` | Config-only validation (skips output) |
| `just ai-check <project>` | Quick AI pre-flight syntax check |
| `python -m src_py.validator.output_validator <project>` | Verify all config items exist in output |

### Output Validator

After generation, verify that all configured content exists in the built output:

```bash
python -m src_py.validator.output_validator <project_name>
```

This compares:
- All pages in `config/<project>/pages/` → corresponding output HTML
- All collection items → corresponding detail pages
- All languages → translated pages exist

Example output:
```
======================================================================
VALIDATION REPORT: my_project
======================================================================

📄 Pages: 32/32 found           ✓ All pages generated

📁 Collections:
   ✓ authors: 4/4               ✓ All author pages exist
   ✓ blog: 12/12                ✓ All blog posts exist
   ✓ portfolio: 12/12           ✓ All portfolio items exist
   ✓ events: 5/5                ✓ All event pages exist

----------------------------------------------------------------------
TOTAL: 65/65 (100.0%)
✅ All configured content exists in output!
======================================================================
```

### Validation Phases

1. **Config Validation**: YAML structure, required fields, translation sync
2. **Comprehensive Validation**: 12 cross-cutting validation checks (see below)
3. **Collection Validation (ADR-004)**: Collection listing pages, URL hierarchy, no auto-generated pages
4. **Output Validation**: HTML correctness, canonical/hreflang tags, broken link detection
5. **Structured Data Validation**: JSON-LD completeness and validity
6. **Style Validation**: Missing CSS classes, component structure

### Comprehensive Validation Checks

The comprehensive validator (`scripts/validators/comprehensive_validator.py`) performs these checks:

| Check | What It Validates | Error Type |
|-------|-------------------|------------|
| **Slug Uniqueness** | No duplicate slugs per language | ERROR |
| **URL Collision** | No two pages resolve to same URL | ERROR |
| **Tag References** | Tags in posts exist in tags collection | ERROR |
| **Author References** | Author slugs exist in authors collection | ERROR |
| **Category IDs** | category_id exists in _collection.yaml | ERROR |
| **Tag Count Parity** | Same number of tags across languages | ERROR |
| **Required Fields** | date_published, title, excerpt, slug present | ERROR |
| **Internal Links** | URLs in config point to valid pages | WARNING |
| **Language Prefix URLs** | Default language doesn't use /en/ prefix | ERROR |
| **Collection Folder/Type** | Folder name matches collection_type | WARNING |
| **SEO Fields** | Title 30-70 chars, meta_description 50-160 chars | WARNING |
| **Image Alt Text** | Images have alt text for accessibility | WARNING |

### Demo Project Support

Projects can be marked as demo/showcase projects to skip broken link validation:

```yaml
# site_config.yaml
project_name: component_showcase
is_demo_project: true  # Skips broken link validation
```

### Collection Validation Rules (ADR-004)

The framework enforces universal collection handling rules (see [ADR-004](../adr/ADR-004-universal-collection-handling.md)):

| Rule | What It Checks | Error Message |
|------|---------------|---------------|
| **Collection Listing Pages** | Every collection must have a listing page | `Collection 'X' has no listing page defined` |
| **URL Hierarchy** | No page at depth N+1 without parent at depth N | `Collection items at '/X/{slug}/' have no parent page` |
| **No Auto-Generated Pages** | Tags/author prefixes require explicit collections | `Blog config defines tags_prefix but no 'tags' collection exists` |
| **Collection Type Match** | collection_type must match folder name | `Collection folder 'X' has mismatched collection_type` |

### Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `Section structure mismatch` | Different sections between languages | Ensure identical section types/order |
| `Missing hreflang for 'X'` | Hreflang tag missing a language | Check template generates all alternates |
| `Double slash in URL` | URL has `//` | Fix URL generation in generator |
| `No JSON-LD found` | Page missing structured data | Add JSON-LD script to template |
| `Duplicate page slug` | Two pages with same slug in same language | Rename one of the slugs |
| `URL collision` | Two pages resolve to same URL | Ensure unique URL paths |
| `Undefined author` | Blog post references non-existent author | Create author in `pages/authors-colllection/` (3 L's) |
| `Undefined category` | Blog post uses invalid category_id | Add category to collection page fields |
| `Tag count mismatch` | Different number of tags across languages | Ensure same count of translated tags |
| `Language prefix in URL` | Default language content uses `/en/` prefix | Use `/contact/` not `/en/contact/` |
| `Missing date_published` | Blog post without date | Add `date_published: "YYYY-MM-DD"` |
| `SEO title too long` | Title exceeds 70 characters | Shorten the title |
| `meta_description too long` | Description exceeds 160 characters | Shorten the description |

---

## Commands Reference

```bash
# Development
just web                    # Generate all projects
just web <project>          # Generate specific project
just run <project>          # Start dev server for project
just validate               # Full validation
just validate-quick         # Config-only validation
just ai-check <project>     # AI pre-flight check
just clean                  # Clean output directories

# Testing
just validate <project>     # Validate specific project

# Debugging
grep -A 50 "application/ld+json" output/<project>/dist/page/index.html
```

---

## JSON-LD Library

The framework includes a comprehensive JSON-LD Schema.org library for structured data generation with full @id linking support.

### Library Location

```
src_py/jsonld/
├── __init__.py          # Main exports (JsonLdBuilder)
├── base.py              # Base class with shared utilities
├── builder.py           # High-level API and type routing
├── id_generator.py      # @id generation for entity linking
└── types/               # 30+ schema type modules
    ├── article.py       # BlogPosting, NewsArticle
    ├── webpage.py       # WebPage, WebSite
    ├── organization.py  # Organization, LocalBusiness
    ├── breadcrumbs.py   # BreadcrumbList
    └── ...              # 25+ more schema types
```

### @id Linking

All schemas support @id-based entity linking for proper Schema.org graph relationships:

```python
from src_py.jsonld.id_generator import SchemaIdGenerator

id_gen = SchemaIdGenerator("https://example.com")

# Entity @ids
id_gen.organization_id()     # "https://example.com/#organization"
id_gen.website_id()          # "https://example.com/#website"
id_gen.webpage_id("/about/") # "https://example.com/about/#webpage"
id_gen.breadcrumb_id("/about/")  # "https://example.com/about/#breadcrumbs"
id_gen.person_id("/author/john/")  # "https://example.com/author/john/#person"

# Entity references for linking
id_gen.organization_ref()    # {"@id": "https://example.com/#organization"}
id_gen.website_ref()         # {"@id": "https://example.com/#website"}
```

### Supported Schema Types

The library supports **150+ Schema.org types** including:

| Category | Types |
|----------|-------|
| **Content** | Article, BlogPosting, NewsArticle, FAQPage, HowTo, Review |
| **Commerce** | Product, Offer, Service, Course, Event, JobPosting |
| **Places** | Place, TouristAttraction, Accommodation, LocalBusiness |
| **Business** | Restaurant, Hotel, Store, Hospital, Physician |
| **Entertainment** | Movie, TVSeries, MusicRecording, VideoGame, Podcast |
| **Educational** | EducationalOrganization, School, CollegeOrUniversity |
| **Medical** | Hospital, Physician, Drug, MedicalCondition |
| **Vehicle** | Vehicle, Car, Motorcycle, Boat |
| **Media** | MediaObject, ImageObject, VideoObject, AudioObject |

### Usage

```python
from src_py.jsonld import JsonLdBuilder
from src_py.jsonld.types import PlaceSchema, EntertainmentSchema

# Using the main builder
builder = JsonLdBuilder(site_config)
schema = builder.build_for_schema_type("BlogPosting", item, lang_content, lang_code, url)

# Using individual schema classes
place = PlaceSchema(domain, name)
schema = place.build_tourist_attraction(name="Eiffel Tower", ...)
```

### Full Documentation

- **[JSONLD-LIBRARY.md](./JSONLD-LIBRARY.md)** - Complete API reference
- **[SCHEMA-ORG-COVERAGE.md](../SCHEMA-ORG-COVERAGE.md)** - Full schema type list

---

## Related Documentation

### Developer Guides
- [Gotchas & Pitfalls](./GOTCHAS.md) - Common mistakes and how to avoid them
- [Code Patterns](./PATTERNS.md) - Proven patterns and best practices
- [JSON-LD Library](./JSONLD-LIBRARY.md) - Structured data generation
- [Image Assets & Favicons](./IMAGE-ASSETS.md) - OG images, logos, favicon system
- [Development Protocols](./DEVELOPMENT-PROTOCOLS.md) - Step-by-step workflows
- [**Maintaining AI Config Guide**](./MAINTAINING-AI-CONFIG-GUIDE.md) - **CRITICAL: Keep AI guide synchronized**

### Architecture & Planning
- [Architecture Decision Records](../adr/) - Design decisions and rationale
- [Project Management](../project-management/) - Roadmap, backlog, sprints

### AI Config Creation
- [AI Config Creation Guide](../ai-config-creation-guide/README.md) - Creating websites via YAML
- [Precompiler Workflow](../ai-config-creation-guide/PRECOMPILER-WORKFLOW.md) - Generation pipeline
- [Universal Collections](../ai-config-creation-guide/UNIVERSAL-COLLECTIONS.md) - Dynamic collection handling

---

*Last updated: 2026-01-19*
