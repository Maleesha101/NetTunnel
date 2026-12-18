"""Packages catalogue page."""

from __future__ import annotations

import contextlib

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateEdit,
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

from nettunnel.domain.models import Package, Provider


class PackageDialog(QDialog):
    """Dialog for creating or editing a package."""

    def __init__(
        self,
        parent: QWidget | None,
        providers: list[Provider],
        package: Package | None = None,
        default_provider_id: str | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Package" if package else "New Package")
        self.setModal(True)
        self.resize(500, 400)
        self._package = package
        self._providers = providers
        self._default_provider_id = default_provider_id
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QFormLayout(self)

        self._id_edit = QLineEdit()
        self._id_edit.setPlaceholderText("Unique ID (required)")
        if self._package:
            self._id_edit.setText(self._package.id)
            self._id_edit.setReadOnly(True)
        layout.addRow("ID:", self._id_edit)

        self._provider_combo = QComboBox()
        for prov in self._providers:
            self._provider_combo.addItem(f"{prov.name} ({prov.id})", prov.id)
        if self._package:
            idx = self._provider_combo.findData(self._package.provider_id)
            if idx >= 0:
                self._provider_combo.setCurrentIndex(idx)
        elif self._default_provider_id:
            idx = self._provider_combo.findData(self._default_provider_id)
            if idx >= 0:
                self._provider_combo.setCurrentIndex(idx)
        layout.addRow("Provider:", self._provider_combo)

        self._name_edit = QLineEdit()
        self._name_edit.setPlaceholderText("Package name (required)")
        if self._package:
            self._name_edit.setText(self._package.name)
        layout.addRow("Name:", self._name_edit)

        self._price_edit = QLineEdit()
        self._price_edit.setPlaceholderText("0 or empty")
        if self._package and self._package.price is not None:
            self._price_edit.setText(str(self._package.price))
        layout.addRow("Price:", self._price_edit)

        self._currency_edit = QLineEdit()
        self._currency_edit.setText("LKR")
        if self._package:
            self._currency_edit.setText(self._package.currency)
        layout.addRow("Currency:", self._currency_edit)

        self._quota_edit = QLineEdit()
        self._quota_edit.setPlaceholderText("e.g., 5")
        if self._package and self._package.quota is not None:
            self._quota_edit.setText(str(self._package.quota))
        layout.addRow("Quota:", self._quota_edit)

        self._quota_unit_edit = QLineEdit()
        self._quota_unit_edit.setText("GB")
        if self._package:
            self._quota_unit_edit.setText(self._package.quota_unit)
        layout.addRow("Quota unit:", self._quota_unit_edit)

        self._validity_edit = QLineEdit()
        self._validity_edit.setPlaceholderText("e.g., 30 days")
        if self._package:
            self._validity_edit.setText(self._package.validity)
        layout.addRow("Validity:", self._validity_edit)

        self._included_apps_edit = QLineEdit()
        self._included_apps_edit.setPlaceholderText("App1, App2, App3")
        if self._package:
            self._included_apps_edit.setText(", ".join(self._package.included_apps))
        layout.addRow("Included apps:", self._included_apps_edit)

        self._fair_use_edit = QLineEdit()
        if self._package:
            self._fair_use_edit.setText(self._package.fair_use_policy)
        layout.addRow("Fair use policy:", self._fair_use_edit)

        self._terms_url_edit = QLineEdit()
        if self._package:
            self._terms_url_edit.setText(self._package.terms_url)
        layout.addRow("Terms URL:", self._terms_url_edit)

        self._source_url_edit = QLineEdit()
        if self._package:
            self._source_url_edit.setText(self._package.source_url)
        layout.addRow("Source URL:", self._source_url_edit)

        self._source_date_edit = QDateEdit()
        self._source_date_edit.setCalendarPopup(True)
        if self._package and self._package.source_checked_at:
            self._source_date_edit.setDate(self._package.source_checked_at)
        else:
            self._source_date_edit.setDate(self._source_date_edit.date().addYears(-10))
        layout.addRow("Source checked:", self._source_date_edit)

        self._notes_edit = QLineEdit()
        if self._package:
            self._notes_edit.setText(self._package.notes)
        layout.addRow("Notes:", self._notes_edit)

        self._active_checkbox = QComboBox()
        self._active_checkbox.addItems(["Active", "Archived"])
        if self._package and not self._package.active:
            self._active_checkbox.setCurrentIndex(1)
        layout.addRow("Status:", self._active_checkbox)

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
        self.accept()

    def get_package(self) -> Package:
        price = None
        if self._price_edit.text().strip():
            try:
                price = float(self._price_edit.text().strip())
            except ValueError:
                price = 0.0

        quota = None
        if self._quota_edit.text().strip():
            with contextlib.suppress(ValueError):
                quota = float(self._quota_edit.text().strip())

        included = [a.strip() for a in self._included_apps_edit.text().split(",") if a.strip()]

        return Package(
            id=self._id_edit.text().strip(),
            provider_id=self._provider_combo.currentData(),
            name=self._name_edit.text().strip(),
            price=price,
            currency=self._currency_edit.text().strip() or "LKR",
            quota=quota,
            quota_unit=self._quota_unit_edit.text().strip() or "GB",
            validity=self._validity_edit.text().strip(),
            included_apps=included,
            fair_use_policy=self._fair_use_edit.text().strip(),
            terms_url=self._terms_url_edit.text().strip(),
            source_url=self._source_url_edit.text().strip(),
            source_checked_at=self._source_date_edit.date().toPython() if self._source_date_edit.date().year() > 2000 else None,
            notes=self._notes_edit.text().strip(),
            active=self._active_checkbox.currentIndex() == 0,
        )


class PackagesPage(QWidget):
    """Package catalogue management page."""

    packages_changed = Signal()

    def __init__(self, provider_service, package_service, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._provider_service = provider_service
        self._package_service = package_service
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("Packages")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        # Provider filter
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("Filter by provider:"))
        self._provider_filter = QComboBox()
        self._provider_filter.addItem("All providers", "")
        self._provider_filter.currentIndexChanged.connect(self._on_filter_changed)
        filter_row.addWidget(self._provider_filter)
        filter_row.addStretch(1)
        layout.addLayout(filter_row)

        # Toolbar
        toolbar = QHBoxLayout()
        self._add_btn = QPushButton("Add Package")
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
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(["ID", "Provider", "Name", "Price", "Quota", "Status"])
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.itemSelectionChanged.connect(self._on_selection_changed)
        layout.addWidget(self._table)

        # Notice
        notice = QLabel(
            "Package entries are informational only. "
            "Selecting a package does not guarantee zero-rated eligibility. "
            "Confirm terms with your mobile operator."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("color: #b00020; background: #ffe6e6; padding: 6px;")
        layout.addWidget(notice)

    def _on_filter_changed(self) -> None:
        self.refresh()

    def _on_selection_changed(self) -> None:
        has_selection = len(self._table.selectedItems()) > 0
        self._edit_btn.setEnabled(has_selection)
        self._delete_btn.setEnabled(has_selection)

    def _on_add(self) -> None:
        providers = self._provider_service.get_all()
        if not providers:
            QMessageBox.warning(self, "No Providers", "Create a provider first.")
            return
        default_id = self._provider_filter.currentData() if self._provider_filter.currentIndex() > 0 else None
        dialog = PackageDialog(self, providers, default_provider_id=default_id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            pkg = dialog.get_package()
            try:
                self._package_service.create(pkg)
            except ValueError as exc:
                QMessageBox.critical(self, "Error", str(exc))
                return
            self.refresh()
            self.packages_changed.emit()

    def _on_edit(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            return
        pkg_id = self._table.item(row, 0).text()
        pkg = self._package_service.get_by_id(pkg_id)
        if not pkg:
            return
        providers = self._provider_service.get_all()
        dialog = PackageDialog(self, providers, pkg)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated = dialog.get_package()
            try:
                self._package_service.update(updated)
            except ValueError as exc:
                QMessageBox.critical(self, "Error", str(exc))
                return
            self.refresh()
            self.packages_changed.emit()

    def _on_delete(self) -> None:
        row = self._table.currentRow()
        if row < 0:
            return
        pkg_id = self._table.item(row, 0).text()
        reply = QMessageBox.question(
            self,
            "Delete Package",
            f"Delete package '{pkg_id}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._package_service.delete(pkg_id)
            self.refresh()
            self.packages_changed.emit()

    def refresh(self) -> None:
        providers = self._provider_service.get_all()
        self._provider_filter.blockSignals(True)
        self._provider_filter.clear()
        self._provider_filter.addItem("All providers", "")
        for prov in providers:
            self._provider_filter.addItem(f"{prov.name} ({prov.id})", prov.id)
        self._provider_filter.blockSignals(False)

        provider_filter = self._provider_filter.currentData()
        if provider_filter:
            packages = self._package_service.get_by_provider(provider_filter)
        else:
            packages = self._package_service.get_all()

        self._table.setRowCount(len(packages))
        for row, pkg in enumerate(packages):
            provider = self._provider_service.get_by_id(pkg.provider_id)
            prov_name = provider.name if provider else pkg.provider_id
            price_str = f"{pkg.price} {pkg.currency}" if pkg.price is not None else "—"
            quota_str = f"{pkg.quota} {pkg.quota_unit}" if pkg.quota is not None else "—"
            status = "Active" if pkg.active else "Archived"
            self._table.setItem(row, 0, QTableWidgetItem(pkg.id))
            self._table.setItem(row, 1, QTableWidgetItem(prov_name))
            self._table.setItem(row, 2, QTableWidgetItem(pkg.name))
            self._table.setItem(row, 3, QTableWidgetItem(price_str))
            self._table.setItem(row, 4, QTableWidgetItem(quota_str))
            self._table.setItem(row, 5, QTableWidgetItem(status))
