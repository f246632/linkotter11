# ADR-013: MODEL Format Decision (MessagePack + JSON)

**Date:** 2026-02-09
**Status:** Accepted
**Phase:** D.3 - MODEL Compiler

---

## 1. Context and Problem Statement

Phase D introduces the **MODEL** - a fully-resolved, framework-agnostic representation of the website. The MODEL is the compiled output from ASTROFORGE configs, containing:

- All references resolved (e.g., `author: "john-doe"` → complete author object)
- All URLs generated (canonical + hreflang for all languages)
- All JSON-LD pre-generated (complete Schema.org markup)
- All translations merged into single structure
- All navigation resolved per-page
- Complete head tags (meta, OG, Twitter, etc.)
- Fully resolved sections with all data

**Key Requirements:**

1. **Character Safety**: Must handle UTF-8 (Cyrillic, Chinese, emoji, etc.), markdown content, special characters, quotes
2. **Performance**: Must be fast to serialize and deserialize (compile and read)
3. **Size**: Should be reasonably compact (websites with 100+ pages)
4. **Language Support**: Must work seamlessly with Python (generation) and JavaScript/TypeScript (framework adapters)
5. **Debuggability**: Developers should be able to inspect/debug MODELs
6. **Reliability**: No data corruption, no encoding issues

**The Problem:**

CONFIGS are human-readable YAML. MODELs are NOT meant to be human-edited - they are compiled output. We need a format that prioritizes correctness, performance, and reliability over human readability.

**Critical Constraint:**

We've had issues with character escaping in the past (quotes in content breaking JSON, markdown frontmatter issues, etc.). The MODEL format MUST be bulletproof against encoding issues.

## 2. Decision Drivers

* **Driver 1: Character Encoding Safety** - MUST handle UTF-8, markdown, quotes, special chars without corruption
* **Driver 2: Performance** - Fast serialization/deserialization (compile 100+ pages in <5s)
* **Driver 3: Size Efficiency** - Reasonable file size for large sites
* **Driver 4: Multi-Language Support** - Works with Python and JavaScript seamlessly
* **Driver 5: Debuggability** - Developers can inspect MODELs when needed
* **Driver 6: Production Readiness** - Battle-tested format with good tooling

## 3. Considered Options

### Option 1: JSON

Standard JSON format with UTF-8 encoding.

```json
{
  "pages": [
    {
      "id": "home",
      "title": {
        "en": "Welcome to TEJL",
        "sl": "Dobrodošli v TEJL"
      },
      "content": "# Markdown content\nWith \"quotes\" and 'apostrophes'"
    }
  ]
}
```

*   **Pros:**
    *   Universal support (every language/framework)
    *   Human-readable for debugging
    *   Simple to inspect and validate
    *   Good tooling (jq, JSON validators, etc.)
    *   Native browser support
*   **Cons:**
    *   **Quote escaping hell** - Quotes in content require escaping (`\"`)
    *   Large file size (verbose, repeated keys)
    *   Slower than binary formats
    *   **Known encoding issues** - We've had problems with JSON and special chars
    *   String-based (not optimal for performance)

### Option 2: YAML

YAML format (same as configs).

```yaml
pages:
  - id: home
    title:
      en: "Welcome to TEJL"
      sl: "Dobrodošli v TEJL"
    content: |
      # Markdown content
      With "quotes" and 'apostrophes'
```

*   **Pros:**
    *   Human-readable
    *   Good for markdown content (multiline strings)
    *   Familiar (same as configs)
*   **Cons:**
    *   **Slowest to parse** - YAML parsing is significantly slower than JSON/MessagePack
    *   Whitespace-sensitive (fragile)
    *   **Indentation errors** possible
    *   **Still has escaping issues** with special chars
    *   Not suitable for large data (performance)
    *   Overkill for machine-generated data

### Option 3: Protocol Buffers

Binary format with schema compilation.

```protobuf
message Page {
  string id = 1;
  map<string, string> title = 2;
  string content = 3;
}
```

*   **Pros:**
    *   Fastest serialization/deserialization
    *   Smallest file size
    *   Type-safe with schema
    *   Battle-tested (Google)
*   **Cons:**
    *   **Requires schema compilation** (extra build step)
    *   Not human-readable at all
    *   Harder to debug
    *   More complex tooling
    *   Overkill for our use case

### Option 4: MessagePack (Binary JSON)

Binary serialization format - like JSON but binary.

```python
# Python
import msgpack
model_bytes = msgpack.packb(model_dict, use_bin_type=True)
model_dict = msgpack.unpackb(model_bytes, raw=False)
```

```javascript
// JavaScript
import msgpack from 'msgpack-lite';
const modelBytes = msgpack.encode(modelObj);
const modelObj = msgpack.decode(modelBytes);
```

*   **Pros:**
    *   **Binary format** - No escaping issues, handles UTF-8 perfectly
    *   **Fast** - Faster than JSON (binary vs text)
    *   **Compact** - Smaller than JSON (no repeated keys)
    *   **Universal support** - Libraries for Python, JS, Rust, Go, etc.
    *   **No schema compilation** - Just serialize/deserialize
    *   **Reliable** - Battle-tested format
