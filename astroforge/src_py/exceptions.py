"""
ASTROFORGE Exception Hierarchy

This module defines the complete exception hierarchy for the ASTROFORGE framework.
All exceptions inherit from AstroforgeError, enabling consistent error handling
across the codebase.

Usage:
    from src_py.exceptions import ConfigValidationError

    try:
        validate_config(data)
    except ValidationError as e:
        raise ConfigValidationError(
            f"Failed to validate {config_path}"
        ) from e
"""

from typing import Any

# =============================================================================
# BASE EXCEPTION
# =============================================================================


class AstroforgeError(Exception):
    """
    Base exception for all ASTROFORGE errors.

    All custom exceptions in the framework must inherit from this class.
    This allows consumers to catch all ASTROFORGE-related errors with a
    single except clause if needed.
    """


# =============================================================================
# CONFIG & VALIDATION ERRORS
# =============================================================================


class ConfigError(AstroforgeError):
    """Base exception for configuration-related errors."""


class ConfigValidationError(ConfigError):
    """
    Raised when config fails Pydantic validation.

    This indicates the YAML config does not match the expected schema.
    Common causes:
    - Missing required fields
    - Invalid field types
    - Value constraint violations
    """


class ConfigLoadError(ConfigError):
    """
    Raised when config file cannot be loaded from disk.

    Common causes:
    - File not found
    - Permission denied
    - Invalid YAML syntax
    """


class ConfigWriteError(ConfigError):
    """
    Raised when config file cannot be written to disk.

    Common causes:
    - Permission denied
    - Disk full
    - Invalid file path
    """


# =============================================================================
# URL & ROUTING ERRORS
# =============================================================================


class URLError(AstroforgeError):
    """Base exception for URL-related errors."""


class URLGenerationError(URLError):
    """
    Raised when URL cannot be generated.

    Common causes:
    - Missing slug
    - Invalid characters in slug
    - Slug conflict detected
    """


class SlugConflictError(URLError):
    """
    Raised when multiple pages/items have the same slug.

    Slugs must be unique at the same URL level to prevent routing conflicts.
    """


# =============================================================================
# SCHEMA & STRUCTURED DATA ERRORS
# =============================================================================


class SchemaError(AstroforgeError):
    """Base exception for Schema.org structured data errors."""


class SchemaGenerationError(SchemaError):
    """
    Raised when JSON-LD schema generation fails.

    Common causes:
    - Missing required schema fields
    - Invalid schema type
    - Data type mismatches
    """


class SchemaValidationError(SchemaError):
    """
    Raised when generated JSON-LD fails validation.

    Common causes:
    - Invalid JSON syntax
    - Missing required properties for schema type
    - Invalid property values
    """


class SchemaNotFoundError(SchemaError):
    """
    Raised when requested Schema.org type doesn't exist in catalog.

    The framework supports 150+ Schema.org types. This error indicates
    an attempt to use an unsupported type.
    """


# =============================================================================
# COLLECTION ERRORS
# =============================================================================


class CollectionError(AstroforgeError):
    """Base exception for collection-related errors."""


class CollectionItemNotFoundError(CollectionError):
    """
    Raised when referenced collection item doesn't exist.

    Common causes:
    - Blog post references non-existent author
    - Invalid author_slug or category_slug
    - Item deleted but references remain
    """


class CollectionFolderError(CollectionError):
    """
    Raised when collection folder structure is invalid.

    Common causes:
    - Missing -colllection folder (3 L's required)
    - page_id ends with -colllection (reserved suffix)
    """


# =============================================================================
# MULTILINGUAL ERRORS
# =============================================================================


class MultilingualError(AstroforgeError):
    """Base exception for multilingual content errors."""


class MissingTranslationError(MultilingualError):
    """
    Raised when required translation is missing.

    Common causes:
    - Page missing content for configured language
    - Inconsistent language coverage across pages
    """


