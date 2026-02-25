# 3D Visualization - Manual Testing Guide
## WO-033 Phase 2 - Browser-Based Performance Testing

**Purpose:** Complete the performance benchmarking by collecting FPS and WebGL memory metrics that require browser execution.

---

## Prerequisites

- [x] Backend running on http://localhost:8000
- [x] Synthetic datasets generated (10, 50, 100, 200 pages)
- [x] Benchmark runner integrated in 3D prototype
- [x] Server-side benchmarks completed

**Verify prerequisites:**
```bash
poetry run python scripts/validate_benchmark_infrastructure.py
```

---

## Testing Procedure

### Phase 1: Automated Benchmark (Recommended)

This is the fastest and most consistent way to collect performance data.

#### Step 1: Open 3D Prototype

1. Ensure backend is running
2. Open browser (Chrome or Safari recommended)
3. Navigate to: http://localhost:8000/3d-prototype
4. Open browser DevTools console (F12 or Cmd+Option+I)

#### Step 2: Run Automated Benchmark

In the console, execute:

```javascript
benchmark.start()
```

**Expected output:**
```
🚀 Starting Automated Benchmark Suite
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Test 1/4: Synthetic 10 Pages
   Expected nodes: 215
   Loading dataset...
   ✅ Loaded in XXXms
   📈 Collecting metrics for 10s...
   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Status: ✅ EXCELLENT
   Nodes: 215 (expected: 215)
   FPS: XX avg (XX-XX range)
   Memory: XX.X MB avg (XX.X MB peak)
   Render Time: XXXms
   Geometries: XXX | Textures: XXX

⏸️  Waiting 2s before next test...

[... continues for all 4 tests ...]

═══════════════════════════════════════════════════════════
📋 BENCHMARK REPORT - WO-033 Phase 2
═══════════════════════════════════════════════════════════
```

**Duration:** ~50 seconds total

#### Step 3: Export Results

After benchmark completes:

```javascript
benchmark.exportResults()
```

This downloads `benchmark-results-{timestamp}.json` with all metrics.

#### Step 4: Record Results

Copy the console output and paste into this document under "Test Results" section below.

---

### Phase 2: Manual Interaction Testing

Test the user experience and interaction quality.

#### Test 1: Camera Controls (All Datasets)

For each dataset (10, 50, 100, 200 pages):

1. Load dataset from dropdown
2. Click "Load Project"
3. Wait for rendering to complete

**Camera Rotation (Mouse Left Drag):**
- [ ] Rotation is smooth and responsive
- [ ] No lag or stuttering
- [ ] Frame rate remains stable during rotation

**Camera Zoom (Mouse Wheel):**
- [ ] Zoom responds immediately
- [ ] Smooth animation
- [ ] No performance degradation

**Camera Pan (Mouse Right Drag):**
- [ ] Pan follows cursor accurately
- [ ] Smooth movement
- [ ] No frame drops

#### Test 2: Node Selection

1. Click on various nodes (pages, sections, components)
2. Verify details panel appears instantly
3. Check all metadata fields are populated
4. Repeat for 10+ nodes

**Acceptance Criteria:**
- [ ] Selection latency <100ms
- [ ] Details panel updates immediately
- [ ] No memory leaks on repeated selections

#### Test 3: Camera Focus Animation

1. Double-click on various nodes
2. Camera should animate to focus on node
3. Animation should be smooth

**Acceptance Criteria:**
- [ ] Smooth camera animation
- [ ] No frame drops during animation
- [ ] Correct node centered in view

#### Test 4: Sustained Performance

1. Load 200-page dataset
2. Interact continuously for 60 seconds:
   - Rotate, zoom, pan
   - Click nodes
   - Double-click for focus
3. Monitor FPS in HUD overlay

**Acceptance Criteria:**
- [ ] FPS remains stable (no gradual degradation)
- [ ] Memory usage stable (no leaks)
- [ ] No browser freezing or lag

---

## Recording Results

### Automated Benchmark Results

**Date:** [YYYY-MM-DD]
**Browser:** [Chrome/Safari + version]
**Hardware:** [CPU/GPU info if known]

#### Test 1: Synthetic 10 Pages (215 nodes)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | XX avg (XX-XX range) | [✅/⚠️/❌] |
| Memory | XX.X MB avg (XX.X MB peak) | [✅/⚠️/❌] |
| Render Time | XXXms | [✅/⚠️/❌] |
| Geometries | XXX | - |
| Textures | XXX | - |

**Observations:**
- [Add notes]

---

#### Test 2: Synthetic 50 Pages (1,113 nodes)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | XX avg (XX-XX range) | [✅/⚠️/❌] |
| Memory | XX.X MB avg (XX.X MB peak) | [✅/⚠️/❌] |
| Render Time | XXXms | [✅/⚠️/❌] |
| Geometries | XXX | - |
| Textures | XXX | - |

