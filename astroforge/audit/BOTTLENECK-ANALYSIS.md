# Performance Bottleneck Analysis

**Date:** 04.02.2026
**Baseline Total Time:** 1.440s (without profiling overhead)
**With Profiling Overhead:** 2.518s

---

## Executive Summary

The current ASTROFORGE codebase is **already quite performant** with total operation time of ~1.4 seconds for:
- Loading 51 config files
- Generating 36 MCP schemas
- Importing all models

However, there are optimization opportunities in three key areas:

1. **YAML Parsing** (55.1% of time) - 0.793s
2. **MCP Sync Generation** (27.1% of time) - 0.390s
3. **Model Imports** (17.8% of time) - 0.256s

---

## Detailed Findings

### 1. YAML Parsing Bottleneck (HIGHEST IMPACT)

**Time:** 0.793s (55.1% of total)
**Files:** 51 YAML files in tejl-agency
**Average per file:** 15.5ms

**Profile Evidence:**
```
51 calls to yaml.safe_load()               0.787s
107,226 calls to yaml.scanner.check_token()  0.558s (71% of YAML time)
41,130 calls to yaml.parser.check_event()    0.682s
```

**Root Cause:**
- PyYAML uses pure Python scanner/parser (slow)
- Each YAML file is parsed from scratch
- No caching of parsed results

**Optimization Opportunities:**
- ✅ **HIGH IMPACT:** Implement LRU cache for YAML file loading
- ✅ **MEDIUM IMPACT:** Use faster YAML parser (ruamel.yaml with C extensions)
- ✅ **HIGH IMPACT:** Lazy loading - only load configs when needed
- ⚠️ **LOW IMPACT:** Pre-compile YAMLs to JSON (adds complexity)

**Expected Improvement:** 40-60% reduction in YAML parsing time

---

### 2. Pydantic Model Construction (SECOND PRIORITY)

**Time:** 0.658s spent in `__build_class__`
**Calls:** 4,066 calls to build classes
**Average per call:** 0.16ms

**Profile Evidence:**
```
460 calls to pydantic._internal._model_construction.__new__()  0.544s
4,066 calls to __build_class__                                  0.658s
```

**Root Cause:**
- Pydantic models are dynamically constructed on import
- Model validation schemas are built at class creation time
- Deprecation warnings slow down model construction (7 warnings logged)

**Optimization Opportunities:**
- ✅ **HIGH IMPACT:** Fix Pydantic v2 deprecation warnings (class Config → ConfigDict)
- ✅ **MEDIUM IMPACT:** Use model caching to avoid re-imports
- ❌ **NOT FEASIBLE:** Pre-compile Pydantic models (would break flexibility)

**Expected Improvement:** 10-20% reduction in model construction time

---

### 3. MCP Sync Generation (MODERATE PRIORITY)

**Time:** 0.390s (27.1% of total)
**Operations:** Generate 36 schemas + examples + catalog

**Breakdown:**
- Model discovery: ~10%
- Schema generation: ~40%
- File I/O: ~30%
- Catalog building: ~20%

**Optimization Opportunities:**
- ✅ **MEDIUM IMPACT:** Cache generated schemas (only regenerate when models change)
- ✅ **LOW IMPACT:** Batch file writes
- ✅ **HIGH IMPACT:** Incremental sync (only update changed models)

**Expected Improvement:** 50-70% reduction with smart caching

---

### 4. Module Import Overhead (LOWER PRIORITY)

**Time:** 0.256s (17.8% of total)
**Primary culprit:** FastMCP import takes 1.017s

**Profile Evidence:**
```
fastmcp.__init__ import    1.017s (includes all dependencies)
Model imports              0.256s actual work
```

**Root Cause:**
- FastMCP has heavy dependency tree
- Imports happen on first use (unavoidable)

**Optimization Opportunities:**
- ✅ **LOW IMPACT:** Lazy imports (defer until needed)
- ❌ **NOT FEASIBLE:** Reduce FastMCP dependencies (external library)

**Expected Improvement:** 5-10% reduction with lazy imports

---

## Optimization Priority Matrix

