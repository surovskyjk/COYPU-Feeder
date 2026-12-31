"""
Status bar — saved or not, the coordinate system, the source of the data, the
last message and on the right what waits for a check.

``showMessage`` keeps its meaning for the callers, but the message stays until
the next one and never covers the rest of the bar.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QLabel, QPushButton, QSizePolicy, QStatusBar

from gui import number_format as nf

DATA_SOURCE = "Data © OpenStreetMap contributors"
TONES = {"warn": "Warning: ", "error": "Error: "}


class MessageLabel(QLabel):
    """Text shortened to the room it has, whole in its tooltip."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._full = ""
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(60)

    def set_message(self, text: str, tone: str = ""):
        self._full = TONES.get(tone, "") + " ".join(text.split())
        self.setToolTip(f"{self._full}\n\nEarlier messages: View, Log" if self._full else "")
        if self.property("tone") != tone:
            self.setProperty("tone", tone)
            self.style().unpolish(self)
            self.style().polish(self)
        self._elide()

    def message(self) -> str:
        return self._full

    def _elide(self):
        room = max(0, self.contentsRect().width() - 20)
        self.setText(self.fontMetrics().elidedText(
            self._full, Qt.TextElideMode.ElideRight, room))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._elide()


class StatusBar(QStatusBar):
    check_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizeGripEnabled(False)
        self._saved = QLabel()
        self._saved.setProperty("saveState", True)
        self._crs = QLabel()
        self._crs.setToolTip("Coordinate system the geometry is calculated in")
        self._message = MessageLabel()
        for widget, stretch in ((self._saved, 0), (self._crs, 0),
                                (QLabel(DATA_SOURCE), 0), (self._message, 1)):
            self.addWidget(widget, stretch)
        self._check = QPushButton()
        self._check.setProperty("compact", True)
        self._check.setToolTip(
            "Elements farther from the OSM track than the limit. Click to list them.")
        self._check.clicked.connect(self.check_clicked.emit)
        self.addPermanentWidget(self._check)
        self.set_saved(True)
        self.set_crs(None)
        self.set_check_count(0)

    def showMessage(self, text: str, timeout: int = 0):
        self._message.set_message(text)

    def show_logged(self, text: str, level: str):
        """The last result, warning or error of the log."""
        if level in ("ok", "warn", "error"):
            self._message.set_message(text, level if level in TONES else "")

    def currentMessage(self) -> str:
        return self._message.message()

    def set_saved(self, saved: bool):
        self._saved.setText("Saved" if saved else "Not saved")

    def set_crs(self, epsg: int | None):
        self._crs.setVisible(epsg is not None)
        self._crs.setText(f"EPSG:{epsg}" if epsg is not None else "")

    def set_check_count(self, count: int):
        self._check.setVisible(count > 0)
        self._check.setText(f"{nf.number(count)} to check")
