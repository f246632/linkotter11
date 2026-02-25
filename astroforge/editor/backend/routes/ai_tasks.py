#!/usr/bin/env python3
"""FastAPI routes for AI task integration.

This module defines the REST API endpoints for the Dashboard AI Tasks UI,
exposing AI-driven fix, audit, and opportunity-discovery functionality through
a clean HTTP interface backed by AITaskService and ConversationService.

Endpoints:
    POST /api/ai/fix-issue              - Generate an AI fix for a single precompiler issue
    POST /api/ai/fix-all                - Batch-fix all issues matching a severity filter
    POST /api/ai/fix-structured-data    - Audit pages for structured data / JSON-LD issues
    POST /api/ai/find-opportunities     - Discover SEO improvement opportunities
    GET  /api/ai/conversations          - List conversations from the AI task inbox
    GET  /api/ai/conversations/{project_id}/{conversation_id} - Retrieve a single conversation
    PATCH /api/ai/conversations/{project_id}/{conversation_id}/status - Update conversation status

Architecture:
    FastAPI Route → AITaskService → ClaudeDaemon / PrecompilerService
                                  → ConversationService (persistence)

Example:
    >>> # In main.py:
    >>> from editor.backend.routes.ai_tasks import router as ai_tasks_router
    >>> from editor.backend.routes.ai_tasks import init_ai_task_service_route
    >>> init_ai_task_service_route(PROJECT_ROOT, precompiler_service)
    >>> app.include_router(ai_tasks_router)
"""

import logging
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

# Import models and services (relative imports for package, fallback for direct execution)
if __name__ == "__main__":
    from models.ai_tasks import (
        AIFixAllRequest,
        AIFixAllResponse,
        AIFixIssueRequest,
        AIFixIssueResponse,
        AIOpportunitiesRequest,
        AIOpportunitiesResponse,
        AIStructuredDataRequest,
        AIStructuredDataResponse,
        Conversation,
        ConversationListResponse,
        ConversationMessage,
        UpdateConversationStatusRequest,
    )
    from services.ai_task_service import AITaskService, get_ai_task_service, init_ai_task_service
    from services.conversation_service import ConversationService
else:
    from ..models.ai_tasks import (
        AIFixAllRequest,
        AIFixAllResponse,
        AIFixIssueRequest,
        AIFixIssueResponse,
        AIOpportunitiesRequest,
        AIOpportunitiesResponse,
        AIStructuredDataRequest,
        AIStructuredDataResponse,
        Conversation,
        ConversationListResponse,
        ConversationMessage,
        UpdateConversationStatusRequest,
    )
    from ..services.ai_task_service import AITaskService, get_ai_task_service, init_ai_task_service
    from ..services.conversation_service import ConversationService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/ai", tags=["ai"])

# Initialize service (will be set by main.py)
_service: AITaskService | None = None


def init_ai_task_service_route(project_root: Path, precompiler_service: Any) -> None:
    """Initialize the AI task service with project root and precompiler dependency.

    Must be called from main.py during startup before any route is accessed.

    Args:
        project_root: Path to the project root directory (contains config/)
        precompiler_service: Initialized PrecompilerService instance

    Example:
        >>> # In main.py:
        >>> from editor.backend.routes.ai_tasks import init_ai_task_service_route
        >>> init_ai_task_service_route(PROJECT_ROOT, precompiler_service)
    """
    global _service
    init_ai_task_service(project_root, precompiler_service)
    _service = get_ai_task_service()
    logger.info(f"AI task service initialized with root: {project_root}")


def get_service() -> AITaskService:
    """Get the initialized AI task service.

    Returns:
        AITaskService instance

    Raises:
        HTTPException: 503 if the service has not been initialized yet

    Example:
        >>> service = get_service()
        >>> result = service.fix_issue("tejl-agency", "REF002", "pages/blog.yaml", "Missing ref")
    """
    if _service is None:
        raise HTTPException(
            status_code=503,
            detail="AI task service not initialized. Call init_ai_task_service_route() first.",
        )
    return _service


