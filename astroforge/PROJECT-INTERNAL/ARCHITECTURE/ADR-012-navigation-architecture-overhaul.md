# ADR-012: Navigation Architecture Overhaul

**Date:** 2026-02-09
**Status:** Accepted
**Phase:** D.2 - Dashboard Evolution
**Breaking Change:** YES

---

## 1. Context and Problem Statement

ASTROFORGE currently stores navigation configuration in `site_config.yaml`, which creates several critical limitations:

1. **Single Language Constraint**: `site_config.yaml` is intentionally single-language (default language only), but navigation labels need to be multilingual
2. **No Per-Route Overrides**: Cannot customize navigation for specific page routes (e.g., blog pages showing different nav than homepage)
3. **Limited Navigation Structures**: Cannot support mega menus, nested dropdowns, or complex navigation hierarchies
4. **No Per-Page CTA Control**: Cannot override CTA buttons (primary/secondary) on a per-page basis

**Current Architecture:**
```yaml
# config/project/site_config.yaml
navigation:
  main:
    - label: "Home"      # Single language only
      href: /
    - label: "Services"
      href: /services/
```

**Problems:**
- `label` is a string, not a multilingual dictionary
- All pages share the same navigation
- No support for mega menus or nested structures
- CTA buttons are global, cannot be customized per-page

This limitation prevents us from:
- Providing properly translated navigation labels
- Creating route-specific navigation (e.g., blog with category mega menu)
- Building complex navigation hierarchies for large sites
- Customizing call-to-action buttons per conversion funnel

## 2. Decision Drivers

* **Driver 1: Multilingual Requirement** - Navigation labels must be translatable like all other content
* **Driver 2: Route-Specific Customization** - Different site sections need different navigation (e.g., blog vs. services)
* **Driver 3: Complex Navigation Structures** - Need to support mega menus for content-heavy sites and programmatic SEO
* **Driver 4: Conversion Optimization** - Per-page CTA customization for sales funnels
* **Driver 5: Single Language site_config.yaml** - Keep site_config.yaml as single-language configuration file
* **Driver 6: SEO & UX Best Practices** - Modern websites require flexible navigation hierarchies

## 3. Considered Options

### Option 1: Keep Navigation in site_config.yaml with Multilingual Support

Add multilingual support directly to site_config.yaml navigation.

```yaml
# site_config.yaml
navigation:
  main:
    - label:
        en: "Home"
        sl: "Domov"
      href: /
```

*   **Pros:**
    *   Minimal migration effort
    *   Familiar location for navigation config
*   **Cons:**
    *   Violates single-language site_config.yaml principle
    *   Still no per-route override capability
    *   Doesn't solve mega menu or complex structure needs
    *   Makes site_config.yaml harder to read/maintain

### Option 2: Move Navigation to Dedicated navigation.yaml Files

Create separate `navigation.yaml` files for each route.

```yaml
# config/project/navigation/home.yaml
# config/project/navigation/blog.yaml
```

*   **Pros:**
    *   Clean separation of concerns
    *   Easy to find navigation configs
*   **Cons:**
    *   New directory structure to maintain
    *   Disconnected from page content
    *   Unclear which navigation applies to which pages
    *   Requires navigation resolution logic

### Option 3: Move Navigation to Pages (Chosen Option)

Store navigation configuration in page files themselves, starting with homepage as default.

```yaml
# config/project/pages/home.yaml
page_id: home
type: regular

navigation:
  main:
    - label:
        sl: "Domov"
        en: "Home"
      href: /
      mega_menu_enabled: true
      mega_menu:
        groups:
          - title:
              sl: "Kategorije"
              en: "Categories"
            items:
              - label:
                  sl: "SEO"
                  en: "SEO"
                href: /seo/
```

*   **Pros:**
    *   Navigation co-located with page content (better context)
    *   Natural multilingual support (pages are already multilingual)
    *   Easy per-route overrides (`navigation_override: true`)
    *   Simple inheritance model (homepage = default, pages can override)
    *   No new directory structure needed
    *   Clear which navigation applies where
