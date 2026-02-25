#!/usr/bin/env python3
"""Integration tests for precompiler Dashboard Feedback UI workflow.

Tests the complete end-to-end workflow from API request to file operations,
ensuring all components work together correctly.

Test Coverage:
    - Full analysis → accept-fix → re-analyze workflow
    - Full analysis → ignore → re-analyze workflow
    - Full analysis → forward-ai workflow
    - Multi-issue correction scenarios
    - Error recovery and rollback scenarios
    - File backup and restoration

Architecture:
    Uses real components (DetectionEngine, CorrectionEngine, PrecompilerService)
    with actual file I/O on temporary filesystem. Simulates complete user
    workflows through the API.
"""

import json
from pathlib import Path

import pytest
import yaml
from fastapi import FastAPI
from fastapi.testclient import TestClient

from editor.backend.routes.precompiler import init_precompiler_service, router


@pytest.fixture
def temp_project_root(tmp_path: Path) -> Path:
    """Create comprehensive temporary project structure.

    Args:
        tmp_path: Pytest temporary directory

    Returns:
        Path to temporary project root with complete test project
    """
    # Create directory structure
    config_dir = tmp_path / "config" / "test-project"
    pages_dir = config_dir / "pages"
    pages_dir.mkdir(parents=True)

    # Create site config
    site_config = {
        "languages": ["en"],
        "default_language": "en",
        "site_name": {"en": "Test Site"},
    }
    with open(config_dir / "site_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(site_config, f)

    # Create home page (valid)
    home_page = {
        "page_id": "home",
        "title": {"en": "Home"},
        "slug": {"en": "home"},
        "meta_title": {"en": "Home - Test Site"},
        "meta_description": {
            "en": "This is the home page with a valid meta description that is long enough to pass SEO requirements."
        },
    }
    with open(pages_dir / "home.yaml", "w", encoding="utf-8") as f:
        yaml.dump(home_page, f)

    # Create blog collection definition
    blog_page = {
        "page_id": "blog",
        "collection_type": "blog",
        "title": {"en": "Blog"},
        "slug": {"en": "blog"},
    }
    with open(pages_dir / "blog.yaml", "w", encoding="utf-8") as f:
        yaml.dump(blog_page, f)

    # Create blog collection directory
    blog_collection_dir = pages_dir / "blog-colllection"
    blog_collection_dir.mkdir()

    # Create authors collection definition
    authors_page = {
        "page_id": "authors",
        "collection_type": "authors",
        "title": {"en": "Authors"},
        "slug": {"en": "authors"},
    }
    with open(pages_dir / "authors.yaml", "w", encoding="utf-8") as f:
        yaml.dump(authors_page, f)

    # Create authors collection directory
    authors_collection_dir = pages_dir / "authors-colllection"
    authors_collection_dir.mkdir()

    # Create blog post with missing author reference (will trigger REF001)
    blog_post = {
        "page_id": "post-1",
        "title": {"en": "Test Blog Post"},
        "slug": {"en": "test-blog-post"},
        "author": "john-doe",  # Missing author reference
        "content": {"en": "This is test content"},
    }
    with open(blog_collection_dir / "post-1.yaml", "w", encoding="utf-8") as f:
        yaml.dump(blog_post, f)

    # Create .astroforge directory
    astroforge_dir = tmp_path / ".astroforge"
    astroforge_dir.mkdir()

    return tmp_path


@pytest.fixture
def app(temp_project_root: Path) -> FastAPI:
    """Create FastAPI test application with initialized service.

    Args:
        temp_project_root: Temporary project root fixture

    Returns:
        FastAPI app with precompiler router and service initialized
    """
    test_app = FastAPI()
    test_app.include_router(router)

    # Initialize the service with temp project root
    init_precompiler_service(temp_project_root)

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


# =============================================================================
# END-TO-END WORKFLOW TESTS
# =============================================================================


class TestCompleteWorkflow:
    """Tests for complete end-to-end workflows."""

    def test_analyze_accept_fix_verify_workflow(
        self, client: TestClient, temp_project_root: Path
    ) -> None:
        """Test complete workflow: analyze → accept fix → verify correction."""
        # STEP 1: Analyze project
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})
        assert response.status_code == 200
        data = response.json()

        # Verify issues found
        assert data["success"] is True
        assert data["total_issues"] > 0

        # Find the missing author reference issue (REF001)
        ref_issue = None
        for issue in data["issues"]:
            if issue["rule_id"] == "REF001" and "john-doe" in issue["message"]:
                ref_issue = issue
                break

        assert ref_issue is not None, "Should find REF001 issue for missing author"
        assert ref_issue["has_correction"] is True
        assert ref_issue["correction_action"] == "create_file"
        assert "authors-colllection" in ref_issue["correction_target_file"]

        # STEP 2: Accept the correction
        accept_response = client.post(
            "/api/precompiler/accept-fix",
            json={
                "project_id": "test-project",
                "rule_id": ref_issue["rule_id"],
                "affected_file": ref_issue["affected_file"],
                "correction_target_file": ref_issue["correction_target_file"],
                "correction_action": ref_issue["correction_action"],
                "correction_content": "page_id: john-doe\ntitle:\n  en: John Doe\nslug:\n  en: john-doe",
            },
        )
        assert accept_response.status_code == 200
        accept_data = accept_response.json()

        # Verify fix was applied
        assert accept_data["success"] is True
        assert "created" in accept_data["message"].lower()

        # Verify file was actually created
        created_file_path = (
            temp_project_root / "config" / "test-project" / ref_issue["correction_target_file"]
        )
        assert created_file_path.exists()

        # STEP 3: Re-analyze to verify issue is resolved
        verify_response = client.post(
            "/api/precompiler/analyze", json={"project_id": "test-project"}
        )
        assert verify_response.status_code == 200
        verify_data = verify_response.json()

        # Verify the REF001 issue for john-doe in post-1.yaml is resolved
        # (there may be other john-doe references in other files)
        ref_issues_after = [
            issue
            for issue in verify_data["issues"]
            if issue["rule_id"] == "REF001"
            and "john-doe" in issue["message"]
            and "post-1.yaml" in issue["affected_file"]
        ]
        assert len(ref_issues_after) == 0, "REF001 issue in post-1.yaml should be resolved"

    def test_analyze_ignore_verify_workflow(
        self, client: TestClient, temp_project_root: Path
    ) -> None:
        """Test complete workflow: analyze → ignore issue → verify filtering."""
        # STEP 1: Analyze project
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})
        assert response.status_code == 200
        data = response.json()
        initial_issue_count = data["total_issues"]
        assert initial_issue_count > 0

        # Pick first issue to ignore
        first_issue = data["issues"][0]

        # STEP 2: Ignore the issue
        ignore_response = client.post(
            "/api/precompiler/ignore",
            json={
                "project_id": "test-project",
                "rule_id": first_issue["rule_id"],
                "affected_file": first_issue["affected_file"],
                "field_path": first_issue.get("field_path"),
                "reason": "Intentional for testing",
            },
        )
        assert ignore_response.status_code == 200
        ignore_data = ignore_response.json()

        # Verify ignore was recorded
        assert ignore_data["success"] is True
        assert "ignored-issues.json" in ignore_data["ignored_issues_file"]

        # Verify ignored-issues.json was created
        ignored_file = temp_project_root / ".astroforge" / "ignored-issues.json"
        assert ignored_file.exists()

        # Verify content
        with open(ignored_file, encoding="utf-8") as f:
            ignored_data_file = json.load(f)
        assert "test-project" in ignored_data_file
        assert len(ignored_data_file["test-project"]) == 1

        # STEP 3: Re-analyze to verify issue is filtered
        verify_response = client.post(
            "/api/precompiler/analyze", json={"project_id": "test-project"}
        )
        assert verify_response.status_code == 200
        verify_data = verify_response.json()

        # Verify issue count decreased by 1
        assert verify_data["total_issues"] == initial_issue_count - 1

        # Verify the ignored issue is not in results
        ignored_issue_found = any(
            issue["rule_id"] == first_issue["rule_id"]
            and issue["affected_file"] == first_issue["affected_file"]
            and issue.get("field_path") == first_issue.get("field_path")
            for issue in verify_data["issues"]
        )
        assert not ignored_issue_found, "Ignored issue should be filtered out"

    def test_analyze_forward_ai_workflow(self, client: TestClient, temp_project_root: Path) -> None:
        """Test complete workflow: analyze → forward to AI for guidance."""
        # STEP 1: Analyze project
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})
        assert response.status_code == 200
        data = response.json()
        assert data["total_issues"] > 0

        # Pick first issue
        first_issue = data["issues"][0]

        # STEP 2: Forward to AI
        ai_response = client.post(
            "/api/precompiler/forward-ai",
            json={
                "project_id": "test-project",
                "rule_id": first_issue["rule_id"],
                "affected_file": first_issue["affected_file"],
                "message": first_issue["message"],
                "field_path": first_issue.get("field_path"),
                "user_context": "I need help understanding this issue",
            },
        )
        assert ai_response.status_code == 200
        ai_data = ai_response.json()

        # Verify AI guidance
        assert ai_data["success"] is True
        assert ai_data["guidance"] is not None
        assert len(ai_data["suggested_actions"]) > 0

        # Verify guidance contains issue information
        assert first_issue["rule_id"] in ai_data["guidance"]
        assert first_issue["affected_file"] in ai_data["guidance"]


