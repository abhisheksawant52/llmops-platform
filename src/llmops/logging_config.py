"""Structured logging configuration.

Provides a single :func:`configure_logging` entrypoint that installs a JSON-ish
key/value formatter suitable for aggregation by log shippers.
"""

from __future__ import annotations

import logging
from logging.config import dictConfig

_LOG_FORMAT = (
    "%(asctime)s level=%(levelname)s logger=%(name)s "
    "message=%(message)s"
)


def configure_logging(level: str = "INFO") -> None:
    """Configure the root logger.

    Args:
        level: Logging level name (for example ``"INFO"`` or ``"DEBUG"``).
    """
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {"default": {"format": _LOG_FORMAT}},
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                }
            },
            "root": {"handlers": ["console"], "level": level.upper()},
        }
    )


def get_logger(name: str) -> logging.Logger:
    """Return a module-scoped logger."""
    return logging.getLogger(name)
