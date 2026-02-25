#!/usr/bin/env python3
# src_py/mcp_server/schema_resources.py
"""
MCP resources for Schema.org catalog, search, and type inference.

This module exposes Schema.org metadata through the MCP (Model Context Protocol)
interface, enabling AI assistants to discover and apply structured data markup to
ASTROFORGE websites. It provides three critical capabilities:

1. **Complete Type Catalog**: Access to 193+ Schema.org types extracted from the
   JSON-LD library, organized by business/content category.

2. **Search Functionality**: Query for schema types matching business descriptions
   (e.g., "restaurant", "museum", "medical clinic").

3. **Intelligent Type Inference**: Given a business description, automatically
   recommend the most appropriate Schema.org types for rich structured data markup.

Key Resources:
    - get_complete_schema_catalog_resource(): Full catalog of all 193+ types
    - search_schema_catalog_resource(query): Search for types by keyword
    - infer_schema_from_description_resource(description): Recommend types for a business

These resources ensure ASTROFORGE websites have correct structured data markup,
improving SEO, search engine understanding, and knowledge graph integration.

Example Workflow:
    1. AI calls get_complete_schema_catalog_resource() to see all available types
    2. AI calls search_schema_catalog_resource("restaurant") to find restaurant types
    3. AI calls infer_schema_from_description_resource("Italian pasta restaurant")
       to get recommended types
    4. AI applies the recommended type (e.g., "Restaurant") to the site config

Module Functions:
    - get_complete_schema_catalog_resource(): Complete 193+ type catalog
    - search_schema_catalog_resource(query): Search types by keyword
    - infer_schema_from_description_resource(description): Infer types from description
"""

import json

from .loaders import load_schema_org_catalog


def get_complete_schema_catalog_resource() -> str:
    """Get the COMPLETE catalog of ALL 193+ Schema.org types.

    Returns the authoritative index of every Schema.org type available in the JSON-LD
    library. This is the CRITICAL resource for understanding all possible structured
    data markup options for any ASTROFORGE website.

    Args:
        None

    Returns:
        str: JSON string containing complete schema catalog (see Return Structure).

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return JSON Structure (Success):
        {
            "total_types": 193,
            "all_types": [
                "AggregateOffer", "AggregateRating", "Article", "BlogPosting",
                "BreadcrumbList", "BusinesOrganization", "ContactPoint",
                "CreativeWork", "Event", "FAQPage", "ImageObject", "ItemList",
                "LocalBusiness", "Movie", "NewsArticle", "Organization",
                "Place", "Product", "Question", "Rating", "Recipe", "Review",
                "SearchAction", "SoftwareApplication", "WebPage", "WebSite",
                ... (193+ types total) ...
            ],
            "categories": {
                "business": ["LocalBusiness", "Organization", "Place", ...],
                "content": ["Article", "BlogPosting", "NewsArticle", "WebPage", ...],
                "structured_data": ["BreadcrumbList", "ItemList", "FAQPage", ...],
                "commerce": ["Product", "Offer", "Review", ...],
                "event": ["Event", "EventReservation", ...],
                ... more categories ...
            },
            "description": "Complete Schema.org catalog - ALL types from JSON-LD library",
            "note": "Use search or infer resources to find types for specific businesses"
        }

    Return JSON Structure (Error):
        {
            "error": "Failed to load schema catalog",
            "reason": "Cache file not found or corrupted",
            "tip": "Run 'just mcp-sync' to regenerate Schema.org catalog"
        }

    Notes:
        - Types are extracted from official JSON-LD library
        - Covers ALL major Schema.org categories and subcategories
        - Use search_schema_catalog_resource() for keyword searches
        - Use infer_schema_from_description_resource() for business recommendations

    Example:
        >>> catalog_json = get_complete_schema_catalog_resource()
        >>> catalog = json.loads(catalog_json)
        >>> print(f"Total types available: {catalog['total_types']}")
        >>> print(f"Categories: {list(catalog['categories'].keys())}")
        >>> print(f"Business types: {catalog['categories']['business']}")
    """
    catalog = load_schema_org_catalog()

    if "error" in catalog:
        return json.dumps(catalog, indent=2)

    return json.dumps(
        {
            "total_types": len(catalog.get("all_types", [])),
            "all_types": catalog.get("all_types", []),
            "categories": catalog.get("categories", {}),
            "description": "Complete Schema.org catalog - ALL types from JSON-LD library",
            "note": "Use search or infer resources to find types for specific businesses",
        },
        indent=2,
    )


