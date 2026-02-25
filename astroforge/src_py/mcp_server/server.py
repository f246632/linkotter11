#!/usr/bin/env python3
# src_py/mcp_server/server.py
"""
ASTROFORGE MCP Server - AI-Powered Config Creation

This server exposes Pydantic models and Schema.org catalog for AI consumption.
It reads from auto-generated files in .mcp/ directory, ensuring it's always
synchronized with the latest model structure.

Auto-sync: Run `just mcp-sync` to regenerate all MCP data from Pydantic models.
"""

from fastmcp import FastMCP

from .doc_resources import (
    get_documentation_resource,
    list_documentation_resource,
)
from .loaders import MCP_DATA_DIR
from .model_resources import (
    get_all_schemas_resource,
    get_example_config_resource,
    get_model_schema_resource,
    list_models_resource,
)
from .schema_resources import (
    get_complete_schema_catalog_resource,
    infer_schema_from_description_resource,
    search_schema_catalog_resource,
)
from .validation import validate_yaml_config_tool

# Create FastMCP server instance
mcp = FastMCP("ASTROFORGE Config Creator")


# =============================================================================
# CORE MODEL RESOURCES
# =============================================================================


@mcp.resource("config://models")
def list_models() -> str:
    """List all available Pydantic models.

    Returns:
        str: Formatted list of all discovered Pydantic models with their categories
            (site, page, section, collection, common) and descriptions.
    """
    return list_models_resource()


@mcp.resource("config://models/{model_name}/schema")
def get_model_schema(model_name: str) -> str:
    """Get the JSON schema for a specific Pydantic model.

    Args:
        model_name: Name of the Pydantic model (e.g., 'SiteConfigModel', 'PageConfigFileStructure')

    Returns:
        str: JSON schema for the specified model, including all properties, required fields,
            constraints, and descriptions for use in validation and AI prompt engineering.
    """
    return get_model_schema_resource(model_name)


@mcp.resource("config://models/all")
def get_all_schemas() -> str:
    """Get metadata for all models at once.

    Returns:
        str: Comprehensive JSON containing schemas, categories, counts, and relationships
            for all available Pydantic models. Use this when you need a complete view
            of the data model landscape.
    """
    return get_all_schemas_resource()


@mcp.resource("config://models/{model_name}/example")
def get_example_config(model_name: str) -> str:
    """Get an example config file for a specific model.

    Args:
        model_name: Name of the Pydantic model (e.g., 'SiteConfigModel')

    Returns:
        str: Example JSON/YAML configuration showing all available fields with appropriate
            sample values and inline documentation comments for optional fields.
    """
    return get_example_config_resource(model_name)


# =============================================================================
# VALIDATION TOOLS
# =============================================================================


@mcp.tool()
def validate_yaml_config(yaml_content: str, model_name: str = "SiteConfigModel") -> str:
    """Validate a YAML config against a Pydantic model schema.

    Args:
        yaml_content: YAML configuration string to validate
        model_name: Name of the Pydantic model to validate against (default: 'SiteConfigModel')

    Returns:
        str: Validation result. If valid, returns confirmation with parsed data.
            If invalid, returns detailed error messages with field names and constraint violations.
    """
    return validate_yaml_config_tool(yaml_content, model_name)


# =============================================================================
# SCHEMA.ORG CATALOG RESOURCES
# =============================================================================


@mcp.resource("config://schema-catalog/complete")
def get_complete_schema_catalog() -> str:
    """Get the COMPLETE catalog of ALL 193+ Schema.org types.

    Returns:
        str: Comprehensive Schema.org type catalog including all types, their properties,
            relationships, categories, and inference keywords for semantic markup generation.
            Warning: This is a large response; consider using search or infer for specific needs.
    """
    return get_complete_schema_catalog_resource()


@mcp.resource("config://schema-catalog/search/{query}")
def search_schema_catalog(query: str) -> str:
    """Search for schema types matching a query.

    Args:
        query: Search keyword or phrase (e.g., 'restaurant', 'event', 'person')

    Returns:
        str: List of matching Schema.org types with descriptions and recommended usage.
            Useful for finding the right semantic markup for specific business contexts.
    """
    return search_schema_catalog_resource(query)


