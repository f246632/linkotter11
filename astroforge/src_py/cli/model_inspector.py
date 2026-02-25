"""MODEL Inspector CLI - Command-line tool for querying and analyzing compiled MODELs.

Provides commands for:
- Inspecting MODEL files (.msgpack or .json)
- Querying pages with filters
- Comparing MODELs (diff)
- Extracting specific data (navigation, Schema.org types, stats)

Usage:
    astroforge-model inspect <file> [options]
    astroforge-model query <file> --filter <expr>
    astroforge-model diff <old> <new>

Created: 2026-02-11
Work Order: WO-030
Phase: D.4.2
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import click
import msgpack
from rich.console import Console

from src_py.cli.formatters import OutputFormatter
from src_py.model_builder.diff import ModelDiff
from src_py.model_builder.model_schema import ResolvedPage, WebsiteModel

console = Console()


class ModelLoader:
    """Load WebsiteModel from .msgpack or .json files.

    Automatically detects format from file extension and loads
    the MODEL using the appropriate deserializer.

    Example:
        >>> loader = ModelLoader()
        >>> model = loader.load(Path('output/model.msgpack'))
        >>> print(f"Loaded {len(model.pages)} pages")
    """

    @staticmethod
    def load(file_path: Path) -> WebsiteModel:
        """Load MODEL from file with auto-detection.

        Args:
            file_path: Path to MODEL file (.msgpack or .json)

        Returns:
            Loaded WebsiteModel instance

        Raises:
            ValueError: If file format is unsupported
            FileNotFoundError: If file does not exist
            Exception: If file is corrupted or invalid

        Example:
            >>> model = ModelLoader.load(Path('model.msgpack'))
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Model file not found: {file_path}")

        suffix = file_path.suffix.lower()

        try:
            if suffix == ".msgpack":
                return ModelLoader._load_msgpack(file_path)
            elif suffix == ".json":
                return ModelLoader._load_json(file_path)
            else:
                raise ValueError(f"Unsupported file format: {suffix}. Use .msgpack or .json")
        except Exception as e:
            if isinstance(e, ValueError | FileNotFoundError):
                raise
            raise Exception(f"Failed to load MODEL from {file_path}: {e}") from e

    @staticmethod
    def _load_msgpack(file_path: Path) -> WebsiteModel:
        """Load MODEL from MessagePack file.

        Args:
            file_path: Path to .msgpack file

        Returns:
            WebsiteModel instance
        """
        with open(file_path, "rb") as f:
            data = msgpack.unpackb(f.read(), raw=False)
        return WebsiteModel(**data)

    @staticmethod
    def _load_json(file_path: Path) -> WebsiteModel:
        """Load MODEL from JSON file.

        Args:
            file_path: Path to .json file

        Returns:
            WebsiteModel instance
        """
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)
        return WebsiteModel(**data)


