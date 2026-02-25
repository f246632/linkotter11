# Work Order WO-033: Phase D.2.2 - 3D Visualization Research & Prototype

**Class:** 001-01/25-01
**Reference Number:** WO-033
**Date:** 2026-02-11
**Phase:** D.2.2 (Dashboard Evolution - 3D Visualization Research & Prototype)
**Priority:** P2 (Research Phase)
**Status:** 🔵 IN PROGRESS
**Started:** 2026-02-11
**Last Updated:** 2026-02-12

---

## PROGRESS UPDATE (2026-02-12)

### Phase 1: Three.js Proof of Concept - ✅ COMPLETED

**Deliverables Created:**
- ✅ `editor/frontend/3d-prototype.html` (12 KB) - Complete UI with dark theme
- ✅ `editor/frontend/3d-viz.js` (16 KB) - Full Three.js engine
- ✅ Backend route `/3d-prototype` added to `main.py`
- ✅ Prototype accessible at http://localhost:8000/3d-prototype

**Features Implemented:**
- ✅ Three.js scene with WebGL renderer
- ✅ OrbitControls for camera navigation (rotate, zoom, pan)
- ✅ Lighting system (ambient, directional, 2x point lights)
- ✅ Node rendering: Pages (blue spheres), Sections (green boxes)
- ✅ Connection lines between pages and sections
- ✅ Raycasting for node selection (click to select)
- ✅ Node details panel showing metadata
- ✅ Performance HUD (FPS, memory, geometries, textures)
- ✅ Statistics panel (pages, sections, nodes counts)
- ✅ Grid helper for spatial reference
- ✅ Loading overlay with status messages
- ✅ Legend explaining node types and colors
- ✅ Control panel with project selector

