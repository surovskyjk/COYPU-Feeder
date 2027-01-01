"""
Workflow — the left column with the nine steps, each with a sign of its state
and a line saying what it gave.

Steps *suggest* an order rather than gating it: any step whose prerequisites
are met can be clicked at any time. A step that cannot be opened yet says why
in its tooltip.

The drawing of a step comes from COYPU Speed (workflow_dock.py). A state is
always told by the sign and the words, never by the colour alone.
"""

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractButton, QFrame, QLabel, QScrollArea, QSizePolicy, QVBoxLayout,
    QWidget,
)

from gui import design_look
from i18n import tr


STEPS = [
    ("1", tr("Find line")),
    ("2", tr("Select section")),
    ("3", tr("Settings")),
    ("4", tr("Candidates")),
    ("5", tr("Edit alignment")),
    ("6", tr("Stations")),
    ("7", tr("Cross-sections")),
    ("8", tr("Vertical alignment")),
    ("9", tr("Export")),
]

# State of a step, named after the sign of the manual, and the colour of it
STATE_DONE = "done"
STATE_WAITING = "waiting"
STATE_WARNING = "warning"
STATE_OUTDATED = "outdated"
STATE_COLOURS = {STATE_DONE: "accent", STATE_WAITING: "lineStrong",
                 STATE_WARNING: "warning", STATE_OUTDATED: "ink"}

STEP_HEIGHT = 46
STEP_HEIGHT_COMPACT = 39
COLUMN_WIDTH = 208
SIGN_SIZE = 16


def draw_sign(painter: QPainter, sign: str, rect: QRectF, colour: str = ""):
    """One of the signs of the manual, in the colour that belongs to it."""
    colour = colour or design_look.currentTokens()[STATE_COLOURS[sign]]
    QSvgRenderer(design_look.iconMarkup(f"signs/{sign}", colour).encode("utf-8")
                 ).render(painter, rect)


class StepButton(QAbstractButton):
    def __init__(self, label: str, is_last: bool, parent=None):
        super().__init__(parent)
        self.setText(label)
        self._is_last = is_last
        self._state = STATE_WAITING
        self._result = ""
        self._current = False
        self._height = STEP_HEIGHT
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def sizeHint(self):
        return QSize(180, self._height)

    def set_height(self, height: int):
        if height != self._height:
            self._height = height
            self.updateGeometry()

    def set_step(self, state: str, result: str, current: bool):
        self._state, self._result, self._current = state, result, current
        self.setAccessibleDescription(result)
        self.update()

    def paintEvent(self, event):
        t = design_look.currentTokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        if self._current or (self.underMouse() and self.isEnabled()):
            p.fillRect(self.rect(), QColor(t["soft" if self._current else "hover"]))
        sign = QRectF(14, 6, SIGN_SIZE, SIGN_SIZE)
        if not self._is_last:
            p.setPen(QPen(QColor(t["lineStrong"]), 2))
            p.drawLine(QPointF(22, sign.bottom() + 3), QPointF(22, self.height() - 1))
        draw_sign(p, self._state, sign)

        name, note = QFont(self.font()), QFont(self.font())
        name.setPixelSize(t["size"]["text"])
        name.setWeight(QFont.Weight.DemiBold if self._current else QFont.Weight.Normal)
        note.setPixelSize(t["size"]["note"])
        left, width = 42, self.width() - 48
        middle = Qt.AlignmentFlag.AlignVCenter
        p.setFont(name)
        p.setPen(QColor(t["ink" if self.isEnabled() else "inkSoft"]))
        p.drawText(QRectF(left, 3, width, 20), middle, self.text())
        p.setFont(note)
        p.setPen(QColor(t["inkSoft"]))
        p.drawText(QRectF(left, 21, width, 17), middle, p.fontMetrics().elidedText(
            self._result, Qt.TextElideMode.ElideRight, int(width)))
        if self.hasFocus():
            p.setPen(QPen(QColor(t["accent"]), 2))
            p.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))


class StepSidebar(QWidget):
    step_clicked = Signal(int)  # 0-based step index

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current = 0
        self._buttons: list[StepButton] = []
        self._available: set[int] = {0}
        self._reasons: dict = {}
        self._results: dict = {}
        self.setProperty("panelBody", True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._build()

    def _build(self):
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 8, 0, 4)
        layout.setSpacing(0)
        self._title = QLabel(tr("Workflow"))
        self._title.setProperty("columnTitle", True)
        self._title.setContentsMargins(12, 0, 0, 4)
        layout.addWidget(self._title)
        for i, (_num, label) in enumerate(STEPS):
            btn = StepButton(label, i == len(STEPS) - 1)
            btn.clicked.connect(lambda checked=False, idx=i: self._on_clicked(idx))
            layout.addWidget(btn)
            self._buttons.append(btn)
        layout.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        scroll.setWidget(content)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(scroll)
        self._refresh()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        room = self.height() - self._title.sizeHint().height() - 16
        fits = room >= STEP_HEIGHT * len(STEPS)
        for btn in self._buttons:
            btn.set_height(STEP_HEIGHT if fits else STEP_HEIGHT_COMPACT)

    def _on_clicked(self, idx: int):
        # Gate on availability, not on how far the user has walked before.
        if idx in self._available:
            self.step_clicked.emit(idx)

    def _refresh(self):
        for i, btn in enumerate(self._buttons):
            state, result = self._results.get(i, (STATE_WAITING, ""))
            btn.set_step(state, result, i == self._current)
            btn.setEnabled(i in self._available or i == self._current)
            tip = (result if i in self._available
                   else self._reasons.get(i, "Not available yet."))
            btn.setToolTip(tip)

    def applyTheme(self, isDark=None, tokens: dict | None = None):
        """The steps read the colours while painting."""
        for btn in self._buttons:
            btn.update()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def set_step(self, idx: int):
        self._current = idx
        self._refresh()

    def set_states(self, available: set, results: dict,
                   reasons: dict | None = None):
        """
        available : step indices the user may open now
        results   : {idx: (state, text)} — the sign and what the step gave
        reasons   : {idx: text} shown as the tooltip of a locked step
        """
        self._available = set(available)
        self._results = dict(results)
        self._reasons = reasons or {}
        self._refresh()

    def reset(self):
        self._current = 0
        self._available = {0}
        self._results = {}
        self._refresh()
