# Learned Patterns

Patterns and best practices discovered during development. Update this file when learning something new about the codebase.

---

## Pydantic Model Patterns

### Base Content Model

```python
from pydantic import BaseModel, Field
from typing import Optional

class BaseContent(BaseModel):
    """Base for section content models.

    All section content models should inherit from this.
    """
    class Config:
        extra = "forbid"  # Reject unknown fields
```

### Section Content with Structured Data Hints

```python
class FAQSectionContent(BaseContent):
    """FAQ section with Schema.org FAQPage mapping.

    Structured Data:
      @type: FAQPage
      mainEntity: Question[]
    """
    title: str = Field(..., min_length=1)
    items: list[FAQItem] = Field(default_factory=list)

    def to_structured_data(self, base_url: str, language: str) -> dict:
        """Generate JSON-LD for this section."""
        return {
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": item.question,
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": item.answer
                    }
                }
                for item in self.items
            ],
            "inLanguage": language
        }
```

---

## Astro Component Patterns

### Headless Section Component

```astro
---
/**
 * SectionName Component
 *
 * Purpose: Brief description
 * Schema.org: TypeName
 * Variants: default, compact, wide
 */

interface Props {
  variant?: 'default' | 'compact' | 'wide';
  content: {
    title: string;
    items: Array<ItemType>;
  };
  structuredData?: object;
  sectionId?: string;  // For @id in structured data
}

const {
  variant = 'default',
  content,
  structuredData,
  sectionId
} = Astro.props;
---

<section
  data-component="section-name"
  data-variant={variant}
  id={sectionId}
>
  <h2>{content.title}</h2>

  <div class="items">
    {content.items.map((item, index) => (
      <article class="item" data-index={index}>
        <!-- Item content, no hardcoded text -->
      </article>
    ))}
  </div>
</section>

{structuredData && (
  <script
    type="application/ld+json"
    set:html={JSON.stringify(structuredData, null, 2)}
  />
)}
```

### Conditional Rendering

```astro
{/* Optional field - check existence */}
{content.subtitle && (
  <p class="subtitle">{content.subtitle}</p>
)}

{/* Array - check length */}
{content.items.length > 0 && (
  <ul>
    {content.items.map(item => (
      <li>{item.text}</li>
    ))}
  </ul>
)}

{/* Variant-specific rendering */}
{variant === 'compact' ? (
  <CompactLayout content={content} />
) : (
  <FullLayout content={content} />
)}
```

---

## Structured Data Patterns

### Page-Level with Sections

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebPage",
      "@id": "https://example.com/about",
      "name": "About Us",
      "inLanguage": "en",
      "isPartOf": { "@id": "https://example.com/#website" }
    },
    {
      "@type": "FAQPage",
      "@id": "https://example.com/about#faq",
      "mainEntity": [...]
    }
  ]
}
```

### List → Detail Inheritance

```python
# On list page (e.g., /blog/)
def generate_blog_list_structured_data(posts, base_url, language):
    return {
        "@type": "Blog",
        "@id": f"{base_url}/blog",
        "blogPost": [
            {
                "@type": "BlogPosting",
                "@id": f"{base_url}/blog/{post.slug}",
                "headline": post.title,
                "datePublished": post.date.isoformat()
            }
            for post in posts
        ],
        "inLanguage": language
    }

# On detail page (e.g., /blog/post-1)
def generate_blog_post_structured_data(post, base_url, language):
    return {
        "@type": "BlogPosting",
        "@id": f"{base_url}/blog/{post.slug}",  # Same ID as in list!
        "headline": post.title,
        "datePublished": post.date.isoformat(),
        "author": {
            "@type": "Person",
            "@id": f"{base_url}/about#team-{post.author.slug}",
            "name": post.author.name
        },
        "isPartOf": {
            "@type": "Blog",
            "@id": f"{base_url}/blog"  # Back-reference
        },
        "articleBody": post.content,
        "inLanguage": language
    }
```

---

## CSS Patterns in master.css

### Component Base + Variants

```css
/* ============================================
   COMPONENT-NAME
   ============================================ */

