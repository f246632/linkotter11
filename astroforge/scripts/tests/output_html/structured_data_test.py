#!/usr/bin/env python3
"""
Structured Data Testing Tool Wrapper

Tests all HTML files in the output directory using the structured-data-testing-tool (sdtt).
This tool validates JSON-LD, microdata, and RDFa structured data against Schema.org specs.

Usage:
    python -m scripts.output_tests.structured_data_test [project]
    python -m scripts.output_tests.structured_data_test --all

Options:
    project     Test only a specific project (e.g., 'tejl-agency')
    --all       Test all projects (default)
    --presets   Comma-separated presets to test (default: Google)
    --schemas   Comma-separated Schema.org types to check for
    --verbose   Show detailed output for each file
    --json      Output results as JSON
    --summary   Show only summary (default)
    --fail-fast Stop on first error
"""

import argparse
import json
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class TestResult:
    """Result of testing a single HTML file."""

    file_path: str
    url_path: str
    passed: int = 0
    warnings: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)
    warning_messages: list[str] = field(default_factory=list)
    schemas_found: list[str] = field(default_factory=list)
    raw_output: str = ""

    def is_success(self, strict: bool = False) -> bool:
        """Check if test passed. In strict mode, warnings count as failures."""
        if strict:
            return self.failed == 0 and self.warnings == 0 and len(self.errors) == 0
        return self.failed == 0 and len(self.errors) == 0


@dataclass
class ProjectResults:
    """Results for an entire project."""

    project_name: str
    results: list[TestResult] = field(default_factory=list)
    total_files: int = 0
    total_passed: int = 0
    total_warnings: int = 0
    total_failed: int = 0
    total_errors: int = 0
    duration_seconds: float = 0.0

    def is_success(self, strict: bool = False) -> bool:
        """Check if all tests passed. In strict mode, warnings count as failures."""
        if strict:
            return self.total_failed == 0 and self.total_warnings == 0 and self.total_errors == 0
        return self.total_failed == 0 and self.total_errors == 0


