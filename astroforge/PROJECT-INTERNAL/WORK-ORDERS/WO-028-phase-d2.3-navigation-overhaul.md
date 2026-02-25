# WORK ORDER WO-028

**FACTORY OF ELECTRONIC UNITS AND LOGIC – TEJL d.o.o.**

---

**Class:** 001-01/25-01
**Reference Number:** 251-01-25-WO028
**Date:** 2026-02-11
**Executor:** TEJL Development Team
**Phase:** D.2.3

**Subject:** Navigation Architecture Overhaul - Multilingual Mega Menus with Per-Route Overrides

---

## 🔴 BREAKING CHANGE WARNING

**This Work Order implements ADR-012 (Navigation Architecture Overhaul), which introduces BREAKING CHANGES to the navigation system.**

**Impact:**
- All existing projects must run migration script after implementation
- `site_config.yaml` navigation fields will be deprecated (2-month grace period)
- Navigation structure moves from `site_config.navigation` → `pages/home.yaml` or per-page overrides

**Rollback Point:** Checkpoint CP-001 (commit 45e58e5b)

---

## AUTHORIZATION

**Task Reference:** PROJECT-ELABORATION.md, Phase D.2.3 (Lines 1160-1175, 1220-1253)

**Architecture Decision:** ADR-012 (Navigation Architecture Overhaul) - Accepted 2026-02-09

**Prerequisite Phases:**
- ✅ Phase C: Enterprise Refactoring (COMPLETE)
- ✅ Phase D.1: Precompiler (COMPLETE)
- ✅ Phase D.3: MODEL Compiler (COMPLETE)
- ✅ Phase D.5: Frontend Integration (COMPLETE)
- ✅ Checkpoint CP-001: Created

---

## OBJECTIVE

Transform the navigation system from single-language, site-wide configuration to multilingual, per-page overridable navigation with mega menu support.

**Current State (BEFORE):**
```yaml
# site_config.yaml (single language)
global_nav_links:
  - label: Home
    href: /
  - label: Services
    href: /services/
```

**Target State (AFTER):**
```yaml
# pages/home.yaml (multilingual, mega menu capable)
navigation:
  main:
    - label:
        sl: "Domov"
        en: "Home"
      href: /
      mega_menu_enabled: false
    - label:
        sl: "Storitve"
        en: "Services"
      href: /services/
      mega_menu_enabled: true
      keep_as_link: true  # Keep parent clickable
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
                dropdown:  # Nested dropdown
                  - label:
                      sl: "On-page"
                      en: "On-page"
                    href: /seo/on-page/
            button:
              text:
                sl: "Vse storitve"
                en: "All Services"
              href: /services/
              type: secondary

# Per-route override
# pages/blog.yaml
navigation_override:
  route_pattern: /blog/*
  navigation:
    main:
      # Override specific nav items for blog section
      - label:
          sl: "Blog"
          en: "Blog"
        href: /blog/
        is_active: true
```

---

## TECHNICAL SPECIFICATION

### 1. Pydantic Models (New)

**File:** `src_py/config_models/navigation/mega_menu.py`

