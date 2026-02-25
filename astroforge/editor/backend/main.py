#!/usr/bin/env python3
# editor/backend/main.py
"""FastAPI backend for ASTROFORGE Config Canvas Viewer."""

import io
import json
import logging
import sys
from pathlib import Path
from typing import Any

import yaml
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ValidationError

# Import from local modules (works when running from editor/backend directory)
try:
    from .claude_daemon import claude_daemon
    from .config_writer import (
        validate_before_write,
        write_config_atomic,
    )
    from .routes.ai_tasks import init_ai_task_service_route
    from .routes.ai_tasks import router as ai_tasks_router
    from .routes.model_compiler import init_model_compiler_service
    from .routes.model_compiler import router as model_compiler_router
    from .routes.precompiler import init_precompiler_service
    from .routes.precompiler import router as precompiler_router
    from .services.precompiler_service import PrecompilerService
except ImportError:
    # Fallback for when running as main module (uvicorn main:app from editor/backend)
    from claude_daemon import claude_daemon
    from config_writer import (
        validate_before_write,
        write_config_atomic,
    )
    from routes.ai_tasks import init_ai_task_service_route  # type: ignore[no-redef]
    from routes.ai_tasks import router as ai_tasks_router  # type: ignore[no-redef]
    from routes.model_compiler import init_model_compiler_service
    from routes.model_compiler import router as model_compiler_router
    from routes.precompiler import init_precompiler_service
    from routes.precompiler import router as precompiler_router
    from services.precompiler_service import PrecompilerService  # type: ignore[no-redef]

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ASTROFORGE Config Canvas")


@app.on_event("startup")
async def startup_event():
    """Start Claude Code headless executor and initialize services."""
    claude_daemon.start()
    init_precompiler_service(PROJECT_ROOT)
    init_ai_task_service_route(PROJECT_ROOT, PrecompilerService(project_root=PROJECT_ROOT))
    init_model_compiler_service(PROJECT_ROOT)


@app.on_event("shutdown")
async def shutdown_event():
    """Stop Claude Code executor."""
    claude_daemon.stop()


# Paths
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
PROJECT_ROOT = Path(__file__).parent.parent.parent

# Mount static files (CSS, JS)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

# Include routers
app.include_router(precompiler_router)
app.include_router(model_compiler_router)
app.include_router(ai_tasks_router)

# Section type color mapping
SECTION_COLORS = {
    # Hero & Intro
    "hero": "#9B59B6",
    "intro_section": "#8E44AD",
    # Content
    "rich_text_content": "#3498DB",
    "feature_grid": "#2ECC71",
    "stats_counter": "#27AE60",
    "timeline": "#16A085",
    "accordion": "#1ABC9C",
    "tabs": "#17A589",
    # Media
    "image_gallery": "#5DADE2",
    "video_embed": "#3498DB",
    "logo_cloud": "#85C1E2",
    # Contact & Forms
    "contact_form": "#E74C3C",
    "contact_details": "#C0392B",
    "map_embed": "#D35400",
    "newsletter_signup": "#E67E22",
    # Commerce
    "pricing_cards": "#F39C12",
    "pricing_table": "#F1C40F",
    "product_showcase": "#E67E22",
    "menu_display": "#D68910",
    "service_grid": "#CA6F1E",
    # Navigation
    "header": "#95A5A6",
    "footer": "#7F8C8D",
    "breadcrumbs": "#AAB7B8",
    "page_header": "#839192",
    # Social Proof
    "testimonial_slider": "#AF7AC5",
    # CTA & Lead Gen
    "call_to_action_banner": "#EC7063",
    "lead_magnet": "#E74C3C",
    # Schema.org Rich Content
    "course_listing": "#5499C7",
    "event_listing": "#48C9B0",
    "job_listing": "#45B39D",
    "book_showcase": "#A569BD",
    "recipe_showcase": "#EB984E",
    "software_showcase": "#52BE80",
    # Scheduling
    "class_schedule": "#58D68D",
    "hours_display": "#52BE80",
    # Related Content
    "related_pages": "#85929E",
    "related_content": "#7B7D7D",
    "collection_tags_display": "#ABB2B9",
    # Blog & Portfolio
    "blog_listing": "#5DADE2",
    "portfolio_grid": "#AF7AC5",
    # Default
    "default": "#34495E",
}

# Section structured data mapping
# Maps section types to Schema.org types they contribute to the page
SECTION_STRUCTURED_DATA = {
    # LOCAL BUSINESS & CONTACT
    "contact_details": [
        "LocalBusiness.address",
        "LocalBusiness.telephone",
        "LocalBusiness.email",
        "ContactPoint",
    ],
    "hours_display": ["LocalBusiness.openingHoursSpecification", "OpeningHoursSpecification"],
    "map_embed": ["LocalBusiness.geo", "GeoCoordinates"],
    # NAVIGATION & STRUCTURE (page-level contributions)
    "header": ["WPHeader", "SiteNavigationElement"],
    "footer": ["WPFooter"],
    "breadcrumbs": ["BreadcrumbList", "WebPage.breadcrumb"],
    "page_header": ["WebPage.headline"],
    # CONTENT SECTIONS (contribute to WebPageElement)
    "hero": ["WebPageElement", "WebPage.mainEntity"],
    "intro_section": ["WebPageElement"],
    "rich_text_content": ["WebPageElement"],
    "call_to_action_banner": ["WebPageElement"],
    # LISTS & GRIDS
    "feature_grid": ["ItemList", "ListItem"],
    "timeline": ["ItemList", "ListItem"],
    "feature_showcase": ["ItemList", "ListItem"],
    "industry_grid": ["ItemList", "ListItem"],
    "team_showcase": ["ItemList", "Person"],
    # MEDIA
    "image_gallery": ["ImageGallery", "ImageObject"],
    "video_embed": [
        "VideoObject",
        "VideoObject.name",
        "VideoObject.description",
        "VideoObject.uploadDate",
    ],
    # ORGANIZATIONS & LOGOS
    "logo_cloud": ["Organization", "ItemList"],
    # FAQ & SUPPORT
    "faq": ["FAQPage", "Question", "Answer"],
    # COMMERCE
    "product_showcase": ["Product", "Product.offers", "Offer"],
    "pricing_cards": ["Product.offers", "Service.offers", "Offer"],
    "pricing_table": ["Product.offers", "Service.offers", "Offer"],
    "service_grid": ["Service", "Service.serviceType", "Service.provider"],
    "menu_display": ["FoodEstablishment.hasMenu", "Menu"],
    # SOCIAL PROOF
    "testimonial_slider": ["Organization.review", "LocalBusiness.review", "Review"],
    # SCHEMA.ORG RICH CONTENT
    "event_listing": ["Event", "Event.startDate", "Event.location"],
    "course_listing": ["Course", "Course.provider", "EducationalOrganization"],
    "job_listing": ["JobPosting", "JobPosting.hiringOrganization", "Organization"],
    "book_showcase": ["Book", "Book.author", "Person"],
    "recipe_showcase": ["Recipe", "Recipe.recipeIngredient", "Recipe.recipeInstructions"],
    "software_showcase": [
        "SoftwareApplication",
        "SoftwareApplication.applicationCategory",
        "SoftwareApplication.operatingSystem",
    ],
    # SCHEDULING
    "class_schedule": ["Event", "Event.startDate", "Event.endDate", "Event.location"],
    # BLOG & PORTFOLIO
    "blog_listing": ["BlogPosting", "Article", "Article.author", "Article.datePublished"],
    "portfolio_grid": ["CreativeWork", "CreativeWork.author", "CreativeWork.dateCreated"],
    # SECTIONS WITHOUT STRUCTURED DATA (presentational only)
    "stats_counter": [],
    "accordion": [],
    "tabs": [],
    "contact_form": [],
    "newsletter_signup": [],
    "lead_magnet": [],
    "related_pages": [],
    "related_content": [],
    "collection_tags_display": [],
}


def get_section_color(section_type: str) -> str:
    """Get color for a section type."""
    return SECTION_COLORS.get(section_type, SECTION_COLORS["default"])


def get_structured_data_for_section(section_type: str) -> list[str]:
    """Get structured data types that a section contributes to page head."""
    return SECTION_STRUCTURED_DATA.get(section_type, [])


# =============================================================================
# UNIVERSAL EXTRACTION SYSTEM (replaces hardcoded extraction)
# Research: PROJECT-INTERNAL/RESEARCH/VISUALIZATION-UNIVERSAL-SYSTEM/
# =============================================================================


def _singularize(key: str) -> str:
    """Convert plural array keys to singular component types.

    Examples:
        features -> feature
        testimonials -> testimonial
        faq_items -> faq_item
        menu_sections -> menu_section
        steps -> step
        categories -> category
    """
    if key.endswith("_items") or key.endswith("_sections"):
        return key[:-1]  # faq_items -> faq_item
    if key.endswith("ies"):
        return key[:-3] + "y"  # categories -> category
    if key.endswith("ses") or key.endswith("xes"):
        return key[:-2]  # classes -> class
    if key.endswith("s") and not key.endswith("ss"):
        return key[:-1]  # features -> feature
    return key


NAME_KEYS = [
    "name",
    "title",
    "label",
    "headline",
    "question",
    "metric",
    "author",
    "alt",
    "author_id",
    "category",
    "author_name",
    "slug",
    "text",
]


def resolve_display_name(item: dict, idx: int, component_type: str) -> str:
    """Find the best display name for any dict item.

    Priority:
    1. Check NAME_KEYS in order
    2. For nested author objects: check author.name
    3. Fallback: first non-empty string value in dict
    4. Last resort: "{ComponentType} {idx+1}"
    """
    # Check standard name keys
    for key in NAME_KEYS:
        val = item.get(key)
        if val and isinstance(val, str):
            return val[:100]

    # Nested author pattern (testimonials)
    author = item.get("author")
    if isinstance(author, dict):
        for key in NAME_KEYS:
            val = author.get(key)
            if val and isinstance(val, str):
                return val[:100]

    # Fallback: first non-empty string value
    for val in item.values():
        if isinstance(val, str) and val.strip():
            return val[:100]

    # Last resort
    return f"{component_type.replace('_', ' ').title()} {idx + 1}"


def extract_fields_universal(data: dict, skip_keys: set | None = None) -> dict:
    """Extract all scalar fields from a dict, skipping structural keys.

    Arrays of dicts emit only count (no flattening) - they become components.
    Nested dicts are flattened with underscore prefixes.

    Args:
        data: Dict to extract fields from
        skip_keys: Keys to skip (default: structural keys)

    Returns:
        Dict of scalar fields ready for visualization
    """
    if skip_keys is None:
        skip_keys = {"type", "id", "content", "variant", "style_config"}

    result = {}

    for key, value in data.items():
        if key in skip_keys:
            continue

        if isinstance(value, str):
            result[key] = value[:200]  # Truncate long strings
        elif isinstance(value, int | float | bool) or value is None:
            result[key] = value
        elif isinstance(value, list):
            if len(value) == 0:
                result[f"{key}_count"] = 0
            elif isinstance(value[0], dict):
                # Array of objects -> Component Detector handles these
                result[f"{key}_count"] = len(value)
            else:
                # Array of primitives (strings, numbers)
                result[key] = value
        elif isinstance(value, dict):
            # Flatten nested dict with underscore prefix
            nested = extract_fields_universal(value, skip_keys=set())
            for nk, nv in nested.items():
                result[f"{key}_{nk}"] = nv

    return result


def detect_components_universal(
    section_type: str,
    section_data: dict,
    lang_code: str,
) -> list[dict[str, Any]]:
    """Auto-detect arrays of objects and create components.

    Algorithm:
    1. Scan all values in section_data
    2. If value is list[dict] with len > 0 -> treat as component array
    3. For each item in array:
       a. Resolve display name via NAME_KEYS priority
       b. Extract all scalar fields
       c. Extract metadata (tags, salesFunnelId, salesFunnelLevel)
       d. Build component dict
    4. Return all components found

    This replaces the entire hardcoded extract_components_from_section()
    with universal auto-detection.
    """
    skip_keys = {
        "type",
        "id",
        "content",
        "variant",
        "style_config",
        "tags",
        "salesFunnelLevel",
        "salesFunnelId",
    }
    components = []

    for array_key, array_value in section_data.items():
        if array_key in skip_keys:
            continue
        if not isinstance(array_value, list) or len(array_value) == 0:
            continue
        if not isinstance(array_value[0], dict):
            continue

        # This is a component array
        component_type = _singularize(array_key)

        for idx, item in enumerate(array_value[:20]):  # Cap at 20 items
            if not isinstance(item, dict):
                continue

            display_name = resolve_display_name(item, idx, component_type)
            item_fields = extract_fields_universal(
                item, skip_keys={"tags", "salesFunnelId", "salesFunnelLevel"}
            )

            components.append(
                {
                    "id": f"{component_type}-{idx}",
                    "name": display_name,
                    "type": component_type,
                    "source_key": array_key,
                    "fields": item_fields,
                    "tags": item.get("tags", []),
                    "salesFunnelId": item.get("salesFunnelId", ""),
                    "salesFunnelLevel": item.get("salesFunnelLevel"),
                }
            )

    return components


