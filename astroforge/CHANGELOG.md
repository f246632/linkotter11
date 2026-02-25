# ASTROFORGE Changelog

All notable changes documented by session.

---

## [Session 2026-01-15 Evening] - Visualizer Major Enhancements

### Summary
Complete overhaul of the ASTROFORGE Visualizer with Babylon.js game engine, hierarchical crystal layout, HTML-based data extraction, and improved UX.

### Added

**Hierarchical Crystal Layout:**
- Each parent node creates its own sub-crystal cluster
- Two-pass algorithm: calculates footprint sizes, then positions with separation
- `/blog/` and `/tags/` clusters no longer overlap
- Children spread below parents in Fibonacci spiral pattern

**HTML Data Extraction:**
- `SectionExtractor` class scans rendered HTML for `<section>` elements
- `scan_output_html()` function extracts both links and sections
- Section types inferred from class names and data attributes
- Accurate section counts from actual rendered pages (62 sections found)

**Interlink Visualization:**
- All `<a href>` links extracted from rendered HTML (213 interlinks found)
- Hierarchy links shown at 50% opacity
- Interlinks shown at 12% opacity (toggleable)
- Legend panel explains link types

**UI Improvements:**
- Babylon.js game engine with ArcRotateCamera for smooth table-top viewing
- Unified cyan color scheme (no depth-based colors)
- Multi-layer node spheres with inner core, outer glow, orbital rings
- Ring animation stops when node is selected
- Section click-to-scroll in iframe preview
- Glassmorphism panels with blur effects

### Changed

- Replaced Three.js/force-graph with Babylon.js for better camera control
- Sections now extracted from HTML instead of YAML configs
- Layout algorithm completely rewritten for hierarchical clustering

### Files Modified
- `src_py/visualizer/static/index.html` - Complete UI rewrite with Babylon.js
- `src_py/visualizer/data_extractor.py` - Added HTML scanning for sections and links
- `src_py/visualizer/server.py` - Pass output_dir for HTML extraction

### Visualizer Stats (fitness-coach)
- 27 pages
- 26 hierarchy links
- 213 interlinks
- 62 HTML sections extracted
- 3 max depth

---

## [Session 2026-01-15] - ADR-005 Draft Links & JSON-LD Fixes

### Summary
Implemented draft links pattern (ADR-005) to handle links to unpublished resources, fixed JSON-LD validation errors for array syntax, and resolved broken link issues.

### Added

**New ADR**:
- `docs/adr/ADR-005-draft-links.md`: Draft Links Pattern
  - Links with `is_draft: true` redirect to homepage instead of 404
  - Allows keeping link configs in place for future resources
  - Prevents broken link validation errors

**New Properties**:
- `is_draft` property added to `ButtonModel` in `common.py`
- `is_draft` property added to `LeadMagnetSectionModel` in `collections.py`
- `is_draft` property added to `BlogPostCtaSectionModel` in `collections.py`

### Fixed

**JSON-LD Validation**:
- Updated `structured_data_validator.py` to handle JSON-LD arrays `[{...}, {...}]`
- Previously only validated single objects, now iterates through array items

**Templates**:
- `lead-magnet.astro.j2`: Added `is_draft` and `lang` props, redirects to homepage when draft
- `button.astro.j2`: Added `is_draft` and `lang` props with homepage redirect
- `call-to-action-banner.astro.j2`: Now accepts both button object and individual props
- `blog-post.astro.j2`: Fixed Jinja2/Astro syntax conflict with CTA button object

**Content**:
- Fixed `/en/programs/` → `/programs/` URL in blog post (default lang has no prefix)
- Added `is_draft: true` to lead_magnet in compound exercises blog post

### Validation Results
- **fitness-coach**: 0 errors, 1591 passed, 39 warnings (schema type warnings only)
- All blog posts now generating correctly (6 posts × 2 languages = 12 pages)

### Files Modified
- `docs/adr/ADR-005-draft-links.md` (new)
- `src_py/config_models/common.py`
- `src_py/config_models/collections.py`
- `scripts/validators/structured_data_validator.py`
- `templates_astro/src/components/sections/lead-magnet.astro.j2`
- `templates_astro/src/components/sections/call-to-action-banner.astro.j2`
- `templates_astro/src/components/ui/button.astro.j2`
- `templates_astro/src/pages/blog-post.astro.j2`
- `config/fitness-coach/collections/blog/5-compound-exercises-for-beginners.yaml`
- `config/fitness-coach/collections/blog/new-online-coaching-program.yaml`

---

## [Session 2026-01-14-E2] - Documentation Update & Variant Audit Wrap-up

### Summary
Comprehensive documentation update to align all component variant information with actual CSS support. Created authoritative variant reference and updated all related docs.

### Added

**New Documentation**:
- `docs/ai-guide/COMPONENT-VARIANTS.md`: Authoritative quick reference for CSS variants
  - Lists all components with multiple CSS variants
  - Lists components with default-only styling
  - Includes instructions for auditing and adding new variants

### Updated

**Component Catalog** (`docs/ai-guide/COMPONENT-CATALOG.md`):
- Updated all 25+ component entries with correct CSS-supported variants
- Added notes linking to COMPONENT-VARIANTS.md
- Fixed incorrect variant lists that claimed non-existent CSS

**Component Registry** (`.claude/memory/component-registry.md`):
- Updated all variant listings to show CSS-supported variants only
- Added "(CSS-supported)" labels and references to variant docs
- Synced with Component Catalog for consistency

**Learned Patterns** (`.claude/memory/learned-patterns.md`):
- Added "CSS Variant Audit Patterns" section
- Documented how to check for CSS variants
- Added component variant reference table

### Key Documentation Files Updated
- `docs/ai-guide/COMPONENT-VARIANTS.md` (new)
- `docs/ai-guide/COMPONENT-CATALOG.md`
- `.claude/memory/component-registry.md`
- `.claude/memory/learned-patterns.md`

