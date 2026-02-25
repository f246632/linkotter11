"""
Unit tests for ConfigWriter.

Tests cover:
- Single correction application
- Batch correction application
- Backup creation and restoration
- Undo functionality
- History tracking
- Error handling and rollback
"""

from pathlib import Path

import pytest

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.rules.base import Issue
from src_py.precompiler.writer import ConfigWriter


def make_issue(rule_id: str, message: str, affected_file: str) -> Issue:
    """Helper to create test issues."""
    return Issue(
        severity="ERROR",
        category="Test",
        rule_id=rule_id,
        message=message,
        affected_file=affected_file,
    )


def make_correction(
    rule_id: str,
    action: str,
    target_file: str,
    new_content: str | None = None,
    old_content: str | None = None,
) -> Correction:
    """Helper to create test corrections."""
    issue = make_issue(rule_id, f"Test issue {rule_id}", target_file)
    return Correction(
        issue=issue,
        action=action,  # type: ignore
        target_file=target_file,
        new_content=new_content,
        old_content=old_content,
        diff=f"Test diff for {rule_id}",
        preview=f"Test preview for {rule_id}",
        safety="safe",
        rationale=f"Test rationale for {rule_id}",
    )


@pytest.fixture
def temp_config_dir(tmp_path: Path) -> Path:
    """Create temporary config directory."""
    config_dir = tmp_path / "config" / "test-project"
    config_dir.mkdir(parents=True)
    return config_dir


@pytest.fixture
def writer(temp_config_dir: Path) -> ConfigWriter:
    """Create ConfigWriter instance."""
    return ConfigWriter(temp_config_dir)


