#!/usr/bin/env python3
"""Pydantic models for AI task API endpoints.

This module defines request and response models for the Dashboard AI Tasks UI
integration. These models provide type safety and validation for all AI-driven
task operations including issue fixing, structured data analysis, SEO opportunity
discovery, and conversation inbox management.

Models:
    AIFixIssueRequest: Request to generate an AI fix for a single precompiler issue
    AIFixIssueResponse: Response containing AI-generated YAML fix and guidance
    AIFixAllRequest: Request to batch-fix all issues in a project
    AIFixAllResponse: Response with per-issue fix results and summary counts
    AIStructuredDataRequest: Request to analyze pages for structured data issues
    AIStructuredDataResponse: Response with structured data issue list and fixes
    AIOpportunitiesRequest: Request to discover SEO opportunities in a project
    AIOpportunitiesResponse: Response with prioritised opportunity list and fixes
    ConversationListRequest: Request to list conversations from the inbox
    ConversationMessage: Single message within a conversation thread
    Conversation: Full conversation record including message history
    ConversationListResponse: Response containing filtered conversation list
    UpdateConversationStatusRequest: Request to change a conversation's status

Example:
    >>> from editor.backend.models.ai_tasks import AIFixIssueRequest
    >>> request = AIFixIssueRequest(
    ...     project_id="tejl-agency",
    ...     rule_id="REF002",
    ...     affected_file="pages/blog-colllection/my-post.yaml",
    ...     message="Missing author reference 'john-doe'",
    ... )
"""

from typing import Any, Literal

from pydantic import BaseModel, Field

# =============================================================================
# AI FIX ISSUE ENDPOINT
# =============================================================================


class AIFixIssueRequest(BaseModel):
    """Request to generate an AI fix for a single precompiler issue.

    Attributes:
        project_id: Project directory name (e.g., 'tejl-agency')
        rule_id: Unique rule identifier for the issue (e.g., 'REF002')
        affected_file: Config file path where the issue was detected
        message: Human-readable issue description from the precompiler
        field_path: Optional JSON path to the specific problematic field
        issue_context: Optional additional context provided by the user

    Example:
        >>> request = AIFixIssueRequest(
        ...     project_id="tejl-agency",
        ...     rule_id="REF002",
        ...     affected_file="pages/blog-colllection/my-post.yaml",
        ...     message="Missing author reference 'john-doe'",
        ...     field_path="author",
        ...     issue_context="Guest author, should be created with minimal info",
        ... )
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")
    rule_id: str = Field(description="Unique rule identifier for the issue (e.g., 'REF002')")
    affected_file: str = Field(description="Config file path where the issue was detected")
    message: str = Field(description="Human-readable issue description from the precompiler")
    field_path: str | None = Field(
        default=None, description="Optional JSON path to the specific problematic field"
    )
    issue_context: str | None = Field(
        default=None, description="Optional additional context provided by the user"
    )


class AIFixIssueResponse(BaseModel):
    """Response containing AI-generated YAML fix and guidance for a single issue.

    Attributes:
        success: Whether the AI analysis completed successfully
        conversation_id: ID of the newly created conversation in the inbox
        guidance: AI explanation of the issue and the proposed fix
        yaml_fix: YAML code snippet that can be applied to resolve the issue
        affected_file: File path to which the yaml_fix should be applied
        error: Error message if the AI analysis failed

    Example:
        >>> response = AIFixIssueResponse(
        ...     success=True,
        ...     conversation_id="conv-abc123",
        ...     guidance="The referenced author 'john-doe' does not exist. "
        ...               "Creating a minimal author page will resolve this.",
        ...     yaml_fix="page_id: john-doe\\ntitle:\\n  en: John Doe",
        ...     affected_file="pages/authors-colllection/john-doe.yaml",
        ... )
    """

    success: bool = Field(description="Whether the AI analysis completed successfully")
    conversation_id: str | None = Field(
        default=None, description="ID of the newly created conversation in the inbox"
    )
    guidance: str | None = Field(
        default=None, description="AI explanation of the issue and the proposed fix"
    )
    yaml_fix: str | None = Field(
        default=None, description="YAML code snippet that can be applied to resolve the issue"
    )
    affected_file: str | None = Field(
        default=None, description="File path to which the yaml_fix should be applied"
    )
    error: str | None = Field(default=None, description="Error message if the AI analysis failed")


# =============================================================================
# AI FIX ALL ENDPOINT
# =============================================================================


class AIFixAllRequest(BaseModel):
    """Request to batch-generate AI fixes for all issues in a project.

    Attributes:
        project_id: Project directory name
        severity_filter: Severity levels to include (e.g., ['ERROR', 'WARNING'])
        max_issues: Maximum number of issues to process in one batch (1–50)

    Example:
        >>> request = AIFixAllRequest(
        ...     project_id="tejl-agency",
        ...     severity_filter=["ERROR", "WARNING"],
        ...     max_issues=20,
        ... )
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")
    severity_filter: list[Literal["ERROR", "WARNING", "SUGGESTION"]] = Field(
        description="Severity levels to include in the batch fix"
    )
    max_issues: int = Field(
        default=10,
        ge=1,
        le=50,
        description="Maximum number of issues to process in one batch (1–50)",
    )