/* Base styles - apply to all variants */
[data-component="component-name"] {
  /* Layout */
  display: flex;
  flex-direction: column;
  gap: var(--space-4);

  /* Spacing */
  padding-block: var(--section-padding);
  padding-inline: var(--container-padding);

  /* Typography */
  & h2 {
    font-family: var(--font-heading);
    font-size: var(--text-3xl);
  }
}

/* Variant: default */
[data-component="component-name"][data-variant="default"] {
  background: var(--color-surface);
}

/* Variant: dark */
[data-component="component-name"][data-variant="dark"] {
  background: var(--color-surface-dark);
  color: var(--color-text-inverse);
}

/* Responsive adjustments */
@media (max-width: 768px) {
  [data-component="component-name"] {
    & h2 {
      font-size: var(--text-2xl);
    }
  }
}
```

---

## YAML Config Patterns

### Complete Page Example

```yaml
page_id: "about"
is_conversion_page: false
tags: ["company", "team"]

en:
  slug: "about"
  seo:
    title: "About Our Company | Brand Name"
    meta_description: "Learn about our team, mission, and values. We've been serving customers since 2010."
    has_og_image: true
    canonical_override: null  # Use default

  sections:
    - type: "page-header"
      content:
        title: "About Us"
        breadcrumbs:
          - label: "Home"
            url: "/"
          - label: "About"
            url: "/about"

    - type: "rich-text"
      variant: "prose"
      content:
        body: |
          ## Our Story

          Founded in 2010, we...

    - type: "team-showcase"
      variant: "grid"
      id: "team"  # Used in structured data @id
      content:
        title: "Meet Our Team"
        members:
          - name: "John Doe"
            slug: "john-doe"
            role: "CEO"
            bio: "John founded the company..."
            image: "/images/team/john.jpg"

    - type: "faq"
      variant: "accordion"
      id: "faq"
      content:
        title: "Common Questions"
        items:
          - question: "What services do you offer?"
            answer: "We offer..."

hr:
  slug: "o-nama"
  seo:
    title: "O nama | Brand Name"
    meta_description: "Saznajte više o našem timu, misiji i vrijednostima."
    has_og_image: true

  sections:
    # Mirror structure with translated content
    - type: "page-header"
      content:
        title: "O nama"
        breadcrumbs:
          - label: "Početna"
            url: "/hr/"
          - label: "O nama"
            url: "/hr/o-nama"
    # ... rest of sections
```

---

## Generator Patterns

### Preparing Section Data

```python
def prepare_section_data(
    section: SectionModel,
    page_url: str,
    language: str,
    site_config: SiteConfigModel
) -> dict:
    """Prepare a section for Astro rendering.

    Returns dict with:
    - type: section type name
    - variant: selected variant
    - content: validated content
    - structuredData: JSON-LD object (if applicable)
    """
    structured_data = None

    # Generate structured data based on section type
    if section.type == "faq":
        structured_data = generate_faq_structured_data(
            section.content,
            page_url,
            language
        )
    elif section.type == "team-showcase":
        structured_data = generate_team_structured_data(
            section.content,
            page_url,
            language,
            site_config
        )
    # ... other types

    return {
        "type": section.type,
        "variant": section.variant or "default",
        "content": section.content.model_dump(),
        "structuredData": structured_data,
        "sectionId": section.id  # For @id fragment
    }
```

---

## Debugging Patterns

### Validate Single Config

```python
from src_py.config_models.page import PageConfigFileStructure
import yaml

with open("config/project/pages/about.yaml") as f:
    data = yaml.safe_load(f)

# This will raise ValidationError with details if invalid
page = PageConfigFileStructure(**data)
print("Valid!")
```

### Check Generated Structured Data

```bash
# Extract JSON-LD from generated HTML
grep -A 50 "application/ld+json" output/project/dist/about/index.html | \
  head -52 | tail -51 | python -m json.tool
```

### Test Rich Results

1. Run `just web` to generate site
2. Run `just run <project>` for local server
3. Use Google's Rich Results Test with localhost URL
4. Or paste JSON-LD directly into the test

---

## Common Fixes

### When Validation Fails

1. Check error message for field name
2. Find field in Pydantic model
3. Check YAML value matches expected type
4. Check for typos in field names

### When Build Fails

1. Run `just validate` first (faster)
2. Check Astro error message
3. Usually TypeScript type mismatch
4. Compare Props interface with Python output

### When Styles Don't Apply

1. Inspect element in browser
2. Check `data-component` and `data-variant` attributes
3. Check master.css selector matches exactly
4. Check CSS specificity order

---

## Multilingual URL Patterns

### Default Language URL Rule

**Critical**: Default language pages NEVER have a language prefix in URLs.

```python
# Correct URL patterns
# EN (default): /tags/nutrition/
# HR:           /hr/oznake/prehrana/