# =============================================================================
# MULTI-ISSUE SCENARIOS
# =============================================================================


class TestMultiIssueScenarios:
    """Tests for handling multiple issues and corrections."""

    def test_apply_multiple_corrections_sequentially(
        self, client: TestClient, temp_project_root: Path
    ) -> None:
        """Test applying multiple corrections one after another."""
        # Analyze to find all issues
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})
        assert response.status_code == 200
        data = response.json()

        # Find all issues with corrections
        issues_with_corrections = [issue for issue in data["issues"] if issue["has_correction"]]

        if len(issues_with_corrections) == 0:
            pytest.skip("No issues with corrections found in test project")

        corrections_applied = 0

        # Apply each correction
        for issue in issues_with_corrections[:3]:  # Apply first 3
            accept_response = client.post(
                "/api/precompiler/accept-fix",
                json={
                    "project_id": "test-project",
                    "rule_id": issue["rule_id"],
                    "affected_file": issue["affected_file"],
                    "correction_target_file": issue["correction_target_file"],
                    "correction_action": issue["correction_action"],
                    "correction_content": f"# Auto-generated correction\npage_id: auto-{corrections_applied}",
                },
            )

            if accept_response.status_code == 200:
                corrections_applied += 1

        # Verify at least one correction was applied
        assert corrections_applied > 0

        # Re-analyze - issue count may increase, decrease, or stay the same
        # because applying corrections can create new files that trigger other rules
        verify_response = client.post(
            "/api/precompiler/analyze", json={"project_id": "test-project"}
        )
        assert verify_response.status_code == 200
        verify_data = verify_response.json()

        # Just verify re-analysis works (issue count can change in either direction)
        assert verify_data["success"] is True

    def test_ignore_multiple_issues(self, client: TestClient, temp_project_root: Path) -> None:
        """Test ignoring multiple different issues."""
        # Analyze to find all issues
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})
        assert response.status_code == 200
        data = response.json()
        initial_count = data["total_issues"]

        if initial_count < 2:
            pytest.skip("Need at least 2 issues for this test")

        # Ignore first two unique issues
        issues_to_ignore = data["issues"][:2]

        for issue in issues_to_ignore:
            ignore_response = client.post(
                "/api/precompiler/ignore",
                json={
                    "project_id": "test-project",
                    "rule_id": issue["rule_id"],
                    "affected_file": issue["affected_file"],
                    "field_path": issue.get("field_path"),
                    "reason": f"Ignoring {issue['rule_id']} for testing",
                },
            )
            assert ignore_response.status_code == 200

        # Verify all ignores were recorded
        ignored_file = temp_project_root / ".astroforge" / "ignored-issues.json"
        with open(ignored_file, encoding="utf-8") as f:
            ignored_data = json.load(f)
        assert len(ignored_data["test-project"]) == 2

        # Re-analyze
        verify_response = client.post(
            "/api/precompiler/analyze", json={"project_id": "test-project"}
        )
        assert verify_response.status_code == 200
        verify_data = verify_response.json()

        # Issue count should have decreased by 2
        assert verify_data["total_issues"] == initial_count - 2


