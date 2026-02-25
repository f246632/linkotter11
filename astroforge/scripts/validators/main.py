"""
AstroForge Comprehensive Validation Orchestrator.

Runs all validation phases:
1. Config Validation - YAML structure, translations, slugs
2. Output Validation - Generated pages, hreflang, canonical tags
3. Structured Data Validation - JSON-LD correctness
4. Style Validation - CSS class coverage in components

Python 3.14.2 features:
- Modern type hints (list[T], dict[K, V], str | None)
- pathlib.Path throughout
- F-string formatting
- Comprehensive function docstrings

Usage:
    python -m scripts.validators.main [--project PROJECT_NAME] [--skip-output]
"""
import argparse
import sys
from pathlib import Path

from scripts.validators.comprehensive_validator import ComprehensiveValidator
from scripts.validators.config_validator import ConfigValidator
from scripts.validators.output_validator import OutputValidator
from scripts.validators.structured_data_validator import (
    StructuredDataIntegrityValidator,
    StructuredDataValidator,
)
from scripts.validators.style_validator import validate_project_styles
from scripts.validators.validation_logger import (
    Colors,
    ValidationResult,
    print_validation_summary,
    setup_validation_logger,
)

# Ensure project root is in path
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================================
# Project Discovery
# ============================================================================


def discover_projects(config_root: str | Path) -> list[str]:
    """
    Discover all projects in the config directory.

    A project is identified by having a site_config.yaml file.

    Args:
        config_root: Path to the config directory

    Returns:
        Sorted list of project names (directory names)
    """
    projects = []
    config_path = Path(config_root)

    if not config_path.exists():
        return projects

    for item in config_path.iterdir():
        if item.is_dir():
            site_config = item / "site_config.yaml"
            if site_config.exists():
                projects.append(item.name)

    return sorted(projects)


def load_site_config(project_config_dir: str | Path) -> dict | None:
    """
    Load and parse site_config.yaml for a project.

    Args:
        project_config_dir: Path to the project's config directory

    Returns:
        Parsed site configuration as dictionary, or None if loading fails
    """
    import yaml

    config_path = Path(project_config_dir)
    site_config_path = config_path / "site_config.yaml"

    if not site_config_path.exists():
        return None

    try:
        with site_config_path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception:
        return None


# ============================================================================
# Project Validation
# ============================================================================


