# Precompiler Workflow Guide

> **Critical Understanding**: The ASTROFORGE generator is a **precompiler** that transforms YAML configs into an Astro project. Understanding this workflow is essential for creating correct configurations.

---

## Table of Contents

1. [How the Precompiler Works](#how-the-precompiler-works)
2. [Precompiler Commands](#precompiler-commands)
3. [Multi-Pass Generation](#multi-pass-generation)
4. [Requirement-Based Pages](#requirement-based-pages)
5. [Collection Processing Order](#collection-processing-order)
6. [When Multiple Runs Are Needed](#when-multiple-runs-are-needed)
7. [Validation After Generation](#validation-after-generation)
8. [Troubleshooting Generation Issues](#troubleshooting-generation-issues)

---

## How the Precompiler Works

### The Generation Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          GENERATION PIPELINE                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  1. LOAD PHASE                                                               │
│     ├── Load site_config.yaml                                                │
│     ├── Load all pages/*.yaml                                                │
│     ├── Load all pages/*.yaml with collection_type field                   │
│     └── Load all collection items                                            │
│                                                                              │
│  2. VALIDATION PHASE (Pydantic)                                              │
│     ├── Validate site config structure                                       │
│     ├── Validate page configs                                                │
│     ├── Validate collection configs                                          │
│     └── STOP on validation errors                                            │
│                                                                              │
│  3. TEMPLATE GENERATION PHASE                                                │
│     ├── Copy Astro project templates                                         │
│     ├── Inject site config into templates                                    │
│     ├── Generate page .astro files from configs                              │
│     └── Generate collection item pages                                       │
│                                                                              │
│  4. ASTRO BUILD PHASE                                                        │
│     ├── Run npm install (dependencies)                                       │
│     ├── Run astro build                                                      │
│     └── Output static HTML to dist/                                          │
│                                                                              │
│  5. EXPORT PHASE                                                             │
│     ├── Copy dist/ to output/<project>/                                      │
│     └── Copy source/ for debugging                                           │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Key Understanding

1. **YAML → Python → Jinja2 → Astro → HTML**
   - Your YAML configs are read by Python
   - Python validates and transforms the data
   - Jinja2 templates generate .astro files
   - Astro compiles to static HTML

2. **Validation Happens BEFORE Generation**
   - If your config has Pydantic validation errors, generation stops
   - You must fix the config before the site can build

3. **Some Pages Require Prior Information**
   - Author pages need authors defined in collections
   - Tag pages need tags used in blog posts
   - Category pages need categories defined in blog config

---

## Precompiler Commands

The precompiler provides several commands for running, inspecting drafts, and discovering link opportunities.

### Basic Commands

| Command | Description |
|---------|-------------|
| `just precompile` | Run precompiler on all projects |
| `just precompile <project>` | Run precompiler on specific project |
| `just precompile <project> --json` | Output JSON report for AI consumption |
| `just web` | Run precompiler + generate all sites |

### Inspection Commands

| Command | Description |
|---------|-------------|
| `just drafts` | Show draft file paths (all projects) |
| `just drafts <project>` | Show draft file paths for specific project |
| `just opportunities` | Show link opportunities with code context |
| `just opportunities <project>` | Show opportunities for specific project |
| `just show-all` | Show both drafts and opportunities |
| `just show-all <project>` | Show both for specific project |

### Sales Funnel Commands

| Command | Description |
|---------|-------------|
| `just funnels` | Show sales funnel analysis for all projects |
| `just funnels <project>` | Show funnel analysis for specific project |
| `just funnel-opportunities` | Show funnel gaps and linking opportunities |
| `just funnel-opportunities <project>` | Show funnel opportunities for specific project |
| `just analyze` | Complete analysis (drafts + opportunities + funnels) |
| `just analyze <project>` | Complete analysis for specific project |

### Drafts Output

The `just drafts` command shows files marked as draft that need content:

```
📝 DRAFTS in my-project:
============================================================
  pages/coming-soon.yaml
  pages/draft-feature.yaml
```

### Opportunities Output

The `just opportunities` command detects internal linking opportunities based on tag matching between sections/items and collection content:

```
🔗 OPPORTUNITIES in tejl-agency:
============================================================

  [opp-001] LINK
  File: pages/home.yaml
  Section: services-hr
  Item: SEO Optimizacija
  → Link to: /blog/seo/
  Reason: Item 'SEO Optimizacija' has tag 'seo' matching blog content
  ─── Code Preview (line ~53) ───
        - type: "feature_grid"
          id: "services-hr"
          content:
            variant: "cards"
            title: "Sve što trebate za digitalni uspjeh"
            features:
              - name: "SEO Optimizacija"
    ... (4 more lines)
  ───────────────────────────
```

### How Opportunities Work

The precompiler indexes all tags in your project:
- **Page-level tags** - Tags on the page itself
- **Section-level tags** - Tags on individual sections
- **Item-level tags** - Tags on items inside sections (features, team members, etc.)
- **Collection tags** - Tags on blog posts, portfolio items, etc.

When an item/section tag matches a collection tag, an opportunity is detected suggesting you add a link to that collection content.

**Example**: If a service item has `tags: [seo]` and you have a blog category `/blog/seo/`, the precompiler suggests adding a link from the service to the blog category.

### Funnel Analysis Output

The `just funnels` command shows sales funnel analysis:

```
📊 FUNNEL ANALYSIS for tejl-agency:
======================================================================

Funnel: "seo"
├── L3 (Awareness): ✓ 1 item(s)
│   └── SEO Optimizacija in pages/home.yaml
├── L2 (Consideration): ✓ 1 item(s)
│   └── SEO Optimizacija in pages/services.yaml
└── L1 (Decision): ⚠️  Using fallback: contact
Status: ⚠️  INCOMPLETE

Funnel: "web"
├── L3 (Awareness): ✓ 1 item(s)
│   └── Web Razvoj in pages/home.yaml
├── L2 (Consideration): ✓ 1 item(s)
│   └── Web Razvoj in pages/services.yaml
└── L1 (Decision): ⚠️  Using fallback: contact
Status: ⚠️  INCOMPLETE

🎯 Generic conversion pages (fallback for all funnels):
   └── contact
```

### How Sales Funnels Work

The precompiler tracks sales funnel items at three levels:

| Level | Name | Purpose | Example |
|-------|------|---------|---------|
| **L3** | Awareness | Introduce topics, create interest | Homepage feature cards |
| **L2** | Consideration | Detailed information, build trust | Services page sections |
| **L1** | Decision | Clear CTA, pricing, conversion | Service landing page |

Items are connected by `salesFunnelId` (e.g., "web", "seo", "marketing"). See [ADR-007](../adr/ADR-007-sales-funnel-system.md) for full details.

**Funnel Statuses:**
- **✅ COMPLETE**: All three levels have items with matching funnel IDs
- **⚠️ INCOMPLETE**: Some levels exist but chain is broken
- **❌ ORPHANED**: Only one level exists (usually just L3)

---

## Multi-Pass Generation

### Understanding Pass Dependencies

The generator processes content in a specific order:

```
PASS 1: Static Templates
  └── Copy base Astro project structure

PASS 2: Site Configuration
  └── Inject site_config into base templates

PASS 3: Regular Pages
  └── Generate pages from config/<project>/pages/*.yaml

PASS 4: Collection Processing
  ├── PASS 4a: Blog Posts (derives tags, categories, authors)
  ├── PASS 4b: Author Pages (from authors collection)
  ├── PASS 4c: Tag Pages (derived from blog post tags)
  ├── PASS 4d: Category Pages (from blog config categories)
  ├── PASS 4e: Portfolio Items (from portfolio collection)
  └── PASS 4f: Universal Collections (any other collections)

PASS 5: Astro Build
  └── Compile all .astro files to static HTML
```

### Why Order Matters

Consider this scenario:

1. A blog post references `author: john-smith`
2. The author `john-smith` must exist in `pages/authors-colllection/` (3 L's)
3. If the author doesn't exist, the post will fail validation

**The generator WILL NOT auto-create authors.** You must create them first.

---

## Requirement-Based Pages

### What Are Requirement-Based Pages?

Some pages are **implicitly required** by other configuration:

| Requirement | Required Page |
|-------------|---------------|
| Blog post uses `author: john-smith` | `/author/john-smith/` must exist |
| Blog post has `tags: [seo, marketing]` | `/tags/seo/` and `/tags/marketing/` must exist |
| Blog post has `category_id: training` | `/blog/training/` must exist |
| Portfolio item exists | `/portfolio/<slug>/` must be generated |

### The Requirement Chain

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     REQUIREMENT CHAIN EXAMPLE                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  blog/post-1.yaml                                                        │
│  ├── author: eris-margeta  ──────►  REQUIRES: authors/eris-margeta.yaml │
│  ├── category_id: seo      ──────►  REQUIRES: category "seo" in config  │
│  └── tags: [seo, tips]     ──────►  REQUIRES: tags "seo", "tips" exist  │
│                                                                          │
│  If ANY requirement is missing, the generator may:                       │
│  1. Fail with validation error                                           │
│  2. Generate incomplete pages                                            │
│  3. Create broken links                                                  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Creating Pages in Correct Order

**WRONG ORDER:**
```bash
# Create blog post first
config/project/pages/blog-colllection/my-post.yaml  # References author "john" (3 L's)

# Then try to generate
just web project  # FAILS: author "john" doesn't exist!
```

**CORRECT ORDER:**
```bash
# 1. Create site config
config/project/site_config.yaml

# 2. Create collection configs
config/project/collections/blog/_collection.yaml
config/project/collections/authors/_collection.yaml

# 3. Create authors FIRST (they're required by posts)
config/project/collections/authors/john-smith.yaml

# 4. NOW create blog posts (they reference authors)
config/project/collections/blog/my-post.yaml

# 5. Generate (all requirements satisfied)
just web project  # SUCCESS!
```

---

## Collection Processing Order

### Universal Collection Processor

The generator now supports **any collection type** through a universal processor:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    COLLECTION PROCESSING ORDER                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  LEGACY HANDLERS (processed first, for backwards compatibility):         │
│  1. blog     → Blog posts, pagination, categories                        │
│  2. authors  → Author profile pages                                      │
│  3. tags     → Tag archive pages (derived from blog post tags)           │
│  4. portfolio → Portfolio item pages                                     │
│                                                                          │
│  UNIVERSAL PROCESSOR (processes any remaining collections):              │
│  5. events   → Event detail pages                                        │
│  6. products → Product pages                                             │
│  7. courses  → Course pages                                              │
│  8. [any]    → Any collection you define                                 │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Adding a New Collection Type

To add a new collection type (e.g., `recipes`):

1. Create collection folder:
   ```
   config/<project>/collections/recipes/
   ```

2. Create collection config:
   ```yaml
   # _collection.yaml
   collection_type: recipes
   schema_type: Recipe

   url_config:
     en:
       prefix: recipes
     hr:
       prefix: recepti

   item_layout: collection-item  # Uses universal template
   ```

3. Create collection items:
   ```yaml
   # chocolate-cake.yaml
   recipe_id: chocolate-cake

   en:
     slug: chocolate-cake
     title: "Chocolate Cake"
     description: "Delicious chocolate cake recipe"
     prep_time: "PT30M"
     cook_time: "PT45M"
     ingredients:
       - "2 cups flour"
       - "1 cup sugar"
     instructions:
       - "Preheat oven to 350°F"
       - "Mix dry ingredients"

   hr:
     slug: cokoladna-torta
     title: "Čokoladna Torta"
     # ... Croatian content
   ```

4. Run generator - pages automatically created:
   - `/recipes/chocolate-cake/`
   - `/hr/recepti/cokoladna-torta/`

**No code changes needed!** The universal processor handles it.

---

## When Multiple Runs Are Needed

### Scenario 1: Initial Setup

When creating a new project, you need multiple generation runs:

```bash
# RUN 1: Create basic structure, may fail on missing dependencies
just web project

# Review errors, add missing configs (authors, etc.)

# RUN 2: All dependencies in place
just web project  # Should succeed
```

### Scenario 2: Adding New Collection

```bash
# Create new collection config
# Add collection items

# RUN 1: Generate with new collection
just web project

# Check output, verify pages exist
python -m src_py.validator.output_validator project

# If validation fails, fix configs and run again
```

### Scenario 3: Changing URL Structure

If you change URL prefixes (e.g., `/blog/` to `/articles/`):

```bash
# Update _collection.yaml with new url_config

# RUN 1: Regenerate all pages with new URLs
just web project

# Verify all internal links updated
# Check for broken links in output
```

### The "Wait for Precompiler" Rule

**IMPORTANT**: After creating a page that's required by another page, you MUST:

1. Run `just web <project>` to generate the required page
2. Verify the page was created in output
3. THEN create the dependent page

Example:
```bash
# Step 1: Create author
echo "author config" > config/project/collections/authors/new-author.yaml

# Step 2: WAIT - Run precompiler
just web project

# Step 3: Verify author page exists
ls output/project/author/new-author/  # Should show index.html

# Step 4: NOW create blog post referencing the author
echo "blog post with author: new-author" > config/project/collections/blog/post.yaml

# Step 5: Run precompiler again
just web project
```

---

## Validation After Generation

### Using the Output Validator

After generation, verify all configured content exists:

```bash
# Validate that all config items have corresponding output pages
python -m src_py.validator.output_validator <project_name>
```

### What the Validator Checks

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      OUTPUT VALIDATION CHECKS                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ✓ All pages in config/pages/*.yaml exist in output                     │
│  ✓ All collection items have generated detail pages                     │
│  ✓ All languages have their translated pages                            │
│  ✓ Category pages exist for all defined categories                      │
│  ✓ Author pages exist for all authors with blog posts                   │
│  ✓ Tag pages exist for all used tags                                    │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Interpreting Validation Results

```
======================================================================
VALIDATION REPORT: my_project
======================================================================

📄 Pages: 32/32 found           ✓ All pages generated

📁 Collections:
   ✓ authors: 4/4               ✓ All author pages exist
   ✓ blog: 12/12                ✓ All blog posts exist
   ✓ portfolio: 12/12           ✓ All portfolio items exist
   ✗ events: 0/2                ✗ MISSING: Event pages not generated!

----------------------------------------------------------------------
TOTAL: 60/62 (96.8%)
⚠️  Some content is missing - review warnings above
======================================================================
```

### Fixing Validation Failures

1. **Missing Collection Items**: Check that collection config has correct `item_layout`
2. **Missing Author Pages**: Verify author YAML files exist and are valid
3. **Missing Category Pages**: Verify categories are defined in `_collection.yaml`
4. **Build Errors**: Check the Astro build output for TypeScript errors

---

## Troubleshooting Generation Issues

### Common Generation Failures

| Issue | Cause | Solution |
|-------|-------|----------|
| "Field required" error | Missing required YAML field | Add the field to config |
| "Invalid literal" error | Wrong enum value | Check valid options in models |
| Page not generated | Collection not processed | Check collection_type matches folder |
| Empty page | Template rendering error | Check Astro build logs |
| 404 on page | Wrong URL structure | Verify url_config prefixes |

### Checking Generation Logs

```bash
# Full generation with detailed logs
just web project 2>&1 | tee generation.log

# Search for errors
grep -i error generation.log
grep -i warning generation.log

# Check specific collection processing
grep -E "(UNIVERSAL|Processing)" generation.log
```

### Debug Checklist

```
□ Does site_config.yaml load without errors?
□ Are all required fields present in page configs?
□ Do collection items have valid schema?
□ Are all referenced authors/categories/tags defined?
□ Does the Astro build complete without errors?
□ Are all expected files in output/?
□ Do internal links work (trailing slashes)?
```

---

## Precompiler Module Structure

The precompiler is organized into separate modules for maintainability:

```
src_py/precompiler/
├── __init__.py          # Public API exports
├── main.py              # CLI entry point (argparse)
├── runner.py            # Main orchestration (run_precompiler, precompile_all_projects)
├── models.py            # Data classes (PrecompilerResult, Opportunity, FunnelItem, etc.)
├── utils.py             # Utility functions (load_yaml_file, create_backup)
├── validators.py        # Config validation (validate_site_config, validate_pages_directory)
├── tag_indexer.py       # Tag discovery and indexing (build_tag_index)
├── funnel_indexer.py    # Sales funnel analysis (build_funnel_index, detect_funnel_opportunities)
├── opportunity_detector.py  # Link opportunity detection (detect_tag_opportunities)
└── display.py           # CLI output formatting (display_drafts, display_funnels)
```

### Key Classes

| Class | Module | Purpose |
|-------|--------|---------|
| `PrecompilerResult` | models.py | Complete result of precompilation |
| `Opportunity` | models.py | A detected linking opportunity |
| `Suggestion` | models.py | A content suggestion |
| `DraftPage` | models.py | A page needing content |
| `TagIndex` | models.py | Index of all tags in project |
| `FunnelIndex` | models.py | Index of all funnel items |
| `FunnelChain` | models.py | A complete L3→L2→L1 funnel chain |

### Programmatic Usage

```python
from src_py.precompiler import run_precompiler, PrecompilerResult

# Run precompiler
result = run_precompiler("config/tejl-agency")

if result.success:
    print(f"Opportunities: {len(result.opportunities)}")
    print(f"Suggestions: {len(result.suggestions)}")
    print(f"Drafts: {len(result.drafts)}")
```

---

## Summary

1. **The generator is a precompiler** - it transforms YAML → Astro → HTML
2. **Order matters** - create dependencies (authors, categories) BEFORE dependents (posts)
3. **Multiple runs may be needed** - especially when adding new content types
4. **Validate after generation** - use the output validator to check completeness
5. **Universal collections work automatically** - no code changes for new collection types
6. **Wait for precompiler** - don't edit dependent configs until required pages exist
7. **Use funnel analysis** - `just funnels` shows conversion path completeness

---

*Last updated: 2026-01-18*
