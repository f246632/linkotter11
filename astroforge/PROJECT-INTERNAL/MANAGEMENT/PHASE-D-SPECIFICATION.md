# PHASE D: MODEL BUILDER - Complete Specification

**Version:** 1.0
**Date:** 2026-02-09
**Status:** Planning
**Dependencies:** Phase C (Enterprise Refactoring) - COMPLETE
**Estimated Duration:** 16-20 weeks

---

## Executive Summary

Phase D transforms ASTROFORGE from a config-driven generator into a **model-driven architecture** where:

1. **PRECOMPILER** analyzes configs, detects issues, proposes fixes
2. **DASHBOARD** visualizes every aspect of config data in rich detail
3. **MODEL COMPILER** produces framework-agnostic, fully-resolved website models
4. **VERIFICATION TOOLS** ensure model quality and correctness

**Critical Path:** D.1 (Precompiler) must be mastered BEFORE D.3 (Model Compiler).
**Philosophy:** Perfect CONFIGS → Perfect MODELS

---

## D.1: PRECOMPILER - The Foundation

### Overview

The Precompiler is a **deterministic, hardcoded analysis engine** that validates configs and proposes corrections. It runs on-demand ("Analyze Configs" button) and provides interactive feedback.

### D.1.0: Universal Collection Philosophy (CRITICAL)

**MANDATORY REQUIREMENT:** ALL collection checks must be **collection-type agnostic**.

#### Current Problem (MUST FIX)

Legacy code contains hardcoded collection type checks:

```python
# ❌ WRONG - Hardcoded collection names
if collection_type == "blog":
    # Special blog logic
elif collection_type == "authors":
    # Special author logic
```

#### Required Solution

```python
# ✅ RIGHT - Universal collection checks
for collection in all_collections:
    validate_breadcrumbs(collection)
    validate_references(collection)
    validate_tags(collection)
    # Same checks for ALL collections
```

#### Universal Collection Checks

| Check | Applies To | Logic |
|-------|-----------|-------|
| **Breadcrumbs** | ALL collection items | Verify breadcrumb path exists |
| **Category References** | Collections with `categories` field | Ensure all category pages exist |
| **Item References** | Collections with references (e.g., `author: john-doe`) | Ensure referenced item exists |
| **Tags** | ALL pages (universal metadata) | No special logic - just metadata |
| **Parent Collection** | ALL collection items | Verify parent collection page exists |
| **Slug Conflicts** | ALL pages | L1 URL uniqueness (ADR-005) |
| **Translation Completeness** | ALL pages | All languages have all required fields |

**Key Principle:** Collection names are **arbitrary**. Whether it's `blog`, `posts`, `vijesti`, `events`, `products`, `team`, `projects` - all treated identically.

#### Collection Reference Resolution

When a collection item references another item (e.g., blog post → author):

```yaml
# pages/blog-colllection/my-post.yaml
author: john-doe  # Reference to author

# Precompiler checks:
# 1. Is there an 'authors' collection? (Look for pages with collection_type)
# 2. Does 'john-doe' exist in that collection?
# 3. If not → ISSUE: "Referenced author 'john-doe' does not exist"
# 4. Proposed fix: Create pages/authors-colllection/john-doe.yaml
```

**Detection Algorithm:**

```python
def validate_collection_references(collection_page: PageConfig) -> list[Issue]:
    """
    Universal reference validator - works for ANY collection type.
    """
    issues = []

    # Get collection items folder
    collection_folder = f"{collection_page.page_id}-colllection"

    # For each item in collection
    for item_file in collection_folder:
        item_config = load_yaml(item_file)

        # Check ALL reference fields (author, category, etc.)
        for field_name, field_value in item_config.items():
            if field_name in REFERENCE_FIELDS:  # e.g., ['author', 'category', 'related']
                # Try to resolve reference
                target_page = find_page_by_id(field_value)

                if not target_page:
                    issues.append(Issue(
                        severity="ERROR",
                        message=f"Item '{item_file}' references '{field_value}' which does not exist",
                        proposed_fix=f"Create missing page: {field_value}.yaml",
                        item_path=item_file,
                        field=field_name
                    ))

    return issues
```

### D.1.1: Detection Rules Engine

#### Rule Categories

