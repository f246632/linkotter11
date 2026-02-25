#!/usr/bin/env python3
"""
Component Showcase Completeness Validator

Validates that the component-showcase project demonstrates ALL available section types.
This ensures no component is left undocumented or untested.

Checks:
1. All section types in componentMap have at least one example in config
2. All configured sections actually render in the built output
3. Reports any missing or broken showcases

Usage:
    python -m scripts.output_tests.component_showcase_validator
    python -m scripts.output_tests.component_showcase_validator --verbose
"""

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

# All available section types from componentMap in generic-page.astro.j2
ALL_SECTION_TYPES = {
    # Core components
    "hero",
    "faq",
    "feature_grid",
    "testimonial_slider",
    "call_to_action_banner",
    "page_header",
    "rich_text_content",
    "team_showcase",
    "contact_form",
    "contact_details",
    "map_embed",
    # P0 components
    "pricing_table",
    "pricing",
    "service_grid",
    "blog_listing",
    "menu_display",
    "class_schedule",
    "portfolio_grid",
    "breadcrumbs",
    # P1 components
    "stats_counter",
    "intro_section",
    "timeline",
    "logo_cloud",
    "hours_display",
    "social_links",
    "video_embed",
    "accordion",
    "tabs",
    "image_gallery",
    "newsletter_signup",
    # P2 components - Recommendations
    "collection_tags_display",
    "related_content",
    "related_pages",
    "lead_magnet",
    # Schema.org rich components
    "product_showcase",
    "course_listing",
    "book_showcase",
    "event_listing",
    "software_showcase",
    "recipe_showcase",
    "job_listing",
}


@dataclass
class ValidationResult:
    """Result of component showcase validation."""

    missing_from_config: set[str] = field(default_factory=set)
    missing_from_output: set[str] = field(default_factory=set)
    configured_types: set[str] = field(default_factory=set)
    rendered_types: set[str] = field(default_factory=set)
    configured_sections: list[tuple[str, str, str]] = field(
        default_factory=list
    )  # (type, id, page)
    rendered_sections: list[tuple[str, str, str]] = field(default_factory=list)  # (type, id, file)

    @property
    def is_valid(self) -> bool:
        return len(self.missing_from_config) == 0 and len(self.missing_from_output) == 0


