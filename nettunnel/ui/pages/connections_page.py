"""Connections page."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class ConnectionsPage(QWidget):
    """Connection management page (simplified for Milestone 1)."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("Connections")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        status = QLabel("Connection state: Disconnected")
        layout.addWidget(status)

        buttons = QHBoxLayout()
        connect_btn = QPushButton("Connect")
        connect_btn.clicked.connect(self._on_connect)
        disconnect_btn = QPushButton("Disconnect")
        disconnect_btn.setEnabled(False)
        disconnect_btn.clicked.connect(self._on_disconnect)
        buttons.addWidget(connect_btn)
        buttons.addWidget(disconnect_btn)
        buttons.addStretch(1)
        layout.addLayout(buttons)

    def _on_connect(self) -> None:
        QMessageBox.information(self, "Not Yet Available", "Connection control arrives in Milestone 3.")

    def _on_disconnect(self) -> None:
        QMessageBox.information(self, "Not Yet Available", "Connection control arrives in Milestone 3.")
