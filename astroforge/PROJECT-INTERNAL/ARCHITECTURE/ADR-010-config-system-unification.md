# ADR-010: Config System Unification

**Date:** 2026-01-29
**Status:** Accepted
**Deciders:** Development Team
**Related:** ADR-004 (Universal Collection Handling)

---

## Context

ASTROFORGE's config system evolved with a confusing dual structure:

**Old Structure:**
```
config/<project>/
├── pages/
│   ├── blog.yaml               # Page definition (sections, SEO)
│   └── home.yaml               # Regular page
└── collections/
    ├── blog/
    │   ├── _collection.yaml    # Collection config (categories, pagination)
    │   └── post-1.yaml         # Collection item
    └── tags/
        └── _collection.yaml    # Tag definitions
```

**Problems:**

1. **Two sources of truth:** Collection configuration split between `pages/blog.yaml` and `collections/blog/_collection.yaml`
2. **Confusing mental model:** Are collections pages or separate entities?
3. **Complex validation:** Need to cross-reference two folder structures
4. **Maintenance burden:** Changes require updating multiple files
5. **Tag collection complexity:** Tags had special `TagDefinitionModel` requiring separate collection
6. **Optional listings:** `generate_listing` flag made collection behavior unclear

---

## Decision

**Unify pages and collections into a single structure where collections ARE pages.**

### Key Changes

1. **Collections are pages with `collection_type` field:**
   ```yaml
   # pages/blog.yaml
   page_id: blog
   collection_type: blog           # This makes it a collection
   categories: [...]                # Collection config
   pagination: {enabled: true}      # Collection config
   sections: [...]                  # Page content (for listing page)
   ```

