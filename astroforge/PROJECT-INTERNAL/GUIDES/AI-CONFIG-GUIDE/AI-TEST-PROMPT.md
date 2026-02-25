# AI Config Creation Test Prompt

> **Instructions**: Copy the content below (between the `---` markers) and provide it to an AI along with the full `docs/ai-config-creation-guide/` folder contents.

---

## Your Task

Create a complete ASTROFORGE website configuration for a **fictional language learning school** called "LinguaLearn Academy".

### Project Details

- **Project name**: `ai_test`
- **Site domain**: `https://www.lingualearn-test.com`
- **Languages**: English (en) as primary, German (de) as secondary
- **Business type**: `EducationalOrganization`

### Required Structure

Create the following files:

```
config/ai_test/
├── site_config.yaml
├── pages/
│   ├── home.yaml
│   ├── about.yaml
│   ├── faq.yaml
│   └── courses.yaml          # REQUIRED: Listing page for courses collection
└── collections/
    └── courses/
        ├── _collection.yaml
        ├── spanish-beginners.yaml
        └── french-intermediate.yaml
```

### Specific Requirements

#### 1. site_config.yaml

**CRITICAL REQUIRED FIELDS:**
- `project_name`: `ai_test`
- `site_domain`: `https://www.lingualearn-test.com`
- `site_name`: `"LinguaLearn Academy"`
- `author`: `"LinguaLearn Academy"`
- `languages`: Both en and de with code, name, og_locale
- `global_nav_links`: Entry for BOTH languages
- `astro_config_defaults`: **MUST INCLUDE** with `base_path: /` and `output_mode: static`

**Optional but recommended:**
- `site_identity`: Set type to `EducationalOrganization`
- Include contact info: email `hello@lingualearn-test.com`, phone `+1-555-100-2000`
- Include address: 123 Learning Lane, Boston, MA, 02108, USA
- `navbar_ctas`: If included, `type` MUST be `"page_id"` or `"external"` (NOT `"url"`)

#### 2. pages/home.yaml
- `page_id`: `home`
- SEO format: `seo.title` and `seo.meta_description` (nested object)
- Sections required (in this order):
  1. `hero` - Welcome message about learning languages
  2. `feature_grid` - Exactly 3 features about why choose this school
  3. `call_to_action_banner` - CTA to FAQ page (or another page that exists)
- **IMPORTANT**: All button URLs must point to pages that exist in this config

#### 3. pages/about.yaml
- `page_id`: `about`
- English slug: `about`
- German slug: `ueber-uns`
- SEO format: `seo.title` and `seo.meta_description` (nested object)
- Sections required:
  1. `breadcrumbs` - Home → About
  2. `page_header` - Title about the school
  3. `rich_text_content` - Brief school description

#### 4. pages/faq.yaml
- `page_id`: `faq`
- English slug: `faq`
- German slug: `haeufige-fragen`
- SEO format: `seo.title` and `seo.meta_description` (nested object)
- Sections required:
  1. `breadcrumbs` - Home → FAQ
  2. `page_header` - FAQ title
  3. `faq` - Exactly 3 questions about language courses

#### 5. pages/courses.yaml (REQUIRED - ADR-004)
- `page_id`: `courses_listing`
- English slug: `courses`
- German slug: `kurse`
- SEO format: `seo.title` and `seo.meta_description` (nested object)
- Sections required:
  1. `breadcrumbs` - Home → Courses
  2. `page_header` - Course listing title
  3. `rich_text_content` - Brief description

**WHY REQUIRED**: ADR-004 mandates that every collection has a listing page. Collection items at `/courses/{slug}/` require a parent page at `/courses/`.

#### 6. collections/courses/_collection.yaml
- `collection_type`: `courses`
- `schema_type`: `Course`
- `item_layout`: `collection-item` **(REQUIRED for non-blog collections)**
- `listing_page_id`: `courses_listing` **(REQUIRED - reference to listing page)**
- URL prefixes: `courses` (en), `kurse` (de)
- Breadcrumb labels for both languages

#### 7. collections/courses/spanish-beginners.yaml
- `course_id`: `spanish-beginners`
- English slug: `spanish-for-beginners`
- German slug: `spanisch-fuer-anfaenger`
- Include: title, description, price (299 EUR), duration (PT40H), course_mode
- Include: seo_title, seo_description per language

#### 8. collections/courses/french-intermediate.yaml
- `course_id`: `french-intermediate`
- English slug: `intermediate-french`
- German slug: `franzoesisch-mittelstufe`
- Include: title, description, price (399 EUR), duration (PT60H), course_mode
- Include: seo_title, seo_description per language

### Validation Checklist

Your configuration MUST pass these checks:

**site_config.yaml (CRITICAL):**
1. **REQUIRED**: `astro_config_defaults` section exists with `base_path: /` and `output_mode: static`
2. **REQUIRED**: `global_nav_links` has entry for BOTH `en` and `de`
3. **If navbar_ctas used**: `type` is `"page_id"` or `"external"` (NOT `"url"`)

**Page configs:**
4. **SEO Format**: Use `seo.title` and `seo.meta_description` (nested under `seo:` object)
5. **Syntax**: All `page_id` values use underscores (snake_case)
6. **Syntax**: All section `id` values use hyphens (kebab-case)
7. **URLs**: All internal URLs end with trailing slash `/`
8. **URLs**: All button/CTA URLs point to pages that exist in this config
9. **Translation Sync**: Both languages have identical section structure
10. **Content Parity**: FAQ has exactly 3 questions in BOTH languages
11. **Content Parity**: feature_grid has exactly 3 features in BOTH languages
12. **Slugs**: Non-home pages have translated slugs

**Collection configs:**
13. **Listing Page**: Every collection has a listing page (ADR-004)
14. **item_layout**: Non-blog collections MUST have `item_layout: collection-item`
15. **listing_page_id**: Must reference the listing page's page_id
16. **Collections**: course_id matches in both language blocks
17. **No Code Blocks**: FAQ answers contain plain text only (no backticks)

### Output Format

Provide each file as a complete YAML code block with the file path as a comment at the top:

```yaml
# config/ai_test/site_config.yaml
project_name: ai_test
...
```

Do not provide partial files or placeholders. Every file must be complete and ready to use.

---

## Verification Steps (For Human Reviewer)

After receiving the AI's output:

1. Create the folder structure: `mkdir -p config/ai_test/pages config/ai_test/collections/courses`
2. Save each YAML file to its correct location
3. Run: `just ai-check ai_test` (quick syntax validation)
4. Run: `just web ai_test` (should generate successfully)
5. Run: `just validate ai_test` (full output validation - should pass with no errors)

### Expected Output Pages

| Page | English URL | German URL |
|------|-------------|------------|
| Home | `/` | `/de/` |
| About | `/about/` | `/de/ueber-uns/` |
| FAQ | `/faq/` | `/de/haeufige-fragen/` |
| Courses Listing | `/courses/` | `/de/kurse/` |
| Spanish Course | `/courses/spanish-for-beginners/` | `/de/kurse/spanisch-fuer-anfaenger/` |
| French Course | `/courses/intermediate-french/` | `/de/kurse/franzoesisch-mittelstufe/` |

### Success Criteria

- [ ] All 8 YAML files provided and complete
- [ ] `just ai-check ai_test` passes pre-flight checks
- [ ] `just web ai_test` generates without errors
- [ ] `just validate ai_test` passes with no errors (warnings OK)
- [ ] All 12 pages exist in output (6 pages × 2 languages)
- [ ] FAQ pages contain FAQPage JSON-LD schema
- [ ] Course pages contain Course JSON-LD schema
