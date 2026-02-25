# URL Flattening Implementation Summary

**Date:** 2026-01-29
**Status:** ✅ Implemented
**ADR:** [ADR-005](PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md)

---

## Quick Overview

**What Changed:**
- Collection items and category archives are now at L1 (root level)
- Breadcrumbs show virtual hierarchy while URLs are flat
- Automatic slug conflict detection prevents duplicates at L1

**Before:**
```
/blog/post-slug/              → Collection item (L2)
/blog/seo/                    → Category archive (L2)
/blog/seo/post-slug/          → Categorized item (L3)
```

**After:**
```
/post-slug/                   → Collection item (L1)
/seo/                         → Category archive (L1)
/post-slug/                   → Same item, category in breadcrumbs only
```

---

## URL Structure Reference

| Page Type | URL | Breadcrumbs |
|-----------|-----|-------------|
| Homepage | `/` | `Home` |
| Collection listing | `/blog/` | `Home > Blog` |
| Collection item | `/my-post/` | `Home > Blog > My Post` |
| Collection item (with category) | `/my-post/` | `Home > Blog > SEO > My Post` |
| Category archive | `/seo/` | `Home > Blog > SEO` |
| Pagination | `/blog/page/2/` | `Home > Blog > Page 2` |

**Non-default language:**
- Collection item: `/hr/my-post/`
- Category archive: `/hr/seo/`
- Collection listing: `/hr/blog/`

---

## Breadcrumb Construction Logic

Collection items build breadcrumbs **backwards** from the item:

```python
# 1. Current Item (from item data)
item_title = lang_content.get("title")

# 2. Category (optional - from category_id in item data)
if category_id:
    category_info = collection_config.get_category_info(category_id, lang_code)
    category_slug = collection_config.get_category_slug(category_id, lang_code)
    # Category URL is FLATTENED: /{category}/ or /{lang}/{category}/

# 3. Collection Page (from collection config)
collection_label = breadcrumb_labels.get(collection_type)
collection_url = f"/{url_prefix}/" or f"/{lang}/{url_prefix}/"

# 4. Homepage
home_label = "Home"
home_url = "/" or f"/{lang}/"
```

---

## Slug Conflict Detection

**What it checks:**
- ✅ Regular pages vs collection items
- ✅ Regular pages vs category archives
- ✅ Collection items vs category archives
- ✅ Collection items vs collection listings
- ✅ All conflicts checked per-language

**When it runs:**
- Automatically during site generation
- Before any pages are created
- Fails fast with detailed conflict report

**Example conflict report:**
```
L1 SLUG CONFLICTS DETECTED
────────────────────────────────────────────
CONFLICT: /about/ (language: en)
────────────────────────────────────────────
  • Regular page: about
  • Collection item: blog/about-post

RESOLUTION: Rename one of the conflicting slugs
```

---

## Files Modified

| File | Change |
|------|--------|
| `old_core/old_src_py/generator/helpers/url_builder.py` | Flattened URL generation |
| `old_core/old_src_py/generator/helpers/validation.py` | NEW - Conflict detection |
| `old_core/old_src_py/generator/helpers/__init__.py` | Export validation function |
| `old_core/old_src_py/generator/main.py` | Updated breadcrumbs + validation |
| `tests/unit/generator/helpers/test_url_builder.py` | Updated test expectations |

---

## Migration Guide for Existing Sites

### Step 1: Audit Slug Conflicts
```bash
just validate <project>
```

### Step 2: Resolve Conflicts
- Rename conflicting slugs in YAML configs
- Consider prefixing collection items if needed (e.g., `blog-post-slug`)

### Step 3: Set Up Redirects
```nginx
# Nginx example
location ~ ^/blog/(.+)/(.+)/$ {
    return 301 /$2/;  # Redirect /blog/category/post/ to /post/
}

location ~ ^/blog/(.+)/$ {
    return 301 /$1/;  # Redirect /blog/post/ to /post/
}
```

### Step 4: Regenerate Site
```bash
just web <project>
```

### Step 5: Update External Links
- Update any hardcoded links in marketing materials
- Update sitemap references
- Notify search engines of URL changes

---

## Benefits

✅ **Simpler URLs** - Easier to remember, type, and share
✅ **Better SEO potential** - Flatter hierarchy improves page authority
✅ **Cleaner visualization** - No more empty L3 boxes in L2 navigation
✅ **Unified namespace** - All pages compete equally at L1
✅ **Preserved hierarchy** - Breadcrumbs maintain logical structure

---

## Considerations

⚠️ **Increased collision risk** - All slugs must be unique at L1
⚠️ **Lost semantic context** - URL no longer shows collection/category
⚠️ **Migration impact** - Existing sites need 301 redirects
⚠️ **Conflict detection required** - Validation must run on every build

---

## Testing

```bash
# Run URL builder tests
poetry run pytest tests/unit/generator/helpers/test_url_builder.py -v

# Run full validation
just validate <project>

# Generate and verify
just web <project>
```

---

## Documentation

- **ADR-005**: [PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md](PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md)
- **Current Sprint**: [PROJECT-INTERNAL/DOCUMENTS/CURRENT-SPRINT.md](PROJECT-INTERNAL/DOCUMENTS/CURRENT-SPRINT.md)
- **CLAUDE.md**: [.claude/CLAUDE.md](.claude/CLAUDE.md) - Updated with URL flattening rules

---

## Questions?

See [ADR-005](PROJECT-INTERNAL/ARCHITECTURE/ADR-005-url-flattening.md) for complete architectural rationale and implementation details.
