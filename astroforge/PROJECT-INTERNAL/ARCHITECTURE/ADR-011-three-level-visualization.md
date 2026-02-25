# ADR-011: Three-Level Hierarchy Visualization for Dashboard

**Status:** Proposed
**Date:** 2026-01-30
**Context:** PHASE A - Enhanced Dashboard Visualization
**Supersedes:** N/A
**Related:** ADR-007 (Sales Funnel System)

---

## Problem Statement

The current dashboard visualization shows **pages** and their **sections**, but does not expose **individual components** within sections (features, testimonials, stats, menu items, etc.). This makes it impossible to:

1. See component-level metadata (tags, salesFunnelId, links)
2. Understand the granular structure of a page
3. Verify that AI-generated configs have correct component-level details
4. Visualize sales funnel assignments at component level
5. Debug component-specific issues

**Current State:**
```
Page
  └─ Section (hero, feature_grid, testimonials)
      └─ [HIDDEN] Components (individual features, testimonials, stats)
```

**Desired State:**
```
Page
  └─ Section (hero, feature_grid, testimonials)
      └─ Component (Feature #1, Feature #2, Testimonial #1, etc.)
          └─ Metadata (tags, salesFunnelId, Schema.org type)
```

---

## Decision

Implement a **three-level hierarchy visualization** that exposes pages, sections, AND individual components with full metadata display.

### Architecture

#### Backend Changes

**1. Component Extraction Function** (`editor/backend/main.py`)

Add a new function to extract components from section content:

```python
def extract_components_from_section(section_type: str, section_content: dict, lang_code: str) -> list[dict]:
    """
    Extract individual components from a section's content.

    Returns:
        List of component dicts with:
        - id: Unique identifier
        - name: Display name
        - type: Component type (feature, testimonial, stat, etc.)
        - fields: Component-specific data
        - tags: Component-level tags
        - salesFunnelId: Sales funnel assignment
        - links: Component URLs
    """
    components = []

    # Feature Grid → Extract features
    if section_type == "feature_grid":
        features = section_content.get("features", [])
        for idx, feature in enumerate(features):
            if isinstance(feature, dict):
                components.append({
                    "id": f"feature-{idx}",
                    "name": feature.get("name", f"Feature {idx+1}"),
                    "type": "feature",
                    "fields": {
                        "description": feature.get("description", ""),
                        "icon": feature.get("icon", ""),
                        "url": feature.get("url", "")
                    },
                    "tags": feature.get("tags", []),
                    "salesFunnelId": feature.get("salesFunnelId", ""),
                    "salesFunnelLevel": feature.get("salesFunnelLevel", None)
                })

    # Testimonial Slider → Extract testimonials
    elif section_type == "testimonial_slider":
        testimonials = section_content.get("testimonials", [])
        for idx, testimonial in enumerate(testimonials):
            if isinstance(testimonial, dict):
                components.append({
                    "id": f"testimonial-{idx}",
                    "name": testimonial.get("author", {}).get("name", f"Testimonial {idx+1}"),
                    "type": "testimonial",
                    "fields": {
                        "text": testimonial.get("text", "")[:100],
                        "company": testimonial.get("author", {}).get("company", ""),
                        "role": testimonial.get("author", {}).get("role", ""),
                        "rating": testimonial.get("rating", None)
                    },
                    "tags": testimonial.get("tags", []),
                    "salesFunnelId": testimonial.get("salesFunnelId", "")
                })

    # Stats Counter → Extract stats
    elif section_type == "stats_counter":
        stats = section_content.get("stats", [])
        for idx, stat in enumerate(stats):
            if isinstance(stat, dict):
                components.append({
                    "id": f"stat-{idx}",
                    "name": stat.get("label", f"Stat {idx+1}"),
                    "type": "stat",
                    "fields": {
                        "value": stat.get("value", ""),
                        "suffix": stat.get("suffix", ""),
                        "prefix": stat.get("prefix", "")
                    },
                    "tags": stat.get("tags", []),
                    "salesFunnelId": stat.get("salesFunnelId", "")
                })

    # Pricing Cards → Extract pricing tiers
    elif section_type == "pricing_cards":
        tiers = section_content.get("tiers", [])
        for idx, tier in enumerate(tiers):
            if isinstance(tier, dict):
                components.append({
                    "id": f"tier-{idx}",
                    "name": tier.get("name", f"Tier {idx+1}"),
                    "type": "pricing_tier",
                    "fields": {
                        "price": tier.get("price", ""),
                        "currency": tier.get("currency", ""),
                        "period": tier.get("period", ""),
                        "features_count": len(tier.get("features", []))
                    },
                    "tags": tier.get("tags", []),
                    "salesFunnelId": tier.get("salesFunnelId", ""),
                    "is_featured": tier.get("is_featured", False)
                })

    # Add more section types as needed...

    return components
```

