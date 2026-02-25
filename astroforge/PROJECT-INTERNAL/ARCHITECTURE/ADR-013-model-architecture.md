# ADR-013: MODEL Architecture - Framework-Agnostic Intermediate Representation

**Status**: ✅ Accepted
**Date**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)
**Phase**: D.3 (MODEL Compiler), D.4 (Verification & Tooling)
**Deciders**: Project Lead, Development Team
**Related**: ADR-005 (URL Flattening), ADR-012 (Navigation Architecture)

---

## Context

ASTROFORGE needs to transform YAML configuration files into a format that can be consumed by various frontend frameworks (Astro, Next.js, Hugo, etc.). We need to decide on the architecture for this transformation pipeline.

### Problem Statement

**How do we transform YAML configs into framework-consumable data while:**
1. Maintaining framework independence
2. Ensuring complete resolution of all references
3. Providing strong type safety
4. Supporting validation and tooling
5. Optimizing for performance

### Requirements

1. **Framework Agnostic**: Work with any frontend framework
2. **Complete Resolution**: No runtime resolution needed
3. **Type Safe**: Pydantic v2 validation throughout
4. **Multilingual**: All text in `dict[str, str]` format
5. **SEO Complete**: All meta tags, JSON-LD pre-generated
6. **Inspectable**: CLI tools for debugging and validation
7. **Comparable**: Detect changes between builds
8. **Fast**: Compilation <5 seconds for typical sites

---

## Decision

We will implement a **MODEL Compiler** system that transforms YAML configs into **WebsiteModel** instances (MODELs) - a framework-agnostic intermediate representation.

### Architecture Components