# =============================================================================
# ERROR HANDLING AND RECOVERY
# =============================================================================


class TestErrorHandlingAndRecovery:
    """Tests for error scenarios and recovery mechanisms."""

    def test_accept_fix_with_duplicate_file(
        self, client: TestClient, temp_project_root: Path
    ) -> None:
        """Test accepting a fix when target file already exists."""
        # Create a file that will conflict
        conflict_file = (
            temp_project_root
            / "config"
            / "test-project"
            / "pages"
            / "authors-colllection"
            / "existing-author.yaml"
        )
        conflict_file.parent.mkdir(parents=True, exist_ok=True)
        with open(conflict_file, "w", encoding="utf-8") as f:
            f.write("page_id: existing-author\ntitle:\n  en: Existing Author")

        # Try to create the same file via accept-fix
        response = client.post(
            "/api/precompiler/accept-fix",
            json={
                "project_id": "test-project",
                "rule_id": "TEST001",
                "affected_file": "pages/test.yaml",
                "correction_target_file": "pages/authors-colllection/existing-author.yaml",
                "correction_action": "create_file",
                "correction_content": "page_id: existing-author\ntitle:\n  en: New Author",
            },
        )

        # Should fail with 400 error
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"].lower()

        # Verify original file unchanged
        with open(conflict_file, encoding="utf-8") as f:
            content = f.read()
        assert "Existing Author" in content
        assert "New Author" not in content

    def test_modify_nonexistent_file(self, client: TestClient, temp_project_root: Path) -> None:
        """Test modifying a file that doesn't exist."""
        response = client.post(
            "/api/precompiler/accept-fix",
            json={
                "project_id": "test-project",
                "rule_id": "TEST001",
                "affected_file": "pages/test.yaml",
                "correction_target_file": "pages/nonexistent.yaml",
                "correction_action": "modify_file",
                "correction_content": "new content",
            },
        )

        # Should fail with 400 error
        assert response.status_code == 400
        detail = response.json()["detail"].lower()
        assert "does not exist" in detail or "not found" in detail

    def test_backup_creation_on_modify(self, client: TestClient, temp_project_root: Path) -> None:
        """Test that backup is created when modifying files."""
        # Create file to modify
        target_file = temp_project_root / "config" / "test-project" / "pages" / "home.yaml"
        original_content = "page_id: home\ntitle:\n  en: Original Home"
        with open(target_file, "w", encoding="utf-8") as f:
            f.write(original_content)

        # Modify file
        response = client.post(
            "/api/precompiler/accept-fix",
            json={
                "project_id": "test-project",
                "rule_id": "UPDATE001",
                "affected_file": "pages/home.yaml",
                "correction_target_file": "pages/home.yaml",
                "correction_action": "modify_file",
                "correction_content": "page_id: home\ntitle:\n  en: Modified Home",
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Verify backup was created
        assert data["backup_path"] is not None
        backup_file = temp_project_root / "config" / "test-project" / data["backup_path"]
        assert backup_file.exists()

        # Verify backup contains original content
        with open(backup_file, encoding="utf-8") as f:
            backup_content = f.read()
        assert backup_content == original_content

        # Verify file was modified
        with open(target_file, encoding="utf-8") as f:
            new_content = f.read()
        assert "Modified Home" in new_content

    def test_backup_creation_on_delete(self, client: TestClient, temp_project_root: Path) -> None:
        """Test that backup is created when deleting files."""
        # Create file to delete
        target_file = temp_project_root / "config" / "test-project" / "pages" / "to-delete.yaml"
        original_content = "page_id: to-delete\ntitle:\n  en: To Delete"
        target_file.parent.mkdir(parents=True, exist_ok=True)
        with open(target_file, "w", encoding="utf-8") as f:
            f.write(original_content)

        # Delete file
        response = client.post(
            "/api/precompiler/accept-fix",
            json={
                "project_id": "test-project",
                "rule_id": "DELETE001",
                "affected_file": "pages/to-delete.yaml",
                "correction_target_file": "pages/to-delete.yaml",
                "correction_action": "delete_file",
                "correction_content": None,
            },
        )

        assert response.status_code == 200
        data = response.json()

        # Verify backup was created
        assert data["backup_path"] is not None
        assert "_deleted" in data["backup_path"]

        backup_file = temp_project_root / "config" / "test-project" / data["backup_path"]
        assert backup_file.exists()

        # Verify backup contains original content
        with open(backup_file, encoding="utf-8") as f:
            backup_content = f.read()
        assert backup_content == original_content

        # Verify file was deleted
        assert not target_file.exists()


# =============================================================================
# EDGE CASES AND BOUNDARY CONDITIONS
# =============================================================================


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_analyze_empty_project(self, client: TestClient, tmp_path: Path) -> None:
        """Test analyzing a project with no pages."""
        # Create empty project
        empty_project = tmp_path / "config" / "empty-project"
        pages_dir = empty_project / "pages"
        pages_dir.mkdir(parents=True)

        # Create minimal site config
        site_config = {"languages": ["en"]}
        with open(empty_project / "site_config.yaml", "w", encoding="utf-8") as f:
            yaml.dump(site_config, f)

        # Re-initialize service with new project root
        from editor.backend.routes.precompiler import init_precompiler_service

        init_precompiler_service(tmp_path)

        # Analyze empty project
        response = client.post("/api/precompiler/analyze", json={"project_id": "empty-project"})

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["total_issues"] == 0

    def test_ignore_same_issue_twice(self, client: TestClient, temp_project_root: Path) -> None:
        """Test ignoring the same issue twice (should fail second time)."""
        # Analyze to get an issue
        response = client.post("/api/precompiler/analyze", json={"project_id": "test-project"})
        assert response.status_code == 200
        data = response.json()
        assert data["total_issues"] > 0

        issue = data["issues"][0]

        # Ignore first time (should succeed)
        response1 = client.post(
            "/api/precompiler/ignore",
            json={
                "project_id": "test-project",
                "rule_id": issue["rule_id"],
                "affected_file": issue["affected_file"],
                "field_path": issue.get("field_path"),
                "reason": "First ignore",
            },
        )
        assert response1.status_code == 200

        # Ignore second time (should fail)
        response2 = client.post(
            "/api/precompiler/ignore",
            json={
                "project_id": "test-project",
                "rule_id": issue["rule_id"],
                "affected_file": issue["affected_file"],
                "field_path": issue.get("field_path"),
                "reason": "Second ignore",
            },
        )
        assert response2.status_code == 400
        detail = response2.json()["detail"].lower()
        assert "duplicate" in detail or "already ignored" in detail

    def test_analyze_invalid_project(self, client: TestClient) -> None:
        """Test analyzing a project that doesn't exist."""
        response = client.post(
            "/api/precompiler/analyze", json={"project_id": "nonexistent-project"}
        )

        # Should return 404
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
