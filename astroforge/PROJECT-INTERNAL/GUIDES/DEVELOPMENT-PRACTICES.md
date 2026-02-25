# DEVELOPMENT-PRACTICES Document

---

**FACTORY OF ELECTRONIC UNITS AND LOGIC – TEJL d.o.o.**
Department / Sector

**Class:** 001-01/25-01
**Reference Number:** 251-01-01-25-DP (Rev. 1)
**Date:** 2026-01-19

SUBJECT: Technical Regulations on Concrete Development Practices for ASTROFORGE
Technical Annex to the MDAAI Protocol

---

## **Article 1: Purpose**

(1) These regulations establish the binding technical practices for the development, execution, and maintenance of the ASTROFORGE framework.

(2) The purpose of these regulations is to codify solutions for observed problems, prevent future regressions, and ensure the highest level of consistency, maintainability, and code quality.

(3) The provisions of these regulations are complementary to and as binding as the "Protocol on the Methodology of Development with the Assistance of Artificial Intelligence (MDAAI)" itself.

## **Article 2: Relationship to Architecture Decision Records (ADRs)**

(1) **Scope Distinction:** This document codifies the **"how"**—specific, concrete technical solutions and best practices for recurring problems. In contrast, Architecture Decision Records (ADRs), located in `PROJECT-INTERNAL/ARCHITECTURE/`, codify the **"why"**—the rationale behind significant, high-level architectural choices.

(2) **Workflow:** An ADR is created to decide on a major architectural path. Once that path is implemented, if specific, recurring technical challenges or patterns emerge, their solutions are then formalized as new articles in *this* document.

---

[**Instruction for the AI Assistant:** This document is your responsibility. In accordance with the "MDAAI Protocol," you are obliged to proactively identify recurring problems or inefficient patterns during development. When such a pattern is identified and resolved, it is your duty to formalize the solution by adding a new article to this document. Before proposing a new practice, consider if the issue is a high-level architectural choice that requires an ADR instead. Maintaining this document is key to the long-term quality and efficiency of the ASTROFORGE project.]

---

**(TEMPLATE FOR NEW ARTICLES - COPY AND FILL BELOW)**

## **Article X: [Title of the specific practice]**

(1) **Problem:**
`[A clear and concise description of the recurring technical problem, error, or inefficiency that was observed.]`

(2) **Binding Solution:**
`[A precise technical description of the mandated solution. This should be the standardized way to handle the problem going forward.]`

(3) **Implementation Procedure / Prohibition:**
`[Provide specific code examples, commands, or explicit prohibitions. For example: "PROHIBITION: Direct database calls from request handlers are forbidden." or "PROCEDURE: All API responses must be formatted using the helper function."]`

---

## **Article 3: Default Language URL Rule**

(1) **Problem:**
URLs for the default language were incorrectly generated with a language prefix (e.g., `/en/about/` instead of `/about/`), causing SEO issues and validation errors.

(2) **Binding Solution:**
Default language pages NEVER have a language prefix in URLs. Only non-default languages receive the prefix.

(3) **Implementation Procedure:**
```python
def get_page_url(lang_code: str, path: str, default_lang: str) -> str:
    """Build correct URL path for a language."""
    if lang_code == default_lang:
        return path  # No language prefix
    return f"/{lang_code}{path}"  # Add prefix for non-default
```

---

## **Article 4: Site Domain URL Safety**

(1) **Problem:**
Double slashes appeared in URLs (e.g., `https://example.com//hr/page/`) when `site_domain` ends with `/` and path starts with `/`.

(2) **Binding Solution:**
Always strip trailing slash from `site_domain` when building absolute URLs.

(3) **Implementation Procedure:**
```python
# WRONG - can cause double slashes
url = f"{site_config.site_domain}/{lang_code}/page/"

# CORRECT
site_domain = str(site_config.site_domain).rstrip('/')
url = f"{site_domain}/{lang_code}/page/"
```

---

## **Article 5: Pydantic Field Order Rule**

(1) **Problem:**
Validation errors about required fields when using Pydantic v2 models.

(2) **Binding Solution:**
In Pydantic v2, fields with defaults MUST come after required fields.

(3) **Implementation Procedure:**
```python
# WRONG - causes error
class Model(BaseModel):
    optional: str = "default"
    required: str

# CORRECT
class Model(BaseModel):
    required: str
    optional: str = "default"
```

---

## **Article 6: List Default Factory**

(1) **Problem:**
Mutable default argument warnings or shared state bugs when using `[]` as default for list fields.

(2) **Binding Solution:**
Use `Field(default_factory=list)` instead of `[]` as default.