```
┌──────────────────────────────────────────────────────────┐
│                   YAML Configurations                     │
│  (site_config.yaml, pages/*.yaml, collections/*.yaml)    │
└──────────────────┬───────────────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────────┐
│              MODEL Compiler (Python)                      │
│  ┌────────────────────────────────────────────────────┐  │
│  │ 1. Config Loader (Pydantic validation)            │  │
│  │ 2. Resolution Engine (URLs, references, head)     │  │
│  │ 3. Asset Manifest Builder                         │  │
│  │ 4. Sitemap Generator                              │  │
│  │ 5. WebsiteModel Assembly                          │  │
│  │ 6. Serialization (JSON/MessagePack)               │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────┬───────────────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────────┐
│              WebsiteModel (MODEL)                         │
│  Framework-agnostic, fully-resolved representation        │
│  • No $ref pointers (all expanded)                        │
│  • Multilingual (all text in dict[str, str])             │
│  • Complete URLs (canonical, hreflang)                    │
│  • Pre-generated SEO (meta, JSON-LD, OG, Twitter)        │
│  • Asset manifest (images, fonts)                         │
│  • Sitemaps (per-language)                               │
└──────────────────┬───────────────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────────┐
│         Framework Adapters (consume MODEL)                │
│  ┌─────────────┐ ┌──────────────┐ ┌──────────────────┐  │
│  │ Astro       │ │ Next.js      │ │ Hugo / Others    │  │
│  │ Adapter     │ │ Adapter      │ │ Adapter          │  │
│  └─────────────┘ └──────────────┘ └──────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

### Key Decisions

#### 1. Intermediate Representation (MODEL)

**Decision**: Create a framework-agnostic intermediate representation (WebsiteModel).

**Rationale**:
- **Decoupling**: Framework logic separate from config processing
- **Validation**: Complete validation before framework consumption
- **Tooling**: CLI tools for inspection and comparison
- **Caching**: Pre-computed data reduces runtime overhead

**Alternatives Considered**:
- Direct YAML → Framework: Simple but couples framework to config structure
- Runtime Resolution: Flexible but slow and error-prone

#### 2. Complete Resolution

**Decision**: Resolve ALL references, URLs, and dependencies during compilation.

**Rationale**:
- **Performance**: No runtime resolution overhead
- **Validation**: Catch broken references at build time
- **Simplicity**: Framework adapters are simple consumers

**What Gets Resolved**:
- `$ref` pointers → Inline data
- URL slugs → Complete multilingual URLs with canonical and hreflang
- Section references → Complete section data
- Navigation references → Resolved navigation structure
- Collection items → Expanded with all metadata

#### 3. Pydantic v2 Schema

**Decision**: Use Pydantic v2 models for WebsiteModel structure.

**Rationale**:
- **Type Safety**: Compile-time and runtime validation
- **Self-Documenting**: Schema is code
- **Serialization**: Built-in JSON/dict conversion
- **IDE Support**: Autocomplete and type checking

**Schema Structure**:
```python
WebsiteModel
├── meta: ModelMeta (version, timestamp, languages)
├── site: dict (brand, navigation, footer, schema)
├── pages: list[ResolvedPage]
│   ├── id, type, url
│   ├── head: ResolvedHead (title, meta, JSON-LD, OG, Twitter)
│   ├── sections: list[ResolvedSection] (no $ref)
│   ├── breadcrumbs: list[dict]
│   ├── navigation: dict
│   └── collection_items: list[dict] (if collection)
└── global_data: dict
```

#### 4. Dual Serialization Formats

**Decision**: Support both JSON (development) and MessagePack (production).

**Rationale**:
- **JSON**: Human-readable for debugging, Git-friendly
- **MessagePack**: 40-60% smaller, faster parsing, perfect UTF-8

**Use Cases**:
- Development: JSON for easy inspection
- Production: MessagePack for optimal performance
- CI/CD: JSON for diffing between builds

#### 5. Verification & Tooling

**Decision**: Comprehensive tooling ecosystem for MODELs.

**Tools Implemented**:
- **ModelValidator**: URL uniqueness, reference integrity, translation checks
- **ModelDiff**: Deep comparison for change detection
- **ModelInspector CLI**: Query and inspect MODELs
- **Dashboard UI**: Visual MODEL inspection

**Benefits**:
- Catch errors before deployment
- Debug compilation issues quickly
- Detect regressions automatically

---

## Consequences

### Positive

1. **Framework Independence**: Can switch frameworks without changing configs
2. **Performance**: Pre-computed MODELs eliminate runtime overhead
3. **Type Safety**: Pydantic validation throughout pipeline
4. **Tooling**: Rich ecosystem for inspection and validation
5. **SEO-Complete**: All meta tags and JSON-LD pre-generated
6. **Cacheable**: MODELs can be cached and reused
7. **Testable**: Easy to unit test MODEL generation
8. **Debuggable**: CLI tools make debugging straightforward

### Negative

1. **Build Step**: Adds compilation step to workflow
2. **Disk Space**: MODELs stored on disk (mitigated by MessagePack)
3. **Learning Curve**: Developers need to understand MODEL structure
4. **Two-Phase Build**: Config → MODEL → Framework (adds complexity)

### Neutral

1. **Compilation Time**: ~1-5 seconds for typical sites (acceptable)
2. **MODEL Size**: 2-5 MB for typical sites (acceptable)
3. **Schema Evolution**: Changes to MODEL schema require versioning

---

## Implementation Details

### Phase D.3: MODEL Compiler

**Work Orders:**
- **WO-022**: MODEL Schema Design (Pydantic models)
- **WO-023**: Resolution Engine (URL, reference, head, navigation resolution)
- **WO-024**: Compilation Pipeline (orchestration, asset manifest, sitemaps)
- **WO-025**: MODEL Validators (integrity checks)

**Results:**
- 177 tests passing (100% pass rate)
- 89% code coverage
- 100% MyPy strict compliance
- 0.44s compilation time (91% faster than 5s target)

### Phase D.4: Verification & Tooling

**Work Orders:**
- **WO-029**: MODEL Diff Tools (compare MODELs)
- **WO-030**: MODEL Inspector CLI (query and inspect)
- **WO-031**: Documentation (comprehensive guides)

**Results:**
- 53 tests passing across diff and CLI tools
- 100% MyPy strict compliance
- CLI execution <0.3s
- Sphinx API documentation complete

---

## Validation

### Acceptance Criteria (All Met)

✅ **Framework Independence**: Astro adapter successfully consumes MODELs
✅ **Complete Resolution**: Zero $ref pointers in output
✅ **Type Safety**: 100% Pydantic validation coverage
✅ **Multilingual**: All text in dict[str, str] format
✅ **SEO Complete**: Meta, JSON-LD, OG, Twitter pre-generated
✅ **Performance**: 0.44s compilation (under 5s target)
✅ **Tooling**: CLI and validators operational
✅ **Validation**: 94% code coverage on validators

### Real-World Testing

**Test Site**: tejl-agency (15 pages, 2 languages, 45 sections)
- **Compilation Time**: 0.44s
- **MODEL Size (JSON)**: 2.4 MB
- **MODEL Size (MessagePack)**: 1.1 MB (54% smaller)
- **Validation**: All checks pass
- **Framework Consumption**: Astro adapter works perfectly

---

## Alternatives Considered

### Alternative 1: Direct YAML → Astro

**Approach**: Generate Astro components directly from YAML.

**Pros**:
- One-step build
- No intermediate format

**Cons**:
- Tightly couples configs to Astro
- Cannot switch frameworks easily
- No validation before framework
- Difficult to inspect/debug
- No CLI tooling possible

**Verdict**: ❌ Rejected - Loses framework independence

### Alternative 2: Runtime Resolution

**Approach**: Load YAML configs at runtime, resolve on-demand.

**Pros**:
- No build step
- Maximum flexibility

**Cons**:
- Slow (resolution overhead on every request)
- Error-prone (runtime errors only)
- No build-time validation
- Difficult to cache
- Poor developer experience

**Verdict**: ❌ Rejected - Performance and reliability concerns

### Alternative 3: GraphQL Schema

**Approach**: Use GraphQL as intermediate representation.

**Pros**:
- Standard query language
- Strong typing
- Introspection

**Cons**:
- Overkill for static sites
- Requires GraphQL server/client
- Adds complexity
- Not optimized for static data

**Verdict**: ❌ Rejected - Unnecessary complexity

### Alternative 4: Protobuf/gRPC

**Approach**: Use Protocol Buffers as schema.

**Pros**:
- Compact binary format
- Strong typing
- Cross-language

**Cons**:
- Requires proto compiler
- Poor Python ergonomics
- Not human-readable
- Adds toolchain complexity

**Verdict**: ❌ Rejected - Pydantic + MessagePack simpler

---

## Related Decisions

### ADR-005: URL Flattening

MODEL architecture implements ADR-005 URL flattening:
- Collection items at L1 (e.g., `/my-post/` not `/blog/my-post/`)
- Category archives at L1
- Virtual hierarchy preserved in breadcrumbs
- Slug conflict detection in validators

### ADR-012: Navigation Architecture

MODEL architecture supports ADR-012 navigation:
- Mega menus with up to 4 groups
- Per-route overrides with pattern matching
- Multilingual labels
- Nested dropdowns (2 levels)

---

## Future Considerations

### 1. Incremental Compilation

**Status**: ✅ Implemented in WO-024

**Approach**: Hash-based change detection with cache in `.astroforge/model-cache/`.

**Benefits**:
- 50-200ms for 1-2 changed pages
- 95%+ time savings on incremental builds

### 2. Streaming Compilation

**Status**: 🔮 Future

**Idea**: Stream pages to MODEL instead of loading all into memory.

**Benefits**:
- Lower memory usage for large sites (1000+ pages)
- Faster time-to-first-page

### 3. Distributed Compilation

**Status**: 🔮 Future

**Idea**: Parallelize page resolution across CPU cores.

**Benefits**:
- Near-linear speedup with core count
- <1s compilation for large sites

### 4. MODEL Versioning

**Status**: 🔮 Future

**Need**: Schema versioning and migration strategy.

**Approach**:
- Semantic versioning for MODEL schema
- Migration tools for schema upgrades
- Backward compatibility guarantees

---

## Lessons Learned

1. **Early Validation Wins**: Catching errors at compilation vs runtime saves hours
2. **Tooling Matters**: CLI tools made debugging 10x faster
3. **MessagePack Rocks**: 50%+ size savings with perfect UTF-8 handling
4. **Pydantic v2 Excellent**: Type safety with minimal boilerplate
5. **Complete Resolution**: Eliminates entire class of runtime errors

---

## References

- **[MODEL Compiler Guide](../GUIDES/MODEL-COMPILER-GUIDE.md)** - User documentation
- **[MODEL Schema Reference](../GUIDES/MODEL-SCHEMA-REFERENCE.md)** - Schema details
- **[Sphinx API Docs](../../docs/_build/html/api/src_py.model_builder.html)** - API reference
- **WO-022** - MODEL Schema Design
- **WO-023** - Resolution Engine
- **WO-024** - Compilation Pipeline
- **WO-025** - MODEL Validators
- **WO-029** - MODEL Diff Tools
- **WO-030** - MODEL Inspector CLI

---

**Status**: ✅ Accepted
**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)
