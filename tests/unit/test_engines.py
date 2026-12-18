"""Engine adapter tests."""

from __future__ import annotations

from unittest.mock import patch

from nettunnel.domain.enums import EngineType
from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines import create_adapter, detect_engines
from nettunnel.infrastructure.engines.base import find_binary
from nettunnel.infrastructure.engines.v2ray import V2RayAdapter
from nettunnel.infrastructure.engines.xray import XrayAdapter


def test_v2ray_adapter_creation():
    adapter = V2RayAdapter()
    assert adapter.binary == "v2ray"
    assert adapter.detect() is False


def test_xray_adapter_creation():
    adapter = XrayAdapter()
    assert adapter.binary == "xray"
    assert adapter.detect() is False


def test_create_adapter_for_v2ray():
    adapter = create_adapter(EngineType.V2RAY)
    assert isinstance(adapter, V2RayAdapter)


def test_create_adapter_for_xray():
    adapter = create_adapter(EngineType.XRAY)
    assert isinstance(adapter, XrayAdapter)


def test_find_binary_missing():
    assert find_binary("definitely-not-a-real-binary-xyz") is None


def test_detect_engines_returns_both():
    report = detect_engines()
    assert "v2ray" in report
    assert "xray" in report
    for _name, info in report.items():
        assert isinstance(info["available"], bool)
        assert info["version"] is None or isinstance(info["version"], str)


def test_v2ray_adapter_validate_config_valid():
    adapter = V2RayAdapter()
    config = EngineConfig(engine_type="v2ray", server="example.com", port=8080)
    errors = adapter.validate_config(config)
    assert errors == []


def test_v2ray_adapter_validate_config_invalid():
    adapter = V2RayAdapter()
    config = EngineConfig(engine_type="v2ray", server="", port=99999)
    errors = adapter.validate_config(config)
    assert len(errors) >= 2


def test_xray_adapter_validate_config_valid():
    adapter = XrayAdapter()
    config = EngineConfig(engine_type="xray", server="example.com", port=8081)
    errors = adapter.validate_config(config)
    assert errors == []


def test_version_detection_with_mock(tmp_path):
    """Test version detection with mocked subprocess and binary path."""
    import subprocess

    class FakeResult:
        returncode = 0
        stdout = "v2ray 5.0.0 (abcdef)"
        stderr = ""

    adapter = V2RayAdapter()
    fake_path = tmp_path / "v2ray"
    fake_path.write_text("#!/bin/sh\necho 'v2ray 5.0.0'\n", encoding="utf-8")

    def fake_run(args, **kwargs):
        assert str(fake_path) in args[0]
        return FakeResult()

    with patch.object(subprocess, "run", side_effect=fake_run), patch.object(
        adapter, "_find_binary", return_value=fake_path
    ):
        version = adapter.version()
    assert version is not None
    assert "v2ray" in version
