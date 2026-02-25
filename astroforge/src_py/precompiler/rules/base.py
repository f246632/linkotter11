"""Base classes and protocols for the Detection Rules Engine.

This module defines the core abstractions used by all detection rules:
- Issue: Detected problem with metadata
- Rule: Protocol for detection rule implementations
- Severity levels and categories
"""

from collections.abc import Callable
from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field


class Issue(BaseModel):
    """Detected issue with proposed fix.

    Represents a single problem found during config analysis, including
    severity, location, description, and optionally a proposed correction.

    Attributes:
        severity: Issue severity level (ERROR/WARNING/SUGGESTION)
        category: Rule category (Interlinks, References, etc.)
        rule_id: Unique rule identifier (e.g., 'REF001')
        message: Human-readable description of the issue
        affected_file: Config file path where issue was found
        field_path: Optional JSON path to the problematic field
        proposed_fix: Optional description of how to fix
        fix_action: Optional callable to apply automatic fix

    Example:
        >>> issue = Issue(
        ...     severity="ERROR",
        ...     category="References",
        ...     rule_id="REF001",
        ...     message="Referenced author 'john-doe' does not exist",
        ...     affected_file="pages/blog-colllection/my-post.yaml",
        ...     field_path="author",
        ...     proposed_fix="Create pages/authors-colllection/john-doe.yaml"
        ... )
        >>> issue.severity
        'ERROR'
        >>> issue.rule_id
        'REF001'
    """

    severity: Literal["ERROR", "WARNING", "SUGGESTION"] = Field(description="Issue severity level")
    category: str = Field(description="Rule category (Interlinks, References, Translations, etc.)")
    rule_id: str = Field(description="Unique rule identifier (e.g., 'REF001')")
    message: str = Field(description="Human-readable issue description")
    affected_file: str = Field(description="Path to config file with the issue")
    field_path: str | None = Field(
        default=None,
        description="JSON path to problematic field (e.g., 'sections[0].cta.href')",
    )
    proposed_fix: str | None = Field(
        default=None, description="Description of how to fix the issue"
    )
    fix_action: Callable[[], None] | None = Field(
        default=None,
        description="Callable to apply automatic fix (if available)",
        exclude=True,  # Don't serialize functions
    )

    class Config:
        """Pydantic config."""

        arbitrary_types_allowed = True  # Allow Callable


class Rule(Protocol):
    """Protocol for detection rule implementations.

    All detection rules must implement this protocol. Rules are stateless
    and receive the entire site config for analysis.

    Attributes:
        rule_id: Unique identifier (e.g., 'REF001', 'LINK002')
        category: Category name (Interlinks, References, etc.)
        description: Human-readable rule description

    Methods:
        check: Run detection and return list of issues

    Example:
        >>> class MyRule:
        ...     rule_id = "CUSTOM001"
        ...     category = "Custom"
        ...     description = "My custom rule"
        ...
        ...     def check(self, config_data: dict[str, Any]) -> list[Issue]:
        ...         return []
        >>> rule: Rule = MyRule()  # Type checks correctly
    """

    @property
    def rule_id(self) -> str:
        """Unique rule identifier (e.g., 'REF001').

        Returns:
            Rule ID string
        """
        ...

    @property
    def category(self) -> str:
        """Rule category (e.g., 'References').

        Returns:
            Category name
        """
        ...

    @property
    def description(self) -> str:
        """Human-readable rule description.

        Returns:
            Rule description
        """
        ...

    def check(self, config_data: dict[str, Any]) -> list[Issue]:
        """Run detection and return issues found.

        Args:
            config_data: Complete site configuration data including:
                - site_config: Site-level configuration
                - pages: All page configurations
                - collections: Collection metadata

        Returns:
            List of Issue objects (empty if no issues found)

        Example:
            >>> rule = MissingReferenceRule()
            >>> issues = rule.check(config_data)
            >>> len(issues)
            3
        """
        ...


# Severity levels
SEVERITY_ERROR = "ERROR"
SEVERITY_WARNING = "WARNING"
SEVERITY_SUGGESTION = "SUGGESTION"

# Rule categories
CATEGORY_INTERLINKS = "Interlinks"
CATEGORY_REFERENCES = "References"
CATEGORY_FUNNELS = "Funnels"
CATEGORY_TRANSLATIONS = "Translations"
CATEGORY_SEO = "SEO"
CATEGORY_NAVIGATION = "Navigation"
CATEGORY_COLLECTIONS = "Collections"
CATEGORY_ASSETS = "Assets"
