"""Diagnostics page with health checks, redacted logs, and export."""

from __future__ import annotations

from typing import Optional

from PySide6.QtCore import QThreadPool, QRunnable
from PySide6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from nettunnel.application.diagnostics_service import DiagnosticsService


class DiagnosticsWorker(QRunnable):
    """Runs diagnostics checks in a background thread."""

    def __init__(self, diagnostics_service: DiagnosticsService, callback) -> None:
        super().__init__()
        self._diagnostics_service = diagnostics_service
        self._callback = callback

    def run(self) -> None:
        try:
            result = self._diagnostics_service.redacted_report()
            self._callback(result)
        except Exception as exc:
            self._callback(exc)


class DiagnosticsPage(QWidget):
    """Diagnostics and health checks page."""

    def __init__(self, diagnostics_service: DiagnosticsService, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._diagnostics_service = diagnostics_service
        self._build_ui()
        QTimer.singleShot(1000, self._on_run)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("Diagnostics")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        self._status_label = QLabel("Status: Idle")
        layout.addWidget(self._status_label)

        # Run diagnostics button
        run_layout = QHBoxLayout()
        self._run_btn = QPushButton("Run Diagnostics")
        self._run_btn.clicked.connect(self._on_run)
        run_layout.addWidget(self._run_btn)
        run_layout.addStretch(1)
        layout.addLayout(run_layout)

        # Scrollable results area
        self._results_text = QTextEdit()
        self._results_text.setReadOnly(True)
        self._results_text.setPlaceholderText("Click Run Diagnostics to see results.")
        scroll = QScrollArea()
        scroll.setWidget(self._results_text)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)

        # Export button
        export_layout = QHBoxLayout()
        self._export_btn = QPushButton("Export Redacted Report")
        self._export_btn.clicked.connect(self._on_export)
        export_layout.addWidget(self._export_btn)
        export_layout.addStretch(1)
        layout.addLayout(export_layout)

        # Billing / routing warning
        self._warning_label = QLabel(
            "Proxy traffic may be charged as regular mobile data. "
            "Selecting a provider or package does not guarantee zero-rated "
            "eligibility. Confirm the applicable terms with your mobile operator."
        )
        self._warning_label.setStyleSheet("color: #b00020; background:#ffe6e6; padding: 6px;")
        self._warning_label.setWordWrap(True)
        layout.addWidget(self._warning_label)

    def _on_run(self) -> None:
        self._run_btn.setEnabled(False)
        self._status_label.setText("Status: Running diagnostics...")

        worker = DiagnosticsWorker(self._diagnostics_service, self._on_result)
        QThreadPool.globalInstance().start(worker)

    def _on_result(self, result) -> None:
        self._run_btn.setEnabled(True)
        if isinstance(result, Exception):
            self._status_label.setText("Status: Error")
            QMessageBox.critical(self, "Diagnostics Error", str(result))
            return

        self._status_label.setText("Status: Complete")
        import json
        self._results_text.setPlainText(json.dumps(result, indent=2))

    def _on_export(self) -> None:
        try:
            report_text = self._diagnostics_service.export_report()
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", str(exc))
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Report", "nettunnel-diagnostics.json", "JSON Files (*.json)"
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(report_text)
                QMessageBox.information(self, "Export Complete", f"Report exported to {file_path}")
            except OSError as exc:
                QMessageBox.critical(self, "Export Error", str(exc))
