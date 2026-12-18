"""Providers catalogue page."""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from nettunnel.domain.models import Provider


class ProviderDialog(QDialog):
    """Dialog for creating or editing a provider."""

    def __init__(self, parent: QWidget | None, provider: Provider | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Provider" if provider else "New Provider")
        self.setModal(True)
        self.resize(400, 250)

        self._provider = provider
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QFormLayout(self)

        self._id_edit = QLineEdit()
        self._id_edit.setPlaceholderText("Unique ID (required)")
        if self._provider:
            self._id_edit.setText(self._provider.id)
            self._id_edit.setReadOnly(True)
        layout.addRow("ID:", self._id_edit)

        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("Provider name (required)")
        if self._provider:
            self._name_edit.setText(self._provider.name)
        layout.addRow("Name:", self._name_edit)

        self._country_edit = QLineEdit()
        self._country_edit.setPlaceholderText("Country code, e.g., LK (required)")
        if self._provider:
            self._country_edit.setText(self._provider.country)
        layout.addRow("Country:", self._country_edit)

        self._website_edit = QLineEdit()
        self._website_edit.setPlaceholderText("https://example.com")
        if self._provider:
            self._website_edit.setText(self._provider.website)
        layout.addRow("Website:", self._website_edit)

        self._support_edit = QLineEdit()
        self._support_edit.setPlaceholderText("https://support.example.com")
        if self._provider:
            self._support_edit.setText(self._provider.support_url)
        layout.addRow("Support URL:", self._support_edit)

        self._notes_edit = QLineEdit()
        self._notes_edit.setPlaceholderText("Internal notes")
        if self._provider:
            self._notes_edit.setText(self._provider.notes)
        layout.addRow("Notes:", self._notes_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _on_accept(self) -> None:
        if not self._id_edit.text().strip():
            QMessageBox.warning(self, "Validation", "ID is required")
            return
        if not self._name_edit.text().strip():
            QMessageBox.warning(self, "Validation", "Name is required")
            return
        if not self._country_edit.text().strip():
            QMessageBox.warning(self, "Validation", "Country is required")
            return
        self.accept()

    def get_provider(self) -> Provider:
        return Provider(
            id=self._id_edit.text().strip(),
            name=self._name_edit.text().strip(),
            country=self._country_edit.text().strip(),
            website=self._website_edit.text().strip(),
            support_url=self._support_edit.text().strip(),
            notes=self._notes_edit.text().strip(),
        )


class ProvidersPage(QWidget):
    """Provider catalogue management page."""

    providers_changed = Signal()

    def __init__(self, provider_service, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._provider_service = provider_service
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        # Title
        title = QLabel("Providers")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        # Toolbar
        toolbar = QHBoxLayout()
        self._add_btn = QPushButton("Add Provider")
        self._add_btn.clicked.connect(self._on_add)
        self._edit_btn = QPushButton("Edit")
        self._edit_btn.setEnabled(False)
        self._edit_btn.clicked.connect(self._on_edit)
        self._delete_btn = QPushButton("Delete")
        self._delete_btn.setEnabled(False)
        self._delete_btn.clicked.connect(self._on_delete)
        toolbar.addWidget(self._add_btn)
        toolbar.addWidget(self._edit_btn)
        toolbar.addWidget(self._delete_btn)
        toolbar.addStretch(1)
        layout.addLayout(toolbar)

        # Table
        self._table = QTableWidget()
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["ID", "Name", "Country", "Notes"])
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.itemSelectionChanged.connect(self._on_selection_changed)
        layout.addWidget(self._table)

        # Notice
        notice = QLabel(
            "Providers are for catalogue reference only. "
            "Selecting a provider does not affect proxy configuration."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(notice)

    def _on_selection_changed(self) -> None:
        has_selection = len(self._table.selectedItems()) > 0
        self._edit_btn.setEnabled(has_selection)
        self._delete_btn.setEnabled(has_selection)

    def _on_add(self) -> None:
        dialog = ProviderDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            provider = dialog.get_provider()
            try:
                self._provider_service.create(provider)
            except ValueError as exc:
                QMessageBox.critical(self, "Error", str(exc))
                return
            self.refresh()
            self.providers_changed.emit()

    def _on_edit(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            return
        provider_id = self._table.item(row, 0).text()
        provider = self._provider_service.get_by_id(provider_id)
        if not provider:
            return
        dialog = ProviderDialog(self, provider)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated = dialog.get_provider()
            try:
                self._provider_service.update(updated)
            except ValueError as exc:
                QMessageBox.critical(self, "Error", str(exc))
                return
            self.refresh()
            self.providers_changed.emit()

    def _on_delete(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            return
        provider_id = self._table.item(row, 0).text()
        reply = QMessageBox.question(
            self,
            "Delete Provider",
            f"Delete provider '{provider_id}'? This will also remove its packages.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._provider_service.delete(provider_id)
            self.refresh()
            self.providers_changed.emit()

    def refresh(self) -> None:
        providers = self._provider_service.get_all()
        self._table.setRowCount(len(providers))
        for row, provider in enumerate(providers):
            self._table.setItem(row, 0, QTableWidgetItem(provider.id))
            self._table.setItem(row, 1, QTableWidgetItem(provider.name))
            self._table.setItem(row, 2, QTableWidgetItem(provider.country))
            self._table.setItem(row, 3, QTableWidgetItem(provider.notes[:50] if provider.notes else ""))
