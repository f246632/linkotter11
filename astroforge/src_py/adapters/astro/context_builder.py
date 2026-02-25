"""Pure context-building functions for the Astro framework adapter.

This module provides stateless helper functions that transform WebsiteModel
data structures into Jinja2 template context dictionaries. All functions are
pure (no side effects) to simplify testing and composition.

Functions are grouped into two tiers:
    - ``build_site_context``: Shared context for config/component templates.
    - ``build_page_context``: Per-page, per-language context for page templates.

Private helpers (prefixed with ``_``) extract specific fields from the
head metadata structures.
"""

from __future__ import annotations

import json
from typing import Any

from src_py.model_builder.model_schema import ResolvedPage, WebsiteModel

# =============================================================================
# PRIVATE HELPERS
# =============================================================================


def _extract_meta_description(meta: list[dict[str, str]], lang_code: str) -> str:
    """Extract the meta description for a specific language.

    Searches the meta list for an entry with ``name == "description"``
    and ``lang == lang_code``.

    Args:
        meta: List of meta tag dicts (each has ``name``, ``content``,
            and optionally ``lang`` keys).
        lang_code: ISO 639-1 language code to match (e.g. ``"en"``).

    Returns:
        The description string, or an empty string if not found.
    """
    for tag in meta:
        if tag.get("name") == "description" and tag.get("lang") == lang_code:
            return tag.get("content", "")
    return ""


def _extract_no_index(meta: list[dict[str, str]]) -> bool:
    """Check whether the page has a ``noindex`` robots meta tag.

    Args:
        meta: List of meta tag dicts.

    Returns:
        ``True`` if a robots tag containing ``noindex`` is found.
    """
    for tag in meta:
        if tag.get("name") == "robots" and "noindex" in tag.get("content", ""):
            return True
    return False


