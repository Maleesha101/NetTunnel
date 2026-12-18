"""Settings page."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class SettingsPage(QWidget):
    """Settings and preferences page."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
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
        backup_btn = QPushButton("Backup Catalogue")
        backup_btn.setToolTip("Export provider and package data")
        restore_btn = QPushButton("Restore Catalogue")
        restore_btn.setToolTip("Import provider and package data")
        actions.addWidget(backup_btn)
        actions.addWidget(restore_btn)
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
            "eligibility. Confirm terms with your mobile operator."
        )
        billing.setWordWrap(True)
        billing.setStyleSheet("color: #b00020; background:#ffe6e6; padding: 6px;")
        layout.addWidget(billing)