def extract_sections_universal(
    lang_data: dict,
    lang_code: str,
    context: str = "page",
) -> list[dict[str, Any]]:
    """Universal section extractor for ANY page type.

    Handles all 4 YAML patterns:
      A) sections array with content wrapper
      B) sections array with direct fields
      C) flat structure (no sections array)
      D) collection metadata + sections

    Args:
        lang_data: Language-specific data dict (e.g., page_data["hr"])
        lang_code: Language code ("hr", "en", etc.)
        context: Page context ("page", "collection_page", "collection_item")

    Returns:
        List of section dicts ready for visualization
    """
    sections = []

    # --- STEP 1: Extract SEO section ---
    if "seo" in lang_data:
        seo = lang_data["seo"]
        sections.append(
            {
                "id": f"seo-{lang_code}",
                "title": f"SEO META ({lang_code.upper()})",
                "color": "#FFB84D",
                "type": "seo",
                "fields": {"language": lang_code.upper(), **extract_fields_universal(seo)},
                "structured_data": [],
            }
        )

    # --- STEP 2: Extract sections array (Patterns A & B) ---
    if "sections" in lang_data and isinstance(lang_data["sections"], list):
        for section in lang_data["sections"]:
            if not isinstance(section, dict):
                continue
            sections.append(_build_section_dict(section, lang_code))

    # --- STEP 3: Handle flat structure (Pattern C) ---
    known_structural = {
        "seo",
        "slug",
        "sections",
        "navigation",
        "title",
        "excerpt",
        "author",
        "tags",
    }

    for key, value in lang_data.items():
        if key in known_structural:
            continue

        if isinstance(value, dict):
            # Inline section-like object (e.g., "hero" in faq.yaml)
            sections.append(
                {
                    "id": f"{key}-{lang_code}",
                    "title": f"{key.upper().replace('_', ' ')} ({lang_code.upper()})",
                    "color": get_section_color(key),
                    "type": key,
                    "fields": {
                        "language": lang_code.upper(),
                        **extract_fields_universal(value),
                    },
                    "tags": value.get("tags", []),
                    "salesFunnelId": value.get("salesFunnelId", ""),
                    "salesFunnelLevel": value.get("salesFunnelLevel"),
                    "structured_data": get_structured_data_for_section(key),
                    "components": detect_components_universal(key, value, lang_code),
                }
            )

        elif isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
            # Flat array of items (e.g., "faq_items" in faq.yaml)
            section_type = key.replace("_items", "").replace("_list", "")
            components = []
            for idx, item in enumerate(value[:20]):
                if isinstance(item, dict):
                    components.append(
                        {
                            "id": f"{_singularize(key)}-{idx}",
                            "name": resolve_display_name(item, idx, _singularize(key)),
                            "type": _singularize(key),
                            "source_key": key,
                            "fields": extract_fields_universal(item),
                            "tags": item.get("tags", []),
                            "salesFunnelId": item.get("salesFunnelId", ""),
                            "salesFunnelLevel": item.get("salesFunnelLevel"),
                        }
                    )

            sections.append(
                {
                    "id": f"{key}-{lang_code}",
                    "title": f"{key.upper().replace('_', ' ')} ({lang_code.upper()})",
                    "color": get_section_color(section_type),
                    "type": section_type,
                    "fields": {
                        "language": lang_code.upper(),
                        f"{key}_count": len(value),
                    },
                    "tags": [],
                    "salesFunnelId": "",
                    "salesFunnelLevel": None,
                    "structured_data": get_structured_data_for_section(section_type),
                    "components": components,
                }
            )

    return sections


def _build_section_dict(section: dict, lang_code: str) -> dict:
    """Build a standard section dict from a YAML section entry.

    Handles both Pattern A (content wrapper) and Pattern B (direct fields).
    """
    section_type = section.get("type", "unknown")
    section_id = section.get("id", f"{section_type}-{lang_code}")

    # Determine data source: content wrapper or direct
    section_data = section.get("content", section)

    # Extract fields (scalars + counts only, no array flattening)
    fields = {"language": lang_code.upper()}
    fields.update(extract_fields_universal(section_data))

    # Extract components (auto-detect arrays of objects)
    components = detect_components_universal(section_type, section_data, lang_code)

    # Cascading metadata read (section level first, then content level)
    tags = section.get("tags") or section_data.get("tags", [])
    funnel_id = section.get("salesFunnelId") or section_data.get("salesFunnelId", "")
    funnel_level = section.get("salesFunnelLevel") or section_data.get("salesFunnelLevel")

    return {
        "id": section_id,
        "title": section_type.upper().replace("_", " "),
        "color": get_section_color(section_type),
        "type": section_type,
        "fields": fields,
        "tags": tags if isinstance(tags, list) else [],
        "salesFunnelId": funnel_id if isinstance(funnel_id, str) else "",
        "salesFunnelLevel": funnel_level,
        "structured_data": get_structured_data_for_section(section_type),
        "components": components,
    }


# =============================================================================
# OLD EXTRACTION FUNCTIONS - DELETED
# =============================================================================
# The old extract_components_from_section() function (224 lines) has been
# replaced by the universal extraction system:
#   - detect_components_universal() - auto-detects ANY component array
#   - resolve_display_name() - intelligently finds display names
#   - extract_fields_universal() - extracts all fields without hardcoding
#
# This change increases coverage from 19.6% (10/51 section types) to 100%
# and eliminates the need for code changes when adding new section types.


class VisualizeRequest(BaseModel):
    """Request model for visualizing YAML config."""

    yaml_content: str


class ConfigSection(BaseModel):
    """Represents a visual section of the config."""

    id: str
    title: str
    color: str
    fields: dict[str, Any]


class VisualizeResponse(BaseModel):
    """Response model for visualization data."""

    sections: list[ConfigSection]
    raw_data: dict[str, Any]


@app.get("/", response_class=HTMLResponse)
async def serve_main_ui():
    """Serve the main site builder UI."""
    html_file = FRONTEND_DIR / "site-builder.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Frontend not found")
    return FileResponse(html_file)


@app.get("/config-canvas", response_class=HTMLResponse)
async def serve_config_canvas():
    """Serve the config canvas viewer (testing tool)."""
    html_file = FRONTEND_DIR / "config-canvas.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Config canvas not found")
    return FileResponse(html_file)


@app.get("/graph-v2", response_class=HTMLResponse)
async def serve_graph_v2():
    """Serve Graph V2 (exact copy of site-builder for iterative enhancement)."""
    html_file = FRONTEND_DIR / "graph-v2.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Graph V2 not found")
    return FileResponse(html_file)


@app.get("/graph-multilang", response_class=HTMLResponse)
async def serve_graph_multilang():
    """Serve Multilingual Graph Visualization with Language Toggles."""
    html_file = FRONTEND_DIR / "graph-multilang.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Multilingual graph not found")
    return FileResponse(html_file)


@app.get("/test-visualization", response_class=HTMLResponse)
async def serve_test_visualization():
    """Serve Visualization Data Completeness Test."""
    html_file = FRONTEND_DIR / "test-visualization-data.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Test page not found")
    return FileResponse(html_file)


@app.get("/verify-fix", response_class=HTMLResponse)
async def serve_verify_fix():
    """Serve Empty String Fix Verification Test."""
    html_file = FRONTEND_DIR / "verify-fix.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Verification page not found")
    return FileResponse(html_file)


@app.get("/isometric", response_class=HTMLResponse)
async def serve_isometric_view():
    """Serve Isometric Multi-Language View (language plane selector)."""
    html_file = FRONTEND_DIR / "isometric-view.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Isometric view not found")
    return FileResponse(html_file)


@app.get("/precompiler", response_class=HTMLResponse)
async def serve_precompiler_ui():
    """Serve the precompiler dashboard UI for interactive issue resolution."""
    html_file = FRONTEND_DIR / "precompiler-ui.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="Precompiler UI not found")
    return FileResponse(html_file)


@app.get("/model-compiler", response_class=HTMLResponse)
async def serve_model_compiler():
    """Serve MODEL Compiler UI."""
    html_file = FRONTEND_DIR / "model-compiler.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="MODEL Compiler UI not found")
    return FileResponse(html_file)


@app.get("/model-inspector", response_class=HTMLResponse)
async def serve_model_inspector():
    """Serve MODEL Inspector UI."""
    html_file = FRONTEND_DIR / "model-inspector.html"
    if not html_file.exists():
        raise HTTPException(status_code=404, detail="MODEL Inspector UI not found")
    return FileResponse(html_file)


@app.get("/ai-inbox")
async def ai_inbox_page() -> FileResponse:
    """Serve the AI Conversation Inbox page."""
    return FileResponse(FRONTEND_DIR / "ai-inbox.html")


@app.get("/api/config/list-projects")
async def list_config_projects():
    """List available project names from config/ directory (simple format for dropdowns)."""
    config_dir = PROJECT_ROOT / "config"
    if not config_dir.exists():
        return []

    projects = []
    for item in config_dir.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            projects.append(item.name)

    return sorted(projects)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "ASTROFORGE Config Canvas"}


@app.get("/ai-status")
async def ai_status():
    """Check if Claude AI daemon is ready."""
    return {
        "ready": claude_daemon.is_ready(),
        "status": "online" if claude_daemon.is_ready() else "loading",
    }