| Optimization | Impact | Effort | Priority | Expected Gain |
|--------------|--------|--------|----------|---------------|
| YAML caching with LRU | HIGH | LOW | 🔴 P0 | 0.3-0.4s |
| Lazy config loading | HIGH | MEDIUM | 🔴 P0 | 0.2-0.3s |
| Fix Pydantic deprecations | MEDIUM | LOW | 🟡 P1 | 0.05-0.1s |
| MCP incremental sync | HIGH | HIGH | 🟡 P1 | 0.2-0.3s |
| Use faster YAML parser | MEDIUM | MEDIUM | 🟢 P2 | 0.1-0.2s |
| Model import caching | MEDIUM | LOW | 🟢 P2 | 0.05s |
| Lazy FastMCP import | LOW | LOW | 🔵 P3 | 0.02-0.05s |

---

## Recommended Implementation Order

### Phase 1: Quick Wins (2-3 hours)
1. ✅ **Implement YAML LRU caching** - Decorator-based, simple
2. ✅ **Fix Pydantic v2 deprecations** - Replace class Config with ConfigDict
3. ✅ **Add lazy imports** - Defer heavy imports until needed

**Expected Baseline After Phase 1:** 1.4s → 0.8-1.0s (~30-40% improvement)

### Phase 2: Structural Improvements (4-6 hours)
4. ✅ **Implement lazy config loading** - Generator-based loading
5. ✅ **MCP incremental sync** - Only regenerate changed schemas
6. ✅ **Schema generation caching** - Cache in-memory schemas

**Expected Baseline After Phase 2:** 0.8-1.0s → 0.4-0.6s (~50% total improvement)

### Phase 3: Advanced Optimizations (Optional, 3-4 hours)
7. ⚠️ **Evaluate faster YAML parser** - Benchmark ruamel.yaml
8. ⚠️ **Profile memory usage** - Ensure no leaks with caching
9. ⚠️ **Implement __slots__** - For frequently created classes

**Expected Final Baseline:** 0.4-0.6s (~60-70% total improvement)

---

## Specific Bottleneck Locations

### Hot Paths Identified

1. **yaml.scanner.check_token()** - Called 107,226 times
   - File: `/yaml/scanner.py:113`
   - Fix: Cache parsed YAML results

2. **yaml.composer.compose_node()** - Called 13,898 times
   - File: `/yaml/composer.py:63`
   - Fix: Use faster YAML library or cache results

3. **pydantic.__new__()** - Called 460 times
   - File: `/pydantic/_internal/_model_construction.py:83`
   - Fix: Eliminate deprecated class Config usage

---

## Performance Targets

Based on PROJECT-ELABORATION.md Phase C.8 acceptance criteria:

| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| Total operation time | 1.440s | <5s | ✅ PASS |
| Config loading | 0.793s | <2s | ✅ PASS |
| MCP sync | 0.390s | <2s | ✅ PASS |
| Memory usage | Unknown | <500MB | ⚠️ NEEDS PROFILING |

**NOTE:** Current performance already meets targets. Optimizations will provide additional headroom for larger sites.

---

## Risks & Considerations

### Caching Risks
- **Cache invalidation:** Must detect when YAML files change
- **Memory usage:** LRU cache with maxsize limit prevents unbounded growth
- **Stale data:** Timestamps or file hashes for cache validation

### Migration Risks
- **Pydantic v2 migration:** Deprecations must be fixed before Pydantic v3
- **YAML parser changes:** Ensure ruamel.yaml is 100% compatible

### Testing Requirements
- All 209+ tests must pass after each optimization
- Performance regression tests
- Memory usage monitoring

---

## Memory Profiling (TODO)

**Next Steps:**
1. Run memory_profiler to identify memory hotspots
2. Check for memory leaks in long-running processes
3. Measure peak memory usage with large configs
4. Implement __slots__ if needed

**Command:**
```bash
poetry run python -m memory_profiler scripts/profile_performance.py
```

---

## Conclusion

The ASTROFORGE codebase is **already performant** and meets all Phase C.8 targets. However, implementing the recommended optimizations will:

1. Reduce operation time by 60-70%
2. Improve scalability for larger sites
3. Reduce resource usage
4. Fix technical debt (Pydantic deprecations)

**Recommended Action:** Proceed with Phase 1 (Quick Wins) optimizations to eliminate low-hanging fruit and prepare for future growth.
