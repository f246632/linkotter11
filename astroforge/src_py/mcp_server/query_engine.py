"""
Query Engine - AI Introspection over Compiled WebsiteModel.

This module provides a high-performance query interface for AI assistants and
tools to introspect the structure and content of a compiled WebsiteModel. It
builds an in-memory index at construction time to enable O(1) lookups and
efficient structured queries.

Architecture
============

Two classes work together:

1. **SiteIndex** — pre-built inverted indexes over the WebsiteModel.
   Built once at initialisation; all data structures are immutable after that.

2. **QueryEngine** — high-level query methods that consume SiteIndex.
   Every public method returns plain Python dicts so callers never need to
   import Pydantic models.

Performance Contract
====================

- Index build: O(n) where n = total sections across all pages
- ``get_pages_summary()``: O(p) — number of pages
- ``get_page_sections()``: O(1) page lookup + O(s) section rendering
- ``get_pages_with_section_type()``: O(1)
- ``get_components_by_funnel()``: O(1)
- ``get_schema_types_used()``: O(1)
- ``search_content()``: O(n * q) where q = query length (substring scan)
- ``get_all_pages_jsonld()``: O(p) with O(1) per-page access

Usage Example
=============

::

    from src_py.model_builder.model_schema import WebsiteModel
    from src_py.mcp_server.query_engine import QueryEngine

    model: WebsiteModel = ...  # loaded from .msgpack or .json
    engine = QueryEngine.from_model(model)

    # List all pages
    pages = engine.get_pages_summary()

    # Find all pages that use a hero section
    page_ids = engine.get_pages_with_section_type("hero")

    # Full-text search
    results = engine.search_content("contact us")
"""

from __future__ import annotations

import logging
from typing import Any

from src_py.exceptions import MCPError
from src_py.model_builder.model_schema import ResolvedPage, ResolvedSection, WebsiteModel

# ---------------------------------------------------------------------------
# Module-level logger (never use print())
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Custom exception
# ---------------------------------------------------------------------------


class QueryEngineError(MCPError):
    """
    Raised when the QueryEngine cannot complete a query.

    This is a subclass of MCPError (which inherits from AstroforgeError)
    and is the only exception type raised by this module.

    Example:
        >>> try:
        ...     engine.get_page_sections("nonexistent")
        ... except QueryEngineError:
        ...     pass  # page simply not found
    """


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _extract_string_values(obj: Any, *, depth: int = 0, max_depth: int = 10) -> list[str]:
    """
    Recursively extract all string leaf values from a nested structure.

    Args:
        obj: Any Python object (dict, list, str, int, etc.)
        depth: Current recursion depth (used internally).
        max_depth: Maximum recursion depth to prevent runaway on deep nesting.

    Returns:
        Flat list of all string values found in the structure.

    Example:
        >>> _extract_string_values({"title": {"en": "Hello", "sl": "Zdravo"}})
        ['Hello', 'Zdravo']
    """
    if depth > max_depth:
        return []
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        result: list[str] = []
        for v in obj.values():
            result.extend(_extract_string_values(v, depth=depth + 1, max_depth=max_depth))
        return result
    if isinstance(obj, list):
        result = []
        for item in obj:
            result.extend(_extract_string_values(item, depth=depth + 1, max_depth=max_depth))
        return result
    return []


def _section_to_summary(section: ResolvedSection) -> dict[str, Any]:
    """
    Convert a ResolvedSection to a lightweight summary dict.

    The summary contains the section type, the ``id`` key from section.data
    if present, any ``tags`` list from section.data, and any
    ``salesFunnelId`` from section.data.  It also includes the top-level
    content keys so callers can see what fields are available.

    Args:
        section: The section to summarise.

    Returns:
        Dictionary with keys: ``type``, ``id``, ``tags``, ``funnel_id``,
        ``content_keys``, ``has_jsonld``.

    Example:
        >>> s = ResolvedSection(type="hero", data={"id": "main-hero", "title": {"en": "Hi"}})
        >>> summary = _section_to_summary(s)
        >>> summary["type"]
        'hero'
    """
    data = section.data
    section_id: str | None = data.get("id") if isinstance(data.get("id"), str) else None
    tags_raw = data.get("tags")
    tags: list[str] = tags_raw if isinstance(tags_raw, list) else []
    funnel_id_raw = data.get("salesFunnelId")
    funnel_id: str | None = funnel_id_raw if isinstance(funnel_id_raw, str) else None
    content_keys = sorted(data.keys())
    return {
        "type": section.type,
        "id": section_id,
        "tags": tags,
        "funnel_id": funnel_id,
        "content_keys": content_keys,
        "has_jsonld": section.schema_jsonld is not None,
    }