(3) **Implementation Procedure:**
```python
# WRONG
items: list[Item] = []

# CORRECT
items: list[Item] = Field(default_factory=list)
```

---

## **Article 7: Never Edit Output Files**

(1) **Problem:**
Changes made to files in `output/` directory are lost when regenerating the site.

(2) **Binding Solution:**
All modifications must be made to source files, never to generated output.

(3) **Prohibition:**
- **NEVER** edit files in `output/<project>/`
- **ALWAYS** edit template files in `templates_astro/`
- **ALWAYS** edit styles in `config/master.css`

---

## **Article 8: Nested Config Slug Lookup**

(1) **Problem:**
Slug is `None` in generated content when collection items have slug inside language content, not at root level.

(2) **Binding Solution:**
Check both root level and language content level when looking up slugs.

(3) **Implementation Procedure:**
```python
# Author config structure:
# { "en": { "slug": "john-doe", "name": "John" }, ... }

# WRONG
slug = item.get("slug")  # Returns None!

# CORRECT
slug = item.get("slug")
if not slug:
    slug = item.get(default_lang, {}).get("slug")
```

---

## **Article 9: Validation Using Hreflang Tags**

(1) **Problem:**
Validator reports "page missing language versions" for pages that exist because it groups by URL path, not recognizing `/tags/` and `/oznake/` as the same page.

(2) **Binding Solution:**
Use hreflang tags to group pages, not URL paths.

(3) **Implementation Procedure:**
```python
# Parse hreflang from HTML
parser = HrefLangParser()
parser.feed(html_content)

# Use x-default as group key
group_key = parser.x_default
# Group all hreflang versions together
for lang, href in parser.hreflangs.items():
    page_groups[group_key][lang] = href
```

---

## **Article 10: Explicit Parameter Pattern**

(1) **Problem:**
Functions relying on nested lookups that may vary cause `None` values in critical fields.

(2) **Binding Solution:**
Pass computed values explicitly to functions rather than relying on nested lookups.

(3) **Implementation Procedure:**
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

## **Article 11: Identifier Pattern Rules**

(1) **Problem:**
Mixing up which fields use underscores vs hyphens causes validation errors.

(2) **Binding Solution:**
Follow strict separator conventions for each field type.

(3) **Implementation Procedure:**

| Field | Separator | Example |
|-------|-----------|---------|
| `page_id` | Underscore | `my_page` |
| Section `id` | Hyphen | `my-section` |
| `slug` | Hyphen | `my-page` |

---

## **Article 12: Code Blocks in Content Break JSON-LD**

(1) **Problem:**
Content containing backticks or code blocks gets serialized to JSON-LD and breaks JavaScript parsing.

(2) **Binding Solution:**
Use plain text descriptions in FAQ and content sections instead of code examples.

(3) **Prohibition:**
```yaml
# WRONG - breaks JSON-LD
- question: "How to configure?"
  answer: |
    Use this code:
    ```yaml
    config: value
    ```

# CORRECT - plain text
- question: "How to configure?"
  answer: "Add a config section to your YAML file with the required settings."
```

---

## **Article 13: Component Variant CSS Verification**

(1) **Problem:**
Documented variants have no actual CSS support, causing components to render with default styling.

(2) **Binding Solution:**
Before using a variant in YAML configs, verify it exists in `master.css`.

(3) **Implementation Procedure:**
```bash
# Check all variants for a specific component
grep -n "component-name.*data-variant" config/master.css

# Find all data-variant selectors (non-default)
grep -n "data-variant" config/master.css | grep -v "default"
```

---

## **Article 14: Precompiler Dependency Chain**

(1) **Problem:**
Blog posts referencing authors that don't exist yet cause broken links.

(2) **Binding Solution:**
Run the precompiler between creating dependent content.

(3) **Implementation Procedure:**
```bash
# 1. Create author
config/project/collections/authors/new-author.yaml

# 2. RUN PRECOMPILER - creates author page
just web project

# 3. NOW create blog post that references the author
config/project/collections/blog/post.yaml  # Uses author_slug: new-author

# 4. RUN PRECOMPILER again
just web project
```

---

## **Article 15: Section Type Union Registration**

(1) **Problem:**
New section type fails validation with "invalid discriminator" error.

(2) **Binding Solution:**
Always add new content models to the `TYPE_TO_CONTENT_MODEL_MAP` in `sections/section.py`.

(3) **Implementation Procedure:**
```python
# src_py/config_models/sections/section.py
TYPE_TO_CONTENT_MODEL_MAP = {
    # ... existing entries
    "new_section": NewSectionContentModel,  # Don't forget this!
}
```

---

**Compiled by:**
AI Assistant, System Integration Sector

**Approved by:**
Operator, Board for Standardization and Development
