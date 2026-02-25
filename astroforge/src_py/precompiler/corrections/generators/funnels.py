"""Funnels correction generator.

Generates automated corrections for sales funnel validation issues:
- FUNNEL001: Missing funnel stages → define stage structure
- FUNNEL002: Missing CTAs → add CTA components

This module provides the FunnelsCorrectionGenerator class that produces
Correction objects for issues detected by the Funnels detection rules.

Example:
-------
    >>> from src_py.precompiler.rules.base import Issue
    >>> from pathlib import Path
    >>> config_dir = Path("config/mysite")
    >>> all_pages = {"landing": {...}}
    >>> generator = FunnelsCorrectionGenerator(config_dir, all_pages)
    >>> issue = Issue(
    ...     severity="WARNING",
    ...     category="Funnels",
    ...     rule_id="FUNNEL001",
    ...     message="Funnel 'saas-signup' missing steps: interest, decision",
    ...     affected_file="(multiple pages)",
    ...     field_path=None
    ... )
    >>> correction = generator.generate_correction(issue)
    >>> correction.safety
    'review'

"""

from pathlib import Path
from typing import Any

from src_py.precompiler.corrections.base import Correction
from src_py.precompiler.corrections.diff_generator import DiffGenerator
from src_py.precompiler.rules.base import Issue


