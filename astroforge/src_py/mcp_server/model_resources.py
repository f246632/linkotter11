#!/usr/bin/env python3
# src_py/mcp_server/model_resources.py
"""
MCP resources for Pydantic model schemas and examples.

This module exposes Pydantic model definitions and validation schemas through the
MCP (Model Context Protocol) interface. It provides AI assistants with access to:

- Complete model catalog with categorization
- Individual JSON schemas for each model
- Compiled example configurations
- Type validation rules and field constraints

These resources enable AI to understand ASTROFORGE configuration structure and
generate valid YAML configs for all available section types.

Example:
    An AI assistant can:
    1. Call list_models_resource() to see available models
    2. Call get_model_schema_resource("HeroSectionContentModel") to get field definitions
    3. Call get_example_config_resource("HeroSectionContentModel") to see valid syntax

Module Functions:
    - list_models_resource(): List all available models with categories
    - get_model_schema_resource(model_name): Get JSON schema for a specific model
    - get_all_schemas_resource(): Get metadata for all models at once
    - get_example_config_resource(model_name): Get example configuration for a model
"""

import json

from .loaders import (
    get_example_config_file,
    get_model_schema,
    load_model_catalog,
)


def list_models_resource() -> str:
    """List all available Pydantic models in the catalog.

    Loads the complete model catalog and returns a structured index of all available
    Pydantic models, organized by category. This is the entry point for discovering
    what models can be used in ASTROFORGE configurations.

    Args:
        None

    Returns:
        str: JSON string containing:
            - models (list): Sorted list of all model names (e.g., "SiteConfigModel",
                           "HeroSectionContentModel")
            - count (int): Total number of models available
            - categories (dict): Models grouped by category
                                E.g., {"content_sections": ["HeroSectionContentModel", ...],
                                       "site_config": ["SiteConfigModel", ...]}
            - description (str): Human-readable module description
            - generated_at (str): ISO timestamp of catalog generation

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return JSON Structure:
        {
            "models": ["BlogPostItemModel", "HeroSectionContentModel", "SiteConfigModel", ...],
            "count": 25,
            "categories": {
                "content_sections": ["HeroSectionContentModel", "FeaturesSectionContentModel", ...],
                "collections": ["BlogPostItemModel", "AuthorItemModel", ...],
                "site_config": ["SiteConfigModel"]
            },
            "description": "Available Pydantic models for ASTROFORGE config creation",
            "generated_at": "2026-02-04T18:00:00Z"
        }

    Example:
        >>> result = list_models_resource()
        >>> data = json.loads(result)
        >>> print(f"Found {data['count']} models in {len(data['categories'])} categories")
    """
    catalog = load_model_catalog()

    if "error" in catalog:
        return json.dumps(catalog, indent=2)

    models = list(catalog.get("models", {}).keys())
    categories = catalog.get("categories", {})

    return json.dumps(
        {
            "models": sorted(models),
            "count": len(models),
            "categories": categories,
            "description": "Available Pydantic models for ASTROFORGE config creation",
            "generated_at": catalog.get("generated_at"),
        },
        indent=2,
    )


def get_model_schema_resource(model_name: str) -> str:
    """Get the complete JSON schema for a specific Pydantic model.

    Retrieves the JSON Schema (draft 7) representation of a model, which defines all
    fields, their types, validation constraints, and nesting structure. This is the
    authoritative source for understanding model structure and generating valid configs.

    Args:
        model_name (str): Exact name of the model to fetch.
                         Examples: "SiteConfigModel", "HeroSectionContentModel",
                                  "BlogPostItemModel", "FeaturesSectionContentModel"

    Returns:
        str: JSON string containing the complete JSON Schema for the model, or error dict.

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return JSON Structure (Success):
        {
            "$schema": "http://json-schema.org/draft-7/schema#",
            "type": "object",
            "title": "SiteConfigModel",
            "properties": {
                "site_url": {
                    "type": "string",
                    "title": "Site URL",
                    "description": "Base URL of the website"
                },
                "site_name": {
                    "type": "string",
                    "minLength": 1
                },
                "language": {
                    "type": "string",
                    "enum": ["en", "de", "es"]
                }
            },
            "required": ["site_url", "site_name"],
            "additionalProperties": false
        }

    Return JSON Structure (Error):
        {
            "error": "Model 'InvalidModel' not found",
            "available_models": ["SiteConfigModel", "HeroSectionContentModel", ...],
            "tip": "Run 'just mcp-sync' if model was recently added"
        }

    Example:
        >>> schema_json = get_model_schema_resource("HeroSectionContentModel")
        >>> schema = json.loads(schema_json)
        >>> required_fields = schema.get("required", [])
        >>> print(f"Required fields: {required_fields}")
    """
    schema = get_model_schema(model_name)

    if schema is None:
        catalog = load_model_catalog()
        available_models = list(catalog.get("models", {}).keys())[:10]
        return json.dumps(
            {
                "error": f"Model '{model_name}' not found",
                "available_models": available_models,
                "tip": "Run 'just mcp-sync' if model was recently added",
            },
            indent=2,
        )

    return json.dumps(schema, indent=2)