class AIFixAllResponse(BaseModel):
    """Response with per-issue fix results and overall summary counts.

    Each entry in ``fixes`` has the shape::

        {
            "rule_id": str,
            "affected_file": str,
            "yaml_fix": str | None,
            "error": str | None,
        }

    Attributes:
        success: Whether the batch operation completed (even partially)
        conversation_id: ID of the batch conversation created in the inbox
        total_issues: Total number of issues found matching the severity filter
        fixed_count: Number of issues for which a YAML fix was generated
        fixes: Per-issue fix details (rule_id, affected_file, yaml_fix, error)
        error: Top-level error message if the entire batch operation failed

    Example:
        >>> response = AIFixAllResponse(
        ...     success=True,
        ...     conversation_id="conv-batch-xyz",
        ...     total_issues=5,
        ...     fixed_count=4,
        ...     fixes=[
        ...         {
        ...             "rule_id": "REF002",
        ...             "affected_file": "pages/blog-colllection/my-post.yaml",
        ...             "yaml_fix": "page_id: john-doe\\ntitle:\\n  en: John Doe",
        ...             "error": None,
        ...         }
        ...     ],
        ... )
    """

    success: bool = Field(
        description="Whether the batch operation completed (even if some fixes failed)"
    )
    conversation_id: str | None = Field(
        default=None, description="ID of the batch conversation created in the inbox"
    )
    total_issues: int = Field(
        description="Total number of issues found matching the severity filter"
    )
    fixed_count: int = Field(
        description="Number of issues for which a YAML fix was successfully generated"
    )
    fixes: list[dict[str, Any]] = Field(
        description=(
            "Per-issue fix details. Each entry: "
            "{rule_id: str, affected_file: str, yaml_fix: str | None, error: str | None}"
        )
    )
    error: str | None = Field(
        default=None, description="Top-level error message if the entire batch operation failed"
    )


# =============================================================================
# AI STRUCTURED DATA ENDPOINT
# =============================================================================