*   **Cons:**
    *   Homepage file becomes larger (contains default nav)
    *   Breaking change - requires migration
    *   Navigation logic more complex (inheritance resolution)

## 4. Decision Outcome

**Chosen option:** Option 3 - Move Navigation to Pages

### Navigation Resolution Model

```
1. Homepage (pages/home.yaml) defines DEFAULT navigation
2. Any page can set navigation_override: true
3. Override applies to ALL pages matching that route prefix
4. More specific overrides win (e.g., /blog/category/ overrides /blog/)
```

**Example - Homepage Default:**
```yaml
# pages/home.yaml - Defines site-wide default navigation
navigation:
  main:
    - label:
        sl: "Domov"
        en: "Home"
      href: /
    - label:
        sl: "Storitve"
        en: "Services"
      href: /services/
  cta:
    primary:
      text:
        sl: "Kontakt"
        en: "Contact"
      href: /contact/
      enabled: true
```

**Example - Route Override:**
```yaml
# pages/blog.yaml - Override for all /blog/* routes
navigation_override: true
navigation:
  main:
    - label:
        sl: "Nazaj"
        en: "Back"
      href: /
    - label:
        sl: "Blog"
        en: "Blog"
      href: /blog/
      mega_menu_enabled: true
      keep_as_link: true
      mega_menu:
        groups:
          - title:
              sl: "Kategorije"
              en: "Categories"
            items:
              - label:
                  sl: "SEO"
                  en: "SEO"
                href: /seo/
                dropdown:
                  - label:
                      sl: "On-page SEO"
                      en: "On-page SEO"
                    href: /seo/on-page/
            button:
              text:
                sl: "Vse kategorije"
                en: "All Categories"
              href: /blog/categories/
              type: secondary
  cta:
    primary:
      enabled: false  # Disable CTA on blog
```

### Mega Menu Features

**Supported Structure:**
- **Max 4 groups** per nav item (prevents UI overload)
- **Each group can have:**
  - Optional title (can be title-less)
  - Optional items list (can have only button)
  - Optional CTA button at bottom (primary or secondary)
- **Each item can have:**
  - Simple dropdown (1 level deep)
  - Optional button at bottom of dropdown
- **Flexibility:**
  - `keep_as_link: true` - Nav item is clickable link, mega menu opens on hover
  - `keep_as_link: false` - Nav item only opens mega menu, not a link

### Positive Consequences

*   **Multilingual Navigation**: Navigation labels properly translated alongside page content
*   **Route-Specific Customization**: Blog can have different nav than homepage
*   **Mega Menu Support**: Complex navigation structures for content-heavy sites
*   **Per-Page CTA Control**: Optimize conversion buttons per funnel stage
*   **Co-located Configuration**: Navigation near page content improves maintainability
*   **Simple Inheritance**: Clear, predictable navigation resolution
*   **Single-Language site_config.yaml**: Keeps site-level config clean and simple
*   **Programmatic SEO Ready**: Can populate mega menus dynamically from categories

### Negative Consequences

*   **Breaking Change**: Existing sites need migration (`site_config.navigation` → `pages/home.navigation`)
*   **Homepage File Size**: Default navigation makes homepage YAML larger
*   **Migration Effort**: Requires migration script and testing
*   **Learning Curve**: Developers need to understand navigation inheritance
*   **Potential Confusion**: Navigation in pages might not be obvious at first

## 5. Implementation Plan

### Phase 1: Pydantic Models (Week 1)
1. Create `src_py/config_models/navigation/mega_menu.py`
   - `NavButtonModel` - CTA buttons
   - `SimpleDropdownItemModel` - Simple dropdown items
   - `MegaMenuItemModel` - Mega menu items with optional dropdown
   - `MegaMenuGroupModel` - Mega menu groups (columns)
   - `MegaMenuModel` - Complete mega menu structure
   - `MainNavItemModel` - Main nav items with mega menu support
   - `NavCTAConfigModel` - Primary/secondary CTA config
   - `NavigationConfigModel` - Complete navigation structure
