# Task Backlog

Prioritized list of tasks ready for implementation.

> Priority: P0 (critical) -> P1 (high) -> P2 (medium) -> P3 (low)

---

## P0 - Critical

### TASK-010: Implement @graph structured data architecture

**Status**: Complete

**Description**: Refactor structured data generation to use `@graph` array pattern for page-level structured data aggregation.

**Acceptance Criteria**:
- [x] Each page has single JSON-LD with @graph array
- [x] Page-level WebPage entity included
- [x] All section structured data merged into @graph
- [x] Cross-references use consistent @id URIs

---

### TASK-050: Universal Component Library (Phase 1 - P0 Components)

**Status**: In Progress

**Description**: Create a comprehensive, universal component library that serves ALL website types. See `COMPONENT-CATALOG.md` for full component list.

**P0 Components Status**:

#### Navigation & Structure
- [x] `breadcrumbs` - BreadcrumbList schema
- [x] `header` - Site header with nav
- [x] `footer` - Site footer with columns

#### Hero & Content
- [x] `hero` - Full-width hero section
- [x] `rich_text_content` - Markdown content
- [x] `feature_grid` - Feature cards

#### Social Proof & People
- [x] `testimonial_slider` - Testimonials
- [x] `team_showcase` - Team members
- [x] `faq` - FAQPage schema

#### Products & Services
- [x] `pricing_table` - Pricing tiers
- [x] `service_grid` - Services display

#### Blog
- [x] `blog_listing` - Blog post grid

#### Scheduling
- [x] `class_schedule` - Weekly schedule

#### Contact & Conversion
- [x] `contact_form` - Contact form
- [x] `contact_details` - Contact info
- [x] `map_embed` - Location map
- [x] `call_to_action_banner` - CTA

#### Restaurant
- [x] `menu_display` - Menu with MenuItem

#### Portfolio
- [x] `portfolio_grid` - Portfolio showcase

**Remaining Work**:
- [ ] Add more CSS variants to existing components
- [ ] Complete structured data for all components
- [ ] Create comprehensive showcase site

---

### TASK-063: Comprehensive Validation System

**Status**: Complete ✅

**Description**: Implement comprehensive validation system to catch all config errors before generation.

**Acceptance Criteria**:
- [x] Slug uniqueness validation (per language)
- [x] URL collision detection
- [x] Tag reference validation
- [x] Author reference validation
- [x] Category ID validation
- [x] Tag count parity across languages
- [x] Required fields validation
- [x] Internal links validation in config
- [x] Language prefix URL validation
- [x] Collection folder vs type validation
- [x] SEO fields validation (length checks)
- [x] Image alt text validation
- [x] Demo project flag support

**Files**:
- `scripts/validators/comprehensive_validator.py` (new)
- `scripts/validators/output_validator.py` (updated)
- `scripts/validators/main.py` (updated)
- `src_py/generator/config_loader.py` (dead code fix)

---

## P1 - High

### TASK-060: Documentation Consolidation

**Status**: In Progress

**Description**: Consolidate all knowledge from `.claude/` internal docs into public `docs/` folder.

**Acceptance Criteria**:
- [x] Create `docs/developer-guide/` with coding conventions
- [x] Create `docs/adr/` with architecture decisions
- [x] Create `docs/project-management/` with roadmap
- [ ] Rename `docs/ai-guide/` to `docs/ai-config-creation-guide/`
- [ ] Create `docs/WHITEPAPER.md`
- [ ] Update `README.md` as comprehensive entry point
- [ ] Streamline `.claude/CLAUDE.md` for operational rules only

---

### TASK-061: P1 Component Library

**Description**: Implement all P1 priority components.

