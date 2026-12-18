"""Diagnostics service: health checks and redacted diagnostic reports."""

from __future__ import annotations

from nettunnel.infrastructure.engines.base import EngineAdapter
from nettunnel.infrastructure.logging.redaction import redact


class DiagnosticsService:
    """Provides diagnostics for engines, config, and connectivity."""

    def __init__(self) -> None:
        self._engines: dict[str, EngineAdapter] = {}

    def register_engine(self, name: str, adapter: EngineAdapter) -> None:
        self._engines[name] = adapter

    def engine_status(self) -> dict[str, dict]:
        report: dict[str, dict] = {}
        for name, adapter in self._engines.items():
            report[name] = {
                "available": adapter.detect(),
                "version": adapter.version(),
                "status": adapter.status(),
            }
        return report

    def redacted_report(self) -> dict:
        return {
            "engines": redact(self.engine_status()),
        }
