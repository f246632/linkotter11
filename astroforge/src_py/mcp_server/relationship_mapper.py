"""
Relationship Mapper - Graph relationships over a compiled WebsiteModel.

This module builds and queries a relationship graph that maps cross-entity
relationships (page links, tags, funnels, schema types) so that AI assistants
can understand the site as a navigable graph rather than a flat list of pages.

All indexes are built in a single pass during __init__ to ensure O(1)
lookups for every subsequent query method.

Usage::

    from src_py.mcp_server.relationship_mapper import RelationshipMapper
    from src_py.model_builder.model_schema import WebsiteModel

    mapper = RelationshipMapper(model)
    orphans = mapper.get_orphan_pages()
    graph   = mapper.build_full_graph()
"""

from __future__ import annotations

import logging
import re
from collections import defaultdict
from typing import Any

from src_py.exceptions import AstroforgeError
from src_py.model_builder.model_schema import ResolvedPage, WebsiteModel

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Custom exception
# ---------------------------------------------------------------------------


class RelationshipMapperError(AstroforgeError):
    """Raised when the RelationshipMapper encounters an unrecoverable error."""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Simple regex to find http(s) URLs inside arbitrary string values.
_URL_RE = re.compile(r'https?://[^\s\'"<>\]]+')


def _extract_urls_from_value(value: Any) -> list[str]:  # noqa: ANN401
    """Recursively extract all URL strings from an arbitrary nested value.

    Args:
        value: Any Python value (str, dict, list, etc.)

    Returns:
        List of unique URL strings found within *value*.
    """
    found: list[str] = []

    if isinstance(value, str):
        found.extend(_URL_RE.findall(value))
    elif isinstance(value, dict):
        for v in value.values():
            found.extend(_extract_urls_from_value(v))
    elif isinstance(value, list):
        for item in value:
            found.extend(_extract_urls_from_value(item))
    # Non-string scalar → nothing to extract

    return found


def _collect_page_urls(page: ResolvedPage) -> set[str]:
    """Collect all outbound URLs referenced by a single page.

    Scans the following locations:
    - ``page.url.canonical`` and all hreflang alternatives
    - ``page.head.canonical``
    - ``page.head.jsonld`` (recursively)
    - ``page.head.og`` and ``page.head.twitter`` (recursively)
    - Every section's ``data`` and ``schema_jsonld`` (recursively)

    Args:
        page: A fully-resolved page from the WebsiteModel.

    Returns:
        Set of URL strings found within the page.
    """
    urls: set[str] = set()

    # URL block
    urls.add(page.url.canonical)
    for entry in page.url.hreflang:
        url_val = entry.get("url")
        if isinstance(url_val, str) and url_val:
            urls.add(url_val)

    # Head canonical
    if page.head.canonical:
        urls.add(page.head.canonical)

    # Head JSON-LD
    urls.update(_extract_urls_from_value(page.head.jsonld))

    # Head OG / Twitter
    urls.update(_extract_urls_from_value(page.head.og))
    urls.update(_extract_urls_from_value(page.head.twitter))

    # Sections
    for section in page.sections:
        urls.update(_extract_urls_from_value(section.data))
        if section.schema_jsonld is not None:
            urls.update(_extract_urls_from_value(section.schema_jsonld))

    return urls


def _collect_tags_from_page(page: ResolvedPage) -> list[str]:
    """Extract tag values from a page's section data and collection metadata.

    Tags may appear in:
    - ``page.collection_metadata["tags"]`` (list of str)
    - Any section's ``data["tags"]`` field (list of str or dict)
    - Individual section items that carry a ``"tags"`` key

    Args:
        page: A fully-resolved page from the WebsiteModel.

    Returns:
        List of tag strings found (may contain duplicates).
    """
    tags: list[str] = []

    # Collection metadata
    if page.collection_metadata:
        meta_tags = page.collection_metadata.get("tags")
        if isinstance(meta_tags, list):
            for t in meta_tags:
                if isinstance(t, str) and t:
                    tags.append(t)

    # Section data
    for section in page.sections:
        _collect_tags_recursive(section.data, tags)

    return tags


