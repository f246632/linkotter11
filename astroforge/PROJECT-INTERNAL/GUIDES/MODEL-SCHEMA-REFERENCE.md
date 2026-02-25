# MODEL Schema Reference

**Version**: 2.1.0
**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)

---

## Overview

The **WebsiteModel** schema defines the complete structure of a compiled MODEL. This document provides a reference for all fields, types, and validation rules.

---

## WebsiteModel (Top-Level)

The root object representing the entire compiled website.

```python
WebsiteModel(
    meta: ModelMeta,
    site: dict[str, Any],
    pages: list[ResolvedPage],
    global_data: dict[str, Any]
)
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `meta` | `ModelMeta` | Yes | MODEL metadata (version, timestamp, languages) |
| `site` | `dict` | Yes | Site-wide configuration (brand, navigation, footer, schema) |
| `pages` | `list[ResolvedPage]` | Yes | All resolved pages (minimum 1 page) |
| `global_data` | `dict` | No | Shared data referenced by pages |

---

## ModelMeta

Metadata about the MODEL itself.

```python
ModelMeta(
    generated_at: datetime,
    generator_version: str,
    source_config: str,
    model_schema_version: str,
    languages: list[str],
    default_language: str
)
```

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `generated_at` | `datetime` | Compilation timestamp (UTC) | `2026-02-11T20:30:00Z` |
| `generator_version` | `str` | ASTROFORGE version | `"2.1.0"` |
| `source_config` | `str` | Config directory name | `"tejl-agency"` |
| `model_schema_version` | `str` | Schema version (semver) | `"1.0.0"` |
| `languages` | `list[str]` | All languages in site | `["en", "hr"]` |
| `default_language` | `str` | Primary language | `"en"` |

**Validation Rules:**
- `default_language` must be in `languages` list
- `model_schema_version` must follow semver format

---

## ResolvedPage

A fully-resolved page with all dependencies expanded.

```python
ResolvedPage(
    id: str,
    type: str,
    url: ResolvedURL,
    head: ResolvedHead,
    sections: list[ResolvedSection],
    breadcrumbs: list[dict],
    navigation: dict,
    # For collection pages only:
    collection_items: list[dict] = None
)
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `str` | Yes | Unique page identifier (slug) |
| `type` | `str` | Yes | Page type (`"regular"`, `"collection"`, etc.) |
| `url` | `ResolvedURL` | Yes | Complete URL data |
| `head` | `ResolvedHead` | Yes | Complete head tags |
| `sections` | `list[ResolvedSection]` | Yes | Page sections (can be empty) |
| `breadcrumbs` | `list[dict]` | Yes | Breadcrumb trail (can be empty) |
| `navigation` | `dict` | Yes | Navigation structure (can be empty) |
| `collection_items` | `list[dict]` | Conditional | Required if `type="collection"` |

**Validation Rules:**
- `id` must be unique across all pages
- `collection_items` required if `type="collection"`

---

## ResolvedURL

Complete URL information for a page.

```python
ResolvedURL(
    path: dict[str, str],
    canonical: str,
    hreflang: list[dict]
)
```

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `path` | `dict[str, str]` | URL paths per language | `{"en": "/about/", "hr": "/o-nama/"}` |
| `canonical` | `str` | Canonical URL with protocol | `"https://example.com/about/"` |
| `hreflang` | `list[dict]` | Hreflang tags | `[{"lang": "en", "url": "..."}]` |

**Validation Rules:**
- Languages in `path` must match languages in `hreflang`
- All languages in MODEL must have a path
- Canonical URL must be absolute (include protocol)

**Example:**

```python
ResolvedURL(
    path={
        "en": "/about/",
        "hr": "/o-nama/"
    },
    canonical="https://example.com/about/",
    hreflang=[
        {"lang": "en", "url": "https://example.com/about/"},
        {"lang": "hr", "url": "https://example.hr/o-nama/"}
    ]
)
```

---

## ResolvedHead

Complete head tags for a page (SEO, meta, structured data).

```python
ResolvedHead(
    title: dict[str, str],
    meta: list[dict],
    jsonld: dict,
    canonical: str,
    hreflang: list[dict],
    og: dict = None,
    twitter: dict = None
)
```

| Field | Type | Description |
|-------|------|-------------|
| `title` | `dict[str, str]` | Page titles per language |
| `meta` | `list[dict]` | Meta tags (name, content) |
| `jsonld` | `dict` | Schema.org JSON-LD structured data |
| `canonical` | `str` | Canonical URL |
| `hreflang` | `list[dict]` | Hreflang tags (same as URL) |
| `og` | `dict` (optional) | OpenGraph tags |
| `twitter` | `dict` (optional) | Twitter Card tags |

