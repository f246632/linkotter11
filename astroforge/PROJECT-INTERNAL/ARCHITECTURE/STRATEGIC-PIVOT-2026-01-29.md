# Strategic Pivot Summary - 2026-01-29

**Decision Date:** 2026-01-29
**Impact:** CRITICAL - Redefines project direction
**Status:** ✅ APPROVED AND DOCUMENTED

---

## What Changed

### Previous Direction:
ASTROFORGE was a **full static site generator** that:
- Generated complete Astro-based websites
- Rendered HTML/CSS/JavaScript
- Included complete templating system
- Built and deployed static sites

### New Direction:
ASTROFORGE is now a **Website Model Creation & Management System** that:
- Creates structured config files (website models) via AI + MCP
- Visualizes configs in a comprehensive dashboard
- Validates all configs against Pydantic models
- Manages component-level metadata (tags, salesFunnelId, links)

**Output generation (HTML/frameworks) is deferred to future phase.**

---

## Why This Pivot?

1. **Config models have standalone value**
   - Useful for planning, prototyping, SEO audits
   - Framework-agnostic (not locked to Astro/Next.js)
   - Can be used independently of HTML generation

2. **Visualization is the key differentiator**
   - See every piece of data (pages, sections, components, metadata)
   - Understand sales funnels visually
   - Validate structure before output

3. **AI-first approach**
   - AI creates configs, not code
   - Deterministic and predictable
   - Easy to validate and introspect

4. **Incremental development**
   - Build visualization first, test thoroughly
   - Add output adapters later
   - Reduce complexity and risk

---

## New Core Product: Website Models

### What is a Website Model?

A complete, structured representation of a website in YAML format.

**Contains:**
- Pages (with sections)
- Sections (with components)
- Components (with metadata)
- Tags (at all levels: page, section, component)
- Sales funnel IDs (section-level and component-level)
- Links (internal, external, anchors)
- Schema.org mappings

**Example:**
```yaml
pages:
  home_en:
    sections:
      - type: feature_grid
        salesFunnelId: funnel-services  # Section-level
        tags: [conversion, services]
        features:
          - title: "Lightning Fast"
            icon: "rocket"
            tags: [speed, performance]
            salesFunnelId: (inherits)    # From section
            link: /services/development

          - title: "Rock-Solid Security"
            icon: "shield"
            tags: [security, enterprise]
            salesFunnelId: funnel-security  # Component-level override
            link: /services/security
```

---

## Visualization Requirements (CRITICAL)

**Core Principle:** **SEE EVERYTHING**

The dashboard must show:

### At Page Level:
- Page ID, title, language, slug
- Page-level tags
- List of all sections
- Language variants

### At Section Level:
- Section type (hero, feature_grid, etc.)
- Section-level tags
- Section-level salesFunnelId (if present)
- Schema.org mapping
- Number of components
- **List of all components** (expandable)

### At Component Level: (MOST CRITICAL)
- Individual components within sections
- Component title/name
- Component-level tags
- Component-level salesFunnelId
- Component-level links
- All component metadata

**Example:** In a feature_grid section with 6 features, show ALL 6 features individually with their respective tags, salesFunnelIds, and links.

---

## Implementation Priorities

### Phase 1: Config Creation (Current - 80% Complete)
- ✅ Schema catalog scanner (193+ types)
- ✅ MCP resources for schema discovery
- ✅ Pydantic validation models
- 🔄 Component metadata support (tags, salesFunnelId)
- 🔄 Enhanced AI prompts

### Phase 2: Visualization Dashboard (Next Priority - 0% Complete)
- [ ] Visual canvas component
- [ ] Hierarchical display (page → section → component)
- [ ] Metadata display (tags, salesFunnelId, links)
- [ ] Expand/collapse functionality
- [ ] Search and filtering

### Phase 3: AI Introspection (High Priority - 0% Complete)
- [ ] MCP tools for querying existing configs
- [ ] Component-level introspection
- [ ] Relationship mapping (links, funnels, tags)
- [ ] Tag-based search

### Phase 4: Output Adapters (Deferred - Future)
- [ ] Astro adapter
- [ ] Next.js adapter
- [ ] Generic HTML adapter

---

## What Stays, What Changes

### ✅ Stays the Same:
- YAML-based configuration
- Pydantic validation
- Schema.org structured data mapping
- Multilingual support
- Component-based architecture
- AI-native design
- MCP integration

### 🔄 Changes:
- **Primary focus:** Config creation (not HTML generation)
- **Main output:** Visualization dashboard (not static sites)
- **Core value:** Website models (not compiled websites)
- **Timeline:** Visualization first, output later

---

## Documents Created

### Architecture Decision:
- **ADR-009:** Strategic Pivot - Config Models First
  - Comprehensive ADR documenting the pivot
  - Rationale, alternatives, implementation plan
  - Located: `PROJECT-INTERNAL/ARCHITECTURE/`

### Requirements:
- **VISUALIZATION-REQUIREMENTS.md**
  - Detailed visualization specifications
  - Component-level display requirements
  - Metadata display rules
  - Located: `PROJECT-INTERNAL/DOCUMENTS/`

### Summary:
- **STRATEGIC-PIVOT-2026-01-29.md** (this document)
  - High-level summary of pivot
  - Implementation priorities
  - Quick reference guide

---

## Next Steps

### Immediate (This Week):
1. ✅ Document strategic pivot (ADR-009, requirements, summary)
2. [ ] Add component metadata to Pydantic models
3. [ ] Update AI prompts to include metadata
4. [ ] Test config generation with metadata

### Short-term (Next 2 Weeks):
1. [ ] Build visualization dashboard MVP
2. [ ] Implement hierarchical tree view
3. [ ] Add metadata display (tags, salesFunnelId)
4. [ ] Create MCP introspection tools

### Medium-term (Next Month):
1. [ ] Interactive editing in dashboard
2. [ ] Real-time validation feedback
3. [ ] Advanced search and filtering
4. [ ] Tag-based navigation

---

## Communication

**To AI Assistants:**
- Read ADR-009 before any new work
- Focus on config creation and metadata
- Prioritize visualization over output generation
- All new features must be visualizable

**To Human Developers:**
- Review ADR-009 for full rationale
- Visualization is now the primary interface
- Output adapters are future work
- Config models are the product

---

## Success Metrics

### MVP Success (2 weeks):
- [ ] AI can create configs with full metadata
- [ ] Dashboard displays all pages/sections/components
- [ ] All metadata visible (tags, salesFunnelId, links)
- [ ] Pydantic validation catches all errors

### Full Success (1 month):
- [ ] Interactive editing in dashboard
- [ ] Real-time validation
- [ ] Advanced filtering and search
- [ ] AI can introspect and modify configs

---

## Related Documents

- **ADR-009:** Strategic Pivot - Config Models First
- **VISUALIZATION-REQUIREMENTS.md:** Detailed visualization specs
- **AI-CONFIG-GUIDE:** How AI creates configs
- **SCHEMA-ORG-COVERAGE.md:** Available schema types

---

**Pivot Status:** ✅ APPROVED
**Documentation:** ✅ COMPLETE
**Implementation:** 🔄 IN PROGRESS
**Review Date:** 2026-02-15

---

**Summary:** ASTROFORGE is now focused on creating and visualizing website models (config files) through AI + MCP. HTML generation is deferred to future phase. Visualization dashboard is the new primary output.
