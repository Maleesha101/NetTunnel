"""Backup/restore unit tests."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from nettunnel.application.backup_service import BackupService
from nettunnel.application.provider_service import ProviderService
from nettunnel.application.package_service import PackageService


def test_export_backup():
    import tempfile
    tmp = Path(tempfile.mkdtemp()) / "catalogue.db"
    prov_svc = ProviderService(str(tmp))
    pkg_svc = PackageService(str(tmp))

    from nettunnel.domain.models import Provider, Package
    prov_svc.create(Provider(id="dialog", name="Dialog Axiata", country="LK"))
    pkg_svc.create(Package(id="pkg-1", provider_id="dialog", name="Social Package"))

    backup_svc = BackupService(prov_svc, pkg_svc)
    text = backup_svc.export_backup()
    assert '"id": "dialog"' in text
    assert '"name": "Dialog Axiata"' in text
    assert '"provider_id": "dialog"' in text


def test_restore_backup():
    import tempfile
    tmp1 = Path(tempfile.mkdtemp()) / "catalogue1.db"
    tmp2 = Path(tempfile.mkdtemp()) / "catalogue2.db"

    prov_svc1 = ProviderService(str(tmp1))
    pkg_svc1 = PackageService(str(tmp1))

    from nettunnel.domain.models import Provider, Package
    prov_svc1.create(Provider(id="dialog", name="Dialog Axiata", country="LK"))
    pkg_svc1.create(Package(id="pkg-1", provider_id="dialog", name="Social Package"))

    backup_svc1 = BackupService(prov_svc1, pkg_svc1)
    text = backup_svc1.export_backup()

    prov_svc2 = ProviderService(str(tmp2))
    pkg_svc2 = PackageService(str(tmp2))
    backup_svc2 = BackupService(prov_svc2, pkg_svc2)

    restored = backup_svc2.restore_backup(text)
    assert restored == 2

    # Verify data was restored
    prov = prov_svc2.get_by_id("dialog")
    assert prov is not None
    assert prov.name == "Dialog Axiata"

    pkg = pkg_svc2.get_by_id("pkg-1")
    assert pkg is not None
    assert pkg.name == "Social Package"


def test_restore_backup_overwrites_existing():
    import tempfile
    tmp1 = Path(tempfile.mkdtemp()) / "catalogue1.db"
    tmp2 = Path(tempfile.mkdtemp()) / "catalogue2.db"

    prov_svc1 = ProviderService(str(tmp1))
    pkg_svc1 = PackageService(str(tmp1))

    from nettunnel.domain.models import Provider, Package
    prov_svc1.create(Provider(id="dialog", name="Dialog Axiata", country="LK"))

    prov_svc2 = ProviderService(str(tmp2))
    pkg_svc2 = PackageService(str(tmp2))
    prov_svc2.create(Provider(id="mobitel", name="Mobitel", country="LK"))

    backup_svc1 = BackupService(prov_svc1, pkg_svc1)
    text = backup_svc1.export_backup()

    backup_svc2 = BackupService(prov_svc2, pkg_svc2)
    restored = backup_svc2.restore_backup(text)

    # mobitel should be overwritten
    assert prov_svc2.get_by_id("mobitel") is None
    assert prov_svc2.get_by_id("dialog") is not None
    assert restored == 1


def test_restore_backup_invalid_format():
    prov_svc = ProviderService(":memory:")
    pkg_svc = PackageService(":memory:")
    backup_svc = BackupService(prov_svc, pkg_svc)

    try:
        backup_svc.restore_backup("not json")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass

    try:
        backup_svc.restore_backup('{"providers": []}')
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