**Components**:
- [ ] `intro_section` - Additional variants
- [ ] `stats_counter` - Additional variants
- [ ] `timeline` - Additional variants
- [ ] `accordion` - Additional variants
- [ ] `tabs` - Additional variants
- [ ] `logo_cloud` - Additional variants
- [ ] `image_gallery` - Lightbox enhancement
- [ ] `video_embed` - Playlist support
- [ ] `newsletter_signup` - Popup variant
- [ ] `hours_display` - Additional variants
- [ ] `social_links` - Additional platforms

**Estimate**: Large

---

### TASK-062: Blog System Enhancement

**Description**: Complete blog functionality with all collection features.

**Acceptance Criteria**:
- [x] Category pages with translated slugs
- [x] Tag archives with translated prefixes
- [x] Author pages with Person schema
- [x] Breadcrumbs on all collection pages
- [ ] Related posts algorithm
- [ ] Post series/collections
- [ ] Reading progress indicator
- [ ] Table of contents generation

**Estimate**: Large

---

## P2 - Medium

### TASK-070: Performance Optimization

**Description**: Optimize build time and output performance.

**Acceptance Criteria**:
- [ ] Parallel page generation
- [ ] Build caching for unchanged pages
- [ ] Image optimization pipeline
- [ ] CSS/JS minification improvements
- [ ] Build time under 30s for 100 pages

**Estimate**: Large

---

### TASK-071: Visual Component Preview

**Description**: Create a component preview gallery for documentation.

**Acceptance Criteria**:
- [ ] Preview page for each component
- [ ] All variants displayed with sample data
- [ ] Interactive variant switching
- [ ] Code snippets for each example

**Estimate**: Medium

---

### TASK-072: PSEO Foundation

**Description**: Lay groundwork for Programmatic SEO.

**Acceptance Criteria**:
- [ ] Data source connector interface
- [ ] CSV importer
- [ ] JSON importer
- [ ] Template variable system
- [ ] Bulk page generation

**Estimate**: X-Large

---

## P3 - Low

### TASK-080: CMS Integration - Ghost

**Description**: Create Ghost CMS connector for content sync.

**Estimate**: Large

---

### TASK-081: CMS Integration - Strapi

**Description**: Create Strapi headless CMS connector.

**Estimate**: Large

---

### TASK-082: AI Content Assistant

**Description**: Add AI-powered content suggestions and validation.

**Estimate**: X-Large

---

## Completed Tasks

| Task | Completed | Notes |
|------|-----------|-------|
| TASK-001: Claude workflow setup | 2026-01-13 | Infrastructure established |
| TASK-010: @graph structured data | 2026-01-14 | All pages use @graph |
| TASK-020: pricing-table | 2026-01-13 | 2 variants implemented |
| TASK-021: blog-listing | 2026-01-13 | 2 variants implemented |
| TASK-022: list->detail inheritance | 2026-01-14 | BlogPosting isPartOf Blog |
| TASK-023: menu-display | 2026-01-13 | Menu + MenuItem schema |
| TASK-024: class-schedule | 2026-01-13 | Event schema |
| TASK-025: portfolio-grid | 2026-01-13 | CreativeWork schema |
| TASK-011: Structured data all sections | 2026-01-14 | All sections have JSON-LD |
| Component Showcase Demo | 2026-01-14 | config/component-showcase/ |
| AI Validation Tools | 2026-01-14 | ai_preflight_check.py |
| CSS Variant Audit | 2026-01-14 | COMPONENT-VARIANTS.md |
| ADR-004: Universal Collections | 2026-01-15 | Config validation for collections |
| **TASK-063: Comprehensive Validator** | 2026-01-16 | 12 new validation checks |
| **Demo Project Support** | 2026-01-16 | is_demo_project flag |
| **Dead Code Cleanup** | 2026-01-16 | config_loader.py fix |

---

## Task Template

```markdown
### TASK-XXX: Title
**Description**: What needs to be done

**Acceptance Criteria**:
- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

**Depends on**: TASK-XXX (if applicable)

**Files**:
- file1.py
- file2.astro

**Estimate**: Small / Medium / Large / X-Large
```

---

*Last updated: 2026-01-16*