@mcp.resource("config://schema-catalog/infer/{description}")
def infer_schema_from_description(description: str) -> str:
    """Infer appropriate schema types from a business description.

    Args:
        description: Natural language description of the business, service, or content
            (e.g., 'We run a restaurant specializing in Italian food')

    Returns:
        str: Recommended Schema.org types ranked by relevance, with explanations for
            why each type matches. Use this to auto-select semantic markup for new pages.
    """
    return infer_schema_from_description_resource(description)


# =============================================================================
# DOCUMENTATION RESOURCES
# =============================================================================


@mcp.resource("docs://ai-guide/index")
def list_documentation() -> str:
    """List all available AI configuration documentation files.

    Returns:
        str: Index of all documentation files available, organized by topic and
            difficulty level. Start here to understand ASTROFORGE config capabilities.
    """
    return list_documentation_resource()


@mcp.resource("docs://ai-guide/{doc_name}")
def get_documentation(doc_name: str) -> str:
    """Get the content of a specific AI configuration documentation file.

    Args:
        doc_name: Name of the documentation file (without path)

    Returns:
        str: Full content of the requested documentation file with examples,
            best practices, and troubleshooting guidance for config creation.
    """
    return get_documentation_resource(doc_name)


# =============================================================================
# SERVER MAIN
# =============================================================================


def main() -> None:
    """Run the MCP server.

    Starts the FastMCP server and makes all resources and tools available to MCP clients.
    Before running, ensure MCP data is synchronized by running `just mcp-sync` to generate
    schemas, examples, and catalogs from current Pydantic models.

    Raises:
        SystemExit: If MCP data directory is missing (warning is displayed but execution continues).

    Example:
        poetry run python -m src_py.mcp_server
    """
    # Check if MCP data exists
    if not MCP_DATA_DIR.exists():
        print("=" * 60)
        print("⚠️  WARNING: MCP data directory not found!")
        print("=" * 60)
        print(f"\nExpected directory: {MCP_DATA_DIR}")
        print("\nPlease run:")
        print("  just mcp-sync")
        print("\nThis will generate all necessary MCP data from Pydantic models.")
        print("=" * 60)

    # Run the FastMCP server
    mcp.run()


if __name__ == "__main__":
    main()


# ===== PHASE E: AI INTROSPECTION & QUERY TOOLS =====

import json  # noqa: E402
import logging as _logging  # noqa: E402
from pathlib import Path as _Path  # noqa: E402

from src_py.model_builder.model_schema import WebsiteModel as _WebsiteModel  # noqa: E402

_query_logger = _logging.getLogger(__name__)

# QueryEngine and RelationshipMapper are created in WO-035 and WO-036.
# Wrap imports so the server remains importable even before those modules exist.
try:
    from .query_engine import QueryEngine
    from .relationship_mapper import RelationshipMapper

    _PHASE_E_AVAILABLE = True
except ImportError:
    _PHASE_E_AVAILABLE = False
    _query_logger.warning(
        "Phase E modules (query_engine, relationship_mapper) not yet available. "
        "Query tools will return an informative error until WO-035/WO-036 are deployed."
    )


def _load_website_model(model_path: str) -> _WebsiteModel:
    """Load a WebsiteModel from a .model.json or .model.msgpack file.

    Args:
        model_path: Absolute or relative path to the compiled MODEL file.
            Supports .json (UTF-8 text) and .msgpack (binary MessagePack) formats.

    Returns:
        WebsiteModel instance ready for querying.

    Raises:
        FileNotFoundError: If the model file does not exist.
        ValueError: If the file extension is not recognised.
        Exception: On deserialisation errors.

    Example:
        >>> model = _load_website_model("output/myproject.model.json")
    """
    from src_py.model_builder.model_schema import WebsiteModel

    path = _Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")

    suffix = path.suffix.lower()

    if suffix == ".json":
        raw = path.read_text(encoding="utf-8")
        return WebsiteModel.model_validate_json(raw)

    if suffix in {".msgpack", ".mpk"}:
        import msgpack

        raw_bytes = path.read_bytes()
        data = msgpack.unpackb(raw_bytes, raw=False)
        return WebsiteModel.model_validate(data)

    raise ValueError(f"Unsupported model file extension '{suffix}'. " "Use .json or .msgpack.")


