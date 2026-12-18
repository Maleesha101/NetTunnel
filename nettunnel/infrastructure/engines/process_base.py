"""Shared engine process management base."""

from __future__ import annotations

import subprocess
from pathlib import Path

from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines.base import EngineAdapter, EngineDetectionError


class EngineProcessAdapter(EngineAdapter):
    """Base implementation that manages an external engine binary process."""

    def __init__(self, binary: str) -> None:
        self._binary = binary
        self._process: subprocess.Popen | None = None

    @property
    def binary(self) -> str:
        return self._binary

    def detect(self) -> bool:
        """Detect whether the engine binary is available."""
        return self._find_binary() is not None

    def _find_binary(self) -> Path | None:
        from nettunnel.infrastructure.engines.base import find_binary
        return find_binary(self._binary)

    def version(self) -> str | None:
        """Return the engine version via `--version` (or `-version`)."""
        path = self._find_binary()
        if path is None:
            return None
        try:
            result = subprocess.run(
                [str(path), "--version"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0 and result.stdout:
                return result.stdout.strip()
            result = subprocess.run(
                [str(path), "-version"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0 and result.stdout:
                return result.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass
        return None

    def validate_config(self, config: EngineConfig) -> list[str]:
        """Validate a generic engine config with this engine."""
        return config.validate()

    def start(self, config: EngineConfig, mode: str = "application") -> bool:
        """Start the engine process."""
        if not self.detect():
            raise EngineDetectionError(f"binary {self._binary!r} not found")
        path = self._find_binary()
        if path is None:
            raise EngineDetectionError(f"binary {self._binary!r} not found")
        try:
            self._process = subprocess.Popen(
                [str(path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
        except OSError as exc:
            raise EngineDetectionError(f"failed to start {self._binary}: {exc}") from exc
        return True

    def stop(self) -> bool:
        """Stop the engine process."""
        if self._process is None:
            return True
        try:
            if self._process.poll() is None:
                self._process.terminate()
                try:
                    self._process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self._process.kill()
                    self._process.wait(timeout=5)
        finally:
            self._process = None
        return True

    def status(self) -> dict:
        if self._process is None or self._process.poll() is not None:
            return {"is_running": False, "pid": None}
        return {"is_running": True, "pid": self._process.pid}

    def read_logs(self, tail: int = 50) -> list[str]:
        if self._process is None or self._process.poll() is not None:
            return []
        try:
            if self._process.stdout is None:
                return []
            output, _ = self._process.communicate(timeout=1)
            if not output:
                return []
            lines = output.strip().splitlines()
            return lines[-tail:] if tail else []
        except Exception:
            return []
