# 3D Visualization Performance Benchmark
## WO-033 Phase 2 - Performance Testing

**Date:** 2026-02-11
**Author:** AI Development Assistant
**Purpose:** Evaluate Three.js 3D visualization performance with varying dataset sizes

---

## Methodology

### Test Environment
- **Browser:** Chrome/Safari (WebGL 2.0)
- **Three.js Version:** r160
- **Hardware:** Development machine
- **Viewport:** 1920x1080 (typical desktop)

### Metrics Collected
1. **FPS (Frames Per Second)** - Target: 60 FPS for smooth interaction
2. **Memory Usage** - WebGL memory consumption
3. **Initial Render Time** - Time to first frame
4. **Geometry Count** - Number of Three.js geometries
5. **Node Count** - Total nodes in scene graph

### Test Datasets

| Dataset | Pages | Sections | Components | Total Nodes | File Size |
|---------|-------|----------|------------|-------------|-----------|
| Synthetic 10 | 10 | 53 | 151 | **215** | 42.4 KB |
| Synthetic 50 | 50 | 265 | 797 | **1,113** | 216.0 KB |
| Synthetic 100 | 100 | 530 | 1,582 | **2,213** | 430.2 KB |
| Synthetic 200 | 200 | 1,060 | 3,151 | **4,412** | 858.1 KB |
| Tejl-Agency | 7 | ~30 | ~15 | ~52 | Real project |

**Note:** Node counts include 1 config node + pages + sections + components

---

## Test Results

### Test 1: Synthetic 10 Pages (Baseline)
**Dataset:** 10 pages, 215 total nodes (53 sections, 151 components)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | - | ⏳ Pending |
| Memory | - | ⏳ Pending |
| Render Time | - | ⏳ Pending |
| Geometries | - | ⏳ Pending |
| Responsiveness | - | ⏳ Pending |

**Observations:**
- _To be filled during testing_

---

### Test 2: Synthetic 50 Pages
**Dataset:** 50 pages, 1,113 total nodes (265 sections, 797 components)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | - | ⏳ Pending |
| Memory | - | ⏳ Pending |
| Render Time | - | ⏳ Pending |
| Geometries | - | ⏳ Pending |
| Responsiveness | - | ⏳ Pending |

**Observations:**
- _To be filled during testing_

---

### Test 3: Synthetic 100 Pages
**Dataset:** 100 pages, 2,213 total nodes (530 sections, 1,582 components)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | - | ⏳ Pending |
| Memory | - | ⏳ Pending |
| Render Time | - | ⏳ Pending |
| Geometries | - | ⏳ Pending |
| Responsiveness | - | ⏳ Pending |

**Observations:**
- _To be filled during testing_

---

### Test 4: Synthetic 200 Pages (Stress Test)
**Dataset:** 200 pages, 4,412 total nodes (1,060 sections, 3,151 components)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | - | ⏳ Pending |
| Memory | - | ⏳ Pending |
| Render Time | - | ⏳ Pending |
| Geometries | - | ⏳ Pending |
| Responsiveness | - | ⏳ Pending |

**Observations:**
- _To be filled during testing_

---

### Test 5: Tejl-Agency (Real Project)
**Dataset:** 7 pages, ~52 total nodes (real production data)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | - | ⏳ Pending |
| Memory | - | ⏳ Pending |
| Render Time | - | ⏳ Pending |
| Geometries | - | ⏳ Pending |
| Responsiveness | - | ⏳ Pending |

**Observations:**
- _To be filled during testing_

---

## Performance Thresholds

### Acceptance Criteria
- **FPS:** ≥30 FPS for acceptable performance, ≥60 FPS for excellent
- **Memory:** <500 MB for datasets up to 100 pages
- **Render Time:** <2 seconds for initial load
- **Responsiveness:** Smooth camera controls, no lag on node selection

### Red Flags
- FPS drops below 20 (unusable)
- Memory exceeds 1 GB (browser instability risk)
- Render time exceeds 5 seconds (poor UX)
- Camera controls lag or stutter

---

## Testing Protocol

### Automated Data Loading
1. Open http://localhost:8000/3d-prototype
2. Select dataset from dropdown
3. Click "Load Project"
4. Wait for render completion
5. Record metrics from HUD overlay

### Manual Interaction Testing
1. **Rotation:** Drag with left mouse - should be smooth
2. **Zoom:** Mouse wheel - should respond immediately
3. **Pan:** Drag with right mouse - should follow cursor
4. **Selection:** Click nodes - details should appear instantly
5. **Focus:** Double-click nodes - camera should animate smoothly

### Performance Monitoring
- Use browser DevTools Performance tab for detailed profiling
- Monitor WebGL memory in Three.js renderer info
- Check for frame drops during camera movement
- Test sustained performance over 60 seconds

---

## Optimization Strategies (If Needed)

### If FPS < 30 FPS
1. **Level of Detail (LOD):** Reduce polygon count for distant nodes
2. **Instancing:** Use THREE.InstancedMesh for repeated geometries
3. **Culling:** Hide nodes outside camera frustum
4. **Texture Atlas:** Combine textures to reduce draw calls

### If Memory > 500 MB
1. **Geometry Sharing:** Reuse geometries across nodes
2. **Texture Compression:** Use compressed texture formats
3. **Material Sharing:** Use shared materials where possible
4. **Dispose on Unload:** Ensure proper cleanup when switching projects

