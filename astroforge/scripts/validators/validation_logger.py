"""
Centralized logging utilities for the validation system.

Python 3.14.2 features:
- Modern type hints (list[T], dict[K, V])
- Enhanced dataclasses
- F-string formatting throughout
"""
import logging
import sys
from dataclasses import dataclass, field
from enum import Enum

# ============================================================================
# ANSI Color Codes
# ============================================================================


class Colors:
    """ANSI color codes for terminal output."""

    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"


# ============================================================================
# Validation Data Structures
# ============================================================================


class ValidationSeverity(Enum):
    """Severity levels for validation issues."""

    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class ValidationIssue:
    """Represents a single validation issue."""

    category: str
    message: str
    severity: ValidationSeverity
    file_path: str = ""
    line_number: int = 0
    suggestion: str = ""


@dataclass
class ValidationResult:
    """
    Collects all validation results.

    Attributes:
        issues: List of all validation issues found
        passed_checks: Count of checks that passed
        failed_checks: Count of checks that failed
        warning_checks: Count of warnings issued
    """

    issues: list[ValidationIssue] = field(default_factory=list)
    passed_checks: int = 0
    failed_checks: int = 0
    warning_checks: int = 0

    def add_error(
        self, category: str, message: str, file_path: str = "", suggestion: str = ""
    ) -> None:
        """
        Add an error to the validation result.

        Args:
            category: Error category
            message: Error message
            file_path: Optional file path where error occurred
            suggestion: Optional suggestion for fixing the error
        """
        self.issues.append(
            ValidationIssue(
                category=category,
                message=message,
                severity=ValidationSeverity.ERROR,
                file_path=file_path,
                suggestion=suggestion,
            )
        )
        self.failed_checks += 1

    def add_warning(
        self, category: str, message: str, file_path: str = "", suggestion: str = ""
    ) -> None:
        """
        Add a warning to the validation result.

        Args:
            category: Warning category
            message: Warning message
            file_path: Optional file path where warning occurred
            suggestion: Optional suggestion for addressing the warning
        """
        self.issues.append(
            ValidationIssue(
                category=category,
                message=message,
                severity=ValidationSeverity.WARNING,
                file_path=file_path,
                suggestion=suggestion,
            )
        )
        self.warning_checks += 1

    def add_pass(self) -> None:
        """Increment the count of passed checks."""
        self.passed_checks += 1

    def is_valid(self) -> bool:
        """
        Check if validation passed.

        Returns:
            True if no errors occurred (warnings are acceptable)
        """
        return self.failed_checks == 0

    def has_warnings(self) -> bool:
        """
        Check if validation has warnings.

        Returns:
            True if any warnings were issued
        """
        return self.warning_checks > 0

    def merge(self, other: "ValidationResult") -> None:
        """
        Merge another ValidationResult into this one.

        Args:
            other: ValidationResult to merge
        """
        self.issues.extend(other.issues)
        self.passed_checks += other.passed_checks
        self.failed_checks += other.failed_checks
        self.warning_checks += other.warning_checks


# ============================================================================
# Logging Formatters
# ============================================================================


class ValidationFormatter(logging.Formatter):
    """Custom formatter for validation output."""

    def format(self, record):
        level_formats = {
            logging.DEBUG: f"{Colors.BLUE}[DEBUG]{Colors.ENDC}",
            logging.INFO: f"{Colors.GREEN}[INFO]{Colors.ENDC}",
            logging.WARNING: f"{Colors.YELLOW}[WARNING]{Colors.ENDC}",
            logging.ERROR: f"{Colors.RED}[ERROR]{Colors.ENDC}",
            logging.CRITICAL: f"{Colors.MAGENTA}{Colors.BOLD}[CRITICAL]{Colors.ENDC}",
        }

        prefix = level_formats.get(record.levelno, "[LOG]")
        message = record.getMessage()

        # Special formatting for specific message types
        if "✓" in message or "PASS" in message:
            return f"{Colors.GREEN}{message}{Colors.ENDC}"
        elif "✗" in message or "FAIL" in message:
            return f"{Colors.RED}{message}{Colors.ENDC}"
        elif "⚠" in message or "WARN" in message:
            return f"{Colors.YELLOW}{message}{Colors.ENDC}"
        elif "====" in message:  # Section headers
            return f"{Colors.CYAN}{Colors.BOLD}{message}{Colors.ENDC}"
        elif "----" in message:  # Sub-headers
            return f"{Colors.BLUE}{message}{Colors.ENDC}"

        return f"{prefix} {message}"


# ============================================================================
# Logger Setup
# ============================================================================


def setup_validation_logger(log_file_path: str | None = None) -> logging.Logger:
    """
    Set up and return a configured validation logger.

    Args:
        log_file_path: Optional path for log file. If not provided, logs only to console.

    Returns:
        Configured logger instance with both console and file handlers (if path provided)
    """
    logger = logging.getLogger("AstroForgeValidator")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # Clear existing handlers
    logger.handlers = []

    # Console handler with color formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(ValidationFormatter())
    logger.addHandler(console_handler)

    # File handler if path provided
    if log_file_path:
        file_handler = logging.FileHandler(log_file_path, mode="w", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
        logger.addHandler(file_handler)

    return logger


# ============================================================================
# Summary Printing
# ============================================================================


def print_validation_summary(
    result: ValidationResult, logger: logging.Logger, category: str = ""
) -> None:
    """
    Print a formatted summary of validation results.

    Args:
        result: ValidationResult containing all check results
        logger: Logger instance for output
        category: Optional category label for the summary
    """
    total = result.passed_checks + result.failed_checks + result.warning_checks

    if category:
        logger.info(f"\n{'=' * 60}")
        logger.info(f"  {category} Summary")
        logger.info(f"{'=' * 60}")

    logger.info(f"  Total Checks: {total}")
    logger.info(f"  ✓ Passed: {result.passed_checks}")

    if result.failed_checks > 0:
        logger.error(f"  ✗ Failed: {result.failed_checks}")
    else:
        logger.info(f"  ✓ Failed: {result.failed_checks}")

    if result.warning_checks > 0:
        logger.warning(f"  ⚠ Warnings: {result.warning_checks}")

    # Print detailed issues
    if result.issues:
        errors = [i for i in result.issues if i.severity == ValidationSeverity.ERROR]
        warnings = [i for i in result.issues if i.severity == ValidationSeverity.WARNING]

        if errors:
            logger.info(f"\n{'-' * 40}")
            logger.info("  ERRORS:")
            logger.info(f"{'-' * 40}")
            for issue in errors:
                logger.error(f"  [{issue.category}] {issue.message}")
                if issue.file_path:
                    logger.error(f"    File: {issue.file_path}")
                if issue.suggestion:
                    logger.info(f"    Suggestion: {issue.suggestion}")

        if warnings:
            logger.info(f"\n{'-' * 40}")
            logger.info("  WARNINGS:")
            logger.info(f"{'-' * 40}")
            for issue in warnings:
                logger.warning(f"  [{issue.category}] {issue.message}")
                if issue.suggestion:
                    logger.info(f"    Suggestion: {issue.suggestion}")
