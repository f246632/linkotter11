# ASTROFORGE Coding Conventions

## Adding a New Section Type

This is the most common task. Follow this checklist exactly:

### Step 1: Define in Component Registry

First, document the new section in `.claude/memory/component-registry.md`:

```markdown
### `new-section`

**Purpose**: Brief description

**Variants**:
- `default` - Standard layout
- `alt` - Alternative layout

**Schema.org Type**: `Thing` (or specific type)

**Required Props**:
| Prop | Type | Description |
|------|------|-------------|
| title | string | Section heading |
| items | array | Content items |

**YAML Example**:
```yaml
- type: "new-section"
  variant: "default"
  content:
    title: "Section Title"
    items: []
```
```

### Step 2: Create Pydantic Model

In `src_py/config_models/sections.py`:

```python
class NewSectionContent(BaseModel):
    """Content model for new-section component.

    Schema.org mapping: Thing
    """
    title: str = Field(..., min_length=1, description="Section heading")
    items: list[ItemModel] = Field(default_factory=list)

    # Optional fields use None default
    subtitle: str | None = Field(default=None)
```

### Step 3: Register in Union Type

In `src_py/config_models/sections.py`, add to `SectionContentType`:

```python
SectionContentType = Union[
    HeroContent,
    FAQSectionContent,
    NewSectionContent,  # Add here
    # ... others
]
```

### Step 4: Create Astro Component

In `templates_astro/src/components/sections/new-section.astro`:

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
  // Structured data passed from generator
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

### Step 5: Add Structured Data Generation

In `src_py/generator/data_preparer.py`:

```python
def prepare_new_section_structured_data(
    content: NewSectionContent,
    page_url: str,
    language: str
) -> dict:
    """Generate Schema.org structured data for new-section."""
    return {
        "@type": "Thing",  # Use appropriate type
        "name": content.title,
        "description": content.subtitle,
        "inLanguage": language,
        # Add section-specific properties
    }
```

### Step 6: Add Styles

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

---

## Pydantic Model Conventions

### Field Definitions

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

### Model Inheritance

```python
class BaseContent(BaseModel):
    """Base for all section content models."""
    class Config:
        extra = "forbid"  # Fail on unknown fields

class HeroContent(BaseContent):
    """Extends base with hero-specific fields."""
    title: str
    # ...
```

---

## Astro Component Conventions

### File Structure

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

### Naming Conventions

- **Files**: `kebab-case.astro` (e.g., `hero-section.astro`)
- **data-component**: matches filename without extension
- **data-variant**: lowercase, hyphenated

### No Hardcoded Text

```astro
<!-- WRONG -->
<button>Submit</button>

<!-- RIGHT -->
<button>{content.buttonText}</button>
```

All user-facing text comes from YAML config for i18n.

---

## Structured Data Conventions

### JSON-LD Format

```json
{
  "@context": "https://schema.org",
  "@type": "TypeName",
  "@id": "https://example.com/page#section-id",
  "inLanguage": "en",
  "name": "...",
  "description": "..."
}
```

### ID Strategy

Use fragment identifiers for sub-page entities:

```
https://example.com/about#team        → Team section
https://example.com/about#team-john   → Team member
https://example.com/blog#post-list    → Blog listing
https://example.com/blog/post-1       → Individual post (own page)
```

### Cross-References

Link related entities:

```json
{
  "@type": "BlogPosting",
  "isPartOf": {
    "@type": "Blog",
    "@id": "https://example.com/blog"
  },
  "author": {
    "@type": "Person",
    "@id": "https://example.com/about#team-john"
  }
}
```

---

## CSS/Styling Conventions

### master.css Structure

```css
/* ============================================
   THEME VARIABLES
   ============================================ */
@theme {
  --color-primary: #...;
  --font-heading: '...';
}

/* ============================================
   COMPONENT: component-name
   ============================================ */

/* Base styles (all variants) */
[data-component="component-name"] {
  /* ... */
}

/* Variant: default */
[data-component="component-name"][data-variant="default"] {
  /* ... */
}

/* Variant: alt */
[data-component="component-name"][data-variant="alt"] {
  /* ... */
}

/* Responsive */
@media (max-width: 768px) {
  [data-component="component-name"] {
    /* ... */
  }
}
```

### Tailwind Usage

- Use `@apply` sparingly in master.css
- Prefer CSS custom properties for theming
- Components should work without Tailwind classes (headless)

---

## YAML Config Conventions

### Page Structure

```yaml
page_id: "unique-page-id"
is_conversion_page: false
tags: ["category1", "category2"]

# Language variant
en:
  slug: "page-url-slug"
  seo:
    title: "Page Title | Site Name"
    meta_description: "150-160 char description"
    has_og_image: true
    structured_data_type: "WebPage"  # Schema.org type hint
  sections:
    - type: "section-type"
      variant: "variant-name"
      content:
        # Section-specific content
```

### Section Definition

```yaml
- type: "faq"           # Must match registered type
  variant: "accordion"  # Must match component variant
  id: "main-faq"        # Optional: for structured data @id
  content:
    title: "Frequently Asked Questions"
    items:
      - question: "Question text?"
        answer: "Answer text."
```

---

## Git Conventions

### Commit Messages

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting
- `refactor`: Code restructure
- `test`: Tests
- `chore`: Maintenance

Examples:
```
feat(sections): add pricing-table component

- Pydantic model with tier validation
- Astro component with 3 variants
- Schema.org Offer structured data
- Styles in master.css

Closes #123
```

### Branch Naming

```
feat/add-pricing-table
fix/faq-structured-data
docs/update-readme
refactor/data-preparer
```
