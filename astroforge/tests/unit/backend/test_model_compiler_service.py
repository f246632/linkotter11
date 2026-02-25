#!/usr/bin/env python3
"""Unit tests for ModelCompilerService.

Tests cover:
- Job creation and management
- Async compilation execution
- Progress tracking
- File management
- Validation integration
- Job cleanup

Example:
    >>> pytest tests/unit/backend/test_model_compiler_service.py -v
"""

import asyncio
import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from editor.backend.services.model_compiler_service import (
    JobMetadata,
    ModelCompilerService,
)

# =============================================================================
# FIXTURES
# =============================================================================


@pytest.fixture
def temp_jobs_dir(tmp_path: Path) -> Path:
    """Create temporary jobs directory.

    Args:
        tmp_path: Pytest tmp_path fixture

    Returns:
        Path to temporary jobs directory
    """
    jobs_dir = tmp_path / "compilation-jobs"
    jobs_dir.mkdir(parents=True, exist_ok=True)
    return jobs_dir


@pytest.fixture
def service(temp_jobs_dir: Path) -> ModelCompilerService:
    """Create ModelCompilerService instance with temp directory.

    Args:
        temp_jobs_dir: Temporary jobs directory fixture

    Returns:
        ModelCompilerService instance
    """
    return ModelCompilerService(jobs_dir=temp_jobs_dir, max_concurrent_jobs=5)


@pytest.fixture
def mock_compiler() -> Mock:
    """Create mock ModelCompiler.

    Returns:
        Mock ModelCompiler with compile method
    """
    from src_py.model_builder.compiler import CompilationResult

    mock = Mock()
    mock.compile.return_value = CompilationResult(
        success=True,
        output_path=Path("output.model.msgpack"),
        format="msgpack",
        stats={"pages": 50, "sections": 125, "total_time": 3.14},
    )
    mock.compile_incremental.return_value = CompilationResult(
        success=True,
        output_path=Path("output.model.msgpack"),
        format="msgpack",
        stats={"pages": 50, "cached_pages": 45, "compiled_pages": 5, "total_time": 0.5},
    )
    return mock


# =============================================================================
# JOB METADATA TESTS
# =============================================================================


def test_job_metadata_creation() -> None:
    """Test JobMetadata initialization."""
    job = JobMetadata(
        job_id="test-123",
        job_type="compile",
        config_dir="config/test",
        output_format="msgpack",
    )

    assert job.job_id == "test-123"
    assert job.job_type == "compile"
    assert job.status == "queued"
    assert job.progress == 0.0
    assert job.config_dir == "config/test"
    assert job.output_format == "msgpack"
    assert job.error is None


def test_job_metadata_to_dict() -> None:
    """Test JobMetadata serialization to dict."""
    job = JobMetadata(
        job_id="test-123", job_type="compile", config_dir="config/test", output_format="json"
    )

    job_dict = job.to_dict()

    assert job_dict["job_id"] == "test-123"
    assert job_dict["job_type"] == "compile"
    assert job_dict["status"] == "queued"
    assert job_dict["config_dir"] == "config/test"


def test_job_metadata_from_dict() -> None:
    """Test JobMetadata deserialization from dict."""
    job_dict = {
        "job_id": "test-456",
        "job_type": "validate",
        "status": "completed",
        "progress": 1.0,
        "message": "Validation complete",
        "current_step": None,
        "created_at": "2026-02-11T10:00:00+00:00",
        "updated_at": "2026-02-11T10:05:00+00:00",
        "config_dir": None,
        "output_format": None,
        "model_path": "output.model.msgpack",
        "incremental": False,
        "error": None,
        "stats": {"success": True, "total_issues": 0},
    }

    job = JobMetadata.from_dict(job_dict)

    assert job.job_id == "test-456"
    assert job.job_type == "validate"
    assert job.status == "completed"
    assert job.model_path == "output.model.msgpack"


# =============================================================================
# SERVICE INITIALIZATION TESTS
# =============================================================================


def test_service_initialization(temp_jobs_dir: Path) -> None:
    """Test ModelCompilerService initialization."""
    service = ModelCompilerService(jobs_dir=temp_jobs_dir, max_concurrent_jobs=10)

    assert service.jobs_dir == temp_jobs_dir
    assert service.max_concurrent_jobs == 10
    assert len(service.active_jobs) == 0
    assert temp_jobs_dir.exists()


def test_service_creates_jobs_dir(tmp_path: Path) -> None:
    """Test service creates jobs directory if missing."""
    jobs_dir = tmp_path / "new-jobs-dir"
    assert not jobs_dir.exists()

    service = ModelCompilerService(jobs_dir=jobs_dir)

    assert jobs_dir.exists()
    assert service.jobs_dir == jobs_dir


# =============================================================================
# COMPILATION TESTS
# =============================================================================


