"""Base UI page for NetTunnel."""

from __future__ import annotations

from PySide6.QtWidgets import QVBoxLayout, QWidget


class BasePage(QWidget):
    """Base class for all NetTunnel UI pages.

    Each page provides a layout and a public update() method so the
    main window can refresh pages after service updates.
    """

    def __init__(self, title: str, subtitle: str = "") -> None:
        super().__init__()
        self._layout = QVBoxLayout(self)
        self._title_label = None
        self._subtitle_label = None
        if subtitle:
            self._subtitle_label = None  # placeholder; set below

    def set_title(self, title: str) -> None:
        """Set the page title."""
        self.setProperty("page.title", title)

    def update(self) -> None:
        """Refresh the page content."""
        pass

    def add_input_section(self, title: str, *widgets: QWidget) -> None:
        """Add a titled section with the given widgets."""
        pass