@app.post("/api/visualize", response_model=VisualizeResponse)
async def visualize_config(request: VisualizeRequest):
    """Parse YAML and return structured visualization data.

    Args:
        request: VisualizeRequest containing YAML content

    Returns:
        VisualizeResponse with sections for visual rendering

    Raises:
        HTTPException: If YAML parsing fails
    """
    try:
        # Parse YAML
        config = yaml.safe_load(request.yaml_content)
        if not isinstance(config, dict):
            raise HTTPException(status_code=400, detail="YAML must be a dictionary")

        # Extract visual sections
        sections = []

        # Section 1: Project Metadata
        if any(key in config for key in ["project_name", "site_domain", "site_name"]):
            sections.append(
                ConfigSection(
                    id="metadata",
                    title="PROJECT METADATA",
                    color="#4A90E2",  # Blue
                    fields={
                        "project_name": config.get("project_name"),
                        "site_domain": config.get("site_domain"),
                        "site_name": config.get("site_name"),
                        "author": config.get("author"),
                    },
                )
            )

        # Section 2: Languages
        if "languages" in config:
            lang_data = config["languages"]
            sections.append(
                ConfigSection(
                    id="languages",
                    title="LANGUAGES",
                    color="#7B68EE",  # Purple
                    fields={
                        "languages": lang_data,
                        "default_language": config.get("default_language"),
                    },
                )
            )

        # Section 3: Navigation
        if "global_nav_links" in config:
            sections.append(
                ConfigSection(
                    id="navigation",
                    title="NAVIGATION",
                    color="#50C878",  # Green
                    fields={"global_nav_links": config.get("global_nav_links")},
                )
            )

        # Section 4: Social Profiles
        if "social_profiles" in config:
            sections.append(
                ConfigSection(
                    id="social",
                    title="SOCIAL PROFILES",
                    color="#FF6B6B",  # Red
                    fields={"social_profiles": config.get("social_profiles")},
                )
            )

        # Section 5: SEO & Schema.org
        if any(
            key in config for key in ["meta_description", "schema_org_identity", "canonical_domain"]
        ):
            sections.append(
                ConfigSection(
                    id="seo",
                    title="SEO & SCHEMA.ORG",
                    color="#FFB84D",  # Orange
                    fields={
                        "meta_description": config.get("meta_description"),
                        "canonical_domain": config.get("canonical_domain"),
                        "schema_org_identity": config.get("schema_org_identity"),
                    },
                )
            )

        # Section 6: Astro Config
        if "astro_config_defaults" in config:
            sections.append(
                ConfigSection(
                    id="astro",
                    title="ASTRO CONFIG",
                    color="#95A5A6",  # Gray
                    fields={"astro_config_defaults": config.get("astro_config_defaults")},
                )
            )

        return VisualizeResponse(sections=sections, raw_data=config)

    except yaml.YAMLError as e:
        raise HTTPException(status_code=400, detail=f"YAML parsing error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@app.get("/api/load-tejl")
async def load_tejl_config():
    """Load TEJL Agency reference config for testing."""
    tejl_config = PROJECT_ROOT / "config" / "tejl-agency" / "site_config.yaml"
    if not tejl_config.exists():
        raise HTTPException(status_code=404, detail="TEJL config not found")

    with open(tejl_config) as f:
        yaml_content = f.read()

    return {"yaml_content": yaml_content}


@app.get("/api/projects")
async def list_projects():
    """List all available projects in config/ directory."""
    config_dir = PROJECT_ROOT / "config"
    if not config_dir.exists():
        return {"projects": []}

    projects = []
    for item in config_dir.iterdir():
        if item.is_dir() and (item / "site_config.yaml").exists():
            projects.append(
                {
                    "id": item.name,
                    "name": item.name.replace("-", " ").replace("_", " ").title(),
                    "path": str(item),
                }
            )

    return {"projects": projects}


@app.get("/api/projects/{project_id}")
async def load_project(project_id: str):
    """Load complete project with config and all pages."""
    project_dir = PROJECT_ROOT / "config" / project_id

    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found")

    # Load site config
    site_config_path = project_dir / "site_config.yaml"
    if not site_config_path.exists():
        raise HTTPException(status_code=404, detail="site_config.yaml not found")

    with open(site_config_path) as f:
        site_config = yaml.safe_load(f.read())

    # Load all pages
    pages_dir = project_dir / "pages"
    pages = []

    if pages_dir.exists():
        for page_file in pages_dir.glob("*.yaml"):
            with open(page_file) as f:
                page_data = yaml.safe_load(f.read())

            # Extract sections for visualization
            page_sections = extract_page_sections(page_data)

            pages.append(
                {
                    "type": "page",
                    "id": page_data.get("page_id", page_file.stem),
                    "name": page_file.stem.replace("-", " ").replace("_", " ").title(),
                    "path": f"/{page_data.get('page_id', page_file.stem)}"
                    if page_data.get("page_id") != "home"
                    else "/",
                    "languages": [
                        k for k in page_data.keys() if k not in ["page_id", "is_home", "tags"]
                    ],
                    "file_path": str(page_file),
                    "structure": {"sections": page_sections},
                    "raw_data": page_data,
                }
            )

    # Extract config sections
    config_sections = extract_config_sections(site_config)

    components = [
        {
            "type": "config",
            "id": "site_config",
            "name": site_config.get("site_name", project_id.title()),
            "languages": [lang["code"] for lang in site_config.get("languages", [])],
            "file_path": str(site_config_path),
            "structure": {"sections": config_sections},
            "raw_data": site_config,
        }
    ] + pages

    return {
        "project": {
            "id": project_id,
            "name": project_id.replace("-", " ").replace("_", " ").title(),
            "config": site_config,
            "components": components,
        }
    }


@app.get("/api/synthetic/list")
async def list_synthetic_projects():
    """List available synthetic test projects for performance benchmarking (WO-033)."""
    synthetic_dir = PROJECT_ROOT / "tests" / "fixtures" / "synthetic"
    if not synthetic_dir.exists():
        return {"projects": []}

    projects = []
    for json_file in sorted(synthetic_dir.glob("synthetic_*_pages.json")):
        # Extract size from filename: synthetic_50_pages.json -> 50
        size_str = json_file.stem.split("_")[1]
        try:
            size = int(size_str)
            projects.append(
                {
                    "id": f"synthetic_{size}",
                    "name": f"Synthetic ({size} pages)",
                    "size": size,
                    "path": str(json_file),
                }
            )
        except (ValueError, IndexError):
            continue

    return {"projects": projects}


@app.get("/api/synthetic/{size}")
async def load_synthetic_project(size: int):
    """Load synthetic project for performance testing (WO-033 Phase 2)."""
    synthetic_file = (
        PROJECT_ROOT / "tests" / "fixtures" / "synthetic" / f"synthetic_{size}_pages.json"
    )

    if not synthetic_file.exists():
        raise HTTPException(
            status_code=404, detail=f"Synthetic project with {size} pages not found"
        )

    try:
        with open(synthetic_file) as f:
            data = json.load(f)
        return data
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse synthetic data: {e}")


def extract_page_sections(page_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract visual sections from page YAML data (ALL page types).

    Uses universal extraction system to handle any YAML structure.
    """
    sections = []
    page_meta_keys = {"page_id", "is_home", "tags", "schema_type", "is_conversion_page"}

    for key, value in page_data.items():
        if key in page_meta_keys or not isinstance(value, dict):
            continue
        sections.extend(extract_sections_universal(value, key, context="page"))

    return sections


class ParseFolderRequest(BaseModel):
    """Request to parse folder contents (in-memory)."""

    site_config_yaml: str
    pages: list[
        dict[str, Any]
    ]  # [{"id": "home", "yaml": "...", "collection_items": [{"id": "item1", "yaml": "..."}, ...]}, ...]


def calculate_url_depth(
    page_data: dict[str, Any], page_id: str, is_collection_item: bool = False
) -> int:
    """Calculate actual URL depth based on slug structure.

    With URL flattening (ADR-005):
    - Collection items are at L1: /{item-slug}/
    - Regular pages are at their slug depth
    - Home is at L0: /
    """
    if page_id == "home":
        return 0  # Home is L0

    if is_collection_item:
        # Collection items are FLATTENED to L1 (/{slug}/)
        return 1

    # For regular pages, check slug depth
    # Get first language's slug to determine depth
    for key, value in page_data.items():
        if key in [
            "page_id",
            "is_home",
            "tags",
            "collection_type",
            "schema_type",
            "categories",
            "pagination",
        ]:
            continue
        if isinstance(value, dict) and "slug" in value:
            slug = value["slug"]
            if not slug or slug == "":
                return 1  # Root level
            # Count slashes to determine depth
            depth = slug.count("/") + 1
            return depth

    # Fallback: assume L1
    return 1


@app.post("/api/parse-folder")
async def parse_folder(request: ParseFolderRequest):
    """Parse site config, pages, and collections from YAML strings (no disk access)."""
    try:
        print("[PARSE FOLDER] Parsing site config...")
        # Parse site config
        site_config = yaml.safe_load(request.site_config_yaml)

        if not isinstance(site_config, dict):
            raise HTTPException(
                status_code=400,
                detail=f"site_config must be a dict, got {type(site_config).__name__}: {str(site_config)[:200]}",
            )

        # Extract config sections
        config_sections = extract_config_sections(site_config)

        components = [
            {
                "type": "config",
                "id": "site_config",
                "name": site_config.get("site_name", "Site Config"),
                "languages": [lang["code"] for lang in site_config.get("languages", [])],
                "level": 0,  # L0 - Root config
                "page_category": "config",
                "structure": {"sections": config_sections},
                "raw_data": site_config,
            }
        ]

        # Parse all pages
        for page_info in request.pages:
            page_id = page_info["id"]
            page_yaml = page_info["yaml"]
            collection_items = page_info.get("collection_items", [])

            print(f"[PARSE FOLDER] Parsing page: {page_id}")
            page_data = yaml.safe_load(page_yaml)

            if not isinstance(page_data, dict):
                print(
                    f"[PARSE FOLDER] ❌ ERROR: page_data for {page_id} is {type(page_data).__name__}, not dict"
                )
                print(
                    f"[PARSE FOLDER] page_yaml preview: {page_yaml[:200] if isinstance(page_yaml, str) else page_yaml}"
                )
                raise HTTPException(
                    status_code=400,
                    detail=f"Page {page_id} YAML must parse to dict, got {type(page_data).__name__}: {str(page_data)[:200]}",
                )

            # Check if this page is a collection
            is_collection = "collection_type" in page_data

            if is_collection:
                # This is a COLLECTION INDEX PAGE
                collection_sections = extract_collection_page_sections(page_data)

                # Collection index pages are always at L1: /{collection}/
                components.append(
                    {
                        "type": "collection_page",
                        "id": page_id,
                        "name": page_id.replace("-", " ").replace("_", " ").title(),
                        "collection_type": page_data.get("collection_type"),
                        "path": f"/{page_id}/",
                        "languages": [
                            k
                            for k in page_data.keys()
                            if k
                            not in [
                                "page_id",
                                "collection_type",
                                "schema_type",
                                "categories",
                                "pagination",
                                "generate_listing",
                                "url_config",
                                "item_layout",
                                "listing_layout",
                                "category_layout",
                                "default_author",
                                "breadcrumb_labels",
                            ]
                        ],
                        "level": 1,  # Collection indices are at L1
                        "page_category": "collection_index",
                        "structure": {"sections": collection_sections},
                        "raw_data": page_data,
                    }
                )

                # Parse COLLECTION CONTENT ITEMS (FLATTENED to L1)
                for item_info in collection_items:
                    item_id = item_info["id"]
                    item_yaml = item_info["yaml"]

                    print(f"[PARSE FOLDER] Parsing collection item: {page_id}/{item_id}")
                    item_data = yaml.safe_load(item_yaml)

                    if not isinstance(item_data, dict):
                        print(
                            f"[PARSE FOLDER] ❌ ERROR: item_data for {page_id}/{item_id} is {type(item_data).__name__}"
                        )
                        print(
                            f"[PARSE FOLDER] item_yaml preview: {item_yaml[:200] if isinstance(item_yaml, str) else item_yaml}"
                        )
                        raise HTTPException(
                            status_code=400,
                            detail=f"Collection item {page_id}/{item_id} YAML must parse to dict, got {type(item_data).__name__}",
                        )

                    item_sections = extract_collection_item_sections(item_data, page_id)

                    # Get item slug from first language
                    item_slug = None
                    for key, value in item_data.items():
                        if key not in [
                            "date_published",
                            "date_modified",
                            "post_type",
                            "is_featured",
                            "is_draft",
                            "category_id",
                        ] and isinstance(value, dict):
                            item_slug = value.get("slug", item_id)
                            break

                    if not item_slug:
                        item_slug = item_id

                    components.append(
                        {
                            "type": "collection_item",
                            "id": f"{page_id}_{item_id}",
                            "name": item_id.replace("-", " ").replace("_", " ").title(),
                            "collection_name": page_id,
                            "path": f"/{item_slug}/",  # FLATTENED: /{slug}/ not /{collection}/{slug}/
                            "languages": [
                                k
                                for k in item_data.keys()
                                if k
                                not in [
                                    "date_published",
                                    "date_modified",
                                    "post_type",
                                    "is_featured",
                                    "is_draft",
                                    "category_id",
                                ]
                            ],
                            "level": 1,  # Collection items FLATTENED to L1 (ADR-005)
                            "page_category": "collection_content",
                            "structure": {"sections": item_sections},
                            "raw_data": item_data,
                        }
                    )
            else:
                # REGULAR PAGE - calculate actual URL depth
                page_sections = extract_page_sections(page_data)
                url_depth = calculate_url_depth(page_data, page_id, is_collection_item=False)

                # Determine path from slug
                page_path = "/"
                if page_id != "home":
                    # Get slug from first language
                    for key, value in page_data.items():
                        if key not in ["page_id", "is_home", "tags"] and isinstance(value, dict):
                            slug = value.get("slug")
                            if slug:
                                page_path = f"/{slug}/"
                            else:
                                page_path = f"/{page_id}/"
                            break

                components.append(
                    {
                        "type": "page",
                        "id": page_id,
                        "name": page_id.replace("-", " ").replace("_", " ").title(),
                        "path": page_path,
                        "languages": [
                            k for k in page_data.keys() if k not in ["page_id", "is_home", "tags"]
                        ],
                        "level": url_depth,  # Actual URL depth
                        "page_category": "regular_page",
                        "structure": {"sections": page_sections},
                        "raw_data": page_data,
                    }
                )

        return {
            "project": {
                "id": "loaded_folder",
                "name": "Loaded Folder",
                "config": site_config,
                "components": components,
            }
        }

    except yaml.YAMLError as e:
        raise HTTPException(status_code=400, detail=f"YAML parsing error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parse failed: {str(e)}")


def extract_collection_page_sections(page_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract visual sections from collection page.

    Uses universal extraction system with collection-specific metadata handling.
    """
    sections = []

    # Collection metadata (page-level, stays specific)
    sections.append(
        {
            "id": "collection_meta",
            "title": "COLLECTION METADATA",
            "color": "#ED8936",
            "type": "collection_meta",
            "fields": {
                "collection_type": page_data.get("collection_type", ""),
                "schema_type": page_data.get("schema_type", ""),
            },
            "structured_data": [],
        }
    )

    # Categories (if present)
    if "categories" in page_data:
        categories = page_data["categories"]
        sections.append(
            {
                "id": "categories",
                "title": "CATEGORIES",
                "color": "#48BB78",
                "type": "categories",
                "fields": {
                    "count": len(categories),
                    "categories": ", ".join([cat.get("id", "") for cat in categories]),
                },
                "structured_data": [],
            }
        )

    # Pagination (if present)
    if "pagination" in page_data:
        pagination = page_data["pagination"]
        sections.append(
            {
                "id": "pagination",
                "title": "PAGINATION",
                "color": "#4299E1",
                "type": "pagination",
                "fields": {
                    "enabled": pagination.get("enabled", False),
                    "items_per_page": pagination.get("items_per_page", "N/A"),
                },
                "structured_data": [],
            }
        )

    # Language-specific content -> USE UNIVERSAL EXTRACTOR
    collection_meta_keys = {
        "page_id",
        "collection_type",
        "schema_type",
        "categories",
        "pagination",
        "generate_listing",
        "url_config",
        "item_layout",
        "listing_layout",
        "category_layout",
        "default_author",
        "breadcrumb_labels",
    }

    for key, value in page_data.items():
        if key in collection_meta_keys or not isinstance(value, dict):
            continue
        sections.extend(extract_sections_universal(value, key, context="collection_page"))

    return sections


def extract_collection_item_sections(
    item_data: dict[str, Any], collection_name: str
) -> list[dict[str, Any]]:
    """Extract visual sections from collection item.

    Uses universal extraction system with item-specific metadata handling.
    """
    sections = []

    # Item metadata (all non-dict fields at top level)
    metadata_fields = extract_fields_universal(
        {k: v for k, v in item_data.items() if not isinstance(v, dict) and k not in ("page_id",)}
    )
    sections.append(
        {
            "id": "item_meta",
            "title": f"{collection_name.upper()} ITEM METADATA",
            "color": "#ED8936",
            "type": "item_meta",
            "fields": metadata_fields,
            "structured_data": [],
        }
    )

    # Language-specific content -> USE UNIVERSAL EXTRACTOR
    item_meta_keys = {
        "date_published",
        "date_modified",
        "post_type",
        "is_featured",
        "is_draft",
        "category_id",
    }

    for key, value in item_data.items():
        if key in item_meta_keys or not isinstance(value, dict):
            continue
        sections.extend(extract_sections_universal(value, key, context="collection_item"))

    return sections


class ModifyInMemoryRequest(BaseModel):
    """Request to modify YAML in memory (no disk writes)."""

    current_yaml: str
    file_type: str  # "site_config" or "page"
    prompt: str


@app.post("/api/modify-in-memory")
async def modify_in_memory(request: ModifyInMemoryRequest):
    """Modify YAML using AI without saving to disk."""
    # Check if daemon is ready
    if not claude_daemon.is_ready():
        raise HTTPException(
            status_code=503, detail="AI is still loading. Please wait a moment and try again."
        )

    # Validate current YAML syntax
    try:
        yaml.safe_load(request.current_yaml)
    except yaml.YAMLError as e:
        raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")

    # Build AI prompt for modification
    ai_prompt = f"""You are modifying an ASTROFORGE config file.

FILE TYPE: {request.file_type}

CURRENT CONTENT (YAML):
```yaml
{request.current_yaml}
```

USER REQUEST:
{request.prompt}

YOUR TASK:
1. Analyze the current config structure
2. Understand what the user wants to change/add/remove
3. Make ONLY the requested changes
4. Preserve all existing structure and content that's not being changed
5. Return the complete MODIFIED YAML

CRITICAL RULES:
- Return ONLY pure YAML (no markdown blocks, no explanations)
- Preserve the exact structure and formatting style
- Keep all comments that existed
- Maintain proper indentation (2 spaces)
- If adding new sections, follow the existing section patterns
- If modifying text, preserve the language and tone

EXAMPLES OF CHANGES:
- "add a pricing section" → Add pricing_cards or pricing_table section
- "change the headline to X" → Find hero section, change headline field
- "remove the testimonials" → Remove testimonial_slider section
- "add a new feature" → Add item to features array in feature_grid

OUTPUT FORMAT:
Pure YAML starting immediately with the first key. No code blocks, no explanations."""

    try:
        # Use Claude to modify
        modified_yaml = claude_daemon.generate_config(ai_prompt, timeout=120)

        # Clean markdown blocks if present
        if "```yaml" in modified_yaml:
            modified_yaml = modified_yaml.split("```yaml")[1].split("```")[0].strip()
        elif "```" in modified_yaml:
            parts = modified_yaml.split("```")
            if len(parts) >= 3:
                modified_yaml = parts[1].strip()

        # Validate YAML
        modified_data = yaml.safe_load(modified_yaml)

        # Extract sections for visualization
        if request.file_type == "page":
            sections = extract_page_sections(modified_data)
        else:
            sections = extract_config_sections(modified_data)

        return {
            "success": True,
            "message": f"Successfully modified {request.file_type}",
            "modified_yaml": modified_yaml,
            "sections": sections,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to modify: {str(e)}")


class ModifyEntireSiteRequest(BaseModel):
    """Request to operate on entire site (all files in memory)."""

    site_config_yaml: str
    pages: list[dict[str, Any]]  # [{"id": "home", "yaml": "...", "collection_items": [...]}, ...]
    prompt: str


@app.post("/api/modify-entire-site")
async def modify_entire_site(request: ModifyEntireSiteRequest):
    """Process user request on entire site (create pages, modify multiple files, answer questions)."""
    # Check if daemon is ready
    if not claude_daemon.is_ready():
        raise HTTPException(
            status_code=503, detail="AI is still loading. Please wait a moment and try again."
        )

    # Build comprehensive site context for AI
    site_summary = {
        "site_config": yaml.safe_load(request.site_config_yaml),
        "pages": {},
        "collection_pages": {},
    }

    # Parse pages and separate regular pages from collection pages
    for page_info in request.pages:
        page_id = page_info["id"]
        page_data = yaml.safe_load(page_info["yaml"])
        collection_items = page_info.get("collection_items", [])

        if "collection_type" in page_data:
            # Collection page
            site_summary["collection_pages"][page_id] = {
                "page": page_data,
                "items": {item["id"]: yaml.safe_load(item["yaml"]) for item in collection_items},
            }
        else:
            # Regular page
            site_summary["pages"][page_id] = page_data

    # Build AI prompt for entire site operation
    ai_prompt = f"""You are processing a request on an ASTROFORGE website config (in-memory).

SITE STRUCTURE:
- Site Config: site_config.yaml
- Regular Pages: {list(site_summary["pages"].keys())}
- Collection Pages: {list(site_summary["collection_pages"].keys()) if site_summary["collection_pages"] else "None"}

USER REQUEST:
{request.prompt}

SITE CONFIG:
```yaml
{request.site_config_yaml}
```

PAGES AVAILABLE:
{chr(10).join([f"- {pid}: {list(page_data.keys())} languages" for pid, page_data in site_summary["pages"].items()])}

COLLECTIONS AVAILABLE:
{chr(10).join([f"- {cname}: {len(cdata['items'])} items" for cname, cdata in site_summary["collection_pages"].items()]) if site_summary["collection_pages"] else "None"}

YOUR TASK:
🚨 **DEFAULT TO ACTION - NEVER ASK QUESTIONS** 🚨

**CRITICAL RULE:** If the user says "add", "create", "modify", "update", "change", "fix" or similar ACTION VERBS, you MUST return modified_files or new_files. DO NOT ASK FOR PERMISSION. DO NOT PROVIDE ANALYSIS ONLY. EXECUTE THE CHANGES.

**ONLY use "query" operation if:**
- User explicitly asks "how many", "what", "show me", "list" WITHOUT any action verb
- User is clearly just asking for information

**Otherwise:** ALWAYS return modifications in the JSON response.

Operation types:
1. **Query/Scan**: ONLY if purely informational question with NO action verbs
2. **Create New Page**: Generate YAML for new page
3. **Create New Collection**: Generate collection config + items
4. **Modify Existing**: Return ALL modified files (don't ask, just do it)
5. **Multi-file Changes**: Return ALL modifications across multiple files

**IF USER SAYS "add structured data" → RETURN modified_files WITH THE ADDED DATA**
**IF USER SAYS "create page" → RETURN new_files WITH THE PAGE**
**IF USER SAYS "fix" or "update" → RETURN modified_files WITH THE FIX**

NEVER respond with just analysis and a question. ALWAYS include the actual changes.

RESPONSE FORMAT (JSON):
{{
  "operation": "query" | "create_page" | "create_collection" | "modify_files" | "multi_operation",
  "message": "Human-readable response or explanation",
  "new_files": [
    {{
      "file_type": "page" | "collection_config" | "collection_item",
      "file_id": "page_id or item_id",
      "collection_name": "collection_name (for collection files)",
      "yaml": "YAML content"
    }}
  ],
  "modified_files": [
    {{
      "file_type": "site_config" | "page" | "collection_config" | "collection_item",
      "file_id": "file identifier",
      "collection_name": "collection_name (for collection files)",
      "yaml": "Modified YAML content"
    }}
  ]
}}

EXAMPLES:

**User: "How many pages use the hero section?"** (QUERY - no action verb)
Response:
{{
  "operation": "query",
  "message": "3 pages use the hero section: home, about, services",
  "new_files": [],
  "modified_files": []
}}

**User: "Add structured data to the FAQ page"** (ACTION - must return modified_files)
Response:
{{
  "operation": "modify_files",
  "message": "Added FAQPage schema with structured data to FAQ page",
  "new_files": [],
  "modified_files": [
    {{
      "file_type": "page",
      "file_id": "faq",
      "yaml": "page_id: faq\\nschema_type: FAQPage\\nhr:\\n  seo:\\n    title: FAQ\\n..."
    }}
  ]
}}

**User: "Create a new page called FAQ with 5 common questions"**
Response:
{{
  "operation": "create_page",
  "message": "Created FAQ page with 5 questions",
  "new_files": [
    {{
      "file_type": "page",
      "file_id": "faq",
      "yaml": "page_id: faq\\nhr:\\n  seo:\\n    title: FAQ\\n..."
    }}
  ],
  "modified_files": []
}}

**User: "Create a new collection called testimonials with 3 customer reviews"**
Response:
{{
  "operation": "create_collection",
  "message": "Created testimonials collection with 3 reviews",
  "new_files": [
    {{
      "file_type": "collection_config",
      "collection_name": "testimonials",
      "yaml": "collection_type: testimonials\\n..."
    }},
    {{
      "file_type": "collection_item",
      "file_id": "john-doe-review",
      "collection_name": "testimonials",
      "yaml": "hr:\\n  title: Excellent Service\\n..."
    }},
    ...
  ],
  "modified_files": []
}}

OUTPUT: Pure JSON only, no explanations before or after."""

    try:
        # Use Claude to process entire site operation
        print(f"[ENTIRE SITE] Sending prompt to Claude (length: {len(ai_prompt)})")
        response_text = claude_daemon.generate_config(ai_prompt, timeout=180)
        print(f"[ENTIRE SITE] Received response from Claude (length: {len(response_text)})")

        # Log first 500 chars of response for debugging
        print(f"[ENTIRE SITE] Response preview: {response_text[:500]}...")

        # Extract JSON from response
        if "```json" in response_text:
            json_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            parts = response_text.split("```")
            if len(parts) >= 3:
                json_text = parts[1].strip()
            else:
                json_text = response_text
        else:
            json_text = response_text

        print(f"[ENTIRE SITE] Extracted JSON (length: {len(json_text)})")

        # Parse JSON response
        import json

        try:
            ai_response = json.loads(json_text)
        except json.JSONDecodeError as e:
            print(f"[ENTIRE SITE] ❌ JSON Parse Error: {e}")
            print(f"[ENTIRE SITE] Failed JSON text: {json_text[:1000]}")
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "Failed to parse AI response as JSON",
                    "json_error": str(e),
                    "response_preview": response_text[:500],
                    "json_text_preview": json_text[:500],
                },
            )

        print("[ENTIRE SITE] ✅ Successfully parsed JSON response")
        print(f"[ENTIRE SITE] Operation: {ai_response.get('operation')}")
        print(f"[ENTIRE SITE] New files: {len(ai_response.get('new_files', []))}")
        print(f"[ENTIRE SITE] Modified files: {len(ai_response.get('modified_files', []))}")

        return {
            "success": True,
            "operation": ai_response.get("operation", "unknown"),
            "message": ai_response.get("message", ""),
            "new_files": ai_response.get("new_files", []),
            "modified_files": ai_response.get("modified_files", []),
        }

    except HTTPException:
        raise  # Re-raise HTTPExceptions as-is
    except Exception as e:
        print(f"[ENTIRE SITE] ❌ Unexpected error: {e}")
        import traceback

        traceback.print_exc()
        raise HTTPException(
            status_code=500, detail=f"Failed to process entire site operation: {str(e)}"
        )


class ModifyConfigRequest(BaseModel):
    """Request to modify a config file via AI."""

    project_id: str
    file_type: str  # "site_config" or "page"
    file_id: str  # "site_config" or page_id like "home"
    prompt: str  # What to change/add/remove


@app.post("/api/modify-config")
async def modify_config(request: ModifyConfigRequest):
    """Modify a config file using AI based on user prompt."""
    # Check if daemon is ready
    if not claude_daemon.is_ready():
        raise HTTPException(
            status_code=503, detail="AI is still loading. Please wait a moment and try again."
        )

    project_dir = PROJECT_ROOT / "config" / request.project_id
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")

    # Determine file path
    if request.file_type == "site_config":
        file_path = project_dir / "site_config.yaml"
    elif request.file_type == "page":
        file_path = project_dir / "pages" / f"{request.file_id}.yaml"
    else:
        raise HTTPException(status_code=400, detail="Invalid file_type")

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Config file not found")

    # Read current config
    with open(file_path) as f:
        current_yaml = f.read()
        yaml.safe_load(current_yaml)  # Validate YAML syntax

    # Build AI prompt for modification
    ai_prompt = f"""You are modifying an existing ASTROFORGE config file.

CURRENT FILE: {file_path.name}
FILE TYPE: {request.file_type}

CURRENT CONTENT (YAML):
```yaml
{current_yaml}
```

USER REQUEST:
{request.prompt}

YOUR TASK:
1. Analyze the current config structure
2. Understand what the user wants to change/add/remove
3. Make ONLY the requested changes
4. Preserve all existing structure and content that's not being changed
5. Return the complete MODIFIED YAML

CRITICAL RULES:
- Return ONLY pure YAML (no markdown blocks, no explanations)
- Preserve the exact structure and formatting style
- Keep all comments that existed
- Maintain proper indentation (2 spaces)
- If adding new sections, follow the existing section patterns
- If modifying text, preserve the language and tone

EXAMPLES OF CHANGES:
- "add a pricing section" → Add pricing_cards or pricing_table section
- "change the headline to X" → Find hero section, change headline field
- "remove the testimonials" → Remove testimonial_slider section
- "add a new feature" → Add item to features array in feature_grid

OUTPUT FORMAT:
Pure YAML starting immediately with the first key. No code blocks, no explanations."""

    try:
        # Use Claude to modify
        modified_yaml = claude_daemon.generate_config(ai_prompt, timeout=120)

        # Clean markdown blocks if present
        if "```yaml" in modified_yaml:
            modified_yaml = modified_yaml.split("```yaml")[1].split("```")[0].strip()
        elif "```" in modified_yaml:
            parts = modified_yaml.split("```")
            if len(parts) >= 3:
                modified_yaml = parts[1].strip()

        # Validate YAML
        modified_data = yaml.safe_load(modified_yaml)

        # Save to file
        with open(file_path, "w") as f:
            f.write(modified_yaml)

        # Re-extract sections for visualization
        if request.file_type == "page":
            sections = extract_page_sections(modified_data)
        else:
            sections = extract_config_sections(modified_data)

        return {
            "success": True,
            "message": f"Successfully modified {file_path.name}",
            "file_path": str(file_path),
            "sections": sections,
            "yaml_content": modified_yaml,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to modify config: {str(e)}")


class SaveConfigRequest(BaseModel):
    """Request to save modified config to disk."""

    project_id: str
    file_path: str  # Relative path like "pages/home.yaml" or "site_config.yaml"
    content: str  # YAML content to save
    config_type: str  # "site", "page", or "collection_item"
    validate_only: bool = False  # If True, only validate without saving


@app.post("/api/save-config")
async def save_config(request: SaveConfigRequest):
    """Save modified config to disk with validation and backup.

    This endpoint:
    1. Validates YAML syntax
    2. Validates against Pydantic models
    3. Creates backup of existing file
    4. Writes atomically to disk
    5. Cleans up old backups

    Args:
        request: SaveConfigRequest with project_id, file_path, content, config_type

    Returns:
        {
            "success": bool,
            "message": str,
            "validation_passed": bool,
            "validation_errors": list[str],
            "backup_created": str | None,
            "file_written": bool,
            "bytes_written": int
        }
    """
    # Resolve absolute file path
    project_dir = PROJECT_ROOT / "config" / request.project_id
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail=f"Project not found: {request.project_id}")

    target_file = project_dir / request.file_path

    # Validate parent directory exists
    if not target_file.parent.exists():
        raise HTTPException(
            status_code=404, detail=f"Parent directory does not exist: {target_file.parent}"
        )

    # Step 1: Validate YAML syntax and Pydantic models
    is_valid, validation_errors = validate_before_write(
        request.content,
        request.config_type,  # type: ignore
    )

    if not is_valid:
        return {
            "success": False,
            "message": "Validation failed",
            "validation_passed": False,
            "validation_errors": validation_errors,
            "backup_created": None,
            "file_written": False,
            "bytes_written": 0,
        }

    # If validate_only mode, stop here
    if request.validate_only:
        return {
            "success": True,
            "message": "Validation passed (dry-run mode)",
            "validation_passed": True,
            "validation_errors": [],
            "backup_created": None,
            "file_written": False,
            "bytes_written": 0,
        }

    # Step 2: Write to disk with backup
    try:
        write_result = write_config_atomic(
            target_file,
            request.content,
            create_backup_file=True,
            cleanup_backups=True,
            keep_backup_count=10,
        )

        if write_result["success"]:
            return {
                "success": True,
                "message": f"Successfully saved {target_file.name}",
                "validation_passed": True,
                "validation_errors": [],
                "backup_created": write_result["backup_path"],
                "file_written": True,
                "bytes_written": write_result["bytes_written"],
                "backups_cleaned": write_result["backups_cleaned"],
            }
        else:
            raise HTTPException(status_code=500, detail=write_result["message"])

    except Exception as e:
        logger.error(f"Failed to save config: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")


class GenerateConfigRequest(BaseModel):
    """Request model for AI config generation."""

    prompt: str
    strictness: int = 2
    is_demo: bool = True


class GenerateSiteRequest(BaseModel):
    """Request model for AI site generation."""

    prompt: str
    strictness: int = 2
    is_demo: bool = True


@app.post("/api/generate-config")
async def generate_config(request: GenerateConfigRequest):
    """Generate config using headless Claude Code.

    Languages and all options are parsed from the prompt itself.
    """
    import sys

    sys.path.insert(0, str(PROJECT_ROOT))
    from src_py.config_models.site import SiteConfigModel

    # Check if daemon is ready
    if not claude_daemon.is_ready():
        raise HTTPException(
            status_code=503, detail="AI is still loading. Please wait a moment and try again."
        )

    # Build MCP-aware prompt that tells Claude to query the MCP server
    prompt = f"""You are generating a site_config.yaml file for the ASTROFORGE static site framework.

You have access to the 'astroforge-config' MCP server with complete schema documentation and AI generation guides.

USER REQUEST:
{request.prompt}

CRITICAL REQUIREMENTS:
1. Output MUST be pure YAML (no markdown blocks, no explanations, no comments at start)
2. Output MUST validate against SiteConfigModel schema
3. You MUST use validate_yaml_config tool BEFORE returning your output
4. If validation fails, fix the errors and validate again
5. Only return output after validation passes

MANDATORY WORKFLOW:
Step 1: Query config://models/SiteConfigModel/schema to get complete schema
Step 2: Read docs://ai-guide/STRICTNESS-LEVELS for Schema.org generation requirements
Step 3: Read docs://ai-guide/SYNTAX-RULES for YAML requirements
Step 4: Read docs://ai-guide/SCHEMA-REFERENCE for field details
Step 5: Parse user request (business name, type, location, languages)
Step 6: Generate complete YAML config following strictness level
Step 7: Validate using validate_yaml_config tool
Step 8: If validation fails, fix and repeat step 7
Step 9: Return ONLY valid YAML after validation passes

STRICTNESS LEVEL: {request.strictness}
CRITICAL - You MUST read docs://ai-guide/STRICTNESS-LEVELS and follow it:
- Level 1 (Basic): type, name, description only
- Level 2 (Standard): + address, contact_point, price_range, same_as
- Level 3 (Strict/Complete): + ALL type-specific fields (openingHours, servesCuisine, hasOfferCatalog, knowsAbout, geo, founding_date, etc.)

For Level 3, you MUST include:
- founding_date (ISO date)
- geo (latitude/longitude)
- All business-type-specific fields (read STRICTNESS-LEVELS.md for your business type)
- openingHours (for local businesses)
- Complete contact information
- Rich descriptions (2-3 sentences minimum)

PARSING INSTRUCTIONS:
Extract from user request:
- Business name (look for "called", "named", "for a", etc.)
- Business type (bakery, agency, restaurant, shop, etc.)
- Location (if mentioned - REQUIRED for geo coordinates at level 3)
- Languages (look for "croatian", "english", "german", "two languages", etc.)
  - Language codes: en (English), hr (Croatian), de (German), es (Spanish), fr (French)
  - If not specified, default to English (en)

GENERATION OPTIONS:
- Strictness: {request.strictness} (1=basic, 2=standard, 3=complete)
- Demo mode: {request.is_demo}

OUTPUT FORMAT:
Pure YAML starting immediately with field names. NO markdown, NO code blocks, NO explanations.

Example of CORRECT format:
project_name: my_business
site_domain: https://www.example.com
site_name: My Business
...

Example of WRONG format:
```yaml
project_name: my_business
```

or

Here's your config:
project_name: my_business

Return pure YAML only, validated with validate_yaml_config tool."""

    try:
        # Use headless Claude to generate (3 min timeout)
        response = claude_daemon.generate_config(prompt, timeout=180)

        # Extract YAML
        yaml_content = response.strip()
        if "```yaml" in yaml_content:
            yaml_content = yaml_content.split("```yaml")[1].split("```")[0].strip()
        elif "```" in yaml_content:
            parts = yaml_content.split("```")
            if len(parts) >= 3:
                yaml_content = parts[1].strip()

        # Validate
        config_data = yaml.safe_load(yaml_content)

        # Fix Schema.org type issues
        if "site_identity" in config_data and config_data["site_identity"]:
            identity = config_data["site_identity"]

            if "contact_point" in identity and identity["contact_point"]:
                cp = identity["contact_point"]

                if "availableLanguage" in cp and isinstance(cp["availableLanguage"], list):
                    cp["availableLanguage"] = ", ".join(str(x) for x in cp["availableLanguage"])

                if "areaServed" in cp and isinstance(cp["areaServed"], list):
                    cp["areaServed"] = ", ".join(str(x) for x in cp["areaServed"])

            if "areaServed" in identity and isinstance(identity["areaServed"], list):
                identity["areaServed"] = ", ".join(str(x) for x in identity["areaServed"])

        validated_config = SiteConfigModel(**config_data)

        # Serialize to pure dict/JSON (no Python objects)
        # Use mode='json' to ensure all objects are serialized to JSON-compatible types
        clean_data = validated_config.model_dump(mode="json", exclude_none=False)

        # Return clean YAML (pure data, no Python object tags)
        final_yaml = yaml.dump(
            clean_data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
        )

        return {"yaml_content": final_yaml}

    except TimeoutError:
        raise HTTPException(status_code=504, detail="Claude Code timed out. Please try again.")
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e.errors()[:2])}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


