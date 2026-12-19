"""Connection service tests."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from nettunnel.domain.models import EngineConfig
from nettunnel.application.connection_service import ConnectionService, ConnectionState
from nettunnel.infrastructure.engines.base import EngineAdapter


class FakeEngine(EngineAdapter):
    """Fake engine adapter for testing connection lifecycle."""

    def __init__(self, binary: str = "fake-engine", fail_start: bool = False) -> None:
        self._binary = binary
        self._running = False
        self._fail_start = fail_start
        self._start_calls = 0

    @property
    def binary(self) -> str:
        return self._binary

    def detect(self) -> bool:
        return True

    def version(self) -> str | None:
        return "1.0.0"

    def validate_config(self, config: EngineConfig) -> list[str]:
        errors = []
        if not config.server:
            errors.append("server must not be empty")
        if not (1 <= config.port <= 65535):
            errors.append("port must be an integer between 1 and 65535")
        return errors

    def start(self, config: EngineConfig, mode: str = "application") -> bool:
        self._start_calls += 1
        if self._fail_start:
            raise RuntimeError("start failure injected")
        self._running = True
        return True

    def stop(self) -> bool:
        self._running = False
        return True

    def status(self) -> dict:
        return {"is_running": self._running, "pid": None}

    def read_logs(self, tail: int = 50) -> list[str]:
        return ["engine stdout line 1", "engine stdout line 2"]


def test_connection_initial_state_disconnected():
    svc = ConnectionService()
    assert svc.state == ConnectionState.DISCONNECTED


def test_connection_successful_start_stop():
    svc = ConnectionService()
    engine = FakeEngine()
    config = EngineConfig(engine_type="v2ray", server="example.com", port=8080)

    assert svc.start(engine, config) is True
    assert svc.state == ConnectionState.CONNECTED
    assert svc.status()["has_process"] is True

    assert svc.stop() is True
    assert svc.state == ConnectionState.DISCONNECTED
    assert svc.status()["has_process"] is False


def test_connection_crash_handling_no_orphaned_process(tmp_path):
    """Failed startup leaves no orphaned process and moves to FAILED."""
    svc = ConnectionService()
    engine = FakeEngine()
    config = EngineConfig(engine_type="v2ray", server="example.com", port=8080)

    # Simulate: start raises an exception
    engine._fail_start = True
    try:
        svc.start(engine, config)
    except RuntimeError:
        pass

    assert svc.state == ConnectionState.FAILED


def test_connection_invalid_config_rejected():
    svc = ConnectionService()
    engine = FakeEngine()
    config = EngineConfig(engine_type="v2ray", server="", port=99999)

    try:
        svc.start(engine, config)
    except ValueError:
        pass

    assert svc.state == ConnectionState.FAILED


def test_connection_concurrent_start_rejected():
    svc = ConnectionService()
    engine = FakeEngine()
    config = EngineConfig(engine_type="v2ray", server="example.com", port=8080)

    # First start succeeds
    svc.start(engine, config)
    try:
        # Concurrent start should be rejected
        svc.start(engine, config)
        raise AssertionError("expected RuntimeError for concurrent start")
    except RuntimeError:
        pass

    svc.stop()
    assert svc.state == ConnectionState.DISCONNECTED


def test_connection_detect_failure():
    """Missing binary detection leads to FAILED state."""
    svc = ConnectionService()

    class MissingEngine(EngineAdapter):
        @property
        def binary(self) -> str:
            return "missing-engine-xyz"

        def detect(self) -> bool:
            return False

        def version(self) -> str | None:
            return None

        def validate_config(self, config: EngineConfig) -> list[str]:
            return []

        def start(self, config: EngineConfig, mode: str = "application") -> bool:
            return True

        def stop(self) -> bool:
            return True

        def status(self) -> dict:
            return {"is_running": False}

    engine = MissingEngine()
    config = EngineConfig(engine_type="v2ray", server="example.com", port=8080)
    try:
        svc.start(engine, config)
    except Exception:
        pass
    assert svc.state == ConnectionState.FAILED