# =============================================================================
# FIX ISSUE ENDPOINT
# =============================================================================


@router.post("/fix-issue", response_model=AIFixIssueResponse)
async def fix_issue(request: AIFixIssueRequest) -> AIFixIssueResponse:
    """Generate an AI fix for a single precompiler issue.

    Calls the AI task service to analyse the issue and produce a YAML snippet
    that resolves it, along with human-readable guidance. Creates a new
    conversation entry in the dashboard inbox.

    Args:
        request: AIFixIssueRequest with project_id, rule_id, affected_file,
                 message, optional field_path, and optional issue_context

    Returns:
        AIFixIssueResponse with conversation_id, guidance, yaml_fix, and
        affected_file for the generated correction

    Raises:
        HTTPException: 500 if the AI analysis fails

    Example:
        >>> # POST /api/ai/fix-issue
        >>> # Body: {
        >>> #   "project_id": "tejl-agency",
        >>> #   "rule_id": "REF002",
        >>> #   "affected_file": "pages/blog-colllection/my-post.yaml",
        >>> #   "message": "Missing author reference 'john-doe'"
        >>> # }
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "conversation_id": "conv-abc123",
        >>> #   "guidance": "Create a stub author page to resolve this reference.",
        >>> #   "yaml_fix": "page_id: john-doe\\ntitle:\\n  en: John Doe",
        >>> #   "affected_file": "pages/authors-colllection/john-doe.yaml"
        >>> # }
    """
    try:
        logger.info(
            f"AI fix-issue request: project={request.project_id} rule={request.rule_id} "
            f"file={request.affected_file}"
        )
        service = get_service()
        result = service.fix_issue(
            project_id=request.project_id,
            rule_id=request.rule_id,
            affected_file=request.affected_file,
            message=request.message,
            field_path=request.field_path,
            issue_context=request.issue_context,
        )
        return AIFixIssueResponse(**result)

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error in fix-issue for {request.rule_id} / {request.project_id}")
        raise HTTPException(status_code=500, detail=f"AI fix-issue failed: {e}")


# =============================================================================
# FIX ALL ENDPOINT
# =============================================================================


@router.post("/fix-all", response_model=AIFixAllResponse)
async def fix_all(request: AIFixAllRequest) -> AIFixAllResponse:
    """Batch-generate AI fixes for all issues matching a severity filter.

    Runs fix_issue logic across every matching precompiler issue in one
    operation, capped at max_issues. Creates a single batch conversation
    entry in the dashboard inbox.

    Args:
        request: AIFixAllRequest with project_id, severity_filter list, and
                 optional max_issues cap (default 10, max 50)

    Returns:
        AIFixAllResponse with conversation_id, total_issues, fixed_count,
        and per-issue fixes list

    Raises:
        HTTPException: 500 if the batch operation fails

    Example:
        >>> # POST /api/ai/fix-all
        >>> # Body: {
        >>> #   "project_id": "tejl-agency",
        >>> #   "severity_filter": ["ERROR", "WARNING"],
        >>> #   "max_issues": 20
        >>> # }
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "conversation_id": "conv-batch-xyz",
        >>> #   "total_issues": 5,
        >>> #   "fixed_count": 4,
        >>> #   "fixes": [...]
        >>> # }
    """
    try:
        logger.info(
            f"AI fix-all request: project={request.project_id} "
            f"severity={request.severity_filter} max={request.max_issues}"
        )
        service = get_service()
        result = service.fix_all(
            project_id=request.project_id,
            severity_filter=list(request.severity_filter),
            max_issues=request.max_issues,
        )
        return AIFixAllResponse(**result)

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error in fix-all for project {request.project_id}")
        raise HTTPException(status_code=500, detail=f"AI fix-all failed: {e}")


# =============================================================================
# FIX STRUCTURED DATA ENDPOINT
# =============================================================================


