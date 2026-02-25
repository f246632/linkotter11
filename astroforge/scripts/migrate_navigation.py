#!/usr/bin/env python3
"""Navigation Migration Script - Convert global_nav_links to new navigation system.

This script migrates site_config.yaml global_nav_links to the new navigation
system defined in ADR-012 (Phase D.2.3). The new system uses multilingual
NavigationConfig in pages/home.yaml instead of site_config.yaml.

Migration Process:
1. Reads site_config.yaml to find global_nav_links
2. Converts to new NavigationConfig format (multilingual labels)
3. Creates backup of pages/home.yaml if exists
4. Writes navigation field to pages/home.yaml
5. Adds deprecation comment to site_config.yaml

Usage:
    # Single project
    poetry run python scripts/migrate_navigation.py config/project-name/

    # Batch migration (all projects in config/)
    poetry run python scripts/migrate_navigation.py config/ --batch

    # Dry run (preview changes without writing)
    poetry run python scripts/migrate_navigation.py config/project-name/ --dry-run

Work Order: WO-028
Related: ADR-012, Phase D.2.3
"""

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
CYAN = "\033[96m"
RESET = "\033[0m"


def print_header(text: str) -> None:
    """Print a formatted header."""
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}{text}{RESET}")
    print(f"{BLUE}{'='*70}{RESET}\n")


def print_success(text: str) -> None:
    """Print success message."""
    print(f"{GREEN}✓{RESET} {text}")


def print_error(text: str) -> None:
    """Print error message."""
    print(f"{RED}✗{RESET} {text}")


def print_warning(text: str) -> None:
    """Print warning message."""
    print(f"{YELLOW}⚠{RESET} {text}")


def print_info(text: str) -> None:
    """Print info message."""
    print(f"{CYAN}ℹ{RESET} {text}")


def convert_nav_links_to_navigation(
    global_nav_links: dict[str, dict[str, Any]], languages: list[dict[str, str]]
) -> dict[str, Any]:
    """Convert old global_nav_links format to new NavigationConfig format.

    Args:
        global_nav_links: Old navigation format from site_config.yaml
        languages: List of language configs with code, name, og_locale

    Returns:
        NavigationConfig dict ready to write to pages/home.yaml

    Example:
        Old format:
            global_nav_links:
              en:
                home: "home"
                about: "about"
              sl:
                home: "domov"
                about: "o-nas"

        New format:
            navigation:
              main:
                - label:
                    en: "Home"
                    sl: "Domov"
                  href: "/home/"
                  mega_menu_enabled: false
    """
    # Extract language codes
    lang_codes = [lang["code"] for lang in languages]

    # Build navigation items
    main_items = []

    # Get all nav keys from first language (assume all languages have same keys)
    if not global_nav_links or not lang_codes:
        return {"main": []}

    first_lang = lang_codes[0]
    if first_lang not in global_nav_links:
        return {"main": []}

    nav_keys = list(global_nav_links[first_lang].keys())

    for nav_key in nav_keys:
        # Build multilingual label
        label: dict[str, str] = {}
        for lang_code in lang_codes:
            if lang_code in global_nav_links:
                nav_value = global_nav_links[lang_code].get(nav_key)
                if isinstance(nav_value, str):
                    # Simple string - use page_id, capitalize for label
                    label[lang_code] = nav_key.replace("_", " ").title()
                elif isinstance(nav_value, dict) and "label" in nav_value:
                    # Complex config with explicit label
                    label[lang_code] = nav_value["label"]
                else:
                    # Fallback: capitalize nav key
                    label[lang_code] = nav_key.replace("_", " ").title()

        # Determine href (use first language's page_id)
        href = f"/{nav_key}/"
        if isinstance(global_nav_links[first_lang][nav_key], dict):
            href = global_nav_links[first_lang][nav_key].get("href", f"/{nav_key}/")

        # Create nav item
        nav_item: dict[str, Any] = {
            "label": label,
            "href": href,
            "mega_menu_enabled": False,
        }

        main_items.append(nav_item)

    return {"main": main_items}