def _phase_e_unavailable(tool_name: str) -> str:
    """Return a standard JSON error when Phase E modules are not installed."""
    return json.dumps(
        {
            "error": (
                f"Tool '{tool_name}' requires Phase E modules "
                "(query_engine.py and relationship_mapper.py). "
                "These are created in WO-035 and WO-036 and are not yet deployed."
            )
        },
        indent=2,
    )


@mcp.tool()
def query_pages_summary(model_path: str) -> str:
    """List all pages in a compiled site MODEL with metadata.

    Loads the compiled WebsiteModel from disk and returns a summary of every
    page including page ID, type, title (per language), URL paths, and section
    count.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack). Can be absolute or relative to the working
            directory.

    Returns:
        JSON string — a list of page-summary dicts, or an error object:
            On success: ``[{"page_id": "home", "type": "standard", ...}, ...]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_pages_summary("output/myproject.model.json")
        >>> import json; pages = json.loads(result)
        >>> pages[0]["page_id"]
        'home'
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_pages_summary")

    try:
        model = _load_website_model(model_path)
        engine = QueryEngine.from_model(model)
        result = engine.get_pages_summary()
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_pages_summary failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_page_sections(model_path: str, page_id: str, lang: str = "") -> str:
    """List all sections on a specific page.

    Returns detailed information about every section on the requested page,
    including section type, component name, and all resolved field values.
    Pass an optional language code to filter multilingual content.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).
        page_id: The unique page identifier as defined in the page YAML
            (e.g. ``"home"``, ``"about"``, ``"blog/post-1"``).
        lang: ISO 639-1 language code to filter by (e.g. ``"en"``, ``"sl"``).
            Pass an empty string (default) to return data for all languages.

    Returns:
        JSON string — list of section dicts, or an error object:
            On success: ``[{"type": "hero", "component": "HeroSection", ...}, ...]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_page_sections("output/site.model.json", "home", "en")
        >>> import json; sections = json.loads(result)
        >>> sections[0]["type"]
        'hero'
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_page_sections")

    try:
        model = _load_website_model(model_path)
        engine = QueryEngine.from_model(model)
        lang_arg: str | None = lang if lang else None
        result = engine.get_page_sections(page_id, lang_arg)
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_page_sections failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_pages_with_section_type(model_path: str, section_type: str) -> str:
    """Find all pages that contain a given section type (e.g. 'hero', 'faq').

    Scans every page in the compiled MODEL and returns the IDs of pages that
    include at least one section of the specified type. Useful for auditing
    content structure or finding pages to update when changing a component.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).
        section_type: Section type identifier to search for
            (e.g. ``"hero"``, ``"faq"``, ``"testimonials"``).

    Returns:
        JSON string — list of page_id strings, or an error object:
            On success: ``["home", "landing-page", "services"]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_pages_with_section_type("output/site.model.json", "faq")
        >>> import json; pages = json.loads(result)
        >>> "faq-page" in pages
        True
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_pages_with_section_type")

    try:
        model = _load_website_model(model_path)
        engine = QueryEngine.from_model(model)
        result = engine.get_pages_with_section_type(section_type)
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_pages_with_section_type failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_components_by_funnel(model_path: str, funnel_id: str) -> str:
    """Find all components tagged with a specific salesFunnelId.

    Returns every section/component across the entire site that is tagged with
    the given sales funnel identifier. Useful for auditing conversion paths and
    ensuring funnel consistency.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).
        funnel_id: The ``salesFunnelId`` value to filter by
            (e.g. ``"primary-cta"``, ``"newsletter"``, ``"demo-request"``).

    Returns:
        JSON string — list of component dicts with page context, or an error
        object:
            On success: ``[{"page_id": "home", "section_type": "hero",
                            "funnel_id": "primary-cta", ...}, ...]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_components_by_funnel("output/site.model.json", "primary-cta")
        >>> import json; comps = json.loads(result)
        >>> comps[0]["page_id"]
        'home'
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_components_by_funnel")

    try:
        model = _load_website_model(model_path)
        engine = QueryEngine.from_model(model)
        result = engine.get_components_by_funnel(funnel_id)
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_components_by_funnel failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_schema_types(model_path: str) -> str:
    """List all Schema.org types used across the site.

    Returns a deduplicated list of every Schema.org ``@type`` value present in
    the compiled MODEL's JSON-LD data. Use this to audit structured-data
    coverage or verify that all required types are present.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).

    Returns:
        JSON string — sorted list of Schema.org type strings, or an error
        object:
            On success: ``["Article", "BreadcrumbList", "Organization", "WebPage"]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_schema_types("output/site.model.json")
        >>> import json; types = json.loads(result)
        >>> "WebPage" in types
        True
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_schema_types")

    try:
        model = _load_website_model(model_path)
        engine = QueryEngine.from_model(model)
        result = engine.get_schema_types_used()
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_schema_types failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_search_content(model_path: str, query_text: str) -> str:
    """Full-text search across all page/section content.

    Searches all text fields in every section of every page for the given
    query string (case-insensitive substring match). Returns matching
    results with page context so you can navigate directly to the relevant
    content.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).
        query_text: The text to search for. Case-insensitive substring
            matching is used (e.g. ``"contact us"``, ``"pricing"``).

    Returns:
        JSON string — list of match dicts, or an error object:
            On success: ``[{"page_id": "about", "section_type": "text-block",
                            "field": "body", "snippet": "...contact us..."}, ...]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_search_content("output/site.model.json", "privacy policy")
        >>> import json; hits = json.loads(result)
        >>> hits[0]["page_id"]
        'privacy'
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_search_content")

    try:
        model = _load_website_model(model_path)
        engine = QueryEngine.from_model(model)
        result = engine.search_content(query_text)
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_search_content failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_relationship_graph(model_path: str) -> str:
    """Get complete relationship graph: pages, links, tags, funnels, schema types.

    Builds a full graph representation of the site, including:
    - All pages and their outbound internal links
    - Tag-to-pages and funnel-to-pages mappings
    - Schema.org type-to-pages mappings
    - Orphan page detection

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).

    Returns:
        JSON string — nested graph dict, or an error object:
            On success: ``{"pages": {...}, "tags": {...}, "funnels": {...},
                           "schema_types": {...}, "orphans": [...]}``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_relationship_graph("output/site.model.json")
        >>> import json; graph = json.loads(result)
        >>> "pages" in graph
        True
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_relationship_graph")

    try:
        model = _load_website_model(model_path)
        mapper = RelationshipMapper(model)
        result = mapper.build_full_graph()
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_relationship_graph failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)


@mcp.tool()
def query_orphan_pages(model_path: str) -> str:
    """Find pages that are not linked from any other page.

    An orphan page is one whose URL does not appear in the outbound-link set
    of any other page in the site. These pages are only reachable by direct
    URL entry and may be missing from navigation, which can hurt SEO and UX.

    Args:
        model_path: Path to the compiled MODEL file (.model.json or
            .model.msgpack).

    Returns:
        JSON string — list of orphan page_id strings, or an error object:
            On success: ``["old-landing", "temp-promo"]``
            On error:   ``{"error": "<message>"}``

    Example:
        >>> result = query_orphan_pages("output/site.model.json")
        >>> import json; orphans = json.loads(result)
        >>> isinstance(orphans, list)
        True
    """
    if not _PHASE_E_AVAILABLE:
        return _phase_e_unavailable("query_orphan_pages")

    try:
        model = _load_website_model(model_path)
        mapper = RelationshipMapper(model)
        result = mapper.get_orphan_pages()
        return json.dumps(result, default=str, indent=2)
    except FileNotFoundError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    except Exception as exc:
        _query_logger.exception("query_orphan_pages failed")
        return json.dumps({"error": f"Unexpected error: {exc}"}, indent=2)