@router.post("/fix-structured-data", response_model=AIStructuredDataResponse)
async def fix_structured_data(request: AIStructuredDataRequest) -> AIStructuredDataResponse:
    """Audit pages for structured data (JSON-LD / schema.org) issues.

    Analyses the specified pages (or all pages if page_ids is empty) for
    missing or malformed schema.org markup and produces YAML fixes where
    possible. Creates a conversation entry in the dashboard inbox.

    Args:
        request: AIStructuredDataRequest with project_id and page_ids list
                 (empty list means all pages)

    Returns:
        AIStructuredDataResponse with conversation_id, pages_analyzed count,
        and per-page issues_found list with optional yaml_fix entries

    Raises:
        HTTPException: 500 if the analysis fails

    Example:
        >>> # POST /api/ai/fix-structured-data
        >>> # Body: {"project_id": "tejl-agency", "page_ids": ["home", "about_us"]}
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "conversation_id": "conv-sd-001",
        >>> #   "pages_analyzed": 2,
        >>> #   "issues_found": [...]
        >>> # }
    """
    try:
        logger.info(
            f"AI fix-structured-data request: project={request.project_id} "
            f"pages={request.page_ids}"
        )
        service = get_service()
        result = service.fix_structured_data(
            project_id=request.project_id,
            page_ids=request.page_ids,
        )
        return AIStructuredDataResponse(**result)

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error in fix-structured-data for project {request.project_id}")
        raise HTTPException(status_code=500, detail=f"AI fix-structured-data failed: {e}")


# =============================================================================
# FIND OPPORTUNITIES ENDPOINT
# =============================================================================


@router.post("/find-opportunities", response_model=AIOpportunitiesResponse)
async def find_opportunities(request: AIOpportunitiesRequest) -> AIOpportunitiesResponse:
    """Discover SEO improvement opportunities across a project.

    Evaluates the project across the requested focus areas (schema, meta,
    content, interlinks) and returns a prioritised list of actionable
    opportunities with optional YAML fixes. Creates a conversation entry
    in the dashboard inbox.

    Args:
        request: AIOpportunitiesRequest with project_id and focus_areas list

    Returns:
        AIOpportunitiesResponse with conversation_id, opportunities list,
        and total_found count

    Raises:
        HTTPException: 500 if the discovery analysis fails

    Example:
        >>> # POST /api/ai/find-opportunities
        >>> # Body: {
        >>> #   "project_id": "tejl-agency",
        >>> #   "focus_areas": ["schema", "meta", "interlinks"]
        >>> # }
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "conversation_id": "conv-opp-007",
        >>> #   "opportunities": [...],
        >>> #   "total_found": 3
        >>> # }
    """
    try:
        logger.info(
            f"AI find-opportunities request: project={request.project_id} "
            f"focus={request.focus_areas}"
        )
        service = get_service()
        result = service.find_opportunities(
            project_id=request.project_id,
            focus_areas=list(request.focus_areas),
        )
        return AIOpportunitiesResponse(**result)

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error in find-opportunities for project {request.project_id}")
        raise HTTPException(status_code=500, detail=f"AI find-opportunities failed: {e}")


# =============================================================================
# CONVERSATION INBOX ENDPOINTS
# =============================================================================


