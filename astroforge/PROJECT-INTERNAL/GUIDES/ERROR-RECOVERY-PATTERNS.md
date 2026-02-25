# Error Recovery Patterns

**Document Class:** 001-01/26-GUIDE
**Version:** 1.0
**Date:** 2026-02-04
**Phase:** C.5 - Error Handling Standardization
**Status:** Active

---

## Purpose

This document defines recoverable error patterns in the ASTROFORGE framework and specifies how to handle them gracefully. It serves as a reference for developers and AI assistants implementing error recovery logic.

---

## Error Classification

### 1. Recoverable Errors

Errors that can be handled gracefully without stopping execution.

| Error Type | Recovery Strategy | Example |
|------------|------------------|---------|
| `MissingTranslationError` | Use fallback language | Page missing 'hr' content → use 'en' content |
| `CollectionItemNotFoundError` | Skip item with warning | Blog post references missing author → skip rendering |
| `SchemaNotFoundError` | Use default schema type | Unknown schema type → fall back to 'Thing' |
| `URLGenerationError` | Generate safe default URL | Missing slug → use page_id as slug |
| `ValidationError` (non-critical) | Log warning and continue | Optional field validation fails → use default value |

### 2. Non-Recoverable Errors

Errors that require immediate termination.

| Error Type | Action | Example |
|------------|--------|---------|
| `ConfigLoadError` | Fail fast | Cannot read site_config.yaml → abort |
| `ConfigValidationError` | Fail fast | Required field missing → abort |
| `SlugConflictError` | Fail fast | Two pages have same slug → abort |
| `AtomicWriteError` | Rollback and fail | File write fails → restore backup |
| `RollbackError` | Critical failure | Rollback fails → manual intervention required |

### 3. Degradable Errors

Errors that allow partial functionality.

| Error Type | Degradation Strategy | Example |
|------------|---------------------|---------|
| `SchemaGenerationError` | Omit structured data | JSON-LD generation fails → render page without schema |
| `HrefLangError` | Omit hreflang tags | Hreflang generation fails → render page without alternates |
| `BackupError` | Warn and continue | Backup fails → continue write but log warning |

---

## Recovery Patterns

### Pattern 1: Fallback Chain

**Use Case:** When primary resource is unavailable, try alternatives.

```python
from src_py.logging_config import get_logger
from src_py.exceptions import MissingTranslationError

logger = get_logger(__name__)

def get_translated_content(page_id: str, lang_code: str, languages: list[str]) -> dict:
    """Get page content with fallback chain.

    Fallback order:
    1. Requested language
    2. Default language (first in list)
    3. Any available language

    Args:
        page_id: Page identifier
        lang_code: Requested language code
        languages: List of available language codes (first is default)

    Returns:
        Content dictionary

    Raises:
        MissingTranslationError: If no content available in any language
    """
    default_lang = languages[0]

    # Try requested language
    content = load_content(page_id, lang_code)
    if content:
        return content

    # Try default language
    if lang_code != default_lang:
        logger.warning(
            "Page '%s' missing content for language '%s', falling back to '%s'",
            page_id, lang_code, default_lang
        )
        content = load_content(page_id, default_lang)
        if content:
            return content

    # Try any available language
    for available_lang in languages:
        if available_lang not in (lang_code, default_lang):
            logger.warning(
                "Page '%s' missing content for '%s' and '%s', trying '%s'",
                page_id, lang_code, default_lang, available_lang
            )
            content = load_content(page_id, available_lang)
            if content:
                return content

    # No content available in any language
    raise MissingTranslationError(
        f"Page '{page_id}' has no content in any language: {languages}"
    )
```

### Pattern 2: Safe Default

**Use Case:** When data is missing, use safe defaults.

```python
from src_py.logging_config import get_logger
from src_py.exceptions import URLGenerationError

logger = get_logger(__name__)

def generate_page_slug(page_config: dict, page_id: str) -> str:
    """Generate page slug with safe default.

    Args:
        page_config: Page configuration dictionary
        page_id: Page identifier (used as fallback)

    Returns:
        Valid URL slug
    """
    slug = page_config.get("slug")

    if not slug or slug.strip() == "":
        logger.warning(
            "Page '%s' missing slug, using page_id as default",
            page_id
        )
        slug = page_id.replace("_", "-")  # Convert underscores to hyphens

    # Validate slug format
    if not slug.replace("-", "").replace("/", "").isalnum():
        logger.error(
            "Invalid slug format for page '%s': %s",
            page_id, slug
        )
        raise URLGenerationError(
            f"Invalid slug format: {slug}"
        )

    return slug
```

### Pattern 3: Skip with Warning

**Use Case:** When processing collections, skip invalid items.

```python
from src_py.logging_config import get_logger
from src_py.exceptions import CollectionItemNotFoundError

logger = get_logger(__name__)

def process_blog_posts(posts: list[dict], authors: dict) -> list[dict]:
    """Process blog posts, skipping those with missing authors.

    Args:
        posts: List of blog post configurations
        authors: Dictionary of author_slug -> author data

    Returns:
        List of valid processed posts
    """
    valid_posts = []
    skipped_count = 0

    for post in posts:
        author_slug = post.get("author_slug")

        if not author_slug:
            logger.warning(
                "Post '%s' missing author_slug, skipping",
                post.get("title", "unknown")
            )
            skipped_count += 1
            continue

        if author_slug not in authors:
            logger.warning(
                "Post '%s' references missing author '%s', skipping",
                post.get("title", "unknown"),
                author_slug
            )
            skipped_count += 1
            continue

        # Process valid post
        post["author"] = authors[author_slug]
        valid_posts.append(post)

    if skipped_count > 0:
        logger.info(
            "Processed %d posts, skipped %d with missing authors",
            len(valid_posts), skipped_count
        )

    return valid_posts
```

