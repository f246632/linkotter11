"""
ASTROFORGE Logging Configuration

This module provides centralized logging configuration for the entire framework.
All modules should use this to get logger instances, ensuring consistent
formatting, handlers, and log levels across the codebase.

Usage:
    from src_py.logging_config import get_logger

    logger = get_logger(__name__)
    logger.info("Processing page: %s", page_id)
    logger.error("Validation failed", exc_info=True)
"""

import logging
import sys
from pathlib import Path
from typing import Literal

# Type alias for log levels
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

# Default log format
DEFAULT_FORMAT = "%(asctime)s [%(levelname)8s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Log file path
LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_FILE = LOG_DIR / "astroforge.log"

# Global flag to prevent multiple setup calls
_logging_configured = False


def setup_logging(
    log_level: LogLevel = "INFO",
    log_to_file: bool = True,
    log_to_console: bool = True,
    log_format: str = DEFAULT_FORMAT,
) -> None:
    """
    Configure logging for the entire ASTROFORGE framework.

    This function should be called once at application startup (e.g., in main.py).
    Subsequent calls will be ignored to prevent duplicate handlers.

    Args:
        log_level: Minimum log level to capture (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_to_file: Whether to write logs to astroforge.log
        log_to_console: Whether to write logs to stderr
        log_format: Log message format string

    Example:
        >>> from src_py.logging_config import setup_logging
        >>> setup_logging(log_level="DEBUG", log_to_file=True)
    """
    global _logging_configured

    if _logging_configured:
        return

    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level))

    # Clear any existing handlers
    root_logger.handlers.clear()

    # Create formatter
    formatter = logging.Formatter(log_format, datefmt=DATE_FORMAT)

    # Console handler (stderr)
    if log_to_console:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setLevel(getattr(logging, log_level))
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)

    # File handler
    if log_to_file:
        # Ensure log directory exists
        LOG_DIR.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file_handler.setLevel(getattr(logging, log_level))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    _logging_configured = True

    # Log initialization
    logger = logging.getLogger(__name__)
    logger.info(
        "Logging configured: level=%s, file=%s", log_level, LOG_FILE if log_to_file else "disabled"
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for the specified module.

    This is the primary way to obtain loggers throughout the codebase.
    Always pass __name__ as the argument to get a properly namespaced logger.

    Args:
        name: Module name (use __name__)

    Returns:
        Configured logger instance

    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Processing started")
    """
    # Ensure logging is configured (with defaults if not already done)
    if not _logging_configured:
        setup_logging()

    return logging.getLogger(name)


def set_log_level(level: LogLevel) -> None:
    """
    Change the global log level at runtime.

    Useful for temporarily increasing verbosity during debugging.

    Args:
        level: New log level to set

    Example:
        >>> from src_py.logging_config import set_log_level
        >>> set_log_level("DEBUG")
    """
    logging.getLogger().setLevel(getattr(logging, level))
    logger = get_logger(__name__)
    logger.info("Log level changed to: %s", level)


def get_log_file_path() -> Path:
    """
    Get the path to the current log file.

    Returns:
        Path to astroforge.log

    Example:
        >>> from src_py.logging_config import get_log_file_path
        >>> print(f"Logs at: {get_log_file_path()}")
    """
    return LOG_FILE


# =============================================================================
# CONTEXT LOGGERS (Advanced Usage)
# =============================================================================


class LogContext:
    """
    Context manager for temporarily changing log level.

    Useful for increasing verbosity in specific code sections without
    affecting the global log level.

    Example:
        >>> from src_py.logging_config import LogContext, get_logger
        >>> logger = get_logger(__name__)
        >>>
        >>> with LogContext("DEBUG"):
        ...     logger.debug("This will be logged even if global level is INFO")
        ...
        >>> logger.debug("This won't be logged (global level INFO)")
    """

    def __init__(self, level: LogLevel) -> None:
        """
        Initialize context with target log level.

        Args:
            level: Temporary log level to use
        """
        self.level = level
        self.previous_level: int | None = None

    def __enter__(self) -> None:
        """Save current level and set new level."""
        root_logger = logging.getLogger()
        self.previous_level = root_logger.level
        root_logger.setLevel(getattr(logging, self.level))

    def __exit__(self, *args: object) -> None:
        """Restore previous log level."""
        if self.previous_level is not None:
            logging.getLogger().setLevel(self.previous_level)


# =============================================================================
# TESTING UTILITIES
# =============================================================================


def reset_logging() -> None:
    """
    Reset logging configuration.

    ONLY use this in tests. Allows reconfiguring logging between test runs.
    """
    global _logging_configured
    _logging_configured = False

    # Clear all handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(logging.WARNING)


# =============================================================================
# CONVENIENCE LOGGERS FOR COMMON OPERATIONS
# =============================================================================


def log_config_load(logger: logging.Logger, config_path: Path, success: bool = True) -> None:
    """
    Standardized logging for config loading operations.

    Args:
        logger: Logger instance
        config_path: Path to config file
        success: Whether loading succeeded
    """
    if success:
        logger.info("Loaded config: %s", config_path)
    else:
        logger.error("Failed to load config: %s", config_path)


def log_validation(
    logger: logging.Logger, item_type: str, item_id: str, success: bool = True
) -> None:
    """
    Standardized logging for validation operations.

    Args:
        logger: Logger instance
        item_type: Type of item being validated (page, section, component)
        item_id: Identifier for the item
        success: Whether validation succeeded
    """
    if success:
        logger.debug("Validation passed: %s '%s'", item_type, item_id)
    else:
        logger.error("Validation failed: %s '%s'", item_type, item_id)


def log_generation(
    logger: logging.Logger, item_type: str, item_id: str, output_path: Path | None = None
) -> None:
    """
    Standardized logging for generation operations.

    Args:
        logger: Logger instance
        item_type: Type of item generated (page, section, component)
        item_id: Identifier for the item
        output_path: Optional path where output was written
    """
    if output_path:
        logger.info("Generated %s '%s' → %s", item_type, item_id, output_path)
    else:
        logger.info("Generated %s '%s'", item_type, item_id)


def log_file_operation(
    logger: logging.Logger,
    operation: Literal["read", "write", "delete", "backup"],
    file_path: Path,
    success: bool = True,
) -> None:
    """
    Standardized logging for file operations.

    Args:
        logger: Logger instance
        operation: Type of file operation
        file_path: Path to file
        success: Whether operation succeeded
    """
    if success:
        logger.debug("File %s: %s", operation, file_path)
    else:
        logger.error("File %s failed: %s", operation, file_path)
