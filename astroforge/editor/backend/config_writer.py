#!/usr/bin/env python3
"""Config file writer with atomic writes, backups, and validation.

This module provides safe file writing capabilities for the ASTROFORGE dashboard,
ensuring that configuration modifications are:
1. Validated before writing
2. Written atomically (all-or-nothing)
3. Backed up before overwrite
4. Rollback-capable on errors

Python 3.14.2 Features Used:
- pathlib.Path for all file operations
- F-string enhancements
- Type annotations without string quotes
- Modern error handling
"""

import logging

# Import config models for validation
import sys
import time
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src_py"))

from config_models.page import PageConfigFileStructure
from config_models.site import SiteConfigModel

logger = logging.getLogger(__name__)

# =============================================================================
# VALIDATION
# =============================================================================


def validate_before_write(
    content: str, config_type: Literal["site", "page", "collection_item"]
) -> tuple[bool, list[str]]:
    """Validate YAML content against Pydantic models before writing.

    Args:
        content: YAML string to validate
        config_type: Type of config (determines which Pydantic model to use)

    Returns:
        Tuple of (is_valid, error_messages)
        - is_valid: True if validation passed
        - error_messages: List of error strings (empty if valid)

    Examples:
        >>> yaml_content = "page_id: home\\ntitle: {en: 'Home'}\\n..."
        >>> is_valid, errors = validate_before_write(yaml_content, "page")
        >>> if not is_valid:
        ...     print(f"Validation failed: {errors}")
    """
    errors: list[str] = []

    # Step 1: Validate YAML syntax
    try:
        data = yaml.safe_load(content)
    except yaml.YAMLError as e:
        return False, [f"YAML syntax error: {e}"]

    if not isinstance(data, dict):
        return False, ["YAML content must be a dictionary/object"]

    # Step 2: Validate against Pydantic model
    try:
        if config_type == "site":
            SiteConfigModel(**data)
        elif config_type == "page":
            PageConfigFileStructure(**data)
        elif config_type == "collection_item":
            # Try common collection item types
            # For now, just validate it's a dict with required base fields
            if "page_id" not in data:
                errors.append("Collection item missing 'page_id' field")
            if "title" not in data:
                errors.append("Collection item missing 'title' field")

            if errors:
                return False, errors

        # Validation passed
        return True, []

    except ValidationError as e:
        # Extract Pydantic error messages
        for error in e.errors():
            field_path = " -> ".join(str(loc) for loc in error["loc"])
            msg = error["msg"]
            errors.append(f"{field_path}: {msg}")

        return False, errors

    except Exception as e:
        return False, [f"Validation error: {e}"]


# =============================================================================
# BACKUP SYSTEM
# =============================================================================


