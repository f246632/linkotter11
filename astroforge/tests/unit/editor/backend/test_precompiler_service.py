#!/usr/bin/env python3
"""Unit tests for PrecompilerService business logic.

Tests the service layer that coordinates between Detection Engine,
Correction Engine, and file operations. Ensures proper business logic
flow and error handling.

Test Coverage:
    - analyze_project() - Project analysis with issue detection and corrections
    - accept_fix() - File operations (create/modify/delete) with backups
    - ignore_issue() - Persist issue ignores to JSON file
    - forward_to_ai() - Generate AI guidance prompts
    - Ignored issues filtering
    - Error handling and recovery

Architecture:
    Mocks DetectionEngine, CorrectionEngine, and file I/O to test service
    logic in isolation.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import yaml

from editor.backend.services.precompiler_service import PrecompilerService
from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.rules.base import Issue


@pytest.fixture
def temp_project_root(tmp_path: Path) -> Path:
    """Create temporary project structure.

    Args:
        tmp_path: Pytest temporary directory

    Returns:
        Path to temporary project root
    """
    # Create directory structure
    config_dir = tmp_path / "config" / "test-project"
    pages_dir = config_dir / "pages"
    pages_dir.mkdir(parents=True)

    # Create sample site_config.yaml
    site_config = {"languages": ["en", "de"], "default_language": "en"}
    with open(config_dir / "site_config.yaml", "w", encoding="utf-8") as f:
        yaml.dump(site_config, f)

    # Create sample page files
    home_page = {
        "page_id": "home",
        "title": {"en": "Home", "de": "Startseite"},
        "slug": {"en": "home", "de": "startseite"},
    }
    with open(pages_dir / "home.yaml", "w", encoding="utf-8") as f:
        yaml.dump(home_page, f)

    # Create .astroforge directory
    astroforge_dir = tmp_path / ".astroforge"
    astroforge_dir.mkdir()

    return tmp_path


@pytest.fixture
def service(temp_project_root: Path) -> PrecompilerService:
    """Create PrecompilerService instance.

    Args:
        temp_project_root: Temporary project root fixture

    Returns:
        PrecompilerService configured with temp project root
    """
    return PrecompilerService(project_root=temp_project_root)


# =============================================================================
# ANALYZE PROJECT TESTS
# =============================================================================


class TestAnalyzeProject:
    """Tests for analyze_project() method."""

    @patch("editor.backend.services.precompiler_service.DetectionEngine")
    @patch("editor.backend.services.precompiler_service.CorrectionEngine")
    def test_analyze_success_with_issues(
        self,
        mock_correction_engine_class: MagicMock,
        mock_detection_engine_class: MagicMock,
        service: PrecompilerService,
    ) -> None:
        """Test successful analysis with issues and corrections."""
        # Create mock issues
        issue1 = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Missing author reference 'john-doe'",
            affected_file="pages/blog-colllection/post-1.yaml",
            field_path="author",
        )
        issue2 = Issue(
            severity="WARNING",
            category="SEO",
            rule_id="SEO001",
            message="Missing meta description",
            affected_file="pages/home.yaml",
            field_path="meta_description",
        )

        # Configure mock detection engine
        mock_detection_engine = MagicMock()
        mock_detection_engine.run.return_value = [issue1, issue2]
        mock_detection_engine.get_summary.return_value = {
            "total": 2,
            "by_severity": {"ERROR": 1, "WARNING": 1},
            "by_category": {"References": 1, "SEO": 1},
        }
        mock_detection_engine_class.return_value = mock_detection_engine

        # Create mock correction
        correction1 = Correction(
            issue=issue1,
            action="create_file",
            target_file="pages/authors-colllection/john-doe.yaml",
            new_content="page_id: john-doe\ntitle:\n  en: John Doe",
            old_content=None,
            diff="+page_id: john-doe\n+title:\n+  en: John Doe",
            preview="Create missing author page 'john-doe'",
            safety="safe",
            rationale="Referenced author 'john-doe' does not exist",
        )

        # Configure mock correction engine
        mock_correction_engine = MagicMock()
        mock_correction_engine.propose_correction.side_effect = [correction1, None]
        mock_correction_engine_class.return_value = mock_correction_engine

        # Run analysis
        result = service.analyze_project("test-project")

        # Verify result structure
        assert result["success"] is True
        assert result["project_id"] == "test-project"
        assert result["total_issues"] == 2
        assert len(result["issues"]) == 2
        assert result["error"] is None

        # Verify first issue with correction
        issue1_data = result["issues"][0]
        assert issue1_data["severity"] == "ERROR"
        assert issue1_data["rule_id"] == "REF001"
        assert issue1_data["has_correction"] is True
        assert issue1_data["correction_preview"] == "Create missing author page 'john-doe'"
        assert issue1_data["correction_action"] == "create_file"

        # Verify second issue without correction
        issue2_data = result["issues"][1]
        assert issue2_data["severity"] == "WARNING"
        assert issue2_data["rule_id"] == "SEO001"
        assert issue2_data["has_correction"] is False
        assert issue2_data.get("correction_preview") is None

        # Verify summary
        assert result["summary"]["by_severity"]["ERROR"] == 1
        assert result["summary"]["by_category"]["References"] == 1

        # Verify engines were instantiated
        mock_detection_engine_class.assert_called_once()
        mock_correction_engine_class.assert_called_once()

    @patch("editor.backend.services.precompiler_service.DetectionEngine")
    def test_analyze_success_no_issues(
        self, mock_detection_engine_class: MagicMock, service: PrecompilerService
    ) -> None:
        """Test successful analysis with no issues found."""
        # Configure mock detection engine
        mock_detection_engine = MagicMock()
        mock_detection_engine.run.return_value = []
        mock_detection_engine.get_summary.return_value = {
            "total": 0,
            "by_severity": {},
            "by_category": {},
        }
        mock_detection_engine_class.return_value = mock_detection_engine

        # Run analysis
        result = service.analyze_project("test-project")

        # Verify result
        assert result["success"] is True
        assert result["total_issues"] == 0
        assert len(result["issues"]) == 0

    def test_analyze_project_not_found(self, service: PrecompilerService) -> None:
        """Test analysis with non-existent project."""
        # Run analysis on non-existent project - should raise FileNotFoundError
        with pytest.raises(FileNotFoundError, match="not found"):
            service.analyze_project("nonexistent-project")

    @patch("editor.backend.services.precompiler_service.DetectionEngine")
    def test_analyze_filters_ignored_issues(
        self, mock_detection_engine_class: MagicMock, service: PrecompilerService
    ) -> None:
        """Test that ignored issues are filtered out."""
        # Create issues
        issue1 = Issue(
            severity="ERROR",
            category="References",
            rule_id="REF001",
            message="Missing reference",
            affected_file="pages/test.yaml",
            field_path="author",
        )
        issue2 = Issue(
            severity="WARNING",
            category="SEO",
            rule_id="SEO001",
            message="Missing meta",
            affected_file="pages/home.yaml",
            field_path="meta_description",
        )

        # Configure mock detection engine
        mock_detection_engine = MagicMock()
        mock_detection_engine.run.return_value = [issue1, issue2]
        mock_detection_engine.get_summary.return_value = {
            "total": 1,
            "by_severity": {"WARNING": 1},
            "by_category": {"SEO": 1},
        }
        mock_detection_engine_class.return_value = mock_detection_engine

        # Add issue1 to ignore list
        ignored_issues = {
            "test-project": [
                {
                    "rule_id": "REF001",
                    "affected_file": "pages/test.yaml",
                    "field_path": "author",
                    "reason": "Intentional",
                }
            ]
        }
        service._save_ignored_issues(ignored_issues)

        # Run analysis
        result = service.analyze_project("test-project")

        # Verify only issue2 is returned (issue1 was filtered)
        assert result["success"] is True
        assert result["total_issues"] == 1
        assert result["issues"][0]["rule_id"] == "SEO001"

    @patch("editor.backend.services.precompiler_service.DetectionEngine")
    def test_analyze_handles_detection_engine_error(
        self, mock_detection_engine_class: MagicMock, service: PrecompilerService
    ) -> None:
        """Test analysis handles detection engine errors gracefully."""
        # Configure mock to raise exception
        mock_detection_engine = MagicMock()
        mock_detection_engine.run.side_effect = Exception("Engine crashed")
        mock_detection_engine_class.return_value = mock_detection_engine

        # Run analysis
        result = service.analyze_project("test-project")

        # Verify error is caught and returned
        assert result["success"] is False
        assert result["total_issues"] == 0
        assert "Engine crashed" in result["error"]


# =============================================================================
# ACCEPT FIX TESTS
# =============================================================================


class TestAcceptFix:
    """Tests for accept_fix() method."""

    def test_accept_fix_create_file_success(self, service: PrecompilerService) -> None:
        """Test successful file creation."""
        # Define file to create
        target_file = "pages/authors-colllection/john-doe.yaml"
        content = "page_id: john-doe\ntitle:\n  en: John Doe"

        # Apply fix
        result = service.accept_fix(
            project_id="test-project",
            rule_id="REF001",
            affected_file="pages/blog.yaml",
            correction_target_file=target_file,
            correction_action="create_file",
            correction_content=content,
        )

        # Verify result
        assert result["success"] is True
        assert "created" in result["message"].lower()
        assert result["applied_file"] == target_file
        assert result["backup_path"] is None

        # Verify file was created
        file_path = service.project_root / "config" / "test-project" / target_file
        assert file_path.exists()
        with open(file_path, encoding="utf-8") as f:
            assert f.read() == content

    def test_accept_fix_create_file_already_exists(self, service: PrecompilerService) -> None:
        """Test create_file when file already exists."""
        # Create the file first
        target_file = "pages/existing.yaml"
        file_path = service.project_root / "config" / "test-project" / "pages" / "existing.yaml"
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("existing content")

        # Try to create it again
        result = service.accept_fix(
            project_id="test-project",
            rule_id="TEST001",
            affected_file="pages/test.yaml",
            correction_target_file=target_file,
            correction_action="create_file",
            correction_content="new content",
        )

        # Verify error
        assert result["success"] is False
        assert "already exists" in result["message"].lower()
        assert result["error"] == "File already exists"

    def test_accept_fix_create_file_no_content(self, service: PrecompilerService) -> None:
        """Test create_file without content."""
        result = service.accept_fix(
            project_id="test-project",
            rule_id="TEST001",
            affected_file="pages/test.yaml",
            correction_target_file="pages/new.yaml",
            correction_action="create_file",
            correction_content=None,
        )

        # Verify error
        assert result["success"] is False
        assert "No content provided" in result["message"]

    def test_accept_fix_modify_file_success(self, service: PrecompilerService) -> None:
        """Test successful file modification with backup."""
        # Create file to modify
        target_file = "pages/home.yaml"
        file_path = service.project_root / "config" / "test-project" / target_file
        original_content = "page_id: home\ntitle:\n  en: Home"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(original_content)

        # Modify file
        new_content = "page_id: home\ntitle:\n  en: Updated Home"
        result = service.accept_fix(
            project_id="test-project",
            rule_id="UPDATE001",
            affected_file=target_file,
            correction_target_file=target_file,
            correction_action="modify_file",
            correction_content=new_content,
        )

        # Verify result
        assert result["success"] is True
        assert "modified" in result["message"].lower()
        assert result["applied_file"] == target_file
        assert result["backup_path"] is not None
        assert ".backups" in result["backup_path"]

        # Verify file was modified
        with open(file_path, encoding="utf-8") as f:
            assert f.read() == new_content

        # Verify backup was created
        backup_path = service.project_root / "config" / "test-project" / result["backup_path"]
        assert backup_path.exists()
        with open(backup_path, encoding="utf-8") as f:
            assert f.read() == original_content

    def test_accept_fix_modify_file_not_found(self, service: PrecompilerService) -> None:
        """Test modify_file when file doesn't exist."""
        result = service.accept_fix(
            project_id="test-project",
            rule_id="TEST001",
            affected_file="pages/missing.yaml",
            correction_target_file="pages/missing.yaml",
            correction_action="modify_file",
            correction_content="new content",
        )

        # Verify error
        assert result["success"] is False
        assert "does not exist" in result["message"].lower()
        assert result["error"] == "File not found"

    def test_accept_fix_delete_file_success(self, service: PrecompilerService) -> None:
        """Test successful file deletion with backup."""
        # Create file to delete
        target_file = "pages/to-delete.yaml"
        file_path = service.project_root / "config" / "test-project" / "pages" / "to-delete.yaml"
        original_content = "page_id: to-delete"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(original_content)

        # Delete file
        result = service.accept_fix(
            project_id="test-project",
            rule_id="DELETE001",
            affected_file=target_file,
            correction_target_file=target_file,
            correction_action="delete_file",
            correction_content=None,
        )

        # Verify result
        assert result["success"] is True
        assert "deleted" in result["message"].lower()
        assert result["applied_file"] == target_file
        assert result["backup_path"] is not None
        assert "_deleted" in result["backup_path"]

        # Verify file was deleted
        assert not file_path.exists()

        # Verify backup was created
        backup_path = service.project_root / "config" / "test-project" / result["backup_path"]
        assert backup_path.exists()
        with open(backup_path, encoding="utf-8") as f:
            assert f.read() == original_content

    def test_accept_fix_invalid_action(self, service: PrecompilerService) -> None:
        """Test accept_fix with invalid action."""
        result = service.accept_fix(
            project_id="test-project",
            rule_id="TEST001",
            affected_file="pages/test.yaml",
            correction_target_file="pages/test.yaml",
            correction_action="invalid_action",  # Testing error handling with invalid action type
            correction_content="content",
        )

        # Verify error
        assert result["success"] is False
        assert "Unknown action" in result["message"]


