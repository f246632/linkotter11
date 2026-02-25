#!/usr/bin/env python3
"""
AI Pre-flight Config Validation

Quick validation script for AI agents to check config files BEFORE running
the full generator. Catches common syntax errors early.

Usage:
    python scripts/ai_preflight_check.py <project-name>
    python scripts/ai_preflight_check.py component-showcase

Or from just:
    just ai-check <project-name>
"""

import re
import sys
from pathlib import Path
from typing import Any

import yaml

# ANSI colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


class PreflightChecker:
    """Pre-flight validation for AI-generated configs."""

    # Patterns
    PAGE_ID_PATTERN = re.compile(r"^[a-z0-9_]+$")
    SECTION_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

    # Characters that break JSON-LD when in content
    DANGEROUS_CONTENT_PATTERNS = [
        (r"```", "Code blocks (triple backticks)"),
        (r"`[^`]+`", "Inline code (backticks)"),
    ]

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def add_error(self, message: str, file: str | None = None):
        prefix = f"[{file}] " if file else ""
        self.errors.append(f"{prefix}{message}")

    def add_warning(self, message: str, file: str | None = None):
        prefix = f"[{file}] " if file else ""
        self.warnings.append(f"{prefix}{message}")

    def check_page_id(self, page_id: str, filename: str) -> bool:
        """Validate page_id uses only lowercase, numbers, underscores."""
        if not self.PAGE_ID_PATTERN.match(page_id):
            self.add_error(
                f"page_id '{page_id}' invalid. Must match ^[a-z0-9_]+$ (use underscores, not hyphens)",
                filename,
            )
            return False
        return True

    def check_section_id(self, section_id: str, section_type: str, filename: str) -> bool:
        """Validate section ID uses kebab-case."""
        if not self.SECTION_ID_PATTERN.match(section_id):
            self.add_error(
                f"Section id '{section_id}' in {section_type} invalid. Must be kebab-case (lowercase + hyphens)",
                filename,
            )
            return False
        return True

    def check_url_trailing_slash(self, url: str, context: str, filename: str) -> bool:
        """Check internal URLs end with trailing slash.

        Handles:
        - Simple paths: /about/ (valid), /about (invalid)
        - Query params: /contact/?ref=nav (valid), /contact?ref=nav (invalid)
        - Anchors: /page/#section (valid), /page#section (invalid)
        - External URLs: skipped (http://, https://)
        - Special schemes: skipped (mailto:, tel:, javascript:)
        """
        if not url:
            return True

        # Skip external URLs and special schemes
        if url.startswith(("http://", "https://", "#", "mailto:", "tel:", "javascript:")):
            return True

        # Extract path portion (before ? or #)
        path_part = url.split("?")[0].split("#")[0]

        # Check if path ends with trailing slash
        if path_part and path_part != "/" and not path_part.endswith("/"):
            self.add_error(
                f"URL '{url}' in {context} missing trailing slash (path should be '{path_part}/')",
                filename,
            )
            return False

        return True

    def check_content_for_dangerous_chars(self, content: Any, path: str, filename: str):
        """Check content for characters that break JSON-LD."""
        if isinstance(content, str):
            for pattern, description in self.DANGEROUS_CONTENT_PATTERNS:
                if re.search(pattern, content):
                    self.add_warning(
                        f"{description} found in {path}. May break JSON-LD serialization.", filename
                    )
        elif isinstance(content, dict):
            for key, value in content.items():
                self.check_content_for_dangerous_chars(value, f"{path}.{key}", filename)
        elif isinstance(content, list):
            for i, item in enumerate(content):
                self.check_content_for_dangerous_chars(item, f"{path}[{i}]", filename)

    def check_section(self, section: dict[str, Any], index: int, lang: str, filename: str):
        """Validate a single section."""
        section_type = section.get("type", "unknown")
        section_id = section.get("id")

        # Check section ID
        if section_id:
            self.check_section_id(section_id, section_type, filename)
        else:
            self.add_error(f"Section {index} ({section_type}) missing 'id' field", filename)

        # Check content for dangerous characters
        content = section.get("content", {})
        self.check_content_for_dangerous_chars(
            content, f"{lang}.sections[{index}].content", filename
        )

        # Check URLs in content
        self.check_urls_in_content(content, f"section {index} ({section_type})", filename)

    def check_urls_in_content(self, content: Any, context: str, filename: str):
        """Recursively check URLs in content."""
        if isinstance(content, dict):
            # Check direct URL fields
            for key in ["url", "cta_url", "booking_url"]:
                if key in content:
                    self.check_url_trailing_slash(content[key], f"{context}.{key}", filename)

            # Check buttons
            if "buttons" in content:
                for i, button in enumerate(content.get("buttons", [])):
                    if isinstance(button, dict) and "url" in button:
                        self.check_url_trailing_slash(
                            button["url"], f"{context}.buttons[{i}].url", filename
                        )

            # Check items with URLs
            if "items" in content:
                for i, item in enumerate(content.get("items", [])):
                    if isinstance(item, dict) and "url" in item:
                        self.check_url_trailing_slash(
                            item["url"], f"{context}.items[{i}].url", filename
                        )

            # Recurse into nested dicts
            for key, value in content.items():
                if isinstance(value, dict | list):
                    self.check_urls_in_content(value, f"{context}.{key}", filename)

        elif isinstance(content, list):
            for i, item in enumerate(content):
                self.check_urls_in_content(item, f"{context}[{i}]", filename)

    def check_page_config(self, page_path: Path) -> bool:
        """Validate a page config file."""
        filename = page_path.name

        try:
            with open(page_path) as f:
                data = yaml.safe_load(f)
        except Exception as e:
            self.add_error(f"Failed to parse YAML: {e}", filename)
            return False

        if not data:
            self.add_error("Empty or invalid YAML file", filename)
            return False

        # Check page_id
        page_id = data.get("page_id")
        if not page_id:
            self.add_error("Missing 'page_id' field", filename)
            return False

        self.check_page_id(page_id, filename)

        # Check each language block
        for key, value in data.items():
            if key in ["page_id", "is_conversion_page", "tags"]:
                continue

            # Assume it's a language code
            if isinstance(value, dict) and "sections" in value:
                sections = value.get("sections", [])
                for i, section in enumerate(sections):
                    if isinstance(section, dict):
                        self.check_section(section, i, key, filename)

        return len(self.errors) == 0

    def check_site_config(self) -> bool:
        """Validate site_config.yaml."""
        site_config_path = self.project_path / "site_config.yaml"

        if not site_config_path.exists():
            self.add_error("site_config.yaml not found")
            return False

        try:
            with open(site_config_path) as f:
                data = yaml.safe_load(f)
        except Exception as e:
            self.add_error(f"Failed to parse site_config.yaml: {e}")
            return False

        # Check required fields
        required = ["project_name", "site_domain", "languages"]
        for field in required:
            if field not in data:
                self.add_error(f"Missing required field '{field}' in site_config.yaml")

        # Check languages
        languages = data.get("languages", [])
        if not languages:
            self.add_error("No languages defined in site_config.yaml")

        # Check nav links for URL trailing slashes
        nav_links = data.get("global_nav_links", {})
        for lang, links in nav_links.items():
            if isinstance(links, dict):
                for key, link in links.items():
                    if isinstance(link, dict) and "url" in link:
                        self.check_url_trailing_slash(
                            link["url"], f"global_nav_links.{lang}.{key}", "site_config.yaml"
                        )

        return len(self.errors) == 0

    def run(self) -> tuple[bool, list[str], list[str]]:
        """Run all pre-flight checks."""
        print(f"\n{CYAN}{BOLD}AI Pre-flight Config Check{RESET}")
        print(f"Project: {self.project_path.name}\n")

        # Check site config
        print("Checking site_config.yaml...")
        self.check_site_config()

        # Check page configs
        pages_dir = self.project_path / "pages"
        if pages_dir.exists():
            page_files = list(pages_dir.glob("*.yaml"))
            print(f"Checking {len(page_files)} page config files...")

            for page_path in page_files:
                self.check_page_config(page_path)
        else:
            self.add_warning("No pages directory found")

        # Report results
        print()

        if self.errors:
            print(f"{RED}{BOLD}ERRORS ({len(self.errors)}):{RESET}")
            for error in self.errors:
                print(f"  {RED}✗{RESET} {error}")
            print()

        if self.warnings:
            print(f"{YELLOW}{BOLD}WARNINGS ({len(self.warnings)}):{RESET}")
            for warning in self.warnings:
                print(f"  {YELLOW}⚠{RESET} {warning}")
            print()

        if not self.errors and not self.warnings:
            print(f"{GREEN}{BOLD}✓ All pre-flight checks passed!{RESET}\n")
        elif not self.errors:
            print(f"{YELLOW}{BOLD}⚠ Passed with warnings. Review before proceeding.{RESET}\n")
        else:
            print(f"{RED}{BOLD}✗ Pre-flight check failed. Fix errors before generating.{RESET}\n")

        return len(self.errors) == 0, self.errors, self.warnings


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/ai_preflight_check.py <project-name>")
        print("Example: python scripts/ai_preflight_check.py component-showcase")
        sys.exit(1)

    project_name = sys.argv[1]

    # Find project path (scripts/utilities/ -> project root)
    config_dir = Path(__file__).parent.parent.parent / "config"

    # Try exact match first, then with hyphens replaced
    project_path = config_dir / project_name
    if not project_path.exists():
        # Try finding by listing directories
        for d in config_dir.iterdir():
            if d.is_dir() and d.name.replace("-", "_") == project_name.replace("-", "_"):
                project_path = d
                break

    if not project_path.exists():
        print(f"{RED}Error: Project '{project_name}' not found in config/{RESET}")
        print(f"Available projects: {[d.name for d in config_dir.iterdir() if d.is_dir()]}")
        sys.exit(1)

    checker = PreflightChecker(project_path)
    success, errors, warnings = checker.run()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