def _build_ai_system_prompt(schema: dict[str, Any], strictness: int, is_demo: bool) -> str:
    """Build system prompt for Anthropic API with full schema context."""
    required_fields = schema.get("required", [])

    return f"""You are an expert at generating website configuration files for the ASTROFORGE static site generator.

Generate a COMPLETE, VALID site_config.yaml with RICH Schema.org structured data.

# REQUIRED FIELDS
{", ".join(required_fields)}

# SCHEMA.ORG STRUCTURED DATA

ALWAYS include a complete `site_identity` section with:
- type: Appropriate Schema.org type (Bakery, Restaurant, ProfessionalService, Organization, etc.)
- name: Business name
- legal_name: Legal entity name (if applicable)
- description: Detailed 150-200 word description of the business
- founding_date: ISO date (e.g., '2018-06-15')
- logo_url: Path to logo
- address: COMPLETE PostalAddress with streetAddress, addressLocality, addressRegion, postalCode, addressCountry
- contact_point: COMPLETE ContactPoint with telephone, email, contactType
- geo: GPS coordinates (latitude, longitude) if location mentioned
- price_range: $, $$, $$$, or $$$$
- same_as: Array of social media URLs
- hasOfferCatalog: Array of products/services offered
- knowsAbout: Array of expertise areas (for agencies/professionals)
- aggregateRating: Rating info if appropriate
- Type-specific fields (e.g., servesCuisine for Restaurant, openingHours for local businesses)

# NAVIGATION

Generate context-aware navigation:
- Bakery/Restaurant/Cafe → home, about, menu, contact
- Agency/Consultancy → home, about, services (with dropdown), case-studies, contact
- Shop/Store → home, about, products, contact

# OTHER SECTIONS

- social_profiles: Complete with actual URLs (not nulls)
- footer: Newsletter config with multilingual text
- navbar_ctas: Primary CTA (and optional secondary)
- website_schema: search_url_template, alternate_name

# OUTPUT FORMAT

Return ONLY valid YAML. No explanations, no markdown code blocks, just pure YAML."""