def validate_project(
    project_name: str,
    config_root: str | Path,
    output_root: str | Path,
    logger,
    skip_output: bool = False,
) -> ValidationResult:
    """
    Run all validations for a single project.

    Args:
        project_name: Name of the project (directory name)
        config_root: Root path to config/ directory
        output_root: Root path to output/ directory
        logger: Logger instance
        skip_output: If True, skip output and structured data validation

    Returns:
        Combined ValidationResult for all phases
    """
    result = ValidationResult()

    config_root_path = Path(config_root)
    output_root_path = Path(output_root)
    project_config_dir = config_root_path / project_name

    # Output directory can be either:
    # 1. output/<project>/dist/ (if Astro build was run)
    # 2. output/<project>/ (if using pre-built output)
    # 3. output/<project_id>/ (if project_name differs from config folder name)
    # Check for output_name from site_config which may differ from folder name
    site_config_temp = load_site_config(project_config_dir)
    output_project_name = (
        site_config_temp.get("project_name", project_name) if site_config_temp else project_name
    )
    # Convert project name to folder-safe format (replace spaces with underscores)
    output_project_name = output_project_name.replace(" ", "_").replace("-", "_").lower()

    # Try different possible output locations
    possible_output_dirs = [
        output_root_path / project_name / "dist",
        output_root_path / project_name,
        output_root_path / output_project_name / "dist",
        output_root_path / output_project_name,
    ]

    project_output_dir: Path | None = None
    for possible_dir in possible_output_dirs:
        if possible_dir.exists():
            # Check if it contains HTML files
            html_check = list(possible_dir.glob("*.html")) or list(possible_dir.glob("**/*.html"))
            if html_check:
                project_output_dir = possible_dir
                break

    if not project_output_dir:
        project_output_dir = output_root_path / project_name / "dist"  # Default fallback

    logger.info(f"\n{'#' * 70}")
    logger.info(f"  PROJECT: {project_name}")
    logger.info(f"{'#' * 70}")

    # Load site config to get languages and domain
    site_config = load_site_config(project_config_dir)

    if not site_config:
        result.add_error("PROJECT", f"Cannot load site_config.yaml for project '{project_name}'")
        return result

    # Extract configuration
    languages = []
    for lang in site_config.get("languages", []):
        if isinstance(lang, dict) and "code" in lang:
            languages.append(lang["code"])

    if not languages:
        result.add_error("PROJECT", f"No languages configured for project '{project_name}'")
        return result

    default_language = languages[0]
    site_domain = str(site_config.get("site_domain", "")).rstrip("/")
    is_demo_project = site_config.get("is_demo_project", False)

    # Get structured data strictness level (1=lenient, 2=standard, 3=strict)
    structured_data_config = site_config.get("structured_data", {})
    strictness_level = structured_data_config.get("strictness", 2)  # Default to standard
    if is_demo_project and strictness_level > 1:
        strictness_level = 1  # Demo projects use lenient validation

    logger.info(f"  Languages: {languages}")
    logger.info(f"  Default language: {default_language}")
    logger.info(f"  Site domain: {site_domain}")

    strictness_desc = {1: "lenient", 2: "standard", 3: "strict"}.get(strictness_level, "standard")
    logger.info(f"  Schema.org strictness: Level {strictness_level} ({strictness_desc})")

    if is_demo_project:
        logger.info("  Demo project: Yes (some validations will be relaxed)")
    if project_output_dir and project_output_dir.exists():
        logger.info(f"  Output directory: {project_output_dir}")

    # ========================================
    # PHASE 1: Config Validation
    # ========================================
    logger.info(f"\n{'=' * 60}")
    logger.info("  PHASE 1: CONFIG VALIDATION")
    logger.info(f"{'=' * 60}")

    config_validator = ConfigValidator(str(project_config_dir), logger)
    config_result = config_validator.validate_all()
    result.merge(config_result)

    if not config_result.is_valid():
        logger.error(
            f"\n{Colors.RED}Config validation failed - fix config issues before generating{Colors.ENDC}"
        )
        return result

    # ========================================
    # PHASE 1.5: COMPREHENSIVE VALIDATION
    # ========================================
    logger.info(f"\n{'=' * 60}")
    logger.info("  PHASE 1.5: COMPREHENSIVE VALIDATION")
    logger.info(f"{'=' * 60}")

    comprehensive_validator = ComprehensiveValidator(str(project_config_dir), logger)
    comprehensive_result = comprehensive_validator.validate_all()
    result.merge(comprehensive_result)

    # ========================================
    # PHASE 2: Output Validation (if exists)
    # ========================================
    if skip_output:
        logger.info(
            f"\n{Colors.YELLOW}Skipping output validation (--skip-output flag){Colors.ENDC}"
        )
    elif project_output_dir is None or not project_output_dir.exists():
        logger.info(
            f"\n{Colors.YELLOW}Output directory not found for project '{project_name}'{Colors.ENDC}"
        )
        searched_paths = ", ".join(str(p) for p in possible_output_dirs)
        logger.info(f"Searched in: {searched_paths}")
        logger.info("Run 'just web' to generate the site first")
    else:
        logger.info(f"\n{'=' * 60}")
        logger.info("  PHASE 2: OUTPUT VALIDATION")
        logger.info(f"{'=' * 60}")

        output_validator = OutputValidator(
            output_dir=str(project_output_dir),
            site_domain=site_domain,
            languages=languages,
            default_language=default_language,
            logger=logger,
            is_demo_project=is_demo_project,
        )
        output_result = output_validator.validate_all()
        result.merge(output_result)

        # ========================================
        # PHASE 3: Structured Data Validation
        # ========================================
        logger.info(f"\n{'=' * 60}")
        logger.info("  PHASE 3: STRUCTURED DATA VALIDATION")
        logger.info(f"{'=' * 60}")

        sd_validator = StructuredDataValidator(
            output_dir=str(project_output_dir),
            site_domain=site_domain,
            languages=languages,
            default_language=default_language,
            logger=logger,
            strictness_level=strictness_level,
        )
        sd_result = sd_validator.validate_all()
        result.merge(sd_result)

        # Cross-language consistency check
        integrity_validator = StructuredDataIntegrityValidator(
            output_dir=str(project_output_dir), languages=languages, logger=logger
        )
        integrity_result = integrity_validator.validate_cross_language_consistency()
        result.merge(integrity_result)

        # ========================================
        # PHASE 4: Style Validation
        # ========================================
        logger.info(f"\n{'=' * 60}")
        logger.info("  PHASE 4: STYLE VALIDATION")
        logger.info(f"{'=' * 60}")

        # Determine the output source directory
        # Try multiple possible locations (project_name vs output_project_name)
        possible_source_dirs = [
            output_root_path / project_name / "source_code",
            output_root_path / output_project_name / "source_code",
            project_output_dir.parent / "source_code" if project_output_dir else None,
        ]

        output_source_dir: Path | None = None
        for source_dir in possible_source_dirs:
            if source_dir and source_dir.exists():
                output_source_dir = source_dir
                break

        if output_source_dir:
            # Determine the project output directory for style validation
            project_out_dir = output_source_dir.parent
            style_result = validate_project_styles(
                output_dir=str(project_out_dir),
                config_dir=str(project_config_dir),
                global_config_dir=str(config_root_path),
                logger=logger,
                strict_mode=True,  # Missing styles cause validation failure
            )
            result.merge(style_result)
        else:
            logger.info(
                f"  {Colors.YELLOW}Skipping style validation - source_code directory not found{Colors.ENDC}"
            )

    return result


