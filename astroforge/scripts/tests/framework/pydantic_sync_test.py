#!/usr/bin/env python3
"""
Pydantic Model Sync Validator

Validates that all fields in config YAML files are properly defined in
the corresponding Pydantic models. Catches issues where configs use fields
that models don't define (which would be silently rejected with extra='forbid').

This test should be run whenever:
- Config YAML files are modified
- Pydantic models in src_py/config_models/ are modified
- New section types are added

Usage:
    python scripts/validators/pydantic_sync_validator.py [project-name]
    python scripts/validators/pydantic_sync_validator.py tejl-agency
    python scripts/validators/pydantic_sync_validator.py  # Test all projects

Or via just:
    just test-pydantic-sync [project-name]
"""

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

# Add project root to path
# Path: scripts/tests/framework/pydantic_sync_test.py -> project root
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src_py.config_models.page import PageLangContentModel
from src_py.config_models.sections import SectionModel

# ANSI colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


@dataclass
class ValidationIssue:
    """A single validation issue found."""

    file: str
    section_type: str
    section_id: str
    field_path: str
    field_value: Any
    message: str

    def __str__(self) -> str:
        return f"[{self.file}] Section '{self.section_id}' (type={self.section_type}): {self.message} - field '{self.field_path}' with value '{self.field_value}'"