def get_page_url(lang_code: str, path: str, default_lang: str) -> str:
    """Build correct URL path for a language."""
    if lang_code == default_lang:
        return path  # No language prefix
    return f"/{lang_code}{path}"  # Add prefix for non-default

# Example
get_page_url("en", "/tags/nutrition/", "en")  # → /tags/nutrition/
get_page_url("hr", "/oznake/prehrana/", "en")  # → /hr/oznake/prehrana/
```

### Site Domain URL Safety

**Always** strip trailing slash from `site_domain` when building absolute URLs:

```python
# WRONG - can cause double slashes
url = f"{site_config.site_domain}/{lang_code}/page/"
# If site_domain = "https://example.com/" → "https://example.com//en/page/"

# CORRECT
site_domain = str(site_config.site_domain).rstrip('/')
url = f"{site_domain}/{lang_code}/page/"
# Result: "https://example.com/en/page/"
```

### Pre-computed SEO URLs Pattern

For collection pages (tags, authors, categories), pre-compute all SEO URLs in Python:

```python
# Build alternate URLs for all languages
alternate_urls = []
for lang_model in site_config.languages:
    alt_lang = lang_model.code
    alt_prefix = get_prefix_for_lang(alt_lang)
    alt_slug = get_translated_slug(alt_lang)

    if alt_lang == default_lang:
        alt_path = f"/{alt_prefix}/{alt_slug}/"
    else:
        alt_path = f"/{alt_lang}/{alt_prefix}/{alt_slug}/"

    alternate_urls.append({
        "lang": alt_lang,
        "href": f"{site_domain}{alt_path}",
        "path": alt_path
    })

# Get canonical and x-default
canonical_url = next(url["href"] for url in alternate_urls if url["lang"] == current_lang)
x_default_href = next(url["href"] for url in alternate_urls if url["lang"] == default_lang)

# Pass to template
context = {
    "alternate_urls": alternate_urls,
    "canonical_url": canonical_url,
    "x_default_href": x_default_href,
}
```

### Template URL Helper Functions

In Astro templates, use helper functions for consistent URLs:

```astro
---
const isDefaultLang = lang === defaultLangCode;

// Build correct URL (no language prefix for default language)
function getTagUrl(tag: string): string {
  if (isDefaultLang) {
    return `/${tagsPrefix}/${tag}/`;
  }
  return `/${lang}/${tagsPrefix}/${tag}/`;
}

function getAuthorUrl(slug: string): string {
  if (isDefaultLang) {
    return `/${authorUrlPrefix}/${slug}/`;
  }
  return `/${lang}/${authorUrlPrefix}/${slug}/`;
}
---
```

---

## Validation Patterns

### Hreflang-Based Page Grouping

When validating multilingual sites, use hreflang tags to group translated pages:

```python
def validate_page_existence_smart(all_pages, languages):
    """Group pages using hreflang tags, not just URL paths."""
    page_groups = {}  # x_default_url → {lang: url_path}

    for url_path, file_path in all_pages.items():
        # Parse hreflang from this page
        parser = parse_hreflang_tags(file_path)

        if parser.hreflangs:
            # Use x-default as the group key
            group_key = parser.x_default or parser.hreflangs.get(default_lang)

            if group_key not in page_groups:
                page_groups[group_key] = {}

            # Add all hreflang versions to this group
            for lang, href in parser.hreflangs.items():
                page_groups[group_key][lang] = url_to_path(href)

    # Now validate each group has all languages
    for group_key, langs_map in page_groups.items():
        missing = set(languages) - set(langs_map.keys())
        if missing:
            report_error(f"Page {group_key} missing: {missing}")