| Category | Detection Rules | Severity |
|----------|----------------|----------|
| **Interlinks** | • All `href`, `link`, `url` fields<br>• Check target page exists<br>• Validate internal vs external<br>• Check broken anchors (#section-id) | ERROR |
| **References** | • Author references<br>• Category references<br>• Tag references<br>• Related content<br>• Schema.org itemRef | ERROR |
| **Funnels** | • Sales funnel stages defined<br>• All stages have CTAs<br>• Conversion tracking setup<br>• Stage progression valid | WARNING |
| **Translations** | • All languages have all pages<br>• Missing translation strings<br>• Hreflang completeness<br>• Canonical correctness | ERROR |
| **SEO** | • Missing meta descriptions<br>• Duplicate titles<br>• URL slug conflicts<br>• Noindex/nofollow patterns<br>• Schema.org completeness | WARNING |
| **Navigation** | • Orphaned pages (not in nav)<br>• Broken nav links<br>• Deep pages (>3 levels)<br>• Missing breadcrumbs | WARNING |
| **Collections** | • Empty collections<br>• Missing item templates<br>• Category pages without items<br>• Tag pages without items | WARNING |
| **Assets** | • Referenced images exist<br>• Missing favicons<br>• Broken asset paths<br>• Unused assets | WARNING |

#### Rule Implementation Structure

```python
# src_py/precompiler/rules/base.py
from typing import Protocol, list
from pydantic import BaseModel

class Issue(BaseModel):
    """Detected issue with proposed fix."""
    severity: Literal["ERROR", "WARNING", "SUGGESTION"]
    category: str  # "Interlinks", "References", etc.
    message: str
    affected_file: str
    field_path: str | None  # e.g., "sections[0].cta.href"
    proposed_fix: str | None
    fix_action: Callable[[], None] | None  # Auto-fix function

class Rule(Protocol):
    """Base protocol for all detection rules."""

    @property
    def rule_id(self) -> str:
        """Unique rule identifier (e.g., 'REF001')."""
        ...

    @property
    def category(self) -> str:
        """Rule category (e.g., 'References')."""
        ...

    def check(self, config: SiteConfig) -> list[Issue]:
        """Run detection and return issues."""
        ...

# Example rule implementation
class MissingReferenceRule(Rule):
    rule_id = "REF001"
    category = "References"

    def check(self, config: SiteConfig) -> list[Issue]:
        issues = []

        for page in config.pages:
            if page.type == "collection":
                # Universal collection check
                collection_issues = self._check_collection_references(page)
                issues.extend(collection_issues)

        return issues

    def _check_collection_references(self, collection: PageConfig) -> list[Issue]:
        """Works for ANY collection type."""
        issues = []
        collection_items = load_collection_items(collection.page_id)

        for item in collection_items:
            # Check all reference fields
            for field_name, field_value in item.items():
                if self._is_reference_field(field_name):
                    if not self._reference_exists(field_value):
                        issues.append(Issue(
                            severity="ERROR",
                            category=self.category,
                            message=f"Referenced '{field_name}': '{field_value}' does not exist",
                            affected_file=item.file_path,
                            field_path=field_name,
                            proposed_fix=f"Create {field_value}.yaml in appropriate collection",
                            fix_action=lambda: create_missing_reference(field_value)
                        ))

        return issues
```

### D.1.2: Auto-correction Generator

For each issue type, define how to automatically fix it.

```python
# src_py/precompiler/corrections.py

class CorrectionEngine:
    """Generates and applies corrections to config files."""

    def propose_correction(self, issue: Issue) -> Correction:
        """Generate proposed correction with diff preview."""
        if issue.category == "References":
            return self._create_missing_reference(issue)
        elif issue.category == "Translations":
            return self._add_missing_translation(issue)
        # ... other correction types

    def _create_missing_reference(self, issue: Issue) -> Correction:
        """Create missing referenced page."""
        # Extract reference details
        ref_id = extract_reference_id(issue)
        ref_type = infer_reference_type(issue)  # author, category, etc.

        # Generate basic YAML structure
        new_page = {
            "page_id": ref_id,
            "type": "regular",  # or infer from ref_type
            "title": {
                lang: ref_id.replace("-", " ").title()
                for lang in LANGUAGES
            },
            # ... minimal required fields
        }

        # Create Correction with diff
        return Correction(
            issue=issue,
            action="create_file",
            target_file=f"pages/{ref_type}-colllection/{ref_id}.yaml",
            new_content=yaml.dump(new_page),
            diff=generate_diff("", yaml.dump(new_page)),
            preview="Create new page with basic structure",
            safe=True  # Can apply without breaking anything
        )

class Correction(BaseModel):
    """Proposed correction with preview."""
    issue: Issue
    action: Literal["create_file", "modify_file", "delete_file"]
    target_file: str
    new_content: str | None
    diff: str  # Unified diff format
    preview: str  # Human-readable description
    safe: bool  # Safe to apply automatically?
```

### D.1.3: Dashboard Feedback UI

User interaction flow for precompiler results.

#### UI Components

```typescript
// editor/dashboard/components/PrecompilerResults.tsx

interface PrecompilerUIState {
  issues: Issue[]
  corrections: Map<string, Correction>
  filters: {
    severity: Set<'ERROR' | 'WARNING' | 'SUGGESTION'>
    category: Set<string>
  }
  expanded: Set<string>  // Expanded issue IDs
}

// Main UI layout
<PrecompilerPanel>
  <ResultsSummary>
    ⚠️ 5 CRITICAL ISSUES
    ⚠️ 12 WARNINGS
    ℹ️  8 SUGGESTIONS
  </ResultsSummary>

  <FiltersBar>
    <SeverityFilter />
    <CategoryFilter />
    <SearchBox />
  </FiltersBar>

  <IssuesList>
    {filteredIssues.map(issue => (
      <IssueCard key={issue.id} issue={issue}>
        <IssueHeader>
          <SeverityBadge severity={issue.severity} />
          <CategoryBadge category={issue.category} />
          <FileName>{issue.affected_file}</FileName>
        </IssueHeader>

        <IssueMessage>{issue.message}</IssueMessage>

        {issue.proposed_fix && (
          <ProposedFix>
            <DiffViewer diff={corrections.get(issue.id).diff} />

            <ActionButtons>
              <Button onClick={() => acceptFix(issue)}>
                ✓ Accept Fix
              </Button>
              <Button onClick={() => forwardToAI(issue)}>
                🤖 Forward to AI
              </Button>
              <Button onClick={() => ignoreIssue(issue)}>
                ⊗ Ignore
              </Button>
            </ActionButtons>
          </ProposedFix>
        )}
      </IssueCard>
    ))}
  </IssuesList>
</PrecompilerPanel>
```

#### Three-Button Action System

| Button | Action | Result |
|--------|--------|--------|
| **Accept Fix** | Apply proposed correction | • Show diff preview<br>• Confirm with user<br>• Write corrected files<br>• Mark issue as resolved<br>• Re-run precompiler to verify |
| **Forward to AI** | Copy issue to AI prompt box | • Extract issue details<br>• Generate prompt template<br>• Populate AI input box<br>• Let user edit and execute |
| **Ignore** | Acknowledge issue without fixing | • Mark issue as "acknowledged"<br>• Don't show again (until config changes)<br>• Store in `.astroforge/ignored-issues.json` |

### D.1.4: Write-back System

Safe file modification with undo capability.

```python
# src_py/precompiler/writer.py

class ConfigWriter:
    """Safe config file writer with backups and undo."""

    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.backup_dir = config_dir / ".astroforge" / "backups"
        self.history_file = config_dir / ".astroforge" / "write-history.json"

    def apply_correction(self, correction: Correction) -> WriteResult:
        """Apply a single correction with backup."""
        # Create backup first
        backup_id = self._create_backup(correction.target_file)

        try:
            if correction.action == "create_file":
                self._create_file(correction.target_file, correction.new_content)
            elif correction.action == "modify_file":
                self._modify_file(correction.target_file, correction.new_content)
            elif correction.action == "delete_file":
                self._delete_file(correction.target_file)

            # Log to history
            self._log_write(backup_id, correction)

            return WriteResult(success=True, backup_id=backup_id)

        except Exception as e:
            # Rollback on error
            self._restore_backup(backup_id)
            return WriteResult(success=False, error=str(e))

    def apply_batch(self, corrections: list[Correction]) -> BatchWriteResult:
        """Apply multiple corrections atomically (all or nothing)."""
        backup_id = self._create_full_backup()

        try:
            for correction in corrections:
                self._apply_single(correction)

            self._log_batch_write(backup_id, corrections)
            return BatchWriteResult(success=True, backup_id=backup_id)

        except Exception as e:
            # Rollback entire batch
            self._restore_full_backup(backup_id)
            return BatchWriteResult(success=False, error=str(e))

    def undo_last(self) -> UndoResult:
        """Undo last write operation."""
        last_write = self._get_last_write()
        if not last_write:
            return UndoResult(success=False, error="Nothing to undo")

        self._restore_backup(last_write.backup_id)
        self._remove_from_history(last_write.id)

        return UndoResult(success=True)
```

---

## D.2: DASHBOARD EVOLUTION

### D.2.1: Enhanced Config Visualization

**Goal:** 100% of config data visible in dashboard (nothing hidden).

#### Visualization Coverage Matrix

| Config Aspect | Visualization Method | Expandable To |
|---------------|---------------------|---------------|
| **Pages** | Node in graph, color-coded by type | Full page config YAML |
| **Sections** | Nested cards within page node | Section data + preview |
| **Section Items** | Collapsible list within section | Individual item properties |
| **Properties** | Badges/icons on nodes | Full property inspector |
| **Translations** | Language flags, completeness % | Per-language diff view |
| **Collections** | Special node type, item count | List of all items |
| **Funnels** | Flow diagram overlay | Funnel stage visualization |
| **Navigation** | Highlighted paths between nodes | Nav tree inspector |
| **CTAs** | Arrows showing conversion flow | CTA properties + tracking |
| **Tags** | Tag clouds, filtering system | Pages with tag X |
| **Schema.org** | Icon badges on nodes | Full JSON-LD preview |
| **SEO Properties** | Tooltips, inspection panel | All meta tags |

#### Content Expansion (NEW REQUIREMENT)

**Requirement:** Show CONTENT of each section and individual items.

**Example - Features Section:**

```
📄 Page: Services
  └─ Section: Features (FeatureGridSection)
     Expand →
       ├─ Properties:
       │  ├─ title: "Our Core Services"
       │  ├─ layout: "grid-3col"
       │  └─ schema_type: "ItemList"
       │
       └─ Items: (3 features)
          ├─ Feature 1: "SEO Optimization"
          │  Expand →
          │    ├─ title: "SEO Optimization"
          │    ├─ description: "We optimize..."
          │    ├─ icon: "🔍"
          │    ├─ tags: ["seo", "marketing"]
          │    ├─ funnel_id: "main-funnel"
          │    ├─ funnel_stage: "awareness"
          │    └─ cta:
          │       ├─ text: "Learn More"
          │       └─ href: "/seo-services/"
          │
          ├─ Feature 2: "Content Marketing"
          └─ Feature 3: "Social Media"
```

**UI Pattern:**

```
[+] Section: Features (3 items)
    Click to expand →

[−] Section: Features (3 items)
    Properties: title, layout, schema_type [View All]

    Items:
    [+] "SEO Optimization" (tags: seo, marketing)
    [+] "Content Marketing" (tags: content, strategy)
    [+] "Social Media" (tags: social, engagement)

    Click item to expand →

    [−] "SEO Optimization"
        ┌────────────────────────────────────────┐
        │ title: "SEO Optimization"               │
        │ description: "We optimize your website  │
        │              for search engines..."     │
        │ icon: "🔍"                              │
        │ tags: ["seo", "marketing"]              │
        │ funnel: main-funnel (awareness stage)   │
        │ cta:                                    │
        │   text: "Learn More"                    │
        │   href: "/seo-services/"                │
        │   type: "secondary"                     │
        └────────────────────────────────────────┘

        [Edit Content] [View JSON] [Copy]
```

### D.2.2: 3D Visualization Research & Prototype

#### Requirements

1. **Open source** (no proprietary licenses)
2. **Code-first** (no 3D modeling required)
3. **Great visual quality**
4. **Good performance** (100+ pages)
5. **Can be desktop-first** (web optional)

#### Recommended Options

| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| **Three.js** | Web-native, huge ecosystem, lightweight | Less powerful than game engines | ✅ **PROTOTYPE FIRST** |
| **Unity (GPL)** | Extremely powerful, WebGL export | Learning curve, bundle size | 🤔 Evaluate if Three.js insufficient |
| **Godot Engine** | Open source, lightweight, GDScript | Smaller ecosystem | 🤔 Alternative to Unity |
| **Babylon.js** | More powerful than Three.js | Bad performance (per user) | ❌ Skip |
| **Qt/QML** | Native desktop, Python bindings | Steep licensing, web support experimental | ❌ Too expensive |

#### Recommended Approach: Phased Prototype

```
PHASE 1: Three.js Prototype (2 weeks)
├─ Day 1-3: Setup + Basic 3D scene
├─ Day 4-6: Node rendering (pages as 3D objects)
├─ Day 7-9: Relationships (edges between nodes)
├─ Day 10-12: Interaction (click, hover, inspect)
└─ Day 13-14: Performance test (100+ pages)

DECISION POINT:
  If Three.js meets requirements → Production implementation
  If insufficient → Evaluate Unity/Godot

PHASE 2 (IF NEEDED): Unity/Godot Prototype (2 weeks)
├─ Week 1: Unity prototype
├─ Week 2: Godot prototype
└─ Compare: Performance, UX, maintainability
```

#### Three.js Prototype Specification

```typescript
// editor/dashboard/viz3d/Scene.ts

interface Node3D {
  id: string
  type: 'page' | 'collection' | 'category'
  position: Vector3
  connections: string[]  // IDs of connected nodes
  data: PageConfig  // Full config data
}

class WebsiteVisualization3D {
  scene: THREE.Scene
  camera: THREE.PerspectiveCamera
  renderer: THREE.WebGLRenderer
  nodes: Map<string, Node3D>

  constructor(config: SiteConfig) {
    this.setupScene()
    this.createNodesFromConfig(config)
    this.createConnections()
    this.setupInteraction()
  }

  createNodesFromConfig(config: SiteConfig) {
    // Homepage at center
    const homeNode = this.createNode(
      config.pages.find(p => p.page_id === 'home'),
      new Vector3(0, 0, 0)
    )

    // Position other pages in sphere around home
    const otherPages = config.pages.filter(p => p.page_id !== 'home')
    const radius = 10

    otherPages.forEach((page, index) => {
      const angle = (index / otherPages.length) * Math.PI * 2
      const x = Math.cos(angle) * radius
      const z = Math.sin(angle) * radius
      const y = page.type === 'collection' ? 3 : 0  // Collections higher

      this.createNode(page, new Vector3(x, y, z))
    })
  }

  createNode(page: PageConfig, position: Vector3): Node3D {
    // Create 3D geometry based on page type
    const geometry = this.getGeometryForPageType(page.type)
    const material = this.getMaterialForPageType(page.type)
    const mesh = new THREE.Mesh(geometry, material)

    mesh.position.copy(position)
    this.scene.add(mesh)

    // Add label
    const label = this.createTextLabel(page.title.en)
    label.position.copy(position)
    label.position.y += 2
    this.scene.add(label)

    const node: Node3D = {
      id: page.page_id,
      type: page.type,
      position,
      connections: this.extractConnections(page),
      data: page
    }

    this.nodes.set(page.page_id, node)
    return node
  }

  extractConnections(page: PageConfig): string[] {
    // Extract all internal links from page
    const connections: string[] = []

    // Navigation links
    // ... extract from nav

    // CTA links
    // ... extract from sections

    // Reference links (categories, authors, etc.)
    // ... extract from page data

    return connections
  }

  createConnections() {
    // Draw lines between connected nodes
    this.nodes.forEach(node => {
      node.connections.forEach(targetId => {
        const targetNode = this.nodes.get(targetId)
        if (targetNode) {
          this.createConnectionLine(node, targetNode)
        }
      })
    })
  }

  setupInteraction() {
    // Raycaster for mouse picking
    const raycaster = new THREE.Raycaster()
    const mouse = new THREE.Vector2()

    this.renderer.domElement.addEventListener('click', (event) => {
      mouse.x = (event.clientX / window.innerWidth) * 2 - 1
      mouse.y = -(event.clientY / window.innerHeight) * 2 + 1

      raycaster.setFromCamera(mouse, this.camera)
      const intersects = raycaster.intersectObjects(this.scene.children)

      if (intersects.length > 0) {
        const clicked = intersects[0].object
        const node = this.findNodeByMesh(clicked)
        if (node) {
          this.onNodeClick(node)
        }
      }
    })
  }

  onNodeClick(node: Node3D) {
    // Show node details in side panel
    showNodeInspector(node.data)

    // Highlight connections
    this.highlightConnections(node)
  }
}
```

### D.2.3: Navigation Architecture Overhaul

#### Critical Change: Navigation Moves to Pages

**Current State:**
```yaml
# config/project/site_config.yaml
navigation:
  main:
    - label: Home
      href: /
```

**New State:**
```yaml
# config/project/pages/home.yaml
navigation:
  main:
    - label:
        sl: "Domov"
        en: "Home"
      href: /
```

**Rationale:**
1. **Translation:** Nav labels need to be multilingual
2. **Per-route Override:** Pages can override nav for their route
3. **Single-language site_config:** Keep site_config.yaml single-language

#### Navigation Inheritance Model

```
Homepage (pages/home.yaml)
  └─ Defines DEFAULT navigation for entire site

Collection Page (pages/blog.yaml)
  └─ Can set navigation_override: true
  └─ Override applies to ALL pages under /blog/* route

Specific Page (pages/blog-colllection/post-1.yaml)
  └─ Can also override (most specific wins)
```

#### New Navigation Pydantic Models

```python
# src_py/config_models/navigation/mega_menu.py

from pydantic import BaseModel, Field
from typing import Literal

class NavButtonModel(BaseModel):
    """CTA button in navigation or mega menu."""
    text: dict[str, str] = Field(..., description="Multilingual button text")
    href: str = Field(..., description="Button target URL")
    type: Literal["primary", "secondary"] = Field(default="primary")
    enabled: bool = Field(default=True)

class SimpleDropdownItemModel(BaseModel):
    """Item in a simple dropdown menu."""
    label: dict[str, str] = Field(..., description="Multilingual label")
    href: str = Field(..., description="Target URL")

class MegaMenuItemModel(BaseModel):
    """Individual item in mega menu group."""
    label: dict[str, str] = Field(..., description="Multilingual label")
    href: str = Field(..., description="Target URL")
    dropdown: list[SimpleDropdownItemModel] | None = Field(
        default=None,
        description="Optional simple dropdown for this item"
    )

class MegaMenuGroupModel(BaseModel):
    """Group (column) in mega menu."""
    title: dict[str, str] | None = Field(
        default=None,
        description="Group heading (optional - can be title-less group)"
    )
    items: list[MegaMenuItemModel] = Field(
        default_factory=list,
        description="Items in this group (optional - can have only button)"
    )
    button: NavButtonModel | None = Field(
        default=None,
        description="CTA button at bottom of group (optional)"
    )

    @model_validator(mode='after')
    def validate_group_not_empty(self) -> 'MegaMenuGroupModel':
        """Group must have either items or button (or both)."""
        if not self.items and not self.button:
            raise ValueError("Mega menu group must have either items or button")
        return self

class MegaMenuModel(BaseModel):
    """Complete mega menu configuration."""
    groups: list[MegaMenuGroupModel] = Field(
        ...,
        min_length=1,
        max_length=4,
        description="Mega menu groups (columns), max 4"
    )

class MainNavItemModel(BaseModel):
    """Main navigation item with optional mega menu."""
    label: dict[str, str] = Field(..., description="Multilingual nav label")
    href: str | None = Field(
        default=None,
        description="Target URL (None if mega menu only, no link)"
    )
    mega_menu_enabled: bool = Field(
        default=False,
        description="Enable mega menu dropdown"
    )
    keep_as_link: bool = Field(
        default=False,
        description="Keep nav item as clickable link (mega menu opens on hover)"
    )
    mega_menu: MegaMenuModel | None = Field(
        default=None,
        description="Mega menu configuration (required if mega_menu_enabled=True)"
    )
    simple_dropdown: list[SimpleDropdownItemModel] | None = Field(
        default=None,
        description="Simple dropdown (alternative to mega menu)"
    )

    @model_validator(mode='after')
    def validate_mega_menu_config(self) -> 'MainNavItemModel':
        """Validate mega menu configuration."""
        if self.mega_menu_enabled and not self.mega_menu:
            raise ValueError("mega_menu required when mega_menu_enabled=True")

        if self.mega_menu_enabled and self.simple_dropdown:
            raise ValueError("Cannot have both mega_menu and simple_dropdown")

        if self.keep_as_link and not self.href:
            raise ValueError("keep_as_link=True requires href")

        return self

class NavCTAConfigModel(BaseModel):
    """CTA button configuration for navbar."""
    primary: NavButtonModel | None = Field(
        default=None,
        description="Primary CTA button (usually visible)"
    )
    secondary: NavButtonModel | None = Field(
        default=None,
        description="Secondary CTA button (optional)"
    )

class NavigationConfigModel(BaseModel):
    """Complete navigation configuration for a page."""
    main: list[MainNavItemModel] = Field(
        ...,
        min_length=1,
        description="Main navigation items"
    )
    cta: NavCTAConfigModel | None = Field(
        default=None,
        description="CTA buttons in navbar"
    )

class PageNavigationMixin(BaseModel):
    """Mixin for pages that can define/override navigation."""
    navigation: NavigationConfigModel | None = Field(
        default=None,
        description="Navigation config (only on homepage or override pages)"
    )
    navigation_override: bool = Field(
        default=False,
        description="Override navigation for this route and all sub-routes"
    )

    @model_validator(mode='after')
    def validate_navigation_override(self) -> 'PageNavigationMixin':
        """If navigation_override=True, navigation must be defined."""
        if self.navigation_override and not self.navigation:
            raise ValueError("navigation required when navigation_override=True")
        return self
```

#### Navigation Override Example

```yaml
# pages/home.yaml - DEFAULT navigation
page_id: home
type: regular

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
      simple_dropdown:
        - label:
            sl: "SEO"
            en: "SEO"
          href: /seo/
        - label:
            sl: "Marketing"
            en: "Marketing"
          href: /marketing/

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
                  - label:
                      sl: "Off-page SEO"
                      en: "Off-page SEO"
                    href: /seo/off-page/
              - label:
                  sl: "Marketing"
                  en: "Marketing"
                href: /marketing/
            button:
              text:
                sl: "Vse kategorije"
                en: "All Categories"
              href: /blog/categories/
              type: secondary

          - title:
              sl: "Nedavno"
              en: "Recent"
            items:
              - label:
                  sl: "10 SEO nasvetov"
                  en: "10 SEO Tips"
                href: /10-seo-tips/

          - title: null  # Title-less group
            items: []  # No items
            button:  # Only button
              text:
                sl: "Vsi članki"
                en: "All Posts"
              href: /blog/
              type: primary

  cta:
    primary:
      text:
        sl: "Kontakt"
        en: "Contact"
      href: /contact/
      type: primary
      enabled: true
    secondary:
      text:
        sl: "Ponudba"
        en: "Get Quote"
      href: /quote/
      type: secondary
      enabled: false

# pages/blog.yaml - OVERRIDE for /blog/* route
page_id: blog
type: collection
collection_type: blog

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
      keep_as_link: false  # Mega menu only, no link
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
              - label:
                  sl: "Marketing"
                  en: "Marketing"
                href: /marketing/

  cta:
    primary:
      enabled: false  # Disable CTA on blog
```

#### Navigation Resolution Algorithm

```python
def resolve_navigation_for_url(url: str, config: SiteConfig) -> NavigationConfigModel:
    """
    Resolve which navigation to use for a given URL.

    Returns the most specific navigation override, or default from homepage.
    """
    # Find all pages with navigation defined
    nav_pages = [
        page for page in config.pages
        if page.navigation is not None
    ]

    # Find homepage (always has default nav)
    homepage = next(p for p in nav_pages if p.page_id == 'home')
    default_nav = homepage.navigation

    # Find pages with overrides that match this URL
    override_pages = [
        page for page in nav_pages
        if page.navigation_override and url.startswith(f"/{page.page_id}/")
    ]

    if not override_pages:
        return default_nav

    # Return most specific override (longest matching prefix)
    most_specific = max(override_pages, key=lambda p: len(p.page_id))
    return most_specific.navigation
```

### D.2.4: CMS Integration

**Goal:** Edit configs directly through dashboard UI.

#### Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Inline Editing** | Click any text to edit | contentEditable divs |
| **Visual Editor** | WYSIWYG for rich text | TipTap or ProseMirror |
| **Form Validation** | Real-time Pydantic validation | WebSocket to Python validator |
| **Auto-save** | Debounced writes to YAML | 2-second delay after typing stops |
| **Change Tracking** | Git-like diffs | Store original + current state |
| **Multi-user** | Conflict detection (future) | File-based locking |

#### UI Components

```typescript
// editor/dashboard/cms/InlineEditor.tsx

interface InlineEditorProps {
  value: string | dict<string, string>  // Single or multilingual
  field: string  // Field path (e.g., "title.en")
  onChange: (newValue: string) => void
  validation: (value: string) => ValidationResult
}

function InlineEditor({ value, field, onChange, validation }: InlineEditorProps) {
  const [editing, setEditing] = useState(false)
  const [currentValue, setCurrentValue] = useState(value)
  const [validationError, setValidationError] = useState<string | null>(null)

  const handleBlur = async () => {
    // Validate
    const result = await validation(currentValue)

    if (result.valid) {
      onChange(currentValue)
      setEditing(false)
    } else {
      setValidationError(result.error)
    }
  }

  if (editing) {
    return (
      <input
        value={currentValue}
        onChange={(e) => setCurrentValue(e.target.value)}
        onBlur={handleBlur}
        autoFocus
      />
    )
  }

  return (
    <span onClick={() => setEditing(true)}>
      {value}
    </span>
  )
}
```

---

## D.3: MODEL COMPILER

### Overview

The MODEL is a **fully-resolved, framework-agnostic data structure** containing everything needed to generate the final website.

**Key Concept:**
- CONFIG = Source code (human-written, has references)
- MODEL = Compiled binary (fully resolved, ready to execute)

### D.3.1: MODEL Schema Design

#### MODEL Format Decision

**Requirement:** Format must handle:
- Character escaping (quotes, special chars)
- Markdown content (with frontmatter, etc.)
- Various languages/encodings (UTF-8, Cyrillic, Chinese, etc.)
- Image embedding

**Options:**

| Format | Pros | Cons | Verdict |
|--------|------|------|---------|
| **JSON** | Human-readable, universal support | Large file size, escape hell | ✅ Good for development |
| **MessagePack** | Binary, fast, small | Not human-readable | ✅ **RECOMMENDED for production** |
| **YAML** | Most readable | Slowest, escape issues | ❌ Too slow |
| **Protocol Buffers** | Smallest, fastest | Requires schema compilation | 🤔 Overkill? |

**Decision:** **MessagePack for production**, JSON for development/debugging.

#### Image Handling Strategy

**Options:**

1. **Reference (Recommended):**
   ```json
   {
     "image": {
       "src": "/assets/images/hero-bg.jpg",
       "alt": "Hero background",
       "width": 1920,
       "height": 1080
     }
   }
   ```
   Images stored separately, MODEL contains paths.

2. **Embed (Base64):**
   ```json
   {
     "image": {
       "data": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
       "alt": "Hero background"
     }
   }
   ```
   Images embedded in MODEL (bloats file size).

**Decision:** **Reference strategy**. MODEL + separate `assets/` directory.

#### Complete MODEL Schema

```python
# src_py/model_builder/model_schema.py

from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime

class ModelMeta(BaseModel):
    """MODEL metadata."""
    generated_at: datetime = Field(..., description="Generation timestamp")
    generator_version: str = Field(..., description="ASTROFORGE version")
    source_config: str = Field(..., description="Source config directory")
    model_schema_version: str = Field(default="1.0.0")
    languages: list[str] = Field(..., description="All site languages")
    default_language: str = Field(..., description="Default language")

class ResolvedURL(BaseModel):
    """Fully resolved URL with all variants."""
    path: dict[str, str] = Field(..., description="URL path per language")
    canonical: str = Field(..., description="Canonical URL (default language)")
    hreflang: list[dict[str, str]] = Field(..., description="All language variants")

    # Example:
    # {
    #   "path": {"en": "/about/", "sl": "/o-nas/"},
    #   "canonical": "https://example.com/about/",
    #   "hreflang": [
    #     {"lang": "en", "url": "https://example.com/about/"},
    #     {"lang": "sl", "url": "https://example.com/sl/o-nas/"}
    #   ]
    # }

class ResolvedHead(BaseModel):
    """Complete head tags for page."""
    title: dict[str, str] = Field(..., description="Page title per language")
    meta: list[dict[str, str]] = Field(..., description="All meta tags")
    jsonld: dict = Field(..., description="Complete Schema.org JSON-LD")
    canonical: str = Field(..., description="Canonical URL")
    hreflang: list[dict[str, str]] = Field(..., description="Language alternates")
    og: dict[str, str] = Field(..., description="Open Graph tags")
    twitter: dict[str, str] = Field(..., description="Twitter Card tags")

class ResolvedSection(BaseModel):
    """Fully resolved section with all data."""
    type: str = Field(..., description="Section type (hero, features, etc.)")
    data: dict = Field(..., description="Complete section data (all resolved)")
    schema_jsonld: dict | None = Field(default=None, description="Section Schema.org")

    # All references resolved, all translations present
    # Example:
    # {
    #   "type": "features",
    #   "data": {
    #     "title": {"en": "Our Services", "sl": "Naše storitve"},
    #     "items": [
    #       {
    #         "title": {"en": "SEO", "sl": "SEO"},
    #         "description": {"en": "...", "sl": "..."},
    #         "author": {  # RESOLVED (not just "john-doe")
    #           "name": "John Doe",
    #           "bio": "SEO expert",
    #           "avatar": "/assets/images/john-doe.jpg"
    #         }
    #       }
    #     ]
    #   }
    # }

class ResolvedPage(BaseModel):
    """Fully resolved page in MODEL."""
    id: str = Field(..., description="Page ID")
    type: Literal["regular", "collection"] = Field(..., description="Page type")
    url: ResolvedURL = Field(..., description="All URL variants")
    head: ResolvedHead = Field(..., description="Complete head tags")
    sections: list[ResolvedSection] = Field(..., description="All sections resolved")
    breadcrumbs: list[dict[str, str]] = Field(..., description="Breadcrumb trail")
    navigation: dict = Field(..., description="Resolved navigation for this page")

    # Collection-specific fields
    collection_items: list['ResolvedPage'] | None = Field(
        default=None,
        description="If collection, all items (resolved)"
    )
    collection_metadata: dict | None = Field(
        default=None,
        description="Collection-specific metadata"
    )

class AssetManifest(BaseModel):
    """Asset registry."""
    images: list[dict[str, str]] = Field(default_factory=list)
    fonts: list[dict[str, str]] = Field(default_factory=list)
    videos: list[dict[str, str]] = Field(default_factory=list)
    documents: list[dict[str, str]] = Field(default_factory=list)

class WebsiteModel(BaseModel):
    """Complete website MODEL."""
    meta: ModelMeta = Field(..., description="MODEL metadata")
    site: dict = Field(..., description="Site-level config (brand, etc.)")
    pages: list[ResolvedPage] = Field(..., description="All pages fully resolved")
    assets: AssetManifest = Field(..., description="Asset manifest")
    sitemaps: dict[str, list[str]] = Field(..., description="Sitemap per language")
    navigation: dict = Field(..., description="Default navigation config")

    def to_messagepack(self) -> bytes:
        """Serialize to MessagePack."""
        import msgpack
        return msgpack.packb(self.model_dump(), use_bin_type=True)

    @classmethod
    def from_messagepack(cls, data: bytes) -> 'WebsiteModel':
        """Deserialize from MessagePack."""
        import msgpack
        return cls(**msgpack.unpackb(data, raw=False))
```

### D.3.2: Resolution Engine

Core logic that resolves all references and generates complete data.

```python
# src_py/model_builder/resolver.py

class ResolutionEngine:
    """Resolves all references and generates complete MODEL."""

    def __init__(self, config: SiteConfig):
        self.config = config
        self.page_index = self._build_page_index()
        self.url_cache = {}
        self.jsonld_cache = {}

    def resolve_page(self, page: PageConfig) -> ResolvedPage:
        """Fully resolve a single page."""
        return ResolvedPage(
            id=page.page_id,
            type=page.type,
            url=self._resolve_urls(page),
            head=self._resolve_head(page),
            sections=self._resolve_sections(page),
            breadcrumbs=self._generate_breadcrumbs(page),
            navigation=self._resolve_navigation(page),
            collection_items=self._resolve_collection_items(page) if page.type == 'collection' else None,
            collection_metadata=self._resolve_collection_metadata(page) if page.type == 'collection' else None
        )

    def _resolve_urls(self, page: PageConfig) -> ResolvedURL:
        """Generate all URL variants."""
        paths = {}
        hreflang = []

        for lang in self.config.languages:
            if lang == self.config.default_language:
                path = f"/{page.slug[lang]}/"
            else:
                path = f"/{lang}/{page.slug[lang]}/"

            paths[lang] = path
            full_url = f"{self.config.base_url}{path}"
            hreflang.append({"lang": lang, "url": full_url})

        canonical = f"{self.config.base_url}{paths[self.config.default_language]}"

        return ResolvedURL(
            path=paths,
            canonical=canonical,
            hreflang=hreflang
        )

    def _resolve_head(self, page: PageConfig) -> ResolvedHead:
        """Generate complete head tags."""
        url_data = self._resolve_urls(page)

        # Generate all meta tags
        meta_tags = []

        # Description
        for lang in self.config.languages:
            meta_tags.append({
                "name": "description",
                "content": page.meta_description.get(lang, ""),
                "lang": lang
            })

        # Open Graph
        og_tags = {}
        for lang in self.config.languages:
            og_tags[lang] = {
                "og:title": page.title[lang],
                "og:description": page.meta_description.get(lang, ""),
                "og:url": url_data.path[lang],
                "og:type": "website",
                "og:image": page.og_image if page.og_image else self.config.default_og_image
            }

        # Twitter Card
        twitter_tags = {}
        for lang in self.config.languages:
            twitter_tags[lang] = {
                "twitter:card": "summary_large_image",
                "twitter:title": page.title[lang],
                "twitter:description": page.meta_description.get(lang, ""),
                "twitter:image": page.og_image if page.og_image else self.config.default_og_image
            }

        # JSON-LD Schema.org
        jsonld = self._generate_jsonld(page)

        return ResolvedHead(
            title=page.title,
            meta=meta_tags,
            jsonld=jsonld,
            canonical=url_data.canonical,
            hreflang=url_data.hreflang,
            og=og_tags,
            twitter=twitter_tags
        )

    def _resolve_sections(self, page: PageConfig) -> list[ResolvedSection]:
        """Resolve all sections on page."""
        resolved_sections = []

        for section in page.sections:
            # Deep resolve all references in section data
            resolved_data = self._resolve_references_in_dict(section.data)

            # Generate section JSON-LD if applicable
            section_jsonld = self._generate_section_jsonld(section, resolved_data)

            resolved_sections.append(ResolvedSection(
                type=section.type,
                data=resolved_data,
                schema_jsonld=section_jsonld
            ))

        return resolved_sections

    def _resolve_references_in_dict(self, data: dict) -> dict:
        """
        Recursively resolve all references in dictionary.

        Example:
        Input:  {"author": "john-doe"}
        Output: {"author": {"name": "John Doe", "bio": "...", "avatar": "..."}}
        """
        resolved = {}

        for key, value in data.items():
            if isinstance(value, dict):
                resolved[key] = self._resolve_references_in_dict(value)
            elif isinstance(value, list):
                resolved[key] = [
                    self._resolve_references_in_dict(item) if isinstance(item, dict) else item
                    for item in value
                ]
            elif self._is_reference_field(key):
                # Resolve reference
                target_page = self._find_page_by_id(value)
                if target_page:
                    resolved[key] = target_page.model_dump()
                else:
                    # Reference not found (should have been caught by precompiler)
                    resolved[key] = {"_error": f"Reference '{value}' not found"}
            else:
                resolved[key] = value

        return resolved

    def _generate_jsonld(self, page: PageConfig) -> dict:
        """Generate complete Schema.org JSON-LD."""
        base_schema = {
            "@context": "https://schema.org",
            "@type": page.schema_type,
            "name": page.title,
            "url": self._resolve_urls(page).canonical
        }

        # Add page-specific schema properties
        if page.schema_type == "BlogPosting":
            base_schema.update({
                "headline": page.title[self.config.default_language],
                "datePublished": page.published_date.isoformat() if page.published_date else None,
                "dateModified": page.modified_date.isoformat() if page.modified_date else None,
                "author": self._resolve_author_schema(page),
                "publisher": self._generate_publisher_schema()
            })

        # Add breadcrumbs
        base_schema["breadcrumb"] = self._generate_breadcrumb_schema(page)

        return base_schema

    def _generate_breadcrumbs(self, page: PageConfig) -> list[dict[str, str]]:
        """Generate breadcrumb trail."""
        breadcrumbs = []

        # Always start with home
        breadcrumbs.append({
            "label": {"en": "Home", "sl": "Domov"},  # Get from config
            "url": "/"
        })

        # If collection item, add collection page
        if self._is_collection_item(page):
            parent_collection = self._find_parent_collection(page)
            if parent_collection:
                breadcrumbs.append({
                    "label": parent_collection.title,
                    "url": self._resolve_urls(parent_collection).path[self.config.default_language]
                })

        # Add current page (no URL)
        breadcrumbs.append({
            "label": page.title,
            "url": None
        })

        return breadcrumbs

    def _resolve_navigation(self, page: PageConfig) -> dict:
        """Resolve navigation for this specific page."""
        # Use navigation resolution algorithm from D.2.3
        url = self._resolve_urls(page).path[self.config.default_language]
        return resolve_navigation_for_url(url, self.config)

    def _resolve_collection_items(self, page: PageConfig) -> list[ResolvedPage]:
        """Resolve all items in collection."""
        if page.type != 'collection':
            return None

        collection_folder = f"{page.page_id}-colllection"
        items = self._load_collection_items(collection_folder)

        return [self.resolve_page(item) for item in items]
```

### D.3.3: Compilation Pipeline

```python
# src_py/model_builder/compiler.py

class ModelCompiler:
    """Compiles configs into complete website MODEL."""

    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.cache_dir = config_dir / ".astroforge" / "model-cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def compile(self, output_path: Path, format: Literal["json", "msgpack"] = "msgpack") -> CompilationResult:
        """
        Compile configs into MODEL.

        Args:
            output_path: Where to write MODEL file
            format: Output format (json or msgpack)

        Returns:
            CompilationResult with stats and timings
        """
        start_time = time.time()

        # Load and validate configs
        logger.info("Loading configs...")
        config = SiteConfig.load_from_directory(self.config_dir)
        load_time = time.time() - start_time

        # Initialize resolution engine
        logger.info("Initializing resolution engine...")
        resolver = ResolutionEngine(config)

        # Resolve all pages
        logger.info(f"Resolving {len(config.pages)} pages...")
        resolve_start = time.time()
        resolved_pages = []

        for page in config.pages:
            resolved_page = resolver.resolve_page(page)
            resolved_pages.append(resolved_page)

        resolve_time = time.time() - resolve_start

        # Build asset manifest
        logger.info("Building asset manifest...")
        assets = self._build_asset_manifest(config)

        # Generate sitemaps
        logger.info("Generating sitemaps...")
        sitemaps = self._generate_sitemaps(resolved_pages, config)

        # Create MODEL
        logger.info("Creating MODEL...")
        model = WebsiteModel(
            meta=ModelMeta(
                generated_at=datetime.now(),
                generator_version=get_version(),
                source_config=str(self.config_dir),
                languages=config.languages,
                default_language=config.default_language
            ),
            site=config.site.model_dump(),
            pages=resolved_pages,
            assets=assets,
            sitemaps=sitemaps,
            navigation=resolver._resolve_navigation(config.pages[0])  # Default nav
        )

        # Write MODEL
        logger.info(f"Writing MODEL to {output_path}...")
        if format == "json":
            output_path.write_text(model.model_dump_json(indent=2))
        elif format == "msgpack":
            output_path.write_bytes(model.to_messagepack())

        total_time = time.time() - start_time

        return CompilationResult(
            success=True,
            output_path=output_path,
            format=format,
            stats={
                "pages": len(resolved_pages),
                "sections": sum(len(p.sections) for p in resolved_pages),
                "assets": len(assets.images) + len(assets.fonts),
                "load_time": load_time,
                "resolve_time": resolve_time,
                "total_time": total_time
            }
        )

    def compile_incremental(self, changed_files: list[Path]) -> CompilationResult:
        """
        Incremental compilation (only recompile changed pages).

        Uses caching to avoid recompiling unchanged pages.
        """
        # Load cache index
        cache_index = self._load_cache_index()

        # Determine which pages need recompilation
        affected_pages = self._determine_affected_pages(changed_files, cache_index)

        # Compile only affected pages
        # ... (implementation similar to full compile, but selective)

    def _build_asset_manifest(self, config: SiteConfig) -> AssetManifest:
        """Build asset registry."""
        manifest = AssetManifest()

        # Scan assets directory
        assets_dir = self.config_dir / "assets"
        if assets_dir.exists():
            for image_file in assets_dir.glob("**/*.{jpg,jpeg,png,webp,svg}"):
                manifest.images.append({
                    "path": str(image_file.relative_to(self.config_dir)),
                    "url": f"/assets/{image_file.relative_to(assets_dir)}",
                    "size": image_file.stat().st_size
                })

        return manifest

    def _generate_sitemaps(self, pages: list[ResolvedPage], config: SiteConfig) -> dict[str, list[str]]:
        """Generate sitemap per language."""
        sitemaps = {}

        for lang in config.languages:
            sitemap_urls = []
            for page in pages:
                # Skip noindex pages
                if page.head.meta.get("robots") == "noindex":
                    continue

                sitemap_urls.append(f"{config.base_url}{page.url.path[lang]}")

            sitemaps[lang] = sitemap_urls

        return sitemaps
```

### D.3.4: MODEL Validators

```python
# src_py/model_builder/validators.py

class ModelValidator:
    """Validates compiled MODEL."""

    def validate(self, model: WebsiteModel) -> ValidationReport:
        """Run all validation checks."""
        report = ValidationReport()

        # Check URL uniqueness
        url_issues = self._validate_url_uniqueness(model)
        report.add_issues(url_issues)

        # Check internal references
        ref_issues = self._validate_internal_references(model)
        report.add_issues(ref_issues)

        # Check translation completeness
        trans_issues = self._validate_translations(model)
        report.add_issues(trans_issues)

        # Check Schema.org validity
        schema_issues = self._validate_schema_org(model)
        report.add_issues(schema_issues)

        return report

    def _validate_url_uniqueness(self, model: WebsiteModel) -> list[ValidationIssue]:
        """Ensure all URLs are unique per language."""
        issues = []

        for lang in model.meta.languages:
            urls = {}
            for page in model.pages:
                url = page.url.path[lang]
                if url in urls:
                    issues.append(ValidationIssue(
                        severity="ERROR",
                        message=f"Duplicate URL in {lang}: {url}",
                        pages=[page.id, urls[url]]
                    ))
                urls[url] = page.id

        return issues

    def _validate_internal_references(self, model: WebsiteModel) -> list[ValidationIssue]:
        """Check all internal links are valid."""
        issues = []
        page_ids = {p.id for p in model.pages}

        for page in model.pages:
            # Check all href fields in sections
            for section in page.sections:
                hrefs = self._extract_hrefs(section.data)
                for href in hrefs:
                    if href.startswith('/'):  # Internal link
                        # Check if target page exists
                        target_id = self._url_to_page_id(href)
                        if target_id and target_id not in page_ids:
                            issues.append(ValidationIssue(
                                severity="ERROR",
                                message=f"Broken internal link: {href}",
                                page=page.id
                            ))

        return issues
```

---

## D.4: VERIFICATION & TOOLING

### D.4.1: MODEL Diff Tools

```python
# src_py/model_builder/diff.py

class ModelDiff:
    """Compare two MODELS and show differences."""

    def diff(self, old_model: WebsiteModel, new_model: WebsiteModel) -> DiffReport:
        """Generate diff report."""
        report = DiffReport()

        # Pages added/removed/modified
        old_ids = {p.id for p in old_model.pages}
        new_ids = {p.id for p in new_model.pages}

        report.pages_added = new_ids - old_ids
        report.pages_removed = old_ids - new_ids
        report.pages_modified = self._find_modified_pages(old_model, new_model)

        # Detailed section-level diffs
        for page_id in report.pages_modified:
            old_page = next(p for p in old_model.pages if p.id == page_id)
            new_page = next(p for p in new_model.pages if p.id == page_id)

            page_diff = self._diff_pages(old_page, new_page)
            report.page_diffs[page_id] = page_diff

        return report
```

### D.4.2: MODEL Inspector (CLI)

```bash
# Usage examples

# Inspect specific page
astroforge model inspect output/model.msgpack --page home

# Query pages with funnel
astroforge model inspect output/model.msgpack --query "pages with funnel_id=main-funnel"

# Compare two models
astroforge model diff old-model.msgpack new-model.msgpack

# Extract navigation config
astroforge model inspect output/model.msgpack --navigation

# List all Schema.org types used
astroforge model inspect output/model.msgpack --schema-types
```

### D.4.3: Framework Adapters

```python
# Astro adapter example
# frameworks/astro/adapter.py

class AstroAdapter:
    """Generate Astro project from MODEL."""

    def generate(self, model: WebsiteModel, output_dir: Path):
        """Generate complete Astro project."""
        # Create Astro project structure
        (output_dir / "src" / "pages").mkdir(parents=True)

        # Generate page files
        for page in model.pages:
            self._generate_page_file(page, output_dir)

        # Generate components
        self._generate_components(model, output_dir)

        # Copy assets
        self._copy_assets(model, output_dir)

    def _generate_page_file(self, page: ResolvedPage, output_dir: Path):
        """Generate Astro page file."""
        template = """
---
import Layout from '@layouts/Layout.astro';
import Hero from '@components/sections/Hero.astro';
// ... other imports

const pageData = {{ page_data }};
---

<Layout head={pageData.head}>
  {pageData.sections.map(section => {
    // Render section components
  })}
</Layout>
"""
        # ... render template
```

---

## TIMELINE & PRIORITIES

```
PHASE D EXECUTION PLAN (16-20 weeks)

PRIORITY 1: D.1 - PRECOMPILER (6 weeks) ← MUST COMPLETE FIRST
├─ Week 1-2: D.1.0 + D.1.1 (Universal checks + Detection rules)
├─ Week 3: D.1.2 (Auto-correction generator)
├─ Week 4-5: D.1.3 (Dashboard feedback UI)
└─ Week 6: D.1.4 (Write-back system)

PRIORITY 2: D.2.3 - NAVIGATION OVERHAUL (2 weeks) ← PARALLEL WITH D.1.4
├─ Week 5: New Pydantic models
└─ Week 6: Migration script + validation

PRIORITY 3: D.2.2 - 3D VISUALIZATION PROTOTYPE (2 weeks) ← RESEARCH
├─ Week 7-8: Three.js prototype
└─ Decision point: Continue or pivot

PRIORITY 4: D.3 - MODEL COMPILER (6 weeks) ← AFTER D.1 COMPLETE
├─ Week 9: D.3.1 (MODEL schema design)
├─ Week 10-11: D.3.2 (Resolution engine)
├─ Week 12-13: D.3.3 (Compilation pipeline)
└─ Week 14: D.3.4 (MODEL validators)

PRIORITY 5: D.2.1 + D.2.4 - DASHBOARD ENHANCEMENTS (4 weeks)
├─ Week 15-16: D.2.1 (Enhanced visualization)
└─ Week 17-18: D.2.4 (CMS integration)

PRIORITY 6: D.4 - VERIFICATION TOOLING (2 weeks)
└─ Week 19-20: Diff tools, CLI inspector, docs

Total: 20 weeks (5 months)
```

---

## SUCCESS CRITERIA

### Phase D Complete When:

- [ ] **D.1: Precompiler**
  - [ ] All 8 rule categories implemented
  - [ ] Universal collection checks (no hardcoded types)
  - [ ] Dashboard feedback UI functional
  - [ ] Write-back system with undo
  - [ ] Tested on tejl-agency configs

- [ ] **D.2: Dashboard**
  - [ ] 100% config visualization coverage
  - [ ] Content expansion (sections → items → properties)
  - [ ] Navigation overhaul complete
  - [ ] Mega menu support
  - [ ] CMS inline editing functional
  - [ ] 3D visualization (Three.js or Unity) decided

- [ ] **D.3: MODEL Compiler**
  - [ ] MODEL schema finalized
  - [ ] All references resolved
  - [ ] Complete JSON-LD generation
  - [ ] Correct hreflang + canonical
  - [ ] MessagePack format working
  - [ ] Compilation <5s for 100+ pages

- [ ] **D.4: Verification**
  - [ ] MODEL validators passing
  - [ ] Diff tools working
  - [ ] CLI inspector functional
  - [ ] Documentation complete

---

## NEXT ACTIONS

1. **Review and approve this specification**
2. **Create ADR for Navigation Architecture change** (major breaking change)
3. **Create ADR for MODEL format decision** (MessagePack vs JSON)
4. **Create Work Order for D.1.0** (Code audit for hardcoded collection checks)
5. **Create Work Order for D.1.1** (Detection Rules Engine implementation)

---

**END OF PHASE D SPECIFICATION v1.0**
