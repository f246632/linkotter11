#!/usr/bin/env python3
"""Unit tests for precompiler FastAPI routes.

Tests the REST API endpoints for the Dashboard Feedback UI, ensuring
proper request/response handling, error cases, and business logic flow.

Test Coverage:
    - POST /api/precompiler/analyze - Analyze project for issues
    - POST /api/precompiler/accept-fix - Apply a proposed correction
    - POST /api/precompiler/ignore - Add issue to ignore list
    - POST /api/precompiler/forward-ai - Forward issue to Claude for guidance

Architecture:
    Uses FastAPI TestClient to simulate HTTP requests and validate responses.
    Mocks the PrecompilerService to test route behavior in isolation.
"""

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from editor.backend.routes.precompiler import router


@pytest.fixture
def app() -> FastAPI:
    """Create FastAPI test application.

    Returns:
        FastAPI app with precompiler router mounted
    """
    test_app = FastAPI()
    test_app.include_router(router)
    return test_app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    """Create FastAPI test client.

    Args:
        app: FastAPI application fixture

    Returns:
        TestClient for making API requests
    """
    return TestClient(app)


@pytest.fixture
def mock_service() -> MagicMock:
    """Create mock PrecompilerService.

    Returns:
        MagicMock configured to simulate service behavior
    """
    service = MagicMock()
    return service