### Session Handoff Notes
- All component documentation now accurately reflects CSS variant support
- Variants listed in docs match `master.css` data-variant selectors
- Use COMPONENT-VARIANTS.md as single source of truth for variant information

---

## [Session 2026-01-14-E] - Fix Component Showcase Variants

### Summary
Fixed the component showcase demo site by auditing all CSS variants in `master.css` and updating showcase pages to only use variants that actually have styling defined. Removed fake variants that appeared identical due to missing CSS.

### Problems Fixed
1. **Fake variants**: Many components claimed multiple variants in showcase but looked identical (no CSS defined)
2. **Inconsistent variant names**: Some variant names in configs didn't match CSS selectors (e.g., `scrolling` vs `scroll`)
3. **Missing variant documentation**: No clear documentation of which variants exist per component

### Changes Made

**Component Variant Audit Results**:

| Component | Variants with CSS |
|-----------|-------------------|
| Hero | default, split, minimal |
| Page Header | default, aligned-left |
| Feature Grid | default, list |
| Testimonials | default, bubble |
| Pricing | default, comparison |
| Service Grid | default, list |
| Blog Listing | default, list |
| Menu Display | default, grid |
| Portfolio | default, masonry |
| Breadcrumbs | default, minimal, with-home-icon |
| Stats Counter | default, highlight, cards |
| Timeline | default, alternating |
| Intro Section | default, split, split-reverse |
| Hours Display | default, detailed |
| Social Links | default, buttons, icons-only |
| Logo Cloud | default, scroll |
| Related Pages | default, footer, sidebar, product |
| Lead Magnet | default, minimal, highlight, sidebar |

**Components with NO variant CSS** (only default styling):
- FAQ, Contact Form, Contact Details, Rich Text, Tabs, Accordion
- Newsletter Signup, Video Embed, Team Showcase, Image Gallery, Class Schedule

### Files Modified
- `config/component-showcase/pages/content-sections.yaml` - Removed fake variants (prose, narrow, simple, bordered, pills)
- `config/component-showcase/pages/media-sections.yaml` - Fixed logo cloud variant (scrolling → scroll)
- `config/component-showcase/pages/interactive-sections.yaml` - Fixed pricing (compact → comparison), lead magnet variants
- `config/component-showcase/pages/business-sections.yaml` - Fixed stats (large/minimal → highlight/cards), timeline, hours, testimonials
- `config/component-showcase/pages/industry-sections.yaml` - Removed fake variants for menu, services

### Key Learnings
1. **Headless UI pattern**: Components use `data-variant` attribute, CSS provides styling
2. **CSS audit essential**: Before claiming variants, verify CSS exists in `master.css`
3. **Document variants**: Each component should document available variants in config comments

---

## [Session 2026-01-14-D] - Component Showcase Demo Site & AI Validation Tools

### Summary
Created a comprehensive component showcase demo site demonstrating all 33+ components. Added critical syntax documentation and AI pre-flight validation tools to prevent common config errors.

### Added

**Component Showcase Demo Site** (`config/component-showcase/`):
- `site_config.yaml`: Single-language (EN) demo site configuration
- 7 showcase pages demonstrating all components:
  - `index.yaml`: Home page with hero, intro, features, stats
  - `components.yaml`: Component library overview with navigation
  - `content-sections.yaml`: Rich text, FAQ, accordion, tabs, related pages
  - `media-sections.yaml`: Image gallery, video embed, logo cloud
  - `interactive-sections.yaml`: Pricing table, contact form, newsletter, lead magnet
  - `business-sections.yaml`: Team, stats, timeline, hours, testimonials, social
  - `industry-sections.yaml`: Menu display, class schedule, portfolio, blog listing, services

**AI Documentation** (`docs/ai-guide/`):
- `SYNTAX-RULES.md`: Critical syntax rules for AI agents including:
  - `page_id` pattern: `^[a-z0-9_]+$` (underscores only)
  - Section `id` pattern: `^[a-z0-9]+(?:-[a-z0-9]+)*$` (kebab-case)
  - URL trailing slash requirements
  - Content text rules (avoid code blocks in JSON-LD content)
  - YAML formatting best practices

**AI Pre-flight Validation Script** (`scripts/ai_preflight_check.py`):
- Quick syntax validation for AI-generated configs
- Checks `page_id` and section `id` patterns
- Detects dangerous content patterns (backticks, code blocks)
- Validates URL trailing slashes
- Run with: `just ai-check <project-name>`

**New Just Command**:
- `just ai-check <project>`: Run AI pre-flight config validation

### Updated

**Gotchas Documentation** (`.claude/context/gotchas.md`):
- Added #24: Hyphen in page_id
- Added #25: Underscore in Section ID
- Added #26: Code Blocks in FAQ/Content Break JSON-LD
- Added #27: Special Characters in Content
- Added #28: Not Running Pre-flight Check
- Added #29: Identifier Pattern Confusion

**AI Guide** (`docs/ai-guide/README.md`):
- Added reference to SYNTAX-RULES.md at top of document
- Updated Document Index with new SYNTAX-RULES.md entry
- Added AI Validation Commands section

### Key Learnings

1. **page_id vs section id**: Different identifier patterns:
   - `page_id`: underscores (`my_page`)
   - `id`: hyphens (`my-section`)

2. **JSON-LD serialization**: Content with backticks or code blocks breaks when serialized to JSON-LD structured data

3. **Validation workflow**: AI agents should run `just ai-check` before full validation

### Files Created
- `config/component-showcase/site_config.yaml`
- `config/component-showcase/pages/index.yaml`
- `config/component-showcase/pages/components.yaml`
- `config/component-showcase/pages/content-sections.yaml`
- `config/component-showcase/pages/media-sections.yaml`
- `config/component-showcase/pages/interactive-sections.yaml`
- `config/component-showcase/pages/business-sections.yaml`
- `config/component-showcase/pages/industry-sections.yaml`
- `docs/ai-guide/SYNTAX-RULES.md`
- `scripts/ai_preflight_check.py`