# =============================================================================
# IGNORE ISSUE TESTS
# =============================================================================


class TestIgnoreIssue:
    """Tests for ignore_issue() method."""

    def test_ignore_issue_success(self, service: PrecompilerService) -> None:
        """Test successfully ignoring an issue."""
        # Ignore issue
        result = service.ignore_issue(
            project_id="test-project",
            rule_id="SEO001",
            affected_file="pages/home.yaml",
            field_path="meta_description",
            reason="Intentionally left blank",
        )

        # Verify result
        assert result["success"] is True
        assert "ignored" in result["message"].lower()
        assert result["ignored_issues_file"] is not None
        assert "ignored-issues.json" in result["ignored_issues_file"]

        # Verify file was created and contains the ignore pattern
        ignored_issues = service._load_ignored_issues()
        assert "test-project" in ignored_issues
        assert len(ignored_issues["test-project"]) == 1

        pattern = ignored_issues["test-project"][0]
        assert pattern["rule_id"] == "SEO001"
        assert pattern["affected_file"] == "pages/home.yaml"
        assert pattern["field_path"] == "meta_description"
        assert pattern["reason"] == "Intentionally left blank"
        assert "added_at" in pattern

    def test_ignore_issue_multiple_patterns(self, service: PrecompilerService) -> None:
        """Test ignoring multiple issues."""
        # Ignore first issue
        service.ignore_issue(
            project_id="test-project",
            rule_id="SEO001",
            affected_file="pages/home.yaml",
            field_path="meta_description",
            reason="Reason 1",
        )

        # Ignore second issue
        service.ignore_issue(
            project_id="test-project",
            rule_id="REF001",
            affected_file="pages/blog.yaml",
            field_path="author",
            reason="Reason 2",
        )

        # Verify both patterns exist
        ignored_issues = service._load_ignored_issues()
        assert len(ignored_issues["test-project"]) == 2

    def test_ignore_issue_duplicate(self, service: PrecompilerService) -> None:
        """Test ignoring an issue that's already ignored."""
        # Ignore issue first time
        service.ignore_issue(
            project_id="test-project",
            rule_id="SEO001",
            affected_file="pages/home.yaml",
            field_path="meta_description",
            reason="First time",
        )

        # Try to ignore again
        result = service.ignore_issue(
            project_id="test-project",
            rule_id="SEO001",
            affected_file="pages/home.yaml",
            field_path="meta_description",
            reason="Second time",
        )

        # Verify error
        assert result["success"] is False
        assert "already ignored" in result["message"].lower()

    def test_ignore_issue_file_level(self, service: PrecompilerService) -> None:
        """Test ignoring issue at file level (no field_path)."""
        result = service.ignore_issue(
            project_id="test-project",
            rule_id="GLOBAL001",
            affected_file="pages/test.yaml",
            field_path=None,
            reason="Entire file is intentional",
        )

        # Verify result
        assert result["success"] is True

        # Verify pattern has None for field_path
        ignored_issues = service._load_ignored_issues()
        pattern = ignored_issues["test-project"][0]
        assert pattern["field_path"] is None


