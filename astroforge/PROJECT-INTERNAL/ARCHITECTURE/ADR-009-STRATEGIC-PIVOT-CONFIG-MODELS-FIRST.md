# ADR-009: Strategic Pivot - Config Models as Primary Product

**Date:** 2026-01-29
**Status:** ✅ ACCEPTED
**Decision Makers:** Project Lead
**Impact:** CRITICAL - Redefines project scope and direction

---

## Context

ASTROFORGE originally began as a full static site generator (SSG) framework that:
- Generated complete Astro-based websites
- Produced HTML, CSS, and JavaScript output
- Included templating system (Jinja/Astro components)
- Handled multilingual sites and structured data

However, during development, it became clear that the **configuration layer** (website models) has independent value and should be the primary focus.

---

## Decision

**WE ARE PIVOTING TO FOCUS EXCLUSIVELY ON CONFIG FILE CREATION, MANAGEMENT, AND VISUALIZATION.**

### New Project Scope

ASTROFORGE is now a **Website Model Creation & Management System** that:

1. **Creates structured config files** (website models) via AI + MCP interface
2. **Visualizes config files** in a comprehensive dashboard
3. **Validates config files** against Pydantic models
4. **Manages config files** (pages, sections, components, metadata)

### What We Are NOT Building (Deferred to Future/Separate Projects)

- ❌ HTML generation (deferred)
- ❌ Template rendering (deferred)
- ❌ Framework output (Astro, Next.js, etc.) (deferred)
- ❌ Static site compilation (deferred)

**Rationale:** Config models have standalone value. Output generation can be handled by separate adapters/plugins later.

---

## New Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER (via AI)                            │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   MCP INTERFACE (Claude Code)                    │
│  • Schema catalog (193+ types)                                   │
│  • Config creation tools                                         │
│  • Validation tools                                              │
│  • Component introspection                                       │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│              CONFIG FILE CREATION ENGINE                         │
│  • AI generates YAML configs                                     │
│  • Pydantic validation                                           │
│  • Schema.org mapping                                            │
│  • Component metadata (tags, salesFunnelId)                      │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    WEBSITE MODELS (Configs)                      │
│  • site_config.yaml                                              │
│  • pages/*.yaml                                                  │
│  • collections/*/*.yaml                                          │
│  • Metadata: tags, salesFunnelId, links                         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  VISUALIZATION DASHBOARD                         │
│  • Visual canvas of config structure                             │
│  • Show pages, sections, components hierarchically              │
│  • Display metadata (tags, salesFunnelId, links)                │
│  • Interactive editing                                           │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼ (FUTURE)
┌─────────────────────────────────────────────────────────────────┐
│              OUTPUT ADAPTERS (Future Phase)                      │
│  • Astro adapter                                                 │
│  • Next.js adapter                                               │
│  • Hugo adapter                                                  │
│  • Generic HTML adapter                                          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Core Product: Website Models

### What is a Website Model?

A **website model** is a complete, structured representation of a website defined in YAML configuration files.

**Example Structure:**
```
config/my-website/
├── site_config.yaml          # Site identity, nav, languages
├── pages/
│   ├── home_en.yaml          # Homepage (English)
│   ├── home_de.yaml          # Homepage (German)
│   ├── about_en.yaml
│   └── services_en.yaml
└── collections/
    ├── blog/
    │   ├── _collection.yaml
    │   ├── post-1.yaml
    │   └── post-2.yaml
    └── team/
        ├── _collection.yaml
        └── member-1.yaml
```

### Website Model Contains:

1. **Pages** - Each page with sections
2. **Sections** - Each section with content and metadata
3. **Components** - Individual components within sections
4. **Metadata at All Levels:**
   - Tags (page-level, section-level, component-level)
   - Sales funnel IDs (section-level, component-level)
   - Links and relationships
   - Schema.org mappings
5. **Validation Rules** - Enforced via Pydantic
6. **Multilingual Variants** - Hreflang, translated content

---

## Visualization Requirements (CRITICAL)

The visualization dashboard must show **EVERYTHING** in the config:

### Page Level Visualization
- Page ID, slug, title
- Language variant
- Page-level tags
- All sections on the page