def create_backup(file_path: Path) -> Path:
    """Create timestamped backup of existing file.

    Args:
        file_path: Path to file to backup

    Returns:
        Path to created backup file

    Raises:
        FileNotFoundError: If source file doesn't exist
        IOError: If backup creation fails

    Examples:
        >>> backup_path = create_backup(Path("config/site.yaml"))
        >>> print(backup_path)
        config/site.yaml.1706614800.backup
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Cannot backup non-existent file: {file_path}")

    # Generate timestamped backup path
    timestamp = int(time.time())
    backup_path = file_path.parent / f"{file_path.name}.{timestamp}.backup"

    # Copy file to backup location
    try:
        backup_path.write_bytes(file_path.read_bytes())
        logger.info(f"✅ Backup created: {backup_path}")
        return backup_path
    except Exception as e:
        raise OSError(f"Failed to create backup: {e}") from e


def cleanup_old_backups(file_path: Path, keep_count: int = 10) -> int:
    """Remove old backup files, keeping only the most recent N backups.

    Args:
        file_path: Original file path (backups are {filename}.{timestamp}.backup)
        keep_count: Number of most recent backups to keep

    Returns:
        Number of backups deleted

    Examples:
        >>> deleted = cleanup_old_backups(Path("config/site.yaml"), keep_count=5)
        >>> print(f"Deleted {deleted} old backups")
    """
    # Find all backup files for this file
    backup_pattern = f"{file_path.name}.*.backup"
    backup_files = sorted(
        file_path.parent.glob(backup_pattern),
        key=lambda p: p.stat().st_mtime,
        reverse=True,  # Newest first
    )

    # Delete old backups beyond keep_count
    deleted_count = 0
    for old_backup in backup_files[keep_count:]:
        try:
            old_backup.unlink()
            deleted_count += 1
            logger.debug(f"Deleted old backup: {old_backup.name}")
        except Exception as e:
            logger.warning(f"Failed to delete old backup {old_backup}: {e}")

    if deleted_count > 0:
        logger.info(f"🗑️  Cleaned up {deleted_count} old backup(s)")

    return deleted_count


def rollback_from_backup(file_path: Path, backup_path: Path) -> bool:
    """Restore file from backup (rollback operation).

    Args:
        file_path: Target file path to restore
        backup_path: Backup file path to restore from

    Returns:
        True if rollback succeeded, False otherwise

    Examples:
        >>> success = rollback_from_backup(
        ...     Path("config/site.yaml"),
        ...     Path("config/site.yaml.1706614800.backup")
        ... )
        >>> if success:
        ...     print("Rollback successful")
    """
    if not backup_path.exists():
        logger.error(f"❌ Backup file not found: {backup_path}")
        return False

    try:
        # Restore from backup
        file_path.write_bytes(backup_path.read_bytes())
        logger.info(f"♻️  Rolled back from backup: {backup_path.name}")
        return True
    except Exception as e:
        logger.error(f"❌ Rollback failed: {e}")
        return False


# =============================================================================
# ATOMIC FILE WRITING
# =============================================================================


def write_config_atomic(
    file_path: Path,
    content: str,
    create_backup_file: bool = True,
    cleanup_backups: bool = True,
    keep_backup_count: int = 10,
) -> dict[str, Any]:
    """Write config file atomically with backup and validation.

    This is the main entry point for safe file writing. It performs:
    1. Create backup of existing file (if requested)
    2. Write to temporary file
    3. Atomic rename to target path
    4. Cleanup old backups (if requested)

    Args:
        file_path: Target file path to write
        content: YAML content string to write
        create_backup_file: Whether to backup existing file before overwrite
        cleanup_backups: Whether to cleanup old backups after write
        keep_backup_count: Number of backups to keep (if cleanup enabled)

    Returns:
        Dictionary with operation results:
        {
            "success": bool,
            "file_path": str,
            "backup_path": str | None,
            "bytes_written": int,
            "backups_cleaned": int,
            "message": str
        }

    Raises:
        ValueError: If content is empty
        IOError: If file write fails

    Examples:
        >>> result = write_config_atomic(
        ...     Path("config/tejl-agency/pages/home.yaml"),
        ...     yaml_content,
        ...     create_backup=True
        ... )
        >>> if result["success"]:
        ...     print(f"Written {result['bytes_written']} bytes")
    """
    if not content or not content.strip():
        raise ValueError("Cannot write empty content")

    # Ensure parent directory exists
    file_path.parent.mkdir(parents=True, exist_ok=True)

    backup_path: Path | None = None
    backups_cleaned = 0

    try:
        # Step 1: Create backup if file exists and backup requested
        if create_backup_file and file_path.exists():
            backup_path = create_backup(file_path)

        # Step 2: Write to temporary file first (atomic write pattern)
        temp_path = file_path.parent / f".{file_path.name}.tmp"

        try:
            temp_path.write_text(content, encoding="utf-8")
            bytes_written = len(content.encode("utf-8"))

            # Step 3: Atomic rename (replace existing file)
            temp_path.replace(file_path)

            logger.info(f"✅ Written {bytes_written} bytes to {file_path}")

            # Step 4: Cleanup old backups
            if cleanup_backups and backup_path:
                backups_cleaned = cleanup_old_backups(file_path, keep_backup_count)

            return {
                "success": True,
                "file_path": str(file_path),
                "backup_path": str(backup_path) if backup_path else None,
                "bytes_written": bytes_written,
                "backups_cleaned": backups_cleaned,
                "message": "File written successfully",
            }

        except Exception as e:
            # Cleanup temp file if it exists
            if temp_path.exists():
                temp_path.unlink()

            # Attempt rollback if backup exists
            if backup_path and backup_path.exists():
                logger.warning("⚠️  Write failed, attempting rollback...")
                if rollback_from_backup(file_path, backup_path):
                    raise OSError(f"Write failed, rolled back from backup: {e}") from e
                else:
                    raise OSError(f"Write failed AND rollback failed: {e}") from e
            else:
                raise OSError(f"Write failed (no backup available): {e}") from e

    except Exception as e:
        return {
            "success": False,
            "file_path": str(file_path),
            "backup_path": str(backup_path) if backup_path else None,
            "bytes_written": 0,
            "backups_cleaned": 0,
            "message": f"Write failed: {e}",
        }


# =============================================================================
# YAML SERIALIZATION
# =============================================================================


def serialize_to_yaml(data: dict[str, Any], preserve_order: bool = True) -> str:
    """Serialize dictionary to YAML string with clean formatting.

    Args:
        data: Dictionary to serialize
        preserve_order: Whether to preserve key order (default: True)

    Returns:
        YAML string with proper formatting

    Examples:
        >>> data = {"page_id": "home", "title": {"en": "Home"}}
        >>> yaml_str = serialize_to_yaml(data)
        >>> print(yaml_str)
        page_id: home
        title:
          en: Home
    """
    try:
        yaml_str = yaml.safe_dump(
            data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=not preserve_order,
            indent=2,
            width=120,
        )
        return yaml_str
    except Exception as e:
        raise ValueError(f"YAML serialization failed: {e}") from e


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================


def get_backup_list(file_path: Path) -> list[Path]:
    """Get list of all backup files for a given file path.

    Args:
        file_path: Original file path

    Returns:
        List of backup paths, sorted by timestamp (newest first)

    Examples:
        >>> backups = get_backup_list(Path("config/site.yaml"))
        >>> for backup in backups:
        ...     print(backup.name)
    """
    backup_pattern = f"{file_path.name}.*.backup"
    backup_files = sorted(
        file_path.parent.glob(backup_pattern),
        key=lambda p: p.stat().st_mtime,
        reverse=True,  # Newest first
    )
    return list(backup_files)


def get_file_stats(file_path: Path) -> dict[str, Any]:
    """Get statistics about a config file and its backups.

    Args:
        file_path: File path to analyze

    Returns:
        Dictionary with file statistics

    Examples:
        >>> stats = get_file_stats(Path("config/site.yaml"))
        >>> print(f"File size: {stats['size_bytes']} bytes")
        >>> print(f"Backup count: {stats['backup_count']}")
    """
    if not file_path.exists():
        return {"exists": False, "size_bytes": 0, "backup_count": 0, "backups": []}

    stat = file_path.stat()
    backups = get_backup_list(file_path)

    return {
        "exists": True,
        "size_bytes": stat.st_size,
        "modified_time": stat.st_mtime,
        "backup_count": len(backups),
        "backups": [str(b) for b in backups],
    }