class HrefLangError(MultilingualError):
    """
    Raised when hreflang tag generation fails.

    Common causes:
    - Missing x-default tag
    - Circular hreflang references
    - Language code mismatch
    """


# =============================================================================
# MCP SERVER ERRORS
# =============================================================================


class MCPError(AstroforgeError):
    """Base exception for MCP server errors."""


class MCPSyncError(MCPError):
    """
    Raised when MCP data sync fails.

    Common causes:
    - Pydantic model changes not synced
    - Schema file generation failure
    - Permission issues writing to .mcp/
    """


class MCPResourceNotFoundError(MCPError):
    """
    Raised when requested MCP resource doesn't exist.

    Common causes:
    - Invalid model name
    - Resource not yet synced
    """


# =============================================================================
# FILE SYSTEM ERRORS
# =============================================================================


class FileSystemError(AstroforgeError):
    """Base exception for file system operations."""


class BackupError(FileSystemError):
    """
    Raised when backup operation fails.

    Common causes:
    - Insufficient disk space
    - Permission denied for backup directory
    """


class RollbackError(FileSystemError):
    """
    Raised when rollback operation fails.

    This is a critical error - the system may be in an inconsistent state.
    """


class AtomicWriteError(FileSystemError):
    """
    Raised when atomic write operation fails.

    Atomic writes ensure all-or-nothing file updates. If this fails,
    the original file should remain unchanged.
    """


# =============================================================================
# GENERATION ERRORS
# =============================================================================


class GenerationError(AstroforgeError):
    """Base exception for site generation errors."""


class TemplateRenderError(GenerationError):
    """
    Raised when template rendering fails.

    Common causes:
    - Missing template file
    - Invalid Jinja2 syntax
    - Missing template variables
    """


class ComponentGenerationError(GenerationError):
    """
    Raised when component generation fails.

    Common causes:
    - Invalid component data
    - Missing required component fields
    - Component type not registered
    """


# =============================================================================
# VALIDATION ERRORS
# =============================================================================


class ValidationError(AstroforgeError):
    """Base exception for validation errors."""


class PrefixValidationError(ValidationError):
    """
    Raised when URL prefix validation fails.

    Common causes:
    - Invalid characters in prefix
    - Prefix conflicts with reserved routes
    """


class HTMLValidationError(ValidationError):
    """
    Raised when generated HTML fails validation.

    Common causes:
    - Invalid HTML structure
    - Missing required tags (canonical, hreflang)
    - Broken internal links
    """


# =============================================================================
# SECURITY ERRORS
# =============================================================================


class SecurityError(AstroforgeError):
    """
    Base exception for security-related errors.

    Raised when security violations are detected, such as:
    - Path traversal attempts
    - Invalid file access attempts
    - Malicious input patterns
    """


class PathTraversalError(SecurityError):
    """
    Raised when path traversal attack is detected.

    Common causes:
    - User input contains ../
    - Resolved path escapes allowed directory
    - Symlink points outside allowed paths

    Example:
        >>> safe_path_join(Path("/app/config"), "../../etc/passwd")
        PathTraversalError: Path traversal detected: ../../etc/passwd
    """


class InvalidFilenameError(SecurityError):
    """
    Raised when filename contains dangerous characters.

    Common causes:
    - Filename contains path separators (/ or \\)
    - Filename contains null bytes
    - Filename is . or ..
    """


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================


def format_exception_message(
    context: str,
    details: dict[str, Any] | None = None,
) -> str:
    """
    Format exception message with context and details.

    Args:
        context: High-level description of what failed
        details: Optional dict of relevant details (page_id, file_path, etc.)

    Returns:
        Formatted error message

    Example:
        >>> format_exception_message(
        ...     "Failed to generate page",
        ...     {"page_id": "about", "language": "en"}
        ... )
        "Failed to generate page: page_id='about', language='en'"
    """
    if not details:
        return context

    details_str = ", ".join(f"{k}={v!r}" for k, v in details.items())
    return f"{context}: {details_str}"
