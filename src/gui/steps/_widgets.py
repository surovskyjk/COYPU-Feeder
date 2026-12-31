"""
Small layout helpers shared by the step panels.

These grew up inside ``step6_crosssection.py``; the vertical-profile step needs
the same label-plus-control rows and read-out rows, so they live here rather
than being copy-pasted a second time. The 130 px label column and the 28 px
control height are what keep every step panel's controls on the same grid
inside the fixed 340 px column.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDoubleSpinBox, QFrame, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSpinBox, QStyle,
    QVBoxLayout, QWidget,
)

from gui import number_format as nf
from gui import style_kit as sk

LABEL_WIDTH = 130
CONTROL_HEIGHT = 28    # the compact control of the manual


class _FormArea(QScrollArea):
    """Scrolls up and down only, so the width of its form is its own least
    width. The app gives the panels the width the widest one asks for."""

    def minimumSizeHint(self) -> QSize:
        width = super().minimumSizeHint().width()
        if self.widget() is not None:
            bar = self.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent)
            width = max(width, self.widget().minimumSizeHint().width() + bar)
        return QSize(width, 120)


def step_form(panel: QWidget, title: str, hint: str = "",
              scrolls: bool = True) -> QVBoxLayout:
    """The common frame of the step panels: a title, a hint and the form.
    Returns the layout for the form. *scrolls* puts a scroll bar beside a form
    that is higher than the window; a panel with a list needs none, because
    the list itself scrolls. Finish the panel with :func:`step_footer`."""
    outer = QVBoxLayout(panel)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(0)

    form = QWidget()
    layout = QVBoxLayout(form)
    layout.setContentsMargins(12, 12, 12, 12)
    layout.setSpacing(8)
    if title:
        heading = QLabel(title)
        heading.setProperty("role", "title")
        heading.setWordWrap(True)
        layout.addWidget(heading)
    if hint:
        layout.addWidget(note(hint))
        layout.addSpacing(4)

    if scrolls:
        area = _FormArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        area.setWidget(form)
        outer.addWidget(area, 1)
    else:
        outer.addWidget(form, 1)
    return layout


def step_footer(panel: QWidget, back: QPushButton | None = None,
                main: QPushButton | None = None, others=()):
    """The buttons under a form, outside its scroll area, so the one main
    action is always in reach: Back on the left, the main one on the right."""
    panel.layout().addWidget(_hline())
    row = QHBoxLayout()
    row.setContentsMargins(12, 8, 12, 8)
    row.setSpacing(8)
    if back is not None:
        row.addWidget(back)
    row.addStretch(1)
    for button in others:
        row.addWidget(button)
    if main is not None:
        main.setProperty("primary", True)
        row.addWidget(main)
    panel.layout().addLayout(row)


def note(text: str) -> QLabel:
    """A hint in small grey letters that wraps in the panel."""
    label = QLabel(text)
    label.setProperty("role", "note")
    label.setWordWrap(True)
    return label


def set_primary(button: QPushButton, on: bool):
    """Hand the one filled button over while a step is worked through."""
    if bool(button.property("primary")) == on:
        return
    button.setProperty("primary", on)
    button.style().unpolish(button)
    button.style().polish(button)


def _hline() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.Shape.HLine)
    f.setFrameShadow(QFrame.Shadow.Sunken)
    sk.set_role(f, "separator")
    return f


def _row_label(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setFixedWidth(LABEL_WIDTH)
    lbl.setWordWrap(True)       # a German label can need two lines
    return lbl


def _labeled_spin(
    layout: QVBoxLayout,
    label: str,
    min_v: float,
    max_v: float,
    default: float,
    suffix: str,
    tooltip: str = "",
    decimals: int = 1,
    step: float | None = None,
) -> QDoubleSpinBox:
    row = QHBoxLayout()
    row.setSpacing(6)
    row.addWidget(_row_label(label))

    spin = nf.DecimalSpinBox()
    spin.setRange(min_v, max_v)
    spin.setDecimals(decimals)
    spin.setValue(default)
    spin.setSuffix(suffix)
    spin.setFixedHeight(CONTROL_HEIGHT)
    if step is not None:
        spin.setSingleStep(step)
    # Keyboard tracking off: typing "2" on the way to "200" must not fire a
    # recompute with the intermediate value (same rule as the element table).
    spin.setKeyboardTracking(False)
    if tooltip:
        spin.setToolTip(tooltip)
    row.addWidget(spin)
    row.addStretch()

    layout.addLayout(row)
    return spin


def _labeled_int_spin(
    layout: QVBoxLayout,
    label: str,
    min_v: int,
    max_v: int,
    default: int,
    suffix: str = "",
    tooltip: str = "",
) -> QSpinBox:
    row = QHBoxLayout()
    row.setSpacing(6)
    row.addWidget(_row_label(label))

    spin = QSpinBox()
    spin.setRange(min_v, max_v)
    spin.setValue(default)
    if suffix:
        spin.setSuffix(suffix)
    spin.setFixedHeight(CONTROL_HEIGHT)
    spin.setKeyboardTracking(False)
    if tooltip:
        spin.setToolTip(tooltip)
    row.addWidget(spin)
    row.addStretch()

    layout.addLayout(row)
    return spin


def _labeled_combo(
    layout: QVBoxLayout,
    label: str,
    items: list[str],
    tooltip: str = "",
) -> QComboBox:
    row = QHBoxLayout()
    row.setSpacing(6)
    row.addWidget(_row_label(label))

    combo = QComboBox()
    combo.addItems(items)
    sk.shrinkable(combo)
    combo.setFixedHeight(CONTROL_HEIGHT)
    if tooltip:
        combo.setToolTip(tooltip)
    row.addWidget(combo, 1)

    layout.addLayout(row)
    return combo


def _labeled_check(
    layout: QVBoxLayout,
    text: str,
    checked: bool = True,
    tooltip: str = "",
) -> QCheckBox:
    chk = QCheckBox(text)
    chk.setChecked(checked)
    if tooltip:
        chk.setToolTip(tooltip)
    layout.addWidget(chk)
    return chk


def _stat_row(layout: QVBoxLayout, label: str) -> QLabel:
    """Add a two-column (label : value) row; return the value label."""
    row = QHBoxLayout()
    row.setSpacing(6)

    lbl = QLabel(label)
    lbl.setProperty("role", "note")
    lbl.setFixedWidth(155)
    lbl.setWordWrap(True)
    row.addWidget(lbl)

    val = QLabel(nf.NO_VALUE_TEXT)
    sk.set_role(val, "value")
    row.addWidget(val)
    row.addStretch()

    layout.addLayout(row)
    return val