*   **Cons:**
    *   Not human-readable (binary)
    *   Requires library (not native to browsers)
    *   Slightly harder to debug (need tool to inspect)

### Option 5: Hybrid - MessagePack (Production) + JSON (Development)

Use MessagePack for production, JSON for development/debugging.

*   **Pros:**
    *   **Best of both worlds**: Fast binary for production, readable JSON for debugging
    *   **No escaping issues** in production (MessagePack is binary)
    *   **Debuggable** when needed (generate JSON version)
    *   **Performance** in production (MessagePack)
*   **Cons:**
    *   Two formats to maintain
    *   Need conversion tool (msgpack → json)

## 4. Decision Outcome

**Chosen option:** Option 5 - Hybrid (MessagePack for production, JSON for development)

### Rationale

After experiencing character escaping issues with JSON in the past, and given the requirement for bulletproof UTF-8/markdown handling, **MessagePack** is the clear choice for production use:

1. **Binary format eliminates escaping issues** - No more quote hell
2. **Faster than JSON** - Important for large sites (100+ pages)
3. **Smaller file size** - Reduces storage and transfer costs
4. **Perfect UTF-8 handling** - Binary format handles any character set
5. **Universal support** - Good libraries for Python and JavaScript

However, we recognize the value of human readability for **debugging and development**, so we support **dual output**:

- **Production:** `model.msgpack` (binary, fast, compact)
- **Development:** `model.json` (readable, debuggable)

### Implementation

```python
# src_py/model_builder/compiler.py

class ModelCompiler:
    def compile(
        self,
        output_path: Path,
        format: Literal["json", "msgpack", "both"] = "msgpack"
    ) -> CompilationResult:
        """Compile configs into MODEL."""

        # Create MODEL
        model = WebsiteModel(...)

        # Write based on format
        if format in ("msgpack", "both"):
            msgpack_path = output_path.with_suffix(".msgpack")
            msgpack_path.write_bytes(model.to_messagepack())

        if format in ("json", "both"):
            json_path = output_path.with_suffix(".json")
            json_path.write_text(model.model_dump_json(indent=2))

        return CompilationResult(...)

# src_py/model_builder/model_schema.py

class WebsiteModel(BaseModel):
    """Complete website MODEL."""

    def to_messagepack(self) -> bytes:
        """Serialize to MessagePack."""
        import msgpack
        return msgpack.packb(
            self.model_dump(),
            use_bin_type=True  # Use binary type for bytes
        )

    @classmethod
    def from_messagepack(cls, data: bytes) -> 'WebsiteModel':
        """Deserialize from MessagePack."""
        import msgpack
        return cls(**msgpack.unpackb(data, raw=False))

    def to_json(self) -> str:
        """Serialize to JSON (for debugging)."""
        return self.model_dump_json(indent=2)

    @classmethod
    def from_json(cls, data: str) -> 'WebsiteModel':
        """Deserialize from JSON."""
        return cls.model_validate_json(data)
```

### Usage

```bash
# Production build (MessagePack only)
astroforge compile config/tejl-agency/ output/model.msgpack

# Development build (both formats)
astroforge compile config/tejl-agency/ output/model --format both
# Generates: model.msgpack + model.json

# Debug mode (JSON only)
astroforge compile config/tejl-agency/ output/model.json --format json

# Inspect MODEL
astroforge model inspect output/model.msgpack
# (Converts to JSON internally for display)
```

### Framework Adapter Example (Astro)

```typescript
// frameworks/astro/src/loadModel.ts
import msgpack from 'msgpack-lite';
import fs from 'fs';

export function loadModel(modelPath: string): WebsiteModel {
  // Production: Load MessagePack
  if (modelPath.endsWith('.msgpack')) {
    const bytes = fs.readFileSync(modelPath);
    return msgpack.decode(bytes);
  }

  // Development: Load JSON
  if (modelPath.endsWith('.json')) {
    const json = fs.readFileSync(modelPath, 'utf-8');
    return JSON.parse(json);
  }

  throw new Error(`Unknown model format: ${modelPath}`);
}

// Usage in Astro pages
const model = loadModel('../output/model.msgpack');
const homePage = model.pages.find(p => p.id === 'home');
```

### Positive Consequences

*   **No Character Encoding Issues**: Binary format eliminates quote escaping, handles UTF-8/markdown perfectly
*   **Fast Compilation**: MessagePack serialization faster than JSON
*   **Compact Files**: 30-40% smaller than equivalent JSON
*   **Debuggable**: Can generate JSON version when needed
*   **Production Ready**: Battle-tested format with mature libraries
*   **Framework Agnostic**: Easy to consume in any language
*   **Future Proof**: Binary format can evolve without breaking backward compatibility

### Negative Consequences

*   **Not Human-Readable**: Cannot open `.msgpack` file in text editor
*   **Requires Library**: Frameworks need MessagePack library (minor overhead)
*   **Dual Format Complexity**: Need to maintain both serialization paths
*   **Learning Curve**: Developers unfamiliar with MessagePack need to learn
*   **Debugging Tools**: Need special tools to inspect MessagePack (but we provide JSON fallback)