# ============================================================================
# Main Entry Point
# ============================================================================


def main() -> None:
    """Main entry point for the validation orchestrator."""
    parser = argparse.ArgumentParser(
        description="AstroForge Comprehensive Validation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Validate all projects
  %(prog)s --project mysite         # Validate specific project
  %(prog)s --skip-output            # Validate configs only (no output)
  %(prog)s --project mysite --log-file custom.log
        """,
    )
    parser.add_argument(
        "--project", "-p", type=str, metavar="NAME", help="Validate a specific project only"
    )
    parser.add_argument(
        "--skip-output",
        action="store_true",
        help="Skip output and structured data validation (config only)",
    )
    parser.add_argument(
        "--log-file",
        type=str,
        metavar="PATH",
        default="validation_report.log",
        help="Path to log file (default: validation_report.log)",
    )

    args = parser.parse_args()

    # Setup paths
    config_root = PROJECT_ROOT / "config"
    output_root = PROJECT_ROOT / "output"
    log_file = PROJECT_ROOT / args.log_file

    # Setup logger
    logger = setup_validation_logger(str(log_file))

    # Print header
    logger.info("")
    logger.info("╔" + "═" * 68 + "╗")
    logger.info("║" + " " * 15 + "ASTROFORGE VALIDATION SYSTEM" + " " * 25 + "║")
    logger.info("║" + " " * 68 + "║")
    logger.info("║  Validates: Config • Output • Structured Data • Styles" + " " * 12 + "║")
    logger.info("╚" + "═" * 68 + "╝")
    logger.info("")

    # Discover projects
    if args.project:
        projects = [args.project]
        project_config_dir = config_root / args.project
        if not project_config_dir.exists():
            logger.error(f"Project not found: {args.project}")
            logger.error(f"Expected directory: {project_config_dir}")
            sys.exit(1)
    else:
        projects = discover_projects(config_root)

    if not projects:
        logger.error("No projects found in config/ directory")
        logger.error("Ensure each project has a site_config.yaml file")
        sys.exit(1)

    logger.info(f"Projects to validate: {projects}")

    # Validate each project
    all_results: dict[str, ValidationResult] = {}

    for project in projects:
        project_result = validate_project(
            project_name=project,
            config_root=config_root,
            output_root=output_root,
            logger=logger,
            skip_output=args.skip_output,
        )
        all_results[project] = project_result

    # ========================================
    # FINAL SUMMARY
    # ========================================
    logger.info("\n")
    logger.info("╔" + "═" * 68 + "╗")
    logger.info("║" + " " * 20 + "VALIDATION SUMMARY" + " " * 30 + "║")
    logger.info("╚" + "═" * 68 + "╝")

    overall_success = True

    for project, result in all_results.items():
        print_validation_summary(result, logger, f"Project: {project}")

        if not result.is_valid():
            overall_success = False

    # Final status
    logger.info("\n" + "=" * 70)
    if overall_success:
        logger.info(f"{Colors.GREEN}{Colors.BOLD}  ✓ ALL VALIDATIONS PASSED{Colors.ENDC}")
    else:
        logger.info(
            f"{Colors.RED}{Colors.BOLD}  ✗ VALIDATION FAILED - See errors above{Colors.ENDC}"
        )
    logger.info("=" * 70)

    logger.info(f"\nFull validation report written to: {log_file}")

    # Exit with appropriate code
    sys.exit(0 if overall_success else 1)


if __name__ == "__main__":
    main()
