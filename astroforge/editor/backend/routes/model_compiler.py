#!/usr/bin/env python3
"""FastAPI routes for MODEL Compiler integration.

This module defines the REST API endpoints for MODEL Compiler features,
exposing compilation, validation, and download capabilities through HTTP.

Endpoints:
    POST /api/model/compile - Trigger MODEL compilation
    GET /api/model/status/{job_id} - Check compilation status
    GET /api/model/download/{job_id} - Download compiled MODEL
    POST /api/model/validate - Run MODEL validators
    GET /api/model/validation/{job_id} - Get validation report

Architecture:
    FastAPI Route → ModelCompilerService → ModelCompiler/ModelValidator

Example:
    >>> # In main.py:
    >>> from editor.backend.routes.model_compiler import router as model_compiler_router
    >>> app.include_router(model_compiler_router, prefix="/api/model", tags=["model"])
"""

import logging
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

# Import models (relative imports for package, fallback for direct execution)
if __name__ == "__main__":
    from models.model_compiler import (
        CompilationStatus,
        CompileRequest,
        CompileResponse,
        ValidateRequest,
        ValidationReportResponse,
        ValidationResponse,
    )
    from services.model_compiler_service import ModelCompilerService
else:
    from ..models.model_compiler import (
        CompilationStatus,
        CompileRequest,
        CompileResponse,
        ValidateRequest,
        ValidationReportResponse,
        ValidationResponse,
    )
    from ..services.model_compiler_service import ModelCompilerService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/model", tags=["model"])

# Initialize service (will be set by main.py)
_service: ModelCompilerService | None = None


def init_model_compiler_service(project_root: Path) -> None:
    """Initialize the MODEL Compiler service with project root.

    Must be called from main.py during startup.

    Args:
        project_root: Path to project root directory (contains config/)

    Example:
        >>> # In main.py:
        >>> from editor.backend.routes.model_compiler import init_model_compiler_service
        >>> init_model_compiler_service(PROJECT_ROOT)
    """
    global _service
    jobs_dir = project_root / ".astroforge" / "compilation-jobs"
    _service = ModelCompilerService(jobs_dir=jobs_dir, max_concurrent_jobs=10)
    logger.info(f"MODEL Compiler service initialized with root: {project_root}")


def get_service() -> ModelCompilerService:
    """Get the initialized MODEL Compiler service.

    Returns:
        ModelCompilerService instance

    Raises:
        RuntimeError: If service not initialized

    Example:
        >>> service = get_service()
        >>> job_id = await service.compile_async(Path("config/tejl-agency"))
    """
    if _service is None:
        raise RuntimeError(
            "MODEL Compiler service not initialized. Call init_model_compiler_service() first."
        )
    return _service


# =============================================================================
# COMPILE ENDPOINT
# =============================================================================


@router.post("/compile", response_model=CompileResponse)
async def compile_model(request: CompileRequest) -> CompileResponse:
    """Trigger MODEL compilation for a project.

    Starts an asynchronous compilation job that converts YAML configs into
    a complete framework-agnostic MODEL file (MessagePack or JSON).

    Args:
        request: CompileRequest with config_dir, output_format, incremental

    Returns:
        CompileResponse with job_id and status

    Raises:
        HTTPException: If compilation fails to start

    Example:
        >>> # POST /api/model/compile
        >>> # Body: {
        >>> #   "config_dir": "config/tejl-agency",
        >>> #   "output_format": "msgpack",
        >>> #   "incremental": true
        >>> # }
        >>> # Response: {
        >>> #   "job_id": "abc123-def456",
        >>> #   "status": "queued",
        >>> #   "message": "Compilation job queued"
        >>> # }
    """
    try:
        logger.info(
            f"Compilation request: config_dir={request.config_dir}, "
            f"format={request.output_format}, incremental={request.incremental}"
        )

        service = get_service()

        # Resolve config directory path
        config_dir = Path(request.config_dir)
        if not config_dir.is_absolute():
            # Relative to project root
            config_dir = Path.cwd() / config_dir

        # Validate config directory exists
        if not config_dir.exists():
            raise HTTPException(
                status_code=500, detail=f"Config directory not found: {request.config_dir}"
            )

        if not config_dir.is_dir():
            raise HTTPException(
                status_code=500, detail=f"Config path is not a directory: {request.config_dir}"
            )

        # Start compilation job
        job_id = await service.compile_async(
            config_dir=config_dir,
            output_format=request.output_format,
            incremental=request.incremental,
        )

        logger.info(f"Compilation job started: {job_id}")

        return CompileResponse(job_id=job_id, status="queued", message="Compilation job queued")

    except HTTPException:
        raise

    except RuntimeError as e:
        # Too many concurrent jobs
        logger.warning(f"Compilation rejected: {e}")
        raise HTTPException(status_code=429, detail=str(e))

    except Exception as e:
        logger.exception("Error starting compilation job")
        raise HTTPException(status_code=500, detail=f"Failed to start compilation: {e}")


