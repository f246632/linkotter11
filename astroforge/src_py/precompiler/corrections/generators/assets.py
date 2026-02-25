"""Assets correction generator.

Generates automated corrections for asset validation issues:
- ASSET001: Missing images → create placeholder or update path
- ASSET002: Broken asset paths → fix path or remove reference

This module provides the AssetsCorrectionGenerator class that produces
Correction objects for issues detected by the Assets detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"home": {...}}
    >>> generator = AssetsCorrectionGenerator(config_dir, all_pages)
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="Assets",
    ...     rule_id="ASSET001",
    ...     message="Image file not found: images/hero.jpg",
    ...     affected_file="pages/home.yaml",
    ...     field_path="sections[0].image"
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.safety
    'review'

"""

from pathlib import Path
from typing import Any

import yaml

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.rules.base import Issue


class AssetsCorrectionGenerator:
    """Generates corrections for asset validation issues.

    Handles automatic correction generation for missing images and broken
    asset paths, as well as missing alt text for accessibility.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        diff_gen: DiffGenerator instance for creating unified diffs

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"home": {"page_id": "home"}}
        >>> generator = AssetsCorrectionGenerator(config_dir, pages)
        >>> correction = generator.generate_correction(asset001_issue)
        >>> correction is not None
        True

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any]) -> None:
        """Initialize the assets correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used for asset path validation.

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for an assets issue.

        Routes to specific correction methods based on rule_id:
        - ASSET001: Missing image files
        - ASSET002: Missing alt text

        Args:
        ----
            issue: The detected assets issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="ERROR",
            ...     category="Assets",
            ...     rule_id="ASSET001",
            ...     message="Image file not found: logo.png",
            ...     affected_file="pages/home.yaml",
            ...     field_path="logo"
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction.safety
            'review'

        """
        if issue.rule_id == "ASSET001":
            return self._correct_missing_image(issue)
        elif issue.rule_id == "ASSET002":
            return self._correct_missing_alt_text(issue)
        else:
            return None

    def _correct_missing_image(self, issue: Issue) -> Correction | None:
        """Correct missing image file (ASSET001).

        Adds comment about missing image file with suggestions. Cannot auto-create
        images as they are binary assets requiring design work.

        Args:
        ----
            issue: ASSET001 issue with missing image file

        Returns:
        -------
            Correction to add comment about missing image, or None if file
            cannot be read.

        Notes:
        -----
            - Safety: "review" (user must provide actual image file)
            - Cannot auto-create images (binary assets)
            - Adds comment with path where image should be placed

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Extract image path from message
        # Message format: "Image file not found: images/hero.jpg"
        import re

        match = re.search(r"not found: (.+)$", issue.message)
        if not match:
            return None

        missing_path = match.group(1).strip()

        # Add comment about missing image
        comment = f"# FIXME: Missing image file\n# Expected location: {self.config_dir}/{missing_path}\n# Create the image file or update the path to an existing image"

        lines = old_content.split("\n")
        new_lines = []
        comment_added = False

        # Find the line with the image path
        for i, line in enumerate(lines):
            if not comment_added and missing_path in line and ":" in line:
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment.replace("\n", f"\n{' ' * indent}"))
                comment_added = True
            new_lines.append(line)

        if not comment_added:
            new_lines.insert(0, comment)

        new_content = "\n".join(new_lines)

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment about missing image file '{missing_path}'",
            safety="review",
            rationale=f"Image file not found at '{missing_path}'. Added comment with expected location. Create the image file or update the path.",
        )

    def _correct_missing_alt_text(self, issue: Issue) -> Correction | None:
        """Correct missing alt text (ASSET002).

        Adds alt text field with placeholder value for accessibility.

        Args:
        ----
            issue: ASSET002 issue with missing alt text

        Returns:
        -------
            Correction to add alt text field, or None if file cannot be read.

        Notes:
        -----
            - Safety: "safe" (adds accessibility field, improves compliance)
            - Adds placeholder alt text with [DESCRIBE] marker
            - User should replace with actual image description

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Parse YAML
        try:
            data = yaml.safe_load(old_content)
        except yaml.YAMLError:
            return None

        if not issue.field_path:
            return None

        # Determine the alt field name from the image field
        # Extract image field name from message
        # Message format: "Image 'logo' missing alt text"
        import re

        match = re.search(r"Image '([^']+)'", issue.message)
        if not match:
            return None

        image_field = match.group(1)
        alt_field = f"{image_field}_alt"

        # Navigate to the parent object containing the image field
        # Parse field_path to navigate nested structure
        parts = issue.field_path.replace("]", "").replace("[", ".").split(".")
        current = data

        for i, part in enumerate(parts[:-1]):
            if part.isdigit():
                current = current[int(part)]
            elif part in current:
                current = current[part]
            else:
                return None

        # Current is now the object containing the image field
        if not isinstance(current, dict):
            return None

        # Add alt text field with placeholder
        image_filename = current.get(image_field, "image")
        if isinstance(image_filename, str):
            # Extract filename without path/extension for description
            filename_only = Path(image_filename).stem.replace("-", " ").replace("_", " ").title()
            placeholder_alt = f"[DESCRIBE] {filename_only}"
        else:
            placeholder_alt = "[DESCRIBE] Image description needed"

        current[alt_field] = placeholder_alt

        # Generate new YAML
        new_content = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add alt text field '{alt_field}' with placeholder for accessibility",
            safety="safe",
            rationale=f"Image '{image_field}' missing alt text for accessibility. Added '{alt_field}' field with placeholder. Replace [DESCRIBE] marker with actual image description.",
        )