class FunnelsCorrectionGenerator:
    """Generates corrections for sales funnel validation issues.

    Handles automatic correction generation for incomplete funnel steps
    and missing conversion CTAs.

    Attributes:
    ----------
        config_dir: Path to project config directory (e.g., config/mysite)
        all_pages: Dictionary of all page configurations by page_id
        diff_gen: DiffGenerator instance for creating unified diffs

    Example:
    -------
        >>> config_dir = Path("config/mysite")
        >>> pages = {"landing": {"page_id": "landing"}}
        >>> generator = FunnelsCorrectionGenerator(config_dir, pages)
        >>> correction = generator.generate_correction(funnel001_issue)
        >>> correction is not None
        True

    """

    def __init__(self, config_dir: Path, all_pages: dict[str, Any]) -> None:
        """Initialize the funnels correction generator.

        Args:
        ----
            config_dir: Path to project config directory (e.g., config/mysite).
                Must be absolute path or relative to working directory.
            all_pages: Dictionary mapping page_id to page configuration data.
                Used for analyzing funnel structures.

        """
        self.config_dir = config_dir
        self.all_pages = all_pages
        self.diff_gen = DiffGenerator()

    def generate_correction(self, issue: Issue) -> Correction | None:
        """Generate correction for a funnels issue.

        Routes to specific correction methods based on rule_id:
        - FUNNEL001: Incomplete funnel steps
        - FUNNEL002: Funnel without conversion goal

        Args:
        ----
            issue: The detected funnels issue to correct

        Returns:
        -------
            Correction object with proposed fix, or None if no automatic
            correction is possible for this issue type.

        Example:
        -------
            >>> issue = Issue(
            ...     severity="WARNING",
            ...     category="Funnels",
            ...     rule_id="FUNNEL001",
            ...     message="Funnel 'product-launch' missing steps: decision",
            ...     affected_file="(multiple pages)",
            ...     field_path=None
            ... )
            >>> correction = generator.generate_correction(issue)
            >>> correction.safety
            'review'

        """
        if issue.rule_id == "FUNNEL001":
            return self._correct_incomplete_funnel_steps(issue)
        elif issue.rule_id == "FUNNEL002":
            return self._correct_missing_conversion_goal(issue)
        else:
            return None

    def _correct_incomplete_funnel_steps(self, issue: Issue) -> Correction | None:
        """Correct incomplete funnel steps (FUNNEL001).

        Adds comment to the first page using the funnel with instructions
        for adding missing steps. Cannot auto-create funnel steps as they
        require specific content and design.

        Args:
        ----
            issue: FUNNEL001 issue with incomplete funnel steps

        Returns:
        -------
            Correction to add comment about missing funnel steps, or None
            if funnel ID cannot be determined.

        Notes:
        -----
            - Safety: "review" (funnel structure affects business logic)
            - Cannot auto-create funnel steps (need specific content)
            - Adds comment with AIDA model guidance

        """
        # Extract funnel_id from message
        # Message format: "Funnel 'saas-signup' missing steps: interest, decision (has: awareness, action)"
        import re

        match = re.search(r"Funnel '([^']+)' missing steps: ([^(]+)", issue.message)
        if not match:
            return None

        funnel_id = match.group(1)
        missing_steps = match.group(2).strip()

        # Find first page that uses this funnel
        target_file = None
        for page_id, page_data in self.all_pages.items():
            if self._page_uses_funnel(page_data, funnel_id):
                target_file = f"pages/{page_id}.yaml"
                break

        if not target_file:
            # No page found using this funnel
            return None

        file_path = self.config_dir / target_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Add comment about missing funnel steps
        comment = f"""# FIXME: Incomplete sales funnel '{funnel_id}'
# Missing steps: {missing_steps}
# AIDA Model requires: Awareness → Interest → Decision → Action
# Add sections with funnel_step values for missing stages:
#   - Awareness: Problem recognition, educational content
#   - Interest: Solution presentation, features, benefits
#   - Decision: Social proof, comparisons, guarantees
#   - Action: CTA, signup form, purchase button"""

        lines = old_content.split("\n")
        new_lines = []
        comment_added = False

        # Find the first section with this funnel_id
        for i, line in enumerate(lines):
            if (
                not comment_added
                and f"funnel_id: {funnel_id}" in line
                or f'funnel_id: "{funnel_id}"' in line
                or f"funnel_id: '{funnel_id}'" in line
            ):
                # Add comment before this line
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment.replace("\n", f"\n{' ' * indent}"))
                comment_added = True
            new_lines.append(line)

        if not comment_added:
            # Couldn't find funnel_id in file, add at top
            new_lines.insert(0, comment)

        new_content = "\n".join(new_lines)

        diff = self.diff_gen.generate_diff(old_content, new_content, target_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=target_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment about missing funnel steps for '{funnel_id}'",
            safety="review",
            rationale=f"Sales funnel '{funnel_id}' is incomplete. Missing steps: {missing_steps}. Added comment with AIDA model guidance for manual implementation.",
        )

    def _correct_missing_conversion_goal(self, issue: Issue) -> Correction | None:
        """Correct missing conversion goal (FUNNEL002).

        Adds comment to the Action step section suggesting CTA implementation.
        Cannot auto-create CTAs as they require specific business goals and design.

        Args:
        ----
            issue: FUNNEL002 issue with missing conversion goal

        Returns:
        -------
            Correction to add comment about missing CTA, or None if file
            cannot be read.

        Notes:
        -----
            - Safety: "review" (CTA design affects conversion rates)
            - Cannot auto-create CTAs (need business context)
            - Adds comment with CTA best practices

        """
        # Extract funnel_id from message
        # Message format: "Funnel 'saas-signup' has no conversion CTA in Action step"
        import re

        match = re.search(r"Funnel '([^']+)'", issue.message)
        if not match:
            return None

        funnel_id = match.group(1)

        # affected_file contains the file path from detection
        if not issue.affected_file or issue.affected_file == "(multiple pages)":
            # Find page with Action step for this funnel
            target_file = None
            for page_id, page_data in self.all_pages.items():
                if self._page_has_action_step(page_data, funnel_id):
                    target_file = f"pages/{page_id}.yaml"
                    break

            if not target_file:
                return None
        else:
            target_file = issue.affected_file

        file_path = self.config_dir / target_file

        if not file_path.exists():
            return None

        old_content = file_path.read_text()

        # Add comment about missing conversion CTA
        comment = f"""# FIXME: Funnel '{funnel_id}' missing conversion CTA in Action step
# Add a strong call-to-action such as:
#   - cta: {{ text: "Get Started", href: "/signup/" }}
#   - form: {{ type: "contact", submit_text: "Contact Sales" }}
#   - cta: {{ text: "Buy Now", href: "/checkout/" }}
# CTA Best Practices:
#   - Action-oriented text (verb + value)
#   - High contrast button design
#   - Clear value proposition nearby"""

        lines = old_content.split("\n")
        new_lines = []
        comment_added = False

        # Find the Action step section for this funnel
        in_action_step = False
        for i, line in enumerate(lines):
            # Check if this is the Action step for our funnel
            if (
                f"funnel_id: {funnel_id}" in line
                or f'funnel_id: "{funnel_id}"' in line
                or f"funnel_id: '{funnel_id}'" in line
            ):
                in_action_step = True

            if in_action_step and "funnel_step: action" in line:
                # Found the Action step, add comment before it
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + comment.replace("\n", f"\n{' ' * indent}"))
                comment_added = True
                in_action_step = False

            new_lines.append(line)

        if not comment_added:
            # Couldn't find Action step, add at top
            new_lines.insert(0, comment)

        new_content = "\n".join(new_lines)

        diff = self.diff_gen.generate_diff(old_content, new_content, target_file)

        return Correction(
            issue=issue,
            action="modify_file",
            target_file=target_file,
            new_content=new_content,
            old_content=old_content,
            diff=diff,
            preview=f"Add comment about missing conversion CTA for funnel '{funnel_id}'",
            safety="review",
            rationale=f"Funnel '{funnel_id}' lacks a conversion CTA in the Action step. Added comment with CTA implementation suggestions and best practices.",
        )

    def _page_uses_funnel(self, page_data: dict[str, Any], funnel_id: str) -> bool:
        """Check if page uses specified funnel.

        Args:
        ----
            page_data: Page configuration data
            funnel_id: Funnel identifier to search for

        Returns:
        -------
            True if page uses the funnel, False otherwise

        """
        # Check sections for funnel_id
        sections = page_data.get("sections", [])
        for section in sections:
            if isinstance(section, dict):
                if section.get("funnel_id") == funnel_id:
                    return True
                # Check nested items
                for key, value in section.items():
                    if isinstance(value, list):
                        for item in value:
                            if isinstance(item, dict) and item.get("funnel_id") == funnel_id:
                                return True

        return False

    def _page_has_action_step(self, page_data: dict[str, Any], funnel_id: str) -> bool:
        """Check if page has Action step for specified funnel.

        Args:
        ----
            page_data: Page configuration data
            funnel_id: Funnel identifier to search for

        Returns:
        -------
            True if page has Action step for the funnel, False otherwise

        """
        sections = page_data.get("sections", [])
        for section in sections:
            if isinstance(section, dict):
                if (
                    section.get("funnel_id") == funnel_id
                    and str(section.get("funnel_step", "")).lower() == "action"
                ):
                    return True

        return False