def _collect_all_pages(pages: list[ResolvedPage]) -> list[ResolvedPage]:
    """
    Flatten pages including collection items into a single list.

    Collection pages embed their items as nested ``ResolvedPage`` objects.
    This helper yields them all so index building can process every page once.

    Args:
        pages: Top-level pages from WebsiteModel.

    Returns:
        Flat list of all pages (top-level + collection items).

    Example:
        >>> flat = _collect_all_pages(model.pages)
        >>> len(flat) >= len(model.pages)
        True
    """
    result: list[ResolvedPage] = []
    for page in pages:
        result.append(page)
        if page.collection_items:
            for item in page.collection_items:
                result.append(item)
                # Items can theoretically be collections too — recurse.
                if item.collection_items:
                    result.extend(_collect_all_pages(item.collection_items))
    return result


# ---------------------------------------------------------------------------
# SiteIndex
# ---------------------------------------------------------------------------


class SiteIndex:
    """
    Pre-built index over a WebsiteModel for O(1) lookups.

    The index is built once via ``from_model()`` and is thereafter
    read-only. All data stored in the index is plain Python (no Pydantic
    models), so it is cheap to serialise and easy to inspect.

    Attributes:
        _pages_by_id: Mapping of page_id → ResolvedPage.
        _sections_by_type: Mapping of section_type → list[page_id].
        _funnels: Mapping of funnel_id → list of component dicts.
        _schema_types: Sorted list of all Schema.org @type strings used.
        _all_pages: Flat list of every page (including collection items).
        _jsonld_by_page: Mapping of page_id → list of JSON-LD dicts.

    Example:
        >>> index = SiteIndex.from_model(model)
        >>> page = index._pages_by_id.get("home")
    """

    def __init__(self) -> None:
        """Initialise an empty SiteIndex (use ``from_model`` instead)."""
        self._pages_by_id: dict[str, ResolvedPage] = {}
        self._sections_by_type: dict[str, list[str]] = {}
        self._funnels: dict[str, list[dict[str, Any]]] = {}
        self._schema_types: list[str] = []
        self._all_pages: list[ResolvedPage] = []
        self._jsonld_by_page: dict[str, list[dict[str, Any]]] = {}

    @classmethod
    def from_model(cls, model: WebsiteModel) -> SiteIndex:
        """
        Build index from a compiled WebsiteModel.

        Iterates all pages and their sections exactly once (O(n)), building:
        - page_id → ResolvedPage mapping
        - section_type → [page_id, ...] inverted index
        - funnel_id → [component dict, ...] index
        - sorted list of unique Schema.org @type strings
        - page_id → [JSON-LD dict, ...] mapping

        Args:
            model: The compiled WebsiteModel to index.

        Returns:
            Fully populated SiteIndex ready for queries.

        Example:
            >>> index = SiteIndex.from_model(model)
            >>> "home" in index._pages_by_id
            True
        """
        index = cls()
        all_pages = _collect_all_pages(model.pages)
        index._all_pages = all_pages

        schema_type_set: set[str] = set()

        for page in all_pages:
            # --- page_id index ---
            index._pages_by_id[page.id] = page

            # --- JSON-LD index ---
            jsonld_list: list[dict[str, Any]] = []
            head_jsonld = page.head.jsonld
            if head_jsonld:
                jsonld_list.append(head_jsonld)
                schema_type = head_jsonld.get("@type")
                if isinstance(schema_type, str):
                    schema_type_set.add(schema_type)

            for section in page.sections:
                # --- section type inverted index ---
                if section.type not in index._sections_by_type:
                    index._sections_by_type[section.type] = []
                if page.id not in index._sections_by_type[section.type]:
                    index._sections_by_type[section.type].append(page.id)

                # --- funnel index ---
                funnel_id_raw = section.data.get("salesFunnelId")
                if isinstance(funnel_id_raw, str) and funnel_id_raw:
                    component: dict[str, Any] = {
                        "page_id": page.id,
                        "section_type": section.type,
                        "section_id": (
                            section.data.get("id")
                            if isinstance(section.data.get("id"), str)
                            else None
                        ),
                        "funnel_id": funnel_id_raw,
                        "content_keys": sorted(section.data.keys()),
                    }
                    if funnel_id_raw not in index._funnels:
                        index._funnels[funnel_id_raw] = []
                    index._funnels[funnel_id_raw].append(component)

                # --- section JSON-LD ---
                if section.schema_jsonld:
                    jsonld_list.append(section.schema_jsonld)
                    section_schema_type = section.schema_jsonld.get("@type")
                    if isinstance(section_schema_type, str):
                        schema_type_set.add(section_schema_type)

            index._jsonld_by_page[page.id] = jsonld_list

        index._schema_types = sorted(schema_type_set)
        logger.debug(
            "SiteIndex built: %d pages, %d section types, %d schema types",
            len(index._pages_by_id),
            len(index._sections_by_type),
            len(index._schema_types),
        )
        return index


