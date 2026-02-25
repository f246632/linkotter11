"""Asset validation rules.

Detects:
- Missing image files (broken asset paths)
- Missing alt text (accessibility issues)
"""

from pathlib import Path
from typing import Any, Literal

from .base import CATEGORY_ASSETS, Issue


class MissingImageFileRule:
    """Detect image references pointing to non-existent files.

    Check all image fields:
    - hero.image
    - features[].icon
    - team[].photo
    - logo
    - og_image
    - Any field ending in '_image', '_icon', '_photo'

    Validate paths relative to config/<project>/

    Rule ID: ASSET001
    Severity: ERROR

    Example:
        >>> rule = MissingImageFileRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {
        ...             "page_id": "home",
        ...             "sections": [
        ...                 {
        ...                     "type": "hero",
        ...                     "image": "images/hero.jpg"  # File doesn't exist
        ...                 }
        ...             ]
        ...         }
        ...     },
        ...     "project_root": "/path/to/config/mysite"
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'ERROR'
        >>> "hero.jpg" in issues[0].message
        True
    """

    rule_id = "ASSET001"
    category = CATEGORY_ASSETS
    description = "Detect image references pointing to non-existent files"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for missing image files.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for missing images
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})
        project_root = config_data.get("project_root", "")

        # Check all pages
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            page_issues = self._check_page_images(page_data, page_file, project_root)
            issues.extend(page_issues)

        # Check collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                item_issues = self._check_page_images(item, item_file, project_root)
                issues.extend(item_issues)

        return issues

    def _check_page_images(
        self, data: dict[str, Any], file_path: str, project_root: str
    ) -> list[Issue]:
        """Check images in a page or collection item.

        Args:
            data: Page or item data
            file_path: Path to config file
            project_root: Root directory for asset validation

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        # Common image fields
        image_fields = ["logo", "og_image", "favicon", "image"]

        for field in image_fields:
            if field in data:
                image_path = data[field]
                if isinstance(image_path, str) and not self._image_exists(image_path, project_root):
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Image file not found: {image_path}",
                            affected_file=file_path,
                            field_path=field,
                            proposed_fix=f"Create image file at {image_path} or update reference",
                        )
                    )

        # Check sections for nested images
        sections = data.get("sections", [])
        for idx, section in enumerate(sections):
            section_issues = self._check_section_images(section, file_path, project_root, idx)
            issues.extend(section_issues)

        return issues

    def _check_section_images(
        self, section: dict[str, Any], file_path: str, project_root: str, section_idx: int
    ) -> list[Issue]:
        """Check images in a section.

        Args:
            section: Section data
            file_path: Path to config file
            project_root: Root directory
            section_idx: Section index

        Returns:
            List of issues
        """
        issues: list[Issue] = []

        # Check common section image fields
        image_fields = ["image", "icon", "photo", "background_image"]

        for field in image_fields:
            if field in section:
                image_path = section[field]
                if isinstance(image_path, str) and not self._image_exists(image_path, project_root):
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "ERROR"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Image file not found: {image_path}",
                            affected_file=file_path,
                            field_path=f"sections[{section_idx}].{field}",
                            proposed_fix=f"Create image file at {image_path} or update reference",
                        )
                    )

        # Check arrays of items with images (features, team, etc.)
        array_fields = ["features", "team", "items", "gallery"]
        for array_field in array_fields:
            if array_field in section:
                items = section[array_field]
                if isinstance(items, list):
                    for item_idx, item in enumerate(items):
                        if isinstance(item, dict):
                            for img_field in ["image", "icon", "photo"]:
                                if img_field in item:
                                    image_path = item[img_field]
                                    if isinstance(image_path, str) and not self._image_exists(
                                        image_path, project_root
                                    ):
                                        severity_lit: Literal["ERROR", "WARNING", "SUGGESTION"] = (
                                            "ERROR"
                                        )
                                        issues.append(
                                            Issue(
                                                severity=severity_lit,
                                                category=self.category,
                                                rule_id=self.rule_id,
                                                message=f"Image file not found: {image_path}",
                                                affected_file=file_path,
                                                field_path=f"sections[{section_idx}].{array_field}[{item_idx}].{img_field}",
                                                proposed_fix=f"Create image file at {image_path} or update reference",
                                            )
                                        )

        return issues

    def _image_exists(self, image_path: str, project_root: str) -> bool:
        """Check if image file exists.

        Args:
            image_path: Relative path to image
            project_root: Root directory

        Returns:
            True if file exists, False otherwise
        """
        if not project_root:
            # If no project root provided, skip validation
            return True

        full_path = Path(project_root) / image_path
        return full_path.exists() and full_path.is_file()


class MissingAltTextRule:
    """Detect images without alt text (accessibility).

    All images must have alt text for accessibility.
    Exception: Decorative images can have alt="" (empty string is OK).

    Rule ID: ASSET002
    Severity: WARNING

    Example:
        >>> rule = MissingAltTextRule()
        >>> config = {
        ...     "pages": {
        ...         "home": {
        ...             "sections": [
        ...                 {
        ...                     "type": "hero",
        ...                     "image": "hero.jpg"
        ...                     # Missing alt text!
        ...                 }
        ...             ]
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'WARNING'
        >>> "alt" in issues[0].message.lower()
        True
    """

    rule_id = "ASSET002"
    category = CATEGORY_ASSETS
    description = "Detect images without alt text (accessibility)"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for missing alt text.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for missing alt text
        """
        issues: list[Issue] = []

        pages = config_data.get("pages", {})

        # Check all pages
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            page_issues = self._check_page_alt_text(page_data, page_file)
            issues.extend(page_issues)

        # Check collection items
        collection_items = config_data.get("collection_items", {})
        for collection_id, items in collection_items.items():
            for item in items:
                item_id = item.get("item_id", "unknown")
                item_file = f"pages/{collection_id}-colllection/{item_id}.yaml"
                item_issues = self._check_page_alt_text(item, item_file)
                issues.extend(item_issues)

        return issues

    def _check_page_alt_text(self, data: dict[str, Any], file_path: str) -> list[Issue]:
        """Check alt text in a page or collection item.

        Args:
            data: Page or item data
            file_path: Path to config file

        Returns:
            List of issues found
        """
        issues: list[Issue] = []

        # Check top-level images
        image_fields = ["logo", "og_image", "image"]

        for field in image_fields:
            if field in data and isinstance(data[field], str):
                # Check if alt text field exists
                alt_field = f"{field}_alt"
                if alt_field not in data:
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Image '{field}' missing alt text",
                            affected_file=file_path,
                            field_path=field,
                            proposed_fix=f"Add '{alt_field}' field with descriptive text",
                        )
                    )

        # Check sections
        sections = data.get("sections", [])
        for idx, section in enumerate(sections):
            section_issues = self._check_section_alt_text(section, file_path, idx)
            issues.extend(section_issues)

        return issues

    def _check_section_alt_text(
        self, section: dict[str, Any], file_path: str, section_idx: int
    ) -> list[Issue]:
        """Check alt text in section.

        Args:
            section: Section data
            file_path: Path to config file
            section_idx: Section index

        Returns:
            List of issues
        """
        issues: list[Issue] = []

        # Check section-level images
        image_fields = ["image", "background_image"]

        for field in image_fields:
            if field in section and isinstance(section[field], str):
                alt_field = f"{field}_alt"
                if alt_field not in section:
                    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                    issues.append(
                        Issue(
                            severity=severity,
                            category=self.category,
                            rule_id=self.rule_id,
                            message=f"Section image '{field}' missing alt text",
                            affected_file=file_path,
                            field_path=f"sections[{section_idx}].{field}",
                            proposed_fix=f"Add 'sections[{section_idx}].{alt_field}' field",
                        )
                    )

        # Check arrays of items with images
        array_fields = ["features", "team", "items", "gallery"]
        for array_field in array_fields:
            if array_field in section:
                items = section[array_field]
                if isinstance(items, list):
                    for item_idx, item in enumerate(items):
                        if isinstance(item, dict):
                            for img_field in ["image", "icon", "photo"]:
                                if img_field in item and isinstance(item[img_field], str):
                                    alt_field = f"{img_field}_alt"
                                    if alt_field not in item:
                                        severity_lit: Literal["ERROR", "WARNING", "SUGGESTION"] = (
                                            "WARNING"
                                        )
                                        issues.append(
                                            Issue(
                                                severity=severity_lit,
                                                category=self.category,
                                                rule_id=self.rule_id,
                                                message=f"Item image '{img_field}' missing alt text",
                                                affected_file=file_path,
                                                field_path=f"sections[{section_idx}].{array_field}[{item_idx}].{img_field}",
                                                proposed_fix=f"Add '{alt_field}' field to item",
                                            )
                                        )

        return issues
