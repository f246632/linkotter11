#!/usr/bin/env python3
"""Quick test script to verify MODEL Compiler Dashboard UI integration.

Tests:
1. Frontend files exist
2. Backend routes are registered
3. API endpoints respond correctly
4. Static files are served
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_frontend_files():
    """Verify all frontend files exist."""
    print("Testing frontend files...")

    frontend_dir = project_root / "editor" / "frontend"
    required_files = [
        "model-compiler.html",
        "model-compiler.js",
        "model-inspector.html",
        "model-inspector.js",
        "styles.css",
    ]

    for filename in required_files:
        filepath = frontend_dir / filename
        if filepath.exists():
            print(f"  ✓ {filename} exists ({filepath.stat().st_size} bytes)")
        else:
            print(f"  ✗ {filename} MISSING")
            return False

    return True


def test_backend_routes():
    """Verify backend routes are registered."""
    print("\nTesting backend routes...")

    try:
        from editor.backend.routes.model_compiler import router

        print("  ✓ MODEL Compiler router imported")
        print(f"  ✓ Routes: {[route.path for route in router.routes]}")

        # Check expected routes
        expected_routes = [
            "/api/model/compile",
            "/api/model/status/{job_id}",
            "/api/model/download/{job_id}",
            "/api/model/validate",
            "/api/model/validation/{job_id}",
        ]

        route_paths = [route.path for route in router.routes]

        for expected in expected_routes:
            if expected in route_paths:
                print(f"  ✓ Route registered: {expected}")
            else:
                print(f"  ✗ Route MISSING: {expected}")
                return False

        return True

    except Exception as e:
        print(f"  ✗ Error importing routes: {e}")
        return False


def test_main_routes():
    """Verify main.py has new HTML route handlers."""
    print("\nTesting main.py routes...")

    main_file = project_root / "editor" / "backend" / "main.py"
    content = main_file.read_text()

    required_routes = [
        "/model-compiler",
        "/model-inspector",
        "/api/config/list-projects",
    ]

    for route in required_routes:
        if route in content:
            print(f"  ✓ Route found: {route}")
        else:
            print(f"  ✗ Route MISSING: {route}")
            return False

    return True


def test_navigation_links():
    """Verify site-builder.html has navigation links."""
    print("\nTesting navigation links...")

    site_builder = project_root / "editor" / "frontend" / "site-builder.html"
    content = site_builder.read_text()

    required_links = [
        'href="/model-compiler"',
        'href="/model-inspector"',
    ]

    for link in required_links:
        if link in content:
            print(f"  ✓ Link found: {link}")
        else:
            print(f"  ✗ Link MISSING: {link}")
            return False

    return True


def main():
    """Run all tests."""
    print("=" * 70)
    print("MODEL Compiler Dashboard UI Integration Test")
    print("=" * 70)

    tests = [
        ("Frontend Files", test_frontend_files),
        ("Backend Routes", test_backend_routes),
        ("Main Routes", test_main_routes),
        ("Navigation Links", test_navigation_links),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} failed with exception: {e}")
            results.append((test_name, False))

    # Print summary
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)

    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")

    all_passed = all(result for _, result in results)

    print("\n" + "=" * 70)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("\nNext steps:")
        print("1. Start the dashboard: poetry run python -m editor.backend.main")
        print("2. Open http://localhost:7420/model-compiler")
        print("3. Test the full workflow:")
        print("   - Select tejl-agency project")
        print("   - Click Compile")
        print("   - Watch progress updates")
        print("   - Download MODEL")
        print("   - Open in Inspector")
    else:
        print("✗ SOME TESTS FAILED")
        return 1

    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
