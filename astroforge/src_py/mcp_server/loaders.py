#!/usr/bin/env python3
# src_py/mcp_server/loaders.py
"""Data loading utilities for MCP server.

This module handles lazy-loading of catalogs, schemas, and examples from the
.mcp/ directory. It provides efficient caching mechanisms to avoid repeated
disk I/O operations for frequently accessed data.

The module exposes four main functions:
- load_model_catalog(): Loads the complete model catalog with categories
- load_schema_org_catalog(): Loads the Schema.org type definitions
- get_model_schema(): Retrieves schema for a specific model
- get_example_config_file(): Loads example configurations for models

All functions implement caching to optimize performance. Catalogs are cached
globally, and individual schemas are cached in a dictionary.

Attributes:
    PROJECT_ROOT: Path to the project root directory.
    MCP_DATA_DIR: Path to the .mcp/ data directory.
    SCHEMAS_DIR: Path to model schemas directory.
    EXAMPLES_DIR: Path to example configs directory.
"""

import json
from pathlib import Path
from typing import Any

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
MCP_DATA_DIR = PROJECT_ROOT / ".mcp"
SCHEMAS_DIR = MCP_DATA_DIR / "schemas"
EXAMPLES_DIR = MCP_DATA_DIR / "examples"

# Lazy-loaded caches
_model_catalog: dict[str, Any] | None = None
_schema_org_catalog: dict[str, Any] | None = None
_model_schemas: dict[str, dict[str, Any]] = {}


def load_model_catalog() -> dict[str, Any]:
    """Load the model catalog from .mcp/catalog.json.

    Implements lazy loading with global caching. On first call, reads the
    catalog file from disk and caches it. Subsequent calls return the cached
    value. If the catalog file is not found, returns an error dictionary.

    Returns:
        A dictionary containing the complete model catalog with structure:
            {
                "models": {...},  # Model definitions
                "categories": {...}  # Category mappings
            }
        If the catalog file is missing, returns an error dictionary with
        instructions to run 'just mcp-sync'.

    Raises:
        json.JSONDecodeError: If the catalog file is malformed JSON.
        IOError: If the file cannot be read due to permission issues.

    Example:
        >>> catalog = load_model_catalog()
        >>> models = catalog.get("models", {})
        >>> if "error" in catalog:
        ...     print("Catalog not available:", catalog["error"])
    """
    global _model_catalog
    if _model_catalog is not None:
        return _model_catalog

    catalog_file = MCP_DATA_DIR / "catalog.json"
    if not catalog_file.exists():
        return {
            "error": "Model catalog not found. Run 'just mcp-sync' to generate MCP data.",
            "models": {},
            "categories": {},
        }

    with open(catalog_file) as f:
        _model_catalog = json.load(f)

    return _model_catalog


def load_schema_org_catalog() -> dict[str, Any]:
    """Load the Schema.org type catalog from .mcp/schema-catalog.json.

    Implements lazy loading with global caching. On first call, reads the
    Schema.org catalog file from disk and caches it. Subsequent calls return
    the cached value. If the catalog file is not found, returns an error
    dictionary.

    The Schema.org catalog contains all available Schema.org types and their
    properties, enabling validation and documentation of structured data.

    Returns:
        A dictionary containing Schema.org type definitions with structure:
            {
                "all_types": [...]  # List of all available types
            }
        If the catalog file is missing, returns an error dictionary with
        instructions to run 'just mcp-sync'.

    Raises:
        json.JSONDecodeError: If the catalog file is malformed JSON.
        IOError: If the file cannot be read due to permission issues.

    Example:
        >>> schema_catalog = load_schema_org_catalog()
        >>> types = schema_catalog.get("all_types", [])
        >>> if "error" in schema_catalog:
        ...     print("Schema.org catalog unavailable")
    """
    global _schema_org_catalog
    if _schema_org_catalog is not None:
        return _schema_org_catalog

    catalog_file = MCP_DATA_DIR / "schema-catalog.json"
    if not catalog_file.exists():
        return {
            "error": "Schema.org catalog not found. Run 'just mcp-sync' to generate MCP data.",
            "all_types": [],
        }

    with open(catalog_file) as f:
        _schema_org_catalog = json.load(f)

    return _schema_org_catalog


def get_model_schema(model_name: str) -> dict[str, Any] | None:
    """Load a specific model schema from .mcp/schemas/{model_name}.json.

    Retrieves the JSON schema for a named model. Implements per-schema caching
    to avoid repeated disk reads for the same model.

    The schema contains the complete Pydantic model definition including
    field names, types, descriptions, and validation constraints.

    Args:
        model_name: The name of the model to retrieve schema for (e.g.,
            "SiteConfigModel", "PageConfigFileStructure").

    Returns:
        A dictionary containing the JSON schema for the model, or None if
        the schema file does not exist.

    Raises:
        json.JSONDecodeError: If the schema file is malformed JSON.
        IOError: If the file cannot be read due to permission issues.

    Example:
        >>> schema = get_model_schema("SiteConfigModel")
        >>> if schema:
        ...     print(f"Properties: {schema.get('properties', {}).keys()}")
        ... else:
        ...     print("Schema not found")
    """
    if model_name in _model_schemas:
        return _model_schemas[model_name]

    schema_file = SCHEMAS_DIR / f"{model_name}.json"
    if not schema_file.exists():
        return None

    with open(schema_file) as f:
        schema: dict[str, Any] = json.load(f)
        _model_schemas[model_name] = schema
        return schema


def get_example_config_file(model_name: str) -> str | None:
    """Load example configuration from .mcp/examples/{model_name}.json.

    Retrieves a complete example configuration file for a specific model.
    This is useful for documentation and validation testing.

    Unlike get_model_schema(), examples are not cached as they are typically
    accessed infrequently and contain full configuration instances.

    Args:
        model_name: The name of the model to retrieve an example for (e.g.,
            "SiteConfigModel", "PageConfigFileStructure").

    Returns:
        The example configuration as a raw JSON string, or None if no example
        file exists for the given model.

    Raises:
        IOError: If the file cannot be read due to permission issues.

    Example:
        >>> example_json = get_example_config_file("SiteConfigModel")
        >>> if example_json:
        ...     import json
        ...     example = json.loads(example_json)
        ...     print(f"Site name: {example.get('site_name')}")
    """
    example_file = EXAMPLES_DIR / f"{model_name}.json"
    if not example_file.exists():
        return None

    with open(example_file) as f:
        return f.read()
