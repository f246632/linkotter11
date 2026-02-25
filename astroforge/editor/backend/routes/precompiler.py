#!/usr/bin/env python3
"""FastAPI routes for precompiler integration.

This module defines the REST API endpoints for the Dashboard Feedback UI,
exposing precompiler functionality through a clean HTTP interface.

Endpoints:
    POST /api/precompiler/analyze - Analyze project for issues
    POST /api/precompiler/accept-fix - Apply a proposed correction
    POST /api/precompiler/ignore - Add issue to ignore list
    POST /api/precompiler/forward-ai - Forward issue to Claude for guidance

Architecture:
    FastAPI Route → PrecompilerService → DetectionEngine/CorrectionEngine

Example:
    >>> # In main.py:
    >>> from editor.backend.routes.precompiler import router as precompiler_router
    >>> app.include_router(precompiler_router)
"""

import logging
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

# Import models (relative imports for package, fallback for direct execution)
if __name__ == "__main__":
    from models.precompiler import (
        AcceptFixRequest,
        AcceptFixResponse,
        AnalyzeRequest,
        AnalyzeResponse,
        ForwardToAIRequest,
        ForwardToAIResponse,
        IgnoreRequest,
        IgnoreResponse,
        IssueWithCorrection,
    )
    from services.precompiler_service import PrecompilerService
else:
    from ..models.precompiler import (
        AcceptFixRequest,
        AcceptFixResponse,
        AnalyzeRequest,
        AnalyzeResponse,
        ForwardToAIRequest,
        ForwardToAIResponse,
        IgnoreRequest,
        IgnoreResponse,
        IssueWithCorrection,
    )
    from ..services.precompiler_service import PrecompilerService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/precompiler", tags=["precompiler"])

# Initialize service (will be set by main.py)
_service: PrecompilerService | None = None


def init_precompiler_service(project_root: Path) -> None:
    """Initialize the precompiler service with project root.

    Must be called from main.py during startup.

    Args:
        project_root: Path to project root directory (contains config/)

    Example:
        >>> # In main.py:
        >>> from editor.backend.routes.precompiler import init_precompiler_service
        >>> init_precompiler_service(PROJECT_ROOT)
    """
    global _service
    _service = PrecompilerService(project_root=project_root)
    logger.info(f"Precompiler service initialized with root: {project_root}")


def get_service() -> PrecompilerService:
    """Get the initialized precompiler service.

    Returns:
        PrecompilerService instance

    Raises:
        RuntimeError: If service not initialized

    Example:
        >>> service = get_service()
        >>> result = service.analyze_project("tejl-agency")
    """
    if _service is None:
        raise RuntimeError(
            "Precompiler service not initialized. Call init_precompiler_service() first."
        )
    return _service