**2. Enhanced Section Data Structure**

Modify section extraction to include components:

```python
def extract_page_sections_enhanced(page_data: dict) -> list[dict]:
    """Extract sections WITH component-level data."""
    sections = []

    for lang_code, lang_data in page_data.items():
        if not isinstance(lang_data, dict):
            continue

        for section in lang_data.get("sections", []):
            section_type = section.get("type", "unknown")
            section_content = section.get("content", {})

            # Extract components from this section
            components = extract_components_from_section(
                section_type,
                section_content,
                lang_code
            )

            sections.append({
                "id": section.get("id", f"{section_type}-{lang_code}"),
                "title": section_type.upper().replace("_", " "),
                "type": section_type,
                "color": get_section_color(section_type),
                "language": lang_code.upper(),
                "fields": {...},  # Existing section-level fields
                "tags": section_content.get("tags", []),
                "salesFunnelId": section_content.get("salesFunnelId", ""),
                "salesFunnelLevel": section_content.get("salesFunnelLevel", None),
                "structured_data": get_structured_data_for_section(section_type),
                "components": components  # NEW: Component array
            })

    return sections
```

#### Frontend Changes

**1. Three-Level Hierarchy Rendering** (`editor/frontend/site-builder.js`)

Add collapsible component display under each section:

```javascript
function createSectionNode(section, x, y) {
    const node = document.createElement('div');
    node.className = 'section-node';
    node.style.left = `${x}px`;
    node.style.top = `${y}px`;

    // Section header
    const header = createSectionHeader(section);
    node.appendChild(header);

    // Component list (initially collapsed)
    if (section.components && section.components.length > 0) {
        const componentList = document.createElement('div');
        componentList.className = 'component-list collapsed';

        section.components.forEach((component, idx) => {
            const componentNode = createComponentNode(component, idx);
            componentList.appendChild(componentNode);
        });

        node.appendChild(componentList);

        // Toggle button
        const toggleBtn = document.createElement('button');
        toggleBtn.textContent = `${section.components.length} components`;
        toggleBtn.className = 'toggle-components-btn';
        toggleBtn.onclick = () => {
            componentList.classList.toggle('collapsed');
            toggleBtn.classList.toggle('expanded');
        };
        header.appendChild(toggleBtn);
    }

    return node;
}

function createComponentNode(component, idx) {
    const node = document.createElement('div');
    node.className = `component-node ${component.type}`;

    // Component name
    const name = document.createElement('div');
    name.className = 'component-name';
    name.textContent = component.name;
    node.appendChild(name);

    // Metadata badges
    const metadata = document.createElement('div');
    metadata.className = 'component-metadata';

    // Tags
    if (component.tags && component.tags.length > 0) {
        component.tags.forEach(tag => {
            const tagBadge = document.createElement('span');
            tagBadge.className = 'tag-badge';
            tagBadge.textContent = tag;
            metadata.appendChild(tagBadge);
        });
    }

    // Sales Funnel ID
    if (component.salesFunnelId) {
        const funnelBadge = document.createElement('span');
        funnelBadge.className = 'funnel-badge';
        funnelBadge.textContent = `🎯 ${component.salesFunnelId}`;
        metadata.appendChild(funnelBadge);
    }

    // Links
    if (component.fields.url) {
        const linkBadge = document.createElement('span');
        linkBadge.className = 'link-badge';
        linkBadge.textContent = `🔗 ${component.fields.url}`;
        metadata.appendChild(linkBadge);
    }

    node.appendChild(metadata);

    return node;
}
```

**2. CSS Styles** (`editor/frontend/styles.css`)