class ModelInspector:
    """Inspect and query WebsiteModel contents.

    Provides methods for extracting various data from a compiled MODEL:
    - Get specific pages
    - List all pages
    - Extract navigation structure
    - Get Schema.org types
    - Calculate statistics
    - Query pages with filters

    Example:
        >>> inspector = ModelInspector(model)
        >>> page = inspector.get_page('home')
        >>> stats = inspector.get_stats()
    """

    def __init__(self, model: WebsiteModel):
        """Initialize inspector.

        Args:
            model: WebsiteModel instance to inspect
        """
        self.model = model

    def get_page(self, page_id: str) -> ResolvedPage | None:
        """Get page by ID.

        Args:
            page_id: Page identifier

        Returns:
            ResolvedPage if found, None otherwise

        Example:
            >>> page = inspector.get_page('home')
            >>> if page:
            ...     print(page.id)
        """
        return next((p for p in self.model.pages if p.id == page_id), None)

    def list_pages(self) -> list[dict[str, Any]]:
        """List all pages with summary info.

        Returns:
            List of page summaries with id, type, and languages

        Example:
            >>> pages = inspector.list_pages()
            >>> for page in pages:
            ...     print(f"{page['id']} ({page['type']})")
        """
        pages = []
        for page in self.model.pages:
            # Extract languages from URL paths
            languages = list(page.url.path.keys()) if hasattr(page.url, "path") else []

            pages.append({"id": page.id, "type": page.type, "languages": languages})
        return pages

    def get_navigation(self) -> dict[str, Any]:
        """Extract navigation structure from MODEL.

        Returns:
            Navigation dictionary (empty if no navigation found)

        Example:
            >>> nav = inspector.get_navigation()
            >>> print(json.dumps(nav, indent=2))
        """
        # Navigation is stored per-page, get from first page that has it
        for page in self.model.pages:
            if hasattr(page, "navigation") and page.navigation:
                return page.navigation
        return {}

    def get_schema_types(self) -> set[str]:
        """Get all unique Schema.org types used in MODEL.

        Returns:
            Set of Schema.org type names

        Example:
            >>> types = inspector.get_schema_types()
            >>> print(sorted(types))
            ['BlogPosting', 'Organization', 'WebPage']
        """
        types: set[str] = set()
        for page in self.model.pages:
            if hasattr(page.head, "jsonld") and page.head.jsonld:
                schema_type = page.head.jsonld.get("@type")
                if schema_type:
                    if isinstance(schema_type, list):
                        types.update(schema_type)
                    else:
                        types.add(schema_type)
        return types

    def get_stats(self) -> dict[str, Any]:
        """Calculate MODEL statistics.

        Returns:
            Dictionary with various statistics

        Example:
            >>> stats = inspector.get_stats()
            >>> print(f"Total pages: {stats['total_pages']}")
        """
        page_types: dict[str, int] = {}
        total_sections = 0

        for page in self.model.pages:
            # Count page types
            page_types[page.type] = page_types.get(page.type, 0) + 1

            # Count sections
            if hasattr(page, "sections"):
                total_sections += len(page.sections)

        return {
            "total_pages": len(self.model.pages),
            "languages": self.model.meta.languages,
            "default_language": self.model.meta.default_language,
            "generated_at": str(self.model.meta.generated_at),
            "generator_version": self.model.meta.generator_version,
            "page_types": page_types,
            "total_sections": total_sections,
        }

    def get_page_detail(self, page: ResolvedPage) -> dict[str, Any]:
        """Get detailed page information.

        Args:
            page: ResolvedPage to extract details from

        Returns:
            Dictionary with page details

        Example:
            >>> page = inspector.get_page('home')
            >>> detail = inspector.get_page_detail(page)
        """
        # Extract URLs per language
        urls = {}
        if hasattr(page.url, "path"):
            urls = dict(page.url.path)

        # Extract head info
        head = {}
        if hasattr(page, "head"):
            head = {
                "title": dict(page.head.title) if hasattr(page.head, "title") else {},
                "canonical": (page.head.canonical if hasattr(page.head, "canonical") else None),
            }

        # Section summary
        sections = []
        if hasattr(page, "sections"):
            for section in page.sections:
                sections.append({"type": section.type if hasattr(section, "type") else "unknown"})

        return {
            "id": page.id,
            "type": page.type,
            "urls": urls,
            "head": head,
            "sections": sections,
            "breadcrumbs": page.breadcrumbs if hasattr(page, "breadcrumbs") else [],
        }

    def query_pages(self, filter_expr: str) -> list[ResolvedPage]:
        """Query pages using filter expression.

        Supports simple filters:
        - type=<value> - Filter by page type
        - has_<field> - Check if field exists
        - language=<code> - Check if language is available

        Args:
            filter_expr: Filter expression string

        Returns:
            List of pages matching the filter

        Example:
            >>> pages = inspector.query_pages('type=collection')
            >>> pages = inspector.query_pages('has_breadcrumbs')
            >>> pages = inspector.query_pages('language=hr')
        """
        results = []

        for page in self.model.pages:
            if self._matches_filter(page, filter_expr):
                results.append(page)

        return results

    def _matches_filter(self, page: ResolvedPage, filter_expr: str) -> bool:
        """Check if page matches filter expression.

        Args:
            page: Page to check
            filter_expr: Filter expression

        Returns:
            True if page matches filter
        """
        # type=<value>
        if filter_expr.startswith("type="):
            target_type = filter_expr.split("=", 1)[1]
            return page.type == target_type

        # has_<field>
        if filter_expr.startswith("has_"):
            field_name = filter_expr[4:]
            # Check for truthy values (non-empty lists, dicts, strings, etc.)
            return hasattr(page, field_name) and bool(getattr(page, field_name))

        # language=<code>
        if filter_expr.startswith("language="):
            lang_code = filter_expr.split("=", 1)[1]
            if hasattr(page.url, "path"):
                return lang_code in page.url.path
            return False

        # Default: no match
        return False


# CLI Commands


@click.group()
@click.version_option(version="2.0.0", prog_name="astroforge-model")
def cli() -> None:
    """ASTROFORGE MODEL Inspector - Query and analyze compiled website MODELs.

    Use this tool to inspect, query, and compare compiled MODEL files.
    """
    pass