# =============================================================================
# FORWARD TO AI TESTS
# =============================================================================


class TestForwardToAI:
    """Tests for forward_to_ai() method."""

    def test_forward_to_ai_success(self, service: PrecompilerService) -> None:
        """Test successfully generating AI guidance via Claude daemon."""
        fake_response = "Here is analysis of REF001.\n1. Create the missing author file\n2. Update the reference"
        with patch("editor.backend.services.precompiler_service.claude_daemon") as mock_daemon:
            mock_daemon.generate_config.return_value = fake_response

            result = service.forward_to_ai(
                project_id="test-project",
                rule_id="REF001",
                affected_file="pages/blog-colllection/post-1.yaml",
                message="Missing author reference 'john-doe'",
                field_path="author",
                user_context="This is a guest author",
            )

        # Verify result structure
        assert result["success"] is True
        assert result["guidance"] == fake_response
        assert isinstance(result["suggested_actions"], list)
        assert result["error"] is None

    def test_forward_to_ai_without_context(self, service: PrecompilerService) -> None:
        """Test AI guidance without user context."""
        fake_response = (
            "Analysis of SEO001 in pages/home.yaml.\n- Add meta description\n- Check title length"
        )
        with patch("editor.backend.services.precompiler_service.claude_daemon") as mock_daemon:
            mock_daemon.generate_config.return_value = fake_response

            result = service.forward_to_ai(
                project_id="test-project",
                rule_id="SEO001",
                affected_file="pages/home.yaml",
                message="Missing meta description",
                field_path="meta_description",
                user_context=None,
            )

        # Verify result
        assert result["success"] is True
        assert result["guidance"] == fake_response

    def test_forward_to_ai_daemon_error_returns_failure(self, service: PrecompilerService) -> None:
        """Test that Claude daemon errors are handled gracefully."""
        with patch("editor.backend.services.precompiler_service.claude_daemon") as mock_daemon:
            mock_daemon.generate_config.side_effect = RuntimeError("Claude not ready")

            result = service.forward_to_ai(
                project_id="test-project",
                rule_id="REF001",
                affected_file="pages/test.yaml",
                message="Test issue",
                field_path=None,
                user_context=None,
            )

        # Verify error is captured gracefully
        assert result["success"] is False
        assert result["guidance"] is None
        assert result["suggested_actions"] == []
        assert "Claude not ready" in result["error"]