@pytest.mark.asyncio
async def test_compile_async_creates_job(
    service: ModelCompilerService, temp_jobs_dir: Path, mock_compiler: Mock
) -> None:
    """Test compile_async creates job and returns job_id."""
    config_dir = Path("config/test-project")

    with patch(
        "editor.backend.services.model_compiler_service.ModelCompiler", return_value=mock_compiler
    ):
        job_id = await service.compile_async(config_dir=config_dir, output_format="msgpack")

    # Check job_id format
    assert isinstance(job_id, str)
    assert len(job_id) == 36  # UUID format

    # Check job metadata file created
    job_file = temp_jobs_dir / f"{job_id}.json"
    assert job_file.exists()

    # Check job metadata content
    with open(job_file) as f:
        job_data = json.load(f)

    assert job_data["job_id"] == job_id
    assert job_data["job_type"] == "compile"
    assert job_data["config_dir"] == str(config_dir)
    assert job_data["output_format"] == "msgpack"


@pytest.mark.asyncio
async def test_compile_async_incremental(
    service: ModelCompilerService, mock_compiler: Mock
) -> None:
    """Test compile_async with incremental flag."""
    config_dir = Path("config/test-project")

    with patch(
        "editor.backend.services.model_compiler_service.ModelCompiler", return_value=mock_compiler
    ):
        job_id = await service.compile_async(
            config_dir=config_dir, output_format="msgpack", incremental=True
        )

    # Load job metadata
    job_meta = service._load_job_metadata(job_id)
    assert job_meta.incremental is True


@pytest.mark.asyncio
async def test_compile_async_rejects_too_many_jobs(service: ModelCompilerService) -> None:
    """Test compile_async rejects when max concurrent jobs reached."""

    # Fill up job slots with mock tasks that never complete
    async def never_complete():
        await asyncio.sleep(1000)  # Long sleep

    for i in range(service.max_concurrent_jobs):
        service.active_jobs[f"job-{i}"] = asyncio.create_task(never_complete())

    # Attempt to create one more job
    with pytest.raises(RuntimeError, match="Too many concurrent jobs"):
        await service.compile_async(config_dir=Path("config/test"), output_format="msgpack")

    # Cleanup
    for task in service.active_jobs.values():
        task.cancel()


@pytest.mark.asyncio
async def test_compilation_succeeds(
    service: ModelCompilerService, temp_jobs_dir: Path, mock_compiler: Mock
) -> None:
    """Test successful compilation updates job status correctly."""
    config_dir = Path("config/test-project")

    with patch(
        "editor.backend.services.model_compiler_service.ModelCompiler", return_value=mock_compiler
    ):
        job_id = await service.compile_async(config_dir=config_dir, output_format="msgpack")

        # Wait for compilation to complete
        await asyncio.sleep(0.5)

    # Check job status
    status = service.get_status(job_id)
    assert status["status"] == "completed"
    assert status["progress"] == 1.0
    assert "stats" in status
    assert status["stats"]["pages"] == 50


@pytest.mark.asyncio
async def test_compilation_failure(service: ModelCompilerService, temp_jobs_dir: Path) -> None:
    """Test failed compilation updates job status with error."""
    config_dir = Path("config/test-project")

    # Mock compiler that raises exception
    mock_compiler = Mock()
    mock_compiler.compile.side_effect = ValueError("Invalid config")

    with patch(
        "editor.backend.services.model_compiler_service.ModelCompiler", return_value=mock_compiler
    ):
        job_id = await service.compile_async(config_dir=config_dir, output_format="msgpack")

        # Wait for compilation to fail
        await asyncio.sleep(0.5)

    # Check job status
    status = service.get_status(job_id)
    assert status["status"] == "failed"
    assert "Invalid config" in status["error"]


# =============================================================================
# VALIDATION TESTS
# =============================================================================


@pytest.mark.asyncio
async def test_validate_async_creates_job(
    service: ModelCompilerService, temp_jobs_dir: Path, tmp_path: Path
) -> None:
    """Test validate_async creates validation job."""
    # Create mock MODEL file
    model_path = tmp_path / "test.model.msgpack"
    model_path.write_bytes(b"mock model data")

    with patch("editor.backend.services.model_compiler_service.ModelValidator"):
        job_id = await service.validate_async(model_path=model_path)

    # Check job_id format
    assert job_id.startswith("val-")

    # Check job metadata
    job_meta = service._load_job_metadata(job_id)
    assert job_meta.job_type == "validate"
    assert job_meta.model_path == str(model_path)


@pytest.mark.asyncio
async def test_validate_async_rejects_missing_file(service: ModelCompilerService) -> None:
    """Test validate_async raises error if MODEL file missing."""
    with pytest.raises(FileNotFoundError):
        await service.validate_async(model_path=Path("nonexistent.model.msgpack"))


# =============================================================================
# STATUS AND FILE MANAGEMENT TESTS
# =============================================================================