**Observations:**
- [Add notes]

---

#### Test 3: Synthetic 100 Pages (2,213 nodes)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | XX avg (XX-XX range) | [✅/⚠️/❌] |
| Memory | XX.X MB avg (XX.X MB peak) | [✅/⚠️/❌] |
| Render Time | XXXms | [✅/⚠️/❌] |
| Geometries | XXX | - |
| Textures | XXX | - |

**Observations:**
- [Add notes]

---

#### Test 4: Synthetic 200 Pages (4,412 nodes)

| Metric | Value | Status |
|--------|-------|--------|
| FPS | XX avg (XX-XX range) | [✅/⚠️/❌] |
| Memory | XX.X MB avg (XX.X MB peak) | [✅/⚠️/❌] |
| Render Time | XXXms | [✅/⚠️/❌] |
| Geometries | XXX | - |
| Textures | XXX | - |

**Observations:**
- [Add notes]

---

### Manual Interaction Results

#### Camera Controls
- **10 pages:** [Excellent/Good/Acceptable/Poor]
- **50 pages:** [Excellent/Good/Acceptable/Poor]
- **100 pages:** [Excellent/Good/Acceptable/Poor]
- **200 pages:** [Excellent/Good/Acceptable/Poor]

**Notes:**
- [Describe any lag, stuttering, or issues]

#### Node Selection Responsiveness
- **Latency:** [<100ms / 100-200ms / >200ms]
- **Stability:** [No issues / Minor issues / Major issues]

**Notes:**
- [Describe any selection problems]

#### Sustained Performance (60s test)
- **FPS degradation:** [None / Minor / Significant]
- **Memory leaks:** [None detected / Possible leak / Confirmed leak]

**Notes:**
- [Describe any long-term performance issues]

---

## Analysis

### Performance vs Predictions

Compare actual results to theoretical predictions from server-side benchmarks:

| Dataset | Predicted FPS | Actual FPS | Δ | Assessment |
|---------|---------------|------------|---|------------|
| 10 pages | 60 FPS | XX FPS | [+/-XX] | [Better/Worse than expected] |
| 50 pages | 50-60 FPS | XX FPS | [+/-XX] | [Better/Worse than expected] |
| 100 pages | 40-55 FPS | XX FPS | [+/-XX] | [Better/Worse than expected] |
| 200 pages | 30-45 FPS | XX FPS | [+/-XX] | [Better/Worse than expected] |

### Bottlenecks Identified

List any performance bottlenecks discovered:

1. [Bottleneck 1 - description]
2. [Bottleneck 2 - description]
3. [etc.]

### Recommendations

Based on actual performance:

#### If all tests ≥45 FPS:
✅ **Recommendation:** 3D visualization is viable for production

#### If 200-page test 30-45 FPS:
⚠️ **Recommendation:** Consider optimizations for large datasets:
- Implement Level of Detail (LOD)
- Use geometry instancing for repeated shapes
- Implement frustum culling

#### If any test <30 FPS:
❌ **Recommendation:** Significant optimization required or reconsider approach

---

## Troubleshooting

### Low FPS (<30 FPS)

**Possible causes:**
1. **Too many geometries:** Check HUD geometries count
2. **No geometry sharing:** Each node creates unique geometry
3. **Overdraw:** Transparent materials render multiple times

**Solutions:**
- Implement geometry instancing
- Share materials across nodes
- Reduce polygon count

### High Memory Usage (>500 MB)

**Possible causes:**
1. **Memory leak:** Geometries not disposed when clearing scene
2. **Texture accumulation:** Textures not released
3. **Scene graph bloat:** Old objects not removed

**Solutions:**
- Verify `clearScene()` disposes all objects
- Use shared materials/geometries
- Monitor memory over multiple loads

### Laggy Camera Controls

**Possible causes:**
1. **High CPU usage:** Too much per-frame processing
2. **Event handler overhead:** Too many listeners
3. **Raycasting cost:** Intersection tests expensive

**Solutions:**
- Optimize raycasting (limit to visible nodes)
- Debounce event handlers
- Use simpler geometries

---

## Next Actions

After completing this testing:

1. **Update 3D-PERFORMANCE-BENCHMARK.md** with actual results
2. **Compare to acceptance criteria:**
   - FPS ≥30 for all tests? ✅/❌
   - Memory <500 MB? ✅/❌
   - Render time <2s? ✅/❌
3. **Proceed to Phase 3:** UX Evaluation (if performance acceptable)
4. **Or implement optimizations** (if performance issues found)
5. **Create Phase 4 decision document** (ADR-014)

---

**Testing Guide Version:** 1.0
**Last Updated:** 2026-02-11
