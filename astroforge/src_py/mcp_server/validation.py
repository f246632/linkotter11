#!/usr/bin/env python3
# src_py/mcp_server/validation.py
"""
YAML config validation tool for MCP server.

Provides schema-based validation against Pydantic models.
"""

import json

import yaml

from src_py.logging_config import get_logger

from .loaders import get_model_schema

logger = get_logger(__name__)


def validate_yaml_config_tool(yaml_content: str, model_name: str = "SiteConfigModel") -> str:
    """Validate a YAML config against a Pydantic model schema.

    Performs schema-based validation of YAML configuration files against registered
    Pydantic models. Checks for required fields and YAML syntax correctness.

    Args:
        yaml_content: YAML content to validate as a string
        model_name: Name of the Pydantic model to validate against.
                   Valid models can be listed via config://models
                   Defaults to "SiteConfigModel"

    Returns:
        JSON string containing validation result dictionary:
            If validation passes:
                - valid: True
                - model: Name of the model used
                - message: Success message
                - note: Reminder that this is schema-based validation

            If validation fails:
                - valid: False
                - error: Description of the error (e.g., "Missing required fields", "YAML parsing error")
                - missing_fields: List of required fields not present (if applicable)
                - details: Additional error details
                - model: Name of the model attempted

    Raises:
        None (all errors are caught and returned as JSON)

    Note:
        This is a schema-based validation using JSON Schema. For full Pydantic validation
        with type coercion and business logic, use the generator which instantiates
        model classes (requires full model_registry).

    Examples:
        >>> import json
        >>> valid_yaml = "name: Test\\ntype: website"
        >>> result = validate_yaml_config_tool(valid_yaml, "SiteConfigModel")
        >>> data = json.loads(result)
        >>> print(data["valid"])  # True or False

        >>> # Invalid YAML syntax
        >>> invalid_yaml = "name: Test\\n  - invalid: [unclosed"
        >>> result = validate_yaml_config_tool(invalid_yaml)
        >>> data = json.loads(result)
        >>> assert data["valid"] is False
        >>> assert "YAML parsing error" in data["error"]

        >>> # Missing required fields
        >>> incomplete_yaml = "name: Test"
        >>> result = validate_yaml_config_tool(incomplete_yaml)
        >>> data = json.loads(result)
        >>> if not data["valid"]:
        ...     print(f"Missing: {data.get('missing_fields', [])}")

        >>> # Unknown model
        >>> result = validate_yaml_config_tool(valid_yaml, "UnknownModel")
        >>> data = json.loads(result)
        >>> assert data["valid"] is False
        >>> assert "not found" in data["error"]
    """
    schema = get_model_schema(model_name)

    if schema is None:
        return json.dumps(
            {
                "valid": False,
                "error": f"Model '{model_name}' not found",
                "tip": "Use config://models to list available models",
            },
            indent=2,
        )

    try:
        # Parse YAML
        data = yaml.safe_load(yaml_content)

        # Basic validation against required fields from schema
        required_fields = schema.get("required", [])
        missing_fields = [field for field in required_fields if field not in data]

        if missing_fields:
            return json.dumps(
                {
                    "valid": False,
                    "error": "Missing required fields",
                    "missing_fields": missing_fields,
                    "model": model_name,
                },
                indent=2,
            )

        return json.dumps(
            {
                "valid": True,
                "model": model_name,
                "message": "YAML config passed schema validation",
                "note": "This is schema-based validation. For full Pydantic validation, use the generator.",
            },
            indent=2,
        )

    except yaml.YAMLError as e:
        logger.error("YAML parsing error in validation: %s", e)
        return json.dumps(
            {
                "valid": False,
                "error": "YAML parsing error",
                "details": str(e),
            },
            indent=2,
        )
    except Exception as e:
        logger.exception("Unexpected error during validation")
        return json.dumps(
            {
                "valid": False,
                "error": "Unexpected error",
                "details": str(e),
            },
            indent=2,
        )
