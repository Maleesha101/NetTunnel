"""Unit tests for provider and package services."""

from __future__ import annotations

from pathlib import Path

from nettunnel.application.package_service import PackageService
from nettunnel.application.provider_service import ProviderService


def _make_temp_db_path():
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        return tmp.name


def test_provider_crud():
    db_path = _make_temp_db_path()
    try:
        svc = ProviderService(db_path)
        from nettunnel.domain.models import Provider
        p = Provider(id="dialog", name="Dialog Axiata", country="LK")
        svc.create(p)
        got = svc.get_by_id("dialog")
        assert got is not None
        assert got.name == "Dialog Axiata"
        svc.delete("dialog")
        assert svc.get_by_id("dialog") is None
    finally:
        Path(db_path).unlink(missing_ok=True)


def test_package_crud():
    db_path = _make_temp_db_path()
    try:
        svc = PackageService(db_path)
        from nettunnel.domain.models import Package
        p = Package(
            id="pkg-1",
            provider_id="dialog",
            name="Social Package",
        )
        svc.create(p)
        got = svc.get_by_id("pkg-1")
        assert got is not None
        assert got.name == "Social Package"
        svc.delete("pkg-1")
        assert svc.get_by_id("pkg-1") is None
    finally:
        Path(db_path).unlink(missing_ok=True)


def test_package_get_by_provider():
    db_path = _make_temp_db_path()
    try:
        from nettunnel.application.provider_service import ProviderService
        from nettunnel.domain.models import Package, Provider
        prov_svc = ProviderService(db_path)
        prov_svc.create(Provider(id="dialog", name="Dialog Axiata", country="LK"))
        pkg_svc = PackageService(db_path)
        pkg1 = Package(id="pkg-a", provider_id="dialog", name="Package A")
        pkg2 = Package(id="pkg-b", provider_id="dialog", name="Package B")
        pkg_svc.create(pkg1)
        pkg_svc.create(pkg2)
        all_pkgs = pkg_svc.get_by_provider("dialog")
        assert len(all_pkgs) == 2
        pkg_svc.delete("pkg-a")
        all_pkgs = pkg_svc.get_by_provider("dialog")
        assert len(all_pkgs) == 1
    finally:
        Path(db_path).unlink(missing_ok=True)


def test_package_rejects_duplicate_id():
    db_path = _make_temp_db_path()
    try:
        svc = PackageService(db_path)
        from nettunnel.domain.models import Package
        p1 = Package(id="dup", provider_id="dialog", name="A")
        p2 = Package(id="dup", provider_id="dialog", name="B")
        svc.create(p1)
        try:
            svc.create(p2)
            raise AssertionError("expected ValueError")
        except ValueError:
            pass
    finally:
        Path(db_path).unlink(missing_ok=True)
