"""
logging_config.py
==================
Configures application-wide logging.

- Creates the `logs/` directory automatically if it does not exist.
- Uses a RotatingFileHandler so log files don't grow unbounded.
- Also logs to console at WARNING+ level so the user sees critical
  issues without needing to open the log file.
"""

from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = "logs"
LOG_FILE = "app.log"
MAX_BYTES = 5 * 1024 * 1024  # 5 MB per log file
BACKUP_COUNT = 5

_LOGGER_NAME = "trading_bot"
_configured = False


def setup_logging(log_dir: str = LOG_DIR, log_file: str = LOG_FILE) -> logging.Logger:
    """
    Configure and return the application logger.

    Safe to call multiple times — configuration is only applied once per
    process, subsequent calls just return the existing logger.
    """
    global _configured

    logger = logging.getLogger(_LOGGER_NAME)

    if _configured:
        return logger

    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, log_file)

    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        log_path, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    _configured = True
    return logger


def get_logger() -> logging.Logger:
    """Return the configured application logger (configuring it if needed)."""
    return setup_logging()