class ComponentShowcaseValidator:
    """Validates component-showcase project completeness."""

    def __init__(
        self,
        config_dir: str = "config/component-showcase",
        output_dir: str = "output/component_showcase",
        verbose: bool = False,
    ):
        self.config_dir = Path(config_dir)
        self.output_dir = Path(output_dir)
        self.verbose = verbose

    def _scan_config_sections(self) -> tuple[set[str], list[tuple[str, str, str]]]:
        """Scan YAML configs for all configured section types."""
        configured_types: set[str] = set()
        configured_sections: list[tuple[str, str, str]] = []

        pages_dir = self.config_dir / "pages"
        if not pages_dir.exists():
            print(f"ERROR: Pages directory not found: {pages_dir}", file=sys.stderr)
            return configured_types, configured_sections

        for yaml_file in pages_dir.glob("*.yaml"):
            try:
                with open(yaml_file) as f:
                    data = yaml.safe_load(f)

                if not data:
                    continue

                # Check for sections at root level or under language keys
                sections = []

                # Check language-specific sections (en, hr, etc.)
                for key, value in data.items():
                    if isinstance(value, dict) and "sections" in value:
                        sections.extend(value.get("sections", []))

                # Also check root-level sections
                if "sections" in data:
                    sections.extend(data.get("sections", []))

                for section in sections:
                    if isinstance(section, dict) and "type" in section:
                        section_type = section["type"]
                        section_id = section.get("id", "unknown")
                        configured_types.add(section_type)
                        configured_sections.append((section_type, section_id, yaml_file.name))

            except Exception as e:
                print(f"  Warning: Failed to parse {yaml_file}: {e}", file=sys.stderr)

        return configured_types, configured_sections

    def _scan_output_sections(self) -> tuple[set[str], list[tuple[str, str, str]]]:
        """Scan built HTML files for rendered sections."""
        rendered_types: set[str] = set()
        rendered_sections: list[tuple[str, str, str]] = []

        if not self.output_dir.exists():
            print(f"ERROR: Output directory not found: {self.output_dir}", file=sys.stderr)
            return rendered_types, rendered_sections

        # Pattern to find section elements with data-section-type attribute
        # Astro components render with data-section-type or we can check by id pattern
        for html_file in self.output_dir.rglob("*.html"):
            try:
                content = html_file.read_text()

                # Look for section ids that we can map to types
                # Most section IDs follow a pattern like "hero-main", "faq-section", etc.
                id_pattern = re.compile(r'id="([^"]+)"')
                ids_found = id_pattern.findall(content)

                # Also check for data-section-type attributes if used
                type_pattern = re.compile(r'data-section-type="([^"]+)"')
                types_found = type_pattern.findall(content)

                # Add directly found types
                for section_type in types_found:
                    rendered_types.add(section_type)
                    rendered_sections.append(
                        (section_type, section_type, str(html_file.relative_to(self.output_dir)))
                    )

                # Map IDs to section types using known patterns
                for section_id in ids_found:
                    section_type = self._guess_type_from_id(section_id)
                    if section_type:
                        rendered_types.add(section_type)
                        rendered_sections.append(
                            (section_type, section_id, str(html_file.relative_to(self.output_dir)))
                        )

            except Exception as e:
                if self.verbose:
                    print(f"  Warning: Failed to parse {html_file}: {e}", file=sys.stderr)

        return rendered_types, rendered_sections

    def _guess_type_from_id(self, section_id: str) -> str:
        """Try to determine section type from ID."""
        section_id_lower = section_id.lower()

        # Skip generic IDs that don't represent section types
        skip_ids = {"main-content", "tabpanel-", "tab-", "accordion-panel-"}
        for skip in skip_ids:
            if section_id_lower.startswith(skip) or skip in section_id_lower:
                return ""

        # Direct mappings based on ID prefixes/patterns
        # Order matters - more specific patterns first
        type_patterns = [
            # Specific ID patterns (component-showcase naming conventions)
            # Order matters - more specific patterns first!
            ("form-demo", "contact_form"),
            ("contact-demo", "contact_details"),
            ("lead-", "lead_magnet"),
            ("pricing-simple", "pricing"),  # pricing before pricing_table
            ("pricing-", "pricing_table"),
            ("related-demo", "related_content"),  # related_content before related_pages
            ("related-", "related_pages"),
            ("tags-demo", "collection_tags_display"),
            ("tags-display", "collection_tags_display"),
            ("rich-text", "rich_text_content"),
            # General patterns
            ("hero", "hero"),
            ("faq", "faq"),
            ("feature", "feature_grid"),
            ("testimonial", "testimonial_slider"),
            ("cta-", "call_to_action_banner"),
            ("call-to-action", "call_to_action_banner"),
            ("header-", "page_header"),
            ("team", "team_showcase"),
            ("map", "map_embed"),
            ("service", "service_grid"),
            ("blog", "blog_listing"),
            ("menu", "menu_display"),
            ("schedule", "class_schedule"),
            ("portfolio", "portfolio_grid"),
            ("breadcrumb", "breadcrumbs"),
            ("stats", "stats_counter"),
            ("intro", "intro_section"),
            ("timeline", "timeline"),
            ("logo", "logo_cloud"),
            ("hours", "hours_display"),
            ("social", "social_links"),
            ("video", "video_embed"),
            ("accordion", "accordion"),
            ("tabs", "tabs"),
            ("gallery", "image_gallery"),
            ("newsletter", "newsletter_signup"),
            ("product", "product_showcase"),
            ("course", "course_listing"),
            ("book", "book_showcase"),
            ("event", "event_listing"),
            ("software", "software_showcase"),
            ("recipe", "recipe_showcase"),
            ("job", "job_listing"),
        ]

        for pattern, section_type in type_patterns:
            if pattern in section_id_lower:
                return section_type

        return ""

    def validate(self) -> ValidationResult:
        """Run full validation."""
        result = ValidationResult()

        print("\nValidating component showcase completeness...")
        print(f"Config directory: {self.config_dir}")
        print(f"Output directory: {self.output_dir}")
        print(f"Total section types available: {len(ALL_SECTION_TYPES)}\n")

        # Scan configs
        print("Scanning YAML configs...")
        result.configured_types, result.configured_sections = self._scan_config_sections()
        print(f"  Found {len(result.configured_types)} unique section types in config")

        # Scan output
        print("Scanning built HTML output...")
        result.rendered_types, result.rendered_sections = self._scan_output_sections()
        print(f"  Found {len(result.rendered_types)} unique section types in output")

        # Find missing from config
        result.missing_from_config = ALL_SECTION_TYPES - result.configured_types

        # Find configured but not rendered
        result.missing_from_output = result.configured_types - result.rendered_types

        return result

    def print_report(self, result: ValidationResult):
        """Print validation report."""
        print("\n" + "=" * 70)
        print("COMPONENT SHOWCASE VALIDATION REPORT")
        print("=" * 70)

        # Coverage summary
        coverage_pct = (
            (len(result.configured_types) / len(ALL_SECTION_TYPES)) * 100
            if ALL_SECTION_TYPES
            else 0
        )
        print(
            f"\nCoverage: {len(result.configured_types)}/{len(ALL_SECTION_TYPES)} section types ({coverage_pct:.0f}%)"
        )

        # Missing from config
        if result.missing_from_config:
            print(f"\n✗ MISSING FROM CONFIG ({len(result.missing_from_config)} types):")
            for section_type in sorted(result.missing_from_config):
                print(f"    - {section_type}")
        else:
            print("\n✓ All section types are configured in YAML")

        # Missing from output
        if result.missing_from_output:
            print(f"\n✗ CONFIGURED BUT NOT RENDERED ({len(result.missing_from_output)} types):")
            for section_type in sorted(result.missing_from_output):
                # Find which config file has this type
                configs = [c for c in result.configured_sections if c[0] == section_type]
                print(f"    - {section_type}")
                for config in configs[:3]:  # Show first 3
                    print(f"        configured in: {config[2]} (id: {config[1]})")
        else:
            print("\n✓ All configured sections render in output")

        # Verbose: show all configured sections
        if self.verbose:
            print("\n" + "-" * 70)
            print("CONFIGURED SECTIONS:")
            print("-" * 70)
            for section_type, section_id, page in sorted(result.configured_sections):
                print(f"  {section_type:30} id={section_id:30} page={page}")

            print("\n" + "-" * 70)
            print("RENDERED SECTIONS:")
            print("-" * 70)
            for section_type, section_id, html_file in sorted(set(result.rendered_sections)):
                print(f"  {section_type:30} id={section_id:30} file={html_file}")

        # Final verdict
        print("\n" + "=" * 70)
        if result.is_valid:
            print("✓ COMPONENT SHOWCASE IS COMPLETE")
        else:
            if result.missing_from_config:
                print(
                    f"✗ INCOMPLETE: {len(result.missing_from_config)} section types not showcased"
                )
            if result.missing_from_output:
                print(
                    f"✗ BROKEN: {len(result.missing_from_output)} sections configured but not rendering"
                )
        print("=" * 70 + "\n")

        return result.is_valid


def main():
    parser = argparse.ArgumentParser(
        description="Validate component-showcase project completeness",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config-dir",
        default="config/component-showcase",
        help="Path to component-showcase config directory",
    )
    parser.add_argument(
        "--output-dir",
        default="output/component_showcase",
        help="Path to built component-showcase output",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Show detailed section lists",
    )

    args = parser.parse_args()

    validator = ComponentShowcaseValidator(
        config_dir=args.config_dir,
        output_dir=args.output_dir,
        verbose=args.verbose,
    )

    result = validator.validate()
    is_valid = validator.print_report(result)

    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
