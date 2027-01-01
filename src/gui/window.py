"""
What every window of the app has in common: its row of buttons and the short
question with named answers.

The manual asks for buttons that name the action, at the bottom right, in the
order main one, other ways, Cancel. A ``QDialogButtonBox`` names and orders
them by the system, so the row is an ordinary layout.
"""

from __future__ import annotations

from PySide6.QtCore import QRect, Qt
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)
from i18n import tr


# What the system draws around a window, in the units of Qt: its borders and
# title bar. They are not known before the window is shown.
FRAME_WIDTH, FRAME_HEIGHT = 16, 40


def first_window(screen: QRect, width: int, height: int) -> QRect:
    """Place and size of the first window on a screen without its taskbar:
    *width* × *height*, smaller where the screen is, in the middle. The place
    is the one of the frame, as `QWidget.move` takes it."""
    w = min(width, screen.width() - FRAME_WIDTH)
    h = min(height, screen.height() - FRAME_HEIGHT)
    return QRect(screen.x() + (screen.width() - FRAME_WIDTH - w) // 2,
                 screen.y() + (screen.height() - FRAME_HEIGHT - h) // 2, w, h)


def window_buttons(layout: QVBoxLayout, window: QDialog, main: QPushButton | None = None,
                   others=(), close: str = tr("Cancel")) -> QPushButton:
    """Add the row and return its last button, the one that changes nothing."""
    row = QHBoxLayout()
    row.setSpacing(8)
    row.addStretch(1)
    leave = QPushButton(close)
    leave.clicked.connect(window.reject)
    if main is not None:
        main.setProperty("primary", True)
    for button in ([main] if main is not None else []) + list(others) + [leave]:
        # Enter in a field only confirms the value, it never presses a button
        button.setAutoDefault(False)
        row.addWidget(button)
    layout.addLayout(row)
    return leave


def choose(parent, title: str, text: str, answers: list,
           cancel: str = tr("Cancel"), destructive: bool = False) -> int | None:
    """Ask *text* and return the index of the chosen answer, None when nothing
    is to happen. *destructive* marks an answer that loses something: it is
    not the filled button, and the focus starts on the safe one."""
    window = QDialog(parent)
    window.setWindowTitle(title)
    window.setMinimumWidth(420)
    layout = QVBoxLayout(window)
    layout.setContentsMargins(16, 16, 16, 12)
    layout.setSpacing(16)
    label = QLabel(text)
    label.setWordWrap(True)
    label.setTextFormat(Qt.TextFormat.PlainText)
    layout.addWidget(label)

    chosen: list[int] = []
    buttons = []
    for i, answer in enumerate(answers):
        button = QPushButton(answer)
        button.clicked.connect(lambda _=False, k=i: (chosen.append(k), window.accept()))
        buttons.append(button)
    main = None
    if destructive:
        buttons[0].setProperty("destructiveAction", True)
        others = buttons
    else:
        main, others = buttons[0], buttons[1:]
    leave = window_buttons(layout, window, main, others, close=cancel)
    leave.setAutoDefault(True)
    leave.setDefault(True)
    leave.setFocus()
    window.exec()
    return chosen[0] if chosen else None


def ask(parent, title: str, text: str, action: str, cancel: str = tr("Cancel"),
        destructive: bool = True) -> bool:
    """One action or none."""
    return choose(parent, title, text, [action], cancel, destructive) == 0