def _resolve_error_refs(value: Any) -> Any:
    """Recursively replace unresolved reference dicts with their original string.

    The model resolver emits ``{"_error": "...", "_ref": "original"}`` for any
    reference it cannot resolve.  Templates receive raw section data which may
    contain these error dicts in place of expected strings (e.g. a ``category``
    field that referenced a non-existent collection item).

    This helper walks the data tree and replaces every such dict with just the
    ``_ref`` string so templates can safely call string methods on the values.

    Args:
        value: Any data value — dict, list, str, or scalar.

    Returns:
        The same structure with all error reference dicts replaced by strings.
    """
    if isinstance(value, dict):
        if "_error" in value and "_ref" in value:
            return str(value["_ref"])
        return {k: _resolve_error_refs(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_error_refs(item) for item in value]
    return value


def _get_x_default_href(hreflang: list[dict[str, str]], default_language: str) -> str:
    """Get the ``x-default`` alternate URL from a hreflang list.

    First checks for an explicit ``x-default`` entry; if none is found,
    falls back to the URL for ``default_language``.

    Args:
        hreflang: List of hreflang dicts, each with ``"lang"`` and ``"url"`` keys.
        default_language: ISO 639-1 code of the site's default language.

    Returns:
        The x-default URL string, or an empty string if neither is found.
    """
    for entry in hreflang:
        if entry.get("lang") == "x-default":
            return entry.get("url", "")
    for entry in hreflang:
        if entry.get("lang") == default_language:
            return entry.get("url", "")
    return ""


# =============================================================================
# PUBLIC CONTEXT BUILDERS
# =============================================================================


def build_site_context(model: WebsiteModel) -> dict[str, Any]:
    """Build the Jinja2 context shared across all site-level templates.

    This context is used for config files (``astro.config.mjs``,
    ``package.json``, etc.) and for layout/component templates that
    need site-wide data.

    Args:
        model: The compiled WebsiteModel.

    Returns:
        A dictionary suitable for passing to ``jinja2.Template.render(**ctx)``.

    Example:
        >>> ctx = build_site_context(model)
        >>> ctx["project_name"]
        'my-site'
        >>> ctx["languages"]
        ['en', 'sl']
    """
    return {
        "site_config": model.site,
        "project_name": model.site.get("project_name", "astroforge-site"),
        "languages": model.meta.languages,
        "default_language": model.meta.default_language,
        "site_domain": model.site.get("site_domain", "https://example.com"),
    }


def build_page_context(
    model: WebsiteModel,
    page: ResolvedPage,
    lang_code: str,
) -> dict[str, Any]:
    """Build the Jinja2 context for a single page in a specific language.

    Merges the site-level context with page-specific data (title, description,
    canonical URL, hreflang alternates, sections, JSON-LD, OG/Twitter tags,
    navigation, and breadcrumbs).

    Args:
        model: The compiled WebsiteModel (for site-wide context).
        page: The fully-resolved page to render.
        lang_code: The ISO 639-1 language code for this rendering pass.

    Returns:
        A dictionary suitable for passing to ``jinja2.Template.render(**ctx)``.

    Example:
        >>> ctx = build_page_context(model, page, "en")
        >>> ctx["title"]
        'About Us'
        >>> ctx["current_locale"]
        'en'
    """
    site_ctx = build_site_context(model)

    # Build the section list with consistent shape for templates.
    # ResolvedSection has no top-level ``id``; the section identifier lives
    # inside ``data`` (where the YAML section id field is stored).
    # Apply _resolve_error_refs so unresolved reference dicts become strings.
    sections: list[dict[str, Any]] = [
        {
            "type": section.type,
            "id": section.data.get("id", section.type),
            "content": _resolve_error_refs(section.data),
            "schema_jsonld": section.schema_jsonld,
        }
        for section in page.sections
    ]

    # Serialize JSON-LD to a string for direct embedding in <script> tags.
    json_ld_str = json.dumps(page.head.jsonld) if page.head.jsonld else "{}"

    # Extract OG and Twitter fields for the current language.
    og_data: dict[str, str] = page.head.og.get(lang_code, {})
    twitter_data: dict[str, str] = page.head.twitter.get(lang_code, {})

    # Sections formatted as {type, id, props} for the Astro componentMap pattern.
    sections_data: list[dict[str, Any]] = [
        {
            "type": s.type,
            "id": s.data.get("id", s.type),
            "props": _resolve_error_refs(s.data),
        }
        for s in page.sections
    ]

    title = page.head.title.get(lang_code, "")
    description = _extract_meta_description(page.head.meta, lang_code)
    no_index = _extract_no_index(page.head.meta)

    return {
        # Site-wide fields (merged in for convenience)
        **site_ctx,
        # Page-specific fields (lowercase — used by layout/component templates)
        "current_locale": lang_code,
        "title": title,
        "description": description,
        "canonical_url": page.url.canonical,
        "alternate_links": page.url.hreflang,
        "x_default_href": _get_x_default_href(page.url.hreflang, model.meta.default_language),
        "no_index": no_index,
        "sections": sections,
        "json_ld": json_ld_str,
        # Open Graph tags (lang-specific)
        "og_title": og_data.get("og:title", ""),
        "og_description": og_data.get("og:description", ""),
        "og_image": og_data.get("og:image", ""),
        "og_type": og_data.get("og:type", "website"),
        # Twitter Card tags (lang-specific)
        "twitter_title": twitter_data.get("twitter:title", ""),
        "twitter_description": twitter_data.get("twitter:description", ""),
        "twitter_card": twitter_data.get("twitter:card", "summary_large_image"),
        "twitter_image": twitter_data.get("twitter:image", ""),
        # Navigation and breadcrumbs
        "navigation": page.navigation,
        "breadcrumbs": page.breadcrumbs,
        # Page identity
        "page_id": page.id,
        "page_type": page.type,
        # Collection support (None for regular pages)
        "collection_items": page.collection_items,
        "collection_metadata": page.collection_metadata,
        # ---------------------------------------------------------------
        # UPPERCASE aliases — consumed by generic-page.astro.j2 template
        # which uses Jinja2 {{ UPPERCASE_VAR }} convention inherited from
        # ASTROFORGE-FRAMEWORK.
        # ---------------------------------------------------------------
        "PAGE_ID": page.id,
        "CURRENT_LANG_CODE": lang_code,
        "IS_CONVERSION_PAGE": page.collection_metadata is None and False,
        "NO_INDEX": no_index,
        "PAGE_SEO_TITLE": title,
        "PAGE_SEO_META_DESCRIPTION": description,
        "JSON_LD_SCRIPT_CONTENT": json_ld_str,
        "SECTIONS_DATA": sections_data,
        "RELATED_PAGES": [],
    }


def path_to_slug(url_path: str) -> str:
    """Convert a URL path string to an Astro page filename stem.

    Strips leading and trailing slashes and returns the bare path segment.
    A root path (``"/"`` or ``""``) returns ``"index"``. Sub-paths (e.g.
    ``"/blog/my-post/"``) are flattened with ``"--"`` so they remain within
    the flat ``src/pages/{lang}/`` directory without requiring subdirectories.

    Args:
        url_path: Relative URL path string, e.g. ``"/about/"`` or ``"/"``.

    Returns:
        A safe filename stem, e.g. ``"about"``, ``"index"``, or
        ``"blog--my-post"``.

    Example:
        >>> path_to_slug("/about/")
        'about'
        >>> path_to_slug("/")
        'index'
        >>> path_to_slug("/blog/seo-tips/")
        'blog--seo-tips'
    """
    stripped = url_path.strip("/")
    if not stripped:
        return "index"
    return stripped.replace("/", "--")
