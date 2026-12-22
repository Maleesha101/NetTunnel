"""Settings page."""

from __future__ import annotations

import contextlib

from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class SettingsPage(QWidget):
    """Settings and preferences page."""

    def __init__(
        self,
        backup_service,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._backup_service = backup_service
        self._build_ui()

    def _build_ui(self) -> None:

        layout = QVBoxLayout(self)

        title = QLabel("Settings")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        settings = QVBoxLayout()
        settings.addWidget(QLabel("Engine paths: (Milestone 3+)"))
        settings.addWidget(QLabel("Safe defaults: (Milestone 3+)"))
        settings.addWidget(QLabel("Data storage location: nettunnel/data/"))
        settings.addStretch(1)
        layout.addLayout(settings)

        actions = QVBoxLayout()
        self._backup_btn = QPushButton("Backup Catalogue")
        self._backup_btn.setToolTip("Export provider and package data")
        self._backup_btn.clicked.connect(self._on_backup)
        self._restore_btn = QPushButton("Restore Catalogue")
        self._restore_btn.setToolTip("Import provider and package data")
        self._restore_btn.clicked.connect(self._on_restore)
        actions.addWidget(self._backup_btn)
        actions.addWidget(self._restore_btn)
        actions.addStretch(1)
        layout.addLayout(actions)

        info = QVBoxLayout()
        info.addWidget(QLabel("Version: 0.1.0 (Milestone 0)"))
        info.addWidget(QLabel("Platform: Ubuntu 22.04 / 24.04"))
        info.addWidget(QLabel("Python: 3.11+"))
        info.addStretch(1)
        layout.addLayout(info)

        billing = QLabel(
            "Proxy traffic may be charged as regular mobile data. "
            "Selecting a provider or package does not guarantee zero-rated "
            "eligibility. Confirm the applicable terms with your mobile operator."
        )
        billing.setWordWrap(True)
        billing.setStyleSheet("color: #b00020; background:#ffe6e6; padding: 6px;")
        layout.addWidget(billing)

    def _on_backup(self) -> None:
        try:
            text = self._backup_service.export_backup()
        except Exception as exc:
            QMessageBox.critical(self, "Backup Error", str(exc))
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Backup Catalogue", "nettunnel-backup.json", "JSON Files (*.json)"
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(text)
                QMessageBox.information(self, "Backup Complete", f"Backup saved to {file_path}")
            except OSError as exc:
                QMessageBox.critical(self, "Backup Error", str(exc))

    def _on_restore(self) -> None:
        from PySide6.QtWidgets import QFileDialog

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Restore Catalogue", "", "JSON Files (*.json)"
        )
        if not file_path:
            return
        try:
            with open(file_path, encoding="utf-8") as f:
                text = f.read()
        except FileNotFoundError:
            QMessageBox.critical(self, "Restore Error", "File not found")
            return
        except OSError as exc:
            QMessageBox.critical(self, "Restore Error", str(exc))
            return

        try:
            with contextlib.suppress(OSError):
                restored = self._backup_service.restore_backup(text)
            QMessageBox.information(self, "Restore Complete", f"Restored {restored} records")
        except ValueError as exc:
            QMessageBox.critical(self, "Restore Error", str(exc))
        except OSError as exc:
            QMessageBox.critical(self, "Restore Error", str(exc))