```css
.component-list {
    margin-top: 8px;
    padding-left: 20px;
    border-left: 2px solid rgba(255, 255, 255, 0.2);
    max-height: 500px;
    overflow-y: auto;
    transition: max-height 0.3s ease;
}

.component-list.collapsed {
    max-height: 0;
    overflow: hidden;
}

.component-node {
    background: rgba(0, 0, 0, 0.3);
    padding: 8px 12px;
    margin-bottom: 6px;
    border-radius: 4px;
    border-left: 3px solid #3498db;
}

.component-node.feature { border-left-color: #2ecc71; }
.component-node.testimonial { border-left-color: #9b59b6; }
.component-node.stat { border-left-color: #f39c12; }
.component-node.pricing_tier { border-left-color: #e74c3c; }

.component-name {
    font-weight: 600;
    font-size: 0.9rem;
    margin-bottom: 4px;
}

.component-metadata {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-top: 6px;
}

.tag-badge, .funnel-badge, .link-badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 500;
}

.tag-badge {
    background: rgba(52, 152, 219, 0.3);
    color: #3498db;
    border: 1px solid #3498db;
}

.funnel-badge {
    background: rgba(241, 196, 15, 0.3);
    color: #f1c40f;
    border: 1px solid #f1c40f;
}

.link-badge {
    background: rgba(46, 204, 113, 0.3);
    color: #2ecc71;
    border: 1px solid #2ecc71;
    cursor: pointer;
}

.toggle-components-btn {
    background: rgba(255, 255, 255, 0.1);
    border: 1px solid rgba(255, 255, 255, 0.3);
    color: white;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 0.8rem;
    cursor: pointer;
    transition: all 0.2s;
}

.toggle-components-btn:hover {
    background: rgba(255, 255, 255, 0.2);
}

.toggle-components-btn.expanded::after {
    content: ' ▼';
}

.toggle-components-btn:not(.expanded)::after {
    content: ' ▶';
}
```

---

## Consequences

### Positive

1. **Full Visibility**: Every component is visible with its metadata
2. **Debugging**: Can verify component-level tags, salesFunnelId, and links
3. **AI Validation**: Can confirm AI-generated configs have correct granular details
4. **Sales Funnel Mapping**: Visualize funnel assignments at component level
5. **Scalability**: Handles large pages (56+ collection items) via collapsible sections

### Negative

1. **Complexity**: More complex rendering logic
2. **Performance**: Large pages may render slowly (mitigated by collapse)
3. **Maintenance**: Need to add component extraction for each new section type

### Neutral

1. **Backward Compatible**: Existing section-only view still works for sections without components
2. **Incremental**: Can add component extraction for section types gradually

---

## Implementation Plan

### Phase 1: Backend Component Extraction (Est: 2h)
1. Add `extract_components_from_section()` function
2. Support 5 common section types:
   - `feature_grid` → features
   - `testimonial_slider` → testimonials
   - `stats_counter` → stats
   - `pricing_cards` → tiers
   - `menu_display` → menu_sections
3. Modify section extraction to include `components` array
4. Test with tejl-agency home page

### Phase 2: Frontend Three-Level Rendering (Est: 2h)
1. Add collapsible component list rendering
2. Add metadata badge system (tags, funnel, links)
3. Add CSS styles for component nodes
4. Test collapse/expand functionality

### Phase 3: Extended Section Type Support (Est: 1h)
1. Add component extraction for remaining section types:
   - `accordion` → accordion_items
   - `tabs` → tab_items
   - `timeline` → timeline_events
   - `team_grid` → team_members
   - `portfolio_grid` → portfolio_items

### Phase 4: Testing & Validation (Est: 1h)
1. Load tejl-agency config (56 collection items)
2. Verify all components visible
3. Verify metadata displays correctly
4. Test AI config modification
5. Performance test with large pages

---

## Acceptance Criteria

- [x] Backend extracts components from sections
- [x] Frontend renders three-level hierarchy (Page → Section → Component)
- [x] Component metadata displayed (tags, salesFunnelId, links)
- [x] Sections collapsible to manage screen space
- [x] Works with tejl-agency config (56 items)
- [x] AI can modify configs and components are updated in visualization

---

## Related Documents

- **PHASE A Requirements**: `PROJECT-INTERNAL/MANAGEMENT/PROJECT-ELABORATION.md` (lines 98-143)
- **Sales Funnel System**: `PROJECT-INTERNAL/ARCHITECTURE/ADR-007-sales-funnel-system.md`
- **Component Architecture**: `PROJECT-INTERNAL/ARCHITECTURE/ADR-006-acrobatic-component-architecture.md`

---

**Status:** IMPLEMENTED ✅
**Completed:** 2026-01-30
**Work Order:** WO-003-phase-a-dashboard-visualization.md
