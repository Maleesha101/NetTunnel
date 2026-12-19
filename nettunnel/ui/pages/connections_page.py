"""Connections page."""

from __future__ import annotations

from PySide6.QtCore import QRunnable, QThreadPool, QTimer
from PySide6.QtWidgets import QMessageBox, QWidget

from nettunnel.application.connection_service import ConnectionService
from nettunnel.domain.models import EngineConfig
from nettunnel.infrastructure.engines.base import EngineAdapter


class ConnectionWorker(QRunnable):
    """Runs connection start/stop in a background thread to keep UI responsive."""

    def __init__(
        self,
        connection_service: ConnectionService,
        engine: EngineAdapter,
        config: EngineConfig,
        mode: str,
        callback,
    ) -> None:
        super().__init__()
        self._connection_service = connection_service
        self._engine = engine
        self._config = config
        self._mode = mode
        self._callback = callback

    def run(self) -> None:
        try:
            self._connection_service.start(self._engine, self._config, mode=self._mode)
            result = True
        except Exception as exc:
            result = exc
        self._callback(result)


class StopWorker(QRunnable):
    """Runs connection stop in a background thread."""

    def __init__(self, connection_service: ConnectionService, callback) -> None:
        super().__init__()
        self._connection_service = connection_service
        self._callback = callback

    def run(self) -> None:
        try:
            self._connection_service.stop()
            result = True
        except Exception as exc:
            result = exc
        self._callback(result)


class ConnectionsPage(QWidget):
    """Connection management page."""

    def __init__(self, connection_service: ConnectionService, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._connection_service = connection_service
        self._build_ui()
        self._start_polling()

    def _build_ui(self) -> None:
        from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout

        layout = QVBoxLayout(self)

        title = QLabel("Connections")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        self._status = QLabel("Connection state: Disconnected")
        layout.addWidget(self._status)

        self._engine_label = QLabel("Engine: not selected")
        layout.addWidget(self._engine_label)

        self._mode_label = QLabel("Connection mode: application proxy")
        layout.addWidget(self._mode_label)

        buttons = QHBoxLayout()
        self._connect_btn = QPushButton("Connect")
        self._connect_btn.clicked.connect(self._on_connect)
        self._disconnect_btn = QPushButton("Disconnect")
        self._disconnect_btn.setEnabled(False)
        self._disconnect_btn.clicked.connect(self._on_disconnect)
        buttons.addWidget(self._connect_btn)
        buttons.addWidget(self._disconnect_btn)
        buttons.addStretch(1)
        layout.addLayout(buttons)

        self._log_label = QLabel("Engine log will appear here.")
        layout.addWidget(self._log_label)

    def set_engine(self, engine: EngineAdapter) -> None:
        self._engine = engine
        self._engine_label.setText(f"Engine: {engine.binary}")

    def set_config(self, config: EngineConfig) -> None:
        self._config = config

    def set_mode(self, mode: str) -> None:
        self._mode = mode
        self._mode_label.setText(f"Connection mode: {mode}")

    def _start_polling(self) -> None:
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll_status)
        self._timer.start(500)

    def _poll_status(self) -> None:
        state = self._connection_service.state
        self._status.setText(f"Connection state: {state.value}")
        connected = state.value == "CONNECTED"
        self._connect_btn.setEnabled(not connected)
        self._disconnect_btn.setEnabled(connected)
        if self._connection_service.status().get("has_process"):
            engine = self._connection_service._engine
            if engine is not None:
                logs = engine.read_logs(tail=3)
                if logs:
                    self._log_label.setText("\n".join(logs[-3:]))

    def _on_connect(self) -> None:
        engine = getattr(self, "_engine", None)
        config = getattr(self, "_config", None)
        mode = getattr(self, "_mode", "application")
        if engine is None or config is None:
            QMessageBox.critical(self, "Error", "Select an engine and profile first.")
            return
        worker = ConnectionWorker(self._connection_service, engine, config, mode, self._on_start_result)
        QThreadPool.globalInstance().start(worker)

    def _on_disconnect(self) -> None:
        worker = StopWorker(self._connection_service, self._on_stop_result)
        QThreadPool.globalInstance().start(worker)

    def _on_start_result(self, result) -> None:
        if result is True:
            self._status.setText("Connection state: CONNECTED")
        else:
            QMessageBox.critical(self, "Connection Failed", str(result))
            self._status.setText("Connection state: FAILED")

    def _on_stop_result(self, result) -> None:
        if result is True:
            self._status.setText("Connection state: DISCONNECTED")
        else:
            QMessageBox.critical(self, "Stop Failed", str(result))
