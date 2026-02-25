#!/usr/bin/env python3
"""Pydantic models for precompiler API endpoints.

This module defines request and response models for the Dashboard Feedback UI
precompiler integration. These models provide type safety and validation for
all precompiler-related API operations.

Models:
    AnalyzeRequest: Request to analyze a project for issues
    AnalyzeResponse: Response containing detected issues and corrections
    AcceptFixRequest: Request to apply a proposed correction
    AcceptFixResponse: Response after applying a correction
    IgnoreRequest: Request to permanently ignore an issue
    IgnoreResponse: Response after adding issue to ignore list
    ForwardToAIRequest: Request to forward issue to Claude for manual resolution
    ForwardToAIResponse: Response with Claude's guidance

Example:
    >>> from editor.backend.models.precompiler import AnalyzeRequest
    >>> request = AnalyzeRequest(project_id="tejl-agency")
    >>> # Use in FastAPI endpoint
"""

from typing import Literal

from pydantic import BaseModel, Field

# =============================================================================
# ANALYZE ENDPOINT
# =============================================================================


class AnalyzeRequest(BaseModel):
    """Request to analyze a project configuration for issues.

    Attributes:
        project_id: Project directory name (e.g., 'tejl-agency')

    Example:
        >>> request = AnalyzeRequest(project_id="tejl-agency")
        >>> request.project_id
        'tejl-agency'
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")


class IssueWithCorrection(BaseModel):
    """Detected issue with optional proposed correction.

    Combines data from Detection Rules Engine (Issue) and Correction Engine
    (Correction) into a single response object for the dashboard UI.

    Attributes:
        severity: Issue severity level (ERROR/WARNING/SUGGESTION)
        category: Rule category (References, Interlinks, Translations, SEO, etc.)
        rule_id: Unique rule identifier (e.g., 'REF001')
        message: Human-readable issue description
        affected_file: Path to config file with the issue
        field_path: Optional JSON path to problematic field
        has_correction: Whether an automatic correction is available
        correction_preview: Human-readable one-line description of the fix
        correction_diff: Unified diff showing proposed changes
        correction_safety: Safety level (safe/review/dangerous)
        correction_action: Type of operation (create_file/modify_file/delete_file)
        correction_target_file: File that would be created/modified/deleted

    Example:
        >>> issue = IssueWithCorrection(
        ...     severity="ERROR",
        ...     category="References",
        ...     rule_id="REF002",
        ...     message="Missing author reference 'john-doe'",
        ...     affected_file="pages/blog-colllection/my-post.yaml",
        ...     field_path="author",
        ...     has_correction=True,
        ...     correction_preview="Create missing author page 'john-doe'",
        ...     correction_diff="+page_id: john-doe\\n+title:\\n+  en: John Doe",
        ...     correction_safety="safe",
        ...     correction_action="create_file",
        ...     correction_target_file="pages/authors-colllection/john-doe.yaml"
        ... )
    """

    # Issue fields
    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = Field(description="Issue severity level")
    category: str = Field(
        description="Rule category (References, Interlinks, Translations, SEO, etc.)"
    )
    rule_id: str = Field(description="Unique rule identifier (e.g., 'REF001')")
    message: str = Field(description="Human-readable issue description")
    affected_file: str = Field(description="Path to config file with the issue")
    field_path: str | None = Field(default=None, description="JSON path to problematic field")

    # Correction fields (optional)
    has_correction: bool = Field(description="Whether an automatic correction is available")
    correction_preview: str | None = Field(
        default=None, description="One-line description of the proposed fix"
    )
    correction_diff: str | None = Field(
        default=None, description="Unified diff showing proposed changes"
    )
    correction_safety: Literal["safe", "review", "dangerous"] | None = Field(
        default=None,
        description=(
            "Safety level: safe (auto-apply OK), review (show diff), "
            "dangerous (explicit confirm)"
        ),
    )
    correction_action: Literal["create_file", "modify_file", "delete_file"] | None = Field(
        default=None, description="Type of file operation"
    )
    correction_target_file: str | None = Field(
        default=None, description="File that would be created/modified/deleted"
    )


class AnalyzeResponse(BaseModel):
    """Response containing detected issues and corrections.

    Attributes:
        success: Whether analysis completed successfully
        project_id: Project that was analyzed
        total_issues: Total number of issues found
        issues: List of issues with corrections (if available)
        summary: Summary statistics by severity and category
        error: Error message if analysis failed

    Example:
        >>> response = AnalyzeResponse(
        ...     success=True,
        ...     project_id="tejl-agency",
        ...     total_issues=5,
        ...     issues=[...],
        ...     summary={
        ...         "by_severity": {"ERROR": 2, "WARNING": 3},
        ...         "by_category": {"References": 2, "SEO": 3}
        ...     }
        ... )
    """

    success: bool = Field(description="Whether analysis completed successfully")
    project_id: str = Field(description="Project that was analyzed")
    total_issues: int = Field(description="Total number of issues found")
    issues: list[IssueWithCorrection] = Field(
        description="List of issues with corrections (if available)"
    )
    summary: dict[str, dict[str, int] | int] = Field(
        description=(
            "Summary statistics: {total: N, by_severity: {ERROR: N, ...}, "
            "by_category: {References: N, ...}}"
        )
    )
    error: str | None = Field(default=None, description="Error message if failed")


# =============================================================================
# ACCEPT FIX ENDPOINT
# =============================================================================


class AcceptFixRequest(BaseModel):
    """Request to apply a proposed correction.

    Attributes:
        project_id: Project directory name
        rule_id: Rule ID of the issue being fixed
        affected_file: File where issue was detected
        correction_target_file: File to create/modify/delete
        correction_action: Type of operation
        correction_content: New file content (for create/modify)

    Example:
        >>> request = AcceptFixRequest(
        ...     project_id="tejl-agency",
        ...     rule_id="REF002",
        ...     affected_file="pages/blog-colllection/my-post.yaml",
        ...     correction_target_file="pages/authors-colllection/john-doe.yaml",
        ...     correction_action="create_file",
        ...     correction_content="page_id: john-doe\\ntitle:\\n  en: John Doe"
        ... )
    """

    project_id: str = Field(description="Project directory name")
    rule_id: str = Field(description="Rule ID of the issue being fixed")
    affected_file: str = Field(description="File where issue was detected")
    correction_target_file: str = Field(
        description="File to create/modify/delete (relative to config/<project>/)"
    )
    correction_action: Literal["create_file", "modify_file", "delete_file"] = Field(
        description="Type of file operation"
    )
    correction_content: str | None = Field(
        default=None,
        description="New file content (required for create_file/modify_file, None for delete_file)",
    )


class AcceptFixResponse(BaseModel):
    """Response after applying a correction.

    Attributes:
        success: Whether correction was applied successfully
        message: Human-readable status message
        applied_file: Path to file that was created/modified/deleted
        backup_path: Path to backup file (if file was modified/deleted)
        error: Error message if operation failed

    Example:
        >>> response = AcceptFixResponse(
        ...     success=True,
        ...     message="Successfully created pages/authors-colllection/john-doe.yaml",
        ...     applied_file="pages/authors-colllection/john-doe.yaml"
        ... )
    """

    success: bool = Field(description="Whether correction was applied successfully")
    message: str = Field(description="Human-readable status message")
    applied_file: str | None = Field(
        default=None, description="Path to file that was created/modified/deleted"
    )
    backup_path: str | None = Field(
        default=None, description="Path to backup file (if file was modified/deleted)"
    )
    error: str | None = Field(default=None, description="Error message if failed")


# =============================================================================
# IGNORE ENDPOINT
# =============================================================================


class IgnoreRequest(BaseModel):
    """Request to permanently ignore an issue.

    Attributes:
        project_id: Project directory name
        rule_id: Rule ID of the issue to ignore
        affected_file: File where issue was detected
        field_path: Optional JSON path to the specific field
        reason: Human-readable reason for ignoring (for documentation)

    Example:
        >>> request = IgnoreRequest(
        ...     project_id="tejl-agency",
        ...     rule_id="SEO003",
        ...     affected_file="pages/home.yaml",
        ...     field_path="meta_description",
        ...     reason="Homepage intentionally has no meta description"
        ... )
    """

    project_id: str = Field(description="Project directory name")
    rule_id: str = Field(description="Rule ID of the issue to ignore")
    affected_file: str = Field(description="File where issue was detected")
    field_path: str | None = Field(
        default=None, description="Optional JSON path to the specific field"
    )
    reason: str = Field(description="Human-readable reason for ignoring (for documentation)")


class IgnoreResponse(BaseModel):
    """Response after adding issue to ignore list.

    Attributes:
        success: Whether ignore rule was added successfully
        message: Human-readable status message
        ignored_issues_file: Path to .astroforge/ignored-issues.json
        error: Error message if operation failed

    Example:
        >>> response = IgnoreResponse(
        ...     success=True,
        ...     message="Issue REF002 ignored for pages/home.yaml",
        ...     ignored_issues_file=".astroforge/ignored-issues.json"
        ... )
    """

    success: bool = Field(description="Whether ignore rule was added successfully")
    message: str = Field(description="Human-readable status message")
    ignored_issues_file: str | None = Field(
        default=None, description="Path to .astroforge/ignored-issues.json"
    )
    error: str | None = Field(default=None, description="Error message if failed")


# =============================================================================
# FORWARD TO AI ENDPOINT
# =============================================================================


class ForwardToAIRequest(BaseModel):
    """Request to forward issue to Claude for manual resolution.

    Attributes:
        project_id: Project directory name
        rule_id: Rule ID of the issue
        affected_file: File where issue was detected
        message: Issue description
        field_path: Optional JSON path to problematic field
        user_context: Optional additional context from user

    Example:
        >>> request = ForwardToAIRequest(
        ...     project_id="tejl-agency",
        ...     rule_id="REF002",
        ...     affected_file="pages/blog-colllection/my-post.yaml",
        ...     message="Missing author reference 'john-doe'",
        ...     field_path="author",
        ...     user_context="This is a guest author, not in our author database"
        ... )
    """

    project_id: str = Field(description="Project directory name")
    rule_id: str = Field(description="Rule ID of the issue")
    affected_file: str = Field(description="File where issue was detected")
    message: str = Field(description="Issue description")
    field_path: str | None = Field(
        default=None, description="Optional JSON path to problematic field"
    )
    user_context: str | None = Field(
        default=None, description="Optional additional context from user"
    )


class ForwardToAIResponse(BaseModel):
    """Response with Claude's guidance for manual resolution.

    Attributes:
        success: Whether AI analysis completed successfully
        guidance: Claude's recommendations and analysis
        suggested_actions: List of specific actions Claude recommends
        error: Error message if AI analysis failed

    Example:
        >>> response = ForwardToAIResponse(
        ...     success=True,
        ...     guidance="The issue is caused by...",
        ...     suggested_actions=[
        ...         "Create author page with minimal info",
        ...         "Remove author reference and use 'Staff Writer'",
        ...         "Add to external authors list"
        ...     ]
        ... )
    """

    success: bool = Field(description="Whether AI analysis completed successfully")
    guidance: str | None = Field(default=None, description="Claude's recommendations and analysis")
    suggested_actions: list[str] = Field(
        default_factory=list, description="List of specific actions Claude recommends"
    )
    error: str | None = Field(default=None, description="Error message if failed")
