"""Dashboard page: connection state and controls."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DashboardPage(QWidget):
    """Dashboard showing connection state, engine, profile, and controls."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._layout = QVBoxLayout(self)

        self._connection_label = QLabel("Connection state: Disconnected")
        self._connection_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._layout.addWidget(self._connection_label)

        self._engine_label = QLabel("Engine: not selected")
        self._layout.addWidget(self._engine_label)

        self._profile_label = QLabel("Profile: none selected")
        self._layout.addWidget(self._profile_label)

        self._mode_label = QLabel("Connection mode: application proxy")
        self._layout.addWidget(self._mode_label)

        self._traffic_label = QLabel("Session ↑ 0 B   ↓ 0 B")
        self._layout.addWidget(self._traffic_label)

        self._connect_button = QPushButton("Connect")
        self._disconnect_button = QPushButton("Disconnect")
        self._disconnect_button.setEnabled(False)

        buttons_row = QWidget()
        buttons = QGridLayout(buttons_row)
        buttons.addWidget(self._connect_button, 0, 0)
        buttons.addWidget(self._disconnect_button, 0, 1)
        self._layout.addWidget(buttons_row)

        self._warning_box = QGroupBox("Mobile data billing notice")
        warning_layout = QVBoxLayout(self._warning_box)
        self._warning_text = QLabel(
            "Proxy traffic may be charged as regular mobile data. "
            "Selecting a provider or package does not guarantee zero-rated "
            "eligibility. Confirm the applicable terms with your mobile operator."
        )
        self._warning_text.setWordWrap(True)
        warning_layout.addWidget(self._warning_text)
        self._layout.addWidget(self._warning_box)

        self._layout.addStretch(1)

    def set_connection_state(self, state: str) -> None:
        self._connection_label.setText(f"Connection state: {state}")
        connected = state.lower() == "connected"
        self._connect_button.setEnabled(not connected)
        self._disconnect_button.setEnabled(connected)
