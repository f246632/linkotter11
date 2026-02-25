"""
AstroForge Validation System.

Comprehensive validation for multilingual static sites:
- Config validation: YAML structure, translations, slugs
- Output validation: Generated pages, hreflang, canonical tags
- Structured data validation: JSON-LD correctness

Python 3.14.2 compatible module.
"""

from .comprehensive_validator import ComprehensiveValidator
from .config_validator import ConfigValidator
from .output_validator import HrefLangParser, OutputValidator
from .structured_data_validator import (
    JsonLdParser,
    StructuredDataIntegrityValidator,
    StructuredDataValidator,
)
from .validation_logger import (
    Colors,
    ValidationIssue,
    ValidationResult,
    ValidationSeverity,
    print_validation_summary,
    setup_validation_logger,
)

__all__ = [
    # Logging
    "ValidationResult",
    "ValidationIssue",
    "ValidationSeverity",
    "setup_validation_logger",
    "print_validation_summary",
    "Colors",
    # Validators
    "ConfigValidator",
    "OutputValidator",
    "HrefLangParser",
    "StructuredDataValidator",
    "StructuredDataIntegrityValidator",
    "JsonLdParser",
    "ComprehensiveValidator",
]
