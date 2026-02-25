#!/usr/bin/env python3
"""Pydantic models for MODEL Compiler API.

This module defines the request and response schemas for the MODEL Compiler
REST API endpoints.

Schema Categories:
    - Compilation: CompileRequest, CompileResponse, CompilationStatus
    - Validation: ValidateRequest, ValidationResponse, ValidationReportResponse
    - Downloads: File streaming responses

Example:
    >>> from editor.backend.models.model_compiler import CompileRequest
    >>> request = CompileRequest(
    ...     config_dir="config/tejl-agency",
    ...     output_format="msgpack"
    ... )
"""

from typing import Any, Literal

from pydantic import BaseModel, Field

# =============================================================================
# COMPILATION SCHEMAS
# =============================================================================


class CompileRequest(BaseModel):
    """Request to compile a MODEL from config directory.

    Attributes:
        config_dir: Path to config directory (e.g., "config/tejl-agency")
        output_format: Output format - "msgpack" (production) or "json" (debugging)
        incremental: Whether to use incremental compilation (default: False)

    Example:
        >>> request = CompileRequest(
        ...     config_dir="config/tejl-agency",
        ...     output_format="msgpack"
        ... )
    """

    config_dir: str = Field(
        ..., description="Path to config directory (e.g., 'config/tejl-agency')", min_length=1
    )
    output_format: Literal["json", "msgpack"] = Field(
        default="msgpack", description="Output format (msgpack for production, json for debugging)"
    )
    incremental: bool = Field(default=False, description="Use incremental compilation with caching")


class CompileResponse(BaseModel):
    """Response from compilation request.

    Attributes:
        job_id: Unique identifier for the compilation job
        status: Current job status
        message: Human-readable status message

    Example:
        >>> response = CompileResponse(
        ...     job_id="abc123-def456",
        ...     status="queued",
        ...     message="Compilation job queued"
        ... )
    """

    job_id: str = Field(..., description="Unique job identifier")
    status: Literal["queued", "running"] = Field(..., description="Current job status")
    message: str = Field(..., description="Human-readable status message")


class CompilationStatus(BaseModel):
    """Detailed status of a compilation job.

    Attributes:
        job_id: Unique job identifier
        status: Current status (queued/running/completed/failed)
        progress: Progress percentage (0.0 to 1.0)
        message: Current status message
        current_step: Description of current compilation step
        error: Error message if status is "failed"
        stats: Compilation statistics (only when completed)

    Example:
        >>> status = CompilationStatus(
        ...     job_id="abc123",
        ...     status="running",
        ...     progress=0.5,
        ...     message="Resolving pages...",
        ...     current_step="Step 3: Resolving pages"
        ... )
    """

    job_id: str = Field(..., description="Unique job identifier")
    status: Literal["queued", "running", "completed", "failed"] = Field(
        ..., description="Current job status"
    )
    progress: float = Field(..., description="Progress percentage (0.0 to 1.0)", ge=0.0, le=1.0)
    message: str = Field(..., description="Human-readable status message")
    current_step: str | None = Field(None, description="Description of current step")
    error: str | None = Field(None, description="Error message if failed")
    stats: dict[str, Any] | None = Field(
        None, description="Compilation statistics (when completed)"
    )


# =============================================================================
# VALIDATION SCHEMAS
# =============================================================================


class ValidateRequest(BaseModel):
    """Request to validate a compiled MODEL file.

    Attributes:
        model_path: Path to MODEL file (.model.msgpack or .model.json)

    Example:
        >>> request = ValidateRequest(
        ...     model_path="output/tejl-agency.model.msgpack"
        ... )
    """

    model_path: str = Field(
        ..., description="Path to MODEL file (.model.msgpack or .model.json)", min_length=1
    )


class ValidationResponse(BaseModel):
    """Response from validation request.

    Attributes:
        job_id: Unique identifier for the validation job
        status: Current job status
        message: Human-readable status message

    Example:
        >>> response = ValidationResponse(
        ...     job_id="val-abc123",
        ...     status="running",
        ...     message="Validation in progress"
        ... )
    """

    job_id: str = Field(..., description="Unique job identifier")
    status: Literal["queued", "running"] = Field(..., description="Current job status")
    message: str = Field(..., description="Human-readable status message")


class ValidationReportResponse(BaseModel):
    """Response containing validation report.

    Attributes:
        job_id: Unique job identifier
        status: Job status (completed/failed)
        report: Validation report as dictionary (when completed)
        error: Error message if validation failed

    Example:
        >>> response = ValidationReportResponse(
        ...     job_id="val-abc123",
        ...     status="completed",
        ...     report={
        ...         "success": True,
        ...         "total_issues": 5,
        ...         "errors": 0,
        ...         "warnings": 5
        ...     }
        ... )
    """

    job_id: str = Field(..., description="Unique job identifier")
    status: Literal["completed", "failed"] = Field(..., description="Job status")
    report: dict[str, Any] | None = Field(None, description="Validation report (when completed)")
    error: str | None = Field(None, description="Error message if failed")