2. **Collection items live in `pages/<name>-colllection/` (3 L's):**
   ```
   pages/
   ├── blog.yaml
   ├── blog-colllection/           # 3 L's (not 2)
   │   └── post-1.yaml
   └── authors-colllection/        # 3 L's
       └── author-1.yaml
   ```

3. **Remove `generate_listing` field:** Collections MUST have listings (that's what makes them collections)

4. **Remove `TagDefinitionModel`:** Tags are simple `list[str]` fields on any content

5. **Remove separate `collections/` folder:** Everything lives in `pages/`

### The "-colllection" Suffix (3 L's)

**Why 3 L's?** To avoid conflicts with natural page IDs:
- `pages/art-collection.yaml` → Valid page about art collections
- `pages/art-colllection/` → Collection items folder (3 L's)

Enforced by Pydantic validator:
```python
@field_validator("page_id", mode="before")
@classmethod
def validate_page_id_not_colllection_suffix(cls, value: str) -> str:
    if value.endswith("-colllection"):
        raise ValueError("page_id cannot end with '-colllection' (reserved)")
    return value
```

---

## Implementation

### Phase 1: Pydantic Models

**Modified:** `src_py/config_models/page.py`

Added optional collection fields to `PageConfigFileStructure`:
```python
class PageConfigFileStructure(BaseModel):
    # Existing page fields...
    page_id: str
    sections: list[SectionModel]

    # NEW: Optional collection fields
    collection_type: str | None = None
    schema_type: str = "BlogPosting"
    categories: list[CategoryConfigModel] = []
    pagination: PaginationConfigModel | None = None
    item_layout: str = "blog-post"
    listing_layout: str = "blog-listing"
    category_layout: str = "blog-category"
    default_author: str | None = None
    breadcrumb_labels: dict[str, BreadcrumbLabelsLangModel] | None = None

    @property
    def is_collection(self) -> bool:
        return self.collection_type is not None
```

**Removed from `CollectionConfigModel`:**
- `generate_listing: bool` → Collections always have listings
- `listing_page_id: str | None` → The page IS the listing
- `tags: list[TagDefinitionModel]` → Tags are simple metadata

**Deleted:** `TagDefinitionModel` class and all tag-related methods

### Phase 2: Config Loader

**Modified:** `scripts/validators/comprehensive_validator.py`

**Created unified loader:**
```python
def _load_pages_and_collections(self) -> None:
    """Load all pages and their collection items from unified structure."""
    pages_dir = self.config_dir / "pages"

    for file_path in pages_dir.iterdir():
        if file_path.is_dir():
            continue  # Skip collection item folders

        page_data = self._load_yaml_file(file_path)
        page_id = page_data['page_id']
        self.pages[page_id] = page_data

        # If collection, load items from pages/<page_id>-colllection/
        if page_data.get('collection_type'):
            self._load_collection_items(pages_dir, page_id, page_data)
```

**Added 404 buffer for missing references:**
```python
self.missing_references: list[dict] = []  # Collect, don't crash

# Example usage
self.missing_references.append({
    'type': 'author',
    'reference': 'john-doe',
    'referenced_by': 'blog/post.yaml',
    'suggestion': 'Create pages/authors-colllection/john-doe.yaml'
})
```

**Updated tag validation:** No longer requires tags collection, just validates tag count parity across languages.

### Phase 3: Config File Migration

**Migrated 5 collections (31 items total):**

| Collection | Items | Old Path | New Path |
|------------|-------|----------|----------|
| blog | 6 | `collections/blog/` | `pages/blog-colllection/` |
| authors | 2 | `collections/authors/` | `pages/authors-colllection/` |
| portfolio | 14 | `collections/portfolio/` | `pages/portfolio-colllection/` |
| events | 2 | `collections/events/` | `pages/events-colllection/` |
| shop | 7 | `collections/shop/` | `pages/shop-colllection/` |

**Deleted:** `collections/tags/` (tags are now just metadata fields)

**Result:** Deleted `collections/` folder entirely.

### Phase 4: Tests

**Updated:** 133 model tests to reflect new structure (all passing)

**Added:** Tests for:
- Collection detection via `is_collection` property
- page_id validation (reject `-colllection` suffix)
- Unified loading from `pages/` directory
- 404 buffer functionality

### Phase 5: Documentation

**Updated:**
- AI Config Guide (folder structure examples)
- Developer Guide (architecture section)
- ADR-004 (collection handling)
- CLAUDE.md (file locations)
- All references to old structure

---

## Consequences

### Positive

1. **Single source of truth:** Collection config lives with page config
2. **Simpler mental model:** Collections ARE pages (with items)
3. **Easier validation:** One folder structure to validate
4. **Better UX:** One file to edit for collection changes
5. **Cleaner codebase:** Removed `TagDefinitionModel` and tag methods
6. **Auto-folder creation:** Missing collection folders created automatically
7. **Better error handling:** 404 buffer prevents crashes on missing references

### Negative

1. **Breaking change:** Required migration of all existing configs
2. **Different suffix pattern:** `-colllection` (3 L's) is non-standard
3. **Larger page config files:** Collection fields add ~50 lines to page YAML

### Neutral

1. **File count:** Net reduction of 15 files (deleted 46, created 31)
2. **Learning curve:** New developers must learn the 3 L's pattern
3. **Migration effort:** One-time cost of ~2 hours per project

---

## Validation Results

**Full validation suite (2026-01-29):**
- ✅ 767/767 config checks passed
- ✅ 133/133 model tests passed
- ✅ All Pydantic sync tests passed
- ✅ MCP schemas regenerated (148 models)
- ✅ Zero stale references found

**Performance:** No measurable impact on generation time.

---

## Related Decisions

- **ADR-004:** Universal Collection Handling (updated to reflect unified structure)
- **ADR-005:** URL Flattening (unchanged - still applies to unified structure)
- **ADR-009:** Strategic Pivot to Config-Models-First (validated by this change)

---

## Migration Path for Other Projects

1. **Merge** `collections/<name>/_collection.yaml` → `pages/<name>.yaml`
2. **Move** `collections/<name>/*.yaml` → `pages/<name>-colllection/` (3 L's)
3. **Delete** `collections/tags/` (tags are just fields now)
4. **Remove** empty `collections/` folder
5. **Run** `just validate <project>` to verify

---

## Examples

### Before (Dual Structure)

**Page definition:**
```yaml
# pages/blog.yaml
page_id: blog
sections:
  - type: hero
    en: {title: "Blog"}
```

**Collection config (separate file):**
```yaml
# collections/blog/_collection.yaml
collection_type: blog
generate_listing: true
listing_page_id: blog
categories: [...]
```

**Items:**
```
collections/blog/post-1.yaml
collections/blog/post-2.yaml
```

### After (Unified Structure)

**Page with embedded collection config:**
```yaml
# pages/blog.yaml
page_id: blog
collection_type: blog           # Collection fields embedded
categories: [...]               # Collection config
pagination: {enabled: true}     # Collection config
sections:                       # Page content
  - type: hero
    en: {title: "Blog"}
```

**Items:**
```
pages/blog-colllection/post-1.yaml  (3 L's)
pages/blog-colllection/post-2.yaml  (3 L's)
```

---

## Future Considerations

1. **Visual editor:** Unified structure simplifies UI (edit one file)
2. **AI generation:** Simpler for AI to generate (fewer files to create)
3. **Multi-site:** Easier to copy collection configs between projects
4. **CMS integration:** Single webhook target for collection updates

---

**Approved by:** Development Team
**Implemented:** 2026-01-29
**Next Review:** When adding new collection types

---

*See `.sisyphus/plans/config-unification-refactor.md` for detailed implementation plan and phase-by-phase execution log.*
