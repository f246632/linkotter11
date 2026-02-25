# ASTROFORGE Development Protocols

> Step-by-step workflows for common development tasks. Follow these protocols to ensure consistency and avoid breaking changes.

---

## Table of Contents

1. [Quick Reference Commands](#quick-reference-commands)
2. [Protocol: Adding a New Section Component](#protocol-adding-a-new-section-component)
3. [Protocol: Adding a New Collection Type](#protocol-adding-a-new-collection-type)
4. [Protocol: Modifying Pydantic Models](#protocol-modifying-pydantic-models)
5. [Protocol: Updating JSON-LD Schemas](#protocol-updating-json-ld-schemas)
6. [Protocol: Adding Sales Funnel Support](#protocol-adding-sales-funnel-support)
7. [Protocol: Multi-Language Content](#protocol-multi-language-content)
8. [Protocol: Testing & Validation](#protocol-testing--validation)
9. [Protocol: Debugging Common Issues](#protocol-debugging-common-issues)
10. [Protocol: Session Wrap-Up](#protocol-session-wrap-up)

---

## Quick Reference Commands

```bash
# Generation
just web                    # Generate all sites (Docker)
just web-local              # Generate without Docker
just clean                  # Clean output directory

# Validation
just validate               # Full validation (all projects)
just validate <project>     # Validate specific project
just ai-check <project>     # Quick syntax check

# Testing
just test-output-schemas <project>      # Test structured data
just test-output-schemas-full <project> # Full platform test
just test                   # Run Python unit tests

# Precompiler
just precompile <project>   # Run precompiler
just funnels <project>      # Show funnel analysis
just opportunities <project> # Show link opportunities
just analyze <project>      # Full analysis

# Development
just serve <project>        # Serve built output locally
```

---

## Protocol: Adding a New Section Component

### Overview

Adding a new section component requires changes in 4 places:
1. Pydantic model (validation)
2. Astro component (rendering)
3. JSON-LD builder (structured data)
4. Documentation (catalog)

### Step-by-Step

#### 1. Create Pydantic Model

File: `src_py/config_models/sections/<component_name>.py`

```python
from typing import Optional, List, Literal
from pydantic import BaseModel, Field

class MyComponentContentModel(BaseModel):
    """Content model for my_component section."""
    title: str
    subtitle: Optional[str] = None
    items: List[MyItemModel] = Field(default_factory=list)
    variant: Literal["default", "cards", "list"] = "default"

class MyItemModel(BaseModel):
    """Individual item in my_component."""
    name: str
    description: Optional[str] = None
    url: Optional[str] = None
    # Sales funnel support
    salesFunnelId: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
```

#### 2. Register in Section Models

File: `src_py/config_models/sections/__init__.py`

```python
from .my_component import MyComponentContentModel

# Add to SECTION_CONTENT_MODELS dict
SECTION_CONTENT_MODELS = {
    # ... existing entries
    "my_component": MyComponentContentModel,
}
```

#### 3. Create Astro Component

File: `templates_astro/src/components/sections/my_component.astro.j2`

```astro
---
// templates_astro/src/components/sections/my_component.astro.j2
export interface Props {
    id: string;
    content: {
        title: string;
        subtitle?: string;
        items: Array<{
            name: string;
            description?: string;
            url?: string;
        }>;
        variant?: "default" | "cards" | "list";
    };
    variant?: string;
}

const { id, content, variant = "default" } = Astro.props;
const effectiveVariant = content.variant || variant;
---

<section id={id} class={`my-component my-component--${effectiveVariant}`}>
    <div class="my-component__container">
        <h2 class="my-component__title">{content.title}</h2>
        {content.subtitle && (
            <p class="my-component__subtitle">{content.subtitle}</p>
        )}
        <div class="my-component__items">
            {content.items.map(item => (
                <div class="my-component__item">
                    <h3>{item.name}</h3>
                    {item.description && <p>{item.description}</p>}
                    {item.url && <a href={item.url}>Learn more</a>}
                </div>
            ))}
        </div>
    </div>
</section>
```

#### 4. Add JSON-LD Builder (if applicable)

File: `src_py/jsonld/types/my_component.py`

```python
from typing import Dict, Any, List
from ..base import BaseSchemaBuilder

class MyComponentSchemaBuilder(BaseSchemaBuilder):
    """Build ItemList schema for my_component sections."""

    def build(self, content: Dict[str, Any], page_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        items = content.get("items", [])
        if not items:
            return []

        item_list_elements = []
        for i, item in enumerate(items):
            item_list_elements.append({
                "@type": "ListItem",
                "position": i + 1,
                "name": item.get("name"),
                "description": item.get("description"),
                "url": item.get("url")
            })

        return [{
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": content.get("title"),
            "itemListElement": item_list_elements
        }]
```

#### 5. Register JSON-LD Builder

File: `src_py/jsonld/__init__.py`

```python
from .types.my_component import MyComponentSchemaBuilder

SECTION_SCHEMA_BUILDERS = {
    # ... existing entries
    "my_component": MyComponentSchemaBuilder,
}
```

#### 6. Add CSS Styles

File: `config/master.css`

```css
/* My Component
   ========================================================================== */
.my-component {
    padding: var(--section-padding);
}

.my-component__container {
    max-width: var(--container-max-width);
    margin: 0 auto;
}

.my-component__title {
    font-size: var(--heading-2);
    margin-bottom: var(--spacing-md);
}

/* Variants */
.my-component--cards .my-component__items {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: var(--spacing-lg);
}
```

#### 7. Update Documentation

File: `docs/ai-config-creation-guide/COMPONENT-CATALOG.md`

Add entry for the new component with:
- Description
- Content fields
- Variants
- Example YAML
- Generated Schema.org types

#### 8. Test

```bash
# Create test page using the component
# Then run:
just web <project>
just validate <project>
just test-output-schemas <project>
```

---

## Protocol: Adding a New Collection Type

### Overview

Collections are dynamically discovered. To add a new type:
1. Create collection folder with `_collection.yaml`
2. Create collection items
3. Create listing page
4. Run precompiler

### Step-by-Step

#### 1. Create Collection Structure

```
config/<project>/collections/<collection-name>/
├── _collection.yaml      # Collection configuration (REQUIRED)
├── item-1.yaml          # Collection items
├── item-2.yaml
└── ...
```

#### 2. Create _collection.yaml

```yaml
collection_type: recipes  # Must match folder name
schema_type: Recipe       # Schema.org type for items

# Pagination
pagination:
  items_per_page: 12
  en:
    slug_pattern: "page"
  hr:
    slug_pattern: "stranica"

# URL configuration per language
url_config:
  en:
    prefix: recipes
    tags_prefix: tags
  hr:
    prefix: recepti
    tags_prefix: oznake

# Breadcrumb labels
breadcrumb_labels:
  en:
    home: "Home"
    recipes: "Recipes"
  hr:
    home: "Početna"
    recipes: "Recepti"

# Categories (optional)
categories:
  - id: desserts
    schema_type: Recipe
    en:
      name: "Desserts"
      slug: desserts
    hr:
      name: "Deserti"
      slug: deserti
```

#### 3. Create Collection Items

```yaml
# config/<project>/collections/recipes/chocolate-cake.yaml
category_id: desserts
date_published: "2026-01-15"

en:
  slug: chocolate-cake
  title: "Chocolate Cake"
  excerpt: "A delicious chocolate cake recipe"
  prep_time: "PT30M"
  cook_time: "PT45M"
  servings: 8
  ingredients:
    - "2 cups flour"
    - "1 cup sugar"
  instructions:
    - "Preheat oven to 350°F"
    - "Mix dry ingredients"
  tags:
    - chocolate
    - cake

hr:
  slug: cokoladna-torta
  title: "Čokoladna Torta"
  excerpt: "Ukusan recept za čokoladnu tortu"
  # ... same structure, translated
```

#### 4. Create Listing Page

**REQUIRED by ADR-004**: Every collection must have a listing page.

```yaml
# config/<project>/pages/recipes.yaml
page_id: "recipes_listing"

en:
  slug: "recipes"
  seo:
    title: "Recipes | My Site"
    meta_description: "Browse our collection of recipes"
  sections:
    - type: "page_header"
      id: "header-en"
      content:
        title: "Recipes"
    - type: "collection_listing"
      id: "listing-en"
      content:
        collection: "recipes"
        layout: "grid"

hr:
  slug: "recepti"
  # ... translated version
```

#### 5. Run Precompiler

```bash
just precompile <project>
just web <project>
```

#### 6. Validate

```bash
just validate <project>
# Should show: ✓ Collection 'recipes' has listing page
```

---

## Protocol: Modifying Pydantic Models

### Critical Rules

1. **Never remove required fields** without migration plan
2. **Add defaults for new optional fields**
3. **Update all language versions** in test configs
4. **Run validation after every change**

### Step-by-Step

#### 1. Identify Scope

Determine which models need changes:
- `src_py/config_models/site.py` - Site configuration
- `src_py/config_models/page.py` - Page structure
- `src_py/config_models/sections/*.py` - Section content

#### 2. Make Changes

```python
# Adding a new optional field
class MySectionContentModel(BaseModel):
    title: str
    # NEW: Add with default value
    new_field: Optional[str] = Field(
        default=None,
        description="Description of what this field does"
    )
```

#### 3. Update Existing Configs (if needed)

If the field affects existing configs, update them:

```bash
# Find all configs using this section type
grep -r "type: \"my_section\"" config/
```

#### 4. Validate

```bash
just validate
# Must pass with 0 errors
```

#### 5. Update Documentation

Document new fields in:
- `docs/ai-config-creation-guide/COMPONENT-CATALOG.md`
- `docs/ai-config-creation-guide/SCHEMA-REFERENCE.md` (if Schema.org related)

---

## Protocol: Updating JSON-LD Schemas

### Overview

JSON-LD schemas are built by:
1. `src_py/jsonld/` - Schema builders
2. `src_py/schema_registry/` - Schema validation
3. `src_py/generator/data_preparer.py` - Integration

### Adding @id Linking

Per the plan in `~/.claude/plans/wiggly-wondering-plum.md`:

```python
# Use the id_generator module
from src_py.jsonld.id_generator import SchemaIdGenerator

id_gen = SchemaIdGenerator(site_domain)

# Generate @id values
org_id = id_gen.organization_id()      # {domain}/#organization
website_id = id_gen.website_id()        # {domain}/#website
webpage_id = id_gen.webpage_id(url)     # {url}#webpage
```

### Validation

```bash
# Test JSON-LD output
just test-output-schemas-full <project>

# Manual check
cat output/<project>/index.html | grep -A 50 "application/ld+json"
```

---

## Protocol: Adding Sales Funnel Support

### Overview

Sales funnels track user journey: L3 (Awareness) → L2 (Consideration) → L1 (Decision)

See: `docs/adr/ADR-007-sales-funnel-system.md`

### Adding to Existing Sections

#### 1. Update Pydantic Model

```python
class MyItemModel(BaseModel):
    name: str
    # Add funnel support
    salesFunnelId: Optional[str] = None
    salesFunnelLevel: Optional[int] = Field(default=None, ge=1, le=3)
```

#### 2. Configure in YAML

```yaml
sections:
  - type: "feature_grid"
    id: "features-hr"
    salesFunnelLevel: 3  # Section-level (all items inherit)
    content:
      features:
        - name: "SEO"
          salesFunnelId: "seo"  # Links to L2/L1 with same ID
          url: "/services/#seo"
```

#### 3. Verify

```bash
just funnels <project>
# Should show funnel chain analysis
```

---

## Protocol: Multi-Language Content

### Critical Rules

1. **All languages must have identical structure**
2. **Same sections in same order**
3. **Same item counts in lists**
4. **Slugs should be translated**

### Validation

```yaml
# ✅ CORRECT: Matching structure
en:
  sections:
    - type: "hero"
    - type: "feature_grid"
      content:
        features:
          - name: "Feature 1"
          - name: "Feature 2"

hr:
  sections:
    - type: "hero"
    - type: "feature_grid"
      content:
        features:
          - name: "Značajka 1"
          - name: "Značajka 2"

# ❌ WRONG: Different item count
en:
  sections:
    - type: "feature_grid"
      content:
        features:
          - name: "Feature 1"
          - name: "Feature 2"
          - name: "Feature 3"

hr:
  sections:
    - type: "feature_grid"
      content:
        features:
          - name: "Značajka 1"
          - name: "Značajka 2"
          # Missing 3rd feature!
```

### Testing

```bash
just validate <project>
# Catches: SECTION_COUNT_MISMATCH, CONTENT_PARITY errors
```

---

## Protocol: Testing & Validation

### Full Validation Workflow

```bash
# 1. Quick syntax check (before generation)
just ai-check <project>

# 2. Generate site
just web <project>

# 3. Full validation (after generation)
just validate <project>

# 4. Structured data test
just test-output-schemas <project>

# 5. Full platform test (optional)
just test-output-schemas-full <project>
```

### Validation Phases

| Phase | What It Checks | Command |
|-------|---------------|---------|
| Config | YAML syntax, required fields | `just ai-check` |
| Pydantic | Model validation, types | During `just web` |
| Output | HTML structure, links | `just validate` |
| Schema.org | JSON-LD completeness | `just test-output-schemas` |

### Common Errors and Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `page_id required` | Missing page_id | Add `page_id: "name"` |
| `SECTION_COUNT_MISMATCH` | Different section counts | Match sections across languages |
| `CONTENT_PARITY` | Different item counts | Match items across languages |
| `Missing collection listing` | No listing page | Create listing page for collection |

---

## Protocol: Debugging Common Issues

### Site Generation Fails

```bash
# 1. Check Python syntax
just ai-check <project>

# 2. Check full error output
just web 2>&1 | tee generation.log

# 3. Look for Pydantic validation errors
grep -i "validation error" generation.log
```

### JSON-LD Missing

```bash
# 1. Check if builder exists for section type
grep -r "section_type" src_py/jsonld/

# 2. Check schema registry
cat src_py/schema_registry/types.py

# 3. Inspect generated HTML
cat output/<project>/path/index.html | grep "ld+json" -A 30
```

### Images Not Loading

```bash
# 1. Check image exists
ls -la templates_astro/public/placeholder/

# 2. Check config
grep -E "logo_url|og_image|favicon" config/<project>/site_config.yaml

# 3. Check generated HTML
grep -E "og:image|twitter:image" output/<project>/index.html
```

### Funnel Not Detected

```bash
# 1. Run funnel analysis
just funnels <project>

# 2. Check YAML has both level AND id
grep -E "salesFunnelLevel|salesFunnelId" config/<project>/pages/*.yaml

# 3. Check default language
# Funnels must be in default language (first in languages list)
```

---

## Protocol: Session Wrap-Up

### At End of Each Development Session

1. **Run validation**
   ```bash
   just validate
   ```

2. **Update CURRENT-SPRINT.md**
   - Mark completed tasks
   - Add daily standup entry
   - Note any blockers

3. **Update BACKLOG.md**
   - Move completed tasks
   - Add newly discovered tasks

4. **Update documentation**
   - Document new features
   - Update component catalog if needed
   - Update this protocols file if new workflows discovered

5. **Commit changes**
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

### Documentation Checklist

- [ ] New components documented in COMPONENT-CATALOG.md
- [ ] New schemas documented in SCHEMA-REFERENCE.md
- [ ] New config options documented in relevant guides
- [ ] ADR created for architectural decisions
- [ ] README updated if structure changed

---

*Last updated: 2026-01-18*
