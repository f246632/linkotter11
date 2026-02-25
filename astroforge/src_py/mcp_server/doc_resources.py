#!/usr/bin/env python3
# src_py/mcp_server/doc_resources.py
"""
MCP resources for AI configuration documentation.

Provides access to guides, references, and tutorials stored in PROJECT-INTERNAL.
"""

import json
from pathlib import Path

from src_py.exceptions import FileSystemError
from src_py.logging_config import get_logger

logger = get_logger(__name__)

# Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
AI_GUIDE_DIR = PROJECT_ROOT / "PROJECT-INTERNAL" / "GUIDES" / "AI-CONFIG-GUIDE"


def list_documentation_resource() -> str:
    """List all available AI configuration documentation files.

    Returns:
        JSON string containing a dictionary with:
            - documentation: List of available documentation resources
            - count: Number of available resources
            - description: Overview of the resource collection
            Each resource contains: name, uri, description

    Examples:
        >>> result = list_documentation_resource()
        >>> import json
        >>> data = json.loads(result)
        >>> assert 'documentation' in data
        >>> assert 'count' in data
        >>> print(f"Available: {data['count']} documentation files")
    """
    docs = [
        {
            "name": "README",
            "uri": "docs://ai-guide/README",
            "description": "Main AI config creation guide - start here",
        },
        {
            "name": "SCHEMA-REFERENCE",
            "uri": "docs://ai-guide/SCHEMA-REFERENCE",
            "description": "Complete reference for all Pydantic models and their fields",
        },
        {
            "name": "COMPONENT-CATALOG",
            "uri": "docs://ai-guide/COMPONENT-CATALOG",
            "description": "Catalog of all available section components",
        },
        {
            "name": "SYNTAX-RULES",
            "uri": "docs://ai-guide/SYNTAX-RULES",
            "description": "YAML syntax rules and validation requirements",
        },
        {
            "name": "UNIVERSAL-COLLECTIONS",
            "uri": "docs://ai-guide/UNIVERSAL-COLLECTIONS",
            "description": "Guide for creating blog posts, case studies, and collections",
        },
        {
            "name": "COMMON-ERRORS",
            "uri": "docs://ai-guide/COMMON-ERRORS",
            "description": "Common validation errors and how to fix them",
        },
    ]

    return json.dumps(
        {
            "documentation": docs,
            "count": len(docs),
            "description": "AI configuration generation guides and references",
        },
        indent=2,
    )


def get_documentation_resource(doc_name: str) -> str:
    """Get the content of a specific AI configuration documentation file.

    Args:
        doc_name: Name of the documentation file (e.g., "README", "SCHEMA-REFERENCE").
                 Valid options: README, SCHEMA-REFERENCE, COMPONENT-CATALOG, SYNTAX-RULES,
                 UNIVERSAL-COLLECTIONS, COMMON-ERRORS

    Returns:
        Markdown content of the requested documentation file as a string.
        If doc_name is invalid or file not found, returns JSON error object with:
            - error: Error message
            - available: List of valid doc names
            - tip: Suggestion for recovery

    Raises:
        FileSystemError: If the documentation file exists but cannot be read due to I/O errors.
        FileSystemError: If an unexpected error occurs while reading the file.

    Examples:
        >>> content = get_documentation_resource("README")
        >>> assert len(content) > 0
        >>> assert "# " in content or "#" in content  # Markdown content

        >>> # Invalid doc name returns JSON error
        >>> result = get_documentation_resource("INVALID")
        >>> assert "error" in result
    """
    # Map doc names to actual files
    doc_files = {
        "README": "README.md",
        "SCHEMA-REFERENCE": "SCHEMA-REFERENCE.md",
        "COMPONENT-CATALOG": "COMPONENT-CATALOG.md",
        "SYNTAX-RULES": "SYNTAX-RULES.md",
        "UNIVERSAL-COLLECTIONS": "UNIVERSAL-COLLECTIONS.md",
        "COMMON-ERRORS": "COMMON-ERRORS.md",
    }

    if doc_name not in doc_files:
        available = list(doc_files.keys())
        return json.dumps(
            {
                "error": f"Documentation '{doc_name}' not found",
                "available": available,
                "tip": "Use docs://ai-guide/index to see all available documentation",
            },
            indent=2,
        )

    doc_path = AI_GUIDE_DIR / doc_files[doc_name]

    if not doc_path.exists():
        return json.dumps(
            {
                "error": f"Documentation file not found at {doc_path}",
                "expected_path": str(doc_path),
            },
            indent=2,
        )

    try:
        with open(doc_path, encoding="utf-8") as f:
            content = f.read()
        return content
    except FileNotFoundError as e:
        logger.error("Documentation file not found: %s", doc_path)
        raise FileSystemError(f"Documentation file not found: {doc_path}") from e
    except Exception as e:
        logger.exception("Failed to read documentation: %s", doc_path)
        raise FileSystemError(f"Failed to read documentation: {doc_path}") from e
