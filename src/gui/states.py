"""
How the app says what is going on without stopping the work: messages above
the work, and the words in a list that has nothing to show.

A window opens only for a decision. Everything else is a message: what
happened, where, and what to do next. A hint leaves with the next step or the
next edit, a failure stays until the same thing succeeds or it is closed.
"""

from __future__ import annotations

import errno

from PySide6.QtCore import QEvent, QObject, QSize, Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
    QToolButton, QVBoxLayout, QWidget,
)

from gui import icons
from i18n import tr

HINT = "hint"
OUTDATED = "heights"      # the terrain belongs to another alignment
# level → sign, colour of the sign, spoken word
LEVELS = {
    "warning":  ("warning", "warning", tr("Warning")),
    "error":    ("error", "error", tr("Error")),
    "outdated": ("outdated", "inkSoft", tr("Out of date")),
}


# The system answers in English, so the usual reasons have words of their own
_SYSTEM_REASONS = {
    errno.EACCES: tr("The file is open in another program or you may not write there."),
    errno.EPERM: tr("The file is open in another program or you may not write there."),
    errno.ENOENT: tr("The folder or the file does not exist."),
    errno.ENOSPC: tr("The disk is full."),
}


def reason(exc: BaseException) -> str:
    """Why something failed, as a sentence and without the number the system
    gives to it."""
    if isinstance(exc, OSError) and exc.errno in _SYSTEM_REASONS:
        return _SYSTEM_REASONS[exc.errno]
    text = (getattr(exc, "strerror", None) or str(exc) or type(exc).__name__).strip()
    return text if text.endswith((".", "!", "?")) else text + "."


class MessageRow(QFrame):
    """One message: sign, words, at most one action, close."""

    def __init__(self, level: str, text: str, action: tuple | None = None, parent=None):
        super().__init__(parent)
        self.level = level
        self.setProperty("message", level)
        self.setAccessibleName(f"{LEVELS[level][2]}: {text}")
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 6, 6, 6)
        row.setSpacing(8)
        self._sign = QLabel()
        self._sign.setAccessibleName(LEVELS[level][2])
        row.addWidget(self._sign, 0, Qt.AlignmentFlag.AlignVCenter)

        # The rest of a long report (one line per server) is in the tooltip
        # and in the log.
        head, _, rest = text.partition("\n")
        self.label = QLabel(head)
        self.label.setTextFormat(Qt.TextFormat.PlainText)
        self.label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.label.setWordWrap(True)
        self.label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        if rest.strip():
            self.label.setToolTip(text)
        row.addWidget(self.label, 1)

        # Kept here and not in the connections: what the buttons call may be the
        # last to hold the window, and that must not go while this row is being
        # deleted, or it deletes the row once more.
        self._call = None
        self.on_close = None
        self.action = None
        if action is not None:
            name, self._call = action
            self.action = QPushButton(name)
            self.action.setAutoDefault(False)
            self.action.clicked.connect(self._act)
            row.addWidget(self.action)
        self.close_button = QToolButton()
        self.close_button.setAutoRaise(True)
        self.close_button.setToolTip(tr("Close the message"))
        self.close_button.setAccessibleName(tr("Close the message"))
        self.close_button.clicked.connect(self._close)
        row.addWidget(self.close_button)
        self.retheme()

    def _act(self):
        if self._call is not None:
            self._call()

    def _close(self):
        if self.on_close is not None:
            self.on_close()

    def drop(self):
        """Out of sight now, deleted when Qt gets to it."""
        self._call = self.on_close = None
        self.hide()
        self.deleteLater()

    def retheme(self):
        name, colour, _ = LEVELS[self.level]
        self._sign.setPixmap(icons.makeSign(name, colour).pixmap(QSize(20, 20)))
        self.close_button.setIcon(icons.makeIcon("close"))


class MessageBar(QWidget):
    """The messages above the work, one for every key. It takes no room when
    there is nothing to say."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rows: dict[str, MessageRow] = {}
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(8, 8, 8, 8)
        self._layout.setSpacing(4)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self.setVisible(False)

    def tell(self, level: str, text: str, key: str = HINT, action: tuple | None = None):
        self._drop(key)
        row = MessageRow(level, text, action)
        row.on_close = lambda: self.settle(key)
        self._rows[key] = row
        self._layout.addWidget(row)
        self.setVisible(True)

    def settle(self, key: str = HINT):
        """What the message was about is over."""
        self._drop(key)
        self.setVisible(bool(self._rows))

    def clear(self):
        for key in list(self._rows):
            self._drop(key)
        self.setVisible(False)

    def message(self, key: str = HINT) -> str:
        row = self._rows.get(key)
        return row.label.text() if row is not None else ""

    def row(self, key: str = HINT) -> MessageRow | None:
        return self._rows.get(key)

    def _drop(self, key: str):
        row = self._rows.pop(key, None)
        if row is not None:
            self._layout.removeWidget(row)
            row.drop()

    def retheme(self):
        for row in self._rows.values():
            row.retheme()


def _bar(widget: QWidget) -> MessageBar | None:
    """The message bar of the main window *widget* belongs to. A window opened
    from a step has the step as its parent, so the way up leads there too."""
    while widget is not None:
        bar = getattr(widget, "message_bar", None)
        if bar is not None:
            return bar
        widget = widget.parentWidget()
    return None


def tell(widget: QWidget, level: str, text: str, key: str = HINT,
         action: tuple | None = None):
    bar = _bar(widget)
    if bar is not None:
        bar.tell(level, text, key, action)


def settle(widget: QWidget, key: str = HINT):
    bar = _bar(widget)
    if bar is not None:
        bar.settle(key)


class EmptyNote(QLabel):
    """Words in the middle of a list or table that has nothing to show: what
    belongs there and how to get it."""

    def __init__(self, view: QAbstractItemView, text: str):
        super().__init__(text, view.viewport())
        # Not kept in Python: the two would hold each other, and the list would
        # be deleted at some later moment, in the middle of other work.
        self.setProperty("role", "note")
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        view.viewport().installEventFilter(self)
        model = view.model()
        for signal in (model.rowsInserted, model.rowsRemoved, model.modelReset):
            signal.connect(self.refresh)
        self.refresh()

    def say(self, text: str):
        self.setText(text)
        self.refresh()

    def refresh(self, *_):
        view = self.parentWidget().parentWidget()
        model = view.model()
        rows = model.rowCount() if model is not None else 0
        hidden = getattr(view, "isRowHidden", None)
        self.setVisible(not any(hidden is None or not hidden(r) for r in range(rows)))

    def eventFilter(self, watched: QObject, event: QEvent) -> bool:
        if event.type() == QEvent.Type.Resize:
            self.setGeometry(watched.rect().adjusted(16, 8, -16, -8))
        return False
