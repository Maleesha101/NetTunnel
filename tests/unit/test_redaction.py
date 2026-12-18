"""Unit tests for redaction utilities."""

from __future__ import annotations

from nettunnel.infrastructure.logging.redaction import redact, redact_string


def test_redact_string_password():
    result = redact_string("password=secret123")
    assert "secret123" not in result


def test_redact_string_api_key():
    result = redact_string("api_key=abc123")
    assert "abc123" not in result


def test_redact_string_no_secrets_unchanged():
    text = "engine started, version 1.2.3"
    assert redact_string(text) == text


def test_redact_mapping_removes_sensitive_keys():
    data = {"user": "admin", "password": "hunter2"}
    redacted = redact(data)
    assert redacted["password"] == "[REDACTED]"
    assert redacted["user"] == "admin"


def test_redact_mapping_redacts_secret_in_string():
    data = {"note": "password=hunter2"}
    redacted = redact(data)
    assert "hunter2" not in redacted["note"]


def test_redact_engine_log_lines():
    """Test that engine output with secrets is redacted."""
    from nettunnel.infrastructure.logging.redaction import redact_string
    log = "2024-01-01 INFO engine starting: password=secret123 api_key=abc123"
    result = redact_string(log)
    assert "secret123" not in result
    assert "abc123" not in result
    assert "password=***" in result
    assert "api_key=***" in result