# =============================================================================
# STATUS ENDPOINT
# =============================================================================


@router.get("/status/{job_id}", response_model=CompilationStatus)
async def get_compilation_status(job_id: str) -> CompilationStatus:
    """Check compilation or validation job status.

    Returns current status, progress, and statistics for a job.

    Args:
        job_id: Unique job identifier

    Returns:
        CompilationStatus with detailed job information

    Raises:
        HTTPException: If job not found

    Example:
        >>> # GET /api/model/status/abc123-def456
        >>> # Response: {
        >>> #   "job_id": "abc123-def456",
        >>> #   "status": "running",
        >>> #   "progress": 0.5,
        >>> #   "message": "Resolving pages...",
        >>> #   "current_step": "Step 3: Resolving pages"
        >>> # }
    """
    try:
        service = get_service()
        status_dict = service.get_status(job_id)

        return CompilationStatus(
            job_id=status_dict["job_id"],
            status=status_dict["status"],
            progress=status_dict["progress"],
            message=status_dict["message"],
            current_step=status_dict.get("current_step"),
            error=status_dict.get("error"),
            stats=status_dict.get("stats"),
        )

    except FileNotFoundError:
        logger.error(f"Job not found: {job_id}")
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    except Exception as e:
        logger.exception(f"Error getting status for job {job_id}")
        raise HTTPException(status_code=500, detail=f"Failed to get status: {e}")


# =============================================================================
# DOWNLOAD ENDPOINT
# =============================================================================


@router.get("/download/{job_id}")
async def download_model(job_id: str) -> FileResponse:
    """Download compiled MODEL file.

    Streams the MODEL file (MessagePack or JSON) for download. File format
    is determined by what was specified in the compilation request.

    Args:
        job_id: Unique job identifier

    Returns:
        FileResponse with MODEL file

    Raises:
        HTTPException: If job not found or not completed

    Example:
        >>> # GET /api/model/download/abc123-def456
        >>> # Response: Binary file download (application/msgpack or application/json)
    """
    try:
        service = get_service()

        # Get MODEL file path
        try:
            model_path = service.get_model_file(job_id)
        except RuntimeError as e:
            # Job not completed yet
            raise HTTPException(status_code=400, detail=str(e))

        # Determine media type
        if model_path.suffix == ".msgpack":
            media_type = "application/msgpack"
            filename = f"{job_id}.model.msgpack"
        elif model_path.suffix == ".json":
            media_type = "application/json"
            filename = f"{job_id}.model.json"
        else:
            raise HTTPException(
                status_code=500, detail=f"Unknown MODEL format: {model_path.suffix}"
            )

        logger.info(f"Serving MODEL file: {model_path} ({model_path.stat().st_size} bytes)")

        # Stream file response
        return FileResponse(
            path=str(model_path),
            media_type=media_type,
            filename=filename,
        )

    except HTTPException:
        raise

    except FileNotFoundError:
        logger.error(f"MODEL file not found for job: {job_id}")
        raise HTTPException(status_code=404, detail=f"MODEL file not found for job: {job_id}")

    except Exception as e:
        logger.exception(f"Error downloading MODEL for job {job_id}")
        raise HTTPException(status_code=500, detail=f"Failed to download MODEL: {e}")


