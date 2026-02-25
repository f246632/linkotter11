# MODEL Inspector CLI Guide

**Version**: 2.1.0
**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)

---

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Commands](#commands)
5. [Filter Expressions](#filter-expressions)
6. [Output Formats](#output-formats)
7. [Common Workflows](#common-workflows)
8. [CI/CD Integration](#cicd-integration)

---

## Introduction

The **MODEL Inspector CLI** (`astroforge-model`) is a command-line tool for querying, inspecting, and comparing compiled WebsiteModel files. It provides a fast, efficient way to:

- **Inspect** MODEL structure and content
- **Query** pages with filter expressions
- **Compare** MODELs to detect changes
- **Validate** MODELs before deployment
- **Debug** compilation issues

### Why Use the CLI?

- **Fast**: Inspect MODELs without writing code
- **Versatile**: JSON, YAML, or Rich text output
- **CI/CD Ready**: Perfect for automated pipelines
- **Human-Friendly**: Beautiful terminal output with tables and colors
- **Scriptable**: Easy integration with shell scripts

---

## Installation

The CLI is installed as part of ASTROFORGE's Python package.

### Prerequisites

- Python 3.14+
- Poetry package manager
- ASTROFORGE project

### Setup

```bash
# Install dependencies
poetry install

# Verify installation
poetry run python -m src_py.cli.model_inspector --help
```

**Expected Output:**

```
Usage: model_inspector [OPTIONS] COMMAND [ARGS]...

  ASTROFORGE MODEL Inspector - Query and analyze compiled website MODELs.

Commands:
  diff     Compare two MODEL files.
  inspect  Inspect a compiled MODEL file.
  query    Query pages in a MODEL file.
```

---

## Quick Start

### Inspect a MODEL

```bash
# Show MODEL summary
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack
```

**Output:**

```
📊 MODEL Statistics
├─ Total Pages: 15
├─ Languages: en, hr
├─ Default Language: en
├─ Generated At: 2026-02-11 20:30:00
├─ Generator Version: 2.1.0
├─ Page Types:
│  ├─ regular: 12
│  └─ collection: 3
└─ Total Sections: 45
```

### Query Pages

```bash
# Find all collection pages
poetry run python -m src_py.cli.model_inspector query output/model.msgpack --filter "type=collection"
```

**Output:**

```
Query: type=collection
Results: 3 pages

  • blog (collection)
  • services (collection)
  • team (collection)
```

### Compare MODELs

```bash
# Compare two MODELs
poetry run python -m src_py.cli.model_inspector diff old.msgpack new.msgpack
```

**Output:**

```
MODEL Diff Summary
==================

Total Changes: 5 pages

Added Pages (2):
  • new-service (regular)
  • pricing (regular)

Modified Pages (3):
  • home (regular)
    - URL changed: /home/ → /
    - Head changed: title updated
    - Content changed: 2 sections modified
  • about (regular)
    - Content changed: 1 section modified
  • blog (collection)
    - Content changed: 3 new items added

Removed Pages (0):

Unchanged: 10 pages
```

---

## Commands

### `inspect` - Inspect MODEL Files

Show MODEL summary, page details, or statistics.

#### Basic Usage

```bash
# Default: Show statistics
poetry run python -m src_py.cli.model_inspector inspect <file>
```

#### Options

| Option | Description | Example |
|--------|-------------|---------|
| `--page <id>` | Show specific page details | `--page home` |
| `--list-pages` | List all page IDs | `--list-pages` |
| `--navigation` | Extract navigation structure | `--navigation` |
| `--schema-types` | List Schema.org types used | `--schema-types` |
| `--stats` | Show MODEL statistics | `--stats` |
| `--format` | Output format (json/text/yaml) | `--format json` |

#### Examples

```bash
# Show specific page
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --page home

# List all pages
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --list-pages

# Show Schema.org types
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --schema-types

# JSON output
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --stats --format json
```

**Page Detail Output:**

```
Page: home
Type: regular

URLs:
  [en] /
  [hr] /

Head Tags:
  [en] Title: Welcome to TEJL
  [hr] Title: Dobrodošli u TEJL

Sections: 5 total
  1. hero
  2. features
  3. testimonials
  4. cta
  5. footer

Breadcrumbs: 0 items
```

### `query` - Filter Pages

Query pages using filter expressions.

#### Basic Usage

```bash
poetry run python -m src_py.cli.model_inspector query <file> --filter "<expression>"
```

#### Examples

```bash
# Find collection pages
poetry run python -m src_py.cli.model_inspector query output/model.msgpack --filter "type=collection"

# Find pages with breadcrumbs
poetry run python -m src_py.cli.model_inspector query output/model.msgpack --filter "has_breadcrumbs"

# Find pages with Croatian language
poetry run python -m src_py.cli.model_inspector query output/model.msgpack --filter "language=hr"

# JSON output
poetry run python -m src_py.cli.model_inspector query output/model.msgpack --filter "type=regular" --format json
```

### `diff` - Compare MODELs

Compare two MODEL files and show changes.

#### Basic Usage

```bash
poetry run python -m src_py.cli.model_inspector diff <old_model> <new_model>
```

#### Options

| Option | Description | Example |
|--------|-------------|---------|
| `--format` | Output format (json/text) | `--format json` |
| `--output <file>` | Save diff to file | `--output diff.txt` |

#### Examples

```bash
# Basic diff
poetry run python -m src_py.cli.model_inspector diff old.msgpack new.msgpack

# JSON diff
poetry run python -m src_py.cli.model_inspector diff old.msgpack new.msgpack --format json

# Save to file
poetry run python -m src_py.cli.model_inspector diff old.msgpack new.msgpack --output diff-report.txt
```

---

## Filter Expressions

Filter expressions allow you to query pages based on criteria.

### Syntax

| Expression | Matches | Example |
|------------|---------|---------|
| `type=<value>` | Pages with specific type | `type=collection` |
| `has_<field>` | Pages with non-empty field | `has_breadcrumbs` |
| `language=<code>` | Pages with language | `language=hr` |

### Examples

```bash
# Regular pages only
poetry run python -m src_py.cli.model_inspector query model.msgpack --filter "type=regular"

# Pages with breadcrumbs
poetry run python -m src_py.cli.model_inspector query model.msgpack --filter "has_breadcrumbs"

# Pages with navigation
poetry run python -m src_py.cli.model_inspector query model.msgpack --filter "has_navigation"

# Pages in Croatian
poetry run python -m src_py.cli.model_inspector query model.msgpack --filter "language=hr"
```

### Truth Table for `has_<field>`

The `has_<field>` filter checks for **truthy** values (non-empty collections, non-None, non-False).

| Field Value | `has_<field>` Matches? |
|-------------|----------------------|
| `[]` (empty list) | ❌ No |
| `[item]` (non-empty list) | ✅ Yes |
| `{}` (empty dict) | ❌ No |
| `{"key": "val"}` (non-empty dict) | ✅ Yes |
| `None` | ❌ No |
| `""` (empty string) | ❌ No |
| `"text"` (non-empty string) | ✅ Yes |
| `False` | ❌ No |
| `True` | ✅ Yes |
| `0` | ❌ No |
| `42` | ✅ Yes |

---

## Output Formats

The CLI supports three output formats.

### 1. Text (Default)

**Human-readable with Rich formatting:**
- Tables for page lists
- Trees for statistics
- Colors for emphasis
- Emoji for visual cues

```bash
poetry run python -m src_py.cli.model_inspector inspect model.msgpack --format text
```

### 2. JSON

**Machine-readable structured output:**
- Perfect for parsing with jq
- CI/CD integration
- Scripting and automation

```bash
poetry run python -m src_py.cli.model_inspector inspect model.msgpack --format json > stats.json
```

**Example JSON Output:**

```json
{
  "total_pages": 15,
  "languages": ["en", "hr"],
  "default_language": "en",
  "generated_at": "2026-02-11T20:30:00Z",
  "generator_version": "2.1.0",
  "page_types": {
    "regular": 12,
    "collection": 3
  },
  "total_sections": 45
}
```

### 3. YAML

**Human-readable structured output:**
- Easier to read than JSON
- Preserves structure
- Great for documentation

```bash
poetry run python -m src_py.cli.model_inspector inspect model.msgpack --format yaml
```

---

## Common Workflows

### Pre-Deployment Validation

```bash
#!/bin/bash
# validate-model.sh

# Compile MODEL
poetry run python scripts/compile_model.py

# Validate structure
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --stats

# Check for required pages
PAGES=$(poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --list-pages --format json)

if ! echo "$PAGES" | jq -e '.[] | select(.id == "home")' > /dev/null; then
  echo "❌ Error: Home page missing"
  exit 1
fi

echo "✓ Validation passed"
```

### Change Detection

```bash
#!/bin/bash
# detect-changes.sh

# Compare with previous MODEL
poetry run python -m src_py.cli.model_inspector diff \
  output/model-previous.msgpack \
  output/model-current.msgpack \
  --format json \
  > diff-report.json

# Parse changes
CHANGED=$(jq '.summary.changed_pages' diff-report.json)
ADDED=$(jq '.summary.added_pages' diff-report.json)
REMOVED=$(jq '.summary.removed_pages' diff-report.json)

echo "Changed: $CHANGED | Added: $ADDED | Removed: $REMOVED"

# Fail if unexpected changes
if [ "$REMOVED" -gt 0 ]; then
  echo "❌ Error: Pages removed (unexpected)"
  exit 1
fi
```

### Debug Compilation Issues

```bash
# 1. Compile MODEL
poetry run python scripts/compile_model.py

# 2. Check for missing data
poetry run python -m src_py.cli.model_inspector query output/model.msgpack --filter "has_breadcrumbs"

# 3. Inspect specific page
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --page about

# 4. Check Schema.org types
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --schema-types
```

### Extract Page URLs

```bash
# Extract all URLs for sitemap verification
poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --list-pages --format json | \
  jq -r '.[] | .id' | \
  while read page_id; do
    poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --page "$page_id" --format json | \
      jq -r '.urls | to_entries[] | "\(.key): \(.value)"'
  done
```

---

## CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/validate-model.yml
name: Validate MODEL

on:
  push:
    branches: [main, develop]
  pull_request:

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

      - name: Inspect MODEL
        run: |
          poetry run python -m src_py.cli.model_inspector inspect \
            output/model.msgpack --stats

      - name: Validate required pages
        run: |
          PAGES=$(poetry run python -m src_py.cli.model_inspector inspect \
            output/model.msgpack --list-pages --format json)

          echo "$PAGES" | jq -e '.[] | select(.id == "home")' || exit 1
          echo "$PAGES" | jq -e '.[] | select(.id == "about")' || exit 1

          echo "✓ All required pages present"

      - name: Check Schema.org types
        run: |
          TYPES=$(poetry run python -m src_py.cli.model_inspector inspect \
            output/model.msgpack --schema-types --format json)

          echo "$TYPES" | jq -e '. | contains(["WebPage"])' || exit 1

          echo "✓ Schema.org validation passed"
```

### GitLab CI

```yaml
# .gitlab-ci.yml
validate-model:
  stage: test
  image: python:3.14
  before_script:
    - pip install poetry
    - poetry install
  script:
    - poetry run python scripts/compile_model.py
    - poetry run python -m src_py.cli.model_inspector inspect output/model.msgpack --stats
    - poetry run python scripts/validate_model.py
  artifacts:
    paths:
      - output/model.msgpack
    expire_in: 1 week
```

---

## See Also

- **[MODEL Compiler Guide](MODEL-COMPILER-GUIDE.md)** - Compilation workflow
- **[MODEL Schema Reference](MODEL-SCHEMA-REFERENCE.md)** - WebsiteModel structure
- **[Sphinx API Documentation](../../docs/_build/html/api/src_py.cli.html)** - Complete API reference
- **[WO-030: MODEL Inspector CLI](../WORK-ORDERS/WO-030-phase-d4.2-model-inspector-cli.md)** - Implementation details

---

**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)
**Status**: Complete