def _collect_tags_recursive(value: Any, accumulator: list[str]) -> None:  # noqa: ANN401
    """Walk a nested structure and collect values under any ``"tags"`` key.

    Args:
        value: Arbitrary nested value.
        accumulator: List to append found tag strings into.
    """
    if isinstance(value, dict):
        if "tags" in value:
            tag_val = value["tags"]
            if isinstance(tag_val, list):
                for t in tag_val:
                    if isinstance(t, str) and t:
                        accumulator.append(t)
            elif isinstance(tag_val, str) and tag_val:
                accumulator.append(tag_val)
        for v in value.values():
            _collect_tags_recursive(v, accumulator)
    elif isinstance(value, list):
        for item in value:
            _collect_tags_recursive(item, accumulator)


def _collect_funnels_from_page(page: ResolvedPage) -> list[str]:
    """Extract salesFunnelId values from a page's sections and metadata.

    Args:
        page: A fully-resolved page from the WebsiteModel.

    Returns:
        List of funnel ID strings found (may contain duplicates).
    """
    funnels: list[str] = []

    if page.collection_metadata:
        fid = page.collection_metadata.get("salesFunnelId")
        if isinstance(fid, str) and fid:
            funnels.append(fid)

    for section in page.sections:
        _collect_funnels_recursive(section.data, funnels)

    return funnels


def _collect_funnels_recursive(value: Any, accumulator: list[str]) -> None:  # noqa: ANN401
    """Walk a nested structure and collect values under ``"salesFunnelId"`` keys.

    Args:
        value: Arbitrary nested value.
        accumulator: List to append found funnel ID strings into.
    """
    if isinstance(value, dict):
        fid = value.get("salesFunnelId")
        if isinstance(fid, str) and fid:
            accumulator.append(fid)
        for v in value.values():
            _collect_funnels_recursive(v, accumulator)
    elif isinstance(value, list):
        for item in value:
            _collect_funnels_recursive(item, accumulator)


def _collect_schema_types_from_page(page: ResolvedPage) -> list[str]:
    """Extract ``@type`` values from a page's JSON-LD blocks.

    Looks in:
    - ``page.head.jsonld``
    - Each section's ``schema_jsonld``

    Args:
        page: A fully-resolved page from the WebsiteModel.

    Returns:
        List of Schema.org ``@type`` strings found (may contain duplicates).
    """
    types: list[str] = []

    _collect_schema_types_recursive(page.head.jsonld, types)

    for section in page.sections:
        if section.schema_jsonld is not None:
            _collect_schema_types_recursive(section.schema_jsonld, types)

    return types


def _collect_schema_types_recursive(value: Any, accumulator: list[str]) -> None:  # noqa: ANN401
    """Walk a nested structure and collect values under ``"@type"`` keys.

    Args:
        value: Arbitrary nested value.
        accumulator: List to append found type strings into.
    """
    if isinstance(value, dict):
        schema_type = value.get("@type")
        if isinstance(schema_type, str) and schema_type:
            accumulator.append(schema_type)
        elif isinstance(schema_type, list):
            for t in schema_type:
                if isinstance(t, str) and t:
                    accumulator.append(t)
        for v in value.values():
            _collect_schema_types_recursive(v, accumulator)
    elif isinstance(value, list):
        for item in value:
            _collect_schema_types_recursive(item, accumulator)


# ---------------------------------------------------------------------------
# RelationshipMapper
# ---------------------------------------------------------------------------


