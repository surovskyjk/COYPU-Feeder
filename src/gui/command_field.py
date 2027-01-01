"""
Command field in the header — finds a command, a station or a chainage.

Typing part of a name offers the matching commands and stations, a number
goes to that kilometre. The field runs the same actions as the ribbon, it
has no commands of its own.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut, QStandardItem, QStandardItemModel
from PySide6.QtWidgets import QCompleter, QLineEdit

from gui import number_format as nf
from i18n import tr


class CommandField(QLineEdit):
    chainage_requested = Signal(float)    # metres
    nothing_found = Signal(str)

    def __init__(self, window, parent=None):
        super().__init__(parent)
        self.setPlaceholderText(tr("Command, station or km (Ctrl K)"))
        self.setAccessibleName(tr("Command, station or km"))
        self.setClearButtonEnabled(True)
        # Returns [(text, callable)], asked for each time the field is entered,
        # because commands turn on and off and stations change.
        self.entries_provider = lambda: []
        self._entries: list = []
        self._model = QStandardItemModel(self)
        completer = QCompleter(self._model, self)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setMaxVisibleItems(12)
        completer.activated.connect(self._run_text)
        self.setCompleter(completer)
        self.returnPressed.connect(lambda: self._run_text(self.text()))
        shortcut = QShortcut(QKeySequence("Ctrl+K"), window)
        shortcut.activated.connect(self.enter)

    def enter(self):
        self.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.selectAll()

    def focusInEvent(self, event):
        # Coming back from the list of the completer is not a new visit
        if event.reason() != Qt.FocusReason.PopupFocusReason:
            self.refresh_entries()
        super().focusInEvent(event)

    def refresh_entries(self):
        self._entries = list(self.entries_provider())
        self._model.clear()
        for text, _run in self._entries:
            self._model.appendRow(QStandardItem(text))

    def _run_text(self, text: str):
        text = (text or "").strip()
        if not text:
            return      # the list and Enter both report the same choice
        self.clear()
        wanted = text.casefold()
        found = ([e for e in self._entries if e[0].casefold() == wanted]
                 or self._number(text)
                 or [e for e in self._entries if wanted in e[0].casefold()])
        if found:
            self.clearFocus()
            found[0][1]()
        else:
            self.nothing_found.emit(text)

    def _number(self, text: str) -> list:
        plain = text.casefold().removeprefix("km").strip()
        try:
            km = nf.parseInput(plain)
        except ValueError:
            return []
        return [(text, lambda: self.chainage_requested.emit(km * 1000.0))]
