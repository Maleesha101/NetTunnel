"""NetTunnel application entry point."""

from __future__ import annotations

import sys

from nettunnel.infrastructure.logging import setup_logging

from .app import MainWindow


def main(argv: list[str] | None = None) -> int:
    """Launch the NetTunnel desktop application.

    Creates the logging infrastructure, builds the main window, and
    enters the Qt event loop.
    """
    setup_logging(level=10 if __debug__ else 30)

    try:
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        print(f"PySide6 is required to run the desktop application: {exc}", file=sys.stderr)
        return 1

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
