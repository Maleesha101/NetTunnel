"""Diagnostics page."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DiagnosticsPage(QWidget):
    """Diagnostics and health checks page."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("Diagnostics")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        self._status = QLabel("Status: Idle")
        layout.addWidget(self._status)

        self._run_btn = QPushButton("Run Diagnostics")
        self._run_btn.clicked.connect(self._on_run)
        layout.addWidget(self._run_btn)

    def _on_run(self) -> None:
        QMessageBox.information(self, "Diagnostics", "Diagnostics tool arrives in Milestone 5.")