# =============================================================================
# HELPER METHOD TESTS
# =============================================================================


class TestHelperMethods:
    """Tests for internal helper methods."""

    def test_load_ignored_issues_empty(self, service: PrecompilerService) -> None:
        """Test loading ignored issues when file is empty."""
        ignored = service._load_ignored_issues()
        assert isinstance(ignored, dict)
        assert len(ignored) == 0

    def test_save_and_load_ignored_issues(self, service: PrecompilerService) -> None:
        """Test saving and loading ignored issues."""
        # Save data
        data = {
            "project1": [{"rule_id": "REF001", "affected_file": "test.yaml", "reason": "Test"}],
            "project2": [{"rule_id": "SEO001", "affected_file": "home.yaml", "reason": "Test2"}],
        }
        service._save_ignored_issues(data)

        # Load data
        loaded = service._load_ignored_issues()
        assert loaded == data

    def test_load_ignored_issues_invalid_json(self, service: PrecompilerService) -> None:
        """Test loading ignored issues with invalid JSON."""
        # Write invalid JSON
        with open(service.ignored_issues_file, "w", encoding="utf-8") as f:
            f.write("{invalid json")

        # Should return empty dict
        ignored = service._load_ignored_issues()
        assert isinstance(ignored, dict)
        assert len(ignored) == 0

    def test_is_issue_ignored_exact_match(self, service: PrecompilerService) -> None:
        """Test _is_issue_ignored with exact match."""
        # Add ignore pattern
        service._save_ignored_issues(
            {
                "test-project": [
                    {
                        "rule_id": "REF001",
                        "affected_file": "pages/test.yaml",
                        "field_path": "author",
                    }
                ]
            }
        )

        # Should match
        assert service._is_issue_ignored("test-project", "REF001", "pages/test.yaml", "author")

    def test_is_issue_ignored_file_level(self, service: PrecompilerService) -> None:
        """Test _is_issue_ignored with file-level pattern."""
        # Add file-level ignore (no field_path)
        service._save_ignored_issues(
            {
                "test-project": [
                    {
                        "rule_id": "REF001",
                        "affected_file": "pages/test.yaml",
                        "field_path": None,
                    }
                ]
            }
        )

        # Should match any field in that file
        assert service._is_issue_ignored("test-project", "REF001", "pages/test.yaml", "author")
        assert service._is_issue_ignored("test-project", "REF001", "pages/test.yaml", "title")
        assert service._is_issue_ignored("test-project", "REF001", "pages/test.yaml", None)

    def test_is_issue_ignored_no_match(self, service: PrecompilerService) -> None:
        """Test _is_issue_ignored with no matching pattern."""
        # Add ignore pattern
        service._save_ignored_issues(
            {
                "test-project": [
                    {
                        "rule_id": "REF001",
                        "affected_file": "pages/test.yaml",
                        "field_path": "author",
                    }
                ]
            }
        )

        # Different rule_id
        assert not service._is_issue_ignored("test-project", "SEO001", "pages/test.yaml", "author")

        # Different file
        assert not service._is_issue_ignored("test-project", "REF001", "pages/other.yaml", "author")

        # Different field
        assert not service._is_issue_ignored("test-project", "REF001", "pages/test.yaml", "title")

    def test_load_project_config_success(self, service: PrecompilerService) -> None:
        """Test loading project configuration."""
        config = service._load_project_config("test-project")

        # Verify structure
        assert "pages" in config
        assert "collection_items" in config
        assert "site_config" in config
        assert "config_dir" in config

        # Verify home page loaded
        assert "home" in config["pages"]
        assert config["pages"]["home"]["page_id"] == "home"

        # Verify site config loaded
        assert config["site_config"]["languages"] == ["en", "de"]

    def test_load_project_config_collection_items(self, service: PrecompilerService) -> None:
        """Test loading project config with collection items."""
        # Create collection structure
        blog_collection_dir = (
            service.project_root / "config" / "test-project" / "pages" / "blog-colllection"
        )
        blog_collection_dir.mkdir(parents=True)

        # Create blog collection definition
        blog_page = {
            "page_id": "blog",
            "collection_type": "blog",
            "title": {"en": "Blog"},
        }
        with open(
            service.project_root / "config" / "test-project" / "pages" / "blog.yaml",
            "w",
            encoding="utf-8",
        ) as f:
            yaml.dump(blog_page, f)

        # Create blog post
        post = {"page_id": "post-1", "title": {"en": "Post 1"}}
        with open(blog_collection_dir / "post-1.yaml", "w", encoding="utf-8") as f:
            yaml.dump(post, f)

        # Load config
        config = service._load_project_config("test-project")

        # Verify collection page is in pages
        assert "blog" in config["pages"]

        # Verify collection item is in collection_items
        assert "blog" in config["collection_items"]
        assert len(config["collection_items"]["blog"]) == 1
        assert config["collection_items"]["blog"][0]["page_id"] == "post-1"

    def test_load_project_config_not_found(self, service: PrecompilerService) -> None:
        """Test loading non-existent project."""
        with pytest.raises(FileNotFoundError, match="not found"):
            service._load_project_config("nonexistent-project")