### Pattern 4: Retry with Backoff

**Use Case:** When external operations may fail transiently.

```python
import time
from src_py.logging_config import get_logger
from src_py.exceptions import FileSystemError

logger = get_logger(__name__)

def atomic_write_with_retry(
    file_path: Path,
    content: str,
    max_retries: int = 3,
    backoff_seconds: float = 0.5
) -> None:
    """Atomic file write with exponential backoff retry.

    Args:
        file_path: Target file path
        content: Content to write
        max_retries: Maximum number of retry attempts
        backoff_seconds: Initial backoff duration (doubles each retry)

    Raises:
        AtomicWriteError: If all retries fail
    """
    for attempt in range(max_retries):
        try:
            # Attempt atomic write
            temp_path = file_path.with_suffix(".tmp")
            temp_path.write_text(content, encoding="utf-8")
            temp_path.replace(file_path)

            logger.debug("Successfully wrote file: %s", file_path)
            return

        except OSError as e:
            wait_time = backoff_seconds * (2 ** attempt)

            if attempt < max_retries - 1:
                logger.warning(
                    "File write failed (attempt %d/%d), retrying in %.1fs: %s",
                    attempt + 1, max_retries, wait_time, e
                )
                time.sleep(wait_time)
            else:
                logger.error(
                    "File write failed after %d attempts: %s",
                    max_retries, file_path
                )
                raise AtomicWriteError(
                    f"Failed to write {file_path} after {max_retries} attempts"
                ) from e
```

### Pattern 5: Graceful Degradation

**Use Case:** When optional features fail, continue with core functionality.

```python
from src_py.logging_config import get_logger
from src_py.exceptions import SchemaGenerationError

logger = get_logger(__name__)

def generate_page_html(page_config: dict) -> str:
    """Generate page HTML with optional structured data.

    Args:
        page_config: Page configuration

    Returns:
        Complete HTML string
    """
    html_parts = []

    # Core HTML (required)
    html_parts.append(generate_head(page_config))
    html_parts.append(generate_body(page_config))

    # Structured data (optional - graceful degradation)
    try:
        json_ld = generate_json_ld_schema(page_config)
        html_parts.append(f'<script type="application/ld+json">{json_ld}</script>')
        logger.debug("Added structured data for page: %s", page_config["page_id"])
    except SchemaGenerationError as e:
        logger.warning(
            "Failed to generate structured data for page '%s', continuing without: %s",
            page_config["page_id"], e
        )
        # Continue without structured data

    return "\n".join(html_parts)
```

---

## Logging Best Practices

### Log Levels

| Level | When to Use | Example |
|-------|-------------|---------|
| `DEBUG` | Detailed diagnostic info | "Processing item 5/100" |
| `INFO` | Normal operation milestones | "Generated 50 pages successfully" |
| `WARNING` | Recoverable error occurred | "Missing author, using fallback" |
| `ERROR` | Non-recoverable error | "Config validation failed" |
| `CRITICAL` | System-level failure | "Database connection lost" |

### Structured Logging

Always use parameterized logging (not f-strings):

```python
# CORRECT
logger.info("Processing page: %s (language: %s)", page_id, lang_code)

# WRONG
logger.info(f"Processing page: {page_id} (language: {lang_code})")
```

**Rationale:** Parameterized logging is more efficient (string formatting only happens if log level is enabled) and enables better log analysis tools.

---

## Error Context

Always provide sufficient context in error messages:

### Minimum Context Requirements

| Error Type | Required Context | Example |
|------------|------------------|---------|
| Config errors | File path, field name | "Invalid value for 'slug' in config/site.yaml" |
| URL errors | Page ID, language, slug | "Slug conflict for page 'about' (en): '/about'" |
| Schema errors | Page ID, schema type | "Unknown schema type 'Foobar' for page 'home'" |
| File errors | Full file path, operation | "Failed to write backup: /path/to/file.yaml" |

### Error Message Format

```python
from src_py.exceptions import format_exception_message

# Good: Structured context
raise ConfigValidationError(
    format_exception_message(
        "Page configuration validation failed",
        {
            "page_id": page_id,
            "file": config_path,
            "missing_fields": missing_fields
        }
    )
)

# Output: "Page configuration validation failed: page_id='about', file='config/pages/about.yaml', missing_fields=['slug', 'seo']"
```

---

## Testing Error Recovery

All error recovery patterns must be tested:

```python
import pytest
from src_py.exceptions import MissingTranslationError

def test_fallback_chain_uses_default_language():
    """Test that fallback chain uses default language when requested language missing."""
    # Missing 'hr', should fall back to 'en'
    content = get_translated_content(
        page_id="about",
        lang_code="hr",
        languages=["en", "hr"]
    )
    assert content["language"] == "en"

def test_fallback_chain_raises_when_no_content():
    """Test that fallback chain raises error when no content available."""
    with pytest.raises(MissingTranslationError):
        get_translated_content(
            page_id="nonexistent",
            lang_code="hr",
            languages=["en", "hr"]
        )
```

---

## Related Documents

- **PROJECT-INTERNAL/GUIDES/PYTHON-ENTERPRISE-CODE-DOCTRINE.md** - Article 5: Error Handling Doctrine
- **PROJECT-INTERNAL/GUIDES/PYTHON-STYLE-GUIDE.md** - Section 3: Error Handling
- **src_py/exceptions.py** - Complete exception hierarchy
- **src_py/logging_config.py** - Logging infrastructure

---

**Compiled by:** AI Assistant, Phase C.5 Implementation
**Approved by:** TEJL Development Team
**Next Review:** After Phase C.10 completion