```python
from pydantic import BaseModel, Field
from typing import Optional

class NavItemLabelLang(BaseModel):
    """Multilingual navigation item label."""
    # Dynamic language codes (sl, en, de, etc.)
    pass  # Use dict[str, str] with validator

class NavDropdownItem(BaseModel):
    """Single item in a dropdown."""
    label: dict[str, str]
    href: str
    description: Optional[dict[str, str]] = None
    icon: Optional[str] = None

class NavMegaMenuItem(BaseModel):
    """Item within a mega menu group."""
    label: dict[str, str]
    href: str
    description: Optional[dict[str, str]] = None
    icon: Optional[str] = None
    dropdown: Optional[list[NavDropdownItem]] = None  # Nested dropdown

class NavMegaMenuButton(BaseModel):
    """CTA button at bottom of mega menu group."""
    text: dict[str, str]
    href: str
    type: str = Field(default="primary", pattern="^(primary|secondary)$")
    icon: Optional[str] = None

class NavMegaMenuGroup(BaseModel):
    """Single group within a mega menu."""
    title: dict[str, str]
    items: list[NavMegaMenuItem]
    button: Optional[NavMegaMenuButton] = None

class NavMegaMenu(BaseModel):
    """Mega menu configuration."""
    groups: list[NavMegaMenuGroup] = Field(..., max_length=4)  # Max 4 groups
    layout: str = Field(default="columns", pattern="^(columns|grid)$")

class NavItem(BaseModel):
    """Single navigation item."""
    label: dict[str, str]
    href: str
    mega_menu_enabled: bool = False
    keep_as_link: bool = True  # Keep parent clickable when mega menu enabled
    mega_menu: Optional[NavMegaMenu] = None
    icon: Optional[str] = None
    badge: Optional[dict[str, str]] = None  # e.g., "New", "Beta"
    external: bool = False

    @field_validator("mega_menu")
    @classmethod
    def validate_mega_menu_consistency(cls, v, values):
        """Ensure mega_menu is provided when mega_menu_enabled is True."""
        if values.get("mega_menu_enabled") and not v:
            raise ValueError("mega_menu must be provided when mega_menu_enabled=True")
        return v

class NavigationConfig(BaseModel):
    """Complete navigation configuration."""
    main: list[NavItem]
    footer: Optional[list[NavItem]] = None
    mobile: Optional[list[NavItem]] = None  # Mobile-specific nav (if different)
    cta_button: Optional[NavMegaMenuButton] = None  # Global CTA button

class NavigationOverride(BaseModel):
    """Per-route navigation override."""
    route_pattern: str  # e.g., "/blog/*", "/services/*"
    navigation: NavigationConfig
```

### 2. Page Model Updates

**File:** `src_py/config_models/page.py`

```python
from .navigation.mega_menu import NavigationConfig, NavigationOverride

class PageConfig(BaseModel):
    # ... existing fields ...

    # NEW FIELDS
    navigation: Optional[NavigationConfig] = None  # Page-level nav (typically home.yaml)
    navigation_override: Optional[NavigationOverride] = None  # Per-route override
```

### 3. Site Config Deprecation

**File:** `src_py/config_models/site_config.py`

```python
class SiteConfig(BaseModel):
    # ... existing fields ...

    # DEPRECATED (with warnings)
    global_nav_links: Optional[list[dict]] = Field(
        default=None,
        deprecated=True,
        description="DEPRECATED: Use navigation field in pages/home.yaml instead. "
                    "This field will be removed in version 3.0.0 (2-month grace period)."
    )

    @field_validator("global_nav_links")
    @classmethod
    def warn_deprecated_navigation(cls, v):
        """Emit deprecation warning for old navigation system."""
        if v is not None:
            logger = logging.getLogger(__name__)
            logger.warning(
                "DEPRECATION WARNING: global_nav_links in site_config.yaml is deprecated. "
                "Please run 'scripts/migrate_navigation.py' to migrate to the new system. "
                "Old navigation will be removed in version 3.0.0 (June 2026)."
            )
        return v
```

### 4. Navigation Resolution in ModelCompiler

**File:** `src_py/model_builder/resolver.py`