### Section Level Visualization
- Section type (hero, feature_grid, testimonial_slider, etc.)
- Section-level tags
- Section-level salesFunnelId (if present)
- All components within the section
- Schema.org mapping for this section

### Component Level Visualization
- **Individual components** within sections (CRITICAL)
- Example: In a `feature_grid` section, show each individual feature:
  ```yaml
  sections:
    - type: feature_grid
      features:
        - title: "Feature 1"
          icon: "rocket"
          tags: ["premium", "conversion"]
          salesFunnelId: "funnel-A"
        - title: "Feature 2"
          icon: "shield"
          tags: ["security"]
          salesFunnelId: "funnel-B"
  ```
  **Visualization must show:**
  - Feature 1 (icon: rocket, tags: premium/conversion, funnel: funnel-A)
  - Feature 2 (icon: shield, tags: security, funnel: funnel-B)

### Metadata Visualization
- **Tags:** Show at every level (page, section, component)
- **Sales Funnel IDs:** Show where applied (section vs component)
- **Links:** Show internal/external links and their targets
- **Schema.org Types:** Show which schemas each section provides

---

## AI Interaction Requirements

AI must be able to:

1. **Query existing models:**
   - "What pages exist in this config?"
   - "What sections are on the homepage?"
   - "What features are in the feature_grid section?"
   - "Which components have salesFunnelId set?"

2. **Create new models:**
   - "Create a new services page"
   - "Add a testimonial section to the about page"
   - "Create a blog post about X"

3. **Modify existing models:**
   - "Add a new feature to the feature_grid"
   - "Update tags on the pricing section"
   - "Set salesFunnelId on this component"

4. **Understand relationships:**
   - "Find all pages linking to the contact page"
   - "Show all sections with salesFunnelId = 'funnel-A'"
   - "List all components tagged with 'conversion'"

---

## Implementation Priorities

### Phase 1: Config Creation (Current - In Progress)
- ✅ Schema catalog scanner (193+ types discovered)
- ✅ MCP resources for schema discovery
- ✅ Pydantic validation models
- 🔄 Enhanced AI prompts for config generation
- 🔄 Component metadata support (tags, salesFunnelId)

### Phase 2: Visualization Dashboard (Next Priority)
- [ ] Visual canvas component
- [ ] Hierarchical display (page → section → component)
- [ ] Metadata display (tags, salesFunnelId, links)
- [ ] Interactive editing capabilities
- [ ] Real-time validation feedback

### Phase 3: AI Introspection (High Priority)
- [ ] MCP tools for querying existing configs
- [ ] Component-level introspection
- [ ] Relationship mapping (links, funnels)
- [ ] Tag-based search and filtering

### Phase 4: Output Adapters (Deferred)
- [ ] Astro adapter
- [ ] Next.js adapter
- [ ] Generic HTML adapter
- [ ] Framework-agnostic output system

---

## Benefits of This Approach

### 1. Clear Separation of Concerns
- **Models:** Pure data structure (YAML + Pydantic)
- **Visualization:** Dashboard for human understanding
- **Output:** Pluggable adapters (future work)

### 2. Framework-Agnostic
- Config models work with ANY output framework
- Not locked into Astro, Next.js, or any specific tech
- Adapters can be built independently

### 3. AI-First Design
- AI creates/modifies configs, not code
- Deterministic output (same YAML = same model)
- Validation prevents errors
- Easy to understand and introspect

### 4. Standalone Value
- Config models are useful even without HTML generation
- Can be used for:
  - Website planning and prototyping
  - SEO audits (check Schema.org coverage)
  - Content management
  - Sales funnel mapping
  - Multilingual content coordination

### 5. Incremental Development
- Build visualization first, output later
- Test and validate model structure without framework complexity
- Iterate on config schema independently

---

## Breaking Changes from Previous Vision

### What Changes:
1. **Primary Product:** Config models (not static sites)
2. **Focus:** Visualization + AI interaction (not HTML generation)
3. **Scope:** Model creation and management only
4. **Timeline:** Output generation moved to future phase

### What Stays the Same:
1. ✅ YAML-based configuration
2. ✅ Pydantic validation
3. ✅ Schema.org structured data mapping
4. ✅ Multilingual support
5. ✅ Component-based architecture
6. ✅ AI-native design
7. ✅ Strict validation rules

---

## Migration Path

