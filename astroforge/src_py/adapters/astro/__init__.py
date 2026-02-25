"""Astro framework adapter for ASTROFORGE-V2.

Generates a complete Astro project from a compiled WebsiteModel using
Jinja2 templates stored in the `templates_astro/` directory at the project root.

Usage:
    from src_py.adapters.astro import AstroAdapter, AdapterResult
    from pathlib import Path

    result: AdapterResult = AstroAdapter(
        model=website_model,
        output_dir=Path("output/my-site"),
    ).generate()

    if result.success:
        print(f"Generated {result.pages_written} pages, {result.files_written} files")
    else:
        for error in result.errors:
            print(f"Error: {error}")
"""

from src_py.adapters.astro.adapter import AdapterResult, AstroAdapter

__all__ = [
    "AstroAdapter",
    "AdapterResult",
]
