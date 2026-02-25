#!/usr/bin/env python3
"""
Empty Section Detector

Scans output HTML files for sections that have empty content containers.
This catches cases where section headers render but the content doesn't.
"""

import re
import sys
from pathlib import Path

# Patterns that indicate empty content (section renders but has no items)
EMPTY_CONTENT_PATTERNS = [
    # Grid/layout containers that should have children
    (r'<div class="[^"]*(?:grid|layout|list|items|cards)[^"]*">\s*</div>', "empty grid/layout"),
    (r"<ul[^>]*>\s*</ul>", "empty list"),
    (r"<ol[^>]*>\s*</ol>", "empty ordered list"),
    # Specific component patterns
    (r'<div class="team-layout">\s*</div>', "empty team layout"),
    (r'<div class="testimonial-list">\s*</div>', "empty testimonials"),
    (r'<div class="service-grid">\s*</div>', "empty service grid"),
    (r'<div class="portfolio-grid">\s*</div>', "empty portfolio grid"),
    (r'<div class="feature-grid-layout">\s*</div>', "empty feature grid"),
    (r'<div class="faq-layout">\s*</div>', "empty FAQ"),
    (r'<div class="pricing-grid">\s*</div>', "empty pricing grid"),
    (r'<div class="stats-grid">\s*</div>', "empty stats grid"),
    (r'<div class="blog-grid">\s*</div>', "empty blog grid"),
    (r'<div class="event-list">\s*</div>', "empty event list"),
    (r'<div class="course-list">\s*</div>', "empty course list"),
    (r'<div class="job-list">\s*</div>', "empty job list"),
    (r'<div class="gallery-grid">\s*</div>', "empty gallery"),
    (r'<div class="accordion-items">\s*</div>', "empty accordion"),
    (r'<div class="tabs-content">\s*</div>', "empty tabs"),
    (r'<div class="timeline-items">\s*</div>', "empty timeline"),
    (r'<div class="logo-grid">\s*</div>', "empty logo cloud"),
    (r'<div class="menu-categories">\s*</div>', "empty menu"),
    (r'<div class="schedule-days">\s*</div>', "empty schedule"),
]


def find_empty_sections(html_content: str) -> list[tuple[str, str, int]]:
    """
    Find empty sections in HTML content.

    Returns:
        List of (section_id, issue_type, line_number) tuples
    """
    issues = []

    # Check regex patterns
    for pattern, issue_type in EMPTY_CONTENT_PATTERNS:
        for match in re.finditer(pattern, html_content, re.IGNORECASE | re.DOTALL):
            # Find line number
            line_num = html_content[: match.start()].count("\n") + 1

            # Try to find the section ID
            # Look backwards for the nearest section with an id
            before_match = html_content[: match.start()]
            section_match = re.search(
                r'<section[^>]*id="([^"]+)"[^>]*>', before_match[::-1][:2000][::-1]
            )
            section_id = section_match.group(1) if section_match else "unknown"

            issues.append((section_id, issue_type, line_num))

    return issues


def scan_project_output(output_dir: str) -> dict[str, list[tuple[str, str, int]]]:
    """
    Scan all HTML files in a project's output directory.

    Returns:
        Dict mapping file paths to lists of issues
    """
    results = {}
    output_path = Path(output_dir)

    for html_file in output_path.rglob("*.html"):
        try:
            with open(html_file, encoding="utf-8") as f:
                content = f.read()

            issues = find_empty_sections(content)
            if issues:
                rel_path = str(html_file.relative_to(output_path))
                results[rel_path] = issues
        except Exception as e:
            print(f"Error reading {html_file}: {e}")

    return results


def main():
    """Main entry point."""
    # Get project from args or scan all
    project = sys.argv[1] if len(sys.argv) > 1 else None

    # scripts/tests/output/ -> project root
    project_root = Path(__file__).parent.parent.parent.parent
    output_root = project_root / "output"

    if project:
        # Convert project name to folder format
        project_folder = project.replace("-", "_")
        output_dir = output_root / project_folder

        if not output_dir.exists():
            # Try with hyphen
            project_folder = project.replace("_", "-")
            output_dir = output_root / project_folder

        if not output_dir.exists():
            print(f"Error: Project output not found at {output_dir}")
            sys.exit(1)

        projects_to_check = [(project, output_dir)]
    else:
        # Scan all projects
        projects_to_check = []
        for d in output_root.iterdir():
            if d.is_dir() and not d.name.startswith("."):
                projects_to_check.append((d.name, d))

    total_issues = 0

    for project_name, output_dir in projects_to_check:
        print(f"\n{'='*60}")
        print(f"Scanning: {project_name}")
        print(f"{'='*60}")

        results = scan_project_output(str(output_dir))

        if results:
            for file_path, issues in sorted(results.items()):
                print(f"\n  {file_path}:")
                for section_id, issue_type, line_num in issues:
                    print(f"    - Section '{section_id}': {issue_type} (line ~{line_num})")
                    total_issues += 1
        else:
            print("  No empty sections detected.")

    print(f"\n{'='*60}")
    if total_issues > 0:
        print(f"TOTAL: {total_issues} empty section(s) found")
        sys.exit(1)
    else:
        print("All sections have content.")
        sys.exit(0)


if __name__ == "__main__":
    main()