@cli.command()
@click.argument("model_file", type=click.Path(exists=True, path_type=Path))
@click.option("--page", help="Show specific page by ID")
@click.option("--list-pages", is_flag=True, help="List all page IDs")
@click.option("--navigation", is_flag=True, help="Extract navigation structure")
@click.option("--schema-types", is_flag=True, help="List Schema.org types used")
@click.option("--stats", is_flag=True, help="Show MODEL statistics")
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text", "yaml"]),
    default="text",
    help="Output format (default: text)",
)
def inspect(
    model_file: Path,
    page: str | None,
    list_pages: bool,
    navigation: bool,
    schema_types: bool,
    stats: bool,
    output_format: str,
) -> None:
    """Inspect a compiled MODEL file.

    MODEL_FILE: Path to .msgpack or .json MODEL file

    Examples:
        astroforge-model inspect output/model.msgpack
        astroforge-model inspect output/model.msgpack --page home
        astroforge-model inspect output/model.msgpack --list-pages
        astroforge-model inspect output/model.msgpack --stats --format json
    """
    try:
        # Load MODEL
        model = ModelLoader.load(model_file)
        inspector = ModelInspector(model)
        formatter = OutputFormatter(console)

        # Execute requested operation
        if page:
            # Show specific page
            page_obj = inspector.get_page(page)
            if not page_obj:
                console.print(f"[red]Error: Page '{page}' not found[/red]")
                sys.exit(1)

            page_detail = inspector.get_page_detail(page_obj)

            if output_format == "json":
                print(formatter.format_json(page_detail))
            elif output_format == "yaml":
                print(formatter.format_yaml(page_detail))
            else:
                formatter.format_page_detail(page_detail)

        elif list_pages:
            # List all pages
            pages = inspector.list_pages()

            if output_format == "json":
                print(formatter.format_json(pages))
            elif output_format == "yaml":
                print(formatter.format_yaml(pages))
            else:
                formatter.format_page_list(pages)

        elif navigation:
            # Extract navigation
            nav = inspector.get_navigation()

            if output_format == "json":
                print(formatter.format_json(nav))
            elif output_format == "yaml":
                print(formatter.format_yaml(nav))
            else:
                console.print("[cyan]Navigation Structure:[/cyan]")
                print(formatter.format_json(nav))

        elif schema_types:
            # List Schema.org types
            types = inspector.get_schema_types()

            if output_format == "json":
                print(formatter.format_json(sorted(types)))
            elif output_format == "yaml":
                print(formatter.format_yaml(sorted(types)))
            else:
                formatter.format_schema_types(types)

        elif stats:
            # Show statistics
            model_stats = inspector.get_stats()

            if output_format == "json":
                print(formatter.format_json(model_stats))
            elif output_format == "yaml":
                print(formatter.format_yaml(model_stats))
            else:
                formatter.format_stats(model_stats)

        else:
            # Default: show summary
            model_stats = inspector.get_stats()
            if output_format == "json":
                print(formatter.format_json(model_stats))
            elif output_format == "yaml":
                print(formatter.format_yaml(model_stats))
            else:
                formatter.format_stats(model_stats)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("model_file", type=click.Path(exists=True, path_type=Path))
@click.option("--filter", "filter_expr", required=True, help="Filter expression")
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"]),
    default="text",
    help="Output format (default: text)",
)
def query(model_file: Path, filter_expr: str, output_format: str) -> None:
    """Query pages in a MODEL file.

    MODEL_FILE: Path to .msgpack or .json MODEL file

    Filter expressions:
        type=<value>      - Filter by page type (e.g., type=collection)
        has_<field>       - Check if field exists (e.g., has_breadcrumbs)
        language=<code>   - Check if language available (e.g., language=hr)

    Examples:
        astroforge-model query output/model.msgpack --filter "type=collection"
        astroforge-model query output/model.msgpack --filter "has_breadcrumbs"
        astroforge-model query output/model.msgpack --filter "language=hr"
    """
    try:
        # Load MODEL
        model = ModelLoader.load(model_file)
        inspector = ModelInspector(model)
        formatter = OutputFormatter(console)

        # Query pages
        results = inspector.query_pages(filter_expr)

        if output_format == "json":
            # JSON output
            result_data = [{"id": p.id, "type": p.type} for p in results]
            print(formatter.format_json(result_data))
        else:
            # Text output
            console.print(
                f"\n[cyan]Query:[/cyan] {filter_expr}\n[cyan]Results:[/cyan] {len(results)} pages\n"
            )
            for page in results:
                console.print(f"  • {page.id} ({page.type})")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument("old_model", type=click.Path(exists=True, path_type=Path))
@click.argument("new_model", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["json", "text"]),
    default="text",
    help="Output format (default: text)",
)
@click.option("--output", type=click.Path(path_type=Path), help="Save diff to file")
def diff(old_model: Path, new_model: Path, output_format: str, output: Path | None) -> None:
    """Compare two MODEL files.

    OLD_MODEL: Path to old MODEL file
    NEW_MODEL: Path to new MODEL file

    Examples:
        astroforge-model diff old.msgpack new.msgpack
        astroforge-model diff old.msgpack new.msgpack --format json
        astroforge-model diff old.msgpack new.msgpack --output diff.json
    """
    try:
        # Load MODELs
        old = ModelLoader.load(old_model)
        new = ModelLoader.load(new_model)

        # Generate diff
        diff_engine = ModelDiff()
        report = diff_engine.diff(old, new)

        # Format output
        if output_format == "json":
            output_text = report.to_json()
        else:
            output_text = report.to_text_summary()

        # Write to file or stdout
        if output:
            output.write_text(output_text, encoding="utf-8")
            console.print(f"[green]Diff saved to {output}[/green]")
        else:
            print(output_text)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    cli()
