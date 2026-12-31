"""
Strip under the map and the table — the whole line against its chainage.

Three rows share one horizontal axis: the curvature of the alignment (curves
to the right above the axis, to the left below it), the distance of the
alignment from the OSM track with the limit of the project, and the chainage
with the stations. One cursor crosses all three; the column on the left reads
the values under it.

The strip only draws. It is handed the elements and the deviation statistics
App already has and computes no geometry of its own.

Click or Left/Right moves the cursor, the wheel zooms, dragging pans, a double
click shows the whole line again — the same as in the vertical alignment.
"""

from __future__ import annotations

import math

import numpy as np

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import QSizePolicy, QWidget

from gui import design_look
from gui import number_format as nf
from gui.palette import element_name
from gui.step_sidebar import draw_sign
from i18n import tr

LABEL_WIDTH = 176
SIDE_PAD = 12
AXIS_HEIGHT = 48
MIN_HEIGHT = 150
DEFAULT_HEIGHT = 210
MIN_SPAN_M = 200.0
DRAG_PX = 4


def nice_step(span: float, wanted: int) -> float:
    """A round step (1, 2 or 5 × a power of ten) giving about *wanted* parts."""
    if span <= 0:
        return 1.0
    raw = span / max(1, wanted)
    power = 10.0 ** math.floor(math.log10(raw))
    for factor in (1.0, 2.0, 5.0):
        if raw <= factor * power * 1.0001:
            return factor * power
    return 10.0 * power


def signed_curvature(el: dict) -> tuple[float, float]:
    """Curvature at both ends of an element [1/m], right positive."""
    kind = el.get("type")
    if kind == "Arc":
        r0 = r1 = float(el.get("radius", math.inf) or math.inf)
    elif kind == "Spiral":
        r0 = float(el.get("radius_start", math.inf) or math.inf)
        r1 = float(el.get("radius_end", math.inf) or math.inf)
    else:
        return 0.0, 0.0
    sign = 1.0 if el.get("rot") == "cw" else -1.0
    return sign / r0, sign / r1