### Current Codebase:
- **Keep:** All Pydantic models (`src_py/config_models/`)
- **Keep:** Schema catalog scanner (`editor/backend/schema_catalog_scanner.py`)
- **Keep:** MCP server (`src_py/mcp_server/`)
- **Keep:** YAML config examples (`config/`)
- **Archive:** Template rendering code (moved to `old_core/`)
- **Archive:** HTML generation logic (moved to `old_core/`)

### Documentation Updates:
- ✅ This ADR (ADR-008)
- [ ] Update VISION.md to reflect new scope
- [ ] Update PROJECT-DEVELOPMENT-ELABORATION.md
- [ ] Create VISUALIZATION-REQUIREMENTS.md
- [ ] Update AI-CONFIG-GUIDE with component metadata

---

## Success Criteria

### Minimum Viable Product (MVP):
1. ✅ AI can create valid YAML configs via MCP
2. ✅ Pydantic validation catches all errors
3. ✅ Schema catalog supports 193+ business types
4. [ ] Visualization dashboard displays configs hierarchically
5. [ ] All metadata visible (tags, salesFunnelId, links)
6. [ ] AI can introspect and modify existing configs

### Success Metrics:
- **Time to create config:** < 5 minutes (via AI)
- **Validation accuracy:** 100% (Pydantic enforces)
- **Visualization completeness:** All metadata visible
- **AI success rate:** > 95% valid configs on first attempt

---

## Risks and Mitigations

### Risk 1: Visualization Complexity
- **Risk:** Showing all component-level metadata may overwhelm UI
- **Mitigation:** Hierarchical collapse/expand, filtering, search

### Risk 2: AI Introspection Performance
- **Risk:** Querying large configs may be slow
- **Mitigation:** Caching, indexed queries, progressive loading

### Risk 3: Scope Creep
- **Risk:** Temptation to add HTML generation prematurely
- **Mitigation:** Strict adherence to ADR-008 scope

---

## Alternatives Considered

### Alternative 1: Keep Building Full SSG
- **Rejected:** Too much complexity, distracts from core value
- **Reason:** Config models have standalone value

### Alternative 2: Build Visualization Later
- **Rejected:** Visualization is critical for understanding models
- **Reason:** Without visualization, configs are just YAML files

### Alternative 3: Focus Only on AI Generation (No Visualization)
- **Rejected:** Humans need to see what AI creates
- **Reason:** Visualization is the interface for validation and editing

---

## Next Steps

### Immediate (This Sprint):
1. ✅ Create this ADR (ADR-008)
2. [ ] Update VISION.md with new scope
3. [ ] Update PROJECT-DEVELOPMENT-ELABORATION.md
4. [ ] Create VISUALIZATION-REQUIREMENTS.md
5. [ ] Add component metadata to Pydantic models (tags, salesFunnelId)

### Short-term (Next 2 Weeks):
1. [ ] Build visualization dashboard MVP
2. [ ] Implement hierarchical display
3. [ ] Add metadata display (tags, salesFunnelId)
4. [ ] Create MCP introspection tools

### Medium-term (Next Month):
1. [ ] Interactive config editing in dashboard
2. [ ] Real-time validation feedback
3. [ ] AI-powered config generation via dashboard
4. [ ] Tag-based search and filtering

---

## Conclusion

**ASTROFORGE is now a Website Model Creation & Management System.**

We focus on:
- ✅ AI-powered config file creation via MCP
- ✅ Comprehensive visualization of config structure
- ✅ Component-level metadata (tags, salesFunnelId, links)
- ✅ Validation and introspection

We defer:
- ❌ HTML generation (future phase)
- ❌ Framework adapters (future phase)
- ❌ Static site compilation (future phase)

This pivot allows us to:
1. Focus on the highest-value component (config models)
2. Build visualization first (human + AI understanding)
3. Keep options open for output frameworks later
4. Deliver standalone value immediately

---

**Status:** ✅ ACCEPTED
**Effective Date:** 2026-01-29
**Supersedes:** Original full-SSG vision
**Related ADRs:**
- ADR-004: Universal Collection Handling
- ADR-007: MCP Config Creator

---

**Approved By:** Project Lead
**Implementation Owner:** AI Development Team
**Review Date:** 2026-02-15 (2 weeks)