class AIStructuredDataRequest(BaseModel):
    """Request to analyse pages for structured data (JSON-LD / schema.org) issues.

    Attributes:
        project_id: Project directory name
        page_ids: Specific page IDs to analyse; empty list means all pages

    Example:
        >>> request = AIStructuredDataRequest(
        ...     project_id="tejl-agency",
        ...     page_ids=["home", "about_us"],
        ... )
        >>> # Analyse all pages
        >>> request_all = AIStructuredDataRequest(project_id="tejl-agency", page_ids=[])
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")
    page_ids: list[str] = Field(
        description="Specific page IDs to analyse; empty list means all pages"
    )


class AIStructuredDataResponse(BaseModel):
    """Response with structured data issue list and AI-generated fixes.

    Each entry in ``issues_found`` has the shape::

        {
            "page_id": str,
            "issue_type": str,
            "description": str,
            "yaml_fix": str | None,
        }

    Attributes:
        success: Whether the analysis completed successfully
        conversation_id: ID of the conversation created in the inbox
        pages_analyzed: Number of pages that were analysed
        issues_found: Per-page structured data issues with optional YAML fixes
        error: Error message if the analysis failed

    Example:
        >>> response = AIStructuredDataResponse(
        ...     success=True,
        ...     conversation_id="conv-sd-001",
        ...     pages_analyzed=12,
        ...     issues_found=[
        ...         {
        ...             "page_id": "home",
        ...             "issue_type": "missing_organization_schema",
        ...             "description": "No Organization schema found on homepage",
        ...             "yaml_fix": "schema_org:\\n  type: Organization\\n  name: TEJL Agency",
        ...         }
        ...     ],
        ... )
    """

    success: bool = Field(description="Whether the analysis completed successfully")
    conversation_id: str | None = Field(
        default=None, description="ID of the conversation created in the inbox"
    )
    pages_analyzed: int = Field(description="Number of pages that were analysed")
    issues_found: list[dict[str, Any]] = Field(
        description=(
            "Per-page structured data issues. Each entry: "
            "{page_id: str, issue_type: str, description: str, yaml_fix: str | None}"
        )
    )
    error: str | None = Field(default=None, description="Error message if the analysis failed")


# =============================================================================
# AI OPPORTUNITIES ENDPOINT
# =============================================================================


class AIOpportunitiesRequest(BaseModel):
    """Request to discover SEO improvement opportunities across a project.

    Attributes:
        project_id: Project directory name
        focus_areas: Areas to evaluate (schema, meta, content, interlinks)

    Example:
        >>> request = AIOpportunitiesRequest(
        ...     project_id="tejl-agency",
        ...     focus_areas=["schema", "meta", "interlinks"],
        ... )
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")
    focus_areas: list[Literal["schema", "meta", "content", "interlinks"]] = Field(
        description="Areas to evaluate: schema (JSON-LD), meta (tags), content, interlinks"
    )


class AIOpportunitiesResponse(BaseModel):
    """Response with prioritised SEO opportunity list and AI-generated fixes.

    Each entry in ``opportunities`` has the shape::

        {
            "type": str,
            "priority": "high" | "medium" | "low",
            "title": str,
            "description": str,
            "yaml_fix": str | None,
        }

    Attributes:
        success: Whether the discovery analysis completed successfully
        conversation_id: ID of the conversation created in the inbox
        opportunities: Prioritised list of SEO opportunities with optional YAML fixes
        total_found: Total number of opportunities discovered
        error: Error message if the analysis failed

    Example:
        >>> response = AIOpportunitiesResponse(
        ...     success=True,
        ...     conversation_id="conv-opp-007",
        ...     opportunities=[
        ...         {
        ...             "type": "schema",
        ...             "priority": "high",
        ...             "title": "Add FAQ schema to services page",
        ...             "description": "Services page has FAQ-style content but no FAQPage schema.",
        ...             "yaml_fix": "schema_org:\\n  type: FAQPage",
        ...         }
        ...     ],
        ...     total_found=1,
        ... )
    """

    success: bool = Field(description="Whether the discovery analysis completed successfully")
    conversation_id: str | None = Field(
        default=None, description="ID of the conversation created in the inbox"
    )
    opportunities: list[dict[str, Any]] = Field(
        description=(
            "Prioritised SEO opportunities. Each entry: "
            "{type: str, priority: 'high'|'medium'|'low', "
            "title: str, description: str, yaml_fix: str | None}"
        )
    )
    total_found: int = Field(description="Total number of opportunities discovered")
    error: str | None = Field(default=None, description="Error message if the analysis failed")


# =============================================================================
# CONVERSATION INBOX MODELS
# =============================================================================


