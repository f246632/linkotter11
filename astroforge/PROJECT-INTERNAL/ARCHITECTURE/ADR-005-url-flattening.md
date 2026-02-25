# ADR-005: URL Flattening for Collection Items and Category Archives

**Status:** ✅ Implemented

**Date:** 2026-01-29

**Decision Makers:** Product Owner, Development Team

---

## Context

The original URL structure for collections created deep hierarchies:
- Collection items: `/{collection}/{item-slug}/` or `/{collection}/{category}/{item-slug}/`
- Category archives: `/{collection}/{category}/`

This created issues:
1. **Navigation complexity**: L3 pages appeared as empty boxes in L2 visualization
2. **SEO concerns**: Deep URL hierarchies can dilute page authority
3. **User experience**: Long URLs are harder to share and remember
4. **Namespace clarity**: Flatter structure makes slug management simpler

## Decision

**Flatten all collection items and category archives to L1 (root level):**

### URL Structure (After Flattening)

| Page Type | Old URL | New URL |
|-----------|---------|---------|
| Collection item | `/blog/post-slug/` | `/post-slug/` |
| Collection item (with category) | `/blog/seo/post-slug/` | `/post-slug/` |
| Category archive | `/blog/seo/` | `/seo/` |
| Collection listing | `/blog/` | `/blog/` (unchanged) |
| Pagination | `/blog/page/2/` | `/blog/page/2/` (unchanged) |

### Virtual Hierarchy for Breadcrumbs

**URLs are flat, but breadcrumbs preserve logical structure:**

For a blog post in the "SEO" category:
- **URL**: `/my-seo-tips/`
- **Breadcrumbs**: `Home > Blog > SEO > My SEO Tips`

### Breadcrumb Construction Logic

Collection items build breadcrumbs backwards:
1. **Current Item** (from item data: title/name)
2. **Category** (from `category_id` → look up in collection config)
3. **Collection Page** (e.g., "Blog")
4. **Homepage**

## Implementation

### 1. URL Generation (`url_builder.py`)

```python
# BEFORE (Hierarchical)
def build_item_url(...):
    return f"/{collection}/{category}/{slug}/"

# AFTER (Flattened)
def build_item_url(...):
    return f"/{slug}/"  # L1 regardless of collection/category
```

### 2. Breadcrumb Generation (`main.py`)

```python
def _build_item_breadcrumbs(...):
    breadcrumbs = [
        {"name": "Home", "url": "/"},
        {"name": "Blog", "url": "/blog/"},
    ]

    if category_info:
        # Category URL is FLATTENED to L1
        cat_url = f"/{category_slug}/"
        breadcrumbs.append({"name": category_info["name"], "url": cat_url})

    breadcrumbs.append({"name": item_title, "url": None})  # Current page
    return breadcrumbs
```

### 3. Slug Conflict Detection (`validation.py`)

With everything at L1, slug conflicts become critical:

```python
def validate_l1_slug_conflicts(site_config, page_configs, collections):
    """
    Validates that no L1 slugs conflict across:
    - Regular pages
    - Collection items (all collections)
    - Category archives (all categories from all collections)
    - Collection listing pages

    Raises ValueError with detailed conflict report if duplicates found.
    """
```

**Runs automatically** during site generation before any pages are created.

## Consequences

### Positive

✅ **Simpler URLs**: Easier to remember, type, and share
✅ **Better SEO potential**: Flatter hierarchy can improve page authority distribution
✅ **Cleaner visualization**: L2 pages no longer show empty L3 boxes
✅ **Unified namespace**: All pages compete equally at L1
✅ **Preserved hierarchy**: Breadcrumbs maintain logical structure for navigation

### Negative

⚠️ **Increased collision risk**: All slugs must be unique at L1 across entire site
⚠️ **Lost semantic context**: URL no longer indicates collection/category membership
⚠️ **Migration impact**: Existing sites need URL redirects (301s) from old to new structure
⚠️ **Conflict detection required**: Validation must run on every build

### Mitigations

1. **Automated conflict detection**: `validate_l1_slug_conflicts()` runs before generation
2. **Clear error reporting**: Detailed conflict report shows all colliding sources
3. **Breadcrumb preservation**: Virtual hierarchy maintains UX navigation logic
4. **Validation enforcement**: Generation fails if conflicts exist (fail-fast)

## Technical Details

### Files Modified

1. **`old_core/old_src_py/generator/helpers/url_builder.py`**
   - Modified `build_item_url()` to return `/{slug}/`
   - Modified `build_collection_url()` with category to return `/{category}/`
   - Updated documentation and examples

2. **`old_core/old_src_py/generator/helpers/validation.py`** (NEW)
   - Created `validate_l1_slug_conflicts()` function
   - Checks all L1 slugs across regular pages, collections, categories
   - Generates detailed conflict reports

3. **`old_core/old_src_py/generator/main.py`**
   - Updated `_build_item_breadcrumbs()` for flattened category URLs
   - Modified `_build_item_url_path()` to use `build_item_url()` from url_builder
   - Integrated slug conflict validation into generation pipeline

4. **`tests/unit/generator/helpers/test_url_builder.py`**
   - Updated all test expectations to match flattened URLs
   - Added comments indicating FLATTENED structure

### Validation Example

```python
# CONFLICT DETECTED:
# /{slug}/ (language: en)
# ────────────────────────────────────────────
#   • Regular page: about
#   • Collection item: blog/about-post
#
# RESOLUTION: Rename one of the conflicting slugs
```

## Migration Guide

### For New Sites
- No action needed - URL flattening is default

### For Existing Sites
1. **Audit slug conflicts**: Run `just validate <project>` before deployment
2. **Resolve conflicts**: Rename conflicting slugs in YAML configs
3. **Set up redirects**: Add 301 redirects from old URLs to new flattened URLs
4. **Update sitemaps**: Regenerate sitemap with new URL structure
5. **Update external links**: Update any hardcoded links in marketing materials

### Redirect Example (Nginx)

```nginx
# Redirect old hierarchical URLs to flattened structure
location ~ ^/blog/(.+)/(.+)/$ {
    return 301 /$2/;
}

location ~ ^/blog/(.+)/$ {
    # If it's a category, redirect to /{category}/
    # If it's an item, redirect to /{item}/
    return 301 /$1/;
}
```

## References

- **Related ADRs**: ADR-004 (Universal Collection Handling)
- **Implementation PR**: [Link to PR when available]
- **Discussion**: Internal Slack thread on URL architecture

---

## Future Considerations

1. **Optional prefixing**: Consider config option to prefix collection items (e.g., `/blog-{slug}/`) to reduce conflicts
2. **Slug namespacing**: Add automatic prefixing based on collection type for conflict-prone projects
3. **Smart conflict resolution**: Suggest alternative slugs when conflicts detected
4. **SEO impact analysis**: Monitor search rankings after migration to validate SEO benefits

## Decision Log

| Date | Change | Reason |
|------|--------|--------|
| 2026-01-29 | Initial implementation | Simplify URL structure, improve UX |
| TBD | Consider optional prefixing | If slug conflicts become frequent |
