"""Output formatters for MODEL Inspector CLI.

Provides JSON, YAML, and human-readable text formatting for CLI output.

Created: 2026-02-11
Work Order: WO-030
Phase: D.4.2
"""

from __future__ import annotations

import json
from typing import Any

try:
    import yaml

    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

from rich.console import Console
from rich.table import Table
from rich.tree import Tree


class OutputFormatter:
    """Format CLI output in various formats.

    Supports JSON, YAML, and human-readable text formatting.
    Uses Rich library for colored terminal output.

    Example:
        >>> formatter = OutputFormatter()
        >>> data = {'pages': ['home', 'about']}
        >>> print(formatter.format_json(data))
        {
          "pages": ["home", "about"]
        }
    """

    def __init__(self, console: Console | None = None):
        """Initialize formatter.

        Args:
            console: Rich Console instance (created if not provided)
        """
        self.console = console or Console()

    def format_json(self, data: Any) -> str:
        """Format data as JSON.

        Args:
            data: Data to format

        Returns:
            JSON string with 2-space indentation

        Example:
            >>> formatter.format_json({'key': 'value'})
            '{\\n  "key": "value"\\n}'
        """
        return json.dumps(data, indent=2, default=str, ensure_ascii=False)

    def format_yaml(self, data: Any) -> str:
        """Format data as YAML.

        Args:
            data: Data to format

        Returns:
            YAML string

        Raises:
            ImportError: If PyYAML is not installed

        Example:
            >>> formatter.format_yaml({'key': 'value'})
            'key: value\\n'
        """
        if not YAML_AVAILABLE:
            raise ImportError(
                "PyYAML is required for YAML output. Install with: pip install pyyaml"
            )
        return yaml.dump(data, default_flow_style=False, allow_unicode=True)

    def format_page_list(self, pages: list[dict[str, Any]]) -> None:
        """Format page list as table.

        Args:
            pages: List of page dictionaries with 'id', 'type', 'languages' keys
        """
        table = Table(title="Pages")
        table.add_column("Page ID", style="cyan")
        table.add_column("Type", style="magenta")
        table.add_column("Languages", style="green")

        for page in pages:
            page_id = page.get("id", "?")
            page_type = page.get("type", "?")
            languages = ", ".join(page.get("languages", []))
            table.add_row(page_id, page_type, languages)

        self.console.print(table)

    def format_stats(self, stats: dict[str, Any]) -> None:
        """Format MODEL statistics as tree.

        Args:
            stats: Statistics dictionary
        """
        tree = Tree("📊 MODEL Statistics")

        tree.add(f"[cyan]Total Pages:[/cyan] {stats.get('total_pages', 0)}")
        tree.add(f"[cyan]Languages:[/cyan] {', '.join(stats.get('languages', []))}")
        tree.add(f"[cyan]Default Language:[/cyan] {stats.get('default_language', 'N/A')}")
        tree.add(f"[cyan]Generated At:[/cyan] {stats.get('generated_at', 'N/A')}")
        tree.add(f"[cyan]Generator Version:[/cyan] {stats.get('generator_version', 'N/A')}")

        # Page types breakdown
        page_types = stats.get("page_types", {})
        if page_types:
            types_branch = tree.add("[yellow]Page Types:[/yellow]")
            for type_name, count in page_types.items():
                types_branch.add(f"{type_name}: {count}")

        # Section count
        total_sections = stats.get("total_sections", 0)
        tree.add(f"[cyan]Total Sections:[/cyan] {total_sections}")

        self.console.print(tree)

    def format_schema_types(self, schema_types: set[str]) -> None:
        """Format Schema.org types as list.

        Args:
            schema_types: Set of Schema.org type names
        """
        self.console.print("\n[bold cyan]Schema.org Types Used:[/bold cyan]")
        for schema_type in sorted(schema_types):
            self.console.print(f"  • {schema_type}")
        self.console.print(f"\n[dim]Total: {len(schema_types)} types[/dim]")

    def format_page_detail(self, page_data: dict[str, Any]) -> None:
        """Format detailed page information.

        Args:
            page_data: Page data dictionary
        """
        self.console.print(f"\n[bold cyan]Page: {page_data.get('id')}[/bold cyan]")
        self.console.print(f"[dim]Type: {page_data.get('type')}[/dim]\n")

        # URLs
        urls = page_data.get("urls", {})
        if urls:
            self.console.print("[yellow]URLs:[/yellow]")
            for lang, path in urls.items():
                self.console.print(f"  [{lang}] {path}")

        # Head
        head = page_data.get("head", {})
        if head:
            self.console.print("\n[yellow]Head Tags:[/yellow]")
            title = head.get("title", {})
            for lang, title_text in title.items():
                self.console.print(f"  [{lang}] Title: {title_text}")

        # Sections
        sections = page_data.get("sections", [])
        if sections:
            self.console.print(f"\n[yellow]Sections:[/yellow] {len(sections)} total")
            for i, section in enumerate(sections):
                section_type = section.get("type", "unknown")
                self.console.print(f"  {i+1}. {section_type}")

        # Breadcrumbs
        breadcrumbs = page_data.get("breadcrumbs", [])
        if breadcrumbs:
            self.console.print(f"\n[yellow]Breadcrumbs:[/yellow] {len(breadcrumbs)} items")