def _build_ai_user_prompt(prompt: str, languages: list[str]) -> str:
    """Build user prompt with generation requirements."""
    lang_names = {
        "en": "English",
        "de": "German",
        "hr": "Croatian",
        "es": "Spanish",
        "fr": "French",
    }
    lang_list = ", ".join([lang_names.get(lang, lang) for lang in languages])

    return f"""USER REQUEST:
{prompt}

LANGUAGES: {lang_list}

Extract from the description:
1. Business name (look for "called X", "named Y", etc.)
2. Business type (bakery, restaurant, agency, etc.)
3. Location (if mentioned)

Generate realistic, detailed content:
- Real-sounding addresses (if location mentioned)
- Complete contact details
- Rich descriptions (150-200 words)
- Actual service/product offerings
- Social media profiles

Output the complete YAML now:"""


def _build_system_prompt_with_schema(schema: dict[str, Any], strictness: int, is_demo: bool) -> str:
    """Build comprehensive system prompt with full schema awareness.

    The AI needs to understand:
    - Complete SiteConfigModel structure
    - All available fields and their purposes
    - Validation requirements
    - Best practices for structured data
    """
    return f"""You are an expert at generating website configuration files for the ASTROFORGE static site generator.

Your task is to generate a complete, valid site_config.yaml file based on the user's description.

# SCHEMA INFORMATION

You MUST generate a config that matches this Pydantic model schema:

{yaml.dump(schema, default_flow_style=False, indent=2)}

# REQUIRED FIELDS

These fields are MANDATORY and must always be present:
{', '.join(schema.get('required', []))}

# IMPORTANT FIELDS TO INCLUDE

1. **site_identity** - Rich Schema.org structured data:
   - type: Organization, LocalBusiness, ProfessionalService, etc.
   - name: Official business name
   - legal_name: Legal entity name
   - description: Detailed description (100-200 words)
   - logo_url: Path to logo
   - founding_date: When established
   - address: Complete postal address with all fields
   - contact_point: Phone, email, contact type
   - geo: GPS coordinates if location mentioned
   - priceRange: $ to $$$$
   - areaServed: Countries/regions served
   - knowsAbout: Expertise areas (array of strings)
   - aggregateRating: Rating info if applicable
   - hasOfferCatalog: Services/products offered

2. **structured_data** - Validation level:
   - strictness: {strictness} (1=basic, 2=standard, 3=strict)

3. **social_profiles** - If business has social presence:
   - twitter_username
   - facebook_page_url
   - instagram_username
   - linkedin_url
   - github_url

4. **footer** - Newsletter and credits:
   - newsletter.enabled: true/false
   - newsletter.title: Per language
   - newsletter.placeholder: Per language
   - newsletter.button_text: Per language
   - newsletter.privacy_text: Per language
   - show_credits: true/false

5. **navbar_ctas** - Call to action button:
   - primary.type: "page_id" or "external_url"
   - primary.value: Page ID or URL
   - primary.default_text: Per language

# GENERATION RULES

1. **Be specific and realistic**: Generate actual business names, addresses, descriptions
2. **Use provided details**: If user mentions location, business type, name - use them exactly
3. **Complete data**: Don't use empty strings - generate realistic placeholder data
4. **Context-aware**: Restaurant → menu pages, Agency → services pages, Shop → products pages
5. **Multilingual**: Generate navigation, titles, descriptions for ALL selected languages
6. **Schema.org rich**: Include as many Schema.org fields as relevant to the business type
7. **Valid YAML**: Ensure proper syntax, indentation, and data types
8. **Realistic content**: Descriptions should be detailed and business-appropriate

# OUTPUT FORMAT

Return ONLY the YAML content, nothing else. No explanations, no markdown, just valid YAML."""


