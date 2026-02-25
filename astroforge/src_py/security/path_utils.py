"""Secure path handling utilities to prevent path traversal attacks.

This module provides utilities for safely handling file paths from user input,
preventing directory traversal attacks and ensuring paths remain within allowed
directories.

Example:
    >>> from pathlib import Path
    >>> from src_py.security.path_utils import safe_path_join
    >>> base = Path("/app/config")
    >>> safe_path_join(base, "site.yaml")  # OK
    >>> safe_path_join(base, "../../etc/passwd")  # Raises SecurityError
"""

from pathlib import Path

from src_py.exceptions import SecurityError


def safe_path_join(base: Path, user_input: str) -> Path:
    """Safely join paths, preventing traversal attacks.

    This function ensures that the resulting path is always within the base
    directory, preventing attackers from accessing files outside the intended
    directory tree using techniques like "../../../etc/passwd".

    Args:
        base: Trusted base directory path (must be absolute).
        user_input: User-provided path component (relative path, filename, etc.).

    Returns:
        Resolved absolute path that is guaranteed to be within base directory.

    Raises:
        SecurityError: If path traversal is detected (resolved path escapes base).
        ValueError: If base path is not absolute.

    Example:
        >>> base = Path("/app/config")
        >>> safe_path_join(base, "tejl-agency/site.yaml")
        PosixPath('/app/config/tejl-agency/site.yaml')

        >>> safe_path_join(base, "../../etc/passwd")
        SecurityError: Path traversal detected: ../../etc/passwd

    Security Notes:
        - Always use this function when joining user-provided paths
        - Never trust user input for file paths
        - This prevents both obvious (..) and subtle attacks (symlinks, etc.)
    """
    if not base.is_absolute():
        raise ValueError(f"Base path must be absolute, got: {base}")

    # Resolve the full path (follows symlinks, resolves ..)
    target = (base / user_input).resolve()

    # Verify it's still within the base directory
    try:
        target.relative_to(base.resolve())
    except ValueError:
        raise SecurityError(f"Path traversal detected: {user_input}") from None

    return target


def validate_filename(filename: str, max_length: int = 255) -> str:
    """Validate and sanitize a filename.

    Args:
        filename: User-provided filename.
        max_length: Maximum allowed filename length (default: 255).

    Returns:
        Validated filename.

    Raises:
        ValueError: If filename is invalid or contains dangerous characters.

    Example:
        >>> validate_filename("site-config.yaml")
        'site-config.yaml'

        >>> validate_filename("../../etc/passwd")
        ValueError: Filename contains path separators

        >>> validate_filename("my\x00file.txt")
        ValueError: Filename contains null bytes
    """
    if not filename:
        raise ValueError("Filename cannot be empty")

    if len(filename) > max_length:
        raise ValueError(f"Filename too long (max {max_length} characters)")

    # Check for path separators
    if "/" in filename or "\\" in filename:
        raise ValueError("Filename contains path separators")

    # Check for null bytes (common attack vector)
    if "\x00" in filename:
        raise ValueError("Filename contains null bytes")

    # Check for directory traversal attempts
    if filename.startswith(".") and filename not in {".", ".."}:
        # Allow hidden files but not . or ..
        pass
    elif filename in {".", ".."}:
        raise ValueError("Filename cannot be '.' or '..'")

    return filename


def is_safe_path(path: Path, allowed_bases: list[Path]) -> bool:
    """Check if a path is within any of the allowed base directories.

    Args:
        path: Path to check.
        allowed_bases: List of allowed base directories.

    Returns:
        True if path is within any allowed base, False otherwise.

    Example:
        >>> path = Path("/app/config/tejl-agency/site.yaml")
        >>> allowed = [Path("/app/config"), Path("/app/data")]
        >>> is_safe_path(path, allowed)
        True

        >>> evil_path = Path("/etc/passwd")
        >>> is_safe_path(evil_path, allowed)
        False
    """
    resolved = path.resolve()

    for base in allowed_bases:
        try:
            resolved.relative_to(base.resolve())
            return True
        except ValueError:
            continue

    return False
