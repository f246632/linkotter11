#!/usr/bin/env python3
"""
Schema Registry Validator

Validates that all section types are properly:
1. Defined as Pydantic models in sections.py
2. Registered in the type_to_content_model_map
3. Have corresponding Astro component templates
4. Used consistently across config files

This test should be run whenever:
- New section types are added
- Existing section types are modified or deleted
- Astro components are added/removed
- The section type registry is changed

Usage:
    python scripts/validators/schema_registry_validator.py
    python scripts/validators/schema_registry_validator.py --verbose
    python scripts/validators/schema_registry_validator.py --fix-suggestions

Or via just:
    just test-schema-registry
"""

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

# Add project root to path
# Path: scripts/tests/framework/schema_registry_test.py -> project root
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

# ANSI colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


@dataclass
class ValidationIssue:
    """A single validation issue."""

    category: str  # e.g., "MISSING_COMPONENT", "UNREGISTERED_MODEL"
    severity: str  # "error" or "warning"
    message: str
    suggestion: str | None = None


@dataclass
class ValidationResult:
    """Result of schema registry validation."""

    success: bool = True
    issues: list[ValidationIssue] = field(default_factory=list)

    def add_error(self, category: str, message: str, suggestion: str = None):
        self.issues.append(ValidationIssue(category, "error", message, suggestion))
        self.success = False

    def add_warning(self, category: str, message: str, suggestion: str = None):
        self.issues.append(ValidationIssue(category, "warning", message, suggestion))