**Example:**

```python
ResolvedHead(
    title={
        "en": "About Us - TEJL",
        "hr": "O nama - TEJL"
    },
    meta=[
        {"name": "description", "content": {"en": "Learn about TEJL...", "hr": "Saznajte o TEJL..."}},
        {"name": "robots", "content": "index, follow"}
    ],
    jsonld={
        "@context": "https://schema.org",
        "@type": "AboutPage",
        "name": "About TEJL",
        "description": "Learn about our company"
    },
    canonical="https://tejl.hr/about/",
    hreflang=[...],
    og={
        "title": {"en": "About Us", "hr": "O nama"},
        "image": "https://tejl.hr/og-image.jpg"
    }
)
```

---

## ResolvedSection

A fully-resolved section with no references.

```python
ResolvedSection(
    type: str,
    data: dict[str, Any]
)
```

| Field | Type | Description |
|-------|------|-------------|
| `type` | `str` | Section type (`"hero"`, `"features"`, `"cta"`, etc.) |
| `data` | `dict` | Complete section data (all `$ref` expanded) |

**Key Principle**: No `$ref` pointers. All data is **inline and complete**.

**Example:**

```python
ResolvedSection(
    type="hero",
    data={
        "title": {
            "en": "Welcome to TEJL",
            "hr": "Dobrodošli u TEJL"
        },
        "subtitle": {
            "en": "Software development agency",
            "hr": "Agencija za razvoj softvera"
        },
        "image": "assets/images/hero.jpg",
        "cta": {
            "label": {"en": "Get Started", "hr": "Počnite"},
            "href": "/contact/"
        }
    }
)
```

---

## AssetManifest

Registry of all assets used in the site.

```python
AssetManifest(
    images: list[dict] = [],
    fonts: list[dict] = []
)
```

| Field | Type | Description |
|-------|------|-------------|
| `images` | `list[dict]` | Image assets (path, type) |
| `fonts` | `list[dict]` | Font assets (path, type) |

**Example:**

```python
AssetManifest(
    images=[
        {"path": "assets/images/logo.svg", "type": "image/svg+xml"},
        {"path": "assets/images/hero.jpg", "type": "image/jpeg"}
    ],
    fonts=[
        {"path": "assets/fonts/inter.woff2", "type": "font/woff2"}
    ]
)
```

---

## Serialization Formats

### JSON Format

```json
{
  "meta": {
    "generated_at": "2026-02-11T20:30:00Z",
    "generator_version": "2.1.0",
    "source_config": "tejl-agency",
    "model_schema_version": "1.0.0",
    "languages": ["en", "hr"],
    "default_language": "en"
  },
  "site": {
    "brand": {"name": "TEJL"},
    "navigation": {...},
    "footer": {...}
  },
  "pages": [...]
}
```

**Characteristics:**
- Human-readable
- UTF-8 encoded
- Pretty-printed (2-space indent)
- ~2.5x larger than MessagePack

### MessagePack Format

Binary format, not human-readable.

**Characteristics:**
- 40-60% smaller than JSON
- Faster parsing
- Perfect UTF-8 handling
- Binary-safe

**Size Comparison:**

| Site Size | JSON | MessagePack | Savings |
|-----------|------|-------------|---------|
| 10 pages | 450 KB | 180 KB | 60% |
| 50 pages | 2.1 MB | 950 KB | 55% |
| 100 pages | 4.3 MB | 1.9 MB | 56% |

---

## Validation Rules Summary

| Validation | Rule |
|------------|------|
| **Page IDs** | Must be unique across all pages |
| **Default Language** | Must be in languages list |
| **Hreflang** | Must match path languages exactly |
| **Collection Pages** | Must have collection_items field |
| **URLs** | Must be unique per language (no L1 conflicts) |
| **Canonical URLs** | Must be absolute with protocol |
| **Schema.org** | JSON-LD must have @type and @context |

---

## See Also

- **[MODEL Compiler Guide](MODEL-COMPILER-GUIDE.md)** - How to compile MODELs
- **[MODEL CLI Guide](MODEL-CLI-GUIDE.md)** - How to inspect MODELs
- **[Sphinx API Documentation](../../docs/_build/html/api/src_py.model_builder.html)** - Complete API reference
- **[ADR-013: MODEL Architecture](../ARCHITECTURE/ADR-013-model-architecture.md)** - Design decisions

---

**Last Updated**: 2026-02-11
**Work Order**: WO-031 (Phase D.4.3)
**Status**: Complete