class TestConfigWriter:
    """Test ConfigWriter functionality."""

    def test_initialization(self, temp_config_dir: Path) -> None:
        """Test ConfigWriter initialization creates necessary directories."""
        writer = ConfigWriter(temp_config_dir)

        assert writer.config_dir == temp_config_dir.resolve()
        assert writer.backup_dir.exists()
        assert writer.history_file.exists()
        assert writer.history_file.read_text() == "[]"

    def test_apply_correction_create_file(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test creating a new file via correction."""
        correction = make_correction(
            rule_id="TEST001",
            action="create_file",
            target_file="pages/new-page.yaml",
            new_content="page_id: new-page\ntitle:\n  en: New Page\n",
        )

        result = writer.apply_correction(correction)

        assert result.success is True
        assert result.backup_id is not None
        assert "pages/new-page.yaml" in result.files_changed

        # Verify file was created
        created_file = temp_config_dir / "pages" / "new-page.yaml"
        assert created_file.exists()
        assert "page_id: new-page" in created_file.read_text()

    def test_apply_correction_modify_file(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test modifying an existing file."""
        # Create initial file
        existing = temp_config_dir / "pages" / "home.yaml"
        existing.parent.mkdir(parents=True, exist_ok=True)
        existing.write_text("page_id: home\ntitle:\n  en: Old Title\n")

        correction = make_correction(
            rule_id="TEST002",
            action="modify_file",
            target_file="pages/home.yaml",
            new_content="page_id: home\ntitle:\n  en: New Title\n",
            old_content="page_id: home\ntitle:\n  en: Old Title\n",
        )

        result = writer.apply_correction(correction)

        assert result.success is True
        assert "New Title" in existing.read_text()

    def test_apply_correction_delete_file(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test deleting a file via correction."""
        # Create file to delete
        to_delete = temp_config_dir / "pages" / "old-page.yaml"
        to_delete.parent.mkdir(parents=True, exist_ok=True)
        to_delete.write_text("page_id: old-page\n")

        correction = make_correction(
            rule_id="TEST003",
            action="delete_file",
            target_file="pages/old-page.yaml",
            old_content="page_id: old-page\n",
        )

        result = writer.apply_correction(correction)

        assert result.success is True
        assert not to_delete.exists()

    def test_apply_correction_rollback_on_error(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test that failed corrections trigger rollback."""
        # Create initial file
        existing = temp_config_dir / "pages" / "test.yaml"
        existing.parent.mkdir(parents=True, exist_ok=True)
        original_content = "page_id: test\n"
        existing.write_text(original_content)

        # Create correction with invalid action (will fail)
        # Use model_construct to bypass Pydantic validation
        issue = make_issue("TEST004", "Test rollback", "pages/test.yaml")
        correction = Correction.model_construct(
            issue=issue,
            action="invalid_action",  # Invalid action will cause error in _apply_single
            target_file="pages/test.yaml",
            new_content="corrupted",
            diff="test",
            preview="Test rollback",
            safety="safe",
            rationale="Test",
        )

        result = writer.apply_correction(correction)

        assert result.success is False
        assert result.error is not None
        assert "Unknown action" in result.error

        # Verify file was restored to original content
        assert existing.read_text() == original_content

    def test_apply_batch_success(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test batch operations with all corrections succeeding."""
        corrections = [
            make_correction(
                rule_id="TEST005",
                action="create_file",
                target_file="pages/page1.yaml",
                new_content="page_id: page1\n",
            ),
            make_correction(
                rule_id="TEST006",
                action="create_file",
                target_file="pages/page2.yaml",
                new_content="page_id: page2\n",
            ),
        ]

        result = writer.apply_batch(corrections)

        assert result.success is True
        assert result.corrections_applied == 2
        assert len(result.files_changed) == 2

        # Verify both files were created
        assert (temp_config_dir / "pages" / "page1.yaml").exists()
        assert (temp_config_dir / "pages" / "page2.yaml").exists()

    def test_apply_batch_rollback_on_failure(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test batch operations rollback when any correction fails."""
        corrections = [
            make_correction(
                rule_id="TEST007",
                action="create_file",
                target_file="pages/page1.yaml",
                new_content="page_id: page1\n",
            ),
            Correction.model_construct(
                issue=make_issue("TEST008", "Test", "pages/page2.yaml"),
                action="invalid_action",  # Invalid action will cause error
                target_file="pages/page2.yaml",
                new_content="corrupted",
                diff="test",
                preview="Test",
                safety="safe",
                rationale="Test",
            ),
        ]

        result = writer.apply_batch(corrections)

        assert result.success is False
        assert result.error is not None

        # Verify first file was NOT created (rollback)
        assert not (temp_config_dir / "pages" / "page1.yaml").exists()

    def test_apply_batch_empty_list(self, writer: ConfigWriter) -> None:
        """Test batch with empty corrections list."""
        result = writer.apply_batch([])

        assert result.success is True
        assert result.corrections_applied == 0
        assert len(result.files_changed) == 0

    def test_undo_last(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test undo functionality."""
        # Create initial file
        test_file = temp_config_dir / "pages" / "test.yaml"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        original_content = "page_id: test\noriginal: true\n"
        test_file.write_text(original_content)

        # Apply correction
        correction = make_correction(
            rule_id="TEST009",
            action="modify_file",
            target_file="pages/test.yaml",
            new_content="page_id: test\nmodified: true\n",
            old_content=original_content,
        )

        write_result = writer.apply_correction(correction)
        assert write_result.success is True

        # Verify file was modified
        assert "modified: true" in test_file.read_text()

        # Undo the change
        undo_result = writer.undo_last()

        assert undo_result.success is True
        assert len(undo_result.files_restored) > 0

        # Verify file was restored
        assert test_file.read_text() == original_content

    def test_undo_with_no_history(self, writer: ConfigWriter) -> None:
        """Test undo when there's nothing to undo."""
        result = writer.undo_last()

        assert result.success is False
        assert result.error == "Nothing to undo"

    def test_history_tracking(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test write history is tracked correctly."""
        correction = make_correction(
            rule_id="TEST010",
            action="create_file",
            target_file="pages/history-test.yaml",
            new_content="test: true\n",
        )

        writer.apply_correction(correction)

        # Get history
        history = writer.get_history()

        assert len(history) == 1
        assert history[0].operation_type == "single"
        assert history[0].corrections_applied == 1
        assert "pages/history-test.yaml" in history[0].files_changed

    def test_history_multiple_operations(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test history tracks multiple operations."""
        for i in range(3):
            correction = make_correction(
                rule_id=f"TEST{11+i}",
                action="create_file",
                target_file=f"pages/test{i}.yaml",
                new_content=f"test: {i}\n",
            )
            writer.apply_correction(correction)

        history = writer.get_history()

        assert len(history) == 3
        # Most recent first
        assert history[0].files_changed == ["pages/test2.yaml"]
        assert history[1].files_changed == ["pages/test1.yaml"]
        assert history[2].files_changed == ["pages/test0.yaml"]

    def test_history_limit(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test history limit parameter."""
        # Create 10 operations
        for i in range(10):
            correction = make_correction(
                rule_id=f"TEST{14+i}",
                action="create_file",
                target_file=f"pages/test{i}.yaml",
                new_content=f"test: {i}\n",
            )
            writer.apply_correction(correction)

        # Get only 5 most recent
        history = writer.get_history(limit=5)

        assert len(history) == 5

    def test_backup_creation(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test backup directory is created correctly."""
        # Create file
        test_file = temp_config_dir / "pages" / "test.yaml"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("original content")

        correction = make_correction(
            rule_id="TEST024",
            action="modify_file",
            target_file="pages/test.yaml",
            new_content="modified content",
            old_content="original content",
        )

        result = writer.apply_correction(correction)

        assert result.success is True
        assert result.backup_id is not None

        # Verify backup exists
        backup_path = writer.backup_dir / result.backup_id / "pages" / "test.yaml"
        assert backup_path.exists()
        assert backup_path.read_text() == "original content"

    def test_backup_cleanup(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test old backups are cleaned up."""
        # Create test file
        test_file = temp_config_dir / "pages" / "test.yaml"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("test")

        # Create 55 backups (more than keep_count=50)
        for i in range(55):
            correction = make_correction(
                rule_id=f"TEST{25+i}",
                action="modify_file",
                target_file="pages/test.yaml",
                new_content=f"test: {i}\n",
                old_content="test" if i == 0 else f"test: {i-1}\n",
            )
            writer.apply_correction(correction)

        # Count backups
        backup_count = len(list(writer.backup_dir.iterdir()))

        # Should have kept only 50 most recent
        assert backup_count <= 50

    def test_batch_history_tracking(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test batch operations are tracked in history."""
        corrections = [
            make_correction(
                rule_id=f"TEST{80+i}",
                action="create_file",
                target_file=f"pages/batch{i}.yaml",
                new_content=f"test: {i}\n",
            )
            for i in range(3)
        ]

        result = writer.apply_batch(corrections)

        assert result.success is True

        history = writer.get_history()

        assert len(history) == 1
        assert history[0].operation_type == "batch"
        assert history[0].corrections_applied == 3
        assert len(history[0].files_changed) == 3

    def test_nested_directory_creation(self, writer: ConfigWriter, temp_config_dir: Path) -> None:
        """Test creating files in nested directories."""
        correction = make_correction(
            rule_id="TEST083",
            action="create_file",
            target_file="pages/deep/nested/structure/file.yaml",
            new_content="nested: true\n",
        )

        result = writer.apply_correction(correction)

        assert result.success is True

        nested_file = temp_config_dir / "pages" / "deep" / "nested" / "structure" / "file.yaml"
        assert nested_file.exists()
        assert "nested: true" in nested_file.read_text()

    def test_backup_preserves_directory_structure(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test backups preserve directory structure."""
        # Create nested file
        nested = temp_config_dir / "pages" / "category" / "subcategory" / "page.yaml"
        nested.parent.mkdir(parents=True, exist_ok=True)
        nested.write_text("original")

        correction = make_correction(
            rule_id="TEST084",
            action="modify_file",
            target_file="pages/category/subcategory/page.yaml",
            new_content="modified",
            old_content="original",
        )

        result = writer.apply_correction(correction)

        # Verify backup preserves structure
        backup_file = (
            writer.backup_dir
            / result.backup_id
            / "pages"
            / "category"
            / "subcategory"
            / "page.yaml"
        )
        assert backup_file.exists()
        assert backup_file.read_text() == "original"

    def test_create_file_without_content_fails(self, writer: ConfigWriter) -> None:
        """Test that create_file without new_content raises error."""
        issue = make_issue("TEST085", "Test", "pages/test.yaml")
        correction = Correction(
            issue=issue,
            action="create_file",
            target_file="pages/test.yaml",
            new_content=None,  # Missing required content
            diff="test",
            preview="Test",
            safety="safe",
            rationale="Test",
        )

        result = writer.apply_correction(correction)

        assert result.success is False
        assert "new_content is required" in result.error

    def test_modify_file_without_content_fails(
        self, writer: ConfigWriter, temp_config_dir: Path
    ) -> None:
        """Test that modify_file without new_content raises error."""
        # Create file to modify
        test_file = temp_config_dir / "pages" / "test.yaml"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("original")

        issue = make_issue("TEST086", "Test", "pages/test.yaml")
        correction = Correction(
            issue=issue,
            action="modify_file",
            target_file="pages/test.yaml",
            new_content=None,  # Missing required content
            old_content="original",
            diff="test",
            preview="Test",
            safety="safe",
            rationale="Test",
        )

        result = writer.apply_correction(correction)

        assert result.success is False
        assert "new_content is required" in result.error
