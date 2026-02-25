# Navigation Migration Guide

**ADR-012 | Phase D.2.3 | Breaking Change**

This guide explains how to migrate from the deprecated `global_nav_links` navigation system to the new multilingual navigation architecture.

---

## Table of Contents

1. [Overview](#overview)
2. [Why Migrate?](#why-migrate)
3. [Migration Timeline](#migration-timeline)
4. [Automatic Migration](#automatic-migration)
5. [Manual Migration](#manual-migration)
6. [New Navigation Features](#new-navigation-features)
7. [Examples](#examples)
8. [Troubleshooting](#troubleshooting)

---

## Overview

The old navigation system stored navigation in `site_config.yaml` as `global_nav_links`, with a simple key-value structure per language. The new system uses:

- **Location**: `pages/home.yaml` (page-level, not site-level)
- **Format**: Pydantic models with full validation
- **Features**: Multilingual mega menus, nested dropdowns, per-route overrides
- **Architecture**: ADR-012 compliant

---

## Why Migrate?

### Problems with Old System

1. **Limited**: Only simple links, no dropdowns or mega menus
2. **Site-wide only**: No per-page or per-route navigation
3. **Validation**: Weak validation, easy to break
4. **Mixing concerns**: Site config shouldn't define navigation structure

### Benefits of New System

1. **Multilingual mega menus**: Up to 4 groups with nested content
2. **Nested dropdowns**: 2 levels of navigation hierarchy
3. **Per-route overrides**: Different navigation for `/blog/*` routes
4. **CTA buttons**: Global and per-group call-to-action buttons
5. **Full validation**: Pydantic models catch errors early
6. **Type safety**: MyPy strict compliance

---

## Migration Timeline

| Phase | Duration | Status |
|-------|----------|--------|
| **Grace Period** | Feb 2026 - June 2026 | Both systems work |
| **Deprecation Warnings** | Feb 2026 onwards | Logged at validation |
| **Breaking Change** | June 2026 (v3.0.0) | Old system removed |

**Action Required**: Migrate by **June 2026**

---

## Automatic Migration

### Using the Migration Script

The easiest way to migrate is using the automated script:

```bash
# Single project
poetry run python scripts/migrate_navigation.py config/my-project/

# Batch migration (all projects)
poetry run python scripts/migrate_navigation.py config/ --batch

# Dry run (preview changes)
poetry run python scripts/migrate_navigation.py config/my-project/ --dry-run
```

### What the Script Does

1. ✅ Reads `site_config.yaml` to find `global_nav_links`
2. ✅ Converts to new `NavigationConfig` format
3. ✅ Creates backup of `pages/home.yaml` if exists
4. ✅ Writes `navigation` field to `pages/home.yaml`
5. ✅ Adds deprecation comment to `site_config.yaml`
6. ✅ Non-destructive (preserves existing navigation)

### Script Output

```
╔══════════════════════════════════════════════════════════════╗
║ Navigation Migration Script - ADR-012                       ║
╚══════════════════════════════════════════════════════════════╝

ℹ Processing: config/tejl-agency
ℹ Found 2 language variants
ℹ Converting to new NavigationConfig format...
✓ Created backup: home.backup_20260211_184530.yaml
✓ Wrote navigation to: config/tejl-agency/pages/home.yaml
✓ Added deprecation notice to site_config.yaml
✓ Migration complete for tejl-agency
```

---

## Manual Migration

If you prefer manual migration or need custom structure:

### Step 1: Identify Old Navigation

**Old format** (in `site_config.yaml`):

```yaml
global_nav_links:
  en:
    home: "home"
    services: "services"
    about: "about"
  hr:
    home: "pocetna"
    services: "usluge"
    about: "o-nama"
```

### Step 2: Create New Navigation

**New format** (in `pages/home.yaml`):

```yaml
navigation:
  main:
    - label:
        en: "Home"
        hr: "Početna"
      href: "/"
      mega_menu_enabled: false

    - label:
        en: "Services"
        hr: "Usluge"
      href: "/services/"
      mega_menu_enabled: false

    - label:
        en: "About"
        hr: "O nama"
      href: "/about/"
      mega_menu_enabled: false
```

### Step 3: Remove Old Navigation

Add deprecation notice to `site_config.yaml`:

```yaml
# DEPRECATED: global_nav_links has been migrated to pages/home.yaml
# This field will be removed in version 3.0.0 (June 2026)
# See ADR-012 for details
global_nav_links:
  # ... keep for now, will be removed in v3.0.0
```

### Step 4: Test

```bash
# Validate new config
just validate my-project

# Generate site
just web my-project
```

---

## New Navigation Features

### Basic Navigation

Simple links with multilingual labels:

```yaml
navigation:
  main:
    - label:
        en: "Home"
        hr: "Početna"
      href: "/"
      mega_menu_enabled: false
```

### Mega Menu (Single Group)

Expandable menu with grouped items:

```yaml
navigation:
  main:
    - label:
        en: "Services"
        hr: "Usluge"
      href: "/services/"
      mega_menu_enabled: true
      keep_as_link: true  # Parent is clickable
      mega_menu:
        groups:
          - title:
              en: "Our Services"
              hr: "Naše usluge"
            items:
              - label:
                  en: "SEO"
                  hr: "SEO"
                href: "/seo/"
                description:
                  en: "Search engine optimization"
                  hr: "Optimizacija pretraživača"

              - label:
                  en: "Web Design"
                  hr: "Web dizajn"
                href: "/design/"
```

### Mega Menu (Multiple Groups)

Up to 4 groups displayed side-by-side:

```yaml
navigation:
  main:
    - label:
        en: "Services"
        hr: "Usluge"
      href: "/services/"
      mega_menu_enabled: true
      mega_menu:
        layout: "columns"  # or "grid"
        groups:
          - title:
              en: "Marketing"
              hr: "Marketing"
            items:
              - label:
                  en: "SEO"
                  hr: "SEO"
                href: "/seo/"

          - title:
              en: "Development"
              hr: "Razvoj"
            items:
              - label:
                  en: "Web Apps"
                  hr: "Web aplikacije"
                href: "/apps/"
```

### Nested Dropdown (2 Levels)

Mega menu item with second-level dropdown:

```yaml
navigation:
  main:
    - label:
        en: "Products"
        hr: "Proizvodi"
      href: "/products/"
      mega_menu_enabled: true
      mega_menu:
        groups:
          - title:
              en: "Categories"
              hr: "Kategorije"
            items:
              - label:
                  en: "Software"
                  hr: "Softver"
                href: "/software/"
                dropdown:  # Second level
                  - label:
                      en: "SaaS"
                      hr: "SaaS"
                    href: "/software/saas/"
                    description:
                      en: "Cloud-based software"
                      hr: "Cloud softver"

                  - label:
                      en: "Desktop"
                      hr: "Desktop"
                    href: "/software/desktop/"
```

### CTA Buttons

Group-level CTA:

```yaml
groups:
  - title:
      en: "Services"
      hr: "Usluge"
    items: [...]
    button:
      text:
        en: "View All Services"
        hr: "Sve usluge"
      href: "/services/"
      type: "primary"  # or "secondary"
```

Global CTA:

```yaml
navigation:
  main: [...]
  cta_button:
    text:
      en: "Get Started"
      hr: "Započni"
    href: "/contact/"
    type: "primary"
```

### Per-Route Overrides

Different navigation for specific sections:

```yaml
# In pages/blog.yaml or pages/blog-post-template.yaml
navigation_override:
  route_pattern: "/blog/*"
  navigation:
    main:
      - label:
          en: "Blog Home"
          hr: "Blog početna"
        href: "/blog/"
        mega_menu_enabled: false

      - label:
          en: "All Posts"
          hr: "Svi postovi"
        href: "/blog/archive/"
        mega_menu_enabled: false
```

**Pattern matching supports wildcards**:
- `/blog/*` - matches `/blog/post-1/`, `/blog/category/seo/`
- `/services/*` - matches all service pages
- `/*` - matches all pages (use carefully!)

---

## Examples

### Example 1: Simple Site (3 Pages)

**Before** (`site_config.yaml`):

```yaml
global_nav_links:
  en:
    home: "home"
    about: "about"
    contact: "contact"
```

**After** (`pages/home.yaml`):

```yaml
navigation:
  main:
    - label: { en: "Home" }
      href: "/"
      mega_menu_enabled: false

    - label: { en: "About" }
      href: "/about/"
      mega_menu_enabled: false

    - label: { en: "Contact" }
      href: "/contact/"
      mega_menu_enabled: false
```

### Example 2: Agency Site with Services Mega Menu

```yaml
navigation:
  main:
    - label: { en: "Home", hr: "Početna" }
      href: "/"
      mega_menu_enabled: false

    - label: { en: "Services", hr: "Usluge" }
      href: "/services/"
      mega_menu_enabled: true
      keep_as_link: true
      mega_menu:
        layout: "columns"
        groups:
          - title: { en: "Marketing", hr: "Marketing" }
            items:
              - label: { en: "SEO", hr: "SEO" }
                href: "/seo/"
              - label: { en: "Content", hr: "Sadržaj" }
                href: "/content/"

          - title: { en: "Development", hr: "Razvoj" }
            items:
              - label: { en: "Web Apps", hr: "Web aplikacije" }
                href: "/apps/"
              - label: { en: "E-commerce", hr: "E-trgovina" }
                href: "/ecommerce/"

            button:
              text: { en: "View All", hr: "Pogledaj sve" }
              href: "/services/"
              type: "secondary"

    - label: { en: "Portfolio", hr: "Portfelj" }
      href: "/portfolio/"
      mega_menu_enabled: false

    - label: { en: "Contact", hr: "Kontakt" }
      href: "/contact/"
      mega_menu_enabled: false

  cta_button:
    text: { en: "Get Started", hr: "Započni" }
    href: "/contact/"
    type: "primary"
```

### Example 3: Blog with Route Override

**In `pages/home.yaml`** (site-wide navigation):

```yaml
navigation:
  main:
    - label: { en: "Home" }
      href: "/"
      mega_menu_enabled: false

    - label: { en: "Blog" }
      href: "/blog/"
      mega_menu_enabled: false
```

**In `pages/blog.yaml`** (collection page):

```yaml
navigation_override:
  route_pattern: "/blog/*"
  navigation:
    main:
      - label: { en: "Blog Home" }
        href: "/blog/"
        mega_menu_enabled: false

      - label: { en: "Categories" }
        href: "/blog/"
        mega_menu_enabled: true
        keep_as_link: false
        mega_menu:
          groups:
            - title: { en: "Topics" }
              items:
                - label: { en: "SEO" }
                  href: "/seo/"  # Category archive
                - label: { en: "Web Design" }
                  href: "/web-design/"
```

---

## Troubleshooting

### Issue: "No global_nav_links found"

**Cause**: Already migrated or no navigation configured

**Solution**: Check if `pages/home.yaml` already has `navigation` field

---

### Issue: "Validation error: label must be non-empty"

**Cause**: Empty string in label translation

**Solution**: Ensure all language labels have text:

```yaml
# ❌ WRONG
label:
  en: "Home"
  hr: ""  # Empty!

# ✅ CORRECT
label:
  en: "Home"
  hr: "Početna"
```

---

### Issue: "mega_menu must be provided when mega_menu_enabled=True"

**Cause**: Set `mega_menu_enabled: true` without providing `mega_menu` content

**Solution**: Either provide mega_menu or set to false:

```yaml
# ✅ Option 1: Disable mega menu
mega_menu_enabled: false

# ✅ Option 2: Provide mega menu
mega_menu_enabled: true
mega_menu:
  groups:
    - title: { en: "Group" }
      items: [...]
```

---

### Issue: "route_pattern must start with '/'"

**Cause**: Route pattern doesn't start with forward slash

**Solution**: Add leading slash:

```yaml
# ❌ WRONG
route_pattern: "blog/*"

# ✅ CORRECT
route_pattern: "/blog/*"
```

---

### Issue: Navigation not showing on some pages

**Cause**: No navigation configured for that page

**Solution**: Navigation resolves in this order:
1. Page's `navigation_override` (if route matches)
2. Page's `navigation` field (usually only home.yaml has this)
3. Home page's `navigation` (fallback)
4. Legacy `global_nav_links` (fallback, with warning)

Make sure `pages/home.yaml` has `navigation` configured as the site-wide default.

---

## Validation

After migration, validate your config:

```bash
# Validate Pydantic models
just validate my-project

# Check for deprecation warnings
poetry run python -c "
from src_py.config_models.site.config import SiteConfigModel
import yaml

with open('config/my-project/site_config.yaml') as f:
    config = yaml.safe_load(f)

site_config = SiteConfigModel(**config)
print('✓ Validation passed')
"
```

Expected output if using legacy navigation:

```
WARNING  src_py.config_models.site.config:config.py:259
╔═══════════════════════════════════════════════════════════════╗
║ ⚠️  DEPRECATION WARNING: Old Navigation System                ║
║                                                               ║
║ The 'global_nav_links' field in site_config.yaml is          ║
║ DEPRECATED. Please migrate to the new navigation system.     ║
╚═══════════════════════════════════════════════════════════════╝
```

---

## Related Documentation

- **ADR-012**: Navigation Architecture Overhaul
- **AI-CONFIG-GUIDE**: Creating navigation configs
- **DEVELOPER-GUIDE**: Navigation implementation details
- **WO-028**: Work Order for this feature

---

## Support

**Migration Issues?**

1. Run migration script with `--dry-run` first
2. Check validation errors with `just validate`
3. Review examples in this guide
4. Check PROJECT-INTERNAL/KNOWLEDGE/GOTCHAS.md

**Need Help?**

- Create a Work Order describing the issue
- Include validation error output
- Provide relevant config snippets

---

*Last updated: 2026-02-11*
*Version: 1.0*
*Work Order: WO-028*
*ADR: ADR-012*