def get_all_schemas_resource() -> str:
    """Get the complete model catalog with all schemas in a single response.

    Loads and returns the entire pre-compiled catalog of all available models with
    their schemas, categories, and metadata. Use this for bulk operations or when
    building a comprehensive reference of all available types.

    Args:
        None

    Returns:
        str: JSON string containing complete catalog structure (see Return Structure).

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return JSON Structure (Success):
        {
            "models": {
                "SiteConfigModel": {
                    "schema": { ... full JSON schema ... },
                    "category": "site_config",
                    "description": "Root configuration for a website"
                },
                "HeroSectionContentModel": {
                    "schema": { ... full JSON schema ... },
                    "category": "content_sections",
                    "description": "Hero section with image and CTA"
                }
                ... more models ...
            },
            "categories": {
                "content_sections": ["HeroSectionContentModel", "FeaturesSectionContentModel", ...],
                "collections": ["BlogPostItemModel", ...],
                "site_config": ["SiteConfigModel"]
            },
            "total_models": 25,
            "generated_at": "2026-02-04T18:00:00Z"
        }

    Return JSON Structure (Error):
        {
            "error": "Failed to load model catalog",
            "reason": "Cache file not found or corrupted",
            "tip": "Run 'just mcp-sync' to regenerate catalog"
        }

    Note:
        This response can be large. For single model queries, use
        get_model_schema_resource() instead.

    Example:
        >>> catalog_json = get_all_schemas_resource()
        >>> catalog = json.loads(catalog_json)
        >>> model_count = catalog.get("total_models", 0)
        >>> for model_name in catalog.get("models", {}).keys():
        ...     print(f"Model: {model_name}")
    """
    catalog = load_model_catalog()

    if "error" in catalog:
        return json.dumps(catalog, indent=2)

    return json.dumps(catalog, indent=2)


def get_example_config_resource(model_name: str) -> str:
    """Get a complete example configuration for a specific model.

    Returns a pre-generated example config file (as JSON string) that demonstrates
    valid usage of all fields in a model. This serves as a template for creating
    actual configuration files.

    Args:
        model_name (str): Exact name of the model for which to fetch an example.
                         Examples: "SiteConfigModel", "HeroSectionContentModel",
                                  "BlogPostItemModel"

    Returns:
        str: Either:
            - JSON string representing valid example config (on success)
            - JSON string with error dict (on failure - see Return Structure)

    Raises:
        No exceptions raised. Errors are returned as JSON with "error" key.

    Return Format (Success):
        Raw JSON string of a valid configuration that can be parsed directly.
        Format depends on model:
        - Site configs: YAML-compatible JSON with keys like site_url, site_name, pages, etc.
        - Section configs: Section-specific fields with required content
        - Collection items: Item-specific fields with metadata

    Return JSON Structure (Error):
        {
            "error": "Example config for 'InvalidModel' not found",
            "tip": "Run 'just mcp-sync' to generate example configs"
        }

    Example Usage:
        >>> example_json = get_example_config_resource("HeroSectionContentModel")
        >>> if example_json.startswith("{"):
        ...     example = json.loads(example_json)
        ...     print(f"Example has keys: {list(example.keys())}")
        ... else:
        ...     print("Error fetching example")

    Notes:
        - Examples are pre-generated during 'just mcp-sync' compilation
        - Examples show ALL optional and required fields
        - Examples follow ASTROFORGE field naming conventions
        - Use as template for creating new configs of the same type
    """
    example = get_example_config_file(model_name)

    if example is None:
        return json.dumps(
            {
                "error": f"Example config for '{model_name}' not found",
                "tip": "Run 'just mcp-sync' to generate example configs",
            },
            indent=2,
        )

    return example
