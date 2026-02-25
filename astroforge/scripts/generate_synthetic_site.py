#!/usr/bin/env python3
"""
Generate synthetic site data for 3D visualization performance testing.

WO-033 Phase 2: Performance Benchmarking
Creates synthetic project configs with varying sizes for stress testing.
"""

import json
import secrets
from pathlib import Path
from typing import Any

# Use secrets.SystemRandom for secure random generation
_rng = secrets.SystemRandom()


def generate_page(page_id: str, num_sections: int = 5) -> dict[str, Any]:
    """Generate a synthetic page with sections."""
    section_types = [
        "hero",
        "features",
        "testimonials",
        "pricing",
        "cta",
        "gallery",
        "team",
        "faq",
        "contact",
        "blog_list",
    ]

    sections = []
    for i in range(num_sections):
        section_type = _rng.choice(section_types)
        section = {
            "id": f"{page_id}-section-{i}",
            "title": f"Section {i} ({section_type})",
            "type": section_type,
            "color": f"#{_rng.randint(0, 255):02x}{_rng.randint(0, 255):02x}{_rng.randint(0, 255):02x}",
            "fields": {
                "title": f"Test Section {i}",
                "description": f"This is a synthetic test section of type {section_type}",
                "language": "en",
            },
            "components": [
                {"type": "text", "content": f"Component {j}"} for j in range(_rng.randint(1, 5))
            ],
        }
        sections.append(section)

    return {
        "type": "page",
        "id": page_id,
        "name": f"Page {page_id.split('_')[1].title()}",
        "path": f"/{page_id.replace('_', '-')}",
        "languages": ["en", "hr"],
        "file_path": f"/synthetic/pages/{page_id}.yaml",
        "structure": {"sections": sections},
    }


def generate_synthetic_project(num_pages: int, sections_per_page: int = 5) -> dict[str, Any]:
    """
    Generate a synthetic project with specified number of pages.

    Args:
        num_pages: Number of pages to generate
        sections_per_page: Average number of sections per page

    Returns:
        Complete project data structure compatible with 3D visualization
    """
    components = []

    # Add config node
    components.append(
        {
            "type": "config",
            "id": "site_config",
            "name": "Site Config",
            "languages": ["en", "hr"],
        }
    )

    # Generate pages
    for i in range(num_pages):
        page_id = f"page_{i:04d}"
        # Vary section count: 80% have 5, 10% have 10, 10% have 3
        if i % 10 == 0:
            num_sections = 10
        elif i % 10 == 1:
            num_sections = 3
        else:
            num_sections = sections_per_page

        page = generate_page(page_id, num_sections)
        components.append(page)

    return {
        "project": {
            "name": f"Synthetic Site ({num_pages} pages)",
            "id": f"synthetic_{num_pages}",
            "components": components,
        }
    }


def main() -> None:
    """Generate synthetic test data for performance benchmarking."""
    output_dir = Path(__file__).parent.parent / "tests" / "fixtures" / "synthetic"
    output_dir.mkdir(parents=True, exist_ok=True)

    test_sizes = [
        (10, "Small test - baseline"),
        (50, "Medium test - target performance"),
        (100, "Large test - scalability check"),
        (200, "Stress test - identify limits"),
    ]

    print("Generating synthetic test data for WO-033 Phase 2...")
    print("=" * 60)

    for num_pages, description in test_sizes:
        print(f"\n📊 Generating {num_pages} pages ({description})")

        data = generate_synthetic_project(num_pages)
        total_sections = sum(
            len(p.get("structure", {}).get("sections", []))
            for p in data["project"]["components"]
            if p.get("type") == "page"
        )
        total_nodes = len(data["project"]["components"]) + total_sections

        output_file = output_dir / f"synthetic_{num_pages}_pages.json"
        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)

        file_size_kb = output_file.stat().st_size / 1024
        print(f"   ✓ Pages: {num_pages}")
        print(f"   ✓ Sections: {total_sections}")
        print(f"   ✓ Total nodes: {total_nodes}")
        print(f"   ✓ File size: {file_size_kb:.1f} KB")
        print(f"   ✓ Saved: {output_file}")

    print("\n" + "=" * 60)
    print("✅ Synthetic data generation complete!")
    print(f"📁 Output directory: {output_dir}")
    print("\nNext steps:")
    print("1. Add API endpoint to serve synthetic projects")
    print("2. Load each dataset in 3D prototype")
    print("3. Measure FPS, memory, render time")
    print("4. Document results in 3D-PERFORMANCE-BENCHMARK.md")


if __name__ == "__main__":
    main()