class StructuredDataTester:
    """Wrapper for the structured-data-testing-tool CLI."""

    def __init__(
        self,
        output_dir: str = "output",
        presets: list[str] | None = None,
        schemas: list[str] | None = None,
        verbose: bool = False,
        fail_fast: bool = False,
        strict: bool = False,
        max_workers: int = 4,
    ):
        self.output_dir = Path(output_dir)
        self.presets = presets or ["Google"]
        self.schemas = schemas or []
        self.verbose = verbose
        self.fail_fast = fail_fast
        self.strict = strict  # Treat warnings as errors
        self.max_workers = max_workers

        # Check if npx is available
        self._check_npx()

    def _check_npx(self):
        """Verify npx is available."""
        try:
            subprocess.run(
                ["npx", "--version"],
                capture_output=True,
                check=True,
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("ERROR: npx is not available. Please install Node.js.", file=sys.stderr)
            sys.exit(1)

    def _run_sdtt(self, html_file: Path) -> TestResult:
        """Run sdtt on a single HTML file."""
        # Build command
        cmd = [
            "npx",
            "-y",  # Auto-install if not present
            "structured-data-testing-tool",
            "--file",
            str(html_file),
        ]

        # Add presets
        for preset in self.presets:
            cmd.extend(["--presets", preset])

        # Add schemas if specified
        for schema in self.schemas:
            cmd.extend(["--schemas", schema])

        # Add info flag for detailed output
        cmd.append("--info")

        # Calculate URL path from file path
        # e.g., output/tejl_agency/en/about/index.html -> /en/about/
        rel_path = html_file.relative_to(self.output_dir)
        parts = list(rel_path.parts)
        if len(parts) > 1:
            # Remove project name and index.html
            url_parts = parts[1:]  # Skip project name
            if url_parts[-1] == "index.html":
                url_parts = url_parts[:-1]
            url_path = "/" + "/".join(url_parts) + "/" if url_parts else "/"
        else:
            url_path = "/"

        result = TestResult(
            file_path=str(html_file),
            url_path=url_path,
        )

        try:
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,  # 60 second timeout per file
            )

            result.raw_output = process.stdout + process.stderr

            # Parse output for results
            output = process.stdout + process.stderr

            # Extract summary totals from the Results section
            # Looking for lines like:
            #     Passed: 9 	(100%)
            #   Warnings: 0 	(0%)
            #     Failed: 0 	(0%)
            import re

            # Find the Results section and extract totals
            passed_match = re.search(r"^\s*Passed:\s*(\d+)", output, re.MULTILINE)
            warnings_match = re.search(r"^\s*Warnings:\s*(\d+)", output, re.MULTILINE)
            failed_match = re.search(r"^\s*Failed:\s*(\d+)", output, re.MULTILINE)

            if passed_match:
                result.passed = int(passed_match.group(1))
            if warnings_match:
                result.warnings = int(warnings_match.group(1))
            if failed_match:
                result.failed = int(failed_match.group(1))

            # Capture actual test failures (lines with ✕ or ✗) and warnings (lines with ▲)
            for line in output.split("\n"):
                if "✕" in line or "✗" in line:
                    result.errors.append(line.strip())
                elif "▲" in line:
                    result.warning_messages.append(line.strip())

            # Try to extract schema types found from "Schema.org schemas:" line
            schemas_match = re.search(r"Schema\.org schemas:\s*(.+)", output)
            if schemas_match:
                schemas_str = schemas_match.group(1).strip()
                result.schemas_found = [s.strip() for s in schemas_str.split(",")]

            # If process failed but we didn't capture any results, add error
            if process.returncode != 0 and result.passed == 0 and result.failed == 0:
                result.failed = 1
                result.errors.append(f"Process exited with code {process.returncode}")

        except subprocess.TimeoutExpired:
            result.failed += 1
            result.errors.append("Timeout: Test took longer than 60 seconds")
        except Exception as e:
            result.failed += 1
            result.errors.append(f"Error running sdtt: {str(e)}")

        return result

    def find_html_files(self, project: str | None = None) -> list[Path]:
        """Find all HTML files to test."""
        if project:
            # Convert project name to directory name format
            project_dir_name = project.replace("-", "_")
            search_path = self.output_dir / project_dir_name
            if not search_path.exists():
                # Try original name
                search_path = self.output_dir / project
                if not search_path.exists():
                    print(f"ERROR: Project directory not found: {project}", file=sys.stderr)
                    return []
        else:
            search_path = self.output_dir

        html_files = list(search_path.rglob("*.html"))

        # Filter out node_modules and other non-content directories
        html_files = [
            f for f in html_files if "node_modules" not in str(f) and ".astro" not in str(f)
        ]

        return sorted(html_files)

    def test_project(self, project: str) -> ProjectResults:
        """Test all HTML files in a project."""
        start_time = time.time()

        html_files = self.find_html_files(project)

        results = ProjectResults(
            project_name=project,
            total_files=len(html_files),
        )

        if not html_files:
            print(f"  No HTML files found for project: {project}")
            return results

        print(f"  Testing {len(html_files)} HTML files...")

        # Test files (can be parallelized, but sdtt is already fast)
        for i, html_file in enumerate(html_files, 1):
            if self.verbose:
                print(f"    [{i}/{len(html_files)}] {html_file.name}...", end=" ", flush=True)

            result = self._run_sdtt(html_file)
            results.results.append(result)

            results.total_passed += result.passed
            results.total_warnings += result.warnings
            results.total_failed += result.failed
            results.total_errors += len(result.errors)

            if self.verbose:
                status = "✓" if result.is_success(self.strict) else "✗"
                print(
                    f"{status} (passed={result.passed}, warnings={result.warnings}, failed={result.failed})"
                )

            if self.fail_fast and not result.is_success(self.strict):
                print(f"\n  FAIL FAST: Stopping due to errors in {html_file}")
                break

        results.duration_seconds = time.time() - start_time
        return results

    def test_all(self) -> dict[str, ProjectResults]:
        """Test all projects in the output directory."""
        all_results = {}

        # Find all project directories
        if not self.output_dir.exists():
            print(f"ERROR: Output directory not found: {self.output_dir}", file=sys.stderr)
            return all_results

        projects = [
            d.name for d in self.output_dir.iterdir() if d.is_dir() and not d.name.startswith(".")
        ]

        if not projects:
            print("No projects found in output directory.")
            return all_results

        print(f"\nTesting {len(projects)} projects with structured-data-testing-tool...")
        print(f"Presets: {', '.join(self.presets)}")
        if self.schemas:
            print(f"Schemas: {', '.join(self.schemas)}")
        if self.strict:
            print("Mode: STRICT (warnings treated as errors)")
        print()

        for project in sorted(projects):
            print(f"\n{'='*60}")
            print(f"PROJECT: {project}")
            print(f"{'='*60}")

            results = self.test_project(project)
            all_results[project] = results

            # Print project summary
            status = "✓ PASSED" if results.is_success(self.strict) else "✗ FAILED"
            print(
                f"\n  {status} - {results.total_files} files tested in {results.duration_seconds:.2f}s"
            )
            print(
                f"    Passed: {results.total_passed}, Warnings: {results.total_warnings}, Failed: {results.total_failed}"
            )

            if self.fail_fast and not results.is_success(self.strict):
                break

        return all_results

    def print_summary(self, all_results: dict[str, ProjectResults]):
        """Print overall summary of all tests."""
        print("\n" + "=" * 70)
        if self.strict:
            print("STRUCTURED DATA TEST SUMMARY (STRICT MODE)")
        else:
            print("STRUCTURED DATA TEST SUMMARY")
        print("=" * 70 + "\n")

        total_files = sum(r.total_files for r in all_results.values())
        total_passed = sum(r.total_passed for r in all_results.values())
        total_warnings = sum(r.total_warnings for r in all_results.values())
        total_failed = sum(r.total_failed for r in all_results.values())
        total_duration = sum(r.duration_seconds for r in all_results.values())

        all_passed = all(r.is_success(self.strict) for r in all_results.values())

        for project, results in sorted(all_results.items()):
            status = "✓" if results.is_success(self.strict) else "✗"
            print(
                f"  {status} {project}: {results.total_files} files, {results.total_passed} passed, {results.total_warnings} warnings, {results.total_failed} failed"
            )

            # Show first few errors/warnings for failed projects
            if not results.is_success(self.strict):
                error_files = [r for r in results.results if not r.is_success(self.strict)][:3]
                for ef in error_files:
                    # In strict mode, show warnings too
                    if ef.errors:
                        print(f"      - {ef.url_path}: {ef.errors[0]}")
                    elif self.strict and ef.warning_messages:
                        print(f"      - {ef.url_path}: {ef.warning_messages[0]}")
                    else:
                        print(f"      - {ef.url_path}: unknown error")
                total_error_files = len(
                    [r for r in results.results if not r.is_success(self.strict)]
                )
                if total_error_files > 3:
                    print(f"      ... and {total_error_files - 3} more files with errors")

        print(f"\n{'='*70}")
        if self.strict:
            effective_failed = total_failed + total_warnings
            print(
                f"TOTAL: {total_files} files, {total_passed} passed, {effective_failed} failed (strict: {total_warnings} warnings + {total_failed} errors)"
            )
        else:
            print(
                f"TOTAL: {total_files} files, {total_passed} passed, {total_warnings} warnings, {total_failed} failed"
            )
        print(f"Duration: {total_duration:.2f}s")

        if all_passed:
            print("\n✓ ALL STRUCTURED DATA TESTS PASSED")
        else:
            print("\n✗ SOME STRUCTURED DATA TESTS FAILED")

        print("=" * 70 + "\n")

        return all_passed

    def export_json(self, all_results: dict[str, ProjectResults], output_file: str):
        """Export results as JSON."""
        data = {
            "summary": {
                "total_projects": len(all_results),
                "total_files": sum(r.total_files for r in all_results.values()),
                "total_passed": sum(r.total_passed for r in all_results.values()),
                "total_warnings": sum(r.total_warnings for r in all_results.values()),
                "total_failed": sum(r.total_failed for r in all_results.values()),
                "all_passed": all(r.is_success(self.strict) for r in all_results.values()),
                "strict_mode": self.strict,
            },
            "projects": {},
        }

        for project, results in all_results.items():
            data["projects"][project] = {
                "total_files": results.total_files,
                "passed": results.total_passed,
                "warnings": results.total_warnings,
                "failed": results.total_failed,
                "is_success": results.is_success(self.strict),
                "duration_seconds": results.duration_seconds,
                "files": [
                    {
                        "url_path": r.url_path,
                        "file_path": r.file_path,
                        "passed": r.passed,
                        "warnings": r.warnings,
                        "failed": r.failed,
                        "errors": r.errors,
                        "warning_messages": r.warning_messages,
                        "schemas_found": list(set(r.schemas_found)),
                        "is_success": r.is_success(self.strict),
                    }
                    for r in results.results
                ],
            }

        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)

        print(f"\nResults exported to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Test structured data in output HTML files using sdtt",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Test all projects
    python -m scripts.output_tests.structured_data_test

    # Test specific project
    python -m scripts.output_tests.structured_data_test tejl-agency

    # Test with specific presets
    python -m scripts.output_tests.structured_data_test --presets Google,Twitter

    # Check for specific schema types
    python -m scripts.output_tests.structured_data_test --schemas Organization,WebPage,BreadcrumbList

    # Verbose output
    python -m scripts.output_tests.structured_data_test -v

    # Export results as JSON
    python -m scripts.output_tests.structured_data_test --json results.json
        """,
    )

    parser.add_argument("project", nargs="?", help="Project to test (tests all if not specified)")
    parser.add_argument(
        "--presets",
        "-p",
        default="Google",
        help="Comma-separated presets to test (default: Google). Options: Google, Twitter, Facebook, SocialMedia",
    )
    parser.add_argument(
        "--schemas",
        "-s",
        default="",
        help="Comma-separated Schema.org types to check for (e.g., Organization,WebPage,BreadcrumbList)",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Show detailed output for each file"
    )
    parser.add_argument(
        "--json", "-j", metavar="FILE", help="Export results as JSON to specified file"
    )
    parser.add_argument("--fail-fast", action="store_true", help="Stop on first error")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Strict mode: treat warnings as errors (recommended fields become required)",
    )
    parser.add_argument(
        "--output-dir", "-o", default="output", help="Output directory to test (default: output)"
    )

    args = parser.parse_args()

    # Parse presets and schemas
    presets = [p.strip() for p in args.presets.split(",") if p.strip()]
    schemas = [s.strip() for s in args.schemas.split(",") if s.strip()] if args.schemas else []

    # Create tester
    tester = StructuredDataTester(
        output_dir=args.output_dir,
        presets=presets,
        schemas=schemas,
        verbose=args.verbose,
        fail_fast=args.fail_fast,
        strict=args.strict,
    )

    # Run tests
    if args.project:
        print(f"\nTesting project: {args.project}")
        results = {args.project: tester.test_project(args.project)}
    else:
        results = tester.test_all()

    # Print summary
    all_passed = tester.print_summary(results)

    # Export JSON if requested
    if args.json:
        tester.export_json(results, args.json)

    # Exit with appropriate code
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
