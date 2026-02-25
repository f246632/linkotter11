# MODEL Compiler User Guide

**Version**: 2.1.0
**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)

---

## Table of Contents

1. [Introduction](#introduction)
2. [What is a MODEL?](#what-is-a-model)
3. [Architecture Overview](#architecture-overview)
4. [Getting Started](#getting-started)
5. [Compilation Workflow](#compilation-workflow)
6. [Output Formats](#output-formats)
7. [Advanced Usage](#advanced-usage)
8. [Troubleshooting](#troubleshooting)
9. [API Reference](#api-reference)

---

## Introduction

The **MODEL Compiler** is ASTROFORGE's core system for transforming YAML configuration files into fully-resolved, framework-agnostic **WebsiteModel** instances (MODELs). These MODELs serve as an intermediate representation that can be consumed by any frontend framework (Astro, Next.js, Hugo, etc.).

### Why Use MODELs?

- **Framework Independence**: Write configs once, use with any framework
- **Complete Resolution**: All references, URLs, and translations resolved upfront
- **Validation**: Comprehensive integrity checks before deployment
- **Tooling**: CLI tools for inspection, comparison, and debugging
- **Performance**: Pre-computed data eliminates runtime resolution overhead
- **Type Safety**: Pydantic v2 models ensure data integrity

---

## What is a MODEL?

A **MODEL** (WebsiteModel) is a complete, fully-resolved representation of a website that contains:

```python
WebsiteModel(
    meta=ModelMeta(
        generated_at=datetime.now(UTC),
        generator_version="2.1.0",
        source_config="tejl-agency",
        model_schema_version="1.0.0",
        languages=["en", "hr"],
        default_language="en"
    ),
    site={
        "brand": {"name": "TEJL", ...},
        "navigation": {...},
        "footer": {...},
        "schema": {...}
    },
    pages=[
        ResolvedPage(
            id="home",
            type="regular",
            url=ResolvedURL(
                path={"en": "/", "hr": "/"},
                canonical="https://tejl.hr/",
                hreflang=[...]
            ),
            head=ResolvedHead(
                title={"en": "Home", "hr": "Početna"},
                meta=[...],
                jsonld={...},
                ...
            ),
            sections=[...],
            breadcrumbs=[...],
            navigation={...}
        ),
        ...
    ],
    global_data={...}
)
```

**Key Characteristics:**

- **No References**: All `$ref` pointers fully expanded
- **Multilingual**: All text in `dict[str, str]` format
- **Complete URLs**: Canonical, hreflang, and per-language paths
- **SEO-Ready**: Meta tags, JSON-LD, OpenGraph, Twitter Cards
- **Asset-Tracked**: Complete manifest of images, fonts, etc.

---

## Architecture Overview

### Compilation Pipeline

```
┌─────────────────┐
│ YAML Configs    │  config/site_config.yaml
│ (Source)        │  config/pages/*.yaml
└────────┬────────┘  config/pages/*-colllection/*.yaml
         │
         ▼
┌─────────────────┐
│ Config Loader   │  Recursively load all configs
└────────┬────────┘  Validate with Pydantic models
         │
         ▼
┌─────────────────┐
│ Resolution      │  • URL resolution (multilingual)
│ Engine          │  • Reference expansion (deep)
└────────┬────────┘  • JSON-LD generation
         │           • Head tag generation
         │           • Breadcrumb generation
         │           • Navigation resolution
         ▼
┌─────────────────┐
│ Asset Manifest  │  Scan for images, fonts
│ Builder         │  Build asset registry
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Sitemap         │  Generate per-language sitemaps
│ Generator       │  Filter noindex pages
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ WebsiteModel    │  Complete MODEL instance
│ Assembly        │  All data resolved and validated
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Serialization   │  • JSON (development)
│ & Output        │  • MessagePack (production)
└─────────────────┘  • Compression & UTF-8 perfect
```

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| **ModelSchema** | Pydantic models for WebsiteModel structure | `src_py/model_builder/model_schema.py` |
| **ResolutionEngine** | Resolve URLs, references, head tags, navigation | `src_py/model_builder/resolver.py` |
| **ModelCompiler** | Main compilation pipeline orchestrator | `src_py/model_builder/compiler.py` |
| **ModelValidator** | Integrity checks (URLs, references, translations) | `src_py/model_builder/validators.py` |
| **ModelDiff** | Compare MODELs for change detection | `src_py/model_builder/diff.py` |

---

## Getting Started

### Prerequisites

- Python 3.14+
- Poetry package manager
- ASTROFORGE project structure
- Valid YAML configuration files

### Installation

```bash
# Install dependencies
poetry install

# Verify installation
poetry run python -c "from src_py.model_builder.compiler import ModelCompiler; print('✓ MODEL Compiler ready')"
```

### Your First Compilation

```bash
# Navigate to project root
cd /path/to/astroforge

# Compile using Poetry
poetry run python -c "
from pathlib import Path
from src_py.model_builder.compiler import ModelCompiler

compiler = ModelCompiler(
    config_dir=Path('config/tejl-agency'),
    output_dir=Path('output')
)

model = compiler.compile(output_format='json')
print(f'✓ Compiled {len(model.pages)} pages')
"
```

**Expected Output:**

```
✓ Compiled 15 pages
Output written to: output/tejl-agency.model.json (2.4 MB)
```

---

## Compilation Workflow

### Step-by-Step Process

#### 1. Load Configuration Files

```python
from pathlib import Path
from src_py.model_builder.compiler import ModelCompiler

compiler = ModelCompiler(
    config_dir=Path("config/my-site"),
    output_dir=Path("output")
)
```

The compiler automatically:
- Loads `site_config.yaml` (site metadata, brand, schema)
- Recursively discovers all page configs in `pages/`
- Loads collection items from `pages/*-colllection/` folders
- Validates all configs with Pydantic models

#### 2. Initialize Resolution Engine

```python
# Happens automatically inside compile()
# Creates indexes for O(1) lookups:
# - page_index: page_id → page
# - url_cache: url → page_id (per language)
# - jsonld_cache: Schema.org type mappings
```

#### 3. Resolve All Pages

For each page, the engine resolves:

**URLs:**
- Multilingual paths (e.g., `/about/` → `/o-nama/`)
- Canonical URL with proper protocol
- Hreflang tags for all languages
- URL flattening for collections (ADR-005)

**Head Tags:**
- Title (per language)
- Meta descriptions (per language)
- OpenGraph tags
- Twitter Card tags
- JSON-LD structured data (Schema.org)

**Sections:**
- Deep reference expansion (`$ref` → actual data)
- Recursive resolution for nested structures
- Collection item resolution

**Navigation:**
- Per-page navigation structure
- Mega menu resolution
- Per-route overrides (pattern matching)
- Multilingual labels

**Breadcrumbs:**
- Virtual hierarchy (ADR-005)
- Logical structure preserved
- Multilingual labels

#### 4. Build Asset Manifest

```python
# Scans directories for assets
asset_manifest = {
    "images": [
        {"path": "assets/images/logo.svg", "type": "image/svg+xml"},
        {"path": "assets/images/hero.jpg", "type": "image/jpeg"}
    ],
    "fonts": [
        {"path": "assets/fonts/inter.woff2", "type": "font/woff2"}
    ]
}
```

#### 5. Generate Sitemaps

```python
# Per-language sitemaps
sitemaps = {
    "en": [
        {"url": "https://example.com/", "priority": 1.0},
        {"url": "https://example.com/about/", "priority": 0.8}
    ],
    "hr": [
        {"url": "https://example.hr/", "priority": 1.0},
        {"url": "https://example.hr/o-nama/", "priority": 0.8}
    ]
}
```

**Features:**
- Per-language sitemaps (respects URL structure)
- Filters `noindex` pages automatically
- Configurable priority and changefreq
- Valid XML sitemap format

#### 6. Write Output

```python
# Compile to JSON (development)
model = compiler.compile(output_format="json")
# Output: output/my-site.model.json (human-readable, pretty-printed)

# Compile to MessagePack (production)
model = compiler.compile(output_format="msgpack")
# Output: output/my-site.model.msgpack (binary, 40% smaller)
```

---

## Output Formats

### JSON Format

**Purpose**: Development, debugging, human inspection
**Extension**: `.model.json`
**Encoding**: UTF-8, pretty-printed (2-space indent)

**Advantages:**
- Human-readable
- Easy to inspect with text editors
- Git-friendly diffs
- Direct consumption by JavaScript

**Disadvantages:**
- Larger file size (~2.5x vs MessagePack)
- Slower parsing

**Example:**

```json
{
  "meta": {
    "generated_at": "2026-02-11T20:30:00Z",
    "generator_version": "2.1.0",
    "source_config": "my-site",
    "model_schema_version": "1.0.0",
    "languages": ["en", "hr"],
    "default_language": "en"
  },
  "site": {
    "brand": {
      "name": "My Site"
    }
  },
  "pages": [...]
}
```

### MessagePack Format

**Purpose**: Production deployment
**Extension**: `.model.msgpack`
**Encoding**: Binary, compact

**Advantages:**
- 40-60% smaller than JSON
- Faster parsing (binary format)
- Perfect UTF-8 handling (Cyrillic, Chinese, emoji)
- Binary-safe (no encoding issues)

**Disadvantages:**
- Not human-readable
- Requires msgpack library to parse

**Size Comparison:**

| Site Size | JSON | MessagePack | Savings |
|-----------|------|-------------|---------|
| 10 pages | 450 KB | 180 KB | 60% |
| 50 pages | 2.1 MB | 950 KB | 55% |
| 100 pages | 4.3 MB | 1.9 MB | 56% |

**Usage:**

```python
import msgpack
from pathlib import Path

# Read MessagePack
with open("output/site.model.msgpack", "rb") as f:
    data = msgpack.unpackb(f.read(), raw=False)

# data is now a Python dict
print(data["meta"]["languages"])  # ['en', 'hr']
```

---

## Advanced Usage

### Incremental Compilation

Compile only changed pages to speed up development:

```python
compiler = ModelCompiler(
    config_dir=Path("config/my-site"),
    output_dir=Path("output")
)

# First compilation (full)
stats = compiler.compile(output_format="msgpack", incremental=True)
print(f"Compiled {stats.total_pages} pages in {stats.duration:.2f}s")

# Subsequent compilations (incremental)
# Only recompiles changed pages + affected dependents
stats = compiler.compile(output_format="msgpack", incremental=True)
print(f"Changed: {stats.pages_changed}/{stats.total_pages}")
```

**How It Works:**
- Stores SHA-256 hash of each config file in `.astroforge/model-cache/cache-index.json`
- Compares hashes on subsequent compilations
- Recompiles only if hash changed
- Automatically recompiles dependent pages (references)

**Performance:**
- Full compilation: 1-5 seconds (depending on site size)
- Incremental: 50-200ms (1-2 pages changed)

### Custom Validation

Add custom validation rules:

```python
from src_py.model_builder.validators import ModelValidator

# Load MODEL
model = compiler.compile(output_format="json")

# Create validator
validator = ModelValidator(model)

# Run validations
report = validator.validate()

# Custom checks
if report.has_errors():
    print("❌ Validation failed:")
    for issue in report.get_by_severity("ERROR"):
        print(f"  • {issue.category}: {issue.message}")
        print(f"    Page: {issue.page_id}, Field: {issue.field}")
else:
    print("✓ Validation passed")

# Export report
with open("validation-report.json", "w") as f:
    f.write(report.to_json())
```

### Integration with Build Tools

#### Justfile Integration

```justfile
# Compile MODEL
compile-model:
    poetry run python -c "
from pathlib import Path
from src_py.model_builder.compiler import ModelCompiler
compiler = ModelCompiler(
    config_dir=Path('config/my-site'),
    output_dir=Path('output')
)
model = compiler.compile(output_format='msgpack')
print(f'✓ Compiled {len(model.pages)} pages')
"

# Validate MODEL
validate-model:
    poetry run python -c "
from pathlib import Path
from src_py.model_builder.compiler import ModelCompiler
from src_py.model_builder.validators import ModelValidator
compiler = ModelCompiler(
    config_dir=Path('config/my-site'),
    output_dir=Path('output')
)
model = compiler.compile(output_format='json')
validator = ModelValidator(model)
report = validator.validate()
if report.has_errors():
    print('❌ Validation failed')
    exit(1)
print('✓ Validation passed')
"
```

#### CI/CD Integration

```yaml
# .github/workflows/validate-model.yml
name: Validate MODEL

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Install Poetry
        run: pipx install poetry

      - name: Install dependencies
        run: poetry install

      - name: Compile MODEL
        run: poetry run python scripts/compile_model.py

      - name: Validate MODEL
        run: poetry run python scripts/validate_model.py
```

---

## Troubleshooting

### Common Errors

#### 1. Validation Error: Hreflang Mismatch

**Error:**
```
ValidationError: Hreflang languages set() must match path languages {'en', 'hr'}
```

**Cause**: Page URL has `path` for multiple languages but missing `hreflang` array.

**Fix:**
```yaml
# pages/about.yaml
url:
  path:
    en: /about/
    hr: /o-nama/
  canonical: https://example.com/about/
  hreflang:  # ADD THIS
    - lang: en
      url: https://example.com/about/
    - lang: hr
      url: https://example.hr/o-nama/
```

#### 2. Broken Reference Error

**Error:**
```
ReferenceError: Reference $ref='#/sections/hero-1' not found in global_data
```

**Cause**: Section uses `$ref` pointing to non-existent key in `global_data`.

**Fix:**
```yaml
# site_config.yaml
global_data:
  sections:
    hero-1:  # Make sure this key exists
      type: hero
      data:
        title: "Welcome"
```

#### 3. Collection Items Not Found

**Error:**
```
CollectionError: Collection 'blog' expects items in 'pages/blog-colllection/' but folder not found
```

**Cause**: Collection page defined but no items folder (note: 3 L's in `-colllection`).

**Fix:**
```bash
# Create the folder (3 L's!)
mkdir config/my-site/pages/blog-colllection

# Add items
touch config/my-site/pages/blog-colllection/post-1.yaml
```

#### 4. Slug Conflict Error

**Error:**
```
SlugConflictError: URL slug 'about' conflicts:
  - Page 'about' (/about/)
  - Collection item 'services/about' (/about/)
```

**Cause**: ADR-005 URL flattening creates L1 conflict (both pages map to `/about/`).

**Fix**: Rename one of the slugs:
```yaml
# pages/services-colllection/about.yaml
slug: about-services  # Changed from 'about'
```

### Performance Issues

#### Slow Compilation (>10 seconds)

**Possible Causes:**
1. Large number of pages (>100)
2. Many references (deep nesting)
3. No incremental compilation

**Solutions:**
```python
# 1. Enable incremental compilation
model = compiler.compile(output_format="msgpack", incremental=True)

# 2. Profile compilation
import time
start = time.time()
model = compiler.compile(output_format="json")
print(f"Compilation took {time.time() - start:.2f}s")

# 3. Check cache hit rate
stats = compiler.compile(incremental=True)
print(f"Cache hits: {stats.cache_hits}/{stats.total_pages}")
```

#### High Memory Usage

**Cause**: Loading large MODEL into memory.

**Solution**: Use MessagePack streaming (future feature) or compile to JSON and parse incrementally.

---

## API Reference

### ModelCompiler

```python
from src_py.model_builder.compiler import ModelCompiler

compiler = ModelCompiler(
    config_dir: Path,      # Directory containing YAML configs
    output_dir: Path       # Directory for MODEL output
)
```

**Methods:**

- `compile(output_format="json", incremental=False) -> WebsiteModel`
  Compile configs to MODEL and write to file.

- `get_stats() -> CompilationStats`
  Get compilation statistics.

**Returns:**

- `WebsiteModel` - Complete MODEL instance
- Also writes to disk: `{output_dir}/{site_name}.model.{json|msgpack}`

### ResolutionEngine

```python
from src_py.model_builder.resolver import ResolutionEngine

engine = ResolutionEngine(
    site_config: dict,
    page_configs: dict[str, dict],
    languages: list[str],
    default_language: str
)
```

**Methods:**

- `resolve_all_pages() -> list[ResolvedPage]`
  Resolve all pages with full resolution pipeline.

- `resolve_page(page_config: dict) -> ResolvedPage`
  Resolve single page.

### ModelValidator

```python
from src_py.model_builder.validators import ModelValidator

validator = ModelValidator(model: WebsiteModel)
```

**Methods:**

- `validate() -> ValidationReport`
  Run all validation checks.

- `validate_category(category: str) -> list[ValidationIssue]`
  Run specific validation category.

**Categories:**

- `url_uniqueness` - Check for duplicate URLs (per language)
- `internal_references` - Check for broken links
- `translations` - Check for missing translations
- `schema_org` - Validate JSON-LD structure
- `assets` - Check for missing assets
- `navigation` - Validate navigation structure
- `sitemaps` - Validate sitemap consistency

---

## See Also

- **[MODEL Inspector CLI Guide](MODEL-CLI-GUIDE.md)** - Using the CLI tools
- **[MODEL Schema Reference](MODEL-SCHEMA-REFERENCE.md)** - WebsiteModel structure
- **[ADR-013: MODEL Architecture](../ARCHITECTURE/ADR-013-model-architecture.md)** - Design decisions
- **[Sphinx API Documentation](../../docs/_build/html/api/src_py.model_builder.html)** - Complete API reference

---

**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)
**Status**: Complete