# =============================================================================
# VALIDATE ENDPOINT
# =============================================================================


@router.post("/validate", response_model=ValidationResponse)
async def validate_model(request: ValidateRequest) -> ValidationResponse:
    """Run MODEL validators on a compiled MODEL file.

    Validates URL uniqueness, internal references, translations, Schema.org
    compliance, asset references, navigation structure, and sitemaps.

    Args:
        request: ValidateRequest with model_path

    Returns:
        ValidationResponse with job_id and status

    Raises:
        HTTPException: If validation fails to start

    Example:
        >>> # POST /api/model/validate
        >>> # Body: {
        >>> #   "model_path": "output/tejl-agency.model.msgpack"
        >>> # }
        >>> # Response: {
        >>> #   "job_id": "val-abc123",
        >>> #   "status": "running",
        >>> #   "message": "Validation in progress"
        >>> # }
    """
    try:
        logger.info(f"Validation request: model_path={request.model_path}")

        service = get_service()

        # Resolve model path
        model_path = Path(request.model_path)
        if not model_path.is_absolute():
            model_path = Path.cwd() / model_path

        # Start validation job (service will validate file exists)
        job_id = await service.validate_async(model_path=model_path)

        logger.info(f"Validation job started: {job_id}")

        return ValidationResponse(job_id=job_id, status="running", message="Validation in progress")

    except HTTPException:
        raise

    except FileNotFoundError as e:
        # MODEL file not found
        logger.warning(f"Validation rejected: {e}")
        raise HTTPException(status_code=404, detail=str(e))

    except RuntimeError as e:
        # Too many concurrent jobs
        logger.warning(f"Validation rejected: {e}")
        raise HTTPException(status_code=429, detail=str(e))

    except Exception as e:
        logger.exception("Error starting validation job")
        raise HTTPException(status_code=500, detail=f"Failed to start validation: {e}")


# =============================================================================
# VALIDATION REPORT ENDPOINT
# =============================================================================


@router.get("/validation/{job_id}", response_model=ValidationReportResponse)
async def get_validation_report(job_id: str) -> ValidationReportResponse:
    """Get validation report for completed validation job.

    Returns detailed validation report with all issues found, organized by
    category and severity.

    Args:
        job_id: Unique job identifier (from validate endpoint)

    Returns:
        ValidationReportResponse with report data

    Raises:
        HTTPException: If job not found or not completed

    Example:
        >>> # GET /api/model/validation/val-abc123
        >>> # Response: {
        >>> #   "job_id": "val-abc123",
        >>> #   "status": "completed",
        >>> #   "report": {
        >>> #     "success": true,
        >>> #     "total_issues": 5,
        >>> #     "errors": 0,
        >>> #     "warnings": 5,
        >>> #     "info": 0,
        >>> #     "issues": [...]
        >>> #   }
        >>> # }
    """
    try:
        service = get_service()

        # Get validation report
        try:
            report = service.get_validation_report(job_id)
            return ValidationReportResponse(job_id=job_id, status="completed", report=report)

        except ValueError as e:
            # Not a validation job
            raise HTTPException(status_code=400, detail=str(e))

        except RuntimeError as e:
            # Job not completed yet - check status
            status_dict = service.get_status(job_id)
            if status_dict["status"] == "failed":
                return ValidationReportResponse(
                    job_id=job_id, status="failed", error=status_dict.get("error")
                )
            else:
                raise HTTPException(status_code=400, detail=str(e))

    except HTTPException:
        raise

    except FileNotFoundError:
        logger.error(f"Validation job not found: {job_id}")
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    except Exception as e:
        logger.exception(f"Error getting validation report for job {job_id}")
        raise HTTPException(status_code=500, detail=f"Failed to get validation report: {e}")