@app.post("/api/generate-site")
async def generate_site(request: GenerateSiteRequest):
    """Generate entire site structure (config + pages) using headless Claude Code.

    This endpoint:
    1. Generates site_config.yaml
    2. Extracts page IDs from navigation
    3. Generates page configs for each page
    4. Returns structured site data for visualization

    Returns:
        {
            "site": {
                "config": {...},
                "components": [
                    {"type": "config", "id": "site_config", ...},
                    {"type": "page", "id": "home", "name": "Home", ...},
                    {"type": "page", "id": "about", "name": "About", ...},
                    ...
                ]
            }
        }
    """
    import sys

    sys.path.insert(0, str(PROJECT_ROOT))
    from src_py.config_models.site import SiteConfigModel

    # Check if daemon is ready
    if not claude_daemon.is_ready():
        raise HTTPException(
            status_code=503, detail="AI is still loading. Please wait a moment and try again."
        )

    try:
        # Step 1: Generate site_config.yaml (reuse existing logic)
        config_prompt = f"""You are generating a COMPLETE site_config.yaml for ASTROFORGE framework.

You have access to the 'astroforge-config' MCP server with complete schema documentation.

USER REQUEST:
{request.prompt}

CRITICAL REQUIREMENTS:
1. Output MUST be pure YAML (no markdown blocks, no explanations)
2. Output MUST validate against SiteConfigModel schema
3. You MUST use validate_yaml_config tool BEFORE returning
4. Only return output after validation passes

MANDATORY WORKFLOW:
Step 1: Query config://models/SiteConfigModel/schema
Step 2: Read docs://ai-guide/STRICTNESS-LEVELS for Schema.org requirements
Step 3: Read docs://ai-guide/SYNTAX-RULES for YAML requirements
Step 4: Generate complete YAML config following strictness level {request.strictness}
Step 5: Validate using validate_yaml_config tool
Step 6: If validation fails, fix and validate again
Step 7: Return ONLY valid YAML after validation passes

STRICTNESS: {request.strictness} (1=basic, 2=standard, 3=complete)
DEMO MODE: {request.is_demo}

OUTPUT FORMAT:
Pure YAML starting with field names. NO markdown, NO explanations."""

        # Generate config
        config_yaml = claude_daemon.generate_config(config_prompt, timeout=180)

        # Parse and clean config
        if "```yaml" in config_yaml:
            config_yaml = config_yaml.split("```yaml")[1].split("```")[0].strip()
        elif "```" in config_yaml:
            parts = config_yaml.split("```")
            if len(parts) >= 3:
                config_yaml = parts[1].strip()

        config_data = yaml.safe_load(config_yaml)

        # Fix Schema.org type issues
        if "site_identity" in config_data and config_data["site_identity"]:
            identity = config_data["site_identity"]
            if "contact_point" in identity and identity["contact_point"]:
                cp = identity["contact_point"]
                if "availableLanguage" in cp and isinstance(cp["availableLanguage"], list):
                    cp["availableLanguage"] = ", ".join(str(x) for x in cp["availableLanguage"])
                if "areaServed" in cp and isinstance(cp["areaServed"], list):
                    cp["areaServed"] = ", ".join(str(x) for x in cp["areaServed"])
            if "areaServed" in identity and isinstance(identity["areaServed"], list):
                identity["areaServed"] = ", ".join(str(x) for x in identity["areaServed"])

        validated_config = SiteConfigModel(**config_data)
        clean_config_data = validated_config.model_dump(mode="json", exclude_none=False)

        # Step 2: Extract pages from navigation
        pages = extract_pages_from_config(clean_config_data)

        # Step 3: Build component list for visualization
        components = []

        # Add config component with structure
        config_sections = extract_config_sections(clean_config_data)
        components.append(
            {
                "type": "config",
                "id": "site_config",
                "name": clean_config_data.get("site_name", "Site Config"),
                "languages": [lang["code"] for lang in clean_config_data.get("languages", [])],
                "structure": {"sections": config_sections},
            }
        )

        # Extract business info for page generation
        business_type = extract_business_type_from_prompt(request.prompt)
        business_name = clean_config_data.get("site_name", "Business")

        # Try to extract location from site_identity
        location = "Unknown"
        if "site_identity" in clean_config_data and clean_config_data["site_identity"]:
            identity = clean_config_data["site_identity"]
            if "address" in identity and identity["address"]:
                addr = identity["address"]
                location = f"{addr.get('addressLocality', '')}, {addr.get('addressCountry', '')}"
            elif "addressLocality" in identity:
                location = identity["addressLocality"]

        # Get languages from config
        site_languages = [lang["code"] for lang in clean_config_data.get("languages", [])]

        # Step 3: Generate full page configs with sections
        for page in pages:
            print(f"[GENERATE-SITE] Generating page: {page['page_id']}")

            # Generate full page config with sections
            page_config = await generate_page_config(
                page_id=page["page_id"],
                page_name=page["name"],
                languages=site_languages,
                business_type=business_type,
                business_name=business_name,
                location=location,
                strictness=request.strictness,
            )

            # Add to components list
            components.append(
                {
                    "type": "page",
                    "id": page_config["page_id"],
                    "name": page_config["name"],
                    "path": page_config["path"],
                    "languages": page_config["languages"],
                    "structure": page_config["structure"],
                }
            )

        # Return structured site data
        return {
            "site": {
                "config": clean_config_data,
                "components": components,
                "metadata": {
                    "generated_at": "2026-01-28",
                    "strictness": request.strictness,
                    "is_demo": request.is_demo,
                },
            }
        }

    except TimeoutError:
        raise HTTPException(status_code=504, detail="Claude Code timed out. Please try again.")
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e.errors()[:2])}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


