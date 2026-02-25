"""
AstroForge Style Validation

Validates that all CSS classes used in generated components have
corresponding style definitions in master.css.

Also validates component structure:
- Sections have id={id} attribute
- Sections use container-global for consistent widths
- Sections have data-variant attribute when they accept variants

This validator helps catch:
- Components using undefined CSS classes
- Missing section-specific styles
- Orphaned CSS class references
- Missing id attributes on sections
- Missing container-global usage
"""
import os
import re
from collections import defaultdict

from scripts.validators.validation_logger import Colors, ValidationResult


class StyleValidator:
    """
    Validates CSS class coverage between components and stylesheets.

    Checks that all CSS classes used in .astro component files
    have corresponding definitions in master.css.
    """

    # CSS classes that are expected to come from external sources (Tailwind, etc.)
    EXTERNAL_CLASS_PREFIXES = {
        # Tailwind CSS utility classes
        "bg-",
        "text-",
        "font-",
        "p-",
        "px-",
        "py-",
        "pt-",
        "pb-",
        "pl-",
        "pr-",
        "m-",
        "mx-",
        "my-",
        "mt-",
        "mb-",
        "ml-",
        "mr-",
        "w-",
        "h-",
        "min-",
        "max-",
        "flex",
        "grid",
        "block",
        "inline",
        "hidden",
        "absolute",
        "relative",
        "fixed",
        "top-",
        "bottom-",
        "left-",
        "right-",
        "z-",
        "opacity-",
        "rounded",
        "border",
        "shadow",
        "overflow",
        "cursor-",
        "pointer-",
        "select-",
        "transition",
        "duration-",
        "ease-",
        "transform",
        "scale-",
        "rotate-",
        "translate-",
        "gap-",
        "space-",
        "items-",
        "justify-",
        "self-",
        "order-",
        "col-",
        "row-",
        "sr-only",
        # State classes that are dynamically added
        "is-",
        "has-",
        "active",
        "disabled",
        "hover:",
        "focus:",
        "dark:",
    }

    # Classes that are expected but may not need explicit styles
    EXPECTED_UTILITY_CLASSES = {
        "container",
        "wrapper",
        "inner",
        "content",
        "hidden",
    }

    def __init__(
        self, output_source_dir: str, css_file_path: str, logger, strict_mode: bool = False
    ):
        """
        Initialize the style validator.

        Args:
            output_source_dir: Path to the generated Astro source (e.g., output/project/source_code)
            css_file_path: Path to master.css or the project's global CSS
            logger: Logger instance for output
            strict_mode: If True, treat missing styles as errors; if False, treat as warnings
        """
        self.output_source_dir = output_source_dir
        self.css_file_path = css_file_path
        self.logger = logger
        self.strict_mode = strict_mode

        self.defined_classes: set[str] = set()
        self.used_classes: dict[str, set[str]] = defaultdict(set)  # file -> classes
        self.section_classes: dict[str, set[str]] = defaultdict(set)  # section -> classes

    def validate_all(self) -> ValidationResult:
        """
        Run all style validations.

        Returns:
            ValidationResult with any style issues found.
        """
        result = ValidationResult()

        self.logger.info("\n  Style Validation")
        self.logger.info("  " + "-" * 40)

        # Step 1: Parse CSS file to get defined classes
        self.logger.info("  Parsing CSS definitions...")
        if not self._parse_css_file():
            result.add_error(
                "STYLE",
                f"Cannot read CSS file: {self.css_file_path}",
                suggestion="Ensure master.css exists in config/ directory",
            )
            return result

        self.logger.info(f"  Found {len(self.defined_classes)} defined CSS classes")

        # Step 2: Scan components for used classes
        self.logger.info("  Scanning component files...")
        components_scanned = self._scan_component_files()

        total_used = sum(len(classes) for classes in self.used_classes.values())
        self.logger.info(
            f"  Scanned {components_scanned} components, found {total_used} class usages"
        )

        # Step 3: Find missing class definitions
        self.logger.info("  Checking for missing styles...")
        missing_styles = self._find_missing_styles()

        if missing_styles:
            self._report_missing_styles(result, missing_styles)
        else:
            self.logger.info(
                f"  {Colors.GREEN}✓ All component classes have style definitions{Colors.ENDC}"
            )
            result.add_pass()

        return result

    def _parse_css_file(self) -> bool:
        """
        Parse the CSS file and extract all class definitions.

        Returns:
            True if successful, False if file cannot be read.
        """
        if not os.path.exists(self.css_file_path):
            return False

        try:
            with open(self.css_file_path, encoding="utf-8") as f:
                css_content = f.read()
        except Exception as e:
            self.logger.error(f"  Error reading CSS file: {e}")
            return False

        # Pattern to match CSS class selectors
        # Matches: .class-name, .class_name, .className
        # Also handles: .parent .child, .class[attr], .class:pseudo
        class_pattern = r"\.([a-zA-Z_][a-zA-Z0-9_-]*)"

        matches = re.findall(class_pattern, css_content)
        self.defined_classes = set(matches)

        return True

    def _scan_component_files(self) -> int:
        """
        Scan all .astro component files for CSS class usage.

        Returns:
            Number of files scanned.
        """
        components_dir = os.path.join(self.output_source_dir, "src", "components")

        if not os.path.exists(components_dir):
            self.logger.warning(f"  Components directory not found: {components_dir}")
            return 0

        files_scanned = 0

        for root, dirs, files in os.walk(components_dir):
            for filename in files:
                if filename.endswith(".astro"):
                    file_path = os.path.join(root, filename)
                    self._extract_classes_from_file(file_path)
                    files_scanned += 1

        # Also scan pages directory for any direct class usage
        pages_dir = os.path.join(self.output_source_dir, "src", "pages")
        if os.path.exists(pages_dir):
            for root, dirs, files in os.walk(pages_dir):
                for filename in files:
                    if filename.endswith(".astro"):
                        file_path = os.path.join(root, filename)
                        self._extract_classes_from_file(file_path)
                        files_scanned += 1

        return files_scanned

    def _extract_classes_from_file(self, file_path: str):
        """Extract CSS class names from an Astro component file."""
        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()
        except Exception:
            self.logger.warning(f"  Cannot read file: {file_path}")
            return

        # Get relative path for cleaner reporting
        rel_path = os.path.relpath(file_path, self.output_source_dir)

        # Extract section name from filename (e.g., "accordion.astro" -> "accordion")
        section_name = os.path.splitext(os.path.basename(file_path))[0]

        # Pattern to match class attributes in HTML/Astro
        # Handles: class="foo bar", class={`foo ${bar}`}, class:list={['foo', 'bar']}

        # Standard class="..." attribute
        class_attr_pattern = r'class\s*=\s*["\']([^"\']+)["\']'

        # Template literal class={`...`}
        template_pattern = r"class\s*=\s*\{[`]([^`]+)[`]\}"

        # Extract from standard class attributes
        for match in re.finditer(class_attr_pattern, content):
            classes_str = match.group(1)
            # Split by whitespace and filter template expressions
            for cls in classes_str.split():
                # Skip template expressions like ${variant}
                if not cls.startswith("$") and not cls.startswith("{"):
                    # Handle conditional classes like "class ${condition ? 'a' : 'b'}"
                    cleaned = cls.strip("'\"")
                    if cleaned and not cleaned.startswith("$"):
                        self.used_classes[rel_path].add(cleaned)
                        self.section_classes[section_name].add(cleaned)

        # Extract from template literals
        for match in re.finditer(template_pattern, content):
            classes_str = match.group(1)
            # Extract static parts, ignoring ${...} expressions
            static_parts = re.sub(r"\$\{[^}]+\}", " ", classes_str)
            for cls in static_parts.split():
                cleaned = cls.strip("'\"")
                if cleaned:
                    self.used_classes[rel_path].add(cleaned)
                    self.section_classes[section_name].add(cleaned)

    def _is_external_class(self, class_name: str) -> bool:
        """Check if a class is expected from external sources (Tailwind, etc.)."""
        for prefix in self.EXTERNAL_CLASS_PREFIXES:
            if class_name.startswith(prefix) or class_name == prefix.rstrip("-"):
                return True
        return class_name in self.EXPECTED_UTILITY_CLASSES

    def _find_missing_styles(self) -> dict[str, list[str]]:
        """
        Find CSS classes used in components but not defined in CSS.

        Returns:
            Dict mapping file paths to lists of missing class names.
        """
        missing: dict[str, list[str]] = defaultdict(list)

        for file_path, classes in self.used_classes.items():
            for cls in classes:
                # Skip if it's defined or is an external/utility class
                if cls not in self.defined_classes and not self._is_external_class(cls):
                    missing[file_path].append(cls)

        return {k: sorted(v) for k, v in missing.items() if v}

    def _report_missing_styles(
        self, result: ValidationResult, missing_styles: dict[str, list[str]]
    ):
        """Report missing styles as errors or warnings."""

        # Group missing classes by section for cleaner reporting
        section_missing: dict[str, set[str]] = defaultdict(set)

        for file_path, classes in missing_styles.items():
            # Extract section name from path
            section_name = os.path.splitext(os.path.basename(file_path))[0]
            section_missing[section_name].update(classes)

        # Report by section
        for section_name, classes in sorted(section_missing.items()):
            # Build suggestion
            suggestion = f"Add styles for: {', '.join(sorted(classes))} to master.css"

            if self.strict_mode:
                result.add_error(
                    "MISSING_STYLES",
                    f"Section '{section_name}' uses {len(classes)} undefined CSS classes",
                    file_path=f"components/sections/{section_name}.astro",
                    suggestion=suggestion,
                )
            else:
                result.add_warning(
                    "MISSING_STYLES",
                    f"Section '{section_name}' uses {len(classes)} undefined CSS classes: {', '.join(sorted(classes)[:5])}{'...' if len(classes) > 5 else ''}",
                    file_path=f"components/sections/{section_name}.astro",
                    suggestion=suggestion,
                )

        # Log summary
        total_missing = sum(len(cls) for cls in section_missing.values())
        self.logger.warning(
            f"  {Colors.YELLOW}⚠ Found {total_missing} missing style definitions "
            f"in {len(section_missing)} components{Colors.ENDC}"
        )

        # List affected components
        self.logger.info("  Affected components:")
        for section_name, classes in sorted(section_missing.items()):
            self.logger.info(f"    - {section_name}: {len(classes)} missing classes")
            # Show first few missing classes
            for cls in sorted(classes)[:3]:
                self.logger.info(f"      • .{cls}")
            if len(classes) > 3:
                self.logger.info(f"      ... and {len(classes) - 3} more")


