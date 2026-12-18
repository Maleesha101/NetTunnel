"""Application logging infrastructure with redaction.

Sets up structured logging that redacts secrets from logs and diagnostic
outputs.
"""

from __future__ import annotations

import logging
import sys
from typing import Any


def setup_logging(level: int = logging.INFO, log_file: str | None = None) -> logging.Logger:
    """Configure application logging with secret redaction.

    Logs are written to stdout and optionally to a log file.
    A redaction filter strips secret-like patterns from log records.
    """
    logger = logging.getLogger("nettunnel")
    logger.setLevel(level)

    # Clear any existing handlers to avoid duplicate logging on reload.
    logger.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(_RedactionFilter())
    logger.addHandler(console_handler)

    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        file_handler.addFilter(_RedactionFilter())
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger


class _RedactionFilter(logging.Filter):
    """Redacts secret-like content from log record messages."""

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            msg = record.getMessage()
            record.msg = _RedactionFilter._redact_message(msg)
        except Exception:
            # Never break logging because of redaction failure.
            pass
        return True

    @staticmethod
    def _redact_message(msg: Any) -> str:
        try:
            text = str(msg)
        except Exception:
            return str(msg)
        return _redact_string(text)


def _redact_string(text: str) -> str:
    import re

    patterns = [
        (re.compile(r"(?i)password\s*[:=]\s*(\S+)"), r"password=***"),
        (re.compile(r"(?i)passwd\s*[:=]\s*(\S+)"), r"passwd=***"),
        (re.compile(r"(?i)api[_-]?key\s*[:=]\s*(\S+)"), r"api_key=***"),
        (re.compile(r"(?i)token\s*[:=]\s*(\S+)"), r"token=***"),
        (re.compile(r"(?i)secret\s*[:=]\s*(\S+)"), r"secret=***"),
        (re.compile(r"(?i)authorization\s*:\s*(\S+)"), r"authorization: ***"),
        (re.compile(r"(?i)(sk-|ey_)[A-Za-z0-9_\-]+"), r"***REDACTED***"),
    ]
    for pattern, replacement in patterns:
        text = pattern.sub(replacement, text)
    return text
