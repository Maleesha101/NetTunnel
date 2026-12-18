"""Connection service: process lifecycle management for engine processes.

Implements the connection state machine described in the architecture:
DISCONNECTED -> VALIDATING -> STARTING -> CONNECTED
      ^              |           |           |
      |              v           v           v
      +----------- FAILED <---- STOPPING <----+
"""

from __future__ import annotations

from enum import StrEnum

from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines.base import EngineAdapter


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
        self._engine_process: EngineAdapter | None = None

    @property
    def state(self) -> ConnectionState:
        return self._state

    def start(self, engine: EngineAdapter, config: EngineConfig, mode: str = "application") -> bool:
        """Start a connection. Returns True if started."""
        if self._state not in {ConnectionState.DISCONNECTED, ConnectionState.FAILED}:
            raise RuntimeError(f"connection in state {self._state.value}")
        # Validate config first (engine adapter does the work).
        errors = engine.validate_config(config)
        if errors:
            self._state = ConnectionState.FAILED
            raise ValueError(f"validation errors: {errors}")
        self._state = ConnectionState.STARTING
        started = engine.start(config, mode=mode)
        if not started:
            self._state = ConnectionState.FAILED
            raise RuntimeError("engine failed to start")
        self._state = ConnectionState.CONNECTED
        self._engine_process = engine
        return True

    def stop(self) -> bool:
        """Stop the active connection if any."""
        if self._engine_process is None:
            return True
        try:
            self._engine_process.stop()
        finally:
            self._engine_process = None
            self._state = ConnectionState.DISCONNECTED
        return True

    def status(self) -> dict:
        return {
            "state": self._state.value,
            "has_process": self._engine_process is not None,
        }