class ComponentStructureValidator:
    """
    Validates the structural integrity of Astro section components.

    Checks:
    - Every section has id={id} attribute
    - Every section uses container-global wrapper
    - Every section has data-variant attribute if it accepts variant prop
    """

    # Components that intentionally don't use container-global (full-width components)
    # or have special layout needs
    FULL_WIDTH_COMPONENTS = {
        "map-embed",  # Maps are typically full-width
        "hero-section",  # Heroes may be full-width by design
        "header",  # Header has special fixed positioning
        "footer",  # Footer has special layout
    }

    # Components that use <nav> instead of <section> (semantically correct)
    NAV_COMPONENTS = {
        "breadcrumbs",
        "blog-pagination",
    }

    def __init__(self, output_source_dir: str, logger):
        self.output_source_dir = output_source_dir
        self.logger = logger

    def validate_all(self) -> ValidationResult:
        """Run all component structure validations."""
        result = ValidationResult()

        self.logger.info("\n  Component Structure Validation")
        self.logger.info("  " + "-" * 40)

        components_dir = os.path.join(self.output_source_dir, "src", "components", "sections")

        if not os.path.exists(components_dir):
            self.logger.warning(f"  Sections directory not found: {components_dir}")
            return result

        issues_found = []
        components_checked = 0

        for filename in sorted(os.listdir(components_dir)):
            if not filename.endswith(".astro"):
                continue

            file_path = os.path.join(components_dir, filename)
            component_name = filename.replace(".astro", "")
            components_checked += 1

            issues = self._validate_component(file_path, component_name)
            if issues:
                issues_found.extend(issues)

        self.logger.info(f"  Checked {components_checked} section components")

        if issues_found:
            for issue in issues_found:
                result.add_warning(
                    "COMPONENT_STRUCTURE",
                    issue["message"],
                    file_path=issue["file"],
                    suggestion=issue.get("suggestion", ""),
                )
            self.logger.warning(
                f"  {Colors.YELLOW}⚠ Found {len(issues_found)} structural issues{Colors.ENDC}"
            )
        else:
            self.logger.info(
                f"  {Colors.GREEN}✓ All components have correct structure{Colors.ENDC}"
            )
            result.add_pass()

        return result

    def _validate_component(self, file_path: str, component_name: str) -> list[dict]:
        """Validate a single component file."""
        issues = []

        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            return [{"file": file_path, "message": f"Cannot read file: {e}"}]

        # Skip nav components (they use <nav> not <section>)
        if component_name in self.NAV_COMPONENTS:
            return issues

        # Check 1: Has id={id} on main element (section, header, footer, nav, etc.)
        # Look for patterns like: <section id={id} or <header id={id} etc.
        # Support multiple semantic elements: section, header, footer, nav, article, aside
        id_pattern = r"<(section|header|footer|nav|article|aside)[^>]*\s+id\s*=\s*\{id\}"
        has_id = bool(re.search(id_pattern, content))
        if not has_id:
            issues.append(
                {
                    "file": f"sections/{component_name}.astro",
                    "message": f"Component '{component_name}' missing id={{id}} on main element",
                    "suggestion": "Add id={{id}} to the main element (<section>, <header>, <footer>, etc.)",
                }
            )

        # Check 2: Uses container-global (unless it's a full-width component)
        if component_name not in self.FULL_WIDTH_COMPONENTS:
            has_container = "container-global" in content
            if not has_container:
                issues.append(
                    {
                        "file": f"sections/{component_name}.astro",
                        "message": f"Component '{component_name}' missing container-global wrapper",
                        "suggestion": 'Wrap content in <div class="container-global">',
                    }
                )

        # Check 3: If component accepts variant prop, it should have data-variant
        accepts_variant = bool(re.search(r"variant\s*[,}=]", content[:500]))  # Check in frontmatter
        if accepts_variant:
            has_data_variant = bool(re.search(r"data-variant\s*=", content))
            if not has_data_variant:
                issues.append(
                    {
                        "file": f"sections/{component_name}.astro",
                        "message": f"Component '{component_name}' accepts variant but missing data-variant attribute",
                        "suggestion": 'Add data-variant={{variant || "default"}} to the section element',
                    }
                )

        return issues