class LineStrip(QWidget):
    # Chainage the user pointed at [m]
    chainage_picked = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._elements: list = []
        self._total = 0.0
        self._starts = np.empty(0)
        self._point_s = np.empty(0)
        self._point_d = np.empty(0)
        self._limit: float | None = None
        self._stations: list[tuple[float, str]] = []
        self._cursor: float | None = None
        self._view = (0.0, 0.0)
        self._drag: tuple[float, tuple[float, float]] | None = None
        self._dragged = False
        self._layer: QPixmap | None = None
        self.setMinimumHeight(MIN_HEIGHT)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName(tr("Horizontal alignment and deviation along the line"))
        self.setToolTip("")

    # ------------------------------------------------------------------
    # Data
    # ------------------------------------------------------------------

    def set_alignment(self, elements: list, stats: dict | None,
                      chainages, limit: float | None):
        """*stats* is ``model.last_stats`` and *chainages* the chainages of the
        reference points it was measured in. Their length differs from the
        alignment by a few metres, so the points are spread over its length."""
        old_total = self._total
        self._elements = list(elements or [])
        self._limit = float(limit) if limit else None
        self._starts = np.array([float(e.get("sta_start", 0.0)) for e in self._elements])
        self._total = (float(self._starts[-1]) + float(self._elements[-1].get("length", 0.0))
                       if self._elements else 0.0)
        dist = np.asarray((stats or {}).get("point_dist", ()), dtype=float)
        ref = np.asarray(chainages if chainages is not None else (), dtype=float)
        if len(dist) and len(dist) == len(ref) and ref[-1] > ref[0]:
            self._point_s = (ref - ref[0]) * (self._total / (ref[-1] - ref[0]))
            self._point_d = dist
        else:
            self._point_s = self._point_d = np.empty(0)
        if abs(old_total - self._total) > 0.5 * max(1.0, self._total) or self._view[1] <= 0:
            self._view = (0.0, self._total)
        else:       # keep the zoom of the user over an edit
            whole = self._view[1] >= old_total - 1e-6 and self._view[0] <= 0
            self._view = ((0.0, self._total) if whole
                          else self._bounded(*self._view))
        if self._cursor is not None:
            self._cursor = min(self._cursor, self._total)
        self._redraw()

    def set_stations(self, stations: list):
        """[(chainage_m, name), …]"""
        self._stations = sorted((float(s), str(n or "")) for s, n in stations)
        self._redraw()

    def clear(self):
        self._stations = []
        self._cursor = None
        self._view = (0.0, 0.0)
        self.set_alignment([], None, None, None)

    def set_cursor(self, s: float | None):
        """Move the cursor without reporting it back."""
        self._cursor = None if s is None else max(0.0, min(float(s), self._total))
        if self._cursor is not None and not self._view[0] <= self._cursor <= self._view[1]:
            half = (self._view[1] - self._view[0]) / 2.0
            self._view = self._bounded(self._cursor - half, self._cursor + half)
            self._layer = None
        self.update()

    def cursor_chainage(self) -> float | None:
        return self._cursor

    def show_whole(self):
        self._view = (0.0, self._total)
        self._redraw()

    def applyTheme(self, isDark=None, tokens: dict | None = None):
        self._redraw()

    def element_at(self, s: float) -> int | None:
        if not self._elements:
            return None
        return max(0, int(np.searchsorted(self._starts, s, side="right")) - 1)

    def deviation_at(self, s: float) -> float | None:
        if not len(self._point_s):
            return None
        return float(np.interp(s, self._point_s, self._point_d))

    # ------------------------------------------------------------------
    # Geometry of the drawing
    # ------------------------------------------------------------------

    def _redraw(self):
        self._layer = None
        self.update()

    def _bounded(self, a: float, b: float) -> tuple[float, float]:
        span = min(max(b - a, min(MIN_SPAN_M, self._total)), self._total)
        a = max(0.0, min(a, self._total - span))
        return a, a + span

    def _rows(self) -> tuple[QRectF, QRectF, QRectF]:
        left = LABEL_WIDTH + SIDE_PAD
        width = max(10.0, self.width() - left - SIDE_PAD)
        room = self.height() - AXIS_HEIGHT
        top = round(room * 0.56)
        return (QRectF(left, 0, width, top), QRectF(left, top, width, room - top),
                QRectF(left, room, width, AXIS_HEIGHT))

    def _x(self, s, row: QRectF):
        a, b = self._view
        return row.left() + (np.asarray(s, dtype=float) - a) / max(1e-9, b - a) * row.width()

    def _s(self, x: float) -> float:
        row = self._rows()[0]
        a, b = self._view
        return a + (x - row.left()) / row.width() * (b - a)

    # ------------------------------------------------------------------
    # Painting
    # ------------------------------------------------------------------

    def paintEvent(self, event):
        ratio = self.devicePixelRatioF()
        if self._layer is None or self._layer.size() != self.size() * ratio:
            self._layer = QPixmap(self.size() * ratio)
            self._layer.setDevicePixelRatio(ratio)
            p = QPainter(self._layer)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self._paint_layer(p)
            p.end()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.drawPixmap(0, 0, self._layer)
        self._paint_values(p)
        if self._cursor is not None and self._elements:
            t = design_look.currentTokens()
            rows = self._rows()
            x = float(self._x(self._cursor, rows[0]))
            if rows[0].left() - 1 <= x <= rows[0].right() + 1:
                p.setPen(QPen(QColor(t["accent"]), 2))
                p.drawLine(QPointF(x, 0), QPointF(x, rows[2].top() + 8))
                p.fillRect(QRectF(x - 5, 0, 10, 9), QColor(t["accent"]))
        if self.hasFocus():
            p.setPen(QPen(QColor(design_look.currentTokens()["accent"]), 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(QRectF(self.rect()).adjusted(1, 1, -1, -1))

    def _font(self, size: str, bold: bool = False) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(design_look.sizePx(size))
        f.setWeight(QFont.Weight.DemiBold if bold else QFont.Weight.Normal)
        return f

    def _paint_layer(self, p: QPainter):
        t = design_look.currentTokens()
        p.fillRect(self.rect(), QColor(t["surface"]))
        rows = self._rows()
        p.setPen(QPen(QColor(t["line"]), 1))
        for row in rows[1:]:
            p.drawLine(QPointF(0, row.top() + .5), QPointF(self.width(), row.top() + .5))
        p.setPen(QPen(QColor(t["lineStrong"]), 1))
        p.drawLine(QPointF(LABEL_WIDTH + .5, 0), QPointF(LABEL_WIDTH + .5, self.height()))
        if not self._elements:
            p.setFont(self._font("label"))
            p.setPen(QColor(t["inkSoft"]))
            p.drawText(rows[0], Qt.AlignmentFlag.AlignCenter, tr("No alignment yet"))
            return
        a, b = self._view
        for s, _name in self._stations:
            if a <= s <= b:
                x = round(float(self._x(s, rows[0]))) + .5
                p.setPen(QPen(QColor(t["lineStrong"]), 1))
                p.drawLine(QPointF(x, 0), QPointF(x, rows[2].top() + 8))
        p.save()
        p.setClipRect(QRectF(LABEL_WIDTH + 1, 0, self.width(), self.height()))
        self._paint_curvature(p, rows[0], t)
        self._paint_deviation(p, rows[1], t)
        self._paint_axis(p, rows[2], t)
        p.restore()

    def _paint_curvature(self, p: QPainter, row: QRectF, t: dict):
        middle = row.center().y()
        ends = [signed_curvature(e) for e in self._elements]
        top = max((abs(k) for pair in ends for k in pair), default=0.0)
        note = self._font("note")
        metrics = QFontMetricsF(note)
        room = row.height() / 2 - metrics.height() - 3
        a, b = self._view
        labels = []
        p.setPen(QPen(QColor(t["ink"]), 1.2))
        p.setBrush(QColor(t["soft"]))
        for el, (k0, k1) in zip(self._elements, ends):
            s0 = float(el.get("sta_start", 0.0))
            s1 = s0 + float(el.get("length", 0.0))
            if top <= 0 or (k0 == 0 and k1 == 0) or s1 < a or s0 > b:
                continue
            x0, x1 = (float(v) for v in self._x((s0, s1), row))
            y0, y1 = middle - k0 / top * room, middle - k1 / top * room
            p.setPen(Qt.PenStyle.NoPen)
            p.drawPolygon(QPolygonF([QPointF(x0, middle), QPointF(x0, y0),
                                     QPointF(x1, y1), QPointF(x1, middle)]))
            p.setPen(QPen(QColor(t["ink"]), 1.2))
            p.drawLine(QPointF(x0, y0), QPointF(x1, y1))
            # Wide curves hardly leave the axis, their radius would only clutter it
            if el.get("type") == "Arc" and abs(k0) >= 0.2 * top:
                labels.append((abs(k0), (x0 + x1) / 2, y0, k0 > 0,
                               nf.number(float(el.get("radius", 0.0)), 0)))
        self._paint_jumps(p, ends, row, middle, top, room)
        p.setPen(QPen(QColor(t["ink"]), 1.4))
        p.drawLine(QPointF(float(self._x(max(0, a), row)), middle),
                   QPointF(float(self._x(min(b, self._total), row)), middle))
        # Radii, the tightest curves first, only where they do not touch
        p.setFont(note)
        taken: list[tuple[float, float, bool]] = []
        for _k, x, y, right, text in sorted(labels, reverse=True):
            half = metrics.horizontalAdvance(text) / 2
            if (x - half < row.left() - SIDE_PAD or x + half > row.right() + SIDE_PAD
                    or any(r == right and x - half < hi + 6 and x + half > lo - 6
                           for lo, hi, r in taken)):
                continue
            taken.append((x - half, x + half, right))
            box = (QRectF(x - half, y - metrics.height(), 2 * half, metrics.height())
                   if right else QRectF(x - half, y, 2 * half, metrics.height()))
            p.drawText(box, Qt.AlignmentFlag.AlignCenter, text)

    def _paint_jumps(self, p, ends, row, middle, top, room):
        """Vertical lines where the curvature jumps (no transition curve)."""
        if top <= 0:
            return
        before = 0.0
        for el, (k0, k1) in zip(self._elements, ends):
            if abs(k0 - before) > 1e-9:
                x = float(self._x(float(el.get("sta_start", 0.0)), row))
                p.drawLine(QPointF(x, middle - before / top * room),
                           QPointF(x, middle - k0 / top * room))
            before = k1

    def _deviation_scale(self) -> tuple[float, float]:
        """(top of the scale, step) — always room for the limit."""
        top = max(float(self._point_d.max()) if len(self._point_d) else 0.0,
                  self._limit or 0.0, 0.1) * 1.12
        return top, nice_step(top, 3)

    def _paint_deviation(self, p: QPainter, row: QRectF, t: dict):
        top, step = self._deviation_scale()
        base, room = row.bottom() - 6, row.height() - 12
        y = lambda d: base - d / top * room
        note = self._font("note")
        p.setFont(note)
        value = 0.0
        while value <= top:
            p.setPen(QPen(QColor(t["line"]), 1))
            p.drawLine(QPointF(row.left(), y(value)), QPointF(row.right(), y(value)))
            value += step
        if not len(self._point_s):
            p.setPen(QColor(t["inkSoft"]))
            p.drawText(row, Qt.AlignmentFlag.AlignCenter, tr("The deviation is not known here"))
            return
        xs, ds = self._columns(row)
        shape = QPolygonF([QPointF(xs[0], base), *map(QPointF, xs, y(ds)),
                           QPointF(xs[-1], base)])
        fill = QColor(t["inkSoft"])
        fill.setAlphaF(0.32)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(fill)
        p.drawPolygon(shape)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(t["inkSoft"]), 1.2))
        p.drawPolyline(QPolygonF(list(map(QPointF, xs, y(ds)))))
        if self._limit:
            p.setPen(QPen(QColor(t["ink"]), 1.2))
            p.drawLine(QPointF(row.left(), y(self._limit)), QPointF(row.right(), y(self._limit)))
            worst = int(np.argmax(self._point_d))
            s = float(self._point_s[worst])
            if self._point_d[worst] > self._limit and self._view[0] <= s <= self._view[1]:
                x = float(self._x(s, row)) + 8
                if x + 16 > row.right() + SIDE_PAD:
                    x -= 32
                draw_sign(p, "warning", QRectF(x, max(row.top() + 2, y(self._point_d[worst]) - 4),
                                               16, 16))

    def _columns(self, row: QRectF):
        """The highest deviation of each pixel column — a long line has far
        more points than the strip has pixels, and no peak may get lost."""
        a, b = self._view
        lo = max(0, int(np.searchsorted(self._point_s, a)) - 1)
        hi = min(len(self._point_s), int(np.searchsorted(self._point_s, b)) + 1)
        xs, ds = self._x(self._point_s[lo:hi], row), self._point_d[lo:hi]
        if len(xs) <= 2 * row.width():
            return xs, ds
        columns = np.floor(xs).astype(int)
        first = np.flatnonzero(np.r_[True, np.diff(columns) > 0])
        return xs[first], np.maximum.reduceat(ds, first)

    def _paint_axis(self, p: QPainter, row: QRectF, t: dict):
        a, b = self._view
        y = row.top() + 8
        note = self._font("note")
        metrics = QFontMetricsF(note)
        p.setFont(note)
        p.setPen(QPen(QColor(t["ink"]), 1.4))
        p.drawLine(QPointF(row.left(), y), QPointF(row.right(), y))
        step = nice_step((b - a) / 1000.0, max(2, int(row.width() / 65)))
        decimals = max(0, -math.floor(math.log10(step) + 1e-9))
        km = math.ceil(a / 1000.0 / step - 1e-9) * step
        while km * 1000.0 <= b + 1e-6:
            x = float(self._x(km * 1000.0, row))
            p.drawLine(QPointF(x, y), QPointF(x, y + 4))
            p.drawText(QRectF(x - 40, y + 4, 80, metrics.height()),
                       Qt.AlignmentFlag.AlignCenter, nf.number(km, decimals))
            km += step
        end = -math.inf
        for s, name in self._stations:
            if not a <= s <= b:
                continue
            x = float(self._x(s, row))
            p.setPen(QPen(QColor(t["ink"]), 1.8))
            p.setBrush(QColor(t["surface"]))
            p.drawEllipse(QPointF(x, y), 4.5, 4.5)
            width = metrics.horizontalAdvance(name)
            left = min(max(x - width / 2, row.left() - SIDE_PAD + 2),
                       row.right() + SIDE_PAD - width - 2)
            if left > end + 8:
                p.setPen(QColor(t["inkSoft"]))
                p.drawText(QRectF(left, y + 4 + metrics.height(), width + 1, metrics.height()),
                           Qt.AlignmentFlag.AlignLeft, name)
                end = left + width

    # -- the column of names and values --------------------------------

    def _paint_values(self, p: QPainter):
        t = design_look.currentTokens()
        rows = self._rows()
        s = self._cursor
        i = self.element_at(s) if s is not None else None
        el = self._elements[i] if i is not None else None
        radius = None
        if el is not None:
            k0, k1 = signed_curvature(el)
            part = ((s - float(el.get("sta_start", 0.0)))
                    / max(1e-9, float(el.get("length", 0.0))))
            k = k0 + (k1 - k0) * min(1.0, max(0.0, part))
            radius = "∞" if abs(k) < 1e-7 else nf.number(1.0 / abs(k), 1)
        self._paint_label(p, rows[0], tr("Horizontal alignment"), "R", radius,
                          "" if radius == "∞" else "m",
                          element_name(el) if el is not None else "")
        dev = self.deviation_at(s) if s is not None else None
        self._paint_label(p, rows[1], tr("Deviation from OSM"), "Δ",
                          None if dev is None else nf.number(dev, 2), "m",
                          tr("limit {0} m", nf.number(self._limit, 2)) if self._limit else "")
        self._paint_label(p, rows[2], tr("Chainage"), "km",
                          None if s is None else nf.number(s / 1000.0, 3), "", "")
        if not self._elements:
            return
        p.setFont(self._font("note"))
        p.setPen(QColor(t["inkSoft"]))
        right = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        box = QRectF(LABEL_WIDTH - 46, 0, 40, 16)
        p.drawText(box.translated(0, rows[0].bottom() - 19), right, tr("left"))
        p.drawText(box.translated(0, rows[0].top() + 22), right, tr("right"))
        top, step = self._deviation_scale()
        base, room = rows[1].bottom() - 6, rows[1].height() - 12
        decimals = max(0, -math.floor(math.log10(step) + 1e-9))
        value = step
        while value <= top:
            y = base - value / top * room
            if y > rows[1].top() + 26:
                p.drawText(box.translated(0, y - 8), right, nf.number(value, decimals))
            value += step

    def _paint_label(self, p, row, title, symbol, value, unit, below):
        t = design_look.currentTokens()
        x, y = 12.0, row.top() + 5
        strong, note = self._font("note", True), self._font("note")
        height = QFontMetricsF(strong).height()
        p.setFont(strong)
        p.setPen(QColor(t["ink"]))
        p.drawText(QPointF(x, y + height - 4), title)
        y += height + 1
        if y + height > row.bottom() + 1:
            return
        p.setFont(note)
        p.setPen(QColor(t["inkSoft"]))
        p.drawText(QPointF(x, y + height - 3), symbol)
        x += QFontMetricsF(note).horizontalAdvance(symbol) + 6
        number = self._font("label", True)
        p.setFont(number)
        p.setPen(QColor(t["ink"]))
        text = nf.NO_VALUE_TEXT if value is None else value
        p.drawText(QPointF(x, y + height - 3), text)
        x += QFontMetricsF(number).horizontalAdvance(text) + 5
        p.setFont(note)
        p.setPen(QColor(t["inkSoft"]))
        if unit and value is not None:
            p.drawText(QPointF(x, y + height - 3), unit)
        y += height
        if below and y + height <= row.bottom() + 1:
            p.drawText(QPointF(12, y + height - 3), below)

    # ------------------------------------------------------------------
    # Mouse and keys
    # ------------------------------------------------------------------

    def _pick(self, s: float):
        if not self._elements:
            return
        s = max(0.0, min(s, self._total))
        self.set_cursor(s)
        self.chainage_picked.emit(s)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and event.position().x() > LABEL_WIDTH:
            self._drag = (event.position().x(), self._view)
            self._dragged = False

    def mouseMoveEvent(self, event):
        if self._drag is None:
            return
        x0, view = self._drag
        moved = event.position().x() - x0
        if abs(moved) > DRAG_PX:
            self._dragged = True
        if self._dragged and view[1] - view[0] < self._total:
            shift = moved / self._rows()[0].width() * (view[1] - view[0])
            self._view = self._bounded(view[0] - shift, view[1] - shift)
            self._redraw()

    def mouseReleaseEvent(self, event):
        if self._drag is not None and not self._dragged:
            self._pick(self._s(event.position().x()))
        self._drag = None

    def mouseDoubleClickEvent(self, event):
        self.show_whole()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if not self._elements or not delta or event.position().x() <= LABEL_WIDTH:
            event.ignore()
            return
        a, b = self._view
        s = self._s(event.position().x())
        scale = 0.8 if delta > 0 else 1.25
        self._view = self._bounded(s - (s - a) * scale, s + (b - s) * scale)
        self._redraw()
        event.accept()

    def keyPressEvent(self, event):
        """Left and Right step through the elements, Home and End jump to the
        ends, plus and minus zoom about the cursor."""
        key = event.key()
        if not self._elements:
            super().keyPressEvent(event)
            return
        i = self.element_at(self._cursor or 0.0)
        last = len(self._elements) - 1
        steps = {Qt.Key.Key_Left: max(0, i - 1), Qt.Key.Key_Right: min(last, i + 1),
                 Qt.Key.Key_Home: 0, Qt.Key.Key_End: last}
        if key in steps:
            j = steps[key]
            self._pick(float(self._starts[j]) + float(self._elements[j].get("length", 0.0)) / 2)
        elif key in (Qt.Key.Key_Plus, Qt.Key.Key_Equal, Qt.Key.Key_Minus):
            a, b = self._view
            s = min(max(self._cursor if self._cursor is not None else (a + b) / 2, a), b)
            scale = 1.25 if key == Qt.Key.Key_Minus else 0.8
            self._view = self._bounded(s - (s - a) * scale, s + (b - s) * scale)
            self._redraw()
        else:
            super().keyPressEvent(event)