# ---------------------------------------------------------------------------
# QueryEngine
# ---------------------------------------------------------------------------


class QueryEngine:
    """
    High-level query interface over an indexed WebsiteModel.

    All methods return plain Python objects (lists of dicts) so the output
    can be trivially serialised to JSON, passed to AI tools, or displayed
    in dashboards without any import of Pydantic models.

    All methods handle missing/None data gracefully — they never raise on
    optional fields being absent.

    Example:
        >>> engine = QueryEngine.from_model(model)
        >>> engine.get_schema_types_used()
        ['BlogPosting', 'WebPage', 'WebSite']
    """

    def __init__(self, index: SiteIndex) -> None:
        """
        Initialise QueryEngine with a pre-built SiteIndex.

        Args:
            index: A SiteIndex built from a compiled WebsiteModel.

        Example:
            >>> index = SiteIndex.from_model(model)
            >>> engine = QueryEngine(index)
        """
        self._index = index

    # ------------------------------------------------------------------
    # Public query methods
    # ------------------------------------------------------------------

    def get_pages_summary(self) -> list[dict[str, Any]]:
        """
        List all pages with a concise summary of each.

        Returns one entry per page containing: ``page_id``, ``type``,
        ``slug`` per language, ``section_count``, and the list of
        Schema.org ``@type`` values used in the page's JSON-LD.

        Returns:
            List of page summary dicts, ordered as they appear in the model.
            Each dict has keys:
            - ``page_id`` (str)
            - ``type`` (str: "regular" or "collection")
            - ``slugs`` (dict[str, str]: lang → path)
            - ``section_count`` (int)
            - ``schema_types`` (list[str])
            - ``canonical`` (str)

        Example:
            >>> summaries = engine.get_pages_summary()
            >>> summaries[0]["page_id"]
            'home'
        """
        result: list[dict[str, Any]] = []
        for page in self._index._all_pages:
            schema_types: list[str] = []
            head_jsonld = page.head.jsonld
            if head_jsonld:
                t = head_jsonld.get("@type")
                if isinstance(t, str):
                    schema_types.append(t)
            for section in page.sections:
                if section.schema_jsonld:
                    t = section.schema_jsonld.get("@type")
                    if isinstance(t, str) and t not in schema_types:
                        schema_types.append(t)

            result.append(
                {
                    "page_id": page.id,
                    "type": page.type,
                    "slugs": dict(page.url.path),
                    "section_count": len(page.sections),
                    "schema_types": sorted(schema_types),
                    "canonical": page.url.canonical,
                }
            )
        return result

    def get_page_sections(self, page_id: str, lang: str | None = None) -> list[dict[str, Any]]:
        """
        Get the sections on a specific page.

        Returns a summary of every section including its type, id (if set),
        tags, salesFunnelId, content keys, and whether section-level JSON-LD
        is present.  The optional ``lang`` parameter is accepted for API
        consistency but does not filter the returned sections (all section
        data is language-merged at compilation time).

        Args:
            page_id: The page identifier (matches ``ResolvedPage.id``).
            lang: Optional language code (accepted but not used for filtering).

        Returns:
            List of section summary dicts. Returns an empty list when the
            page exists but has no sections. Never raises on missing page —
            returns empty list and logs a warning.

            Each dict has keys:
            - ``type`` (str)
            - ``id`` (str | None)
            - ``tags`` (list[str])
            - ``funnel_id`` (str | None)
            - ``content_keys`` (list[str])
            - ``has_jsonld`` (bool)

        Raises:
            QueryEngineError: If ``page_id`` is an empty string.

        Example:
            >>> sections = engine.get_page_sections("home")
            >>> sections[0]["type"]
            'hero'
        """
        if not page_id:
            raise QueryEngineError("page_id must be a non-empty string")

        page = self._index._pages_by_id.get(page_id)
        if page is None:
            logger.warning("get_page_sections: page_id %r not found in index", page_id)
            return []

        return [_section_to_summary(s) for s in page.sections]

    def get_pages_with_section_type(self, section_type: str) -> list[str]:
        """
        Return the IDs of all pages that contain at least one section of the given type.

        Uses the pre-built inverted index for O(1) lookup.

        Args:
            section_type: Section type identifier (e.g. ``"hero"``, ``"faq"``).

        Returns:
            Sorted list of page_id strings. Returns an empty list when no
            page uses that section type.

        Example:
            >>> engine.get_pages_with_section_type("hero")
            ['about', 'home']
        """
        return sorted(self._index._sections_by_type.get(section_type, []))

    def get_components_by_funnel(self, funnel_id: str) -> list[dict[str, Any]]:
        """
        Find all sections tagged with a specific salesFunnelId.

        Args:
            funnel_id: The funnel identifier stored in ``section.data["salesFunnelId"]``.

        Returns:
            List of component dicts for all matching sections. Returns an
            empty list when no component has that funnel_id.

            Each dict has keys:
            - ``page_id`` (str)
            - ``section_type`` (str)
            - ``section_id`` (str | None)
            - ``funnel_id`` (str)
            - ``content_keys`` (list[str])

        Example:
            >>> comps = engine.get_components_by_funnel("main-cta")
            >>> comps[0]["page_id"]
            'home'
        """
        return list(self._index._funnels.get(funnel_id, []))

    def get_schema_types_used(self) -> list[str]:
        """
        Return a sorted list of all Schema.org @type strings used across the site.

        Includes types from both page-level (head.jsonld) and section-level
        (section.schema_jsonld) JSON-LD objects.

        Returns:
            Sorted list of unique Schema.org type strings.  Returns an empty
            list when no JSON-LD is present in the model.

        Example:
            >>> engine.get_schema_types_used()
            ['BlogPosting', 'FAQPage', 'WebPage', 'WebSite']
        """
        return list(self._index._schema_types)

    def search_content(self, query_text: str) -> list[dict[str, Any]]:
        """
        Case-insensitive substring search across all page and section content strings.

        Extracts all string leaf values from each page's sections and the
        page head title, then checks for the query_text substring.  Returns
        one result entry per matching (page, section-index) pair.

        Args:
            query_text: The substring to search for (case-insensitive).
                An empty string matches every section.

        Returns:
            List of result dicts sorted by page_id then section index.
            Each dict has keys:
            - ``page_id`` (str)
            - ``section_index`` (int | None — None for page-level head match)
            - ``section_type`` (str | None)
            - ``match_context`` (str — the first matching string value)

        Example:
            >>> results = engine.search_content("contact")
            >>> results[0]["page_id"]
            'contact'
        """
        needle = query_text.lower()
        results: list[dict[str, Any]] = []

        for page in self._index._all_pages:
            # Search page title (head)
            title_strings = _extract_string_values(page.head.title)
            for s in title_strings:
                if needle in s.lower():
                    results.append(
                        {
                            "page_id": page.id,
                            "section_index": None,
                            "section_type": None,
                            "match_context": s,
                        }
                    )
                    break  # one entry per page-level hit

            # Search each section's data
            for idx, section in enumerate(page.sections):
                strings = _extract_string_values(section.data)
                for s in strings:
                    if needle in s.lower():
                        results.append(
                            {
                                "page_id": page.id,
                                "section_index": idx,
                                "section_type": section.type,
                                "match_context": s,
                            }
                        )
                        break  # one entry per section hit

        return results

    def get_all_pages_jsonld(self) -> dict[str, list[dict[str, Any]]]:
        """
        Return a mapping of page_id to list of JSON-LD objects for that page.

        Aggregates JSON-LD from both the page head (``head.jsonld``) and
        every section's ``schema_jsonld``.

        Returns:
            Dict mapping page_id (str) → list of JSON-LD dicts.
            Pages with no JSON-LD will have an empty list as their value.

        Example:
            >>> jsonld_map = engine.get_all_pages_jsonld()
            >>> jsonld_map["home"][0]["@type"]
            'WebSite'
        """
        return {page_id: list(jsonld) for page_id, jsonld in self._index._jsonld_by_page.items()}

    # ------------------------------------------------------------------
    # Convenience constructors
    # ------------------------------------------------------------------

    @classmethod
    def from_model(cls, model: WebsiteModel) -> QueryEngine:
        """
        Convenience constructor: build SiteIndex and return a QueryEngine.

        Equivalent to::

            index = SiteIndex.from_model(model)
            engine = QueryEngine(index)

        Args:
            model: The compiled WebsiteModel to query.

        Returns:
            QueryEngine ready to handle queries.

        Example:
            >>> engine = QueryEngine.from_model(model)
            >>> engine.get_schema_types_used()
            []
        """
        index = SiteIndex.from_model(model)
        return cls(index)
