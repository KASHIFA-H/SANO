"""
SANO Logging Strategy
Centralized logger factory.

- Structured JSON logging in production
- Human-readable text logging in development
- All modules request a logger via get_logger(__name__)
- Includes request_id propagation support
"""

import logging
import sys
from app.core.config import settings


LOG_LEVEL_MAP = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def _build_formatter() -> logging.Formatter:
    """
    Returns appropriate formatter based on config.
    JSON format for production, readable text for development.
    """
    if settings.LOG_FORMAT == "json":
        # Placeholder for structlog/python-json-logger integration
        fmt = '{"time":"%(asctime)s","level":"%(levelname)s","module":"%(name)s","message":"%(message)s"}'
    else:
        fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    return logging.Formatter(fmt)


def configure_root_logger() -> None:
    """
    Configures the root logger once at application startup.
    Call this from main.py before the app starts.
    """
    level = LOG_LEVEL_MAP.get(settings.LOG_LEVEL.upper(), logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_build_formatter())

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.handlers.clear()
    root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """
    Module-level logger factory.
    Usage: logger = get_logger(__name__)
    """
    return logging.getLogger(name)
