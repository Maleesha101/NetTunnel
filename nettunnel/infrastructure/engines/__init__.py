"""Engine adapters package: V2Ray and Xray."""

from __future__ import annotations

from nettunnel.domain.enums import EngineType
from nettunnel.infrastructure.engines.base import EngineAdapter as EngineAdapter
from nettunnel.infrastructure.engines.base import EngineDetectionError as EngineDetectionError
from nettunnel.infrastructure.engines.base import find_binary as find_binary
from nettunnel.infrastructure.engines.v2ray import V2RayAdapter
from nettunnel.infrastructure.engines.xray import XrayAdapter


def create_adapter(engine_type: EngineType) -> EngineAdapter:
    """Create an engine adapter for the given engine type."""
    if engine_type == EngineType.V2RAY:
        return V2RayAdapter()
    if engine_type == EngineType.XRAY:
        return XrayAdapter()
    raise ValueError(f"unsupported engine type: {engine_type!r}")


def detect_engines() -> dict[str, dict]:
    """Detect all supported engines and return their status.

    Returns a mapping of engine name -> {available, version}.
    """
    report: dict[str, dict] = {}
    for engine_type in (EngineType.V2RAY, EngineType.XRAY):
        adapter = create_adapter(engine_type)
        report[engine_type.value] = {
            "available": adapter.detect(),
            "version": adapter.version(),
        }
    return report