### If Render Time > 2s
1. **Progressive Loading:** Render pages first, then sections
2. **Web Workers:** Offload data processing to worker thread
3. **Simplify Connections:** Reduce line count between nodes

---

## Preliminary Analysis

### Expected Results
Based on accurate node counts:
- **215 nodes (10 pages):** Should achieve 60 FPS easily - baseline test
- **1,113 nodes (50 pages):** Likely 50-60 FPS - moderate stress test
- **2,213 nodes (100 pages):** Likely 40-55 FPS - significant load
- **4,412 nodes (200 pages):** May drop to 25-40 FPS - stress test, optimization needed

### Critical Questions
1. At what node count does FPS drop below 30?
2. Does camera movement cause frame drops?
3. Is there a memory leak on repeated project loads?
4. How does interaction latency scale with node count?

---

## Server-Side Performance Results

**Date:** 2026-02-11
**Methodology:** 10 iterations per dataset, warm-up before measurement

### API Response Times

| Dataset | Nodes | API Time (ms) | Payload (KB) | Efficiency |
|---------|-------|---------------|--------------|------------|
| Synthetic 10 | 215 | 4.10 avg (3.92-4.30) | 19.32 | 52 nodes/ms |
| Synthetic 50 | 1,113 | 12.89 avg (12.65-13.23) | 97.80 | 86 nodes/ms |
| Synthetic 100 | 2,213 | 23.44 avg (23.29-23.62) | 194.82 | 94 nodes/ms |
| Synthetic 200 | 4,412 | 46.12 avg (44.71-53.88) | 388.30 | 96 nodes/ms |

### Key Findings

**API Performance:**
- Response time scales linearly with node count (O(n))
- Consistent ~90 bytes/node data efficiency
- 200-page dataset loads in <50ms (excellent)

**Scaling Analysis:**
- 10 pages (215 nodes): 4.10ms baseline
- 50 pages (1,113 nodes): 12.89ms (3.1x slower, 5.2x more nodes) - **sub-linear scaling** ✅
- 100 pages (2,213 nodes): 23.44ms (5.7x slower, 10.3x more nodes) - **sub-linear scaling** ✅
- 200 pages (4,412 nodes): 46.12ms (11.2x slower, 20.5x more nodes) - **sub-linear scaling** ✅

**Theoretical FPS Predictions:**
- **215 nodes:** 60 FPS expected (12 draw calls/frame)
- **1,113 nodes:** 50-60 FPS expected (21 draw calls/frame)
- **2,213 nodes:** 40-55 FPS expected (32 draw calls/frame)
- **4,412 nodes:** 30-45 FPS expected (54 draw calls/frame) - may need optimization

---

## Browser-Based Testing - Status

**Automated Testing:** ❌ Not feasible (WebGL context fails in headless Chrome)
**Manual Testing:** ⏳ Ready for execution

### Why Automated Testing Failed

Attempted to use Puppeteer with headless Chrome for automated FPS collection, but encountered:

```
THREE.WebGLRenderer: A WebGL context could not be created
ErrorMessage = BindToCurrentSequence failed
```

**Root Cause:** WebGL rendering fails in headless Chrome even with software rendering flags (`--use-gl=swiftshader`). This is a known limitation on some systems.

**Solution:** Manual browser testing required (see guide below).

### Metrics Requiring Manual Testing

The following metrics cannot be collected server-side and require actual browser execution:
1. **Actual FPS** during interaction (WebGL rendering performance)
2. **WebGL memory consumption** (GPU memory usage)
3. **Camera control responsiveness** (interaction latency)
4. **Node selection latency** (raycasting performance)

### Manual Testing Instructions

1. **Start Backend:**
   ```bash
   poetry run uvicorn editor.backend.main:app --reload
   ```

2. **Open 3D Prototype:**
   Navigate to http://localhost:8000/3d-prototype

3. **Run Automated Benchmark:**
   Open browser console and execute:
   ```javascript
   benchmark.start()
   ```

4. **Wait for Completion:**
   - Benchmark takes ~50 seconds (4 tests × 10s sampling each + overhead)
   - Results will be displayed in console

5. **Export Results:**
   ```javascript
   benchmark.exportResults()
   ```
   Downloads `benchmark-results-{timestamp}.json`

6. **Manual Interaction Test:**
   - Load each dataset manually
   - Test camera rotation, zoom, pan
   - Click nodes to check selection responsiveness
   - Double-click to test camera focus animation

---

## Next Steps

1. ✅ Create benchmark document structure
2. ✅ Generate synthetic test datasets
3. ✅ Create API endpoints for synthetic data
4. ✅ Build automated benchmark runner
5. ✅ Run server-side performance tests
6. ⏳ Run browser-based FPS benchmarks (manual)
7. ⏳ Test real project (tejl-agency)
8. ⏳ Document findings and recommendations
9. ⏳ Create go/no-go decision in Phase 4

---

**Status:** Phase 2 infrastructure complete. Manual browser testing ready.
**Last Updated:** 2026-02-11

**📋 See also:** [WO-033-PHASE-2-SUMMARY.md](./WO-033-PHASE-2-SUMMARY.md) - Complete Phase 2 summary and results