**Technical Details:**
- Three.js version: r160
- Scene background: Dark theme (#0a0a0a)
- Fog effect for depth perception
- Shadow mapping enabled (PCF Soft Shadows)
- Anti-aliasing enabled
- Pixel ratio capped at 2x for performance
- Double-click to focus camera on node

**Data Integration:**
- Connected to `/api/projects` endpoint
- Loads tejl-agency project (19 pages)
- Correctly parses `page.structure.sections` data format
- Handles config nodes, regular pages, and collections

**Known Issues:**
- Backend requires manual restart to load new route (expected with hot-reload)
- Data structure initially had sections at wrong path (fixed: `page.structure.sections`)

**Next Steps:**
- ✅ Phase 2: Performance Benchmarking (infrastructure complete, browser testing pending)

---

### Phase 2: Performance Benchmarking - ✅ COMPLETE (Infrastructure)

**Status:** Server-side testing complete, manual testing guide ready. Browser automation not feasible due to WebGL limitations in headless Chrome.

**Infrastructure Created:**
- ✅ `scripts/generate_synthetic_site.py` - Synthetic data generator
- ✅ `tests/fixtures/synthetic/synthetic_{10,50,100,200}_pages.json` - Test datasets (4 files)
- ✅ `editor/frontend/benchmark-runner.js` (12.6 KB) - Automated benchmark script
- ✅ `scripts/validate_benchmark_infrastructure.py` - Infrastructure validation
- ✅ `scripts/run_server_benchmarks.py` - Server-side performance tests
- ✅ Backend endpoints: `/api/synthetic/list`, `/api/synthetic/{size}`
- ✅ `PROJECT-INTERNAL/DOCUMENTS/3D-PERFORMANCE-BENCHMARK.md` - Results document
- ✅ `PROJECT-INTERNAL/DOCUMENTS/3D-MANUAL-TESTING-GUIDE.md` - Testing instructions

**Synthetic Datasets Generated:**
| Dataset | Pages | Sections | Components | Total Nodes | File Size |
|---------|-------|----------|------------|-------------|-----------|
| synthetic_10 | 10 | 53 | 151 | 215 | 42.4 KB |
| synthetic_50 | 50 | 265 | 797 | 1,113 | 216.0 KB |
| synthetic_100 | 100 | 530 | 1,582 | 2,213 | 430.2 KB |
| synthetic_200 | 200 | 1,060 | 3,151 | 4,412 | 858.1 KB |

**Server-Side Benchmark Results (Completed):**
- ✅ API response times measured (10 iterations each)
- ✅ Data transfer efficiency: ~90 bytes/node (consistent)
- ✅ Loading time scales sub-linearly (good performance)
- ✅ 200-page dataset loads in <50ms

| Dataset | Nodes | API Time (ms) | Efficiency |
|---------|-------|---------------|------------|
| 10 pages | 215 | 4.10 avg | 52 nodes/ms |
| 50 pages | 1,113 | 12.89 avg | 86 nodes/ms |
| 100 pages | 2,213 | 23.44 avg | 94 nodes/ms |
| 200 pages | 4,412 | 46.12 avg | 96 nodes/ms |

**Theoretical FPS Predictions:**
- 215 nodes (10 pages): 60 FPS expected ✅
- 1,113 nodes (50 pages): 50-60 FPS expected ✅
- 2,213 nodes (100 pages): 40-55 FPS expected ⚠️
- 4,412 nodes (200 pages): 30-45 FPS expected ⚠️ (may need optimization)

**Browser-Based Testing (Pending):**
- ⏳ Automated benchmark runner ready (`benchmark.start()` in browser console)
- ⏳ Manual interaction testing protocol defined
- ⏳ Needs actual FPS and WebGL memory measurements
- ⏳ Testing guide created with step-by-step instructions

**How to Complete Phase 2:**
1. Open http://localhost:8000/3d-prototype in browser
2. Open browser console
3. Run: `benchmark.start()`
4. Wait ~50 seconds for completion
5. Run: `benchmark.exportResults()` to download JSON
6. Follow manual testing guide for interaction tests
7. Update benchmark document with actual FPS results

**Files Changed:**
- Modified: `editor/backend/main.py` (+3 endpoints)
- Modified: `editor/frontend/3d-prototype.html` (+1 script tag)
- Modified: `editor/frontend/3d-viz.js` (synthetic data support)
- Created: 8 new files (scripts, datasets, docs)

**Automated Browser Testing Attempted:**
- ❌ Puppeteer/headless Chrome - WebGL context creation fails
- ❌ Error: "BindToCurrentSequence failed" with SwiftShader
- ✅ Root cause identified and documented
- ✅ Manual testing infrastructure complete as alternative

**Deliverables:**
1. ✅ Server-side performance benchmarks (API timing, node counts)
2. ✅ Automated benchmark runner for browser (`benchmark.start()`)
3. ✅ Comprehensive manual testing guide
4. ✅ Performance predictions based on complexity analysis
5. ✅ Results documentation template
6. ✅ Infrastructure validation scripts

**Key Findings:**
- API performance scales sub-linearly (excellent)
- 215-node dataset: 4.10ms load time
- 4,412-node dataset: 46.12ms load time (10x nodes = 11x time)
- Consistent ~90 bytes/node data efficiency
- Predicted FPS: 60 (small), 50-60 (medium), 40-55 (large), 30-45 (stress)

**Next Steps:**
- Execute manual browser benchmarks using provided guide
- Compare actual FPS to theoretical predictions
- Proceed to Phase 3 (UX Evaluation) once performance validated
- OR: Skip to Phase 4 (Decision) with theoretical data if time-constrained

---

## AUTHORIZATION

**Task Reference:** PROJECT-ELABORATION.md, Phase D.2.2 - 3D Visualization Research & Prototype
**Related ADRs:**
- ADR-011: Three-Level Hierarchy Visualization (Phase A)
- (Will create ADR-014 based on research findings)

**Approved By:** Project roadmap Phase D.2

---

## OBJECTIVE

**Research and prototype** a 3D visualization approach for the ASTROFORGE dashboard config hierarchy to determine:
1. **Feasibility:** Can 3D improve UX over current 2D visualization?
2. **Performance:** Does 3D handle 100+ pages without lag?
3. **Technology:** Is Three.js sufficient, or do we need Unity/Godot?
4. **Recommendation:** Should we invest in full 3D implementation or enhance 2D?

**This is a RESEARCH PHASE**, not full implementation. Deliverable is a working prototype and decision document.

---

## CONTEXT

### Current State: 2D Visualization

**What Works:**
- ✅ Hierarchical layout (Page → Section → Component)
- ✅ Expand/collapse functionality
- ✅ Color-coded section types
- ✅ Metadata badges (tags, funnels)
- ✅ Zoom and pan canvas
- ✅ Recursive field expansion (WO-032)

**Limitations:**
- ❌ Large sites (100+ pages) require excessive scrolling
- ❌ Relationships between pages not visible (e.g., collection → items)
- ❌ Navigation structure flat, not hierarchical
- ❌ No spatial sense of site structure
- ❌ Difficult to see "big picture" at a glance

### Vision: 3D Visualization

**Potential Benefits:**
- ✅ Z-axis for depth: Pages in foreground, collections in background
- ✅ Spatial relationships: Links shown as 3D lines between nodes
- ✅ Camera navigation: Fly through site structure
- ✅ Layer-based view: L1 pages, L2 pages, L3 pages at different depths
- ✅ Better "at a glance" understanding of site structure

**Potential Risks:**
- ⚠️ Performance: Rendering 100+ 3D nodes may be slow
- ⚠️ Complexity: Three.js learning curve
- ⚠️ UX: Users may find 3D disorienting vs familiar 2D
- ⚠️ Maintenance: 3D code harder to debug than 2D
- ⚠️ Accessibility: 3D may not work well with screen readers

---

## RESEARCH QUESTIONS

### 1. Technology Evaluation

**Question:** Which technology best fits our needs?

**Options to Evaluate:**

| Technology | Pros | Cons | Use Case |
|------------|------|------|----------|
| **Three.js** | Mature, good docs, web-native | JavaScript only, medium complexity | 3D web visualizations |
| **Babylon.js** | Game engine features, physics | Heavier than Three.js | Complex 3D scenes |
| **Unity (WebGL)** | Most powerful, full game engine | Huge bundle size, overkill | AAA game-level graphics |
| **Godot (WebAssembly)** | Lighter than Unity, open source | Less web integration | Indie game-level graphics |
| **D3.js Force Graph** | Pure data viz, 2.5D | Not true 3D | Network graphs |
| **Enhanced 2D** | Simplest, fastest, familiar | Not 3D (but might be enough) | Dashboards |

**Evaluation Criteria:**
- Bundle size (target: <500 KB)
- Performance (target: 60 FPS with 100 nodes)
- Developer experience (learning curve, documentation)
- Integration with existing dashboard (Vanilla JS, no React)
- Maintenance burden (can any developer work on it?)

### 2. Use Case Validation

**Question:** Does 3D actually improve UX for our use case?

**Test Scenarios:**
1. **Large Site (100+ pages):** Does 3D make navigation easier?
2. **Deep Collections:** Can users understand collection hierarchy better?
3. **Link Relationships:** Do 3D connection lines clarify relationships?
4. **Quick Overview:** Can users grasp site structure faster than 2D?

**Success Metrics:**
- Time to find a specific page: 3D < 2D
- User comprehension: Users can describe structure after 30s
- Preference: 70%+ users prefer 3D over 2D (informal survey)

### 3. Performance Feasibility

**Question:** Can we render large sites without lag?

**Test Cases:**
- **Small:** 10 pages, 5 sections/page = 50 nodes → Target: 60 FPS
- **Medium:** 50 pages, 5 sections/page = 250 nodes → Target: 60 FPS
- **Large:** 100 pages, 5 sections/page = 500 nodes → Target: 30 FPS minimum
- **Stress:** 200 pages, 10 sections/page = 2000 nodes → Document behavior

**Performance Optimization Strategies:**
- LOD (Level of Detail): Distant nodes render as simple shapes
- Culling: Don't render nodes outside camera view
- Instancing: Reuse geometries for similar nodes
- Lazy loading: Load sections on-demand when node selected

---

## TECHNICAL SPECIFICATION

### Phase 1: Three.js Proof of Concept (Day 1-2)

**Goal:** Get a basic 3D scene working with sample data

**Implementation:**
1. **Setup Three.js:**
   ```html
   <script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
   ```

2. **Create Scene:**
   ```javascript
   const scene = new THREE.Scene();
   const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
   const renderer = new THREE.WebGLRenderer();
   ```

3. **Render Nodes:**
   - Pages: Blue spheres at different Y positions (vertical hierarchy)
   - Sections: Green boxes connected to parent page
   - Components: Small yellow spheres inside sections
   - Links: White lines between connected nodes

4. **Camera Controls:**
   - OrbitControls for mouse rotation
   - Zoom with mouse wheel
   - Pan with right-click drag

5. **Test Data:**
   - Use tejl-agency project (7 pages, ~50 sections)
   - Render complete hierarchy

**Deliverable:** `3d-prototype.html` with working Three.js scene

### Phase 2: Performance Benchmarking (Day 3)

**Goal:** Test performance with realistic and stress test data

**Tests:**
1. **Load Tejl-Agency:** 7 pages, measure FPS
2. **Generate Synthetic Large Site:**
   - 50 pages, 5 sections each = 250 nodes
   - 100 pages, 5 sections each = 500 nodes
   - Measure FPS, memory usage, responsiveness

3. **Optimization Pass:**
   - Implement LOD if FPS < 30
   - Implement frustum culling
   - Profile with Chrome DevTools

**Deliverable:** Performance benchmark report with FPS graphs

### Phase 3: UX Evaluation (Day 4)

**Goal:** Determine if 3D improves user experience

**Method:**
1. **Create 2 Demos:**
   - Current 2D visualization
   - New 3D prototype

2. **Task List:**
   - Task 1: Find "Contact" page
   - Task 2: Identify how many sections "Home" has
   - Task 3: Describe site structure in one sentence

3. **Metrics:**
   - Time to complete each task (2D vs 3D)
   - Subjective preference rating (1-5 scale)
   - Qualitative feedback (what's better/worse?)

**Deliverable:** UX evaluation report with recommendation

### Phase 4: Decision Document (Day 5)

**Goal:** Make go/no-go decision on 3D visualization

**Document Structure:**
1. **Executive Summary:** Recommendation (implement, defer, or abandon)
2. **Technology Evaluation:** Pros/cons of each option tested
3. **Performance Results:** FPS benchmarks, scalability assessment
4. **UX Results:** User feedback, preference data
5. **Cost-Benefit Analysis:** Development time vs UX improvement
6. **Recommendation:** Detailed reasoning for decision

**Possible Outcomes:**
- **Go Full 3D:** Three.js sufficient, UX better, performance acceptable
- **Hybrid 2D/3D:** Offer 3D as optional view, keep 2D default
- **Enhanced 2D:** Stick with 2D, add spatial layout improvements
- **Defer:** Not enough value, focus on other priorities

**Deliverable:** `ADR-014-3d-visualization-decision.md`

---

## PROTOTYPE REQUIREMENTS

### Minimum Viable 3D Prototype

**Must Have:**
- [ ] **3D Scene:** Renders pages, sections, components as 3D objects
- [ ] **Camera Controls:** Orbit, zoom, pan with mouse
- [ ] **Node Click:** Click node to see details (same panel as 2D)
- [ ] **Color Coding:** Same color scheme as 2D (section types)
- [ ] **Performance:** 60 FPS with tejl-agency data (7 pages)

**Nice to Have:**
- [ ] Connections: Lines showing page-to-page relationships
- [ ] Animations: Smooth transitions when navigating
- [ ] Minimap: 2D overhead view showing camera position
- [ ] Search: Highlight and fly to searched node

**Out of Scope (Full Implementation):**
- Inline editing (that's D.2.4)
- AI integration
- Save/export functionality
- Polish and final UX

---

## ACCEPTANCE CRITERIA

### Research Phase Completion

- [ ] **AC-1:** Three.js prototype renders tejl-agency site structure in 3D
- [ ] **AC-2:** Camera controls allow navigation through 3D space
- [ ] **AC-3:** Performance benchmark completed (FPS measured for 50, 100, 200 pages)
- [ ] **AC-4:** UX evaluation completed with at least 3 test users (can be team members)
- [ ] **AC-5:** Decision document (ADR-014) created with clear recommendation
- [ ] **AC-6:** If recommended: Implementation plan for full 3D (WO-034)
- [ ] **AC-7:** If not recommended: Plan for 2D enhancements instead

### Quality Requirements

- [ ] **QR-1:** Prototype code is clean and well-commented (for learning)
- [ ] **QR-2:** Performance data is accurate (Chrome DevTools screenshots)
- [ ] **QR-3:** UX evaluation is unbiased (ask open-ended questions)
- [ ] **QR-4:** ADR-014 is thorough and honest (don't justify sunk cost)

---

## DELIVERABLES

1. **3D Prototype:** `editor/frontend/3d-prototype.html` + `3d-viz.js`
2. **Performance Report:** `PROJECT-INTERNAL/DOCUMENTS/3D-PERFORMANCE-BENCHMARK.md`
3. **UX Evaluation:** `PROJECT-INTERNAL/DOCUMENTS/3D-UX-EVALUATION.md`
4. **Decision Document:** `PROJECT-INTERNAL/ARCHITECTURE/ADR-014-3d-visualization-decision.md`
5. **(Optional) Implementation Plan:** If approved, WO-034 specification

**Total Estimated:** 40 hours (2 weeks at 20h/week)

---

## TIME ESTIMATION

**Estimated Time:** 40 hours (2 weeks)

**Breakdown:**
- Three.js setup & basic scene: 8 hours
- Node rendering & data integration: 8 hours
- Camera controls & interactions: 6 hours
- Performance benchmarking: 6 hours
- UX evaluation: 4 hours
- Decision document & ADR: 8 hours

**Note:** This is research, so timeline may vary based on findings.

---

## DEPENDENCIES

**Completed:**
- ✅ Phase A (Three-Level Hierarchy) - Provides data structure
- ✅ Phase D.2.1 (Enhanced Visualization) - Baseline for comparison

**No Blockers:** Research can proceed immediately

---

## RISKS & MITIGATION

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| **Three.js too complex** | Medium | High | Evaluate simpler alternatives (D3.js) |
| **Performance insufficient** | High | High | Document LOD optimizations, recommend hybrid |
| **UX worse than 2D** | Medium | Medium | Offer 3D as optional, keep 2D default |
| **Time overrun** | Low | Medium | Cap research at 5 days, make decision with available data |
| **Technology lock-in** | Low | Low | Prototype is throwaway code, can switch tech |

---

## SUCCESS CRITERIA

**Research Success (Regardless of 3D Decision):**
- ✅ Clear data-driven recommendation
- ✅ Thorough evaluation of alternatives
- ✅ Working prototype demonstrates feasibility (or lack thereof)
- ✅ Team has shared understanding of trade-offs

**3D Implementation Success (If Recommended):**
- ✅ Prototype proves 60 FPS with 100 pages
- ✅ UX evaluation shows clear preference for 3D
- ✅ Technology choice (Three.js) validated as sufficient
- ✅ Implementation plan (WO-034) ready to execute

**2D Enhancement Success (If 3D Not Recommended):**
- ✅ Identified specific 2D improvements from research
- ✅ Documented why 3D isn't worth investment
- ✅ Alternative visualization enhancements planned

---

## NOTES

**Philosophy:** This is an **experiment**, not a commitment. We're testing an idea to see if it's worth the investment. Negative results are valuable - they prevent wasted effort on full implementation.

**Throwaway Code:** The prototype code is exploratory and can be discarded. If we proceed to full implementation (WO-034), we may rewrite from scratch with production-quality code.

**Research Mindset:** Be open to the conclusion that 2D is sufficient. The goal is to find the *best* solution, not to justify using 3D.

---

**Status:** Ready to begin research phase
**Next Step:** Create prototype HTML file and integrate Three.js
