#!/usr/bin/env python3
"""Quick test script to verify precompiler API integration.

This script tests that:
1. All modules can be imported without errors
2. Service can be instantiated
3. Basic functionality works

Run: poetry run python scripts/test_precompiler_api.py
"""
# ruff: noqa: E402
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from editor.backend.models.precompiler import (
    AcceptFixRequest,
    AnalyzeRequest,
    ForwardToAIRequest,
    IgnoreRequest,
)
from editor.backend.services.precompiler_service import PrecompilerService


def test_imports() -> None:
    """Test that all modules can be imported."""
    print("✓ All imports successful")


def test_service_initialization() -> None:
    """Test service can be instantiated."""
    service = PrecompilerService(project_root=project_root)
    assert service.project_root == project_root  # nosec B101
    assert service.ignored_issues_file.exists()  # nosec B101
    print("✓ Service initialization successful")


def test_model_creation() -> None:
    """Test that request models can be created."""
    analyze_req = AnalyzeRequest(project_id="tejl-agency")
    assert analyze_req.project_id == "tejl-agency"  # nosec B101

    accept_req = AcceptFixRequest(
        project_id="test",
        rule_id="REF001",
        affected_file="pages/home.yaml",
        correction_target_file="pages/test.yaml",
        correction_action="create_file",
        correction_content="test",
    )
    assert accept_req.project_id == "test"  # nosec B101

    ignore_req = IgnoreRequest(
        project_id="test",
        rule_id="REF001",
        affected_file="pages/home.yaml",
        reason="Test reason",
    )
    assert ignore_req.reason == "Test reason"  # nosec B101

    forward_req = ForwardToAIRequest(
        project_id="test",
        rule_id="REF001",
        affected_file="pages/home.yaml",
        message="Test message",
    )
    assert forward_req.message == "Test message"  # nosec B101

    print("✓ Model creation successful")


def test_ignored_issues_file() -> None:
    """Test ignored issues file management."""
    service = PrecompilerService(project_root=project_root)
    ignored = service._load_ignored_issues()
    assert isinstance(ignored, dict)  # nosec B101
    print(f"✓ Ignored issues file loaded ({len(ignored)} projects)")


def main() -> None:
    """Run all tests."""
    print("Testing precompiler API integration...\n")

    try:
        test_imports()
        test_service_initialization()
        test_model_creation()
        test_ignored_issues_file()

        print("\n✅ All tests passed!")
        print("\nNext steps:")
        print("1. Start the backend: cd editor/backend && poetry run uvicorn main:app --reload")
        print("2. Test endpoints:")
        print("   POST http://localhost:7420/api/precompiler/analyze")
        print("   POST http://localhost:7420/api/precompiler/accept-fix")
        print("   POST http://localhost:7420/api/precompiler/ignore")
        print("   POST http://localhost:7420/api/precompiler/forward-ai")

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
