"""NetTunnel main window and application shell."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QLabel, QMainWindow, QStackedWidget, QToolBar, QWidget

from nettunnel.ui.pages.connections_page import ConnectionsPage
from nettunnel.ui.pages.dashboard_page import DashboardPage
from nettunnel.ui.pages.diagnostics_page import DiagnosticsPage
from nettunnel.ui.pages.packages_page import PackagesPage
from nettunnel.ui.pages.profiles_page import ProfilesPage
from nettunnel.ui.pages.providers_page import ProvidersPage
from nettunnel.ui.pages.settings_page import SettingsPage


class MainWindow(QMainWindow):
    """Main window for NetTunnel.

    Provides a navigation toolbar and a stacked page view. Each page
    corresponds to a major feature area (Dashboard, Providers, Packages,
    Profiles, Connections, Diagnostics, Settings).
    """

    def __init__(self, provider_service, package_service, profile_service, connection_service, diagnostics_service, backup_service, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("NetTunnel")
        self.setMinimumSize(QSize(1000, 700))

        # Persistent billing / scope warning bar.
        self._warning_label = QLabel(
            "Proxy traffic may be charged as regular mobile data. "
            "Selecting a provider or package does not guarantee zero-rated "
            "eligibility. Confirm terms with your mobile operator."
        )
        self._warning_label.setStyleSheet("color: #b00020; background:#ffe6e6; padding:6px;")
        self.statusBar().addPermanentWidget(self._warning_label)
        self.statusBar().showMessage("Disconnected")

        # Page stack
        self._pages = QStackedWidget()
        self.setCentralWidget(self._pages)

        # Build pages
        self._dashboard = DashboardPage()
        self._providers = ProvidersPage(provider_service)
        self._packages = PackagesPage(provider_service, package_service)
        self._profiles = ProfilesPage(profile_service)
        self._connections = ConnectionsPage(connection_service)
        self._diagnostics = DiagnosticsPage(diagnostics_service)
        self._settings = SettingsPage(backup_service)

        self._pages.addWidget(self._dashboard)
        self._pages.addWidget(self._providers)
        self._pages.addWidget(self._packages)
        self._pages.addWidget(self._profiles)
        self._pages.addWidget(self._connections)
        self._pages.addWidget(self._diagnostics)
        self._pages.addWidget(self._settings)

        # Build navigation toolbar
        self._build_navigation()

        # Connect page change signals to stacked widget
        self._providers.providers_changed.connect(lambda: self._pages.setCurrentWidget(self._providers))
        self._packages.packages_changed.connect(lambda: self._pages.setCurrentWidget(self._packages))
        self._profiles.profile_selected.connect(lambda pid: None)  # signal integration point

    def _build_navigation(self) -> None:
        self._toolbar = QToolBar("Main navigation")
        self._toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self._toolbar)

        actions = [
            ("Dashboard", self._dashboard),
            ("Providers", self._providers),
            ("Packages", self._packages),
            ("Profiles", self._profiles),
            ("Connections", self._connections),
            ("Diagnostics", self._diagnostics),
            ("Settings", self._settings),
        ]

        for name, page in actions:
            action = QAction(name, self)
            action.triggered.connect(lambda checked, p=page: self._pages.setCurrentWidget(p))
            self._toolbar.addAction(action)

    def closeEvent(self, event) -> None:
        super().closeEvent(event)
