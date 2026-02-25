# Enterprise Components

> **Created:** 2026-01-21
> **Purpose:** Documentation for enterprise-grade navigation and content components

This guide documents the enterprise components in ASTROFORGE for building sophisticated websites with hierarchical navigation, department contexts, and advanced content organization.

---

## Table of Contents

1. [Hierarchical Navigation](#hierarchical-navigation)
2. [Department Indicator](#department-indicator)
3. [Sub-Navigation Component](#sub-navigation-component)
4. [Anchor Navigation Component](#anchor-navigation-component)
5. [Tool Showcase Component](#tool-showcase-component)
6. [Related Pages Component (Enhanced)](#related-pages-component-enhanced)
7. [Tab Component Rendering](#tab-component-rendering)

---

## Hierarchical Navigation

### Overview

The global navigation supports hierarchical dropdown menus for enterprise-scale websites with complex information architecture.

### Configuration in `site_config.yaml`

```yaml
global_nav_links:
  en:
    home: Home
    # Simple link (no dropdown)

    products:
      text: Products
      page_id: products
      children:
        - text: Platform Overview
          page_id: products
        - text: Developer Tools
          page_id: ide_tools
        - text: Design Tools
          page_id: ui_design_tools

    development:
      text: Development
      page_id: development
      department: Development  # Enables department indicator
      children:
        - text: Documentation
          page_id: docs
        - text: Downloads
          page_id: dev_resources
```

### Structure

| Field | Type | Description |
|-------|------|-------------|
| `text` | string | Display text for the nav item |
| `page_id` | string | Link target (resolved to URL) |
| `department` | string | Optional department name for indicator |
| `children` | array | Child items for dropdown menu |

### Header Rendering

The header template (`header.astro.j2`) automatically:
1. Detects hierarchical structure
2. Renders dropdown menus for items with `children`
3. Adds hover/click interactions
4. Shows department indicator when applicable

---

## Department Indicator

### Overview

When a page belongs to a "department" (like Development, Learning, etc.), the header shows:

```
[Logo] | Development
```

### How It Works

1. **Detection:** The header checks if current page's nav item has a `department` field
2. **Display:** Shows separator (`|`) and department name next to logo
3. **Styling:** Uses `.navbar-department` CSS classes

### CSS Classes

```css
.navbar-department {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.navbar-department-separator {
  color: var(--color-border);
  font-weight: 300;
}

.navbar-department-name {
  font-weight: 500;
  color: var(--color-text-secondary);
}
```

---

## Sub-Navigation Component

### Overview

Department-level sub-navigation bar that appears below the main header. Used for section-specific navigation within a department.

### Section Type

```yaml
type: sub_navigation
```

### Pydantic Model

**File:** `src_py/config_models/sections/navigation.py`

```python
class SubNavigationSectionContentModel(BaseSectionContent):
    items: List[SubNavItemModel] = Field(default_factory=list)
    sticky: bool = False
    show_back_link: bool = False
    back_link_url: Optional[str] = None
    back_link_text: Optional[str] = None
```

### Configuration Example

```yaml
- type: sub_navigation
  id: dev-sub-nav
  content:
    items:
      - label: "Overview"
        url: "/development/"
      - label: "Platform"
        url: "/products/"
      - label: "IDE Tools"
        url: "/ide-tools/"
      - label: "Documentation"
        url: "/docs/"
    sticky: true
    show_back_link: false
```

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `items` | array | `[]` | Navigation items |
| `items[].label` | string | required | Display text |
| `items[].url` | string | required | Link URL |
| `items[].icon` | string | optional | Icon name |
| `items[].children` | array | optional | Dropdown items |
| `sticky` | boolean | `false` | Stick to top on scroll |
| `show_back_link` | boolean | `false` | Show back navigation |
| `back_link_url` | string | optional | Back link URL |
| `back_link_text` | string | optional | Back link text |

### Template

**File:** `templates_astro/src/components/sections/sub-navigation.astro.j2`

---

## Anchor Navigation Component

### Overview

In-page navigation for jumping to sections within the same page. Features scroll-spy to highlight current section.

### Section Type

```yaml
type: anchor_navigation
```

### Pydantic Model

**File:** `src_py/config_models/sections/navigation.py`

```python
class AnchorNavigationSectionContentModel(BaseSectionContent):
    items: List[AnchorNavItemModel] = Field(default_factory=list)
    sticky: bool = True
    style: Optional[str] = None  # "tabs", "pills", "underline"
    highlight_current: bool = True
```

### Configuration Example

```yaml
- type: anchor_navigation
  id: dev-anchor-nav
  content:
    items:
      - label: "Development Tools"
        target: "#dev-tools"
      - label: "Frameworks"
        target: "#frameworks"
      - label: "Design Tools"
        target: "#design-tools"
      - label: "Learning Resources"
        target: "#learning"
    sticky: true
    style: tabs
    highlight_current: true
```

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `items` | array | `[]` | Anchor items |
| `items[].label` | string | required | Display text |
| `items[].target` | string | required | Target selector (e.g., `#section-id`) |
| `items[].icon` | string | optional | Icon name |
| `sticky` | boolean | `true` | Stick to top on scroll |
| `style` | string | `null` | Visual style: `tabs`, `pills`, `underline` |
| `highlight_current` | boolean | `true` | Highlight active section |

### Features

- **Scroll Spy:** Automatically highlights the nav item for the currently visible section
- **Smooth Scrolling:** Smooth scroll to target section on click
- **URL Hash Updates:** Updates URL hash without page reload
- **Keyboard Accessible:** Full keyboard navigation support

### Template

**File:** `templates_astro/src/components/sections/anchor-navigation.astro.j2`

---

## Tool Showcase Component

### Overview

Display development tools, software, or products with rich details including platforms, features, and CTAs.

### Section Type

```yaml
type: tool_showcase
```

### Pydantic Model

**File:** `src_py/config_models/sections/engagement.py`

```python
class ToolItemModel(BaseModel):
    name: str
    description: str
    icon: Optional[str] = None
    image_src: Optional[str] = None
    image_alt: Optional[str] = None
    badge: Optional[str] = None
    cta_text: Optional[str] = None
    cta_url: Optional[str] = None
    platforms: List[str] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)

class ToolShowcaseSectionContentModel(BaseSectionContent):
    title: Optional[str] = None
    subtitle: Optional[str] = None
    tools: List[ToolItemModel] = Field(default_factory=list)
    columns: int = Field(default=3, ge=2, le=4)
    show_platforms: bool = True
    show_features: bool = True
    featured_tool: Optional[int] = None
```

### Configuration Example

```yaml
- type: tool_showcase
  id: dev-tools
  variant: featured
  content:
    title: "Development Tools"
    subtitle: "Everything you need to build professional applications"
    columns: 3
    show_platforms: true
    show_features: true
    featured_tool: 0
    tools:
      - name: "Code Studio"
        description: "A complete cross-platform integrated development environment."
        icon: "code"
        image_src: "https://example.com/code-studio.png"
        image_alt: "Code Studio IDE"
        badge: "Most Popular"
        cta_text: "Download Free"
        cta_url: "/ide-tools/"
        platforms:
          - Windows
          - macOS
          - Linux
        features:
          - "Intelligent code completion"
          - "Integrated debugger"
          - "Visual UI designer"
          - "Git integration"
```

### Variants

| Variant | Description |
|---------|-------------|
| `default` | Standard card grid |
| `featured` | First tool gets larger featured card |
| `list` | Horizontal list layout |
| `compact` | Smaller, denser cards |

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `title` | string | optional | Section title |
| `subtitle` | string | optional | Section subtitle |
| `tools` | array | `[]` | Tool items |
| `columns` | int | `3` | Grid columns (2-4) |
| `show_platforms` | boolean | `true` | Show platform badges |
| `show_features` | boolean | `true` | Show feature lists |
| `featured_tool` | int | optional | Index of featured tool |

### Template

**File:** `templates_astro/src/components/sections/tool-showcase.astro.j2`

---

## Related Pages Component (Enhanced)

### Overview

Enhanced with collection filtering for cross-site content recommendations.

### Section Type

```yaml
type: related_pages
```

### New Fields Added

```python
class RelatedPagesSectionContentModel(BaseSectionContent):
    # ... existing fields ...

    # Collection filtering
    filter_collections: List[str] = Field(
        default_factory=list,
        description="Filter to multiple collection types"
    )
    exclude_collections: List[str] = Field(
        default_factory=list,
        description="Exclude specific collection types"
    )
    filter_tags: List[str] = Field(
        default_factory=list,
        description="Only include pages with ALL of these tags"
    )
    show_collection_badge: bool = Field(
        default=False,
        description="Show collection type as badge on cards"
    )
    columns: Optional[int] = Field(
        default=None,
        ge=2,
        le=4,
        description="Number of columns (2-4)"
    )
```

### Configuration Example

```yaml
- type: related_pages
  id: dev-related
  content:
    title: "Related Resources"
    subtitle: "Explore more development content"
    filter_collections:
      - blog
    filter_tags:
      - development
      - tools
    max_items: 3
    show_collection_badge: true
    show_date: true
    columns: 3
```

### Variants

| Variant | Description |
|---------|-------------|
| `default` | Standard card grid |
| `compact` | Smaller cards |
| `list` | Vertical list layout |
| `minimal` | Text-only links |
| `footer` | Footer-style display |

---

## Tab Component Rendering

### Critical: Static HTML Rendering

**All tab content is rendered in static HTML at build time.**

The JavaScript only toggles visibility - it does NOT dynamically load content.

### How It Works

1. **Build Time:** Astro renders ALL tab panels into the HTML
2. **Initial State:** First panel visible, others have `hidden` attribute
3. **User Interaction:** JavaScript toggles `hidden` and `is-active` class
4. **No Network Requests:** Content is already in the DOM

### Code Evidence

From `tabs.astro.j2` (lines 123-169):

```astro
{items && items.map((item: TabItem, index: number) => {
  const contentHtml = item.content ? parseMarkdown(item.content) : '';
  return (
    <div
      class={`tab-panel ${index === 0 ? 'is-active' : ''}`}
      hidden={index !== 0}  // Hidden, but present in HTML
    >
      <div class="tab-content" set:html={contentHtml} />
    </div>
  );
})}
```

### SEO Implications

- **Fully Crawlable:** All tab content is visible to search engine crawlers
- **No JavaScript Required:** Content accessible even with JS disabled (all visible)
- **Structured Data:** Can include Schema.org markup in any tab panel

### Two Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `content` | Show/hide panels with JS | Interactive content, FAQs |
| `navigation` | Link to static routes | Blog categories, sections |

---

## Demo Page

See the development page for a working example:

**File:** `config/enterprise-default/pages/development.yaml`

This page demonstrates:
- Sub-navigation component
- Anchor navigation with scroll spy
- Tool showcase with featured item
- Enhanced related pages with collection filtering
- CTA banner

---

## CSS Classes Reference

### Navigation Components

```css
/* Sub Navigation */
.sub-navigation-section
.sub-nav-container
.sub-nav-back-link
.sub-nav-items
.sub-nav-link
.sub-nav-dropdown

/* Anchor Navigation */
.anchor-navigation-section
.anchor-nav-container
.anchor-nav-items
.anchor-nav-link
.anchor-nav-link.is-active

/* Department Indicator */
.navbar-department
.navbar-department-separator
.navbar-department-name

/* Dropdown Menus */
.navbar-item.has-dropdown
.navbar-dropdown
.navbar-dropdown-item
```

### Tool Showcase

```css
.tool-showcase-section
.tool-showcase-grid
.tool-card
.tool-card-featured
.tool-badge
.tool-platforms
.tool-platform-badge
.tool-features
.tool-cta
```

### Related Pages Enhanced

```css
.related-pages-section[data-variant="compact"]
.related-pages-section[data-variant="list"]
.related-pages-section[data-variant="minimal"]
.related-page-badge
```
