"""Unit tests for NetTunnel domain models."""

from __future__ import annotations

from datetime import date

from nettunnel.domain.enums import EngineType
from nettunnel.domain.models import EngineConfig, Package, Provider


def test_provider_creation_and_validation():
    provider = Provider(
        id="dialog",
        name="Dialog Axiata",
        country="LK",
        website="https://dialog.lk",
    )
    assert provider.id == "dialog"
    assert provider.name == "Dialog Axiata"
    assert provider.country == "LK"


def test_provider_rejects_empty_id():
    try:
        Provider(id="", name="X", country="LK")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for empty provider id")


def test_provider_rejects_empty_country():
    try:
        Provider(id="x", name="Y", country="")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for empty country")


def test_package_defaults_and_active_status():
    package = Package(
        id="pkg-1",
        provider_id="dialog",
        name="Social Package",
    )
    assert package.currency == "LKR"
    assert package.active is True
    assert package.included_apps == []


def test_package_rejects_negative_price():
    try:
        Package(
            id="pkg-1",
            provider_id="dialog",
            name="Pkg",
            price=-1,
        )
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for negative price")


def test_engine_config_validation_errors():
    config = EngineConfig(engine_type="v2ray", server="example.com", port=8080)
    assert config.validate() == []

    invalid = EngineConfig(
        engine_type="v2ray",
        server="",
        port=99999,
        protocol="not-a-protocol",
    )
    errors = invalid.validate()
    assert any("server" in e.lower() for e in errors)
    assert any("port" in e.lower() for e in errors)
    assert any("protocol" in e.lower() for e in errors)


def test_engine_config_engine_type_restricted():
    # Constructor accepts any engine_type; validation happens in validate()
    config = EngineConfig(engine_type="openvpn", server="x", port=1)
    errors = config.validate()
    assert any("engine type" in e.lower() for e in errors)


def test_last_reviewed_date():
    d = date.today()
    provider = Provider(id="x", name="y", country="LK", last_reviewed=d)
    assert provider.last_reviewed == d


def test_engine_type_enum_values():
    assert EngineType.V2RAY.value == "v2ray"
    assert EngineType.XRAY.value == "xray"