## 5. Implementation Plan

### Phase 1: Model Schema (Week 1)
1. Define `WebsiteModel` Pydantic schema
2. Add `to_messagepack()` and `from_messagepack()` methods
3. Add `to_json()` and `from_json()` methods
4. Add comprehensive tests
   - Serialize/deserialize round-trip
   - UTF-8 characters (Cyrillic, Chinese, emoji)
   - Markdown content with quotes
   - Special characters

### Phase 2: Compiler Integration (Week 2)
1. Update `ModelCompiler.compile()`
   - Add `format` parameter
   - Support `msgpack`, `json`, `both`
2. Default to `msgpack` for production
3. CLI flag for format selection
4. Add output validation

### Phase 3: Framework Adapters (Week 3)
1. Install MessagePack libraries
   - Python: `msgpack` (already common)
   - JavaScript: `msgpack-lite` or `@msgpack/msgpack`
2. Update Astro adapter to load MessagePack
3. Add fallback to JSON if MessagePack fails
4. Test with large models (100+ pages)

### Phase 4: CLI Inspector (Week 4)
1. Create `astroforge model inspect` command
   - Auto-detects format (.msgpack or .json)
   - Converts MessagePack to JSON for display
   - Pretty-print JSON output
2. Add query capabilities
   - Extract specific pages
   - Filter by properties
   - Show statistics

### Phase 5: Documentation & Testing (Week 4)
1. Document MODEL format choice
2. Add encoding stress tests
   - All UTF-8 characters
   - Markdown with code blocks
   - Nested quotes and apostrophes
3. Performance benchmarks
   - JSON vs MessagePack speed
   - File size comparison
4. Migration guide for existing projects

## 6. Validation

**Success Criteria:**

1. **No Encoding Issues**
   - MODEL handles all UTF-8 characters
   - Markdown content preserved perfectly
   - No quote escaping errors
   - No data corruption

2. **Performance Targets**
   - MessagePack serialization: >2x faster than JSON
   - MessagePack file size: >30% smaller than JSON
   - Compilation time: <5s for 100+ pages

3. **Framework Integration**
   - Astro adapter loads MessagePack successfully
   - Next.js adapter (future) works
   - Hugo adapter (future) works

4. **Debuggability**
   - Can generate JSON version for inspection
   - CLI inspector shows readable output
   - Diff tools work with both formats

**Metrics to Monitor:**

- MODEL file sizes (msgpack vs json)
- Serialization/deserialization time
- Encoding issues reported (should be ZERO)
- Framework adapter load times

**Stress Tests:**

1. **UTF-8 Encoding Test**
   - Cyrillic: "Добро пожаловать в TEJL"
   - Chinese: "欢迎来到TEJL"
   - Emoji: "🚀 TEJL is awesome! 🎉"
   - Mixed: "Welcome 欢迎 Добро пожаловать 🌍"

2. **Markdown Content Test**
   ```markdown
   # Heading with "quotes" and 'apostrophes'

   Content with `code` and **bold** and _italic_.

   Code block:
   ```python
   print("Hello 'world' with \"quotes\"")
   ```

   Special chars: <>&"'`
   ```

3. **Large Model Test**
   - 100+ pages
   - 1000+ sections
   - 10000+ content items
   - Target: <5s compilation, <50MB file size

---

## References

- MessagePack Specification: https://msgpack.org/
- Python msgpack library: https://github.com/msgpack/msgpack-python
- JavaScript msgpack library: https://github.com/msgpack/msgpack-javascript
- Phase D Specification: `PROJECT-INTERNAL/MANAGEMENT/PHASE-D-SPECIFICATION.md`
- Implementation: Work Order WO-018 (D.3.1 - MODEL Schema Design)
- Related: ADR-010 (Config System Unification)

---

## Character Encoding Testing

**Test Cases:**

| Language | Test String | Expected Result |
|----------|-------------|-----------------|
| Slovenian | "Dobrodošli v TEJL" | Perfect preservation |
| English | "Welcome to TEJL with \"quotes\"" | No escaping issues |
| Russian | "Добро пожаловать в TEJL" | UTF-8 preserved |
| Chinese | "欢迎来到TEJL" | UTF-8 preserved |
| Emoji | "🚀 TEJL is awesome! 🎉" | UTF-8 preserved |
| Markdown | "# Heading\n\nContent with `code`" | Newlines preserved |
| Special | "<>&\"'`" | All chars preserved |

**All tests must pass with ZERO corruption using MessagePack.**

---

## Migration Path

**Existing Sites:**

1. No migration needed - MODELs are new output format
2. Frameworks update to load MessagePack
3. Development builds can use JSON for debugging
4. Production builds use MessagePack

**Rollout:**

- Week 1: MessagePack support in MODEL compiler
- Week 2: Astro adapter updated to load MessagePack
- Week 3: CLI inspector tool created
- Week 4: Full testing and documentation
- Week 5: Production deployment

**Backward Compatibility:**

Not applicable - MODELs are new in Phase D.
