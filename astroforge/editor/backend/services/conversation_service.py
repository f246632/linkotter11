#!/usr/bin/env python3
"""Service for managing AI conversation threads in the dashboard inbox.

This module provides file-based persistence for AI conversation threads,
organised per project in `.astroforge/conversations/<project_id>/`.
Each conversation is a single JSON file keyed by its UUID.

Services:
    ConversationService: CRUD operations for AI conversation threads

Architecture:
    FastAPI Route → ConversationService → JSON files on disk

Storage layout::

    <project_root>/
    └── .astroforge/
        └── conversations/
            └── <project_id>/
                └── <conversation_id>.json

Example:
    >>> from pathlib import Path
    >>> from editor.backend.services.conversation_service import ConversationService
    >>> service = ConversationService(project_root=Path("/path/to/project"))
    >>> conv = service.create_conversation(
    ...     project_id="tejl-agency",
    ...     task_type="precompiler_fix",
    ...     title="REF002 - Missing author reference",
    ...     initial_message="How should I fix this missing author reference?",
    ... )
    >>> conv["status"]
    'open'
"""
import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ConversationService:
    """Service layer for AI conversation thread management.

    Stores each conversation as an individual JSON file under
    ``<project_root>/.astroforge/conversations/<project_id>/``.
    Provides list, get, create, message-append, status-update, and delete
    operations with graceful handling of missing files.

    Attributes:
        project_root: Absolute path to the ASTROFORGE project root.
        conversations_dir: Root directory for all stored conversations
            (``<project_root>/.astroforge/conversations``).

    Example:
        >>> service = ConversationService(project_root=Path.cwd())
        >>> convs = service.get_conversations("tejl-agency")
        >>> len(convs)
        0
    """

    def __init__(self, project_root: Path) -> None:
        """Initialise the conversation service.

        Args:
            project_root: Path to the project root directory (the directory
                that contains ``config/``, ``.astroforge/``, etc.).

        Example:
            >>> service = ConversationService(project_root=Path("/path/to/project"))
            >>> service.conversations_dir.name
            'conversations'
        """
        self.project_root = project_root
        self.conversations_dir = project_root / ".astroforge" / "conversations"

    # -------------------------------------------------------------------------
    # Public API
    # -------------------------------------------------------------------------

    def get_conversations(
        self,
        project_id: str,
        task_type: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return all conversations for a project, optionally filtered.

        Conversations are returned sorted by ``updated_at`` descending
        (most recently updated first).

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            task_type: Optional filter — only return conversations whose
                ``task_type`` matches this value.
            status: Optional filter — only return conversations whose
                ``status`` matches this value (``"open"``, ``"resolved"``,
                or ``"dismissed"``).

        Returns:
            List of conversation dicts.  Empty list if the project directory
            does not exist or contains no conversations.

        Example:
            >>> convs = service.get_conversations("tejl-agency", status="open")
            >>> all(c["status"] == "open" for c in convs)
            True
        """
        project_dir = self.conversations_dir / project_id
        if not project_dir.exists():
            return []

        conversations: list[dict[str, Any]] = []
        for json_path in project_dir.glob("*.json"):
            conv = self._load_conversation(json_path)
            if conv is None:
                continue

            # Apply optional filters
            if task_type is not None and conv.get("task_type") != task_type:
                continue
            if status is not None and conv.get("status") != status:
                continue

            conversations.append(conv)

        # Sort by updated_at descending (most recent first)
        conversations.sort(key=lambda c: c.get("updated_at", ""), reverse=True)
        return conversations

    def get_conversation(self, project_id: str, conversation_id: str) -> dict[str, Any] | None:
        """Return a single conversation by ID.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            conversation_id: UUID string identifying the conversation.

        Returns:
            Conversation dict, or ``None`` if not found.

        Example:
            >>> conv = service.get_conversation("tejl-agency", "nonexistent-id")
            >>> conv is None
            True
        """
        path = self._get_conv_path(project_id, conversation_id)
        if not path.exists():
            return None
        return self._load_conversation(path)

    def create_conversation(
        self,
        project_id: str,
        task_type: str,
        title: str,
        initial_message: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Create a new conversation thread with an initial user message.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            task_type: Category of the conversation.  One of
                ``"precompiler_fix"``, ``"structured_data"``,
                ``"opportunity"``, or ``"general"``.
            title: Human-readable title for the conversation thread.
            initial_message: Content of the first user message.
            metadata: Optional key/value pairs attached to the first message
                (e.g. ``{"rule_id": "REF002", "affected_file": "pages/home.yaml"}``).

        Returns:
            The newly created conversation dict (including its generated ID).

        Example:
            >>> conv = service.create_conversation(
            ...     project_id="tejl-agency",
            ...     task_type="precompiler_fix",
            ...     title="REF002 - Missing author reference",
            ...     initial_message="How do I fix this?",
            ...     metadata={"rule_id": "REF002"},
            ... )
            >>> conv["task_type"]
            'precompiler_fix'
            >>> len(conv["messages"])
            1
        """
        now = datetime.utcnow().isoformat()
        conversation_id = str(uuid.uuid4())
        message_id = str(uuid.uuid4())

        conversation: dict[str, Any] = {
            "id": conversation_id,
            "project_id": project_id,
            "task_type": task_type,
            "title": title,
            "created_at": now,
            "updated_at": now,
            "status": "open",
            "messages": [
                {
                    "id": message_id,
                    "role": "user",
                    "content": initial_message,
                    "timestamp": now,
                    "metadata": metadata or {},
                }
            ],
        }

        self._save_conversation(project_id, conversation)
        logger.info(
            "Created conversation %s (%s) for project %s",
            conversation_id,
            task_type,
            project_id,
        )
        return conversation

    def add_message(
        self,
        project_id: str,
        conversation_id: str,
        role: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Append a message to an existing conversation.

        Updates the conversation's ``updated_at`` timestamp.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            conversation_id: UUID string identifying the target conversation.
            role: Message author — either ``"user"`` or ``"assistant"``.
            content: Text content of the message.
            metadata: Optional key/value pairs for this message.

        Returns:
            The updated conversation dict with the new message appended.

        Raises:
            FileNotFoundError: If the conversation does not exist.

        Example:
            >>> updated = service.add_message(
            ...     project_id="tejl-agency",
            ...     conversation_id=conv["id"],
            ...     role="assistant",
            ...     content="Here is how you fix the missing reference ...",
            ... )
            >>> len(updated["messages"])
            2
        """
        path = self._get_conv_path(project_id, conversation_id)
        if not path.exists():
            raise FileNotFoundError(
                f"Conversation {conversation_id!r} not found for project {project_id!r}"
            )

        conversation = self._load_conversation(path)
        if conversation is None:
            raise FileNotFoundError(f"Conversation {conversation_id!r} could not be loaded")

        now = datetime.utcnow().isoformat()
        message: dict[str, Any] = {
            "id": str(uuid.uuid4()),
            "role": role,
            "content": content,
            "timestamp": now,
            "metadata": metadata or {},
        }

        conversation["messages"].append(message)
        conversation["updated_at"] = now

        self._save_conversation(project_id, conversation)
        logger.debug(
            "Added %s message to conversation %s",
            role,
            conversation_id,
        )
        return conversation

    def update_status(self, project_id: str, conversation_id: str, status: str) -> dict[str, Any]:
        """Update the status of a conversation.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            conversation_id: UUID string identifying the target conversation.
            status: New status value — one of ``"open"``, ``"resolved"``,
                or ``"dismissed"``.

        Returns:
            The updated conversation dict.

        Raises:
            FileNotFoundError: If the conversation does not exist.
            ValueError: If ``status`` is not a recognised value.

        Example:
            >>> updated = service.update_status(
            ...     project_id="tejl-agency",
            ...     conversation_id=conv["id"],
            ...     status="resolved",
            ... )
            >>> updated["status"]
            'resolved'
        """
        valid_statuses = {"open", "resolved", "dismissed"}
        if status not in valid_statuses:
            raise ValueError(f"Invalid status {status!r}. Must be one of {sorted(valid_statuses)}")

        path = self._get_conv_path(project_id, conversation_id)
        if not path.exists():
            raise FileNotFoundError(
                f"Conversation {conversation_id!r} not found for project {project_id!r}"
            )

        conversation = self._load_conversation(path)
        if conversation is None:
            raise FileNotFoundError(f"Conversation {conversation_id!r} could not be loaded")

        conversation["status"] = status
        conversation["updated_at"] = datetime.utcnow().isoformat()

        self._save_conversation(project_id, conversation)
        logger.info(
            "Updated conversation %s status to %s",
            conversation_id,
            status,
        )
        return conversation

    def delete_conversation(self, project_id: str, conversation_id: str) -> bool:
        """Delete a conversation JSON file from disk.

        Args:
            project_id: Project directory name (e.g. ``"tejl-agency"``).
            conversation_id: UUID string identifying the target conversation.

        Returns:
            ``True`` if the file was deleted, ``False`` if it did not exist.

        Example:
            >>> deleted = service.delete_conversation("tejl-agency", conv["id"])
            >>> deleted
            True
            >>> service.get_conversation("tejl-agency", conv["id"]) is None
            True
        """
        path = self._get_conv_path(project_id, conversation_id)
        if not path.exists():
            logger.warning("Attempted to delete non-existent conversation %s", conversation_id)
            return False

        path.unlink()
        logger.info("Deleted conversation %s for project %s", conversation_id, project_id)
        return True

    # -------------------------------------------------------------------------
    # Private helpers
    # -------------------------------------------------------------------------

    def _get_conv_path(self, project_id: str, conversation_id: str) -> Path:
        """Return the filesystem path for a conversation JSON file.

        Args:
            project_id: Project directory name.
            conversation_id: UUID string for the conversation.

        Returns:
            Path object pointing to ``<conversations_dir>/<project_id>/<conversation_id>.json``.
        """
        return self.conversations_dir / project_id / f"{conversation_id}.json"

    def _save_conversation(self, project_id: str, conversation: dict[str, Any]) -> None:
        """Persist a conversation dict to its JSON file.

        Creates parent directories as needed.

        Args:
            project_id: Project directory name.
            conversation: Conversation dict to serialise and write.

        Raises:
            OSError: If the file cannot be written.
        """
        path = self._get_conv_path(project_id, conversation["id"])
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(conversation, fh, indent=2, ensure_ascii=False)
        except OSError as exc:
            logger.error("Failed to save conversation %s: %s", conversation["id"], exc)
            raise

    def _load_conversation(self, path: Path) -> dict[str, Any] | None:
        """Load and return a conversation dict from a JSON file.

        Args:
            path: Absolute path to the conversation JSON file.

        Returns:
            Conversation dict, or ``None`` if the file cannot be read or
            contains invalid JSON.
        """
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            if not isinstance(data, dict):
                logger.warning("Conversation file %s has unexpected format, skipping", path)
                return None
            return data
        except FileNotFoundError:
            return None
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Error loading conversation from %s: %s", path, exc)
            return None
