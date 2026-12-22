"""NetTunnel application entry point."""

from __future__ import annotations

import sys
from pathlib import Path

from nettunnel.application.backup_service import BackupService
from nettunnel.application.connection_service import ConnectionService
from nettunnel.application.diagnostics_service import DiagnosticsService
from nettunnel.application.package_service import PackageService
from nettunnel.application.profile_service import ProfileService
from nettunnel.application.provider_service import ProviderService
from nettunnel.infrastructure.logging import setup_logging

from .app import MainWindow


def main(argv: list[str] | None = None) -> int:
    """Launch the NetTunnel desktop application.

    Creates the logging infrastructure, builds the main window, and
    enters the Qt event loop.
    """
    setup_logging(level=10 if __debug__ else 30)

    try:
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        print(f"PySide6 is required to run the desktop application: {exc}", file=sys.stderr)
        return 1

    # Ensure data directories exist
    data_dir = Path(__file__).resolve().parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    app = QApplication(sys.argv)

    # Initialize services
    provider_service = ProviderService(str(data_dir / "providers.db"))
    package_service = PackageService(str(data_dir / "packages.db"))
    profile_service = ProfileService(str(data_dir / "profiles"))
    connection_service = ConnectionService()
    diagnostics_service = DiagnosticsService()
    backup_service = BackupService(provider_service, package_service)

    window = MainWindow(
        provider_service=provider_service,
        package_service=package_service,
        profile_service=profile_service,
        connection_service=connection_service,
        diagnostics_service=diagnostics_service,
        backup_service=backup_service,
    )
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
