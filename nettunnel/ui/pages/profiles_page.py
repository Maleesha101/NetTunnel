"""Proxy profiles management page."""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from nettunnel.application.profile_service import ProfileService
from nettunnel.domain.models import EngineConfig


class ProfilesPage(QWidget):
    """Proxy profile import/export/management page."""

    profile_selected = Signal(str)

    def __init__(self, profile_service: ProfileService, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._profile_service = profile_service
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("Proxy Profiles")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        # Notice
        notice = QLabel(
            "Import your own V2Ray or Xray configurations. "
            "Profiles remain available after restarting NetTunnel. "
            "Credentials are stored locally with restricted permissions."
        )
        notice.setWordWrap(True)
        layout.addWidget(notice)

        # Profile list
        self._list = QListWidget()
        self._list.itemDoubleClicked.connect(self._on_select)
        self._list.itemClicked.connect(self._on_select)
        layout.addWidget(self._list)

        # Toolbar
        toolbar = QHBoxLayout()
        self._import_btn = QPushButton("Import Profile")
        self._import_btn.clicked.connect(self._on_import)
        self._export_btn = QPushButton("Export Selected")
        self._export_btn.setEnabled(False)
        self._export_btn.clicked.connect(self._on_export)
        self._rename_btn = QPushButton("Rename")
        self._rename_btn.setEnabled(False)
        self._rename_btn.clicked.connect(self._on_rename)
        self._delete_btn = QPushButton("Delete")
        self._delete_btn.setEnabled(False)
        self._delete_btn.clicked.connect(self._on_delete)
        toolbar.addWidget(self._import_btn)
        toolbar.addWidget(self._export_btn)
        toolbar.addWidget(self._rename_btn)
        toolbar.addWidget(self._delete_btn)
        toolbar.addStretch(1)
        layout.addLayout(toolbar)

        # Info panel
        self._info_label = QLabel("No profile selected")
        self._selected_config: QWidget | None = None
        layout.addWidget(self._info_label)

    def _on_select(self, item: QListWidgetItem) -> None:
        profile_id = item.data(Qt.ItemDataRole.UserRole)
        config = self._profile_service.load_profile(profile_id)
        if config is not None:
            self._selected_config = config
            self._info_label.setText(
                f"Selected: {profile_id}\n"
                f"Engine: {config.engine_type}, Server: {config.server}:{config.port}, "
                f"Protocol: {config.protocol}"
            )
        else:
            self._selected_config = None
            self._info_label.setText(f"Selected: {profile_id}\nConfig not found")
        self._export_btn.setEnabled(True)
        self._rename_btn.setEnabled(True)
        self._delete_btn.setEnabled(True)
        self.profile_selected.emit(profile_id)

    def _on_import(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Import Profile", "", "JSON Files (*.json);;All Files (*)"
        )
        if not file_path:
            return
        try:
            self._import_from_file(file_path)
        except ValueError as exc:
            QMessageBox.critical(self, "Import Error", str(exc))
            return
        self.refresh()

    def _import_from_file(self, file_path: str) -> None:
        import json
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)

        engine_type = data.get("engine_type", "v2ray")
        server = data.get("server", "")
        port = int(data.get("port", 8080))
        users = data.get("users")
        protocol = data.get("protocol", "vmess")

        config = EngineConfig(
            engine_type=engine_type,
            server=server,
            port=port,
            users=users,
            protocol=protocol,
        )
        config = self._profile_service.import_profile(engine_type, config)

        profile_id, ok = QInputDialog.getText(
            self, "Profile ID", "Enter a profile name:", text=config.server
        )
        if not ok or not profile_id.strip():
            return

        self._profile_service.store_profile(profile_id.strip(), config)

    def _on_export(self) -> None:
        row = self._list.currentRow()
        if row < 0:
            return
        profile_id = self._list.item(row).data(Qt.ItemDataRole.UserRole)
        content = self._profile_service.export_profile(profile_id)
        if not content:
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Profile", f"{profile_id}.json", "JSON Files (*.json);;All Files (*)"
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        except OSError as exc:
            QMessageBox.critical(self, "Export Error", str(exc))

    def _on_rename(self) -> None:
        row = self._list.currentRow()
        if row < 0:
            return
        profile_id = self._list.item(row).data(Qt.ItemDataRole.UserRole)
        new_id, ok = QInputDialog.getText(self, "Rename", "New profile name:", text=profile_id)
        if not ok or not new_id.strip():
            return
        config = self._profile_service.load_profile(profile_id)
        if config is None:
            QMessageBox.critical(self, "Error", "Could not load profile")
            return
        self._profile_service.store_profile(new_id.strip(), config)
        self._profile_service.delete_profile(profile_id)
        self.refresh()

    def _on_delete(self) -> None:
        row = self._list.currentRow()
        if row < 0:
            return
        profile_id = self._list.item(row).data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Delete Profile", f"Delete profile '{profile_id}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._profile_service.delete_profile(profile_id)
            self.refresh()

    def refresh(self) -> None:
        self._list.clear()
        for profile_id in self._profile_service.list_profiles():
            item = QListWidgetItem(profile_id)
            item.setData(Qt.ItemDataRole.UserRole, profile_id)
            self._list.addItem(item)
