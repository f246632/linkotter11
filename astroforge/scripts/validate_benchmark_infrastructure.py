#!/usr/bin/env python3
"""
Validate Benchmark Infrastructure
WO-033 Phase 2 - Pre-flight checks

Verifies that all components needed for performance benchmarking are in place:
- Synthetic data files exist and are valid
- API endpoints respond correctly
- Node counts match expectations
- 3D prototype files are accessible
"""

import json
import sys
from pathlib import Path

import requests


# Colors for output
class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    RESET = "\033[0m"


def print_header(text):
    print(f"\n{Colors.BLUE}{'=' * 60}{Colors.RESET}")
    print(f"{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BLUE}{'=' * 60}{Colors.RESET}\n")


def print_success(text):
    print(f"{Colors.GREEN}✅ {text}{Colors.RESET}")


def print_error(text):
    print(f"{Colors.RED}❌ {text}{Colors.RESET}")


def print_warning(text):
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.RESET}")


def print_info(text):
    print(f"   {text}")


def main():
    print_header("WO-033 Phase 2 - Benchmark Infrastructure Validation")

    project_root = Path(__file__).parent.parent
    fixtures_dir = project_root / "tests" / "fixtures" / "synthetic"
    frontend_dir = project_root / "editor" / "frontend"

    all_checks_passed = True

    # Test 1: Check synthetic data files exist
    print_header("Test 1: Synthetic Data Files")

    expected_files = [
        ("synthetic_10_pages.json", 10, 215),
        ("synthetic_50_pages.json", 50, 1113),
        ("synthetic_100_pages.json", 100, 2213),
        ("synthetic_200_pages.json", 200, 4412),
    ]

    for filename, expected_pages, expected_nodes in expected_files:
        filepath = fixtures_dir / filename

        if not filepath.exists():
            print_error(f"{filename} not found")
            all_checks_passed = False
            continue

        # Validate JSON structure and count nodes
        try:
            with open(filepath) as f:
                data = json.load(f)

            components = data.get("project", {}).get("components", [])

            # Count by type
            pages = [c for c in components if c.get("type") == "page"]
            config_items = [c for c in components if c.get("type") == "config"]

            # Count sections and components
            total_sections = 0
            total_components = 0

            for page in pages:
                sections = page.get("structure", {}).get("sections", [])
                total_sections += len(sections)

                for section in sections:
                    comps = section.get("components", [])
                    total_components += len(comps)

            total_nodes = len(config_items) + len(pages) + total_sections + total_components

            if len(pages) == expected_pages and total_nodes == expected_nodes:
                print_success(f"{filename}: {len(pages)} pages, {total_nodes} nodes")
            else:
                print_error(
                    f"{filename}: Expected {expected_pages} pages/{expected_nodes} nodes, got {len(pages)}/{total_nodes}"
                )
                all_checks_passed = False

        except Exception as e:
            print_error(f"{filename}: Invalid JSON - {e}")
            all_checks_passed = False

    # Test 2: Check frontend files exist
    print_header("Test 2: Frontend Files")

    frontend_files = ["3d-prototype.html", "3d-viz.js", "benchmark-runner.js"]

    for filename in frontend_files:
        filepath = frontend_dir / filename
        if filepath.exists():
            size_kb = filepath.stat().st_size / 1024
            print_success(f"{filename}: {size_kb:.1f} KB")
        else:
            print_error(f"{filename} not found")
            all_checks_passed = False

    # Test 3: Check API endpoints (requires backend running)
    print_header("Test 3: API Endpoints")

    base_url = "http://localhost:7420"

    # Check if backend is running
    try:
        response = requests.get(f"{base_url}/health", timeout=2)
        print_success("Backend is running")
    except requests.exceptions.RequestException:
        print_warning("Backend not running - skipping API tests")
        print_info("Start backend with: poetry run uvicorn editor.backend.main:app --reload")
        # Don't fail - this is expected if backend isn't running
        return all_checks_passed

    # Test synthetic list endpoint
    try:
        response = requests.get(f"{base_url}/api/synthetic/list", timeout=5)
        if response.status_code == 200:
            data = response.json()
            projects = data.get("projects", [])
            if len(projects) == 4:
                print_success(f"Synthetic list endpoint: {len(projects)} projects available")
            else:
                print_error(f"Expected 4 synthetic projects, got {len(projects)}")
                all_checks_passed = False
        else:
            print_error(f"Synthetic list endpoint returned {response.status_code}")
            all_checks_passed = False
    except Exception as e:
        print_error(f"Synthetic list endpoint failed: {e}")
        all_checks_passed = False

    # Test each synthetic data endpoint
    for size in [10, 50, 100, 200]:
        try:
            response = requests.get(f"{base_url}/api/synthetic/{size}", timeout=5)
            if response.status_code == 200:
                data = response.json()
                components = data.get("project", {}).get("components", [])
                pages = [c for c in components if c.get("type") == "page"]

                if len(pages) == size:
                    print_success(f"Synthetic {size} endpoint: {len(pages)} pages")
                else:
                    print_error(f"Synthetic {size}: Expected {size} pages, got {len(pages)}")
                    all_checks_passed = False
            else:
                print_error(f"Synthetic {size} endpoint returned {response.status_code}")
                all_checks_passed = False
        except Exception as e:
            print_error(f"Synthetic {size} endpoint failed: {e}")
            all_checks_passed = False

    # Test 3D prototype endpoint
    try:
        response = requests.get(f"{base_url}/3d-prototype", timeout=5)
        if response.status_code == 200:
            print_success("3D prototype endpoint accessible")
        else:
            print_error(f"3D prototype endpoint returned {response.status_code}")
            all_checks_passed = False
    except Exception as e:
        print_error(f"3D prototype endpoint failed: {e}")
        all_checks_passed = False

    # Final summary
    print_header("Validation Summary")

    if all_checks_passed:
        print_success("All infrastructure checks passed!")
        print_info("Ready to run performance benchmarks")
        print_info("")
        print_info("Next steps:")
        print_info("1. Open http://localhost:7420/3d-prototype in browser")
        print_info("2. Open browser console")
        print_info("3. Run: benchmark.start()")
        print_info("4. Wait for completion (~50 seconds)")
        print_info("5. Run: benchmark.exportResults()")
        return 0
    else:
        print_error("Some infrastructure checks failed")
        print_info("Fix the issues above before running benchmarks")
        return 1


if __name__ == "__main__":
    sys.exit(main())