class ConversationListRequest(BaseModel):
    """Request to list conversations from the AI task inbox.

    Attributes:
        project_id: Project directory name
        task_type: Optional filter by task type (e.g., 'fix_issue', 'fix_all')
        status: Optional filter by conversation status

    Example:
        >>> request = ConversationListRequest(
        ...     project_id="tejl-agency",
        ...     task_type="fix_issue",
        ...     status="open",
        ... )
        >>> # List all conversations for a project
        >>> request_all = ConversationListRequest(project_id="tejl-agency")
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")
    task_type: str | None = Field(
        default=None,
        description=(
            "Optional filter by task type "
            "(e.g., 'fix_issue', 'fix_all', 'structured_data', 'opportunities')"
        ),
    )
    status: Literal["open", "resolved", "dismissed"] | None = Field(
        default=None, description="Optional filter by conversation status"
    )


class ConversationMessage(BaseModel):
    """Single message within a conversation thread.

    Attributes:
        id: Unique message identifier
        role: Message author role (user or assistant)
        content: Full text content of the message
        timestamp: ISO-8601 timestamp of when the message was created
        metadata: Arbitrary key-value metadata attached to the message

    Example:
        >>> message = ConversationMessage(
        ...     id="msg-001",
        ...     role="assistant",
        ...     content="The missing author can be resolved by creating a stub page.",
        ...     timestamp="2026-02-18T10:30:00Z",
        ...     metadata={"tokens_used": 128},
        ... )
    """

    id: str = Field(description="Unique message identifier")
    role: Literal["user", "assistant"] = Field(description="Message author role")
    content: str = Field(description="Full text content of the message")
    timestamp: str = Field(description="ISO-8601 timestamp of when the message was created")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary key-value metadata attached to the message",
    )


class Conversation(BaseModel):
    """Full conversation record including message history.

    Attributes:
        id: Unique conversation identifier
        project_id: Project this conversation belongs to
        task_type: Type of AI task that created this conversation
        title: Human-readable conversation title
        created_at: ISO-8601 timestamp of conversation creation
        updated_at: ISO-8601 timestamp of last update
        status: Current lifecycle status of the conversation
        messages: Ordered list of messages in the conversation thread

    Example:
        >>> conversation = Conversation(
        ...     id="conv-abc123",
        ...     project_id="tejl-agency",
        ...     task_type="fix_issue",
        ...     title="Fix REF002: Missing author 'john-doe'",
        ...     created_at="2026-02-18T10:00:00Z",
        ...     updated_at="2026-02-18T10:30:00Z",
        ...     status="open",
        ...     messages=[],
        ... )
    """

    id: str = Field(description="Unique conversation identifier")
    project_id: str = Field(description="Project this conversation belongs to")
    task_type: str = Field(
        description=(
            "Type of AI task that created this conversation "
            "(e.g., 'fix_issue', 'fix_all', 'structured_data', 'opportunities')"
        )
    )
    title: str = Field(description="Human-readable conversation title")
    created_at: str = Field(description="ISO-8601 timestamp of conversation creation")
    updated_at: str = Field(description="ISO-8601 timestamp of last update")
    status: Literal["open", "resolved", "dismissed"] = Field(
        description="Current lifecycle status of the conversation"
    )
    messages: list[ConversationMessage] = Field(
        description="Ordered list of messages in the conversation thread"
    )


class ConversationListResponse(BaseModel):
    """Response containing a filtered list of conversations from the inbox.

    Attributes:
        success: Whether the listing operation completed successfully
        conversations: List of conversations matching the request filters
        total: Total number of conversations returned
        error: Error message if the listing operation failed

    Example:
        >>> response = ConversationListResponse(
        ...     success=True,
        ...     conversations=[],
        ...     total=0,
        ... )
    """

    success: bool = Field(description="Whether the listing operation completed successfully")
    conversations: list[Conversation] = Field(
        description="List of conversations matching the request filters"
    )
    total: int = Field(description="Total number of conversations returned")
    error: str | None = Field(
        default=None, description="Error message if the listing operation failed"
    )


class UpdateConversationStatusRequest(BaseModel):
    """Request to change the lifecycle status of a conversation.

    Attributes:
        project_id: Project directory name
        conversation_id: Unique identifier of the conversation to update
        status: New status to assign to the conversation

    Example:
        >>> request = UpdateConversationStatusRequest(
        ...     project_id="tejl-agency",
        ...     conversation_id="conv-abc123",
        ...     status="resolved",
        ... )
    """

    project_id: str = Field(description="Project directory name in config/ (e.g., 'tejl-agency')")
    conversation_id: str = Field(description="Unique identifier of the conversation to update")
    status: Literal["open", "resolved", "dismissed"] = Field(
        description="New status to assign to the conversation"
    )
