"""Diagnostics service: health checks and redacted diagnostic reports."""

from __future__ import annotations

import json
import socket
from typing import Any

from nettunnel.infrastructure.engines.base import EngineAdapter
from nettunnel.infrastructure.logging.redaction import redact


class DiagnosticsService:
    """Provides diagnostics for engines, config, and connectivity."""

    def __init__(self) -> None:
        self._engines: dict[str, EngineAdapter] = {}

    def register_engine(self, name: str, adapter: EngineAdapter) -> None:
        self._engines[name] = adapter

    def engine_status(self) -> dict[str, dict]:
        """Check each registered engine for availability and version."""
        report: dict[str, dict] = {}
        for name, adapter in self._engines.items():
            report[name] = {
                "available": adapter.detect(),
                "version": adapter.version(),
                "status": adapter.status(),
            }
        return report

    def route_status(self) -> dict[str, Any]:
        """Check current routing state via ``ip route``."""
        try:
            import subprocess
            result = subprocess.run(
                ["ip", "-j", "route", "show"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            routes = json.loads(result.stdout) if result.stdout.strip() else []
            return {"routes": routes, "available": True}
        except Exception:
            return {"routes": [], "available": False}

    def dns_resolution(self, host: str = "localhost") -> dict[str, Any]:
        """Resolve a hostname to addresses."""
        try:
            infos = socket.getaddrinfo(host, None)
            addresses = sorted({info[4][0] for info in infos})
            return {"host": host, "resolved": bool(addresses), "addresses": addresses}
        except socket.gaierror:
            return {"host": host, "resolved": False, "addresses": []}

    def redacted_logs(self) -> dict[str, Any]:
        """Return redacted log content for each engine."""
        report: dict[str, Any] = {}
        for name, adapter in self._engines.items():
            logs = adapter.read_logs(tail=50)
            # Redact secrets from log lines.
            redacted_lines = [redact(log_line) for log_line in logs]
            report[name] = redacted_lines
        return report

    def redacted_report(self) -> dict[str, Any]:
        """Produce a redacted diagnostic report."""
        return redact(
            {
                "engines": self.engine_status(),
                "routes": self.route_status(),
                "dns": {"localhost": self.dns_resolution("localhost")},
                "logs": self.redacted_logs(),
            }
        )

    def export_report(self) -> str:
        """Export the redacted report as JSON text."""
        return json.dumps(self.redacted_report(), indent=2)