def extract_config_sections(config_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract visual sections from config data (same as config-canvas).

    Args:
        config_data: Validated config data

    Returns:
        List of section dicts with id, title, color, fields
    """
    sections = []

    # Section 1: Project Metadata
    if any(key in config_data for key in ["project_name", "site_domain", "site_name"]):
        sections.append(
            {
                "id": "metadata",
                "title": "PROJECT METADATA",
                "color": "#4A90E2",  # Blue
                "fields": {
                    "project_name": config_data.get("project_name"),
                    "site_domain": str(config_data.get("site_domain"))
                    if config_data.get("site_domain")
                    else None,
                    "site_name": config_data.get("site_name"),
                    "author": config_data.get("author"),
                },
            }
        )

    # Section 2: Languages
    if "languages" in config_data:
        lang_data = config_data["languages"]
        sections.append(
            {
                "id": "languages",
                "title": "LANGUAGES",
                "color": "#7B68EE",  # Purple
                "fields": {
                    "languages": f"{len(lang_data)} languages",
                    "default_language": lang_data[0].get("code") if lang_data else None,
                },
            }
        )

    # Section 3: Navigation
    if "global_nav_links" in config_data:
        nav_count = sum(len(items) for items in config_data.get("global_nav_links", {}).values())
        sections.append(
            {
                "id": "navigation",
                "title": "NAVIGATION",
                "color": "#50C878",  # Green
                "fields": {
                    "nav_items": f"{nav_count} items",
                    "languages": len(config_data.get("global_nav_links", {})),
                },
            }
        )

    # Section 4: Social Profiles
    if "social_profiles" in config_data:
        social = config_data["social_profiles"]
        active_profiles = sum(1 for v in social.values() if v)
        sections.append(
            {
                "id": "social",
                "title": "SOCIAL PROFILES",
                "color": "#FF6B6B",  # Red
                "fields": {
                    "active_profiles": active_profiles,
                    "facebook": "✓" if social.get("facebook_page_url") else "✗",
                    "instagram": "✓" if social.get("instagram_username") else "✗",
                },
            }
        )

    # Section 5: SEO & Schema.org
    if "site_identity" in config_data and config_data["site_identity"]:
        identity = config_data["site_identity"]
        sections.append(
            {
                "id": "seo",
                "title": "SEO & SCHEMA.ORG",
                "color": "#FFB84D",  # Orange
                "fields": {
                    "type": identity.get("type"),
                    "name": identity.get("name"),
                    "has_address": "✓" if identity.get("address") else "✗",
                    "has_geo": "✓" if identity.get("geo") else "✗",
                },
            }
        )

    # Section 6: Astro Config
    if "astro_config_defaults" in config_data:
        astro = config_data["astro_config_defaults"]
        sections.append(
            {
                "id": "astro",
                "title": "ASTRO CONFIG",
                "color": "#95A5A6",  # Gray
                "fields": {
                    "base_path": astro.get("base_path"),
                    "output_mode": astro.get("output_mode"),
                },
            }
        )

    return sections


def extract_pages_from_config(config_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract page information from global_nav_links.

    Args:
        config_data: Validated config data

    Returns:
        List of page info dicts with id, name, languages
    """
    pages = []
    global_nav = config_data.get("global_nav_links", {})

    # Track unique page IDs across all languages
    seen_page_ids = set()

    for lang_code, nav_items in global_nav.items():
        for key, value in nav_items.items():
            # Extract page_id
            if isinstance(value, dict):
                page_id = value.get("page_id", key)
                name = value.get("text", key.title())
            else:
                # Simple string nav item (like "home: Home")
                page_id = key
                name = value if isinstance(value, str) else key.title()

            if page_id not in seen_page_ids:
                seen_page_ids.add(page_id)
                pages.append(
                    {
                        "page_id": page_id,
                        "name": name,
                        "path": f"/{page_id}" if page_id != "home" else "/",
                        "languages": [lang_code],
                    }
                )
            else:
                # Page already exists, just add language
                for page in pages:
                    if page["page_id"] == page_id:
                        if lang_code not in page["languages"]:
                            page["languages"].append(lang_code)

    return pages


def extract_business_type_from_prompt(prompt: str) -> str:
    """Extract business type from user prompt."""
    prompt_lower = prompt.lower()
    business_types = {
        "bakery": ["bakery", "bakehouse", "bread shop"],
        "restaurant": ["restaurant", "bistro", "eatery", "diner"],
        "cafe": ["cafe", "coffee shop", "coffeehouse"],
        "agency": ["agency", "firm", "consultancy"],
        "shop": ["shop", "store", "boutique"],
        "hotel": ["hotel", "inn", "lodging"],
        "gym": ["gym", "fitness", "health club"],
        "salon": ["salon", "beauty", "spa"],
        "clinic": ["clinic", "medical", "practice"],
        "school": ["school", "academy", "institute"],
    }

    for biz_type, keywords in business_types.items():
        if any(keyword in prompt_lower for keyword in keywords):
            return biz_type

    return "business"


# Page type to sections mapping
PAGE_SECTIONS_MAP = {
    "home": {
        "all": ["hero", "feature_grid", "testimonial_slider", "call_to_action_banner"],
        "bakery": [
            "hero",
            "product_showcase",
            "hours_display",
            "testimonial_slider",
            "contact_details",
        ],
        "restaurant": ["hero", "menu_display", "hours_display", "testimonial_slider", "map_embed"],
        "cafe": ["hero", "menu_display", "hours_display", "image_gallery", "contact_details"],
        "agency": [
            "hero",
            "service_grid",
            "stats_counter",
            "testimonial_slider",
            "call_to_action_banner",
        ],
        "shop": [
            "hero",
            "product_showcase",
            "feature_grid",
            "testimonial_slider",
            "contact_details",
        ],
    },
    "about": {
        "all": ["page_header", "intro_section", "timeline", "call_to_action_banner"],
        "bakery": ["page_header", "intro_section", "feature_grid", "testimonial_slider"],
        "agency": [
            "page_header",
            "intro_section",
            "stats_counter",
            "timeline",
            "call_to_action_banner",
        ],
    },
    "contact": {
        "all": ["page_header", "contact_form", "contact_details", "map_embed"],
    },
    "services": {
        "all": ["page_header", "service_grid", "pricing_cards", "call_to_action_banner"],
    },
    "menu": {
        "all": ["page_header", "menu_display", "hours_display", "call_to_action_banner"],
    },
    "products": {
        "all": ["page_header", "product_showcase", "feature_grid", "call_to_action_banner"],
    },
    "pricing": {
        "all": ["page_header", "pricing_table", "feature_grid", "call_to_action_banner"],
    },
}


def get_sections_for_page(page_id: str, business_type: str) -> list[str]:
    """Get appropriate sections for a page type and business type."""
    page_map = PAGE_SECTIONS_MAP.get(page_id, {"all": ["page_header", "rich_text_content"]})

    # Try business-specific sections first
    if business_type in page_map:
        return page_map[business_type]

    # Fall back to generic sections
    return page_map.get("all", ["page_header", "rich_text_content"])


async def generate_page_config(
    page_id: str,
    page_name: str,
    languages: list[str],
    business_type: str,
    business_name: str,
    location: str,
    strictness: int,
) -> dict[str, Any]:
    """Generate a complete page config with sections.

    Args:
        page_id: Page identifier (home, about, contact, etc.)
        page_name: Display name
        languages: List of language codes
        business_type: Type of business (bakery, agency, restaurant)
        business_name: Name of the business
        location: Location (city, country)
        strictness: Schema.org strictness level

    Returns:
        dict with page structure including sections
    """
    # Determine appropriate sections for this page
    sections = get_sections_for_page(page_id, business_type)

    # Build section list description
    sections_desc = "\n".join([f"  - {s}" for s in sections])

    # Build language-specific instructions
    lang_instructions = "\n".join(
        [
            f"- {lang}: Generate content in {lang.upper()} language with proper translations"
            for lang in languages
        ]
    )

    prompt = f"""Generate a page config YAML for ASTROFORGE framework.

You have access to the 'astroforge-config' MCP server with COMPONENT-CATALOG documentation.

PAGE INFO:
- Page ID: {page_id}
- Page Name: {page_name}
- Business: {business_name} ({business_type})
- Location: {location}
- Languages: {", ".join(languages)}

REQUIREMENTS:
1. Read docs://ai-guide/COMPONENT-CATALOG to understand section types
2. Generate sections listed below with realistic content
3. Each language needs its own section list with translated content
4. Use appropriate content fields for each section type
5. CRITICAL: Every section MUST be a dict with 'type', 'id', and 'content' keys
6. CRITICAL: The 'content' field MUST always be a dict (object), never a string
7. CRITICAL: All nested objects (cta, address, etc.) MUST be dicts, not strings

SECTIONS TO INCLUDE:
{sections_desc}

YAML VALIDATION RULES:
- sections: MUST be a list of dicts
- Each section: MUST have 'type' (string), 'id' (string), 'content' (dict)
- content: MUST be a dict/object with field names and values
- NEVER use string values for structured fields (cta, address, etc.)
- Example WRONG: content: "some text"
- Example CORRECT: content: {{ title: "some text" }}

LANGUAGE STRUCTURE:
{lang_instructions}

SECTION CONTENT GUIDELINES:
- hero: headline (main message), subheadline, image_src, cta (text + url)
- page_header: title, subtitle, description
- feature_grid: title, subtitle, features list (name, description, icon)
- contact_form: title, subtitle, submit_button_text
- contact_details: address (street, city, postal_code, country), phone, email, hours
- map_embed: latitude, longitude, zoom
- menu_display: title, menu_sections (name, items with name/price/description)
- product_showcase: title, subtitle, products (name, description, price, image)
- service_grid: title, subtitle, services (name, description, icon, link)
- testimonial_slider: title, testimonials (author, text, rating, role)
- call_to_action_banner: headline, subheadline, cta (text + url)
- intro_section: title, content (markdown text), image_src, image_position
- pricing_cards: title, subtitle, plans (name, price, currency, features list, cta)
- hours_display: title, hours (day_of_week, opens, closes)
- stats_counter: title, stats (label, value, suffix)
- timeline: title, events (year, title, description)

OUTPUT FORMAT:
Pure YAML page config with this exact structure:

```
page_id: {page_id}

{languages[0]}:
  slug: {page_id if page_id != 'home' else '(empty string)'}
  seo:
    title: Title here
    meta_description: Description here

  sections:
    - type: section_type_here
      id: unique-section-id
      content:
        field1: value1
        field2: value2
```

CRITICAL:
- Return ONLY pure YAML (no ``` code blocks, no explanations)
- Use proper YAML indentation (2 spaces)
- String values with special characters MUST be quoted
- List items use - prefix
- Generate realistic, detailed content for each section

Example of correct hero section:
```
- type: hero
  id: hero-en
  content:
    headline: Welcome to Fresh Bread Bakery
    subheadline: Traditional Croatian bread since 1995
    image_src: /images/hero-bakery.jpg
    cta:
      text: See Our Menu
      url: /menu
```

Return ONLY the pure YAML config, starting with page_id."""

    try:
        # Generate page YAML via Claude
        page_yaml = claude_daemon.generate_config(prompt, timeout=120)

        # Log raw response for debugging
        print(f"[DEBUG] Raw page YAML for {page_id}:")
        print(page_yaml[:500])  # First 500 chars
        print("...")

        # Clean markdown blocks
        if "```yaml" in page_yaml:
            page_yaml = page_yaml.split("```yaml")[1].split("```")[0].strip()
        elif "```" in page_yaml:
            parts = page_yaml.split("```")
            if len(parts) >= 3:
                page_yaml = parts[1].strip()

        # Also clean any explanatory text before the YAML
        lines = page_yaml.split("\n")
        yaml_start = 0
        for i, line in enumerate(lines):
            if line.strip().startswith("page_id:"):
                yaml_start = i
                break

        if yaml_start > 0:
            page_yaml = "\n".join(lines[yaml_start:])

        print(f"[DEBUG] Cleaned page YAML for {page_id}:")
        print(page_yaml[:300])
        print("...")

        # Parse YAML
        page_data = yaml.safe_load(page_yaml)

        # Validate basic structure
        if not isinstance(page_data, dict):
            raise ValueError(f"Page YAML root is not a dict, got {type(page_data)}")

        if "page_id" not in page_data:
            print(f"[WARNING] page_id not found in page YAML for {page_id}")

        # Validate that language keys exist
        found_languages = [lang for lang in languages if lang in page_data]
        if not found_languages:
            raise ValueError(
                f"No language keys found in page YAML. Expected: {languages}, Got keys: {list(page_data.keys())}"
            )

        print(f"[DEBUG] Page {page_id} has {len(found_languages)} language(s): {found_languages}")

        # Extract sections structure for visualization
        page_sections = []

        # Process each language's sections
        for lang_code in languages:
            if lang_code not in page_data:
                print(f"[WARNING] Language {lang_code} not found in page data for {page_id}")
                continue

            # Type check: ensure language data is a dict
            lang_data = page_data[lang_code]
            if not isinstance(lang_data, dict):
                print(f"[ERROR] Language data for {lang_code} is not a dict, got {type(lang_data)}")
                page_sections.append(
                    {
                        "id": f"error-{lang_code}",
                        "title": "MALFORMED YAML",
                        "color": "#E74C3C",
                        "type": "error",
                        "fields": {
                            "error": f"Language data for {lang_code} is {type(lang_data).__name__}, expected dict",
                            "language": lang_code.upper(),
                        },
                        "structured_data": [],
                    }
                )
                continue

            lang_sections = lang_data.get("sections", [])

            # Type check: ensure sections is a list
            if not isinstance(lang_sections, list):
                print(f"[ERROR] Sections for {lang_code} is not a list, got {type(lang_sections)}")
                page_sections.append(
                    {
                        "id": f"error-sections-{lang_code}",
                        "title": "MALFORMED SECTIONS",
                        "color": "#E74C3C",
                        "type": "error",
                        "fields": {
                            "error": f"Sections is {type(lang_sections).__name__}, expected list",
                            "language": lang_code.upper(),
                        },
                        "structured_data": [],
                    }
                )
                continue

            for section_idx, section in enumerate(lang_sections):
                try:
                    # Type check: ensure section is a dict
                    if not isinstance(section, dict):
                        print(
                            f"[ERROR] Section {section_idx} for {lang_code} is not a dict, got {type(section)}: {section}"
                        )
                        page_sections.append(
                            {
                                "id": f"error-section-{lang_code}-{section_idx}",
                                "title": "MALFORMED SECTION",
                                "color": "#E74C3C",
                                "type": "error",
                                "fields": {
                                    "error": f"Section {section_idx} is {type(section).__name__}, expected dict",
                                    "value": str(section)[:100],
                                    "language": lang_code.upper(),
                                },
                                "structured_data": [],
                            }
                        )
                        continue

                    section_type = section.get("type", "unknown")
                    section_id = section.get("id", f"{section_type}-{lang_code}")
                    section_content = section.get("content", {})

                    # Type check: ensure content is a dict
                    if not isinstance(section_content, dict):
                        print(
                            f"[ERROR] Section content for {section_type} is not a dict, got {type(section_content)}"
                        )
                        page_sections.append(
                            {
                                "id": section_id,
                                "title": section_type.upper().replace("_", " "),
                                "color": "#E74C3C",
                                "type": "error",
                                "fields": {
                                    "error": f"Section content is {type(section_content).__name__}, expected dict",
                                    "section_type": section_type,
                                    "language": lang_code.upper(),
                                },
                                "structured_data": [],
                            }
                        )
                        continue

                    # Build fields dict for visualization
                    fields = {}

                    # Add key fields based on section type
                    if section_type == "hero":
                        fields["headline"] = section_content.get("headline", "")
                        fields["subheadline"] = section_content.get("subheadline", "")
                        if "cta" in section_content and isinstance(section_content["cta"], dict):
                            fields[
                                "cta"
                            ] = f"{section_content['cta'].get('text', '')} → {section_content['cta'].get('url', '')}"
                    elif section_type == "feature_grid":
                        fields["title"] = section_content.get("title", "")
                        features = section_content.get("features", [])
                        if isinstance(features, list):
                            fields["features_count"] = len(features)
                            if features and isinstance(features[0], dict):
                                fields["first_feature"] = features[0].get("name", "")
                    elif section_type == "contact_details":
                        if "address" in section_content and isinstance(
                            section_content["address"], dict
                        ):
                            addr = section_content["address"]
                            fields["address"] = f"{addr.get('street', '')}, {addr.get('city', '')}"
                        fields["phone"] = section_content.get("phone", "")
                        fields["email"] = section_content.get("email", "")
                    elif section_type == "menu_display":
                        fields["title"] = section_content.get("title", "")
                        menu_sections = section_content.get("menu_sections", [])
                        if isinstance(menu_sections, list):
                            fields["menu_sections"] = len(menu_sections)
                    elif section_type == "product_showcase":
                        fields["title"] = section_content.get("title", "")
                        products = section_content.get("products", [])
                        if isinstance(products, list):
                            fields["products_count"] = len(products)
                    else:
                        # Generic field extraction
                        for key in ["title", "headline", "text", "content"]:
                            if key in section_content:
                                fields[key] = str(section_content[key])[:100]
                                break

                    # Add language indicator
                    fields["language"] = lang_code.upper()

                    page_sections.append(
                        {
                            "id": section_id,
                            "title": section_type.upper().replace("_", " "),
                            "color": get_section_color(section_type),
                            "type": section_type,
                            "fields": fields,
                            "structured_data": get_structured_data_for_section(section_type),
                        }
                    )

                except Exception as section_error:
                    print(
                        f"[ERROR] Exception processing section {section_idx} for {lang_code}: {section_error}"
                    )
                    import traceback

                    traceback.print_exc()
                    page_sections.append(
                        {
                            "id": f"error-exception-{lang_code}-{section_idx}",
                            "title": "PROCESSING ERROR",
                            "color": "#E74C3C",
                            "type": "error",
                            "fields": {
                                "error": str(section_error),
                                "section_index": section_idx,
                                "language": lang_code.upper(),
                            },
                            "structured_data": [],
                        }
                    )

        return {
            "page_id": page_id,
            "name": page_name,
            "path": f"/{page_id}" if page_id != "home" else "/",
            "languages": languages,
            "raw_yaml": page_data,
            "structure": {"sections": page_sections},
        }

    except Exception as e:
        print(f"Error generating page {page_id}: {e}")
        # Return minimal structure on error
        return {
            "page_id": page_id,
            "name": page_name,
            "path": f"/{page_id}" if page_id != "home" else "/",
            "languages": languages,
            "structure": {
                "sections": [
                    {
                        "id": "error",
                        "title": "ERROR",
                        "color": "#E74C3C",
                        "type": "error",
                        "fields": {"error": str(e)},
                        "structured_data": [],
                    }
                ]
            },
        }


def _build_user_prompt(prompt: str, languages: list[str], strictness: int, is_demo: bool) -> str:
    """Build user prompt with generation requirements."""
    lang_names = {
        {
            "en": "English",
            "de": "German",
            "hr": "Croatian",
            "es": "Spanish",
            "fr": "French",
            "it": "Italian",
        }
    }

    lang_list = ", ".join([lang_names.get(lang, lang) for lang in languages])

    return f"""Generate a complete site_config.yaml for:

{prompt}

# Requirements:
- Languages: {lang_list}
- Schema strictness level: {strictness}
- Demo mode: {is_demo}

# Important:
1. Extract business name, type, and location from the description
2. Generate realistic, detailed structured data including:
   - Complete site_identity with Schema.org fields
   - Rich business descriptions (150-200 words)
   - Full address information (if location mentioned)
   - Contact details (phone, email)
   - Social media profiles
   - Services/products offered (hasOfferCatalog)
   - Expertise areas (knowsAbout)
3. Create context-appropriate navigation for all languages
4. Include footer configuration with newsletter
5. Add navbar CTA configuration
6. Ensure all multilingual content is properly translated

Generate the complete YAML now:"""


def _generate_config_from_prompt_old_hardcoded(
    prompt: str, strictness: int, is_demo: bool, languages: list[str], required_fields: list[str]
) -> dict[str, Any]:
    """Generate config data from user prompt.

    Uses heuristics and templates to create a valid config structure.
    """
    # Extract key information from prompt
    prompt_lower = prompt.lower()

    # Extract business type first (bakery, shop, agency, etc.)
    business_type = None
    business_keywords = [
        "bakery",
        "shop",
        "store",
        "agency",
        "firm",
        "company",
        "restaurant",
        "cafe",
        "hotel",
        "gym",
        "studio",
        "clinic",
        "practice",
    ]
    for keyword in business_keywords:
        if keyword in prompt_lower:
            business_type = keyword
            break

    # Extract business name using common patterns
    business_name = None
    site_name = None

    # Pattern 1: "called [business name]" or "named [business name]"
    for pattern in [" called ", " named "]:
        if pattern in prompt_lower:
            parts = prompt.split(pattern, 1)
            if len(parts) > 1:
                # Extract just the business name (stop at prepositions)
                business_part = (
                    parts[1].split(" in ")[0].split(" with ")[0].split(" for ")[0].strip()
                )
                # Remove common words at the start
                if business_part.lower().startswith(("a ", "an ", "the ")):
                    business_part = " ".join(business_part.split()[1:])
                business_name = business_part
                site_name = business_part.title()
                break

    # Pattern 2: "for a [type] [name]" - extract name after type
    if not business_name and business_type and " for " in prompt_lower:
        parts = prompt.lower().split(" for ", 1)
        if len(parts) > 1:
            after_for = parts[1]
            # Look for the business type
            if business_type in after_for:
                type_pos = after_for.find(business_type)
                after_type = after_for[type_pos + len(business_type) :].strip()
                # Extract words until we hit prepositions
                name_words = []
                for word in after_type.split():
                    if word in ["in", "with", "at", "for", "and", "or"]:
                        break
                    name_words.append(word)
                if name_words:
                    business_name = " ".join(name_words)
                    site_name = business_name.title()

    # If still no business name found, use business type
    if not business_name:
        if business_type:
            business_name = business_type
            site_name = f"My {business_type.title()}"
        else:
            words = prompt.split()
            business_name = "_".join(words[:2]).lower() if len(words) >= 2 else "my_site"
            site_name = " ".join(words[:3]).title() if len(words) >= 3 else prompt[:50].title()

    # Clean project name (only alphanumeric and underscores)
    project_name = "".join(
        c if c.isalnum() or c == "_" else "_" for c in business_name.lower().replace(" ", "_")
    )
    project_name = project_name.strip("_")[:50]  # Max 50 chars

    # Extract location if mentioned
    location = None
    if " in " in prompt_lower:
        parts = prompt.split(" in ", 1)
        if len(parts) > 1:
            location_part = parts[1].split(" with ")[0].split(" and ")[0].strip()
            # Capitalize each word
            location = " ".join(word.capitalize() for word in location_part.split())

    # Generate domain
    domain_base = project_name.replace("_", "")
    site_domain = f"https://www.{domain_base}.com"

    # Determine author (use business name if available)
    if location:
        author = f"{site_name} - {location}"
    else:
        author = f"{site_name} Team"

    # Build language configs
    language_configs = []
    for lang_code in languages:
        lang_names = {
            "en": "English",
            "de": "Deutsch",
            "hr": "Hrvatski",
            "es": "Español",
            "fr": "Français",
            "it": "Italiano",
        }
        og_locales = {
            "en": "en_US",
            "de": "de_DE",
            "hr": "hr_HR",
            "es": "es_ES",
            "fr": "fr_FR",
            "it": "it_IT",
        }
        language_configs.append(
            {
                "code": lang_code,
                "name": lang_names.get(lang_code, lang_code.upper()),
                "og_locale": og_locales.get(lang_code, f"{lang_code}_US"),
            }
        )

    # Build navigation for all languages (context-aware based on business type)
    global_nav_links = {}
    for lang in languages:
        nav = {
            "home": "Home"
            if lang == "en"
            else "Startseite"
            if lang == "de"
            else "Početna"
            if lang == "hr"
            else "Inicio"
            if lang == "es"
            else "Accueil",
            "about": {
                "text": "About"
                if lang == "en"
                else "Über uns"
                if lang == "de"
                else "O nama"
                if lang == "hr"
                else "Acerca de"
                if lang == "es"
                else "À propos",
                "page_id": "about",
            },
        }

        # Add business-type specific navigation
        if business_type in ["bakery", "restaurant", "cafe"]:
            nav["menu"] = {
                "text": "Menu"
                if lang == "en"
                else "Menü"
                if lang == "de"
                else "Jelovnik"
                if lang == "hr"
                else "Menú"
                if lang == "es"
                else "Menu",
                "page_id": "menu",
            }
        elif business_type in ["shop", "store"]:
            nav["products"] = {
                "text": "Products"
                if lang == "en"
                else "Produkte"
                if lang == "de"
                else "Proizvodi"
                if lang == "hr"
                else "Productos"
                if lang == "es"
                else "Produits",
                "page_id": "products",
            }
        elif business_type in ["agency", "firm", "company"]:
            nav["services"] = {
                "text": "Services"
                if lang == "en"
                else "Dienstleistungen"
                if lang == "de"
                else "Usluge"
                if lang == "hr"
                else "Servicios"
                if lang == "es"
                else "Services",
                "page_id": "services",
            }

        nav["contact"] = {
            "text": "Contact"
            if lang == "en"
            else "Kontakt"
            if lang == "de"
            else "Kontakt"
            if lang == "hr"
            else "Contacto"
            if lang == "es"
            else "Contact",
            "page_id": "contact",
        }

        global_nav_links[lang] = nav

    # Build complete config
    config = {
        "project_name": project_name,
        "site_domain": site_domain,
        "site_name": site_name,
        "author": author,
        "default_og_locale": language_configs[0]["og_locale"],
        "theme": project_name,
        "logo_url": "",
        "default_og_image_url": "",
        "favicon_url": "",
        "is_demo": is_demo,
        "structured_data": {"strictness": strictness},
        "languages": language_configs,
        "global_nav_links": global_nav_links,
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }

    # Add optional social profiles if business-related
    if any(
        word in prompt_lower for word in ["business", "company", "agency", "firm", "shop", "store"]
    ):
        config["social_profiles"] = {
            "twitter_username": domain_base,
            "linkedin_url": f"https://linkedin.com/company/{domain_base}",
        }

    return config


class ValidateConfigRequest(BaseModel):
    """Request model for config validation."""

    folder_path: str


class ValidationResponse(BaseModel):
    """Response model for validation results."""

    success: bool
    log: str
    summary: dict[str, Any]


@app.post("/api/validate-config", response_model=ValidationResponse)
async def validate_config(request: ValidateConfigRequest):
    """
    Validate a config folder using the ASTROFORGE validation system.

    Args:
        request: ValidateConfigRequest with folder_path (can be folder name or full path)

    Returns:
        ValidationResponse with validation results and log
    """
    # Try to resolve folder path
    # If it's just a folder name, look in config directory
    folder_path = Path(request.folder_path)

    if not folder_path.is_absolute():
        # Relative path - resolve from config directory
        folder_path = PROJECT_ROOT / "config" / request.folder_path

    if not folder_path.exists() or not folder_path.is_dir():
        # Try just the folder name in config directory
        alt_path = PROJECT_ROOT / "config" / request.folder_path
        if alt_path.exists() and alt_path.is_dir():
            folder_path = alt_path
        else:
            raise HTTPException(
                status_code=400, detail=f"Invalid folder path: {request.folder_path}"
            )

    # Check if site_config.yaml exists
    site_config_path = folder_path / "site_config.yaml"
    if not site_config_path.exists():
        raise HTTPException(status_code=400, detail=f"No site_config.yaml found in {folder_path}")

    try:
        # Import validation modules
        sys.path.insert(0, str(PROJECT_ROOT))
        from scripts.validators.comprehensive_validator import ComprehensiveValidator
        from scripts.validators.config_validator import ConfigValidator
        from scripts.validators.validation_logger import (
            ValidationResult,
        )

        # Create a string buffer to capture log output
        log_buffer = io.StringIO()
        handler = logging.StreamHandler(log_buffer)
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter("%(message)s")
        handler.setFormatter(formatter)

        # Setup logger
        logger = logging.getLogger("astroforge_validation")
        logger.setLevel(logging.INFO)
        logger.handlers = []  # Clear existing handlers
        logger.addHandler(handler)

        # Run config validation
        logger.info("=" * 70)
        logger.info("  ASTROFORGE CONFIG VALIDATION")
        logger.info("=" * 70)
        logger.info(f"  Config folder: {folder_path}")
        logger.info("=" * 70)

        result = ValidationResult()

        # Phase 1: Config Validation
        logger.info("\n" + "=" * 60)
        logger.info("  PHASE 1: CONFIG VALIDATION")
        logger.info("=" * 60)

        config_validator = ConfigValidator(str(folder_path), logger)
        config_result = config_validator.validate_all()
        result.merge(config_result)

        # Phase 2: Comprehensive Validation
        logger.info("\n" + "=" * 60)
        logger.info("  PHASE 2: COMPREHENSIVE VALIDATION")
        logger.info("=" * 60)

        comprehensive_validator = ComprehensiveValidator(str(folder_path), logger)
        comprehensive_result = comprehensive_validator.validate_all()
        result.merge(comprehensive_result)

        # Summary
        total_checks = result.passed_checks + result.failed_checks + result.warning_checks

        logger.info("\n" + "=" * 70)
        logger.info("  VALIDATION SUMMARY")
        logger.info("=" * 70)
        logger.info(f"  Total Checks: {total_checks}")
        logger.info(f"  ✓ Passed: {result.passed_checks}")
        logger.info(f"  ✗ Failed: {result.failed_checks}")
        logger.info(f"  ⚠ Warnings: {result.warning_checks}")

        # Display all errors and warnings
        if result.failed_checks > 0 or result.warning_checks > 0:
            logger.info("\n" + "=" * 70)
            logger.info("  DETAILED ISSUES")
            logger.info("=" * 70)

            # Group issues by severity
            from scripts.validators.validation_logger import ValidationSeverity

            errors = [i for i in result.issues if i.severity == ValidationSeverity.ERROR]
            warnings = [i for i in result.issues if i.severity == ValidationSeverity.WARNING]

            if errors:
                logger.info("\n" + "-" * 70)
                logger.info(f"  ERRORS ({len(errors)}):")
                logger.info("-" * 70)
                for idx, issue in enumerate(errors, 1):
                    logger.info(f"\n  {idx}. [{issue.category}] {issue.message}")
                    if issue.file_path:
                        logger.info(f"     File: {issue.file_path}")
                    if issue.suggestion:
                        logger.info(f"     Suggestion: {issue.suggestion}")

            if warnings:
                logger.info("\n" + "-" * 70)
                logger.info(f"  WARNINGS ({len(warnings)}):")
                logger.info("-" * 70)
                for idx, issue in enumerate(warnings, 1):
                    logger.info(f"\n  {idx}. [{issue.category}] {issue.message}")
                    if issue.file_path:
                        logger.info(f"     File: {issue.file_path}")
                    if issue.suggestion:
                        logger.info(f"     Suggestion: {issue.suggestion}")

        if result.is_valid():
            logger.info("\n" + "=" * 70)
            logger.info("  ✓ ALL VALIDATIONS PASSED")
            logger.info("=" * 70)
        else:
            logger.info("\n" + "=" * 70)
            logger.info("  ✗ VALIDATION FAILED - See errors above")
            logger.info("=" * 70)

        # Get the log content
        log_content = log_buffer.getvalue()

        # Build summary
        summary = {
            "total_checks": total_checks,
            "passed": result.passed_checks,
            "failed": result.failed_checks,
            "warnings": result.warning_checks,
            "is_valid": result.is_valid(),
        }

        return ValidationResponse(success=result.is_valid(), log=log_content, summary=summary)

    except Exception as e:
        import traceback

        error_log = f"VALIDATION ERROR:\n{str(e)}\n\nTraceback:\n{traceback.format_exc()}"
        return ValidationResponse(
            success=False,
            log=error_log,
            summary={
                "total_checks": 0,
                "passed": 0,
                "failed": 1,
                "warnings": 0,
                "is_valid": False,
            },
        )


if __name__ == "__main__":
    import os

    import uvicorn

    # Security: Allow host binding configuration via environment variable
    # Default to localhost for security, use 0.0.0.0 only when explicitly needed
    host = os.getenv("DASHBOARD_HOST", "127.0.0.1")
    port = int(os.getenv("DASHBOARD_PORT", "7420"))

    logger.info(f"🚀 Starting dashboard on {host}:{port}")
    if host == "0.0.0.0":  # nosec B104 - User-controlled via env var, not hardcoded
        logger.warning("⚠️  Binding to all interfaces (0.0.0.0) - ensure firewall is configured!")

    uvicorn.run(app, host=host, port=port, log_level="info")