class RelationshipMapper:
    """Builds and queries relationship graphs over a compiled WebsiteModel.

    All internal indexes are built during ``__init__`` in a single scan of
    every page (and collection item) in the model.  All public query methods
    therefore run in O(1) or O(k) time where k is the size of the result set.

    Attributes:
        _model: The source WebsiteModel.
        _all_pages: Flat list of every ResolvedPage (including collection items).
        _page_ids: Set of all page IDs for fast membership tests.
        _outbound: Map from page_id → set of outbound URL strings.
        _inbound: Map from URL string → set of page IDs that link there.
        _tag_to_pages: Map from tag name → list of page IDs.
        _funnel_to_pages: Map from funnel ID → list of page IDs.
        _schema_type_to_pages: Map from @type → list of page IDs.
        _inbound_count: Map from page_id → count of pages linking to it.

    Example::

        mapper = RelationshipMapper(model)
        top = mapper.get_most_linked_pages(top_n=5)
    """

    def __init__(self, model: WebsiteModel) -> None:
        """Initialize and build all relationship indexes.

        Args:
            model: A fully compiled WebsiteModel.

        Raises:
            RelationshipMapperError: If model contains no pages.
        """
        self._model = model

        # Flatten all pages including collection items into a single iterable.
        self._all_pages: list[ResolvedPage] = []
        for page in model.pages:
            self._all_pages.append(page)
            if page.collection_items:
                self._all_pages.extend(page.collection_items)

        if not self._all_pages:
            raise RelationshipMapperError(
                "WebsiteModel contains no pages; cannot build relationship graph."
            )

        self._page_ids: set[str] = {p.id for p in self._all_pages}

        # Mutable indexes (built below)
        self._outbound: dict[str, set[str]] = {}
        self._inbound: dict[str, set[str]] = defaultdict(set)
        tag_map: dict[str, set[str]] = defaultdict(set)
        funnel_map: dict[str, set[str]] = defaultdict(set)
        schema_map: dict[str, set[str]] = defaultdict(set)

        self._build_indexes(tag_map, funnel_map, schema_map)

        # Convert mutable sets to immutable for consumers that expect lists.
        self._tag_to_pages: dict[str, list[str]] = {
            tag: sorted(pages) for tag, pages in tag_map.items()
        }
        self._funnel_to_pages: dict[str, list[str]] = {
            fid: sorted(pages) for fid, pages in funnel_map.items()
        }
        self._schema_type_to_pages: dict[str, list[str]] = {
            stype: sorted(pages) for stype, pages in schema_map.items()
        }

        # Inbound count per page (only pages with own IDs; URLs may point outside)
        self._inbound_count: dict[str, int] = {pid: 0 for pid in self._page_ids}
        for url, linking_pages in self._inbound.items():
            # We can only attribute inbound counts to pages we know about.
            # Map canonical URLs of our own pages → their IDs.
            pass  # Populated below after canonical map is ready.

        # Build canonical URL → page_id map for inbound count resolution.
        self._canonical_to_id: dict[str, str] = {
            page.url.canonical: page.id for page in self._all_pages
        }
        for url, linking_pages in self._inbound.items():
            target_id = self._canonical_to_id.get(url)
            if target_id is not None:
                # Exclude self-links: a page linking to its own canonical URL
                # must not count as an inbound link for orphan detection.
                external_linkers = {p for p in linking_pages if p != target_id}
                self._inbound_count[target_id] = self._inbound_count.get(target_id, 0) + len(
                    external_linkers
                )

        logger.debug(
            "RelationshipMapper built: %d pages, %d tags, %d funnels, %d schema types",
            len(self._all_pages),
            len(self._tag_to_pages),
            len(self._funnel_to_pages),
            len(self._schema_type_to_pages),
        )

    # ------------------------------------------------------------------
    # Private index-building
    # ------------------------------------------------------------------

    def _build_indexes(
        self,
        tag_map: dict[str, set[str]],
        funnel_map: dict[str, set[str]],
        schema_map: dict[str, set[str]],
    ) -> None:
        """Single-pass index builder over all pages.

        Args:
            tag_map: Mutable dict to populate with tag → page_id sets.
            funnel_map: Mutable dict to populate with funnel_id → page_id sets.
            schema_map: Mutable dict to populate with schema_type → page_id sets.
        """
        for page in self._all_pages:
            page_id = page.id

            # --- Outbound links ---
            page_urls = _collect_page_urls(page)
            self._outbound[page_id] = page_urls
            for url in page_urls:
                self._inbound[url].add(page_id)

            # --- Tags ---
            for tag in _collect_tags_from_page(page):
                tag_map[tag].add(page_id)

            # --- Funnels ---
            for fid in _collect_funnels_from_page(page):
                funnel_map[fid].add(page_id)

            # --- Schema types ---
            for stype in _collect_schema_types_from_page(page):
                schema_map[stype].add(page_id)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_page_outbound_links(self, page_id: str) -> list[str]:
        """Get all URLs this page's content links to.

        Includes URLs extracted from the page's URL block, head JSON-LD,
        Open Graph tags, Twitter Card tags, and section data/schema_jsonld.

        Args:
            page_id: The unique page identifier to look up.

        Returns:
            Sorted list of URL strings this page links to.
            Returns an empty list if the page is unknown.

        Example::

            links = mapper.get_page_outbound_links("about")
            # ["https://example.com/about/", "https://example.com/contact/", ...]
        """
        urls = self._outbound.get(page_id)
        if urls is None:
            logger.debug("get_page_outbound_links: unknown page_id=%r", page_id)
            return []
        return sorted(urls)

    def get_pages_linking_to(self, url: str) -> list[str]:
        """Return page IDs that have outbound links to the given URL (backlinks).

        Args:
            url: The target URL string to look up.

        Returns:
            Sorted list of page IDs that contain *url* as an outbound link.
            Returns an empty list if no page links to *url*.

        Example::

            backlinking = mapper.get_pages_linking_to("https://example.com/about/")
            # ["home", "services"]
        """
        page_ids = self._inbound.get(url)
        if not page_ids:
            return []
        return sorted(page_ids)

    def get_tag_to_pages(self) -> dict[str, list[str]]:
        """Map tag name to list of page IDs that use that tag.

        Returns:
            Dictionary mapping each tag string to a sorted list of page IDs
            that carry that tag.  Empty dict if no tags exist in the model.

        Example::

            mapping = mapper.get_tag_to_pages()
            # {"seo": ["blog-post-1", "blog-post-3"], "marketing": ["blog-post-2"]}
        """
        return dict(self._tag_to_pages)

    def get_funnel_to_pages(self) -> dict[str, list[str]]:
        """Map salesFunnelId to list of page IDs containing that funnel.

        Returns:
            Dictionary mapping each funnel ID to a sorted list of page IDs.
            Empty dict if no funnel IDs exist in the model.

        Example::

            mapping = mapper.get_funnel_to_pages()
            # {"awareness": ["home", "blog"], "conversion": ["pricing"]}
        """
        return dict(self._funnel_to_pages)

    def get_schema_type_to_pages(self) -> dict[str, list[str]]:
        """Map Schema.org ``@type`` to list of page IDs that use it.

        Returns:
            Dictionary mapping each Schema.org type string to a sorted list
            of page IDs that contain JSON-LD blocks declaring that type.
            Empty dict if no JSON-LD is present.

        Example::

            mapping = mapper.get_schema_type_to_pages()
            # {"BlogPosting": ["post-1", "post-2"], "WebPage": ["about", "contact"]}
        """
        return dict(self._schema_type_to_pages)

    def build_full_graph(self) -> dict[str, Any]:
        """Return complete adjacency graph as a serializable dictionary.

        The returned structure contains the following top-level keys:

        - ``pages``: list of all page IDs in the model.
        - ``links``: dict mapping each page_id → list of outbound URL strings.
        - ``tags``: dict mapping tag name → list of page IDs.
        - ``funnels``: dict mapping salesFunnelId → list of page IDs.
        - ``schema_types``: dict mapping @type → list of page IDs.

        Returns:
            Fully serializable dict representing the complete relationship graph.

        Example::

            graph = mapper.build_full_graph()
            all_page_ids = graph["pages"]
            outbound = graph["links"]["home"]
        """
        return {
            "pages": sorted(self._page_ids),
            "links": {page_id: sorted(urls) for page_id, urls in self._outbound.items()},
            "tags": dict(self._tag_to_pages),
            "funnels": dict(self._funnel_to_pages),
            "schema_types": dict(self._schema_type_to_pages),
        }

    def get_orphan_pages(self) -> list[str]:
        """Return page IDs that are not linked from any other page.

        A page is considered an orphan when no other page in the model has
        an outbound link to its canonical URL.

        Returns:
            Sorted list of page IDs with zero inbound links from peer pages.

        Example::

            orphans = mapper.get_orphan_pages()
            # ["hidden-landing", "old-promo"]
        """
        orphans = [pid for pid, count in self._inbound_count.items() if count == 0]
        return sorted(orphans)

    def get_most_linked_pages(self, top_n: int = 10) -> list[tuple[str, int]]:
        """Return the most-linked pages sorted by inbound link count descending.

        Only pages that exist within the model are considered.  External pages
        (URLs that do not match any page's canonical URL) are ignored.

        Args:
            top_n: Maximum number of results to return.  Must be >= 1.
                   Defaults to 10.

        Returns:
            List of ``(page_id, inbound_link_count)`` tuples sorted by count
            descending, then by page_id ascending for stable ordering.
            Returns at most *top_n* entries.

        Raises:
            RelationshipMapperError: If *top_n* is less than 1.

        Example::

            top = mapper.get_most_linked_pages(top_n=3)
            # [("home", 12), ("about", 8), ("contact", 5)]
        """
        if top_n < 1:
            raise RelationshipMapperError(f"top_n must be >= 1, got {top_n!r}")

        ranked = sorted(
            self._inbound_count.items(),
            key=lambda item: (-item[1], item[0]),
        )
        return ranked[:top_n]
