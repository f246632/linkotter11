"""Base models for correction system.

This module defines the core data structures for automated corrections:
- Correction: Proposed fix with diff preview
- CorrectionAction: Type of file operation (create/modify/delete)
- CorrectionSafety: Safety classification for auto-apply eligibility

The correction system works in conjunction with the Detection Rules Engine
to provide actionable fixes for detected issues. Each Correction object
contains all information needed to preview and apply a fix.

Example:
    >>> from src_py.precompiler.rules.base import Issue
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="References",
    ...     rule_id="REF002",
    ...     message="Missing author reference",
    ...     affected_file="pages/blog-colllection/my-post.yaml",
    ...     field_path="author"
    ... )
    >>> correction = Correction(
    ...     issue=issue,
    ...     action="create_file",
    ...     target_file="pages/authors-colllection/john-doe.yaml",
    ...     new_content="page_id: john-doe\\ntitle:\\n  en: John Doe\\n",
    ...     old_content=None,
    ...     diff="+page_id: john-doe\\n+title:\\n+  en: John Doe",
    ...     preview="Create missing author page 'john-doe'",
    ...     safety="safe",
    ...     rationale="Referenced author does not exist"
    ... )
    >>> correction.action
    'create_file'
    >>> correction.safety
    'safe'
"""

from typing import Literal

from pydantic import BaseModel, Field

from src_py.precompiler.rules.base import Issue


class Correction(BaseModel):
    """Proposed correction for a detected issue.

    Represents a single fix that can be applied to resolve an Issue found
    by the Detection Rules Engine. Includes complete information for
    previewing changes (via unified diff) and applying them safely.

    Attributes:
        issue: The detected issue this correction addresses
        action: Type of file operation (create_file/modify_file/delete_file)
        target_file: Path to file being created/modified/deleted (relative to config_dir)
        new_content: Full new file content (required for create_file/modify_file)
        old_content: Original file content (required for modify_file/delete_file, None for create_file)
        diff: Unified diff format showing changes (for UI preview)
        preview: Human-readable one-line description of the fix
        safety: Safety classification for auto-apply eligibility
        rationale: Detailed explanation of why this correction is recommended
        auto_generated: Whether this correction was automatically generated (default: True)
        requires_validation: Whether config should be re-validated after applying (default: True)

    Safety Levels:
        - "safe": Can be auto-applied without user review (e.g., add missing field with default value)
        - "review": Must show diff and require user approval (e.g., modify existing content)
        - "dangerous": Requires explicit confirmation (e.g., delete file, destructive changes)

    Example:
        >>> # Create a new author page
        >>> correction = Correction(
        ...     issue=missing_author_issue,
        ...     action="create_file",
        ...     target_file="pages/authors-colllection/john-doe.yaml",
        ...     new_content=yaml_content,
        ...     old_content=None,
        ...     diff="+page_id: john-doe\\n+title:\\n+  en: John Doe",
        ...     preview="Create missing author page 'john-doe'",
        ...     safety="safe",
        ...     rationale="Referenced author 'john-doe' does not exist in authors-colllection/"
        ... )

        >>> # Modify existing page
        >>> correction = Correction(
        ...     issue=missing_field_issue,
        ...     action="modify_file",
        ...     target_file="pages/home.yaml",
        ...     new_content=updated_yaml,
        ...     old_content=original_yaml,
        ...     diff="@@ -1,2 +1,3 @@\\n page_id: home\\n+meta_description:\\n+  en: Homepage",
        ...     preview="Add missing meta_description field to home page",
        ...     safety="review",
        ...     rationale="SEO metadata is missing, adding default value"
        ... )

        >>> # Delete orphaned file
        >>> correction = Correction(
        ...     issue=orphaned_file_issue,
        ...     action="delete_file",
        ...     target_file="pages/obsolete.yaml",
        ...     new_content=None,
        ...     old_content=file_content,
        ...     diff="-page_id: obsolete\\n-title:\\n-  en: Obsolete Page",
        ...     preview="Delete unreferenced page 'obsolete.yaml'",
        ...     safety="dangerous",
        ...     rationale="Page is not referenced anywhere and appears to be obsolete"
        ... )
    """

    issue: Issue = Field(description="The detected issue this correction addresses")

    action: Literal["create_file", "modify_file", "delete_file"] = Field(
        description="Type of file operation to perform"
    )

    target_file: str = Field(
        description="Path to file being created/modified/deleted (relative to config_dir)"
    )

    new_content: str | None = Field(
        default=None,
        description="Full new file content (required for create_file/modify_file, None for delete_file)",
    )

    old_content: str | None = Field(
        default=None,
        description="Original file content (None for create_file, required for modify_file/delete_file)",
    )

    diff: str = Field(description="Unified diff format showing changes (for UI preview)")

    preview: str = Field(description="Human-readable one-line description of the fix")

    safety: Literal["safe", "review", "dangerous"] = Field(
        description="Safety classification: safe (auto-apply OK), review (show diff), dangerous (explicit confirm)"
    )

    rationale: str = Field(description="Detailed explanation of why this correction is recommended")

    # Metadata fields
    auto_generated: bool = Field(
        default=True,
        description="Whether this correction was automatically generated (vs. manually crafted)",
    )

    requires_validation: bool = Field(
        default=True,
        description="Whether config should be re-validated after applying this correction",
    )

    class Config:
        """Pydantic config."""

        # Allow arbitrary types in Issue (which has Callable)
        arbitrary_types_allowed = True
