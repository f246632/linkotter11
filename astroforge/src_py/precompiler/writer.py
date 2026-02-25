"""
Safe configuration file writer with backups and undo capability.

This module provides atomic write operations for ASTROFORGE config files with:
- Automatic backup creation before every write
- Full undo capability via backup restoration
- Batch operations (all-or-nothing semantics)
- Write history tracking
- Automatic backup cleanup (keep last 50 backups)
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from pydantic import BaseModel, Field

from src_py.logging_config import get_logger
from src_py.precompiler.corrections.base import Correction

logger = get_logger(__name__)


# ============================================================================
# RESULT MODELS
# ============================================================================


class WriteResult(BaseModel):
    """Result of a single write operation."""

    success: bool
    backup_id: str | None = None
    files_changed: list[str] = Field(default_factory=list)
    error: str | None = None


class BatchWriteResult(BaseModel):
    """Result of a batch write operation."""

    success: bool
    backup_id: str | None = None
    files_changed: list[str] = Field(default_factory=list)
    corrections_applied: int = 0
    error: str | None = None


class UndoResult(BaseModel):
    """Result of an undo operation."""

    success: bool
    files_restored: list[str] = Field(default_factory=list)
    error: str | None = None


class WriteHistoryEntry(BaseModel):
    """Single entry in write history."""

    id: str
    backup_id: str
    timestamp: str
    operation_type: str  # "single" | "batch"
    files_changed: list[str]
    corrections_applied: int = 0
    description: str


# ============================================================================
# CONFIG WRITER
# ============================================================================


class ConfigWriter:
    """
    Safe config file writer with backups and undo capability.

    Features:
    - Creates timestamped backups before every write
    - Supports single-file and batch operations
    - Full undo capability via backup restoration
    - Maintains write history for audit trail
    - Automatic backup cleanup (keeps last 50)

    Example:
        >>> writer = ConfigWriter(Path("config/my-project"))
        >>> correction = Correction(...)
        >>> result = writer.apply_correction(correction)
        >>> if not result.success:
        ...     # Rollback already happened
        ...     print(f"Write failed: {result.error}")
    """

    def __init__(self, config_dir: Path):
        """
        Initialize ConfigWriter.

        Args:
            config_dir: Root directory of config files (e.g., config/tejl-agency)
        """
        self.config_dir = config_dir.resolve()
        self.backup_dir = self.config_dir / ".astroforge" / "backups"
        self.history_file = self.config_dir / ".astroforge" / "write-history.json"

        # Ensure directories exist
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.history_file.parent.mkdir(parents=True, exist_ok=True)

        # Initialize history file if it doesn't exist
        if not self.history_file.exists():
            self.history_file.write_text("[]", encoding="utf-8")

        logger.info(
            f"ConfigWriter initialized: config_dir={config_dir}, " f"backup_dir={self.backup_dir}"
        )

    # ------------------------------------------------------------------------
    # PUBLIC API - Single Operations
    # ------------------------------------------------------------------------

    def apply_correction(self, correction: Correction) -> WriteResult:
        """
        Apply a single correction with automatic backup and rollback on error.

        Args:
            correction: Correction to apply

        Returns:
            WriteResult with success status and backup_id

        Example:
            >>> correction = Correction(
            ...     correction_type="add_missing_page",
            ...     action="create_file",
            ...     target_file="pages/new-page.yaml",
            ...     new_content="page_id: new-page\\n..."
            ... )
            >>> result = writer.apply_correction(correction)
            >>> print(result.success)  # True if successful
        """
        backup_id = self._generate_backup_id()

        try:
            # Create backup of target file (if it exists)
            self._create_backup(backup_id=backup_id, files=[Path(correction.target_file)])

            # Apply the correction
            files_changed = self._apply_single(correction)

            # Log to history
            self._log_write(
                backup_id=backup_id,
                operation_type="single",
                files_changed=files_changed,
                corrections_applied=1,
                description=f"Applied {correction.issue.rule_id} to {correction.target_file}",
            )

            logger.info(
                f"Correction applied successfully: {correction.issue.rule_id} "
                f"(backup_id={backup_id})"
            )

            return WriteResult(success=True, backup_id=backup_id, files_changed=files_changed)

        except Exception as e:
            logger.error(
                f"Correction failed, rolling back: {correction.issue.rule_id} - {e}",
                exc_info=True,
            )

            # Rollback on error
            self._restore_backup(backup_id)

            return WriteResult(success=False, error=str(e))

    # ------------------------------------------------------------------------
    # PUBLIC API - Batch Operations
    # ------------------------------------------------------------------------

    def apply_batch(self, corrections: list[Correction]) -> BatchWriteResult:
        """
        Apply multiple corrections atomically (all-or-nothing).

        If ANY correction fails, the ENTIRE batch is rolled back.

        Args:
            corrections: List of corrections to apply

        Returns:
            BatchWriteResult with success status

        Example:
            >>> corrections = [
            ...     Correction(...),  # Create page
            ...     Correction(...),  # Add navigation link
            ...     Correction(...),  # Update translations
            ... ]
            >>> result = writer.apply_batch(corrections)
            >>> if result.success:
            ...     print(f"Applied {result.corrections_applied} corrections")
        """
        if not corrections:
            return BatchWriteResult(success=True, corrections_applied=0, files_changed=[])

        backup_id = self._generate_backup_id()

        try:
            # Collect all files that will be modified
            all_files = [Path(c.target_file) for c in corrections]

            # Track which files existed before batch (for rollback)
            existing_files = {f: (self.config_dir / f).exists() for f in all_files}

            # Create backup of all affected files
            self._create_backup(backup_id=backup_id, files=all_files)

            # Apply all corrections
            all_files_changed: list[str] = []
            for correction in corrections:
                files_changed = self._apply_single(correction)
                all_files_changed.extend(files_changed)

            # Log to history
            self._log_write(
                backup_id=backup_id,
                operation_type="batch",
                files_changed=all_files_changed,
                corrections_applied=len(corrections),
                description=f"Batch applied {len(corrections)} corrections",
            )

            logger.info(
                f"Batch applied successfully: {len(corrections)} corrections "
                f"(backup_id={backup_id})"
            )

            return BatchWriteResult(
                success=True,
                backup_id=backup_id,
                files_changed=all_files_changed,
                corrections_applied=len(corrections),
            )

        except Exception as e:
            logger.error(
                f"Batch operation failed, rolling back entire batch: {e}",
                exc_info=True,
            )

            # Rollback entire batch
            self._restore_backup(backup_id)

            # Delete any files that were created during this batch
            for file_path, existed_before in existing_files.items():
                if not existed_before:
                    created_file = self.config_dir / file_path
                    if created_file.exists():
                        created_file.unlink()
                        logger.debug(f"Deleted file created during failed batch: {created_file}")

            return BatchWriteResult(success=False, error=str(e))

    # ------------------------------------------------------------------------
    # PUBLIC API - Undo
    # ------------------------------------------------------------------------

    def undo_last(self) -> UndoResult:
        """
        Undo the last write operation by restoring from backup.

        Returns:
            UndoResult with success status

        Example:
            >>> # Oops, that correction was wrong
            >>> result = writer.undo_last()
            >>> if result.success:
            ...     print(f"Restored {len(result.files_restored)} files")
        """
        try:
            # Get last write from history
            last_write = self._get_last_write()
            if not last_write:
                return UndoResult(success=False, error="Nothing to undo")

            # Restore from backup
            files_restored = self._restore_backup(last_write.backup_id)

            # Remove from history
            self._remove_from_history(last_write.id)

            logger.info(
                f"Undo successful: restored {len(files_restored)} files "
                f"(backup_id={last_write.backup_id})"
            )

            return UndoResult(success=True, files_restored=files_restored)

        except Exception as e:
            logger.error(f"Undo failed: {e}", exc_info=True)
            return UndoResult(success=False, error=str(e))

    def get_history(self, limit: int = 50) -> list[WriteHistoryEntry]:
        """
        Get write history (most recent first).

        Args:
            limit: Maximum number of entries to return

        Returns:
            List of WriteHistoryEntry objects
        """
        history = self._load_history()
        return history[:limit]

    # ------------------------------------------------------------------------
    # INTERNAL - File Operations
    # ------------------------------------------------------------------------

    def _apply_single(self, correction: Correction) -> list[str]:
        """
        Apply a single correction to disk.

        Args:
            correction: Correction to apply

        Returns:
            List of file paths that were changed

        Raises:
            Exception: If write operation fails
        """
        target_path = self.config_dir / correction.target_file

        if correction.action == "create_file":
            # Create parent directories if needed
            target_path.parent.mkdir(parents=True, exist_ok=True)

            # Write new file
            if correction.new_content is None:
                raise ValueError("new_content is required for create_file action")
            target_path.write_text(correction.new_content, encoding="utf-8")

            logger.debug(f"Created file: {target_path}")
            return [str(correction.target_file)]

        elif correction.action == "modify_file":
            # Overwrite existing file
            if correction.new_content is None:
                raise ValueError("new_content is required for modify_file action")
            target_path.write_text(correction.new_content, encoding="utf-8")

            logger.debug(f"Modified file: {target_path}")
            return [str(correction.target_file)]

        elif correction.action == "delete_file":
            # Delete file
            if target_path.exists():
                target_path.unlink()
                logger.debug(f"Deleted file: {target_path}")
            return [str(correction.target_file)]

        else:
            raise ValueError(f"Unknown action: {correction.action}")

    # ------------------------------------------------------------------------
    # INTERNAL - Backup Operations
    # ------------------------------------------------------------------------

    def _generate_backup_id(self) -> str:
        """Generate unique backup ID with timestamp."""
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        unique_id = uuid4().hex[:8]
        return f"{timestamp}-{unique_id}"

    def _create_backup(self, backup_id: str, files: list[Path]) -> list[str]:
        """
        Create backup of specified files.

        Args:
            backup_id: Unique backup identifier
            files: List of file paths to backup (relative to config_dir)

        Returns:
            List of files that were backed up
        """
        backup_path = self.backup_dir / backup_id
        backup_path.mkdir(parents=True, exist_ok=True)

        backed_up: list[str] = []

        for file_path in files:
            source = self.config_dir / file_path

            # Only backup if file exists
            if not source.exists():
                continue

            # Preserve directory structure in backup
            dest = backup_path / file_path
            dest.parent.mkdir(parents=True, exist_ok=True)

            # Copy file to backup
            shutil.copy2(source, dest)
            backed_up.append(str(file_path))

            logger.debug(f"Backed up: {source} -> {dest}")

        # Cleanup old backups (keep last 50)
        self._cleanup_old_backups(keep_count=50)

        return backed_up

    def _restore_backup(self, backup_id: str) -> list[str]:
        """
        Restore files from backup.

        Args:
            backup_id: Backup to restore from

        Returns:
            List of files that were restored

        Raises:
            FileNotFoundError: If backup doesn't exist
        """
        backup_path = self.backup_dir / backup_id

        if not backup_path.exists():
            raise FileNotFoundError(f"Backup not found: {backup_id}")

        restored: list[str] = []

        # Restore all files from backup
        for backup_file in backup_path.rglob("*"):
            if not backup_file.is_file():
                continue

            # Calculate relative path
            rel_path = backup_file.relative_to(backup_path)

            # Restore to original location
            dest = self.config_dir / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup_file, dest)

            restored.append(str(rel_path))
            logger.debug(f"Restored: {backup_file} -> {dest}")

        return restored

    def _cleanup_old_backups(self, keep_count: int = 50) -> None:
        """
        Remove old backups, keeping only the most recent N.

        Args:
            keep_count: Number of backups to keep
        """
        if not self.backup_dir.exists():
            return

        # Get all backup directories sorted by modification time (newest first)
        backups = sorted(
            [d for d in self.backup_dir.iterdir() if d.is_dir()],
            key=lambda d: d.stat().st_mtime,
            reverse=True,
        )

        # Remove old backups
        for backup in backups[keep_count:]:
            shutil.rmtree(backup)
            logger.debug(f"Removed old backup: {backup.name}")

    # ------------------------------------------------------------------------
    # INTERNAL - History Management
    # ------------------------------------------------------------------------

    def _load_history(self) -> list[WriteHistoryEntry]:
        """Load write history from disk."""
        if not self.history_file.exists():
            return []

        try:
            data = json.loads(self.history_file.read_text(encoding="utf-8"))
            return [WriteHistoryEntry(**entry) for entry in data]
        except Exception as e:
            logger.error(f"Failed to load history: {e}")
            return []

    def _save_history(self, history: list[WriteHistoryEntry]) -> None:
        """Save write history to disk."""
        data = [entry.model_dump() for entry in history]
        self.history_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _log_write(
        self,
        backup_id: str,
        operation_type: str,
        files_changed: list[str],
        corrections_applied: int,
        description: str,
    ) -> None:
        """Add entry to write history."""
        history = self._load_history()

        entry = WriteHistoryEntry(
            id=uuid4().hex,
            backup_id=backup_id,
            timestamp=datetime.now().isoformat(),
            operation_type=operation_type,
            files_changed=files_changed,
            corrections_applied=corrections_applied,
            description=description,
        )

        # Prepend (most recent first)
        history.insert(0, entry)

        # Keep only last 100 entries
        history = history[:100]

        self._save_history(history)

    def _get_last_write(self) -> WriteHistoryEntry | None:
        """Get the most recent write operation."""
        history = self._load_history()
        return history[0] if history else None

    def _remove_from_history(self, entry_id: str) -> None:
        """Remove entry from history."""
        history = self._load_history()
        history = [entry for entry in history if entry.id != entry_id]
        self._save_history(history)
