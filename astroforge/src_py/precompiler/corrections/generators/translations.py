"""Translations correction generator.

Generates automated corrections for translation validation issues:
- TRANS001: Missing translations → copy from default language with [TRANSLATE] marker
- TRANS002: Incomplete hreflang → generate missing language variants

This module provides the TranslationsCorrectionGenerator class that produces
Correction objects for issues detected by the Translations detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"home": {...}}
    >>> languages = ["en", "hr", "de"]
    >>> generator = TranslationsCorrectionGenerator(config_dir, all_pages, languages)
    >>> issue = Issue(
    ...     severity="ERROR",
    ...     category="Translations",
    ...     rule_id="TRANS001",
    ...     message="Missing translation for 'title' in language 'hr'",
    ...     affected_file="pages/home.yaml",
    ...     field_path="title.hr"
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.safety
    'safe'

"""

from pathlib import Path
from typing import Any

import yaml

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.rules.base import Issue


class TranslationsCorrectionGenerator:
    """Generates corrections for translation validation issues.

    Handles automatic correction generation for missing translations and
    incomplete hreflang configurations.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        languages: List of configured language codes (e.g., ["en", "hr", "de"])
        diff_gen: DiffGenerator instance for creating unified diffs

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"home": {"page_id": "home"}}
        >>> langs = ["en", "hr"]
        >>> generator = TranslationsCorrectionGenerator(config_dir, pages, langs)
        >>> correction = generator.generate_correction(trans001_issue)
        >>> "[TRANSLATE]" in correction.new_content
        True

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any], languages: list[str]) -> None:
        """Initialize the translations correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used for generating translation templates.
            languages: List of ISO 639-1 language codes configured for the site
                (e.g., ["en", "hr", "de"]).

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.languages = languages
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for a translations issue.

        Routes to specific correction methods based on rule_id:
        - TRANS001: Missing translations
        - TRANS002: Incomplete hreflang

        Args:
        ----
            issue: The detected translations issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="ERROR",
            ...     category="Translations",
            ...     rule_id="TRANS001",
            ...     message="Missing translation for 'description' in language 'hr'",
            ...     affected_file="pages/about.yaml",
            ...     field_path="description.hr"
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction is not None
            True

        """
        if issue.rule_id == "TRANS001":
            return self._correct_missing_translation(issue)
        elif issue.rule_id == "TRANS002":
            return self._correct_incomplete_hreflang(issue)
        else:
            return None

    def _correct_missing_translation(self, issue: Issue) -> Correction | None:
        """Correct missing translation (TRANS001).

        Adds missing translation by copying from the default language (first
        configured language) and adding a [TRANSLATE] marker for human review.

        Args:
        ----
            issue: TRANS001 issue with missing translation

        Returns:
        -------
            Correction to add placeholder translation, or None if file cannot
            be read or default language value not found.

        Notes:
        -----
            - Safety: "safe" (adds placeholder, doesn't modify existing content)
            - Uses first language in config as source for translation
            - Adds [TRANSLATE] marker to indicate human translation needed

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

        # Parse field_path to get field name and missing language
        # Format: "field_name.missing_lang" (e.g., "title.hr")
        parts = issue.field_path.split(".")
        if len(parts) < 2:
            return None

        missing_lang = parts[-1]
        field_path_parts = parts[:-1]

        # Navigate to the field
        current = data
        for part in field_path_parts:
            if part.startswith("[") and part.endswith("]"):
                # Array index
                idx = int(part[1:-1])
                current = current[idx]
            else:
                current = current.get(part, {})

        if not isinstance(current, dict):
            return None

        # Get default language value (first configured language)
        default_lang = self.languages[0] if self.languages else "en"
        default_value = current.get(default_lang)

        if not default_value:
            # No default language value to copy from
            return None

        # Add translation with [TRANSLATE] marker
        if isinstance(default_value, str):
            current[missing_lang] = f"[TRANSLATE] {default_value}"
        else:
            # Non-string value, just copy as-is with note
            current[missing_lang] = default_value

        # Generate new YAML
        new_content = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)

        diff = self.diff_gen.generate_diff(old_content, new_content, issue.affected_file)

        field_name = ".".join(field_path_parts)
        return Correction(
            issue=issue,
            action="modify_file",
            target_file=issue.affected_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add placeholder translation for '{field_name}' in '{missing_lang}' with [TRANSLATE] marker",
            safety="safe",
            rationale=f"Missing translation for '{field_name}' in language '{missing_lang}'. Added placeholder copied from '{default_lang}' with [TRANSLATE] marker for human review.",
        )

    def _correct_incomplete_hreflang(self, issue: Issue) -> Correction | None:
        """Correct incomplete hreflang (TRANS002).

        This is typically a structural issue (inconsistent array lengths across
        languages). We add a comment noting the issue rather than attempting
        automatic correction, as fixing requires understanding content context.

        Args:
        ----
            issue: TRANS002 issue with incomplete hreflang

        Returns:
        -------
            Correction to add comment about structural inconsistency, or None
            if not applicable.

        Notes:
        -----
            - Safety: "review" (structural changes need manual verification)
            - Cannot auto-fix array length mismatches without content knowledge
            - Adds comment to guide manual correction

        """
        file_path = self.config_dir / issue.affected_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        if not issue.field_path:
            return None

        # Add comment at the problematic field
        # Extract the field path for comment placement
        comment = (
            f"# FIXME: Translation structure inconsistency at {issue.field_path}\n# {issue.message}"
        )

        # Try to insert comment before the field path line
        lines = old_content.split("\n")
        field_key = issue.field_path.split(".")[-1] if "." in issue.field_path else issue.field_path

        new_lines = []
        comment_added = False

        for i, line in enumerate(lines):
            # Look for the field key in the line
            if not comment_added and field_key in line and ":" in line:
                # Add comment before this line
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment.replace("\n", f"\n{' ' * indent}"))
                comment_added = True
            new_lines.append(line)

        if not comment_added:
            # Couldn't find field, add comment at top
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
            preview=f"Add comment about translation structure inconsistency at '{issue.field_path}'",
            safety="review",
            rationale=f"Translation structure inconsistency detected: {issue.message}. Added comment for manual review and correction.",
        )