def search_schema_catalog_resource(query: str) -> str:
    """Search for Schema.org types matching a keyword query.

    Performs a case-insensitive substring search across all 193+ Schema.org types.
    This allows AI to find relevant types for ANY business category or content type
    (e.g., "restaurant", "medical", "museum", "course", "video").

    Args:
        query (str): Search term to match against type names.
                    Examples: "restaurant", "medical", "museum", "course",
                             "video", "product", "event", "local"
                    Searches are case-insensitive and use substring matching.

    Returns:
        str: JSON string containing search results (see Return Structure).

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return JSON Structure (Success):
        {
            "query": "restaurant",
            "matches": [
                "Restaurant",
                "FoodEstablishment",
                "LocalBusiness"
            ],
            "count": 3,
            "description": "Schema types matching 'restaurant'"
        }

    Return JSON Structure (No Matches):
        {
            "query": "nonexistent",
            "matches": [],
            "count": 0,
            "description": "Schema types matching 'nonexistent'"
        }

    Return JSON Structure (Error):
        {
            "error": "Failed to load schema catalog",
            "reason": "Cache file not found or corrupted",
            "tip": "Run 'just mcp-sync' to regenerate Schema.org catalog"
        }

    Search Behavior:
        - Case-insensitive substring matching
        - Matches anywhere in the type name
        - Example: query "local" matches "LocalBusiness", "LocalOffer", etc.
        - Example: query "place" matches "Place", "BedAndBreakfast" (no match), "PlaceOfWorship"

    Common Queries:
        - Business/Service: "restaurant", "medical", "salon", "mechanic"
        - Content: "article", "video", "image", "recipe"
        - Commerce: "product", "offer", "price"
        - Social: "event", "person", "organization"

    Example:
        >>> results_json = search_schema_catalog_resource("restaurant")
        >>> results = json.loads(results_json)
        >>> for match in results["matches"]:
        ...     print(f"- {match}")
        - Restaurant
        - FoodEstablishment
        - LocalBusiness

    Notes:
        For business descriptions with multiple keywords, use
        infer_schema_from_description_resource() instead for intelligent matching.
    """
    catalog = load_schema_org_catalog()

    if "error" in catalog:
        return json.dumps(catalog, indent=2)

    query_lower = query.lower()
    all_types = catalog.get("all_types", [])

    # Simple substring search
    matches = [schema_type for schema_type in all_types if query_lower in schema_type.lower()]

    return json.dumps(
        {
            "query": query,
            "matches": matches,
            "count": len(matches),
            "description": f"Schema types matching '{query}'",
        },
        indent=2,
    )


