"""Sales funnel validation rules.

Detects:
- Incomplete funnel steps (missing AIDA stages)
- Funnels without conversion goals
"""

from typing import Any, Literal

from .base import CATEGORY_FUNNELS, Issue


class IncompleteFunnelStepsRule:
    """Detect sales funnels with missing steps.

    If salesFunnelId is used across components, ensure
    complete funnel flow exists:
    - Awareness → Interest → Decision → Action

    Rule ID: FUNNEL001
    Severity: WARNING

    Example:
        >>> rule = IncompleteFunnelStepsRule()
        >>> config = {
        ...     "pages": {
        ...         "landing": {
        ...             "sections": [
        ...                 {"funnel_step": "awareness", "funnel_id": "saas-signup"},
        ...                 {"funnel_step": "action", "funnel_id": "saas-signup"}
        ...                 # Missing interest and decision steps!
        ...             ]
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> "interest" in issues[0].message.lower() or "decision" in issues[0].message.lower()
        True
    """

    rule_id = "FUNNEL001"
    category = CATEGORY_FUNNELS
    description = "Detect sales funnels with missing steps"

    # Expected funnel steps in AIDA model
    EXPECTED_STEPS = {"awareness", "interest", "decision", "action"}

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for incomplete funnel steps.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for incomplete funnels
        """
        issues: list[Issue] = []

        # Collect all funnels and their steps
        funnels: dict[str, set[str]] = {}

        pages = config_data.get("pages", {})

        # Scan all pages for funnel references
        for page_id, page_data in pages.items():
            self._collect_funnel_steps(page_data, funnels)

        # Check each funnel for completeness
        for funnel_id, steps in funnels.items():
            missing_steps = self.EXPECTED_STEPS - steps

            if missing_steps:
                missing_list = ", ".join(sorted(missing_steps))
                present_list = ", ".join(sorted(steps))
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "WARNING"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Funnel '{funnel_id}' missing steps: {missing_list} (has: {present_list})",
                        affected_file="(multiple pages)",
                        field_path=None,
                        proposed_fix=f"Add sections with funnel_step values: {missing_list} for funnel_id '{funnel_id}'",
                    )
                )

        return issues

    def _collect_funnel_steps(self, data: dict[str, Any], funnels: dict[str, set[str]]) -> None:
        """Collect funnel steps from page data.

        Args:
            data: Page or section data
            funnels: Dictionary to populate with funnel_id -> steps
        """
        # Check if this data has funnel fields
        funnel_id = data.get("funnel_id")
        funnel_step = data.get("funnel_step")

        if funnel_id and funnel_step:
            if funnel_id not in funnels:
                funnels[funnel_id] = set()
            funnels[funnel_id].add(str(funnel_step).lower())

        # Recursively check sections
        sections = data.get("sections", [])
        for section in sections:
            if isinstance(section, dict):
                self._collect_funnel_steps(section, funnels)

        # Check nested items
        for key, value in data.items():
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        self._collect_funnel_steps(item, funnels)


class FunnelWithoutConversionGoalRule:
    """Detect funnels without clear conversion CTA.

    Every sales funnel should have a conversion-focused
    CTA (contact form, purchase, signup) in the Action step.

    Rule ID: FUNNEL002
    Severity: SUGGESTION

    Example:
        >>> rule = FunnelWithoutConversionGoalRule()
        >>> config = {
        ...     "pages": {
        ...         "landing": {
        ...             "sections": [
        ...                 {
        ...                     "funnel_id": "saas-signup",
        ...                     "funnel_step": "action"
        ...                     # No CTA button!
        ...                 }
        ...             ]
        ...         }
        ...     }
        ... }
        >>> issues = rule.check(config)
        >>> len(issues)
        1
        >>> issues[0].severity
        'SUGGESTION'
        >>> "conversion" in issues[0].message.lower() or "cta" in issues[0].message.lower()
        True
    """

    rule_id = "FUNNEL002"
    category = CATEGORY_FUNNELS
    description = "Detect funnels without clear conversion goal"

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Check for funnels without conversion goals.

        Args:
            config_data: Complete site configuration

        Returns:
            List of issues for funnels without conversions
        """
        issues: list[Issue] = []

        # Collect funnels and their action steps
        funnels: dict[str, list[dict[str, Any]]] = {}

        pages = config_data.get("pages", {})

        # Scan all pages for action steps
        for page_id, page_data in pages.items():
            page_file = f"pages/{page_id}.yaml"
            self._collect_action_steps(page_data, funnels, page_file)

        # Check each funnel's action steps for conversion CTAs
        for funnel_id, action_steps in funnels.items():
            has_conversion = False

            for step_data in action_steps:
                if self._has_conversion_cta(step_data["data"]):
                    has_conversion = True
                    break

            if not has_conversion and len(action_steps) > 0:
                severity: Literal["ERROR", "WARNING", "SUGGESTION"] = "SUGGESTION"
                issues.append(
                    Issue(
                        severity=severity,
                        category=self.category,
                        rule_id=self.rule_id,
                        message=f"Funnel '{funnel_id}' has no conversion CTA in Action step",
                        affected_file=action_steps[0]["file"],
                        field_path=None,
                        proposed_fix=f"Add CTA button or form to Action step of funnel '{funnel_id}'",
                    )
                )

        return issues

    def _collect_action_steps(
        self,
        data: dict[str, Any],
        funnels: dict[str, list[dict[str, Any]]],
        file_path: str,
    ) -> None:
        """Collect action steps from page data.

        Args:
            data: Page or section data
            funnels: Dictionary to populate
            file_path: Config file path
        """
        funnel_id = data.get("funnel_id")
        funnel_step = data.get("funnel_step")

        # Check if this is an action step
        if funnel_id and funnel_step and str(funnel_step).lower() == "action":
            if funnel_id not in funnels:
                funnels[funnel_id] = []
            funnels[funnel_id].append({"data": data, "file": file_path})

        # Recursively check sections
        sections = data.get("sections", [])
        for section in sections:
            if isinstance(section, dict):
                self._collect_action_steps(section, funnels, file_path)

    def _has_conversion_cta(self, data: dict[str, Any]) -> bool:
        """Check if data contains a conversion CTA.

        Args:
            data: Section or component data

        Returns:
            True if conversion CTA found
        """
        # Check for CTA button
        if "cta" in data:
            cta = data["cta"]
            if isinstance(cta, dict):
                # Has CTA object
                return True
            elif isinstance(cta, list) and len(cta) > 0:
                # Has CTA buttons
                return True

        # Check for form
        if "form" in data or data.get("type") == "form":
            return True

        # Check for conversion-related fields (check all string values recursively)
        conversion_keywords = ["signup", "purchase", "buy", "contact", "subscribe", "register"]
        if self._contains_conversion_keyword(data, conversion_keywords):
            return True

        return False

    def _contains_conversion_keyword(self, data: dict[str, Any], keywords: list[str]) -> bool:
        """Recursively check if data contains conversion keywords.

        Args:
            data: Data to search
            keywords: Keywords to look for

        Returns:
            True if keyword found
        """
        for key, value in data.items():
            if isinstance(value, str):
                # Normalize string: lowercase and remove spaces/hyphens for matching
                normalized = value.lower().replace(" ", "").replace("-", "")
                if any(keyword in normalized for keyword in keywords):
                    return True
            elif isinstance(value, dict):
                # Recursively check nested objects
                if self._contains_conversion_keyword(value, keywords):
                    return True
            elif isinstance(value, list):
                # Check list items
                for item in value:
                    if isinstance(item, dict):
                        if self._contains_conversion_keyword(item, keywords):
                            return True
                    elif isinstance(item, str):
                        normalized = item.lower().replace(" ", "").replace("-", "")
                        if any(keyword in normalized for keyword in keywords):
                            return True

        return False