```

### Explicit Parameter Pattern

Pass computed values explicitly to functions rather than relying on nested lookups:

```python
# WRONG - relies on nested structure that may vary
def generate_author_json_ld(item, lang_content, ...):
    author_url = f".../{item.get('slug')}/"  # May be None!

# CORRECT - extract and validate before calling
author_slug = item.get("slug")
if not author_slug:
    author_slug = item.get(default_lang, {}).get("slug")
if not author_slug:
    continue  # Skip this item

json_ld = generate_author_json_ld(lang_content, author_slug, ...)  # Explicit param
```

---

## CSS Variant Audit Patterns

### Checking Component Variants

**Key Learning (Session 2026-01-14-E)**: Not all documented variants have actual CSS support. Before using a variant in YAML configs, verify it exists in `master.css`.

```bash
# Check all variants for a specific component
grep -n "component-name.*data-variant" config/master.css

# Find all data-variant selectors (non-default)
grep -n "data-variant" config/master.css | grep -v "default"

# Check specific section class variants
grep -n "\.hero-section\[data-variant" config/master.css
```

### CSS Variant Pattern

Variants are implemented via `[data-variant="name"]` selectors:

```css
/* Base component styling */
.hero-section {
  /* base styles */
}

/* Variant: split */
.hero-section[data-variant="split"] {
  /* split-specific styles */
}

/* Variant: minimal */
.hero-section[data-variant="minimal"] {
  /* minimal-specific styles */
}
```

### Components WITH Multiple CSS Variants

| Component | CSS Variants |
|-----------|-------------|
| Hero | default, split, minimal |
| Page Header | default, aligned-left |
| Intro Section | default, split, split-reverse |
| Feature Grid | default, list |
| Stats Counter | default, highlight, cards |
| Timeline | default, alternating |
| Testimonials | default, bubble |
| Pricing | default, comparison |
| Service Grid | default, list |
| Blog Listing | default, list |
| Menu Display | default, grid |
| Portfolio | default, masonry |
| Breadcrumbs | default, minimal, with-home-icon |
| Hours Display | default, detailed |
| Social Links | default, buttons, icons-only |
| Logo Cloud | default, scroll |
| Related Pages | default, footer, sidebar, product |
| Lead Magnet | default, minimal, highlight, sidebar |

### Components with DEFAULT ONLY (No Variant CSS)

These components only have default styling:
- FAQ Section, Contact Form, Contact Details, Rich Text
- Tabs, Accordion, Newsletter Signup, Video Embed
- Team Showcase, Image Gallery, Class Schedule
- Map Embed, CTA Banner

### Using Variants Correctly

```yaml
# CORRECT - uses CSS-supported variant
- type: "hero"
  id: "hero-main"
  variant: "split"
  content: ...

# INCORRECT - "slider" has no CSS support for hero
- type: "hero"
  id: "hero-main"
  variant: "slider"  # Will look same as default!
  content: ...
```

> **Reference**: See `docs/ai-guide/COMPONENT-VARIANTS.md` for the authoritative list.

---

## JSON-LD Generation Patterns

### Consistent Function Structure

All JSON-LD generation functions should follow this pattern:

```python
def generate_X_json_ld(
    content: Dict[str, Any],
    lang_code: str,
    site_config: SiteConfigModel,
    # Explicit required values, not nested lookups
    slug: str,
    url_prefix: str = "default"
) -> str:
    """Generate X JSON-LD.

    Args:
        content: Language-specific content
        lang_code: Current language code
        site_config: Site configuration
        slug: URL slug (required, extracted by caller)
        url_prefix: URL prefix for this content type
    """
    # 1. Always strip trailing slash from domain
    site_domain = str(site_config.site_domain).rstrip('/')

    # 2. Always check if default language
    default_lang_code = site_config.languages[0].code
    is_default_lang = (lang_code == default_lang_code)

    # 3. Build URLs with correct prefix logic
    if is_default_lang:
        url = f"{site_domain}/{url_prefix}/{slug}/"
    else:
        url = f"{site_domain}/{lang_code}/{url_prefix}/{slug}/"

    # 4. Build JSON-LD
    json_ld = {
        "@context": "https://schema.org",
        "@type": "Thing",
        "url": url,
        "inLanguage": lang_code,
        # ... more fields
    }

    return json.dumps(json_ld, ensure_ascii=False)
```