class SchemaRegistryValidator:
    """Validates the schema registry for consistency and completeness."""

    # Known component name mappings (section_type -> component_file_name)
    # These handle cases where names don't match exactly
    COMPONENT_NAME_MAPPINGS = {
        "hero": "hero-section",
        "faq": "faq-section",
        "pricing_table": "pricing-table",
        "testimonial_slider": "testimonial-slider",
        "call_to_action_banner": "call-to-action-banner",
        "page_header": "page-header",
        "rich_text_content": "rich-text-content",
        "team_showcase": "team-showcase",
        "contact_form": "contact-form",
        "contact_details": "contact-details",
        "map_embed": "map-embed",
        "service_grid": "service-grid",
        "blog_listing": "blog-listing",
        "menu_display": "menu-display",
        "class_schedule": "class-schedule",
        "portfolio_grid": "portfolio-grid",
        "stats_counter": "stats-counter",
        "intro_section": "intro-section",
        "logo_cloud": "logo-cloud",
        "image_gallery": "image-gallery",
        "video_embed": "video-embed",
        "newsletter_signup": "newsletter-signup",
        "hours_display": "hours-display",
        "social_links": "social-links",
        "collection_tags_display": "collection-tags-display",
        "related_content": "related-content",
        "related_pages": "related-pages",
        "lead_magnet": "lead-magnet",
        "product_showcase": "product-showcase",
        "course_listing": "course-listing",
        "book_showcase": "book-showcase",
        "event_listing": "event-listing",
        "software_showcase": "software-showcase",
        "recipe_showcase": "recipe-showcase",
        "job_listing": "job-listing",
        "feature_grid": "feature-grid",
        # Aliases (short names mapping to same components)
        "cta": "call-to-action-banner",  # Alias for call_to_action_banner
        "pricing": "pricing-table",  # Alias for pricing_table
    }

    # Section types that are special (layout components, not content sections)
    LAYOUT_COMPONENTS = {"header", "footer", "breadcrumbs"}

    def __init__(self, project_root: Path, verbose: bool = False):
        self.project_root = project_root
        self.verbose = verbose
        # Now sections is a package/folder, not a single file
        self.sections_dir = project_root / "src_py" / "config_models" / "sections"
        self.section_model_file = (
            self.sections_dir / "section.py"
        )  # Contains TYPE_TO_CONTENT_MODEL_MAP
        self.templates_dir = project_root / "templates_astro" / "src" / "components" / "sections"
        self.config_dir = project_root / "config"

    def extract_registered_types(self) -> dict[str, str]:
        """Extract the TYPE_TO_CONTENT_MODEL_MAP from sections/section.py."""
        registered_types = {}

        with open(self.section_model_file) as f:
            content = f.read()

        # Find the TYPE_TO_CONTENT_MODEL_MAP dictionary
        # Pattern matches: TYPE_TO_CONTENT_MODEL_MAP: Dict[str, type[BaseModel]] = {
        pattern = r"TYPE_TO_CONTENT_MODEL_MAP:\s*Dict\[str,\s*type\[BaseModel\]\]\s*=\s*\{([^}]+(?:\{[^}]*\}[^}]*)*)\}"
        match = re.search(pattern, content, re.DOTALL)

        if match:
            dict_content = match.group(1)
            # Parse each entry: "section_type": ModelClassName,
            entry_pattern = r'"([^"]+)":\s*(\w+)'
            for entry_match in re.finditer(entry_pattern, dict_content):
                section_type = entry_match.group(1)
                model_name = entry_match.group(2)
                registered_types[section_type] = model_name

        return registered_types

    def extract_content_model_classes(self) -> set[str]:
        """Extract all *SectionContentModel class names from sections/ folder."""
        model_classes = set()

        # Search all Python files in the sections directory
        for py_file in self.sections_dir.glob("*.py"):
            if py_file.name == "__init__.py":
                continue  # Skip __init__.py, it only re-exports

            with open(py_file) as f:
                content = f.read()

            # Find all class definitions that end with SectionContentModel
            pattern = r"class\s+(\w+SectionContentModel)\s*\("
            for match in re.finditer(pattern, content):
                model_classes.add(match.group(1))

        return model_classes

    def get_component_templates(self) -> set[str]:
        """Get all Astro component template names."""
        templates = set()

        if self.templates_dir.exists():
            for template_file in self.templates_dir.glob("*.astro.j2"):
                # Remove .astro.j2 extension
                name = template_file.stem.replace(".astro", "")
                templates.add(name)

        return templates

    def get_section_types_used_in_configs(self) -> dict[str, list[str]]:
        """Get all section types used in config files with their locations."""
        section_types_used = {}

        if not self.config_dir.exists():
            return section_types_used

        for config_project in self.config_dir.iterdir():
            if not config_project.is_dir():
                continue

            # Check pages
            pages_dir = config_project / "pages"
            if pages_dir.exists():
                for page_file in pages_dir.glob("*.yaml"):
                    self._extract_section_types_from_yaml(
                        page_file,
                        section_types_used,
                        f"{config_project.name}/pages/{page_file.name}",
                    )

            # Check collections
            collections_dir = config_project / "collections"
            if collections_dir.exists():
                for collection_dir in collections_dir.iterdir():
                    if collection_dir.is_dir():
                        for item_file in collection_dir.glob("*.yaml"):
                            self._extract_section_types_from_yaml(
                                item_file,
                                section_types_used,
                                f"{config_project.name}/collections/{collection_dir.name}/{item_file.name}",
                            )

        return section_types_used

    def _extract_section_types_from_yaml(
        self, yaml_file: Path, result: dict[str, list[str]], location: str
    ):
        """Extract section types from a YAML file."""
        try:
            with open(yaml_file) as f:
                data = yaml.safe_load(f)

            if not data:
                return

            self._find_section_types_recursive(data, result, location)
        except Exception:
            pass  # Skip files that can't be parsed

    def _find_section_types_recursive(self, data, result: dict[str, list[str]], location: str):
        """Recursively find section types in data structure."""
        if isinstance(data, dict):
            if "type" in data and "id" in data and "content" in data:
                # This looks like a section
                section_type = data["type"]
                if section_type not in result:
                    result[section_type] = []
                result[section_type].append(location)

            for value in data.values():
                self._find_section_types_recursive(value, result, location)

        elif isinstance(data, list):
            for item in data:
                self._find_section_types_recursive(item, result, location)

    def section_type_to_component_name(self, section_type: str) -> str:
        """Convert a section type to expected component file name."""
        if section_type in self.COMPONENT_NAME_MAPPINGS:
            return self.COMPONENT_NAME_MAPPINGS[section_type]
        # Default: replace underscores with hyphens
        return section_type.replace("_", "-")

    def component_name_to_section_type(self, component_name: str) -> str:
        """Convert a component name to expected section type."""
        # Reverse lookup
        for section_type, comp_name in self.COMPONENT_NAME_MAPPINGS.items():
            if comp_name == component_name:
                return section_type
        # Default: replace hyphens with underscores
        return component_name.replace("-", "_")

    def validate(self) -> ValidationResult:
        """Run all validation checks."""
        result = ValidationResult()

        print(f"\n{CYAN}{BOLD}Schema Registry Validator{RESET}")
        print("Checking schema registry consistency...\n")

        # Gather data
        registered_types = self.extract_registered_types()
        model_classes = self.extract_content_model_classes()
        component_templates = self.get_component_templates()
        types_used_in_configs = self.get_section_types_used_in_configs()

        if self.verbose:
            print(f"Found {len(registered_types)} registered section types")
            print(f"Found {len(model_classes)} content model classes")
            print(f"Found {len(component_templates)} component templates")
            print(f"Found {len(types_used_in_configs)} section types used in configs")
            print()

        # Check 1: All registered types have corresponding model classes
        print("1. Checking registered types have model classes...")
        for section_type, model_name in registered_types.items():
            if model_name not in model_classes:
                result.add_error(
                    "MISSING_MODEL",
                    f"Section type '{section_type}' references model '{model_name}' which doesn't exist",
                    f"Create class {model_name}(BaseSectionContent) in sections.py",
                )
            elif self.verbose:
                print(f"   {GREEN}✓{RESET} {section_type} -> {model_name}")

        # Check 2: All model classes are registered (excluding base classes)
        print("\n2. Checking all model classes are registered...")
        registered_models = set(registered_types.values())
        for model_class in model_classes:
            if model_class not in registered_models:
                # Extract the type name from the model name
                type_name = model_class.replace("SectionContentModel", "").lower()
                # Convert CamelCase to snake_case
                type_name = re.sub(r"(?<!^)(?=[A-Z])", "_", type_name).lower()
                result.add_warning(
                    "UNREGISTERED_MODEL",
                    f"Model class '{model_class}' is not registered in type_to_content_model_map",
                    f"Add '\"{type_name}\": {model_class}' to the type_to_content_model_map",
                )
            elif self.verbose:
                print(f"   {GREEN}✓{RESET} {model_class}")

        # Check 3: All registered types have component templates
        print("\n3. Checking registered types have component templates...")
        for section_type in registered_types.keys():
            if section_type in self.LAYOUT_COMPONENTS:
                if self.verbose:
                    print(f"   {YELLOW}⊘{RESET} {section_type} (layout component, skipped)")
                continue

            expected_component = self.section_type_to_component_name(section_type)
            if expected_component not in component_templates:
                result.add_error(
                    "MISSING_COMPONENT",
                    f"Section type '{section_type}' has no component template (expected: {expected_component}.astro.j2)",
                    f"Create templates_astro/src/components/sections/{expected_component}.astro.j2",
                )
            elif self.verbose:
                print(f"   {GREEN}✓{RESET} {section_type} -> {expected_component}.astro.j2")

        # Check 4: All component templates have registered section types
        print("\n4. Checking component templates are registered...")
        # Build set of expected component names from registered types
        expected_components = {
            self.section_type_to_component_name(t) for t in registered_types.keys()
        }
        # Add layout components
        expected_components.update(
            self.section_type_to_component_name(t) for t in self.LAYOUT_COMPONENTS
        )

        # Known extra components (pagination, variants, etc.)
        known_extras = {
            "blog-pagination",  # Helper component
            "testimonial-carousel",  # Variant of testimonial-slider
            "pricing",  # Legacy/variant
            "product-grid",  # Variant of product-showcase
            "course-catalog",  # Variant of course-listing
        }

        for component in component_templates:
            if component in expected_components:
                if self.verbose:
                    print(f"   {GREEN}✓{RESET} {component}.astro.j2")
            elif component in known_extras:
                if self.verbose:
                    print(f"   {YELLOW}⊘{RESET} {component}.astro.j2 (known extra/variant)")
            else:
                expected_type = self.component_name_to_section_type(component)
                result.add_warning(
                    "ORPHAN_COMPONENT",
                    f"Component '{component}.astro.j2' has no registered section type",
                    f"Either register section type '{expected_type}' or remove the component",
                )

        # Check 5: All section types used in configs are registered
        print("\n5. Checking section types used in configs...")
        for section_type, locations in types_used_in_configs.items():
            if section_type not in registered_types:
                result.add_error(
                    "UNKNOWN_TYPE_IN_CONFIG",
                    f"Section type '{section_type}' used in configs but not registered",
                    f"Files: {', '.join(locations[:3])}{'...' if len(locations) > 3 else ''}",
                )
            elif self.verbose:
                print(f"   {GREEN}✓{RESET} {section_type} (used in {len(locations)} file(s))")

        # Print results
        print()
        self._print_results(result)

        return result

    def _print_results(self, result: ValidationResult):
        """Print validation results."""
        errors = [i for i in result.issues if i.severity == "error"]
        warnings = [i for i in result.issues if i.severity == "warning"]

        if errors:
            print(f"{RED}{BOLD}ERRORS ({len(errors)}):{RESET}")
            for issue in errors:
                print(f"  {RED}✗{RESET} [{issue.category}] {issue.message}")
                if issue.suggestion:
                    print(f"    {CYAN}→ {issue.suggestion}{RESET}")
            print()

        if warnings:
            print(f"{YELLOW}{BOLD}WARNINGS ({len(warnings)}):{RESET}")
            for issue in warnings:
                print(f"  {YELLOW}⚠{RESET} [{issue.category}] {issue.message}")
                if issue.suggestion:
                    print(f"    {CYAN}→ {issue.suggestion}{RESET}")
            print()

        if result.success and not warnings:
            print(f"{GREEN}{BOLD}✓ Schema registry is consistent and complete{RESET}\n")
        elif result.success:
            print(f"{YELLOW}{BOLD}⚠ Schema registry passed with warnings{RESET}\n")
        else:
            print(f"{RED}{BOLD}✗ Schema registry validation failed{RESET}\n")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Validate schema registry consistency")
    parser.add_argument("-v", "--verbose", action="store_true", help="Show verbose output")

    args = parser.parse_args()

    # Find project root (scripts/tests/framework/ -> project root)
    project_root = Path(__file__).parent.parent.parent.parent
    validator = SchemaRegistryValidator(project_root, verbose=args.verbose)
    result = validator.validate()

    sys.exit(0 if result.success else 1)


if __name__ == "__main__":
    main()
