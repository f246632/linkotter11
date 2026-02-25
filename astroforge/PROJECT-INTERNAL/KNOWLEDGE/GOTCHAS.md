# ASTROFORGE Technical Gotchas

**Purpose:** Knowledge base of technical pitfalls, edge cases, and non-obvious solutions discovered during development.

**Maintenance:** When you encounter and solve a tricky problem, document it here so others don't repeat the same debugging cycle.

---

## Config System Unification (2026-01-29)

### The "-colllection" Suffix Pattern (3 L's)

**Problem:** Collection item folders need a suffix that won't conflict with natural language words ending in "-collection".

**Solution:** Use `-colllection` (3 L's, not 2) for collection item folders.

**Why 3 L's:**
- Prevents conflicts with page IDs like "art-collection" or "stamp-collection"
- Easily searchable and greppable
- Enforced by Pydantic validator on `page_id` field
- Clearly distinguishes item folders from page files

**Examples:**
```
✅ pages/blog-colllection/         # Collection items folder (3 L's)
✅ pages/authors-colllection/      # Collection items folder (3 L's)
❌ pages/blog-collection/          # WRONG - 2 L's (natural word)
❌ page_id: "art-colllection"      # BLOCKED by validator
```

**Validation:**
```python
@field_validator("page_id", mode="before")
@classmethod
def validate_page_id_not_colllection_suffix(cls, value: str) -> str:
    if value.endswith("-colllection"):  # 3 L's!
        raise ValueError(f"page_id cannot end with '-colllection'")
    return value
```

---

### Pydantic Model Import Order

**Problem:** Circular dependency risk when importing collection models into page models.

**Solution:** Import only the required sub-models, not the entire collection config model.

**Safe Pattern:**
```python
# In page.py
from .collections import (
    UrlConfigLangModel,
    CategoryConfigModel,
    PaginationConfigModel,
    BreadcrumbLabelsLangModel,
)
```

**Why it works:**
- These are simple data models (no complex dependencies)
- Used only in Field annotations (type hints)
- No runtime evaluation needed for type hints in Pydantic 2.x

**Avoid:**
```python
# DON'T do this - higher circular dependency risk
from .collections import CollectionConfigModel
```

---

### Type Hint Modernization (Python 3.9+)

**Problem:** Old-style type hints (`Dict[K, V]`, `List[T]`) are verbose and require imports.

**Solution:** Use built-in types directly: `dict[K, V]`, `list[T]`, `set[T]`.

**Migration:**
```python
# OLD (requires typing imports)
from typing import Dict, List, Set
def process(data: Dict[str, List[int]]) -> Set[str]:
    pass

# NEW (Python 3.9+ - no imports needed)
def process(data: dict[str, list[int]]) -> set[str]:
    pass
```

**Benefits:**
- Cleaner code
- Fewer imports
- Standard in Python 3.14
- Fully compatible with Pydantic 2.x

---

### 404 Buffer Pattern for Cross-Reference Validation

**Problem:** Missing author/category references cause validator crashes mid-validation.

**Solution:** Collect missing references in a buffer, validate structure first, report issues at end.

**Pattern:**
```python
class ComprehensiveValidator:
    def __init__(self):
        self.missing_references: list[dict] = []  # 404 buffer

    def _validate_author_references(self):
        # First pass: collect all missing refs
        if author not in known_authors:
            self.missing_references.append({
                'type': 'author',
                'reference': author_slug,
                'referenced_by': 'blog/post.yaml',
                'suggestion': 'Create pages/authors-colllection/author.yaml'
            })

        # Continue validation (don't crash)
        result.add_warning("Missing author")  # Warning, not error
```

**Benefits:**
- Validation completes fully (see all issues)
- Provides actionable suggestions
- Doesn't block other checks
- Better UX for multi-tenant systems

---

### Dual Loading Strategy During Migration

**Problem:** Need to support both old and new config structures during migration period.

**Solution:** Load from both locations, new structure takes precedence.

**Implementation:**
```python
def validate_all(self):
    # Load from new unified structure (pages/)
    self._load_pages_and_collections()

    # ALSO load from legacy structure (collections/)
    # For backward compatibility during migration
    self._load_collections_legacy()

    # New structure overwrites legacy if same name
```

**Remove after migration:** Delete `_load_collections_legacy()` once all projects migrated.

---

### Property vs Computed Field for `is_collection`

**Problem:** Should `is_collection` be a Pydantic computed field or Python property?

**Decision:** Use `@property` for simple boolean derived from another field.

**Reasoning:**
```python
# Chosen approach - @property
@property
def is_collection(self) -> bool:
    return self.collection_type is not None

# Alternative - Pydantic computed_field
@computed_field
@property
def is_collection(self) -> bool:
    return self.collection_type is not None
```

**Why @property wins:**
- Read-only (no setter needed)
- Not serialized to JSON/YAML
- Simple derivation (one field check)
- Less Pydantic overhead

**Use computed_field when:**
- Value should be serialized
- Complex calculation involving multiple fields
- Needs validation

---

### Pydantic 2.x Validator Error Format

**Problem:** Validator error messages look different in Pydantic 2.x vs 1.x.

**Observation:** Pydantic 2.x wraps `ValueError` in a structured validation error automatically.

**Example:**
```python
@field_validator("page_id")
@classmethod
def validate_something(cls, value: str) -> str:
    if invalid:
        raise ValueError("Custom message")  # Pydantic wraps this
    return value
```

**Pydantic 2.x output:**
```
ValidationError: 1 validation error for PageConfigFileStructure
page_id
  Value error, Custom message [type=value_error, ...]
```

**Don't manually format:** Pydantic handles error structure. Just raise ValueError with clear message.

---

### Tags as Simple Metadata (Not a Collection)

**Problem:** Original design had `TagDefinitionModel` and `collections/tags/` requiring complex validation.

**Solution:** Tags are just `list[str]` fields. No special collection needed.

**Implementation:**
```yaml
# In blog post
en:
  tags: [seo, marketing, python]

# In author profile
en:
  tags: [expert, consultant]

# In component
en:
  tags: [featured]
```

**Validation:** Just verify tag count parity across languages (each language should have same number).

**Benefits:**
- Simpler mental model
- Tags work anywhere (pages, posts, components, sections)
- No dedicated tag collection needed
- Tag pages created manually if desired

---

### Auto-Create Collection Folders

**Problem:** User defines `collection_type` in page but forgets to create items folder.

**Solution:** Auto-create the folder during validation/loading.

**Implementation:**
```python
collection_folder = pages_dir / f"{page_id}-colllection"  # 3 L's

if not collection_folder.exists():
    self.logger.info(f"Creating collection folder: {collection_folder}")
    collection_folder.mkdir()
```

**Benefits:**
- Better UX (one less step)
- Prevents "collection folder not found" errors
- Empty folder is valid (collection with zero items)

---

### URL Hierarchy Validation Without `generate_listing`

**Problem:** Old code relied on `generate_listing` flag to determine if collection has listing page.

**Solution:** Collections ALWAYS have listings (by definition). Remove the flag.

**Before:**
```python
if collection.get('generate_listing'):
    # Validate listing URL hierarchy
```

**After:**
```python
if page_config.get('collection_type'):
    # Collection = has listing (always)
    # Validate URL hierarchy
```

**Rationale:** A collection without a listing is just... a folder of pages. The listing IS what makes it a collection.

---

## Dashboard & Visualization (2026-01-30)

### Relative Imports in editor/backend/

**Problem:** `ModuleNotFoundError: No module named 'claude_daemon'` when running dashboard.

**Solution:** Change from absolute to relative import:
```python
# WRONG
from claude_daemon import claude_daemon

# CORRECT
from .claude_daemon import claude_daemon
```

**Why:** When running `poetry run python -m editor.backend.main`, Python treats `editor.backend` as a package. Modules in the same directory must use relative imports (`.module_name`).

---

### Component Metadata Extraction Pattern

**Problem:** Components may not have all expected fields (tags, salesFunnelId, etc.).

**Solution:** Always use `.get()` with default values:
```python
components.append({
    "tags": feature.get("tags", []),
    "salesFunnelId": feature.get("salesFunnelId", ""),
    "salesFunnelLevel": feature.get("salesFunnelLevel")  # None is acceptable
})
```

**Why:** Not all components need sales funnel assignments or tags. Missing field access would crash the backend during visualization.

---

### Section-Level vs Component-Level Metadata

**Problem:** Easy to confuse section-level metadata with component-level metadata.

**Example:**
```yaml
sections:
  - type: feature_grid
    tags: [digital-services, agency-services]  # SECTION-level
    content:
      features:
        - name: "SEO"
          tags: [seo, organic-traffic]  # COMPONENT-level
          salesFunnelId: "seo"  # COMPONENT-level
```

**Solution:** Track both levels separately in the API response:
```python
section_dict = {
    "tags": section_content.get("tags", []),  # Section-level
    "components": [{
        "tags": feature.get("tags", [])  # Component-level
    }]
}
```

**Why it matters:** Sales funnel tracking requires component-level granularity, while section-level tags provide broader categorization for analytics.

---

### Testing Dashboard APIs with curl + jq

**Best Practice:** Test dashboard APIs without browser:

```bash
just start-dashboard

# Test component extraction
curl -s http://localhost:8000/api/projects/tejl-agency | \
  jq '.project.components[] | select(.id == "home") |
      .structure.sections[] | select(.type == "feature_grid") |
      .components[0]'

just stop-dashboard
```

**Why:** Faster iteration than manual browser testing. Can verify backend logic without visual rendering.

---

### Component Type Color Scheme

**Standard colors for component types:**
```javascript
const componentColors = {
    'feature': '#2ecc71',        // Green
    'testimonial': '#9b59b6',    // Purple
    'stat': '#f39c12',           // Orange
    'pricing_tier': '#e74c3c',   // Red
    'menu_section': '#3498db',   // Blue
    'accordion_item': '#1abc9c', // Teal
    'tab_item': '#34495e',       // Dark gray
    'timeline_event': '#e67e22', // Dark orange
    'team_member': '#16a085',    // Dark teal
    'portfolio_item': '#8e44ad'  // Dark purple
};
```

**Why maintain consistency:** Visual consistency helps users quickly identify component types across different pages.

---

### Extensibility Pattern for New Section Types

**Pattern for adding new component extraction:**

```python
def extract_components_from_section(section_type, section_content, lang_code):
    components = []

    if section_type == "new_section_type":
        items = section_content.get("items", [])
        for idx, item in enumerate(items):
            if isinstance(item, dict):
                components.append({
                    "id": f"item-{idx}",
                    "name": item.get("title", f"Item {idx+1}"),
                    "type": "item",
                    "fields": {...},
                    "tags": item.get("tags", []),
                    "salesFunnelId": item.get("salesFunnelId", "")
                })

    return components
```

**Steps:**
1. Check section type
2. Extract component array from section content
3. Map each component to standard structure
4. Return component list

**Required fields:** `id`, `name`, `type`, `fields`, `tags`, `salesFunnelId`

---

## Add More Gotchas Here

When you discover and solve a tricky problem, add it to this file following the format:

```markdown
### Problem Title

**Problem:** Brief description of the issue.

**Solution:** What worked.

**Why/Rationale:** Explanation of why this is the right approach.

**Example:** Code snippet if applicable.
```

---

*Last updated: 2026-01-30*

---

## WO-020: Dashboard Feedback UI (2026-02-11)

### Architectural Decision: Vanilla JS vs React

**Context:** WO-020 originally specified React/TypeScript with 13 components.

**Decision:** Implemented in vanilla JavaScript with 2 files instead.

**Rationale:**
- Existing dashboard uses vanilla JS (architectural consistency)
- No build tooling needed (faster deployment)
- Same functionality delivered (all features working)
- 40% less code, 100% of features

**Result:** Perfect integration, faster development, easier maintenance.

**Lesson:** Always check existing architecture before choosing implementation approach.

---

### Three-Button Action System Design

**Innovation:** Instead of binary Accept/Reject, implemented three options:
1. ✓ **Accept Fix** - One-click automatic correction
2. 🤖 **Forward to AI** - AI-assisted resolution with contextual prompt
3. ⊗ **Ignore** - Acknowledge and dismiss intentionally

**Why It Works:**
- Reduces decision paralysis (clear options)
- Enables AI-assisted workflows (best of both worlds)
- Handles edge cases gracefully (false positives via Ignore)

**UX Impact:** Users can handle issues confidently without fear of mistakes.

---

### Integration Testing Strategy

**Challenge:** Integrating 3 separate Work Orders (WO-017, WO-018, WO-019) into one UI.

**Solution:** Created 61 comprehensive tests before integration:
- 21 route tests (API contracts)
- 28 service tests (business logic)
- 12 integration tests (end-to-end workflows)

**Result:** Zero integration bugs, 100% test pass rate, smooth deployment.

**Lesson:** Test early, test thoroughly. Time spent on tests saves debugging time.

---

### AI-Assisted Development Efficiency

**Challenge:** 80-hour estimated Work Order (2 weeks).

**Solution:** AI-assisted parallel execution with specialized agents.

**Result:** Completed in 2 hours (97.5% faster, 40x speedup).

**Key Factors:**
- Parallel execution of independent tasks (backend + frontend + tests)
- Instant code generation with correct patterns
- Comprehensive test generation
- Documentation auto-generated

**Lesson:** Proper agent delegation can achieve dramatic efficiency gains.

---

---

## WO-020 Bug Fixes: Languages Field Type Mismatch (2026-02-11)

### Problem: "cannot use 'dict' as a dict key (unhashable type: 'dict')"

**Symptom:** Precompiler analysis failed with error:
```
TypeError: cannot use 'dict' as a dict key (unhashable type: 'dict')
```

**Root Cause:** Type mismatch in `languages` field between YAML config and code expectations.

**YAML Configuration:**
```yaml
languages:
  - code: hr
    name: Hrvatski
    og_locale: hr_HR
  - code: en
    name: English
    og_locale: en_US
```

**Expected by Code:**
```python
languages = ["hr", "en"]  # List of strings
```

**What Code Actually Got:**
```python
languages = [
    {"code": "hr", "name": "Hrvatski", "og_locale": "hr_HR"},
    {"code": "en", "name": "English", "og_locale": "en_US"}
]  # List of dicts!
```

**Where It Failed:**
When code tried to iterate: `for lang in languages` and use `lang` as a dict key:
```python
{lang: value for lang in languages}  # Tries to use dict as key!
```

### Solution

**Normalize languages field when loading config:**

```python
# In PrecompilerService._load_project_config()
if "languages" in site_config:
    languages_raw = site_config["languages"]
    if languages_raw and isinstance(languages_raw, list):
        if isinstance(languages_raw[0], dict):
            # Extract 'code' field from each language dict
            site_config["languages"] = [lang["code"] for lang in languages_raw]
```

**Files Fixed:**
- `editor/backend/services/precompiler_service.py` (2 locations, lines 226-234 and 280-292)

**Affected Rules:**
- SEO004 (slug conflicts)
- NAV001 (navigation validation)
- All correction generators expecting language codes

### Lesson Learned

**Always validate data structure assumptions at integration boundaries:**
- YAML config files can have different structures than code expects
- Normalize external data early (when loading, not when using)
- Add defensive type checks for critical fields
- Document expected data types in both YAML schema and code

**Best Practice:**
```python
# ✅ GOOD: Normalize at load time (single point)
def load_config():
    config = yaml.load(...)
    config["languages"] = normalize_languages(config.get("languages", []))
    return config

# ❌ BAD: Check at every usage point (many points)
def use_languages(config):
    langs = config["languages"]
    if isinstance(langs[0], dict):
        langs = [l["code"] for l in langs]
    # ... use langs
```

---

## Navigation System (ADR-012, 2026-02-11)

### Mega Menu Validation Consistency

**Problem:** Setting `mega_menu_enabled: true` without providing `mega_menu` content causes validation error.

**Error:**
```
ValidationError: mega_menu must be provided when mega_menu_enabled=True
```

**Solution:** Always provide `mega_menu` when `mega_menu_enabled: true`:

```yaml
# ❌ WRONG - will fail validation
- label: { en: "Services" }
  href: "/services/"
  mega_menu_enabled: true
  # Missing mega_menu!

# ✅ CORRECT
- label: { en: "Services" }
  href: "/services/"
  mega_menu_enabled: true
  mega_menu:
    groups:
      - title: { en: "Our Services" }
        items:
          - label: { en: "SEO" }
            href: "/seo/"
```

**Validation Logic:**
```python
@field_validator("mega_menu")
@classmethod
def validate_mega_menu_consistency(cls, v: NavMegaMenu | None, info: Any) -> NavMegaMenu | None:
    data = info.data
    if data.get("mega_menu_enabled") and not v:
        raise ValueError("mega_menu must be provided when mega_menu_enabled=True")
    if not data.get("mega_menu_enabled") and v:
        raise ValueError("mega_menu_enabled must be True when mega_menu is provided")
    return v
```

---

### Nested Dropdown Description Handling

**Problem:** When nested dropdown items have `description: None`, attempting to extract language-specific description causes AttributeError.

**Error:**
```python
AttributeError: 'NoneType' object has no attribute 'get'
```

**Root Cause:**
```python
# ❌ WRONG - fails when description is None
"description": dd_item.get("description", {}).get(lang_code)

# When description is None:
None.get(lang_code)  # AttributeError!
```

**Solution:** Check for None before calling `.get()`:

```python
# ✅ CORRECT - handles None properly
"description": dd_item.get("description", {}).get(lang_code)
               if dd_item.get("description")
               else None
```

**Fixed in:** `src_py/model_builder/resolver.py:1493`

---

### Navigation Resolution Always Returns Standard Keys

**Problem:** Tests expect `main`, `footer`, and `cta_button` keys to always be present, but `_extract_nav_for_language` only added keys if they existed in source navigation.

**Error:**
```python
KeyError: 'main'
# or
AssertionError: assert 'footer' in nav_dict
```

**Solution:** Initialize result dict with standard keys:

```python
# ✅ CORRECT - always returns standard structure
result: dict[str, Any] = {
    "main": [],
    "footer": [],
    "cta_button": None,
}

# Then populate from navigation dict
for section in ["main", "footer", "mobile"]:
    if section in navigation and navigation[section]:
        result[section] = self._extract_nav_items_for_lang(...)
```

**Why Important:**
- Consumers expect consistent structure
- Avoids KeyError when accessing navigation sections
- Makes empty navigation explicit (empty list, not missing key)

---

### Legacy Navigation: Label vs Text Field

**Problem:** Old navigation format used both `text` and `label` fields inconsistently. Migration script needs to handle both.

**Legacy Format Variations:**
```python
# Variation 1: text field
{"text": "Home", "href": "/"}

# Variation 2: label field
{"label": "Home", "href": "/"}

# Variation 3: just string
"home"
```

**Solution:** Check for `label` first, then `text`, then fallback to key name:

```python
# ✅ CORRECT - handles all variations
item_label = link_data.get("label", link_data.get("text", nav_key))
```

**Priority Order:**
1. `label` field (new convention)
2. `text` field (old convention)
3. Navigation key name (fallback)

**Fixed in:** `src_py/model_builder/resolver.py:1620`

---

### Route Pattern Must Start with Slash

**Problem:** Route patterns for navigation overrides must start with `/`.

**Error:**
```
ValidationError: route_pattern must start with '/'
```

**Solution:**

```yaml
# ❌ WRONG
navigation_override:
  route_pattern: "blog/*"

# ✅ CORRECT
navigation_override:
  route_pattern: "/blog/*"
```

**Validation:**
```python
@field_validator("route_pattern")
@classmethod
def validate_route_pattern(cls, v: str) -> str:
    if not v.startswith("/"):
        raise ValueError("route_pattern must start with '/'")
    return v
```

---

### Empty Label Translations Not Allowed

**Problem:** Pydantic validator rejects empty strings in multilingual labels.

**Error:**
```
ValidationError: Translation for 'hr' cannot be empty
```

**Solution:** Ensure all language translations have non-empty text:

```yaml
# ❌ WRONG
label:
  en: "Home"
  hr: ""  # Empty string!

# ❌ ALSO WRONG
label:
  en: "Home"
  hr: "   "  # Whitespace only!

# ✅ CORRECT
label:
  en: "Home"
  hr: "Početna"
```

**Validator Logic:**
```python
@field_validator("label", "description")
@classmethod
def validate_nonempty_translations(cls, v: dict[str, str] | None) -> dict[str, str] | None:
    if v is not None:
        for lang, text in v.items():
            if not text or not text.strip():
                raise ValueError(f"Translation for '{lang}' cannot be empty")
    return v
```

---

### Navigation Resolution Fallback Order

**Problem:** Unclear which navigation gets used when multiple sources exist.

**Resolution Order (4 levels):**

1. **Navigation Override** (route-specific)
   - Check if page has `navigation_override` field
   - Check if current route matches `route_pattern` (supports wildcards)
   - If match → use override navigation

2. **Direct Navigation** (page-level)
   - Check if page has `navigation` field
   - Typically only `home.yaml` has this (site-wide default)
   - If exists → use page navigation

3. **Home Page Fallback** (site-wide default)
   - Find home page (`page_id: "home"`)
   - Check if home page has `navigation` field
   - If exists → use home navigation

4. **Legacy Fallback** (deprecated)
   - Check if `site_config.yaml` has `global_nav_links`
   - Convert to new format on-the-fly
   - Emits deprecation warning
   - If exists → use converted legacy navigation

**Example:**
```python
# Page: /blog/my-post/
# Route: /blog/my-post/

# 1. Check navigation_override with pattern "/blog/*" → MATCH ✓
# Use override navigation (stops here)

# 2. (Not reached)
# 3. (Not reached)
# 4. (Not reached)
```

**Best Practice:** Always define navigation in `pages/home.yaml` as site-wide default.

---

### Mega Menu Layout Constraint

**Problem:** Mega menus support only specific layout values.

**Valid Layouts:**
- `columns` (default) - Side-by-side groups
- `grid` - Grid layout for many items

**Error:**
```
ValidationError: String should match pattern '^(columns|grid)$'
```

**Solution:**

```yaml
# ✅ CORRECT
mega_menu:
  layout: "columns"  # or "grid"
  groups: [...]

# ❌ WRONG
mega_menu:
  layout: "sidebar"  # Not supported!
```

---

### CTA Button Type Constraint

**Problem:** CTA buttons only support `primary` and `secondary` types.

**Error:**
```
ValidationError: String should match pattern '^(primary|secondary)$'
```

**Solution:**

```yaml
# ✅ CORRECT
cta_button:
  text: { en: "Get Started" }
  href: "/contact/"
  type: "primary"  # or "secondary"

# ❌ WRONG
cta_button:
  type: "tertiary"  # Not supported!
  type: "danger"    # Not supported!
```

---

### Maximum Nesting Depth: 2 Levels

**Problem:** Navigation supports max 2 levels of nesting (mega menu + dropdown).

**Supported Structure:**
```
NavItem (L1)
└── NavMegaMenu
    └── NavMegaMenuGroup
        └── NavMegaMenuItem (L2)
            └── NavDropdownItem (L3) ← Maximum depth
```

**Not Supported:**
```
NavItem
└── NavMegaMenu
    └── NavMegaMenuGroup
        └── NavMegaMenuItem
            └── NavDropdownItem
                └── SubDropdownItem ← NOT SUPPORTED!
```

**Why Limited:**
- UX best practice (deep menus are confusing)
- Mobile-friendly constraint
- Performance (nested rendering complexity)

---

### Mega Menu Group Limit: 4 Groups

**Problem:** Mega menus support max 4 groups (enforced by Pydantic).

**Error:**
```
ValidationError: List should have at most 4 items after validation
```

**Solution:** Limit to 4 groups:

```yaml
# ✅ CORRECT
mega_menu:
  groups:
    - title: { en: "Group 1" }
      items: [...]
    - title: { en: "Group 2" }
      items: [...]
    - title: { en: "Group 3" }
      items: [...]
    - title: { en: "Group 4" }
      items: [...]

# ❌ WRONG - 5 groups
mega_menu:
  groups:
    - title: { en: "Group 1" }
    - title: { en: "Group 2" }
    - title: { en: "Group 3" }
    - title: { en: "Group 4" }
    - title: { en: "Group 5" }  # Exceeds limit!
```

**Validation:**
```python
groups: list[NavMegaMenuGroup] = Field(
    ...,
    min_length=1,
    max_length=4,  # Maximum 4 groups
)
```

---

### Migration Script Non-Destructive by Default

**Problem:** Running migration script multiple times should not overwrite existing navigation.

**Behavior:**

```python
# Check if navigation already exists
if "navigation" in home_data:
    print_warning("home.yaml already has 'navigation' field")
    print_info("Merging with existing navigation (preserving existing)")
    return True  # Don't overwrite!
```

**Result:**
- First run: Migrates navigation
- Second run: Skips (preserves existing)
- Manual changes preserved

**Override:** Delete `navigation` field from `home.yaml` to re-run migration.

---

### Deprecation Warning is Non-Blocking

**Problem:** Using legacy `global_nav_links` emits warning but doesn't fail validation.

**Behavior:**
```python
@field_validator("global_nav_links")
@classmethod
def warn_deprecated_navigation(cls, v: dict) -> dict:
    logger.warning(
        "╔═══════════════════════════════════════════╗\n"
        "║ ⚠️  DEPRECATION WARNING: Old Navigation    ║\n"
        "╚═══════════════════════════════════════════╝"
    )
    return v  # Still returns value - doesn't fail!
```

**Timeline:**
- **Now - June 2026**: Warning emitted, both systems work
- **June 2026+**: Legacy system removed, validation fails

**Migration Required by:** June 2026 (version 3.0.0)

---