def create_backup(file_path: Path) -> Path:
    """Create timestamped backup of a file.

    Args:
        file_path: Path to file to backup

    Returns:
        Path to backup file
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = file_path.with_suffix(f".backup_{timestamp}{file_path.suffix}")
    shutil.copy2(file_path, backup_path)
    return backup_path


def migrate_project(project_path: Path, dry_run: bool = False) -> bool:
    """Migrate a single project from old to new navigation system.

    Args:
        project_path: Path to project directory (e.g., config/project-name/)
        dry_run: If True, preview changes without writing files

    Returns:
        True if migration successful, False otherwise
    """
    print_info(f"Processing: {project_path}")

    # Validate project structure
    site_config_path = project_path / "site_config.yaml"
    pages_dir = project_path / "pages"
    home_yaml_path = pages_dir / "home.yaml"

    if not site_config_path.exists():
        print_error(f"site_config.yaml not found in {project_path}")
        return False

    if not pages_dir.exists():
        print_warning(f"pages/ directory not found, creating: {pages_dir}")
        if not dry_run:
            pages_dir.mkdir(parents=True, exist_ok=True)

    # Load site_config.yaml
    try:
        with open(site_config_path, encoding="utf-8") as f:
            site_config = yaml.safe_load(f)
    except Exception as e:
        print_error(f"Failed to load site_config.yaml: {e}")
        return False

    # Check if global_nav_links exists
    if "global_nav_links" not in site_config:
        print_warning("No global_nav_links found - already migrated or not configured")
        return True

    global_nav_links = site_config["global_nav_links"]
    if not global_nav_links:
        print_warning("global_nav_links is empty")
        return True

    # Get languages
    languages = site_config.get("languages", [])
    if not languages:
        print_error("No languages defined in site_config.yaml")
        return False

    print_info(f"Found {len(global_nav_links)} language variants")
    print_info("Converting to new NavigationConfig format...")

    # Convert navigation
    new_navigation = convert_nav_links_to_navigation(global_nav_links, languages)

    if dry_run:
        print_info("DRY RUN - Would write to home.yaml:")
        print(
            yaml.dump({"navigation": new_navigation}, default_flow_style=False, allow_unicode=True)
        )
        return True

    # Load or create home.yaml
    home_data: dict[str, Any] = {}
    if home_yaml_path.exists():
        print_info("Loading existing home.yaml")
        try:
            with open(home_yaml_path, encoding="utf-8") as f:
                home_data = yaml.safe_load(f) or {}
        except Exception as e:
            print_error(f"Failed to load home.yaml: {e}")
            return False

        # Create backup
        backup_path = create_backup(home_yaml_path)
        print_success(f"Created backup: {backup_path.name}")
    else:
        print_info("Creating new home.yaml")
        # Minimal home page structure
        home_data = {
            "page_id": "home",
            "slug": {"en": ""},  # Root page
            "page_type": "home",
            "page_title": {"en": "Home"},
            "meta_description": {"en": "Welcome to our website"},
        }

    # Check if navigation already exists
    if "navigation" in home_data:
        print_warning("home.yaml already has 'navigation' field")
        print_info("Merging with existing navigation (preserving existing)")
        # Don't overwrite existing navigation
        return True

    # Add navigation field
    home_data["navigation"] = new_navigation

    # Write home.yaml
    try:
        with open(home_yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(home_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        print_success(f"Wrote navigation to: {home_yaml_path}")
    except Exception as e:
        print_error(f"Failed to write home.yaml: {e}")
        return False

    # Add deprecation comment to site_config.yaml
    print_info("Adding deprecation notice to site_config.yaml...")
    try:
        with open(site_config_path, encoding="utf-8") as f:
            site_config_content = f.read()

        # Add comment before global_nav_links if not already present
        if "# DEPRECATED" not in site_config_content:
            deprecated_notice = (
                "\n# DEPRECATED: global_nav_links has been migrated to pages/home.yaml\n"
                "# This field will be removed in version 3.0.0 (June 2026)\n"
                "# See ADR-012 for details\n"
            )
            # Find global_nav_links line and add comment before it
            lines = site_config_content.split("\n")
            new_lines = []
            for line in lines:
                if line.strip().startswith("global_nav_links:"):
                    new_lines.append(deprecated_notice.rstrip())
                new_lines.append(line)
            site_config_content = "\n".join(new_lines)

            with open(site_config_path, "w", encoding="utf-8") as f:
                f.write(site_config_content)
            print_success("Added deprecation notice to site_config.yaml")
        else:
            print_info("Deprecation notice already present")

    except Exception as e:
        print_warning(f"Failed to add deprecation notice: {e}")
        # Non-critical, continue

    print_success(f"Migration complete for {project_path.name}")
    return True


def batch_migrate(config_dir: Path, dry_run: bool = False) -> tuple[int, int]:
    """Migrate all projects in config/ directory.

    Args:
        config_dir: Path to config/ directory
        dry_run: If True, preview changes without writing files

    Returns:
        Tuple of (successful_count, failed_count)
    """
    if not config_dir.exists() or not config_dir.is_dir():
        print_error(f"Config directory not found: {config_dir}")
        return (0, 0)

    # Find all project directories (contain site_config.yaml)
    projects = [p for p in config_dir.iterdir() if p.is_dir() and (p / "site_config.yaml").exists()]

    if not projects:
        print_warning(f"No projects found in {config_dir}")
        return (0, 0)

    print_header(f"Batch Migration - {len(projects)} projects found")

    successful = 0
    failed = 0

    for project_path in projects:
        print(f"\n{CYAN}{'─'*70}{RESET}")
        try:
            if migrate_project(project_path, dry_run=dry_run):
                successful += 1
            else:
                failed += 1
        except Exception as e:
            print_error(f"Unexpected error migrating {project_path.name}: {e}")
            failed += 1

    return (successful, failed)


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Migrate global_nav_links to new navigation system (ADR-012)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single project
  poetry run python scripts/migrate_navigation.py config/tejl-agency/

  # Batch migration
  poetry run python scripts/migrate_navigation.py config/ --batch

  # Dry run
  poetry run python scripts/migrate_navigation.py config/tejl-agency/ --dry-run
        """,
    )
    parser.add_argument(
        "path",
        type=Path,
        help="Path to project directory or config/ directory for batch mode",
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Migrate all projects in config/ directory",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without writing files",
    )

    args = parser.parse_args()

    print_header("Navigation Migration Script - ADR-012")

    if args.dry_run:
        print_warning("DRY RUN MODE - No files will be modified\n")

    try:
        if args.batch:
            successful, failed = batch_migrate(args.path, dry_run=args.dry_run)
            print(f"\n{BLUE}{'─'*70}{RESET}")
            print_header("Batch Migration Summary")
            print_success(f"Successfully migrated: {successful} projects")
            if failed > 0:
                print_error(f"Failed: {failed} projects")
            return 0 if failed == 0 else 1
        else:
            success = migrate_project(args.path, dry_run=args.dry_run)
            return 0 if success else 1

    except KeyboardInterrupt:
        print_warning("\nMigration interrupted by user")
        return 1
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback

        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
