# ADR-004: Universal Collection Handling

**Status:** Implemented → Unified (2026-01-29)
**Date:** 2025-01-15
**Updated:** 2026-01-29 (Config Unification)
**Decision Makers:** Framework Team

## Context

The ASTROFORGE framework currently has hardcoded collection handling with several issues:

1. **Hardcoded Collection Types**: The `CollectionConfigModel` uses a `Literal["blog", "author", "product", "event"]` type, limiting what collections can exist.

2. **Hardcoded Collection Lookups**: The generator uses `collections.get("blog", {})` and `collections.get("author", {})` directly, tightly coupling the code to specific collection names.

3. **Auto-generated Tag Pages**: Tag pages (`/tags/`, `/tags/{tag}/`) are automatically generated from blog post tags without requiring a tags collection in the config. This violates the principle of explicit configuration.

4. **Missing Listing Pages**: The author collection generates individual author pages (`/author/{slug}/`) but has no listing page (`/author/`). This creates orphan pages at depth N+1 without a parent at depth N.

5. **Inconsistent URL Prefixes**: The `author_prefix` in blog config defines URLs as `/author/` but the collection folder is named `/authors/`, causing confusion.

## Decision (2026-01-29 Update: Unified Config Structure)

We will make the framework truly universal for collections with a unified configuration approach:

### 1. Collections ARE Pages
- Collections are no longer separate entities - they are pages with collection fields
- Collection metadata lives in `pages/<name>.yaml` alongside regular page content
- Collection items live in `pages/<name>-colllection/` folders (3 L's, not 2)
- The folder suffix `-colllection` (3 L's) distinguishes collection item folders from regular page slugs

### 2. Dynamic Collection Detection
- Any page with `collection_type` field becomes a collection page
- The generator auto-creates `pages/<collection_type>-colllection/` if it doesn't exist
- No hardcoded collection names - works with ANY collection type
- page_id cannot end with `-colllection` (reserved for item folders)

### 3. Explicit Listing Pages (Always Required)
- **Every collection automatically has a listing page** - it's the page itself
- The page at `pages/blog.yaml` IS the blog listing page
- No separate `_collection.yaml` files - all config merged into one file
- `generate_listing` flag removed - listings are always generated

### 4. Tags as Simple Metadata
- Tags are no longer a special collection type
- Tags are just fields on collection items (like `tags: [fitness, training]`)
- Tag pages can be generated if needed, but tags don't require their own collection
- Simplifies configuration and reduces required files

### 5. URL Hierarchy Validation
- No page can exist at depth N+1 without a page at depth N
- Example: `/blog/post-1/` (depth 2) requires `/blog/` (depth 1) to exist
- This is enforced through validation, not auto-generation

## Implementation (2026-01-29 Update)

### Unified Config Structure

**Before (Separate Collections):**
```
config/<project>/
├── pages/
│   ├── home.yaml
│   └── about.yaml
└── collections/
    ├── blog/
    │   ├── _collection.yaml    # Separate config
    │   └── post-1.yaml
    └── authors/
        ├── _collection.yaml
        └── john.yaml
```

**After (Unified Structure):**
```
config/<project>/
└── pages/
    ├── home.yaml
    ├── about.yaml
    ├── blog.yaml               # Collection page + config merged
    ├── blog-colllection/       # 3 L's - collection items
    │   └── post-1.yaml
    ├── authors.yaml            # Collection page + config merged
    └── authors-colllection/    # 3 L's - collection items
        └── john.yaml
```

### Migration Steps

1. **Merge Collection Config**: Move fields from `collections/<name>/_collection.yaml` into `pages/<name>.yaml`
2. **Move Collection Items**: Rename `collections/<name>/` → `pages/<name>-colllection/` (3 L's)
3. **Remove collections/ Folder**: All content now in `pages/`
4. **Update References**: Replace `collections/` paths with `pages/*-colllection/`

## Consequences

### Positive
- Truly universal framework - any collection type works without code changes
- Explicit configuration prevents hidden behavior
- Validation catches missing pages early
- URL hierarchy is always complete
- Easier to understand and debug

### Negative
- More configuration required upfront
- Existing projects need migration
- Breaking change for projects relying on auto-generated tag pages

### Migration Path
1. Run validation to identify missing collection configs
2. Create missing collection configs (tags, etc.)
3. Update URL prefixes for consistency
4. Re-generate and verify

## Implementation Details (2026-01-29 Update: Unified Config)

The unified collection structure has been fully implemented with the following changes:

### Collection Detection

Collections are now detected from page files, not folders:

```python
# In config loader
page_data = load_yaml("pages/blog.yaml")
if "collection_type" in page_data:
    # This is a collection page
    collection_type = page_data["collection_type"]
    items_folder = f"pages/{collection_type}-colllection/"  # 3 L's
```

### Folder Structure Rules

1. **Collection Item Folders**: Must use `-colllection` suffix (3 L's)
   - `pages/blog-colllection/` ✓ (collection items)
   - `pages/blog/` ✗ (would conflict with slug)

2. **page_id Validation**: Cannot end with `-colllection`
   - `page_id: "blog"` ✓
   - `page_id: "blog-colllection"` ✗ (reserved)

3. **Auto-Creation**: Missing item folders are created automatically
   - Define `collection_type: blog` in `pages/blog.yaml`
   - Generator creates `pages/blog-colllection/` if missing

### Generator Main Flow

The `generator/main.py` now processes collections in 4 universal phases:

1. **PHASE 1 - Item Pages**: Process ALL collections through `process_collection_items_universal()`
2. **PHASE 2 - Category Pages**: For collections with `categories` defined
3. **PHASE 3 - Listing Pages**: For collections with `pagination.enabled = true`
4. **PHASE 4 - Tag Pages**: For collections that have items with tags

(Note: PHASE 5 removed - `generate_listing` is always true for collection pages)

### Key Rules for Developers

1. **NEVER** hardcode collection names like "blog", "portfolio", "authors" in generator code
2. **ALWAYS** use collection configuration to determine behavior
3. **ALL** collections are processed through the same universal functions
4. Collection-specific behavior is driven by page fields:
   - `collection_type`: Identifies the collection
   - `categories`: Defines category pages
   - `pagination.enabled`: Enables listing pagination
   - `schema_type`: Determines JSON-LD schema
5. **Collections are pages** - treat them as pages with extra fields
6. Use `-colllection` (3 L's) for item folders to avoid slug conflicts

### Missing Reference Handling

404 buffer prevents immediate errors for missing cross-references:
- Warnings logged for missing authors, tags, categories
- Build continues - pages can reference not-yet-created items
- Allows creating items in any order

## References
- ADR-001: Headless UI Architecture
- ADR-003: Validation System Architecture
- CLAUDE.md: Framework Priority Order