@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations(
    project_id: str,
    task_type: str | None = None,
    status: str | None = None,
) -> ConversationListResponse:
    """List conversations from the AI task inbox.

    Returns all conversations for the given project, optionally filtered by
    task type and/or status. Each conversation includes its full message history.

    Args:
        project_id: Project directory name (e.g., 'tejl-agency')
        task_type: Optional filter by task type (e.g., 'fix_issue', 'fix_all',
                   'structured_data', 'opportunities')
        status: Optional filter by conversation status ('open', 'resolved',
                'dismissed')

    Returns:
        ConversationListResponse with the matching conversations list and
        total count

    Raises:
        HTTPException: 500 if the listing operation fails

    Example:
        >>> # GET /api/ai/conversations?project_id=tejl-agency&status=open
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "conversations": [...],
        >>> #   "total": 3
        >>> # }
    """
    try:
        logger.info(
            f"List conversations: project={project_id} task_type={task_type} status={status}"
        )
        service = get_service()
        conv_service = ConversationService(service.project_root)
        convs = conv_service.get_conversations(project_id, task_type, status)
        return ConversationListResponse(
            success=True,
            conversations=[
                Conversation(
                    **{
                        **c,
                        "messages": [ConversationMessage(**m) for m in c.get("messages", [])],
                    }
                )
                for c in convs
            ],
            total=len(convs),
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error listing conversations for project {project_id}")
        raise HTTPException(status_code=500, detail=f"Failed to list conversations: {e}")


@router.get(
    "/conversations/{project_id}/{conversation_id}",
    response_model=Conversation,
)
async def get_conversation(project_id: str, conversation_id: str) -> Conversation:
    """Retrieve a single conversation by project and conversation ID.

    Returns the full conversation record including all message history.

    Args:
        project_id: Project directory name (e.g., 'tejl-agency')
        conversation_id: Unique conversation identifier (UUID string)

    Returns:
        Conversation model with id, project_id, task_type, title, timestamps,
        status, and messages list

    Raises:
        HTTPException: 404 if the conversation does not exist
        HTTPException: 500 if retrieval fails for another reason

    Example:
        >>> # GET /api/ai/conversations/tejl-agency/conv-abc123
        >>> # Response: {
        >>> #   "id": "conv-abc123",
        >>> #   "project_id": "tejl-agency",
        >>> #   "task_type": "fix_issue",
        >>> #   "title": "Fix REF002: Missing author 'john-doe'",
        >>> #   "status": "open",
        >>> #   "messages": [...]
        >>> # }
    """
    try:
        logger.info(f"Get conversation: project={project_id} conversation_id={conversation_id}")
        service = get_service()
        conv_service = ConversationService(service.project_root)
        conv = conv_service.get_conversation(project_id, conversation_id)

        if conv is None:
            raise HTTPException(
                status_code=404,
                detail=f"Conversation '{conversation_id}' not found in project '{project_id}'",
            )

        return Conversation(
            **{
                **conv,
                "messages": [ConversationMessage(**m) for m in conv.get("messages", [])],
            }
        )

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(
            f"Error retrieving conversation {conversation_id} for project {project_id}"
        )
        raise HTTPException(status_code=500, detail=f"Failed to retrieve conversation: {e}")


@router.patch("/conversations/{project_id}/{conversation_id}/status")
async def update_conversation_status(
    project_id: str,
    conversation_id: str,
    request: UpdateConversationStatusRequest,
) -> dict[str, Any]:
    """Update the lifecycle status of a conversation.

    Changes the status of the specified conversation to one of the valid
    lifecycle states: 'open', 'resolved', or 'dismissed'.

    Args:
        project_id: Project directory name (e.g., 'tejl-agency')
        conversation_id: Unique conversation identifier (UUID string)
        request: UpdateConversationStatusRequest containing the new status

    Returns:
        Dict with ``success`` (bool) and ``conversation`` (updated conversation dict)

    Raises:
        HTTPException: 404 if the conversation does not exist
        HTTPException: 500 if the update operation fails

    Example:
        >>> # PATCH /api/ai/conversations/tejl-agency/conv-abc123/status
        >>> # Body: {"project_id": "tejl-agency", "conversation_id": "conv-abc123",
        >>> #        "status": "resolved"}
        >>> # Response: {"success": true, "conversation": {...}}
    """
    try:
        logger.info(
            f"Update conversation status: project={project_id} "
            f"conversation_id={conversation_id} status={request.status}"
        )
        service = get_service()
        conv_service = ConversationService(service.project_root)
        updated_conv = conv_service.update_status(project_id, conversation_id, request.status)

        if updated_conv is None:
            raise HTTPException(
                status_code=404,
                detail=f"Conversation '{conversation_id}' not found in project '{project_id}'",
            )

        return {"success": True, "conversation": updated_conv}

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(
            f"Error updating status for conversation {conversation_id} " f"in project {project_id}"
        )
        raise HTTPException(status_code=500, detail=f"Failed to update conversation status: {e}")