def test_get_status_returns_job_metadata(
    service: ModelCompilerService, temp_jobs_dir: Path
) -> None:
    """Test get_status returns complete job metadata."""
    # Create job metadata manually
    job_meta = JobMetadata(
        job_id="test-789",
        job_type="compile",
        config_dir="config/test",
        output_format="json",
    )
    job_meta.status = "running"
    job_meta.progress = 0.5
    job_meta.message = "Resolving pages..."
    service._save_job_metadata(job_meta)

    # Get status
    status = service.get_status("test-789")

    assert status["job_id"] == "test-789"
    assert status["status"] == "running"
    assert status["progress"] == 0.5
    assert status["message"] == "Resolving pages..."


def test_get_status_raises_for_nonexistent_job(service: ModelCompilerService) -> None:
    """Test get_status raises FileNotFoundError for invalid job."""
    with pytest.raises(FileNotFoundError):
        service.get_status("nonexistent-job-id")


def test_get_model_file_returns_path(service: ModelCompilerService, temp_jobs_dir: Path) -> None:
    """Test get_model_file returns MODEL file path for completed job."""
    # Create completed job
    job_meta = JobMetadata(job_id="test-model-123", job_type="compile", output_format="msgpack")
    job_meta.status = "completed"
    service._save_job_metadata(job_meta)

    # Create MODEL file
    model_path = temp_jobs_dir / "test-model-123.model.msgpack"
    model_path.write_bytes(b"model data")

    # Get MODEL file
    result_path = service.get_model_file("test-model-123")
    assert result_path == model_path
    assert result_path.exists()


def test_get_model_file_raises_for_incomplete_job(
    service: ModelCompilerService, temp_jobs_dir: Path
) -> None:
    """Test get_model_file raises error if job not completed."""
    # Create running job
    job_meta = JobMetadata(job_id="test-running", job_type="compile", output_format="msgpack")
    job_meta.status = "running"
    service._save_job_metadata(job_meta)

    with pytest.raises(RuntimeError, match="Job not completed yet"):
        service.get_model_file("test-running")


def test_get_model_file_raises_for_missing_file(
    service: ModelCompilerService, temp_jobs_dir: Path
) -> None:
    """Test get_model_file raises error if MODEL file missing."""
    # Create completed job without MODEL file
    job_meta = JobMetadata(job_id="test-no-file", job_type="compile", output_format="msgpack")
    job_meta.status = "completed"
    service._save_job_metadata(job_meta)

    with pytest.raises(FileNotFoundError, match="MODEL file not found"):
        service.get_model_file("test-no-file")


# =============================================================================
# CLEANUP TESTS
# =============================================================================


@pytest.mark.asyncio
async def test_cleanup_old_jobs(service: ModelCompilerService, temp_jobs_dir: Path) -> None:
    """Test cleanup_old_jobs removes old job files."""
    from datetime import UTC, datetime, timedelta

    # Create old job (8 days ago)
    old_job_meta = JobMetadata(job_id="old-job", job_type="compile", output_format="msgpack")
    old_job_meta.created_at = (datetime.now(UTC) - timedelta(days=8)).isoformat()
    service._save_job_metadata(old_job_meta)

    # Create MODEL file for old job
    old_model_path = temp_jobs_dir / "old-job.model.msgpack"
    old_model_path.write_bytes(b"old model")

    # Create recent job (2 days ago)
    recent_job_meta = JobMetadata(job_id="recent-job", job_type="compile", output_format="msgpack")
    recent_job_meta.created_at = (datetime.now(UTC) - timedelta(days=2)).isoformat()
    service._save_job_metadata(recent_job_meta)

    # Run cleanup (remove jobs >7 days old)
    removed = await service.cleanup_old_jobs(days=7)

    assert removed == 1

    # Check old job removed
    assert not (temp_jobs_dir / "old-job.json").exists()
    assert not old_model_path.exists()

    # Check recent job still exists
    assert (temp_jobs_dir / "recent-job.json").exists()


@pytest.mark.asyncio
async def test_cleanup_handles_errors_gracefully(
    service: ModelCompilerService, temp_jobs_dir: Path
) -> None:
    """Test cleanup continues if individual job cleanup fails."""
    from datetime import UTC, datetime, timedelta

    # Create old job with valid metadata
    job1_meta = JobMetadata(job_id="job1", job_type="compile", output_format="msgpack")
    job1_meta.created_at = (datetime.now(UTC) - timedelta(days=10)).isoformat()
    service._save_job_metadata(job1_meta)

    # Create invalid JSON file (will cause error)
    invalid_file = temp_jobs_dir / "invalid.json"
    invalid_file.write_text("{ invalid json }")

    # Create another old job
    job2_meta = JobMetadata(job_id="job2", job_type="compile", output_format="msgpack")
    job2_meta.created_at = (datetime.now(UTC) - timedelta(days=10)).isoformat()
    service._save_job_metadata(job2_meta)

    # Run cleanup - should not crash
    removed = await service.cleanup_old_jobs(days=7)

    # Should remove valid old jobs, skip invalid
    assert removed >= 2