@dataclass
class ValidationResult:
    """Result of validating a single file."""

    file: str
    success: bool
    issues: list[ValidationIssue] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class PydanticSyncValidator:
    """Validates config files against Pydantic models for field sync."""

    def __init__(self, project_path: Path, verbose: bool = False):
        self.project_path = project_path
        self.verbose = verbose
        self.results: list[ValidationResult] = []

    def validate_section(
        self, section_data: dict[str, Any], filename: str, lang: str
    ) -> list[ValidationIssue]:
        """Validate a single section against its Pydantic model."""
        issues = []
        section_type = section_data.get("type", "unknown")
        section_id = section_data.get("id", "unknown")

        try:
            # This will raise ValidationError if extra fields are found
            SectionModel.model_validate(section_data)
        except ValidationError as e:
            for error in e.errors():
                # Check if it's an extra_forbidden error
                if error["type"] == "extra_forbidden":
                    field_path = ".".join(str(p) for p in error["loc"])
                    issues.append(
                        ValidationIssue(
                            file=filename,
                            section_type=section_type,
                            section_id=section_id,
                            field_path=field_path,
                            field_value=error.get("input", "N/A"),
                            message="Extra field not permitted in model",
                        )
                    )
                elif "extra" in error["type"].lower():
                    # Catch any other extra-related errors
                    field_path = ".".join(str(p) for p in error["loc"])
                    issues.append(
                        ValidationIssue(
                            file=filename,
                            section_type=section_type,
                            section_id=section_id,
                            field_path=field_path,
                            field_value=error.get("input", "N/A"),
                            message=error["msg"],
                        )
                    )

        return issues

    def validate_page_content(
        self, lang_data: dict[str, Any], filename: str, lang: str
    ) -> list[ValidationIssue]:
        """Validate page language content against PageLangContentModel."""
        issues = []

        # Validate sections individually first for better error reporting
        sections = lang_data.get("sections", [])
        for i, section in enumerate(sections):
            if isinstance(section, dict):
                section_issues = self.validate_section(section, filename, lang)
                issues.extend(section_issues)

        # Also try full page validation
        try:
            PageLangContentModel.model_validate(lang_data)
        except ValidationError as e:
            for error in e.errors():
                if error["type"] == "extra_forbidden":
                    field_path = ".".join(str(p) for p in error["loc"])
                    # Skip if we already reported this as a section issue
                    if not field_path.startswith("sections"):
                        issues.append(
                            ValidationIssue(
                                file=filename,
                                section_type="page_content",
                                section_id=lang,
                                field_path=field_path,
                                field_value=error.get("input", "N/A"),
                                message="Extra field not permitted in page model",
                            )
                        )

        return issues

    def validate_page_config(self, page_path: Path) -> ValidationResult:
        """Validate a page config file."""
        filename = page_path.name
        result = ValidationResult(file=str(page_path), success=True)

        try:
            with open(page_path) as f:
                data = yaml.safe_load(f)
        except Exception as e:
            result.success = False
            result.issues.append(
                ValidationIssue(
                    file=filename,
                    section_type="yaml",
                    section_id="root",
                    field_path="",
                    field_value="",
                    message=f"Failed to parse YAML: {e}",
                )
            )
            return result

        if not data:
            result.warnings.append(f"Empty or invalid YAML file: {filename}")
            return result

        # Check each language block
        for key, value in data.items():
            if key in ["page_id", "is_conversion_page", "tags"]:
                continue

            # Assume it's a language code
            if isinstance(value, dict) and "sections" in value:
                issues = self.validate_page_content(value, filename, key)
                result.issues.extend(issues)

        result.success = len(result.issues) == 0
        return result

    def validate_collection_item(self, item_path: Path) -> ValidationResult:
        """Validate a collection item config file."""
        filename = item_path.name
        result = ValidationResult(file=str(item_path), success=True)

        # Skip _collection.yaml files - they have different structure
        if filename == "_collection.yaml":
            return result

        try:
            with open(item_path) as f:
                data = yaml.safe_load(f)
        except Exception as e:
            result.success = False
            result.issues.append(
                ValidationIssue(
                    file=filename,
                    section_type="yaml",
                    section_id="root",
                    field_path="",
                    field_value="",
                    message=f"Failed to parse YAML: {e}",
                )
            )
            return result

        if not data:
            result.warnings.append(f"Empty or invalid YAML file: {filename}")
            return result

        # Check each language block in collection items
        for key, value in data.items():
            if key in ["item_id", "status", "tags", "collection_tags"]:
                continue

            # Check if it's a language block with sections
            if isinstance(value, dict) and "sections" in value:
                sections = value.get("sections", [])
                for section in sections:
                    if isinstance(section, dict):
                        issues = self.validate_section(section, filename, key)
                        result.issues.extend(issues)

        result.success = len(result.issues) == 0
        return result

    def run(self) -> tuple[bool, int, int]:
        """Run validation on all config files.

        Returns:
            Tuple of (success, total_files, failed_files)
        """
        print(f"\n{CYAN}{BOLD}Pydantic Model Sync Validator{RESET}")
        print(f"Project: {self.project_path.name}\n")

        total_files = 0
        failed_files = 0
        all_issues: list[ValidationIssue] = []

        # Validate page configs
        pages_dir = self.project_path / "pages"
        if pages_dir.exists():
            page_files = list(pages_dir.glob("*.yaml"))
            print(f"Validating {len(page_files)} page config files...")

            for page_path in page_files:
                total_files += 1
                result = self.validate_page_config(page_path)
                self.results.append(result)

                if not result.success:
                    failed_files += 1
                    all_issues.extend(result.issues)
                    if self.verbose:
                        print(f"  {RED}✗{RESET} {page_path.name}")
                elif self.verbose:
                    print(f"  {GREEN}✓{RESET} {page_path.name}")

        # Validate collection items
        collections_dir = self.project_path / "collections"
        if collections_dir.exists():
            for collection_path in collections_dir.iterdir():
                if collection_path.is_dir():
                    collection_files = list(collection_path.glob("*.yaml"))
                    print(
                        f"Validating {len(collection_files)} files in collections/{collection_path.name}/..."
                    )

                    for item_path in collection_files:
                        total_files += 1
                        result = self.validate_collection_item(item_path)
                        self.results.append(result)

                        if not result.success:
                            failed_files += 1
                            all_issues.extend(result.issues)
                            if self.verbose:
                                print(f"  {RED}✗{RESET} {item_path.name}")
                        elif self.verbose:
                            print(f"  {GREEN}✓{RESET} {item_path.name}")

        # Print results
        print()

        if all_issues:
            print(f"{RED}{BOLD}MODEL SYNC ISSUES ({len(all_issues)}):{RESET}")
            print()

            # Group issues by section type for better readability
            issues_by_type: dict[str, list[ValidationIssue]] = {}
            for issue in all_issues:
                if issue.section_type not in issues_by_type:
                    issues_by_type[issue.section_type] = []
                issues_by_type[issue.section_type].append(issue)

            for section_type, issues in sorted(issues_by_type.items()):
                print(f"  {YELLOW}Section type: {section_type}{RESET}")
                for issue in issues:
                    print(f"    {RED}✗{RESET} [{issue.file}] field '{issue.field_path}'")
                    print(f"      Value: {issue.field_value}")
                print()

            print(f"{RED}{BOLD}ACTION REQUIRED:{RESET}")
            print("  Add the missing fields to the corresponding Pydantic models in:")
            print("  src_py/config_models/sections.py")
            print()
            print("  Example fix for 'page_header' section missing 'subtitle' field:")
            print(f"    {CYAN}class PageHeaderSectionContentModel(BaseSectionContent):")
            print("        title: str")
            print(f"        subtitle: Optional[str] = None  # <-- Add this{RESET}")
            print()

        success = failed_files == 0

        if success:
            print(
                f"{GREEN}{BOLD}✓ All {total_files} config files are in sync with Pydantic models{RESET}\n"
            )
        else:
            print(
                f"{RED}{BOLD}✗ {failed_files}/{total_files} files have fields not defined in Pydantic models{RESET}\n"
            )

        return success, total_files, failed_files


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Validate config files are in sync with Pydantic models"
    )
    parser.add_argument(
        "project", nargs="?", help="Project name to validate (validates all if not specified)"
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Show verbose output")

    args = parser.parse_args()

    # Find config directory (scripts/tests/framework/ -> project root)
    project_root = Path(__file__).parent.parent.parent.parent
    config_dir = project_root / "config"

    if not config_dir.exists():
        print(f"{RED}Error: config/ directory not found{RESET}")
        sys.exit(1)

    projects_to_validate = []

    if args.project:
        # Validate specific project
        project_path = config_dir / args.project
        if not project_path.exists():
            # Try with hyphens replaced by underscores
            alt_name = args.project.replace("-", "_")
            project_path = config_dir / alt_name
            if not project_path.exists():
                # Try finding by listing
                for d in config_dir.iterdir():
                    if d.is_dir() and d.name.replace("-", "_") == args.project.replace("-", "_"):
                        project_path = d
                        break

        if not project_path.exists():
            print(f"{RED}Error: Project '{args.project}' not found in config/{RESET}")
            print(f"Available projects: {[d.name for d in config_dir.iterdir() if d.is_dir()]}")
            sys.exit(1)

        projects_to_validate.append(project_path)
    else:
        # Validate all projects
        projects_to_validate = [d for d in config_dir.iterdir() if d.is_dir()]

    # Run validation
    all_success = True
    total_files = 0
    total_failed = 0

    for project_path in projects_to_validate:
        validator = PydanticSyncValidator(project_path, verbose=args.verbose)
        success, files, failed = validator.run()

        all_success = all_success and success
        total_files += files
        total_failed += failed

    # Summary for multiple projects
    if len(projects_to_validate) > 1:
        print(f"\n{CYAN}{BOLD}{'='*60}{RESET}")
        if all_success:
            print(f"{GREEN}{BOLD}✓ ALL PROJECTS PASSED - {total_files} files validated{RESET}")
        else:
            print(
                f"{RED}{BOLD}✗ VALIDATION FAILED - {total_failed}/{total_files} files have issues{RESET}"
            )
        print(f"{CYAN}{BOLD}{'='*60}{RESET}\n")

    sys.exit(0 if all_success else 1)


if __name__ == "__main__":
    main()