**New Method:**
```python
def _resolve_navigation_for_page(
    self,
    page: dict,
    lang_code: str
) -> dict[str, Any]:
    """Resolve navigation for a specific page and language.

    Resolution order:
    1. Check if page has navigation_override matching current route
    2. Check if page has direct navigation field (home.yaml)
    3. Fall back to home.yaml navigation
    4. Fall back to deprecated site_config navigation (with warning)

    Args:
        page: Page configuration
        lang_code: ISO 639-1 language code

    Returns:
        Resolved navigation dict with language-specific labels
    """
    page_url = self._get_page_url(page, lang_code)

    # 1. Check for navigation override matching this route
    if "navigation_override" in page:
        override = page["navigation_override"]
        pattern = override.get("route_pattern", "")
        if self._route_matches_pattern(page_url, pattern):
            return self._extract_nav_for_language(
                override["navigation"],
                lang_code
            )

    # 2. Check for direct navigation field (typically home.yaml)
    if "navigation" in page:
        return self._extract_nav_for_language(page["navigation"], lang_code)

    # 3. Fall back to home page navigation
    home_page = self._find_home_page()
    if home_page and "navigation" in home_page:
        return self._extract_nav_for_language(
            home_page["navigation"],
            lang_code
        )

    # 4. Fall back to deprecated site_config navigation (with warning)
    if "global_nav_links" in self.site_config:
        self.logger.warning(
            f"Using deprecated global_nav_links for page {page['page_id']}. "
            "Please migrate to new navigation system."
        )
        return self._convert_legacy_nav(
            self.site_config["global_nav_links"],
            lang_code
        )

    # No navigation found
    return {"main": [], "footer": [], "cta_button": None}

def _extract_nav_for_language(
    self,
    navigation: dict,
    lang_code: str
) -> dict[str, Any]:
    """Extract language-specific navigation labels.

    Transforms multilingual navigation into single-language version.

    Example:
        Input:  {"main": [{"label": {"en": "Home", "sl": "Domov"}, "href": "/"}]}
        Output (en): {"main": [{"label": "Home", "href": "/"}]}
    """
    result = {}

    for section in ["main", "footer", "mobile"]:
        if section in navigation:
            result[section] = self._extract_nav_items_for_lang(
                navigation[section],
                lang_code
            )

    if "cta_button" in navigation:
        result["cta_button"] = self._extract_button_for_lang(
            navigation["cta_button"],
            lang_code
        )

    return result

def _extract_nav_items_for_lang(
    self,
    items: list[dict],
    lang_code: str
) -> list[dict]:
    """Recursively extract language-specific labels from nav items."""
    result = []

    for item in items:
        nav_item = {
            "label": item["label"].get(lang_code, item["label"].get("en", "")),
            "href": item["href"],
            "mega_menu_enabled": item.get("mega_menu_enabled", False),
            "keep_as_link": item.get("keep_as_link", True),
            "icon": item.get("icon"),
            "badge": item.get("badge", {}).get(lang_code) if item.get("badge") else None,
            "external": item.get("external", False),
        }

        # Recursively resolve mega menu
        if nav_item["mega_menu_enabled"] and "mega_menu" in item:
            nav_item["mega_menu"] = self._extract_mega_menu_for_lang(
                item["mega_menu"],
                lang_code
            )

        result.append(nav_item)

    return result

def _extract_mega_menu_for_lang(
    self,
    mega_menu: dict,
    lang_code: str
) -> dict:
    """Extract language-specific mega menu structure."""
    groups = []

    for group in mega_menu.get("groups", []):
        group_data = {
            "title": group["title"].get(lang_code, group["title"].get("en", "")),
            "items": []
        }

        # Extract items (with nested dropdowns)
        for item in group.get("items", []):
            item_data = {
                "label": item["label"].get(lang_code, item["label"].get("en", "")),
                "href": item["href"],
                "description": item.get("description", {}).get(lang_code),
                "icon": item.get("icon"),
            }

            # Nested dropdown
            if "dropdown" in item:
                item_data["dropdown"] = [
                    {
                        "label": dd_item["label"].get(lang_code, dd_item["label"].get("en", "")),
                        "href": dd_item["href"],
                        "description": dd_item.get("description", {}).get(lang_code),
                        "icon": dd_item.get("icon"),
                    }
                    for dd_item in item["dropdown"]
                ]

            group_data["items"].append(item_data)

        # Extract CTA button
        if "button" in group:
            group_data["button"] = self._extract_button_for_lang(
                group["button"],
                lang_code
            )

        groups.append(group_data)

    return {
        "groups": groups,
        "layout": mega_menu.get("layout", "columns")
    }

def _route_matches_pattern(self, route: str, pattern: str) -> bool:
    """Check if route matches pattern (supports wildcards).

    Examples:
        /blog/post-1  matches  /blog/*
        /services/seo matches  /services/*
        /about        matches  /about
    """
    import fnmatch
    return fnmatch.fnmatch(route, pattern)

def _convert_legacy_nav(
    self,
    legacy_nav: list[dict],
    lang_code: str
) -> dict:
    """Convert old navigation format to new format (backward compatibility)."""
    return {
        "main": [
            {
                "label": item.get("label", ""),
                "href": item.get("href", "/"),
                "mega_menu_enabled": False,
                "external": item.get("external", False),
            }
            for item in legacy_nav
        ],
        "footer": [],
        "cta_button": None
    }
```

### 5. Migration Script

**File:** `scripts/migrate_navigation.py`

