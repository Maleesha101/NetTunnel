"""Redaction utilities for sensitive data in logs and diagnostics."""

from __future__ import annotations

import re

# Patterns for credential-like values.
_SECRET_PATTERNS: list[tuple[re.Pattern[str], re.Pattern[str]]] = [
    (re.compile(r"(?i)password\s*[:=]\s*(\S+)"), r"password=***"),
    (re.compile(r"(?i)passwd\s*[:=]\s*(\S+)"), r"passwd=***"),
    (re.compile(r"(?i)api[_-]?key\s*[:=]\s*(\S+)"), r"api_key=***"),
    (re.compile(r"(?i)token\s*[:=]\s*(\S+)"), r"token=***"),
    (re.compile(r"(?i)secret\s*[:=]\s*(\S+)"), r"secret=***"),
    (re.compile(r"(?i)authorization\s*:\s*(\S+)"), r"authorization: ***"),
    (re.compile(r"(?i)(sk-|ey_)[A-Za-z0-9_\-]+"), r"***REDACTED***"),
]

_REDACTED = "[REDACTED]"


def redact_string(text: str) -> str:
    """Redact secrets from a text blob using known patterns.

    This is a best-effort redaction suitable for logs and diagnostics.
    Structural redaction (JSON redaction of fields) is handled elsewhere.
    """
    redacted = text
    for pattern, replacement in _SECRET_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return redacted


def redact_mapping(value):
    """Recursively redact sensitive keys from a mapping (or a dict-like)."""
    if isinstance(value, dict):
        redacted = {}
        for key, val in value.items():
            if isinstance(key, str) and _is_sensitive_key(key):
                redacted[key] = _REDACTED
            elif isinstance(val, (dict, list, tuple)):
                redacted[key] = redact_mapping(val)
            else:
                redacted[key] = redact_string(str(val)) if isinstance(val, str) else val
        return redacted
    if isinstance(value, (list, tuple)):
        return type(value)(redact_mapping(item) for item in value)
    if isinstance(value, str):
        return redact_string(value)
    return value


def _is_sensitive_key(key: str) -> bool:
    lowered = key.lower()
    return any(
        token in lowered
        for token in ("password", "passwd", "secret", "token", "api_key", "apikey", "authorization", "credential")
    )


def redact(value) -> object:
    """Public redaction entry point used by logging and diagnostics."""
    return redact_mapping(value)