@pytest.fixture(autouse=True)
def inject_mock_service(mock_service: MagicMock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Automatically inject mock service into routes module.

    Args:
        mock_service: Mock service fixture
        monkeypatch: Pytest monkeypatch fixture
    """
    # Patch the module-level _service variable
    import editor.backend.routes.precompiler as routes_module

    monkeypatch.setattr(routes_module, "_service", mock_service)


# =============================================================================
# ANALYZE ENDPOINT TESTS
# =============================================================================


class TestAnalyzeEndpoint:
    """Tests for POST /api/precompiler/analyze endpoint."""

    def test_analyze_success_with_issues(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test successful analysis with issues found."""
        # Configure mock service
        mock_service.analyze_project.return_value = {
            "success": True,
            "project_id": "test-project",
            "total_issues": 2,
            "issues": [
                {
                    "severity": "ERROR",
                    "category": "References",
                    "rule_id": "REF001",
                    "message": "Missing reference",
                    "affected_file": "pages/test.yaml",
                    "field_path": "author",
                    "has_correction": True,
                    "correction_preview": "Create missing author",
                    "correction_diff": "+page_id: author-1",
                    "correction_safety": "safe",
                    "correction_action": "create_file",
                    "correction_target_file": "pages/authors-colllection/author-1.yaml",
                },
                {
                    "severity": "WARNING",
                    "category": "SEO",
                    "rule_id": "SEO001",
                    "message": "Missing meta description",
                    "affected_file": "pages/home.yaml",
                    "field_path": "meta_description",
                    "has_correction": False,
                },
            ],
            "summary": {
                "by_severity": {"ERROR": 1, "WARNING": 1},
                "by_category": {"References": 1, "SEO": 1},
            },
            "error": None,
        }

        # Make request
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["project_id"] == "test-project"
        assert data["total_issues"] == 2
        assert len(data["issues"]) == 2
        assert data["issues"][0]["rule_id"] == "REF001"
        assert data["issues"][0]["has_correction"] is True
        assert data["issues"][1]["rule_id"] == "SEO001"
        assert data["issues"][1]["has_correction"] is False
        assert data["summary"]["by_severity"]["ERROR"] == 1

        # Verify service was called
        mock_service.analyze_project.assert_called_once_with("test-project")

    def test_analyze_success_no_issues(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test successful analysis with no issues found."""
        # Configure mock service
        mock_service.analyze_project.return_value = {
            "success": True,
            "project_id": "test-project",
            "total_issues": 0,
            "issues": [],
            "summary": {"by_severity": {}, "by_category": {}},
            "error": None,
        }

        # Make request
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["total_issues"] == 0
        assert len(data["issues"]) == 0

    def test_analyze_project_not_found(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test analysis with non-existent project."""
        # Configure mock service to raise FileNotFoundError
        mock_service.analyze_project.side_effect = FileNotFoundError(
            "Project not found: invalid-project"
        )

        # Make request
        response = client.post("/api/precompiler/analyze", json={"project_id": "invalid-project"})

        # Verify error response
        assert response.status_code == 404
        assert "Project not found" in response.json()["detail"]

    def test_analyze_internal_error(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test analysis with internal service error."""
        # Configure mock service to raise exception
        mock_service.analyze_project.side_effect = Exception("Database connection failed")

        # Make request
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})

        # Verify error response
        assert response.status_code == 500
        assert "Analysis failed" in response.json()["detail"]

    def test_analyze_invalid_request(self, client: TestClient) -> None:
        """Test analysis with invalid request body."""
        # Make request without required field
        response = client.post("/api/precompiler/analyze", json={})

        # Verify validation error
        assert response.status_code == 422  # Unprocessable Entity


# =============================================================================
# ACCEPT FIX ENDPOINT TESTS
# =============================================================================


class TestAcceptFixEndpoint:
    """Tests for POST /api/precompiler/accept-fix endpoint."""

    def test_accept_fix_create_file_success(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test successful file creation."""
        # Configure mock service
        mock_service.accept_fix.return_value = {
            "success": True,
            "message": "Successfully created pages/authors-colllection/author-1.yaml",
            "applied_file": "pages/authors-colllection/author-1.yaml",
            "backup_path": None,
            "error": None,
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/blog-colllection/post-1.yaml",
            "correction_target_file": "pages/authors-colllection/author-1.yaml",
            "correction_action": "create_file",
            "correction_content": "page_id: author-1\ntitle:\n  en: Author One",
        }
        response = client.post("/api/precompiler/accept-fix", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Successfully created" in data["message"]
        assert data["applied_file"] == "pages/authors-colllection/author-1.yaml"
        assert data["backup_path"] is None

        # Verify service was called
        mock_service.accept_fix.assert_called_once_with(
            project_id="test-project",
            rule_id="REF001",
            affected_file="pages/blog-colllection/post-1.yaml",
            correction_target_file="pages/authors-colllection/author-1.yaml",
            correction_action="create_file",
            correction_content="page_id: author-1\ntitle:\n  en: Author One",
        )

    def test_accept_fix_modify_file_success(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test successful file modification with backup."""
        # Configure mock service
        mock_service.accept_fix.return_value = {
            "success": True,
            "message": "Successfully modified pages/home.yaml",
            "applied_file": "pages/home.yaml",
            "backup_path": ".backups/home_1234567890.yaml",
            "error": None,
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "SEO001",
            "affected_file": "pages/home.yaml",
            "correction_target_file": "pages/home.yaml",
            "correction_action": "modify_file",
            "correction_content": "page_id: home\nmeta_description:\n  en: New description",
        }
        response = client.post("/api/precompiler/accept-fix", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["backup_path"] == ".backups/home_1234567890.yaml"

    def test_accept_fix_delete_file_success(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test successful file deletion with backup."""
        # Configure mock service
        mock_service.accept_fix.return_value = {
            "success": True,
            "message": "Successfully deleted pages/old-page.yaml",
            "applied_file": "pages/old-page.yaml",
            "backup_path": ".backups/old-page_1234567890_deleted.yaml",
            "error": None,
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "CLEANUP001",
            "affected_file": "pages/old-page.yaml",
            "correction_target_file": "pages/old-page.yaml",
            "correction_action": "delete_file",
            "correction_content": None,
        }
        response = client.post("/api/precompiler/accept-fix", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "deleted" in data["backup_path"]

    def test_accept_fix_file_already_exists(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test create_file when file already exists."""
        # Configure mock service to return error
        mock_service.accept_fix.return_value = {
            "success": False,
            "message": "File already exists: pages/author-1.yaml",
            "applied_file": None,
            "backup_path": None,
            "error": "File already exists",
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/blog.yaml",
            "correction_target_file": "pages/author-1.yaml",
            "correction_action": "create_file",
            "correction_content": "page_id: author-1",
        }
        response = client.post("/api/precompiler/accept-fix", json=request_data)

        # Verify error response
        assert response.status_code == 400
        assert "File already exists" in response.json()["detail"]

    def test_accept_fix_file_not_found(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test modify_file when file doesn't exist."""
        # Configure mock service to return error
        mock_service.accept_fix.return_value = {
            "success": False,
            "message": "File does not exist: pages/missing.yaml",
            "applied_file": None,
            "backup_path": None,
            "error": "File not found",
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "TEST001",
            "affected_file": "pages/missing.yaml",
            "correction_target_file": "pages/missing.yaml",
            "correction_action": "modify_file",
            "correction_content": "updated content",
        }
        response = client.post("/api/precompiler/accept-fix", json=request_data)

        # Verify error response
        assert response.status_code == 400
        assert "File not found" in response.json()["detail"]

    def test_accept_fix_internal_error(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test accept_fix with internal service error."""
        # Configure mock service to raise exception
        mock_service.accept_fix.side_effect = Exception("Disk full")

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/test.yaml",
            "correction_target_file": "pages/new.yaml",
            "correction_action": "create_file",
            "correction_content": "content",
        }
        response = client.post("/api/precompiler/accept-fix", json=request_data)

        # Verify error response
        assert response.status_code == 500
        assert "Failed to apply fix" in response.json()["detail"]


# =============================================================================
# IGNORE ENDPOINT TESTS
# =============================================================================


class TestIgnoreEndpoint:
    """Tests for POST /api/precompiler/ignore endpoint."""

    def test_ignore_issue_success(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test successfully ignoring an issue."""
        # Configure mock service
        mock_service.ignore_issue.return_value = {
            "success": True,
            "message": "Issue SEO001 ignored for pages/home.yaml",
            "ignored_issues_file": ".astroforge/ignored-issues.json",
            "error": None,
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "SEO001",
            "affected_file": "pages/home.yaml",
            "field_path": "meta_description",
            "reason": "Homepage intentionally has no meta description",
        }
        response = client.post("/api/precompiler/ignore", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "ignored" in data["message"].lower()
        assert data["ignored_issues_file"] == ".astroforge/ignored-issues.json"

        # Verify service was called
        mock_service.ignore_issue.assert_called_once_with(
            project_id="test-project",
            rule_id="SEO001",
            affected_file="pages/home.yaml",
            field_path="meta_description",
            reason="Homepage intentionally has no meta description",
        )

    def test_ignore_issue_file_level(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test ignoring issue at file level (no field_path)."""
        # Configure mock service
        mock_service.ignore_issue.return_value = {
            "success": True,
            "message": "Issue REF001 ignored for pages/test.yaml",
            "ignored_issues_file": ".astroforge/ignored-issues.json",
            "error": None,
        }

        # Make request without field_path
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/test.yaml",
            "field_path": None,
            "reason": "Entire file should be ignored",
        }
        response = client.post("/api/precompiler/ignore", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify service was called with None for field_path
        mock_service.ignore_issue.assert_called_once()
        call_args = mock_service.ignore_issue.call_args
        assert call_args.kwargs["field_path"] is None

    def test_ignore_issue_already_ignored(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test ignoring an issue that's already ignored."""
        # Configure mock service to return error
        mock_service.ignore_issue.return_value = {
            "success": False,
            "message": "Issue is already ignored",
            "ignored_issues_file": None,
            "error": "Duplicate ignore pattern",
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "SEO001",
            "affected_file": "pages/home.yaml",
            "field_path": "meta_description",
            "reason": "Already ignored",
        }
        response = client.post("/api/precompiler/ignore", json=request_data)

        # Verify error response
        assert response.status_code == 400
        detail = response.json()["detail"].lower()
        assert "duplicate" in detail or "already ignored" in detail

    def test_ignore_issue_internal_error(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test ignore with internal service error."""
        # Configure mock service to raise exception
        mock_service.ignore_issue.side_effect = Exception("Permission denied")

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "SEO001",
            "affected_file": "pages/home.yaml",
            "field_path": None,
            "reason": "Test",
        }
        response = client.post("/api/precompiler/ignore", json=request_data)

        # Verify error response
        assert response.status_code == 500
        assert "Failed to ignore issue" in response.json()["detail"]


# =============================================================================
# FORWARD TO AI ENDPOINT TESTS
# =============================================================================


class TestForwardToAIEndpoint:
    """Tests for POST /api/precompiler/forward-ai endpoint."""

    def test_forward_to_ai_success(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test successfully forwarding issue to AI."""
        # Configure mock service
        mock_service.forward_to_ai.return_value = {
            "success": True,
            "guidance": "Analysis of REF001 issue:\n\nThe author reference is missing...",
            "suggested_actions": [
                "Create the missing author page",
                "Remove the author reference",
                "Use a default author",
            ],
            "error": None,
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/blog-colllection/post-1.yaml",
            "message": "Missing author reference 'john-doe'",
            "field_path": "author",
            "user_context": "This is a guest author, not in our database",
        }
        response = client.post("/api/precompiler/forward-ai", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Analysis" in data["guidance"]
        assert len(data["suggested_actions"]) == 3
        assert "Create the missing author page" in data["suggested_actions"]

        # Verify service was called
        mock_service.forward_to_ai.assert_called_once_with(
            project_id="test-project",
            rule_id="REF001",
            affected_file="pages/blog-colllection/post-1.yaml",
            message="Missing author reference 'john-doe'",
            field_path="author",
            user_context="This is a guest author, not in our database",
        )

    def test_forward_to_ai_without_user_context(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test forwarding to AI without user context."""
        # Configure mock service
        mock_service.forward_to_ai.return_value = {
            "success": True,
            "guidance": "Analysis of the issue...",
            "suggested_actions": ["Action 1", "Action 2"],
            "error": None,
        }

        # Make request without user_context
        request_data = {
            "project_id": "test-project",
            "rule_id": "SEO001",
            "affected_file": "pages/home.yaml",
            "message": "Missing meta description",
            "field_path": "meta_description",
            "user_context": None,
        }
        response = client.post("/api/precompiler/forward-ai", json=request_data)

        # Verify response
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        # Verify service was called with None for user_context
        mock_service.forward_to_ai.assert_called_once()
        call_args = mock_service.forward_to_ai.call_args
        assert call_args.kwargs["user_context"] is None

    def test_forward_to_ai_failure(self, client: TestClient, mock_service: MagicMock) -> None:
        """Test AI forwarding with service failure."""
        # Configure mock service to return error
        mock_service.forward_to_ai.return_value = {
            "success": False,
            "guidance": None,
            "suggested_actions": [],
            "error": "AI service unavailable",
        }

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/test.yaml",
            "message": "Test issue",
            "field_path": None,
            "user_context": None,
        }
        response = client.post("/api/precompiler/forward-ai", json=request_data)

        # Verify error response
        assert response.status_code == 500
        assert "AI service unavailable" in response.json()["detail"]

    def test_forward_to_ai_internal_error(
        self, client: TestClient, mock_service: MagicMock
    ) -> None:
        """Test forward-ai with internal service error."""
        # Configure mock service to raise exception
        mock_service.forward_to_ai.side_effect = Exception("Network timeout")

        # Make request
        request_data = {
            "project_id": "test-project",
            "rule_id": "REF001",
            "affected_file": "pages/test.yaml",
            "message": "Test issue",
            "field_path": None,
            "user_context": None,
        }
        response = client.post("/api/precompiler/forward-ai", json=request_data)

        # Verify error response
        assert response.status_code == 500
        assert "AI analysis failed" in response.json()["detail"]


# =============================================================================
# SERVICE INITIALIZATION TESTS
# =============================================================================


class TestServiceInitialization:
    """Tests for service initialization and dependency management."""

    def test_get_service_not_initialized(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """Test get_service raises error when not initialized."""
        # Patch _service to None
        import editor.backend.routes.precompiler as routes_module

        monkeypatch.setattr(routes_module, "_service", None)

        # Should raise RuntimeError
        with pytest.raises(RuntimeError, match="not initialized"):
            from editor.backend.routes.precompiler import get_service

            get_service()

    def test_init_precompiler_service(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Test service initialization."""
        import editor.backend.routes.precompiler as routes_module

        # Initialize service
        routes_module.init_precompiler_service(tmp_path)

        # Verify service was set
        assert routes_module._service is not None
        assert routes_module._service.project_root == tmp_path