2. Add `PageNavigationMixin` to `PageConfig`
   - `navigation: NavigationConfigModel | None`
   - `navigation_override: bool`
3. Add validation rules
   - Max 4 groups per mega menu
   - Groups must have items or button (or both)
   - `keep_as_link=True` requires `href`

### Phase 2: Migration Script (Week 1)
1. Create `scripts/migrate_navigation.py`
   - Read `site_config.yaml` navigation
   - Extract navigation structure
   - Convert to multilingual format
   - Write to `pages/home.yaml`
   - Backup original configs
2. Add validation
   - Verify migration correctness
   - Check no data loss
   - Validate against new Pydantic models

### Phase 3: Navigation Resolution Engine (Week 1)
1. Implement `resolve_navigation_for_url(url, config)`
   - Find all pages with navigation defined
   - Get homepage default navigation
   - Find override pages matching URL
   - Return most specific override
2. Add caching for performance
3. Add unit tests

### Phase 4: Generator Updates (Week 1-2)
1. Update Astro template generator
   - Use resolved navigation per page
   - Render mega menus
   - Render CTAs
2. Update dashboard visualization
   - Show navigation config in page inspector
   - Highlight navigation overrides
3. Update MCP server schema

### Phase 5: Documentation & Testing (Week 1)
1. Update `DEVELOPER-GUIDE.md`
   - Navigation architecture
   - How to override navigation
   - Mega menu examples
2. Update `AI-CONFIG-GUIDE/`
   - Navigation field documentation
   - Mega menu structure
   - CTA configuration
3. Create migration guide
4. Add comprehensive tests
   - Navigation resolution
   - Mega menu rendering
   - CTA overrides

### Phase 6: Rollout (Week 1)
1. Run migration script on `tejl-agency`
2. Test generated site
3. Verify all navigation works
4. Deploy to staging
5. Production rollout

## 6. Validation

**Success Criteria:**

1. **Multilingual Navigation**
   - All nav labels properly translated
   - No English labels in Slovenian pages

2. **Route Overrides Working**
   - `/blog/*` shows blog-specific navigation
   - Other routes show default homepage navigation

3. **Mega Menus Functional**
   - Groups render as columns
   - Dropdowns work (1 level deep)
   - Buttons at bottom of groups

4. **Performance**
   - Navigation resolution <10ms per page
   - No regression in generation time

5. **Migration Success**
   - Zero data loss during migration
   - All existing sites continue to work
   - No broken navigation links

**Metrics to Monitor:**

- Navigation resolution time per page generation
- Number of navigation override pages
- Mega menu usage (how many sites use it)
- CTA conversion rates (A/B test per-page CTAs vs global)

---

## References

- Related: ADR-004 (Universal Collection Handling)
- Related: ADR-010 (Config System Unification)
- Phase D Specification: `PROJECT-INTERNAL/MANAGEMENT/PHASE-D-SPECIFICATION.md`
- Implementation: Work Order WO-017 (D.2.3 - Navigation Architecture Overhaul)
- Migration Script: `scripts/migrate_navigation.py` (to be created)

---

## Migration Notes

**For Existing Sites:**

1. Run migration script: `poetry run python scripts/migrate_navigation.py --project tejl-agency`
2. Review generated `pages/home.yaml` navigation section
3. Test site generation: `just web tejl-agency`
4. Verify navigation works in all languages
5. Commit changes

**Backward Compatibility:**

- **Deprecation Period:** 2 months (March-April 2026)
- **During Deprecation:**
  - Generator checks both `site_config.navigation` and `pages/home.navigation`
  - Logs warning if using old location
  - Auto-migration on first generation
- **After Deprecation:**
  - `site_config.navigation` throws validation error
  - Must use `pages/*/navigation`

**Breaking Change Notice:**

This is a **breaking change** that requires manual intervention:
- Sites using `site_config.yaml` navigation will break
- Migration script must be run
- Config validation will fail until migrated
- No automatic fallback after deprecation period