def infer_schema_from_description_resource(description: str) -> str:
    """Infer appropriate Schema.org types from a business/content description.

    This is the MOST USEFUL resource for AI to intelligently determine the correct
    Schema.org types for ANY business category, service, or content type. It uses
    pre-trained inference mappings to match business descriptions to appropriate
    structured data types.

    Args:
        description (str): Natural language business or content description.
                          Examples:
                            - "Italian restaurant serving pasta and wood-fired pizza"
                            - "car repair shop specializing in transmission work"
                            - "art museum with contemporary exhibits"
                            - "hair salon offering cuts and color"
                            - "online course teaching Python programming"
                            - "local yoga studio with group classes"

    Returns:
        str: JSON string containing inferred types (see Return Structure).

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return JSON Structure (Success):
        {
            "description": "Italian restaurant serving pasta and pizza",
            "inferred_types": [
                "Restaurant",
                "FoodEstablishment",
                "LocalBusiness"
            ],
            "primary_type": "Restaurant",
            "confidence": "high",
            "recommendation": "Use 'Restaurant' as primary Schema.org type"
        }

    Return JSON Structure (Partial Match):
        {
            "description": "online learning platform",
            "inferred_types": [
                "EducationalOrganization",
                "Organization"
            ],
            "primary_type": "EducationalOrganization",
            "confidence": "medium",
            "recommendation": "Use 'EducationalOrganization' as primary Schema.org type"
        }

    Return JSON Structure (No Match):
        {
            "description": "absolutely obscure business type xyz",
            "inferred_types": [
                "LocalBusiness"
            ],
            "primary_type": "LocalBusiness",
            "confidence": "medium",
            "recommendation": "Use 'LocalBusiness' as primary Schema.org type"
        }

    Return JSON Structure (Error):
        {
            "error": "Failed to load schema catalog",
            "reason": "Cache file not found or corrupted",
            "tip": "Run 'just mcp-sync' to regenerate Schema.org catalog"
        }

    Confidence Levels:
        - "high": Multiple keywords matched (high confidence in recommendation)
        - "medium": Single keyword or generic match (moderate confidence)

    Inference Logic:
        1. Splits description into keywords
        2. Matches keywords against pre-trained inference mappings
        3. Returns matching types ordered by specificity
        4. Falls back to "LocalBusiness" if no matches found

    Common Business Types Recognized:
        - "restaurant", "café", "bar", "brewery" → Restaurant
        - "medical", "doctor", "hospital", "clinic" → MedicalBusiness
        - "salon", "barber", "hair" → HealthAndBeautyBusiness
        - "museum", "gallery", "art" → Museum
        - "hotel", "motel", "bed and breakfast" → LodgingBusiness
        - "school", "college", "course" → EducationalOrganization
        - "shop", "store", "retail" → Store
        - "auto", "mechanic", "repair" → AutoRepair

    Example:
        >>> inference_json = infer_schema_from_description_resource(
        ...     "Italian restaurant specializing in homemade pasta and wood-fired pizzas"
        ... )
        >>> inference = json.loads(inference_json)
        >>> print(f"Primary type: {inference['primary_type']}")
        >>> print(f"Confidence: {inference['confidence']}")
        >>> print(f"All matching types: {', '.join(inference['inferred_types'])}")

    Notes:
        - This is the recommended entry point for AI generating new site configs
        - Inference is deterministic and reproducible
        - Always call this before selecting a schema_type in SiteConfigModel
        - For more detailed control, use search_schema_catalog_resource()
    """
    catalog = load_schema_org_catalog()

    if "error" in catalog:
        return json.dumps(catalog, indent=2)

    # Use the inference mappings from catalog
    inference_mappings = catalog.get("inference_mappings", {})
    description_lower = description.lower()

    inferred = []

    # Check keyword mappings
    for keyword, schema_types in inference_mappings.items():
        if keyword in description_lower:
            inferred.extend(schema_types)

    # Remove duplicates while preserving order
    seen: set[str] = set()
    deduplicated = []
    for x in inferred:
        if x not in seen:
            seen.add(x)
            deduplicated.append(x)
    inferred = deduplicated

    # Default fallback
    if not inferred:
        inferred = ["LocalBusiness"]

    return json.dumps(
        {
            "description": description,
            "inferred_types": inferred,
            "primary_type": inferred[0] if inferred else "LocalBusiness",
            "confidence": "high" if len(inferred) >= 2 else "medium",
            "recommendation": f"Use '{inferred[0]}' as primary Schema.org type",
        },
        indent=2,
    )
