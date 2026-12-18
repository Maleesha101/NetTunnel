"""NetTunnel main window and application shell."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QStackedWidget,
    QToolBar,
    QWidget,
)

from nettunnel.ui.pages.dashboard_page import DashboardPage


class MainWindow(QMainWindow):
    """Main window for NetTunnel.

    Provides a navigation toolbar and a stacked page view. Each page
    corresponds to a major feature area (Dashboard, Providers, Packages,
    Proxy Profiles, Connections, Diagnostics, Settings).
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("NetTunnel")
        self.setMinimumSize(QSize(1000, 700))

        self._pages = QStackedWidget()
        self.setCentralWidget(self._pages)

        self._toolbar = QToolBar("Main navigation")
        self._toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self._toolbar)

        self._build_pages()
        self._build_navigation()

        # Persistent billing / scope warning bar.
        self._warning_label = QLabel(
            "Proxy traffic may be charged as regular mobile data. "
            "Selecting a provider or package does not guarantee zero-rated "
            "eligibility. Confirm terms with your mobile operator."
        )
        self._warning_label.setStyleSheet("color: #b00020; background:#ffe6e6; padding:6px;")
        self.statusBar().addPermanentWidget(self._warning_label)
        self.statusBar().showMessage("Disconnected")

    def _build_pages(self) -> None:
        self._dashboard = DashboardPage()
        self._pages.addWidget(self._dashboard)

    def _build_navigation(self) -> None:
        self._dashboard_action = QAction("Dashboard", self)
        self._dashboard_action.triggered.connect(self._show_dashboard)
        self._toolbar.addAction(self._dashboard_action)

    def _show_dashboard(self) -> None:
        self._pages.setCurrentWidget(self._dashboard)
        self.statusBar().showMessage("Dashboard")

    def closeEvent(self, event: object) -> None:
        super().closeEvent(event)
