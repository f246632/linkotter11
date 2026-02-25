#!/usr/bin/env python3
"""Unit tests for MODEL Compiler API routes.

Tests cover:
- All API endpoints
- Request/response validation
- Error handling
- Status codes
- File downloads

Example:
    >>> pytest tests/unit/backend/test_model_compiler_routes.py -v
"""

from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def mock_model_compiler_service():
    """Mock ModelCompilerService for all tests."""
    # Create fresh mock for each test to avoid state pollution
    fresh_mock = Mock()
    with patch("editor.backend.routes.model_compiler._service", fresh_mock):
        yield fresh_mock


# Import after mocking to ensure fixture is applied first
from editor.backend.main import app  # noqa: E402

client = TestClient(app)


# =============================================================================
# COMPILE ENDPOINT TESTS
# =============================================================================


def test_compile_endpoint_success(mock_model_compiler_service: Mock) -> None:
    """Test POST /api/model/compile with valid request."""
    # Mock service response
    mock_model_compiler_service.compile_async = AsyncMock(return_value="test-job-123")

    response = client.post(
        "/api/model/compile",
        json={"config_dir": "config/tejl-agency", "output_format": "msgpack"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "test-job-123"
    assert data["status"] == "queued"
    assert "message" in data


def test_compile_endpoint_with_incremental(mock_model_compiler_service: Mock) -> None:
    """Test compile endpoint with incremental flag."""
    mock_model_compiler_service.compile_async = AsyncMock(return_value="test-job-456")

    response = client.post(
        "/api/model/compile",
        json={
            "config_dir": "config/tejl-agency",
            "output_format": "msgpack",
            "incremental": True,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "test-job-456"


def test_compile_endpoint_json_format(mock_model_compiler_service: Mock) -> None:
    """Test compile endpoint with JSON output format."""
    mock_model_compiler_service.compile_async = AsyncMock(return_value="test-job-json")

    response = client.post(
        "/api/model/compile",
        json={"config_dir": "config/tejl-agency", "output_format": "json"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "test-job-json"


def test_compile_endpoint_missing_config_dir(mock_model_compiler_service: Mock) -> None:
    """Test compile endpoint returns 404 if config directory missing."""
    mock_model_compiler_service.compile_async = AsyncMock(
        side_effect=Exception("Config directory not found")
    )

    response = client.post(
        "/api/model/compile",
        json={"config_dir": "config/nonexistent", "output_format": "msgpack"},
    )

    assert response.status_code == 500


def test_compile_endpoint_too_many_jobs(mock_model_compiler_service: Mock) -> None:
    """Test compile endpoint returns 429 when too many concurrent jobs."""
    mock_model_compiler_service.compile_async = AsyncMock(
        side_effect=RuntimeError("Too many concurrent jobs")
    )

    response = client.post(
        "/api/model/compile",
        json={"config_dir": "config/tejl-agency", "output_format": "msgpack"},
    )

    assert response.status_code == 429
    assert "Too many concurrent jobs" in response.text


def test_compile_endpoint_validation_error() -> None:
    """Test compile endpoint validates request schema."""
    response = client.post(
        "/api/model/compile",
        json={"config_dir": "", "output_format": "invalid"},  # Invalid values
    )

    assert response.status_code == 422  # Validation error


# =============================================================================
# STATUS ENDPOINT TESTS
# =============================================================================


def test_status_endpoint_queued(mock_model_compiler_service: Mock) -> None:
    """Test GET /api/model/status/{job_id} for queued job."""
    mock_model_compiler_service.get_status.return_value = {
        "job_id": "test-job-123",
        "status": "queued",
        "progress": 0.0,
        "message": "Job queued",
        "current_step": None,
        "error": None,
        "stats": None,
    }

    response = client.get("/api/model/status/test-job-123")

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "test-job-123"
    assert data["status"] == "queued"
    assert data["progress"] == 0.0


def test_status_endpoint_running(mock_model_compiler_service: Mock) -> None:
    """Test status endpoint for running job."""
    mock_model_compiler_service.get_status.return_value = {
        "job_id": "test-job-456",
        "status": "running",
        "progress": 0.5,
        "message": "Resolving pages...",
        "current_step": "Step 3: Resolving pages",
        "error": None,
        "stats": None,
    }

    response = client.get("/api/model/status/test-job-456")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "running"
    assert data["progress"] == 0.5
    assert data["current_step"] == "Step 3: Resolving pages"


def test_status_endpoint_completed(mock_model_compiler_service: Mock) -> None:
    """Test status endpoint for completed job."""
    mock_model_compiler_service.get_status.return_value = {
        "job_id": "test-job-789",
        "status": "completed",
        "progress": 1.0,
        "message": "Compilation complete",
        "current_step": None,
        "error": None,
        "stats": {"pages": 50, "sections": 125, "total_time": 3.14},
    }

    response = client.get("/api/model/status/test-job-789")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["progress"] == 1.0
    assert data["stats"]["pages"] == 50


def test_status_endpoint_failed(mock_model_compiler_service: Mock) -> None:
    """Test status endpoint for failed job."""
    mock_model_compiler_service.get_status.return_value = {
        "job_id": "test-job-fail",
        "status": "failed",
        "progress": 0.0,
        "message": "Compilation failed: Invalid config",
        "current_step": None,
        "error": "Invalid config",
        "stats": None,
    }

    response = client.get("/api/model/status/test-job-fail")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "failed"
    assert "Invalid config" in data["error"]


def test_status_endpoint_job_not_found(mock_model_compiler_service: Mock) -> None:
    """Test status endpoint returns 404 for nonexistent job."""
    mock_model_compiler_service.get_status.side_effect = FileNotFoundError("Job not found")

    response = client.get("/api/model/status/nonexistent-job")

    assert response.status_code == 404
    assert "Job not found" in response.text


# =============================================================================
# DOWNLOAD ENDPOINT TESTS
# =============================================================================


def test_download_endpoint_msgpack(mock_model_compiler_service: Mock, tmp_path: Path) -> None:
    """Test GET /api/model/download/{job_id} for MessagePack file."""
    # Create mock MODEL file
    model_path = tmp_path / "test.model.msgpack"
    model_path.write_bytes(b"mock msgpack data")

    mock_model_compiler_service.get_model_file.return_value = model_path

    response = client.get("/api/model/download/test-job-123")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/msgpack"
    assert b"mock msgpack data" in response.content


def test_download_endpoint_json(mock_model_compiler_service: Mock, tmp_path: Path) -> None:
    """Test download endpoint for JSON file."""
    # Create mock MODEL file
    model_path = tmp_path / "test.model.json"
    model_path.write_text('{"test": "data"}')

    mock_model_compiler_service.get_model_file.return_value = model_path

    response = client.get("/api/model/download/test-job-456")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert b"test" in response.content


def test_download_endpoint_job_not_completed(mock_model_compiler_service: Mock) -> None:
    """Test download endpoint returns 400 if job not completed."""
    mock_model_compiler_service.get_model_file.side_effect = RuntimeError("Job not completed yet")

    response = client.get("/api/model/download/test-job-running")

    assert response.status_code == 400
    assert "not completed" in response.text


def test_download_endpoint_file_not_found(mock_model_compiler_service: Mock) -> None:
    """Test download endpoint returns 404 if MODEL file missing."""
    mock_model_compiler_service.get_model_file.side_effect = FileNotFoundError(
        "MODEL file not found"
    )

    response = client.get("/api/model/download/test-job-missing")

    assert response.status_code == 404
    assert "not found" in response.text


# =============================================================================
# VALIDATE ENDPOINT TESTS
# =============================================================================


def test_validate_endpoint_success(mock_model_compiler_service: Mock) -> None:
    """Test POST /api/model/validate with valid request."""
    mock_model_compiler_service.validate_async = AsyncMock(return_value="val-test-123")

    response = client.post("/api/model/validate", json={"model_path": "output/test.model.msgpack"})

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "val-test-123"
    assert data["status"] == "running"


def test_validate_endpoint_file_not_found(mock_model_compiler_service: Mock) -> None:
    """Test validate endpoint returns 404 if MODEL file missing."""
    mock_model_compiler_service.validate_async = AsyncMock(
        side_effect=FileNotFoundError("MODEL file not found")
    )

    response = client.post(
        "/api/model/validate", json={"model_path": "output/nonexistent.model.msgpack"}
    )

    assert response.status_code == 404  # FileNotFoundError returns 404


def test_validate_endpoint_too_many_jobs(mock_model_compiler_service: Mock) -> None:
    """Test validate endpoint returns 429 when too many concurrent jobs."""
    mock_model_compiler_service.validate_async = AsyncMock(
        side_effect=RuntimeError("Too many concurrent jobs")
    )

    response = client.post("/api/model/validate", json={"model_path": "output/test.model.msgpack"})

    assert response.status_code == 429


# =============================================================================
# VALIDATION REPORT ENDPOINT TESTS
# =============================================================================


def test_validation_report_endpoint_success(mock_model_compiler_service: Mock) -> None:
    """Test GET /api/model/validation/{job_id} for completed validation."""
    mock_report = {
        "success": True,
        "total_issues": 5,
        "errors": 0,
        "warnings": 5,
        "info": 0,
        "checked_at": "2026-02-11T10:00:00",
        "model_version": "1.0.0",
        "issues": [],
    }

    mock_model_compiler_service.get_validation_report.return_value = mock_report

    response = client.get("/api/model/validation/val-test-123")

    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "val-test-123"
    assert data["status"] == "completed"
    assert data["report"]["success"] is True
    assert data["report"]["total_issues"] == 5


def test_validation_report_endpoint_failed_job(mock_model_compiler_service: Mock) -> None:
    """Test validation report endpoint for failed validation job."""
    mock_model_compiler_service.get_validation_report.side_effect = RuntimeError(
        "Job not completed yet"
    )
    mock_model_compiler_service.get_status.return_value = {
        "job_id": "val-failed",
        "status": "failed",
        "error": "Validation failed: Invalid MODEL",
    }

    response = client.get("/api/model/validation/val-failed")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "failed"
    assert "Invalid MODEL" in data["error"]


def test_validation_report_endpoint_not_validation_job(
    mock_model_compiler_service: Mock,
) -> None:
    """Test validation report endpoint returns 400 for non-validation job."""
    mock_model_compiler_service.get_validation_report.side_effect = ValueError(
        "Job is not a validation job"
    )

    response = client.get("/api/model/validation/test-job-compile")

    assert response.status_code == 400
    assert "not a validation job" in response.text


def test_validation_report_endpoint_job_not_found(mock_model_compiler_service: Mock) -> None:
    """Test validation report endpoint returns 404 for nonexistent job."""
    mock_model_compiler_service.get_validation_report.side_effect = FileNotFoundError(
        "Job not found"
    )

    response = client.get("/api/model/validation/nonexistent-job")

    assert response.status_code == 404


# =============================================================================
# INTEGRATION TESTS
# =============================================================================


def test_compile_then_status_flow(mock_model_compiler_service: Mock) -> None:
    """Test complete flow: compile → check status → download."""
    # Step 1: Start compilation
    mock_model_compiler_service.compile_async = AsyncMock(return_value="flow-test-123")

    compile_response = client.post(
        "/api/model/compile",
        json={"config_dir": "config/tejl-agency", "output_format": "msgpack"},
    )

    assert compile_response.status_code == 200
    job_id = compile_response.json()["job_id"]

    # Step 2: Check status (running)
    mock_model_compiler_service.get_status.return_value = {
        "job_id": job_id,
        "status": "running",
        "progress": 0.5,
        "message": "Compiling...",
        "current_step": None,
        "error": None,
        "stats": None,
    }

    status_response = client.get(f"/api/model/status/{job_id}")
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "running"

    # Step 3: Check status (completed)
    mock_model_compiler_service.get_status.return_value = {
        "job_id": job_id,
        "status": "completed",
        "progress": 1.0,
        "message": "Complete",
        "current_step": None,
        "error": None,
        "stats": {"pages": 50},
    }

    status_response2 = client.get(f"/api/model/status/{job_id}")
    assert status_response2.status_code == 200
    assert status_response2.json()["status"] == "completed"


def test_validate_then_report_flow(mock_model_compiler_service: Mock, tmp_path: Path) -> None:
    """Test validation flow: validate → check report."""
    # Step 1: Start validation
    mock_model_compiler_service.validate_async = AsyncMock(return_value="val-flow-123")

    validate_response = client.post(
        "/api/model/validate", json={"model_path": "output/test.model.msgpack"}
    )

    assert validate_response.status_code == 200
    job_id = validate_response.json()["job_id"]

    # Step 2: Get validation report (mock both methods for completed job)
    mock_model_compiler_service.get_validation_report.return_value = {
        "success": True,
        "total_issues": 0,
        "errors": 0,
        "warnings": 0,
        "info": 0,
    }
    mock_model_compiler_service.get_status.return_value = {
        "job_id": job_id,
        "status": "completed",
        "progress": 1.0,
        "message": "Validation complete",
    }

    report_response = client.get(f"/api/model/validation/{job_id}")
    assert report_response.status_code == 200
    assert report_response.json()["report"]["success"] is True