# =============================================================================
# ANALYZE ENDPOINT
# =============================================================================


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_project(request: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze project configuration for issues.

    Runs the Detection Rules Engine to find configuration issues, then
    generates proposed corrections using the Correction Engine.

    Args:
        request: AnalyzeRequest with project_id

    Returns:
        AnalyzeResponse with issues and corrections

    Raises:
        HTTPException: If project not found or analysis fails

    Example:
        >>> # POST /api/precompiler/analyze
        >>> # Body: {"project_id": "tejl-agency"}
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "project_id": "tejl-agency",
        >>> #   "total_issues": 5,
        >>> #   "issues": [...],
        >>> #   "summary": {"by_severity": {...}, "by_category": {...}}
        >>> # }
    """
    try:
        logger.info(f"Analyzing project: {request.project_id}")
        service = get_service()
        result = service.analyze_project(request.project_id)

        # Convert dict result to response model
        return AnalyzeResponse(
            success=result["success"],
            project_id=result["project_id"],
            total_issues=result["total_issues"],
            issues=[IssueWithCorrection(**issue) for issue in result["issues"]],
            summary=result["summary"],
            error=result["error"],
        )

    except FileNotFoundError as e:
        logger.error(f"Project not found: {request.project_id}")
        raise HTTPException(status_code=404, detail=str(e))

    except Exception as e:
        logger.exception(f"Error analyzing project: {request.project_id}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")


# =============================================================================
# ACCEPT FIX ENDPOINT
# =============================================================================


@router.post("/accept-fix", response_model=AcceptFixResponse)
async def accept_fix(request: AcceptFixRequest) -> AcceptFixResponse:
    """Apply a proposed correction to the project configuration.

    Performs the file operation (create/modify/delete) and creates backups
    for safety. Uses atomic writes to prevent partial failures.

    Args:
        request: AcceptFixRequest with correction details

    Returns:
        AcceptFixResponse with operation result

    Raises:
        HTTPException: If file operation fails

    Example:
        >>> # POST /api/precompiler/accept-fix
        >>> # Body: {
        >>> #   "project_id": "tejl-agency",
        >>> #   "rule_id": "REF002",
        >>> #   "affected_file": "pages/blog-colllection/my-post.yaml",
        >>> #   "correction_target_file": "pages/authors-colllection/john-doe.yaml",
        >>> #   "correction_action": "create_file",
        >>> #   "correction_content": "page_id: john-doe\\ntitle:\\n  en: John Doe"
        >>> # }
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "message": "Successfully created pages/authors-colllection/john-doe.yaml",
        >>> #   "applied_file": "pages/authors-colllection/john-doe.yaml"
        >>> # }
    """
    try:
        logger.info(
            f"Applying fix for {request.rule_id} in {request.project_id}: "
            f"{request.correction_action} {request.correction_target_file}"
        )

        service = get_service()
        result = service.accept_fix(
            project_id=request.project_id,
            rule_id=request.rule_id,
            affected_file=request.affected_file,
            correction_target_file=request.correction_target_file,
            correction_action=request.correction_action,
            correction_content=request.correction_content,
        )

        # Convert dict result to response model
        response = AcceptFixResponse(
            success=result["success"],
            message=result["message"],
            applied_file=result["applied_file"],
            backup_path=result["backup_path"],
            error=result["error"],
        )

        if not response.success:
            # Return 400 for business logic errors (file exists, etc.)
            raise HTTPException(status_code=400, detail=response.error or response.message)

        return response

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error applying fix for {request.rule_id}")
        raise HTTPException(status_code=500, detail=f"Failed to apply fix: {e}")


# =============================================================================
# IGNORE ENDPOINT
# =============================================================================


@router.post("/ignore", response_model=IgnoreResponse)
async def ignore_issue(request: IgnoreRequest) -> IgnoreResponse:
    """Add issue to permanent ignore list.

    Marks the specified issue pattern as intentional and filters it out
    in future analysis runs. The ignore pattern is stored in
    .astroforge/ignored-issues.json.

    Args:
        request: IgnoreRequest with issue details and reason

    Returns:
        IgnoreResponse with operation result

    Raises:
        HTTPException: If ignore operation fails

    Example:
        >>> # POST /api/precompiler/ignore
        >>> # Body: {
        >>> #   "project_id": "tejl-agency",
        >>> #   "rule_id": "SEO003",
        >>> #   "affected_file": "pages/home.yaml",
        >>> #   "field_path": "meta_description",
        >>> #   "reason": "Homepage intentionally has no meta description"
        >>> # }
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "message": "Issue SEO003 ignored for pages/home.yaml",
        >>> #   "ignored_issues_file": ".astroforge/ignored-issues.json"
        >>> # }
    """
    try:
        logger.info(
            f"Ignoring issue {request.rule_id} in {request.project_id}: "
            f"{request.affected_file} ({request.reason})"
        )

        service = get_service()
        result = service.ignore_issue(
            project_id=request.project_id,
            rule_id=request.rule_id,
            affected_file=request.affected_file,
            field_path=request.field_path,
            reason=request.reason,
        )

        # Convert dict result to response model
        response = IgnoreResponse(
            success=result["success"],
            message=result["message"],
            ignored_issues_file=result["ignored_issues_file"],
            error=result["error"],
        )

        if not response.success:
            # Return 400 for business logic errors (already ignored, etc.)
            raise HTTPException(status_code=400, detail=response.error or response.message)

        return response

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error ignoring issue {request.rule_id}")
        raise HTTPException(status_code=500, detail=f"Failed to ignore issue: {e}")


# =============================================================================
# FORWARD TO AI ENDPOINT
# =============================================================================


@router.post("/forward-ai", response_model=ForwardToAIResponse)
async def forward_to_ai(request: ForwardToAIRequest) -> ForwardToAIResponse:
    """Forward issue to Claude for manual resolution guidance.

    Sends the issue details to Claude Code (via claude_daemon) to get
    contextual recommendations for resolving the issue. Useful for
    complex issues that don't have auto-corrections.

    Args:
        request: ForwardToAIRequest with issue details and optional user context

    Returns:
        ForwardToAIResponse with Claude's guidance

    Raises:
        HTTPException: If AI analysis fails

    Example:
        >>> # POST /api/precompiler/forward-ai
        >>> # Body: {
        >>> #   "project_id": "tejl-agency",
        >>> #   "rule_id": "REF002",
        >>> #   "affected_file": "pages/blog-colllection/my-post.yaml",
        >>> #   "message": "Missing author reference 'john-doe'",
        >>> #   "field_path": "author",
        >>> #   "user_context": "This is a guest author, not in our database"
        >>> # }
        >>> # Response: {
        >>> #   "success": true,
        >>> #   "guidance": "Analysis of the issue...",
        >>> #   "suggested_actions": [
        >>> #     "Create author page with minimal info",
        >>> #     "Remove author reference",
        >>> #     "Add to external authors list"
        >>> #   ]
        >>> # }
    """
    try:
        logger.info(
            f"Forwarding issue {request.rule_id} to AI for {request.project_id}: "
            f"{request.affected_file}"
        )

        service = get_service()
        result = service.forward_to_ai(
            project_id=request.project_id,
            rule_id=request.rule_id,
            affected_file=request.affected_file,
            message=request.message,
            field_path=request.field_path,
            user_context=request.user_context,
        )

        # Convert dict result to response model
        response = ForwardToAIResponse(
            success=result["success"],
            guidance=result["guidance"],
            suggested_actions=result["suggested_actions"],
            error=result["error"],
        )

        if not response.success:
            raise HTTPException(status_code=500, detail=response.error or "AI analysis failed")

        return response

    except HTTPException:
        raise

    except Exception as e:
        logger.exception(f"Error forwarding issue {request.rule_id} to AI")
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {e}")


# ============================================================================
# ConfigWriter Integration Endpoints (WO-021)
# ============================================================================


@router.post("/undo")
async def undo_last_correction(project_id: str) -> dict[str, Any]:
    """Undo the last applied correction.

    Restores files from the most recent backup created by ConfigWriter.

    Args:
        project_id: Project identifier (e.g., "tejl-agency")

    Returns:
        Response with success status, message, and list of restored files

    Example:
        POST /api/precompiler/undo?project_id=tejl-agency

        Response:
        {
            "success": true,
            "message": "Restored 2 files",
            "files_restored": ["pages/home.yaml", "pages/about.yaml"],
            "error": null
        }

    Raises:
        HTTPException: If project not found or undo operation fails
    """
    try:
        logger.info(f"Undo request for project: {project_id}")

        service = PrecompilerService(project_root=Path.cwd())
        result = service.undo_last_correction(project_id)

        if not result["success"]:
            raise HTTPException(status_code=400, detail=result.get("error", "Undo failed"))

        logger.info(f"Undo completed: {len(result['files_restored'])} files restored")

        return dict(result)

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Undo endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_write_history(project_id: str, limit: int = 50) -> dict[str, Any]:
    """Get write operation history for a project.

    Returns a list of all write operations (corrections applied) with metadata
    including timestamps, files changed, and backup IDs.

    Args:
        project_id: Project identifier (e.g., "tejl-agency")
        limit: Maximum number of history entries to return (default: 50)

    Returns:
        Response with success status and list of history entries

    Example:
        GET /api/precompiler/history?project_id=tejl-agency&limit=10

        Response:
        {
            "success": true,
            "history": [
                {
                    "id": "abc123",
                    "backup_id": "20260211-134530-a1b2c3d4",
                    "timestamp": "2026-02-11T13:45:30.123456",
                    "operation_type": "single",
                    "files_changed": ["pages/home.yaml"],
                    "corrections_applied": 1,
                    "description": "Applied TEST001 to pages/home.yaml"
                }
            ],
            "error": null
        }

    Raises:
        HTTPException: If project not found or history retrieval fails
    """
    try:
        logger.info(f"History request for project: {project_id} (limit={limit})")

        service = PrecompilerService(project_root=Path.cwd())
        result = service.get_write_history(project_id, limit=limit)

        if not result["success"]:
            raise HTTPException(
                status_code=400, detail=result.get("error", "Failed to get history")
            )

        logger.info(f"History retrieved: {len(result['history'])} entries")

        return dict(result)

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"History endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