### Files Modified
- `.claude/context/gotchas.md` (added gotchas #24-29)
- `docs/ai-guide/README.md` (added syntax rules reference)
- `justfile` (added ai-check command)

---

## [Session 2026-01-14-C] - Tag Pages, Author Pages & Validation Improvements

### Summary
Comprehensive fix for tag pages, author pages, and validation system improvements. Fixed default language URL prefix issues, improved JSON-LD generation consistency, and enhanced validation to properly handle translated slugs.

### Problems Fixed
1. **Tag page URLs**: Default language (EN) tag pages incorrectly had `/en/` prefix (e.g., `/en/tags/...` instead of `/tags/...`)
2. **Tag page SEO**: Canonicals, alternates, hreflang, and x-default were incorrect or missing
3. **Tag page language switcher**: Wasn't navigating to translated tag pages
4. **Tag page structured data**: Missing JSON-LD
5. **Author pages not generating**: Slug extraction was failing for nested config structure
6. **Double slashes in JSON-LD URLs**: URLs like `https://domain.com//hr/page/`
7. **Validation false positives**: Pages with translated slugs were flagged as missing translations

### Added

**New Validation Checks** (`scripts/validators/output_validator.py`):
- `_validate_default_language_prefix()`: Catches `/en/` prefix on default language pages
- `_validate_hreflang_correctness()`: Ensures hreflang tags point to actual pages, not homepage
- `_validate_language_switcher_same_content()`: Validates switcher links to same content
- `_validate_internal_links()`: Detects broken internal links (404s)

**Improved Page Existence Validation**:
- Now uses hreflang tags to group translated pages together
- Properly handles translated slugs (e.g., `/tags/` vs `/hr/oznake/`)
- Added `_url_to_path()` helper for URL normalization

### Fixed

**Tag Page Generation** (`src_py/generator/main.py`):
- Default language tags now at `/tags/...` (no prefix)
- Non-default languages at `/{lang}/{tags_prefix}/...`
- Pre-computed `alternate_urls`, `canonical_url`, `x_default_href`
- Added `generate_tags_index_json_ld()` and `generate_tag_archive_json_ld()` functions

**Author Page Generation**:
- Fixed slug extraction from nested config structure
- Now checks `item.get('slug')` then falls back to `item.get(default_lang, {}).get('slug')`
- Fixed `generate_author_json_ld()` to accept explicit `author_slug` parameter

**JSON-LD URL Consistency**:
- All JSON-LD functions now use `site_domain.rstrip('/')` to prevent double slashes
- `generate_blog_post_json_ld()`: Fixed author URL and fallback post URL for default language
- `generate_category_json_ld()`: Fixed post URLs for default language
- `generate_breadcrumb_json_ld()`: Added `.rstrip('/')` at function start

**Template Updates**:
- `templates_astro/src/pages/tags-index.astro.j2`: Added SEO props and `getTagUrl()` helper
- `templates_astro/src/pages/tag-archive.astro.j2`: Added SEO props and URL helpers
- `templates_astro/src/pages/author-page.astro.j2`: Added SEO props
- `templates_astro/src/layouts/blog-post-layout.astro.j2`: Added `getAuthorUrl()` and `getTagUrl()` helpers

### Files Modified

**Generator**:
- `src_py/generator/main.py` - Tag/author page generation, JSON-LD fixes

**Templates**:
- `templates_astro/src/pages/tags-index.astro.j2` - SEO props
- `templates_astro/src/pages/tag-archive.astro.j2` - SEO props
- `templates_astro/src/pages/author-page.astro.j2` - SEO props
- `templates_astro/src/layouts/blog-post-layout.astro.j2` - URL helper functions

**Validation**:
- `scripts/validators/output_validator.py` - New validation methods and hreflang-based page grouping

### Key Patterns Learned

1. **Default Language URL Rule**: Default language pages NEVER have a language prefix in URLs
2. **Site Domain Safety**: Always use `.rstrip('/')` when building URLs with `site_config.site_domain`
3. **Explicit Parameters**: Pass computed values (like slugs) explicitly to functions rather than relying on nested lookups
4. **Hreflang-Based Grouping**: Use hreflang tags as the source of truth for page equivalence across languages

### Verification

```bash
# Tag pages have correct URLs
# EN: /tags/nutrition/ (no /en/ prefix)
# HR: /hr/oznake/prehrana/

# Validation passes
just validate
# Should show: "Validated 28 page groups across 2 languages"
```

---

## [Session 2026-01-14-B] - Language Switcher & Hreflang Fix

### Summary
Critical SEO fix for language switcher navigation and hreflang/canonical tag generation. The framework now correctly generates translated slugs for all page types.

### Problem Fixed
- Language switcher was navigating to wrong pages when switching languages on blog posts
- Hreflang tags were using the same URL path for all languages instead of translated slugs
- Canonical URLs were sometimes malformed with double slashes

### Added

**Pre-computed Alternate URLs** (`src_py/generator/main.py`):
- Blog posts: Computes all language URLs with translated slugs before generation
- Category pages: Same treatment for category archive pages
- Blog listing pages: Handles paginated listing pages with translated prefixes
- Each page type now receives `alternate_urls`, `canonical_url`, `x_default_href`

**Template Support**:
- `blog-post-layout.astro.j2`: Accepts pre-computed SEO URLs as props
- `blog-category.astro.j2`: Passes alternate URLs to BaseLayout
- `blog-listing.astro.j2`: Passes alternate URLs to BaseLayout
- `base-layout.astro.j2`: Accepts and uses pre-computed URLs when available
- `header.astro.j2`: Passes `alternateUrls` to language switcher
- `language-switcher.astro.j2`: Uses pre-computed URLs for blog posts

### Fixed

**URL Construction**:
- Fixed double slash issue in canonical/hreflang URLs
- Added `.rstrip('/')` to site_domain when building absolute URLs
- Ensured consistent URL formatting across all page types

### Documentation

**CLAUDE.md Updates**:
- Added new "SEO Requirements: Canonical URLs and Hreflang Tags" section
- Documented canonical URL rules (self-referential, correct slugs)
- Documented hreflang tag rules (all languages, x-default, bidirectional)
- Documented language switcher requirements
- Documented implementation architecture
- Added verification commands for checking generated HTML
- Added Critical Rule #9 about canonical/hreflang being mandatory

### Files Modified

- `src_py/generator/main.py` - Added alternate URL computation for all collection pages
- `templates_astro/src/layouts/blog-post-layout.astro.j2` - Accept/use pre-computed URLs
- `templates_astro/src/layouts/base-layout.astro.j2` - Accept/use pre-computed URLs
- `templates_astro/src/pages/blog-post.astro.j2` - Pass alternate URLs to layout
- `templates_astro/src/pages/blog-category.astro.j2` - Pass alternate URLs to layout
- `templates_astro/src/pages/blog-listing.astro.j2` - Pass alternate URLs to layout
- `templates_astro/src/components/header.astro.j2` - Accept/pass alternateUrls prop
- `templates_astro/src/components/ui/language-switcher.astro.j2` - Use alternateUrls when available
- `.claude/CLAUDE.md` - Added SEO Requirements documentation

### Verification

Example of correct output for English blog post:
```html
<link rel="canonical" href="https://www.ironwolffitness.com/blog/training/5-compound-exercises-for-beginners/">
<link rel="alternate" hreflang="en" href="https://www.ironwolffitness.com/blog/training/5-compound-exercises-for-beginners/">
<link rel="alternate" hreflang="hr" href="https://www.ironwolffitness.com/hr/blog/trening/5-osnovnih-slozenih-vjezbi-za-pocetnike/">
<link rel="alternate" hreflang="x-default" href="https://www.ironwolffitness.com/blog/training/5-compound-exercises-for-beginners/">
```

---

## [Session 2026-01-14] - Translated URLs, Category Hierarchy & Breadcrumbs

### Summary
Major collections system overhaul implementing fully translated URL paths, category-based blog hierarchy, and breadcrumb navigation with Schema.org structured data.

### Documentation Updates

**AI Guide** (`docs/ai-guide/README.md`):
- Added new "Collections & Blog" section with comprehensive documentation
- Updated Table of Contents (now 10 sections)
- Added "Multilingual URL Translation" subsection under URL Conventions
- Documented `_collection.yaml` structure with full examples
- Documented blog post per-language slug configuration
- Added URL structure examples table
- Documented auto-generated breadcrumbs
- Added structured data reference table

**Component Catalog** (`docs/ai-guide/COMPONENT-CATALOG.md`):
- Added Blog Category as auto-generated component
- Added Tag Archive as auto-generated component
- Added Author Page as auto-generated component
- Documented generated URLs, features, and configuration references

### Added

**Translated URL System** (`src_py/config_models/collections.py`):
- `UrlConfigLangModel` - Per-language URL configuration
- `CategoryConfigModel` - Category with per-language names/slugs
- `BreadcrumbLabelsLangModel` - Per-language breadcrumb labels
- Helper methods on `CollectionConfigModel`:
  - `get_url_prefix()` - Get blog prefix per language
  - `get_tags_prefix()` - Get tags prefix per language (`tags` → `oznake`)
  - `get_author_prefix()` - Get author prefix per language (`author` → `autor`)
  - `get_category_slug()` - Get translated category slug
  - `get_category_info()` - Get category name/slug/description
  - `get_pagination_slug()` - Get translated pagination pattern

**Category Hierarchy**:
- Blog posts now organized under categories: `/blog/category/post-slug/`
- Category pages generated with ItemList schema
- Per-language category slugs: `training` → `trening`, `news` → `vijesti`

**Breadcrumbs Component** (`templates_astro/src/components/sections/breadcrumbs.astro.j2`):
- Updated to support new props (`breadcrumbs`, `jsonLd`)
- Schema.org BreadcrumbList microdata
- Backwards compatible with legacy `items` prop

**Category Page Template** (`templates_astro/src/pages/blog-category.astro.j2`):
- Category header with name, description, count
- Posts grid with proper category URLs
- Breadcrumbs with BreadcrumbList schema

**Generator Updates** (`src_py/generator/main.py`):
- `generate_breadcrumb_json_ld()` - BreadcrumbList schema generation
- `generate_category_json_ld()` - CollectionPage + ItemList schema
- Enhanced `generate_blog_post_json_ld()` with category info
- Full category page generation loop
- Translated URL path generation for all collection pages

**CSS Styles** (`config/master.css`):
- Blog category page styles
- Iron Wolf theme variant for category pages

### Changed

**Blog Post Configuration**:
- Posts now have `category_id` at root level (references `_collection.yaml`)
- Per-language `slug` inside `en:` and `hr:` blocks
- Updated all 3 sample blog posts with translated slugs

**Collection Config** (`config/fitness-coach/collections/blog/_collection.yaml`):
- Added `url_config` with per-language prefixes:
  - `tags_prefix`: `tags` (EN) / `oznake` (HR)
  - `author_prefix`: `author` (EN) / `autor` (HR)
  - `category_slugs`: translated category URLs
- Added `categories` list with 5 categories
- Added `breadcrumb_labels` per language
- Added per-language `pagination.slug_pattern`

**Templates Updated**:
- `blog-post.astro.j2` - Added URL prefixes, category info, breadcrumbs
- `blog-post-layout.astro.j2` - Uses translated tag/author links, breadcrumbs
- `blog-listing.astro.j2` - Added breadcrumbs, category-aware post URLs
- `tags-index.astro.j2` - Uses translated tags prefix
- `tag-archive.astro.j2` - Uses translated tags/blog prefix
- `author-page.astro.j2` - Uses translated author prefix, breadcrumbs

### URL Structure Generated

**English:**
- `/en/blog/` - Blog listing
- `/en/blog/training/` - Training category
- `/en/blog/training/5-compound-exercises-for-beginners/` - Post
- `/en/tags/` - Tags index
- `/en/tags/strength-training/` - Tag archive
- `/en/author/marko-kovacevic/` - Author page

**Croatian (fully translated):**
- `/hr/blog/` - Blog listing
- `/hr/blog/trening/` - Training category (translated!)
- `/hr/blog/trening/5-osnovnih-slozenih-vjezbi-za-pocetnike/` - Post (translated!)
- `/hr/oznake/` - Tags index (translated!)
- `/hr/oznake/trening-snage/` - Tag archive (translated!)
- `/hr/autor/marko-kovacevic/` - Author page (translated!)

### Files Added
- `templates_astro/src/pages/blog-category.astro.j2`

### Files Modified
- `src_py/config_models/collections.py` - New URL config models
- `src_py/generator/main.py` - Full rewrite of collection processing
- `config/fitness-coach/collections/blog/_collection.yaml` - URL config
- `config/fitness-coach/collections/blog/5-compound-exercises-for-beginners.yaml`
- `config/fitness-coach/collections/blog/nutrition-myths-debunked.yaml`
- `config/fitness-coach/collections/blog/new-online-coaching-program.yaml`
- `templates_astro/src/components/sections/breadcrumbs.astro.j2`
- `templates_astro/src/pages/blog-post.astro.j2`
- `templates_astro/src/layouts/blog-post-layout.astro.j2`
- `templates_astro/src/pages/blog-listing.astro.j2`
- `templates_astro/src/pages/tags-index.astro.j2`
- `templates_astro/src/pages/tag-archive.astro.j2`
- `templates_astro/src/pages/author-page.astro.j2`
- `config/master.css` - Category page styles

### Verification
- [x] `just web` generates successfully (57 pages)
- [x] Translated URLs working correctly
- [x] Category hierarchy working
- [x] Breadcrumbs with Schema.org markup
- [x] Blog posts with CTA and lead magnet sections

### Build Output
57 pages generated including:
- 3 blog posts (EN + HR = 6 pages)
- 10 category pages (5 EN + 5 HR)
- 2 blog listing pages (EN + HR)
- 2 author pages (EN + HR)
- 26 tag pages (13 EN + 13 HR)
- 2 tags index pages (EN + HR)
- Plus all regular pages

---

## [Session 2026-01-13-G] - URL Conventions, Blog Fix & FAQ Expansion

### Summary
Added trailing slash URL convention to AI guide, fixed blog article links to be optional, and added FAQ sections to about page for comprehensive structured data.

### Added

**URL Conventions Documentation** (`docs/ai-guide/README.md`):
- Added "Trailing Slash URLs" as 5th key principle
- Added detailed URL Conventions section with examples
- Documents correct and incorrect URL formats
- Covers anchor link format

**FAQ Sections** (`config/fitness-coach/pages/about.yaml`):
- Added comprehensive FAQ section with 5 questions (English)
- Added FAQ section with 3 questions (Croatian)
- All FAQ sections generate FAQPage structured data

### Fixed

**Blog Listing Component**:
- Made blog post links optional (only render if `url` field exists)
- Added "Read Article →" link that only appears when URL is set
- Blog posts without URLs now display as non-clickable cards
- Added `url` and `is_featured` fields to BlogPostCardModel

**Sample Config URLs**:
- Fixed `/hr` to `/hr/` in sample-configs/pages/contact.yaml
- Fixed `/hr` to `/hr/` in sample-configs/pages/services.yaml

### Files Modified
- `docs/ai-guide/README.md` - Added URL conventions
- `docs/ai-guide/sample-configs/pages/contact.yaml` - Fixed trailing slash
- `docs/ai-guide/sample-configs/pages/services.yaml` - Fixed trailing slash
- `templates_astro/src/components/sections/blog-listing.astro.j2` - Optional links
- `src_py/config_models/sections.py` - Added url/is_featured to BlogPostCardModel
- `config/master.css` - Added .blog-read-more CSS
- `config/fitness-coach/pages/about.yaml` - Added FAQ sections

---

## [Session 2026-01-13-F] - CSS Polish & Structured Data Fix

### Summary
Fixed critical CSS styling issues for multiple components and resolved JSON-LD structured data injection. Added comprehensive base CSS for factory-default appearance. The fitness showcase website now displays properly styled components and generates full Schema.org structured data.

### Fixed

**Structured Data Injection Bug**:
- Fixed `base-layout.astro.j2` - JSON-LD was not being passed to named slot "head" in BaseHead
- Added `<Fragment slot="head">` wrapper to correctly inject JSON-LD into head section
- All pages now include comprehensive Schema.org structured data

**Local Development Support**:
- Updated `src_py/generator/main.py` to detect Docker vs local environment
- Generator now works locally when Docker daemon is not running
- Output paths dynamically set based on environment

### Added

**Base CSS for P1 Components** (`config/master.css`):

1. **Stats Counter Section** - Complete styling with:
   - Grid layout (2 columns mobile, 4 desktop)
   - Large stat values with prefix/suffix support
   - Uppercase labels
   - "highlight" variant with primary color background
   - "cards" variant with card-based layout

2. **Timeline Section** - Professional timeline styling:
   - Vertical line with positioned markers
   - Dot or icon markers
   - Content cards with left border accent
   - Date badges
   - "alternating" variant for desktop

3. **Intro Section** - Split content/media layout:
   - "split" and "split-reverse" variants
   - Responsive grid (stacks on mobile)
   - Subtitle styling with accent color
   - Video embed wrapper
   - Image shadows

4. **Hours Display Section** - Business hours styling:
   - Open/closed status indicator with pulse animation
   - Definition list layout
   - Closed days highlighted
   - Note styling

5. **Social Links Section** - Icon-based social links:
   - Circle icon buttons
   - Hover effects with lift animation
   - "buttons" variant with labels
   - "icons-only" variant

6. **Logo Cloud Section** - Client/partner logos:
   - Flex wrap grid
   - Grayscale to color hover effect
   - Title styling

7. **Video Embed Section** - Responsive video player:
   - 16:9 aspect ratio wrapper
   - Caption support

**Blog Page** (`config/fitness-coach/pages/blog.yaml`):
- Complete blog listing page with 6 sample articles
- Categories: Training, Nutrition, Recovery, Transformations
- Full BlogPosting structured data per article
- Author information with slug
- Reading time, tags, and featured flags

### Changed

**Site Configuration** (`config/fitness-coach/site_config.yaml`):
- Updated `social_profiles` to use correct field names:
  - `twitter_username` instead of `twitter_url`
  - `instagram_username` instead of `instagram_url`
  - `youtube_channel_url` instead of `youtube_url`
- Enhanced `site_identity` with:
  - `legal_name` field
  - `aggregateRating` (4.9 stars, 127 reviews)
  - `hasOfferCatalog` with Service/Offer schemas
  - `openingHoursSpecification` array
  - `addressRegion` (CA) added to address

### Files Modified
- `config/master.css` - Added ~400 lines of base CSS
- `config/fitness-coach/site_config.yaml` - Enhanced structured data
- `config/fitness-coach/pages/about.yaml` - Added Person structured data
- `templates_astro/src/layouts/base-layout.astro.j2` - Fixed slot injection
- `src_py/generator/main.py` - Local development support

### Files Added
- `config/fitness-coach/pages/blog.yaml` - Complete blog page

### Structured Data Generated
The site now generates comprehensive Schema.org structured data:
- **WebPage** on every page
- **HealthAndBeautyBusiness** with full organization details
- **BreadcrumbList** navigation
- **ItemList** for services
- **FAQPage** for FAQ sections
- **Blog/BlogPosting** for blog content
- **Person** for coach profile
- **Service/Offer** for pricing

---

## [Session 2026-01-13-E] - AI Guide Documentation

### Summary
Created comprehensive AI guide documentation with component catalog and sample configurations for AI agents to understand and use the framework.

### Added

**AI Guide** (`docs/ai-guide/`):
- `README.md` - Complete framework overview and usage guide
  - Framework architecture explanation
  - Site configuration documentation
  - Page configuration patterns
  - Multilingual support guide
  - SEO & structured data overview
  - Common patterns (landing, services, contact pages)
  - Troubleshooting section

- `COMPONENT-CATALOG.md` - Single source of truth for all components
  - Quick reference table with all 20+ components
  - Detailed documentation for each component
  - YAML examples for every component
  - Variant options listed
  - Schema.org mappings documented
  - Status tracking (implemented/planned)

- `sample-configs/` - Complete working example site
  - `site_config.yaml` - Full site configuration example
  - `pages/home.yaml` - Homepage with hero, stats, testimonials
  - `pages/services.yaml` - Services page with pricing table
  - `pages/contact.yaml` - Contact page with form, hours, FAQ
  - `README.md` - Usage instructions

### Changed

**`.claude/CLAUDE.md`**:
- Added "Mandatory Documentation Updates" section
- Added requirement to update Component Catalog at end of every session
- Added requirement to sync Component Registry with Catalog
- Added AI Guide to Key File Locations table
- Added links to AI Guide and Component Catalog

### Files Added
- `docs/ai-guide/README.md`
- `docs/ai-guide/COMPONENT-CATALOG.md`
- `docs/ai-guide/sample-configs/README.md`
- `docs/ai-guide/sample-configs/site_config.yaml`
- `docs/ai-guide/sample-configs/pages/home.yaml`
- `docs/ai-guide/sample-configs/pages/services.yaml`
- `docs/ai-guide/sample-configs/pages/contact.yaml`

### Files Modified
- `.claude/CLAUDE.md` - Added documentation requirements
- `.claude/logs/CHANGELOG.md` - This entry

### Purpose
This documentation enables AI agents to:
1. Understand the framework architecture
2. Create any type of website via YAML configs
3. Reference all available components in one place
4. Use working examples as starting templates

---

## [Session 2026-01-13-D] - Header, Footer & P1 Components

### Summary
Implemented header, footer (remaining P0), and 11 P1 components: stats-counter, intro-section, timeline, accordion, tabs, logo-cloud, image-gallery, video-embed, newsletter-signup, hours-display, and social-links.

### Added

**New Pydantic Models** (`src_py/config_models/sections.py`):
- `NavItemModel` - Navigation menu item with children (dropdowns)
- `HeaderSectionContentModel` - Site header with nav, language switcher, CTA
- `FooterLinkGroupModel` - Group of footer links
- `SocialLinkModel` - Social media link
- `FooterSectionContentModel` - Site footer with columns and social
- `StatItemModel` - Statistic with prefix/suffix
- `StatsCounterSectionContentModel` - Stats counter section
- `IntroSectionContentModel` - Intro section with media
- `TimelineItemModel` - Timeline event
- `TimelineSectionContentModel` - Timeline section
- `AccordionItemModel` - Accordion item
- `AccordionSectionContentModel` - Accordion section
- `TabItemModel` - Tab content
- `TabsSectionContentModel` - Tabs section
- `LogoItemModel` - Logo in cloud
- `LogoCloudSectionContentModel` - Logo cloud section
- `GalleryImageModel` - Gallery image
- `ImageGallerySectionContentModel` - Image gallery section
- `VideoEmbedSectionContentModel` - Video embed section
- `NewsletterSignupSectionContentModel` - Newsletter signup section
- `BusinessHoursModel` - Business hours entry
- `HoursDisplaySectionContentModel` - Hours display section
- `SocialLinksSectionContentModel` - Social links section

**New Astro Templates** (`templates_astro/src/components/sections/`):
- `header.astro.j2` - Site header with mobile menu, dropdowns, language switcher
- `footer.astro.j2` - Site footer with columns, social icons, newsletter
- `stats-counter.astro.j2` - Animated statistics with count-up
- `intro-section.astro.j2` - Introduction with image/video support
- `timeline.astro.j2` - Vertical/horizontal timeline
- `accordion.astro.j2` - Expandable accordion with keyboard support
- `tabs.astro.j2` - Tabbed content with keyboard navigation
- `logo-cloud.astro.j2` - Client/partner logos grid
- `image-gallery.astro.j2` - Gallery with lightbox
- `video-embed.astro.j2` - YouTube/Vimeo/direct video embed
- `newsletter-signup.astro.j2` - Email signup form
- `hours-display.astro.j2` - Business hours with open/closed status
- `social-links.astro.j2` - Social media icons with platform-specific SVGs

### Changed

**`src_py/config_models/sections.py`**:
- Added 23 new Pydantic models for header, footer, and P1 components
- Extended `SectionContentType` union with all new models
- Extended `type_to_content_model_map` with all new type mappings

**`.claude/memory/component-registry.md`**:
- Updated 13 components from `planned-p0/p1` to `implemented`
- Added Files section with component and model paths for each

### Files Modified
- `src_py/config_models/sections.py` - Added 23 new models, 13 new mappings
- 13 new template files in `templates_astro/src/components/sections/`
- `.claude/memory/component-registry.md` - Updated 13 component statuses

### Component Summary
| Component | Status | Features |
|-----------|--------|----------|
| header | P0 → implemented | Desktop nav, mobile menu, dropdowns, language switcher |
| footer | P0 → implemented | Multi-column, social icons, newsletter |
| stats-counter | P1 → implemented | Count-up animation, prefix/suffix |
| intro-section | P1 → implemented | Image/video support, CTA |
| timeline | P1 → implemented | Vertical/alternating variants |
| accordion | P1 → implemented | Single/multi-expand, keyboard |
| tabs | P1 → implemented | Keyboard navigation, icons |
| logo-cloud | P1 → implemented | Grid/slider variants |
| image-gallery | P1 → implemented | Lightbox, keyboard navigation |
| video-embed | P1 → implemented | YouTube/Vimeo/direct |
| newsletter-signup | P1 → implemented | Form with success states |
| hours-display | P1 → implemented | Open/closed status |
| social-links | P1 → implemented | Platform-specific icons |

### Next Steps
- Add structured data generation for header/footer in `data_preparer.py`
- Create example YAML configs for new components
- Test all new components with `just web`
- Implement remaining P1 components (reviews-section, booking-form, etc.)

---

## [Session 2026-01-13-C] - P0 Component Implementation

### Summary
Implemented all 7 P0 components from TASK-050: Universal Component Library - the core components needed by most website types.

### Added

**New Pydantic Models** (`src_py/config_models/sections.py`):
- `PricingFeatureModel` - Feature with included/excluded status
- `PricingTierModel` - Pricing tier with monthly/yearly pricing
- `BillingToggleModel` - Monthly/yearly toggle configuration
- `PricingTableSectionContentModel` - Full pricing table section
- `ServicePriceModel` - Service price with unit
- `ServiceItemModel` - Individual service item
- `ServiceGridSectionContentModel` - Services grid section
- `BlogAuthorModel` - Blog post author
- `BlogPostCardModel` - Blog post for listings
- `BlogListingSectionContentModel` - Blog listing section
- `MenuItemModel` - Restaurant menu item
- `MenuCategoryModel` - Menu category with items
- `MenuDisplaySectionContentModel` - Restaurant menu section
- `InstructorModel` - Class instructor
- `ClassModel` - Scheduled class
- `ClassScheduleSectionContentModel` - Class schedule section
- `PortfolioProjectModel` - Portfolio project
- `PortfolioGridSectionContentModel` - Portfolio grid section
- `BreadcrumbItemModel` - Breadcrumb navigation item
- `BreadcrumbsSectionContentModel` - Breadcrumbs section

**New Astro Templates** (`templates_astro/src/components/sections/`):
- `pricing-table.astro.j2` - Pricing tier comparison with billing toggle
- `service-grid.astro.j2` - Services/offerings grid with variant support
- `blog-listing.astro.j2` - Blog posts grid with author and metadata
- `menu-display.astro.j2` - Restaurant menu with categories and dietary icons
- `class-schedule.astro.j2` - Weekly schedule grid and list variants
- `portfolio-grid.astro.j2` - Filterable portfolio with category filters
- `breadcrumbs.astro.j2` - Navigation breadcrumbs with separators

**CSS Styles** (`config/master.css`):
- ~950 lines of new CSS for all 7 P0 components
- Full variant support (`data-variant` attributes)
- Responsive layouts for all components
- Interactive states (hover, focus, active)
- CSS custom properties for theming consistency

### Changed

**`templates_astro/src/pages/generic-page.astro.j2`**:
- Added imports for all 7 new P0 components
- Extended `componentMap` with new type mappings:
  - `pricing_table` → PricingTable
  - `service_grid` → ServiceGrid
  - `blog_listing` → BlogListing
  - `menu_display` → MenuDisplay
  - `class_schedule` → ClassSchedule
  - `portfolio_grid` → PortfolioGrid
  - `breadcrumbs` → Breadcrumbs

**`src_py/config_models/sections.py`**:
- Added all new models to `type_to_content_model_map`
- Fixed `BreadcrumbItemModel.url` to be `Optional[str]` for current page

**`.claude/memory/component-registry.md`**:
- Updated status from `planned-p0` to `implemented` for all 7 components
- Added Files section with component and model paths

### Files Modified
- `src_py/config_models/sections.py` - Added 20 new Pydantic models
- `templates_astro/src/pages/generic-page.astro.j2` - Added 7 imports and mappings
- `templates_astro/src/components/sections/pricing-table.astro.j2` - New file
- `templates_astro/src/components/sections/service-grid.astro.j2` - New file
- `templates_astro/src/components/sections/blog-listing.astro.j2` - New file
- `templates_astro/src/components/sections/menu-display.astro.j2` - New file
- `templates_astro/src/components/sections/class-schedule.astro.j2` - New file
- `templates_astro/src/components/sections/portfolio-grid.astro.j2` - New file
- `templates_astro/src/components/sections/breadcrumbs.astro.j2` - New file
- `config/master.css` - Added ~950 lines of component styles
- `.claude/memory/component-registry.md` - Updated 7 component statuses

### Verification
- [x] All models import successfully
- [x] All models validate correctly with test data
- [x] Section parsing works through `SectionModel`
- [ ] `just validate` - pending
- [ ] `just web` - pending
- [ ] Manual testing with example YAML configs - pending

### Schema.org Mappings (ready for implementation)
| Component | Schema Type |
|-----------|-------------|
| pricing-table | ItemList of Offer |
| service-grid | ItemList of Service |
| blog-listing | Blog + ItemList of BlogPosting |
| menu-display | Menu with MenuItem |
| class-schedule | Schedule with Event |
| portfolio-grid | ItemList of CreativeWork |
| breadcrumbs | BreadcrumbList |

### Next Steps
- Add structured data generation in `data_preparer.py`
- Create example YAML configs for testing
- Run full pipeline validation with `just web`
- Implement P1 components (header, footer, stats-counter, etc.)

---

## [Session 2026-01-13-B] - Universal Component Library Planning

### Summary
Added comprehensive TASK-050: Universal Component Library with 80+ planned components covering all website types.

### Added

**BACKLOG.md**:
- TASK-050: Universal Component Library (X-Large task)
- Comprehensive component tables organized by category
- Implementation strategy (Phase 1/2/3)
- Linked sub-tasks (TASK-020 through TASK-025)

**Component Registry** (`.claude/memory/component-registry.md`):
- Complete rewrite with 80+ component definitions
- Detailed Props interfaces for each component
- YAML examples for key components
- Schema.org mappings for all entity-based components
- Status tracking (implemented, planned-p0, planned-p1, etc.)
- Universal design principles documentation

**New Component Definitions** (planned-p0):
- `breadcrumbs` - BreadcrumbList schema
- `pricing-table` - ItemList of Offer schema
- `service-grid` - ItemList of Service schema
- `blog-listing` - Blog + BlogPosting schema
- `blog-post-card` - BlogPosting schema
- `class-schedule` - Schedule + Event schema
- `menu-display` - Menu + MenuItem schema
- `portfolio-grid` - ItemList of CreativeWork schema

### Changed

**CURRENT-SPRINT.md**:
- Updated sprint goal to focus on P0 component implementation
- Added TASK-050 as in-progress
- Defined implementation order (Phase 1a/1b/1c)
- Added component implementation checklist

### Website Types Analyzed
- E-commerce
- Digital Agency
- Blog/Magazine
- Yoga/Wellness Studio
- Restaurant
- Fitness Coach
- SaaS/Software
- Marketing Landing Page
- Portfolio/Creative
- Professional Services
- Healthcare
- Real Estate
- Education/Courses
- Non-profit
- Events/Conferences

### Key Insight
All website types share the same fundamental components - differentiated only through:
1. Variant styling (via `data-variant` in master.css)
2. Content configuration (via YAML)
3. Structured data type selection

### Files Modified
- `.claude/tasks/BACKLOG.md` - Complete rewrite with TASK-050
- `.claude/tasks/CURRENT-SPRINT.md` - Updated for new task
- `.claude/memory/component-registry.md` - Complete rewrite with all components

### Next Steps
- Begin implementing P0 components starting with `pricing-table`
- Implement @graph structured data architecture (TASK-010)
- Create example YAML configs for each new component

---

## [Session 2026-01-13] - Claude Workflow Setup

### Summary
Established comprehensive Claude Code workflow infrastructure for seamless multi-session development.

### Added

**Claude Workflow Structure** (`.claude/`)
- `CLAUDE.md` - Primary briefing document with quick start, rules, and checklists
- `context/architecture.md` - System architecture with structured data focus
- `context/conventions.md` - Coding conventions for adding new components
- `context/gotchas.md` - Common pitfalls and debugging tips
- `memory/learned-patterns.md` - Code patterns and best practices
- `memory/component-registry.md` - Central registry of all section components
- `tasks/ROADMAP.md` - Project roadmap with phases
- `tasks/BACKLOG.md` - Prioritized task backlog
- `tasks/CURRENT-SPRINT.md` - Active sprint tracking
- `decisions/ADR-001-structured-data-architecture.md` - @graph pattern decision
- `decisions/ADR-002-component-registry-pattern.md` - Registry approach decision
- `decisions/ADR-003-multilingual-structured-data.md` - i18n structured data strategy
- `logs/CHANGELOG.md` - This file

### Key Decisions Made

1. **Structured Data Architecture** (ADR-001)
   - Single JSON-LD with @graph per page
   - Fragment-based @id URIs for sections
   - List→detail inheritance pattern

2. **Component Registry Pattern** (ADR-002)
   - Markdown registry as documentation
   - Python models as validation source of truth
   - Registry-first development workflow

3. **Multilingual Structured Data** (ADR-003)
   - Separate @id per language variant
   - Hreflang for cross-language linking
   - ISO formats for dates/numbers

### Files Created
```
.claude/
├── CLAUDE.md
├── context/
│   ├── architecture.md
│   ├── conventions.md
│   └── gotchas.md
├── memory/
│   ├── learned-patterns.md
│   └── component-registry.md
├── tasks/
│   ├── ROADMAP.md
│   ├── BACKLOG.md
│   └── CURRENT-SPRINT.md
├── decisions/
│   ├── ADR-001-structured-data-architecture.md
│   ├── ADR-002-component-registry-pattern.md
│   └── ADR-003-multilingual-structured-data.md
└── logs/
    └── CHANGELOG.md
```

### Verification
- [x] All files created successfully
- [x] Directory structure matches specification

---

## [Session Template]

```markdown
## [Session YYYY-MM-DD] - Brief Title

### Summary
One-line summary of session work.

### Added
- New files, features, components

### Changed
- Modified files, refactoring

### Fixed
- Bug fixes

### Removed
- Deleted files, deprecated features

### Files Modified
- List of files touched

### Verification
- [ ] `just validate` passed
- [ ] `just web` passed
- [ ] Manual testing completed

### Notes
- Additional context, blockers, follow-ups
```