```python
#!/usr/bin/env python3
"""Migrate navigation from site_config.yaml to pages/home.yaml.

Usage:
    python scripts/migrate_navigation.py config/<project>/

This script:
1. Reads global_nav_links from site_config.yaml
2. Transforms single-language to multilingual structure
3. Writes navigation field to pages/home.yaml
4. Comments out old navigation in site_config.yaml (preserves original)
5. Creates backup files before modification
"""

import yaml
from pathlib import Path
import sys
from datetime import datetime

def migrate_project(project_dir: Path) -> None:
    """Migrate a single project's navigation."""
    site_config_path = project_dir / "site_config.yaml"
    home_page_path = project_dir / "pages" / "home.yaml"

    if not site_config_path.exists():
        print(f"ERROR: {site_config_path} not found")
        return

    # 1. Read site_config.yaml
    with open(site_config_path) as f:
        site_config = yaml.safe_load(f)

    legacy_nav = site_config.get("global_nav_links", [])

    if not legacy_nav:
        print(f"SKIP: No global_nav_links found in {project_dir.name}")
        return

    default_lang = site_config.get("default_language", "en")
    languages = site_config.get("languages", [default_lang])

    # 2. Transform to multilingual format
    multilingual_nav = {
        "main": []
    }

    for item in legacy_nav:
        label = item.get("label", "")
        nav_item = {
            "label": {lang: label for lang in languages},  # Copy to all languages
            "href": item.get("href", "/"),
            "mega_menu_enabled": False,
            "external": item.get("external", False),
        }
        multilingual_nav["main"].append(nav_item)

    # 3. Backup and update home.yaml
    if home_page_path.exists():
        backup_path = home_page_path.parent / f"home.yaml.backup.{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        home_page_path.rename(backup_path)
        print(f"BACKUP: {backup_path}")

        with open(backup_path) as f:
            home_config = yaml.safe_load(f)
    else:
        home_config = {
            "page_id": "home",
            "slug": None,  # Homepage
        }

    # Add navigation field
    home_config["navigation"] = multilingual_nav

    with open(home_page_path, "w") as f:
        yaml.dump(home_config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    print(f"MIGRATED: {home_page_path}")

    # 4. Comment out old navigation in site_config.yaml
    backup_path = site_config_path.parent / f"site_config.yaml.backup.{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    site_config_path.rename(backup_path)
    print(f"BACKUP: {backup_path}")

    # Remove global_nav_links
    if "global_nav_links" in site_config:
        del site_config["global_nav_links"]

    # Add migration note
    site_config["_migration_note"] = (
        f"Navigation migrated to pages/home.yaml on {datetime.now().isoformat()}. "
        "See backup file for original."
    )

    with open(site_config_path, "w") as f:
        yaml.dump(site_config, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    print(f"UPDATED: {site_config_path}")
    print(f"SUCCESS: Migration complete for {project_dir.name}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/migrate_navigation.py config/<project>/")
        print("   or: python scripts/migrate_navigation.py config/  # Migrate all projects")
        sys.exit(1)

    target = Path(sys.argv[1])

    if not target.exists():
        print(f"ERROR: {target} does not exist")
        sys.exit(1)

    if (target / "site_config.yaml").exists():
        # Single project
        migrate_project(target)
    elif target.is_dir():
        # All projects in directory
        for project_dir in target.iterdir():
            if project_dir.is_dir() and (project_dir / "site_config.yaml").exists():
                print(f"\n{'='*60}")
                print(f"Migrating: {project_dir.name}")
                print(f"{'='*60}")
                migrate_project(project_dir)
    else:
        print(f"ERROR: {target} is not a valid project or config directory")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

---

## ACCEPTANCE CRITERIA

### Functional Requirements

- [ ] **FR-1:** Navigation configuration works in `pages/home.yaml` with multilingual labels
- [ ] **FR-2:** Mega menus support up to 4 groups with nested structure
- [ ] **FR-3:** Nested dropdowns work within mega menu items (2 levels deep)
- [ ] **FR-4:** Per-route navigation overrides work with route patterns (`/blog/*`)
- [ ] **FR-5:** CTA buttons work at mega menu group level and globally
- [ ] **FR-6:** `keep_as_link: true` keeps parent item clickable when mega menu enabled
- [ ] **FR-7:** Badge and icon fields display correctly
- [ ] **FR-8:** External links marked with `external: true` open in new tab
- [ ] **FR-9:** Mobile-specific navigation works (separate from desktop)
- [ ] **FR-10:** Footer navigation independent of main navigation

### Backward Compatibility

- [ ] **BC-1:** Old `global_nav_links` still works with deprecation warning
- [ ] **BC-2:** Migration script successfully converts tejl-agency project
- [ ] **BC-3:** Sites without navigation field fall back gracefully
- [ ] **BC-4:** Legacy navigation converter produces correct output

### Quality Requirements

- [ ] **QR-1:** 100% MyPy strict compliance (all new code)
- [ ] **QR-2:** 90%+ test coverage on navigation resolution
- [ ] **QR-3:** 50+ unit tests covering all navigation scenarios
- [ ] **QR-4:** Integration tests with real navigation configs
- [ ] **QR-5:** Performance: Navigation resolution <10ms per page
- [ ] **QR-6:** Zero regressions in existing tests (372 precompiler + 177 model_builder)

### Documentation Requirements

- [ ] **DR-1:** Update DEVELOPER-GUIDE.md with navigation system
- [ ] **DR-2:** Update AI-CONFIG-GUIDE with navigation examples
- [ ] **DR-3:** Create NAVIGATION-MIGRATION-GUIDE.md
- [ ] **DR-4:** Update README.md if navigation affects user-facing features
- [ ] **DR-5:** Add navigation examples to example configs
- [ ] **DR-6:** Update GOTCHAS.md with navigation pitfalls

---

## VERIFICATION STEPS

```bash
# 1. Verify Pydantic models validate correctly
poetry run python -c "
from src_py.config_models.navigation.mega_menu import NavigationConfig
nav = NavigationConfig(
    main=[
        {
            'label': {'en': 'Home', 'sl': 'Domov'},
            'href': '/',
            'mega_menu_enabled': False
        }
    ]
)
print('✓ Pydantic validation passed')
"

# 2. Run migration script on tejl-agency
cp -r config/tejl-agency config/tejl-agency.backup
python scripts/migrate_navigation.py config/tejl-agency/
# Expected: SUCCESS message, backups created

# 3. Verify navigation resolution in MODEL
poetry run python scripts/test_navigation_resolution.py
# Expected: Navigation resolved correctly for all languages

# 4. Run full test suite
poetry run pytest tests/unit/model_builder/test_navigation_resolution.py -v
# Expected: 50+ tests passing

# 5. Test with Dashboard
just start-dashboard
# Navigate to http://localhost:8000/model-compiler.html
# Compile tejl-agency → inspect navigation in MODEL
# Expected: Multilingual navigation with mega menus

# 6. Verify backward compatibility
# Test with project using old global_nav_links
# Expected: Works with deprecation warning

# 7. Verify MyPy compliance
poetry run mypy src_py/config_models/navigation/ --strict
# Expected: Success: no issues found
```

---

## EXPECTED OUTCOME

**Primary Deliverables:**
1. Complete navigation Pydantic models (mega_menu.py)
2. Updated page models with navigation fields
3. Navigation resolution in ModelCompiler
4. Migration script (migrate_navigation.py)
5. 50+ navigation tests (100% passing)
6. Updated documentation (4+ files)

**Metrics:**
- Lines of code: ~2,000 (models + resolution + tests)
- New files created: 8+
- Tests added: 50+
- Documentation updated: 4+ files

**User Impact:**
- Enables multilingual mega menus
- Allows per-route navigation customization
- Improves navigation flexibility 10x
- Requires migration for existing projects (one-time, automated)

---

## TIME EXPENDITURE

**Estimated:** 2 weeks (80 hours) for manual implementation

**Actual:** _____ (to be filled after completion)

**Efficiency:** _____ (AI-assisted parallel execution expected)

---

## STATUS

**Current Status:** 🟡 PENDING

**Created:** 2026-02-11
**Started:** _____
**Completed:** _____

---

## DEPENDENCIES

**Required Before Starting:**
- ✅ Checkpoint CP-001 created
- ✅ All tests passing (177 model_builder, 372 precompiler)
- ✅ Clean working tree

**Blocks:**
- D.2.1 (Enhanced Config Visualization - navigation editing)
- D.2.4 (CMS Integration - inline navigation editing)
- D.4.4 (Framework Adapters - navigation rendering)

---

**Recorded by:**
AI Assistant (Claude Sonnet 4.5), System Integration Sector
TEJL Development Team

**Work Order Status:** ⏳ AWAITING APPROVAL & EXECUTION