def validate_project_styles(
    output_dir: str, config_dir: str, global_config_dir: str, logger, strict_mode: bool = False
) -> ValidationResult:
    """
    Convenience function to validate styles for a project.

    Args:
        output_dir: Path to output/project/ directory
        config_dir: Path to config/project/ directory (for project-specific CSS)
        global_config_dir: Path to config/ directory (for global master.css)
        logger: Logger instance
        strict_mode: If True, missing styles are errors; if False, warnings

    Returns:
        ValidationResult
    """
    # Determine source directory (output/project/source_code/)
    source_dir = os.path.join(output_dir, "source_code")

    if not os.path.exists(source_dir):
        # Try without source_code subdirectory
        source_dir = output_dir

    # Find CSS file (project-specific takes priority)
    project_css = os.path.join(config_dir, "master.css")
    global_css = os.path.join(global_config_dir, "master.css")

    css_file = project_css if os.path.exists(project_css) else global_css

    if not os.path.exists(css_file):
        result = ValidationResult()
        result.add_warning(
            "STYLE",
            "No master.css found for style validation",
            suggestion=f"Ensure {global_css} exists",
        )
        return result

    result = ValidationResult()

    # Run style validation
    style_validator = StyleValidator(
        output_source_dir=source_dir, css_file_path=css_file, logger=logger, strict_mode=strict_mode
    )
    style_result = style_validator.validate_all()
    result.merge(style_result)

    # Run component structure validation
    structure_validator = ComponentStructureValidator(output_source_dir=source_dir, logger=logger)
    structure_result = structure_validator.validate_all()
    result.merge(structure_result)

    return result
