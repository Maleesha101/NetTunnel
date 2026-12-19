"""Connection service: process lifecycle management for engine processes.

Implements the connection state machine described in the architecture:
DISCONNECTED -> VALIDATING -> STARTING -> CONNECTED
      ^              |           |           |
      |              v           v           v
      +----------- FAILED <---- STOPPING <----+

Requirements:
- Reject concurrent start requests.
- Validate before process launch.
- Capture process exit and stderr.
- Apply bounded startup timeout.
- Stop cleanly, then force terminate only as a last resort.
- Ensure cleanup runs after exceptions and application shutdown.
"""

from __future__ import annotations

import time
from enum import StrEnum
from typing import Optional

from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines.base import EngineAdapter, EngineDetectionError

# Bounded startup timeout in seconds (used to detect a process that
# never becomes active).
STARTUP_TIMEOUT = 30


class ConnectionState(StrEnum):
    DISCONNECTED = "DISCONNECTED"
    VALIDATING = "VALIDATING"
    STARTING = "STARTING"
    CONNECTED = "CONNECTED"
    STOPPING = "STOPPING"
    FAILED = "FAILED"


class ConnectionService:
    """Manages connection lifecycle with process supervision."""

    def __init__(self) -> None:
        self._state = ConnectionState.DISCONNECTED
        self._engine: Optional[EngineAdapter] = None

    @property
    def state(self) -> ConnectionState:
        return self._state

    def start(self, engine: EngineAdapter, config: EngineConfig, mode: str = "application") -> bool:
        """Start a connection. Returns True if started.

        State machine: DISCONNECTED -> VALIDATING -> STARTING -> CONNECTED
          ^              |           |           |
          |              v           v           v
          +----------- FAILED <---- STOPPING <----+

        Applies a bounded startup timeout to detect a process that
        never becomes active.
        """
        if self._state not in {ConnectionState.DISCONNECTED, ConnectionState.FAILED}:
            raise RuntimeError(f"connection in state {self._state.value}")

        # Validate config first (engine adapter does the work).
        errors = engine.validate_config(config)
        if errors:
            self._state = ConnectionState.FAILED
            raise ValueError(f"validation errors: {errors}")

        self._state = ConnectionState.VALIDATING

        # Sanity-check that engine binary exists before we block.
        if not engine.detect():
            self._state = ConnectionState.FAILED
            raise EngineDetectionError(f"engine binary {engine.binary!r} not found")

        # Launch the engine process.
        try:
            self._state = ConnectionState.STARTING
            engine.start(config, mode=mode)
        except Exception as exc:
            self._state = ConnectionState.FAILED
            raise RuntimeError(f"engine start failed: {exc}") from exc

        # Give the process a brief moment to show up as running, but
        # bounded by STARTUP_TIMEOUT.
        deadline = time.monotonic() + STARTUP_TIMEOUT
        while time.monotonic() < deadline:
            status = engine.status()
            if status["is_running"] is False:
                # Engine crashed immediately.
                self._state = ConnectionState.FAILED
                try:
                    log_lines = engine.read_logs(tail=20)
                except Exception:
                    log_lines = []
                raise RuntimeError(
                    f"engine crashed during startup; last log lines: {log_lines}"
                ) from None
            if status["is_running"] is True:
                # Engine is active; connection established.
                break
            time.sleep(0.1)

        if engine.status()["is_running"] is not True:
            self._state = ConnectionState.FAILED
            raise RuntimeError("engine did not become active within startup timeout")

        self._engine = engine
        self._state = ConnectionState.CONNECTED
        return True

    def stop(self) -> bool:
        """Stop the active connection if any."""
        if self._engine is None:
            return True
        try:
            self._engine.stop()
        finally:
            self._engine = None
            self._state = ConnectionState.DISCONNECTED
        return True

    def status(self) -> dict:
        return {
            "state": self._state.value,
            "has_process": self._engine is not None,
        }
