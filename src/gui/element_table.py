"""
Element table — the panel beside the map in the step Edit alignment.

Lists every element of the selected level with its parameters and the distance
from the OSM track beside the limit of the project. For Level 2/3 candidates,
which carry an editable PI model, the radius of a curve and the length of a
transition curve are edited right in the table, with an automatic, debounced
rebuild and map refresh.

Above the table: a search field, three filters and the one main action of the
step. Below it: the commands of the selected element (omit, default values,
transition curves, delete, join, restore). Commands that need a selection of
several elements (merge, trim) stand in the ribbon and call the public methods.

The panel emits `rebuilt(elements, metrics, splice)` after every model rebuild
and `elements_selected(ids, pan)` when rows are selected (map highlight).
"""

from __future__ import annotations

import math

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QProgressBar, QDoubleSpinBox, QButtonGroup, QAbstractSpinBox,
)
from PySide6.QtCore import QEvent, Signal, Qt, QTimer
from PySide6.QtGui import QColor, QIcon

from gui import number_format as nf
from gui.states import EmptyNote, tell
from gui.window import ask, choose
from gui import icons
from gui.theme import current_tokens
from gui import palette
from gui import style_kit as sk
from i18n import language, tr

# COL_ID holds the id of the element (A5, S5-in) for the program, it is hidden.
COLS = ["ID", tr("Element"), tr("From [km]"), "L [m]", "R [m]", tr("Lt [m]"), "α [°]",
        "Δ [m]", tr("State")]
COL_TIPS = [
    "", tr("Number of the element from the start of the line and its kind"),
    tr("Chainage where the element starts"), tr("Length"),
    tr("Radius of the circular curve, can be edited"),
    tr("Length of the transition curve, can be edited"),
    tr("Angle the curve turns by"), tr("Largest distance from the OSM track"),
    tr("Whether the distance keeps within the limit of the project"),
]
COL_ID, COL_TYPE, COL_STA, COL_LEN, COL_R, COL_SL, COL_DEFL, COL_DEV, COL_STATE = range(9)

FILTER_ALL, FILTER_CURVES, FILTER_CHECK = "all", "curves", "check"

# Lines shorter than this between two spirals qualify for the merge action
MERGE_LINE_THRESHOLD = 30.0
# Lines longer than this offer "Split here" (inserts a PI at its midpoint)
MIN_SPLIT_LINE_LENGTH = 15.0


class ElementTableDock(QWidget):
    rebuilt                  = Signal(list, dict, object)  # (elements, metrics, splice|None)
    # (selected element_ids, pan) → map highlight; pan only for a selection
    # the user just made, never for a re-push after an edit
    elements_selected        = Signal(list, bool)
    log_message              = Signal(str, str)    # (text, level) → log panel
    accept_requested         = Signal()            # "Accept alignment"
    selection_changed        = Signal()            # commands of the ribbon re-check themselves
    check_count_changed      = Signal(int)         # elements over the limit
    # Radius/spiral-length live preview (Part A): a cheap, map-only tick
    # while the spinbox is being dragged/typed into — App refreshes just the
    # map from (elements, splice), skipping the table/metrics/log/staleness
    # catch-up that `rebuilt` triggers (mirrors the PI-drag preview signals).
    preview_changed           = Signal(list, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tokens         = current_tokens()
        self._model          = None     # PIAlignment or None (read-only)
        self._elements: list = []
        self._check_interval = 5.0
        self._limit: float | None = None    # largest deviation the project allows
        self._devs: list     = []       # per element, None where no OSM point lies on it
        self._check_count    = 0
        self._filter         = FILTER_ALL
        self._active_rows: set = set()  # rows whose number field looks like one
        self._populating     = False
        self._pending: dict  = {}       # pi_index -> {field: value}
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        # 800 ms (was 300): keyboard-tracking is off on the value spinboxes
        # (Part 2A) so mid-typing digits never reach here at all — this
        # interval only matters for the gap between the LAST real edit and
        # the full table/metrics/log catch-up, and 800 ms comfortably
        # outlasts a spin-button/wheel-step burst.
        self._debounce.setInterval(800)
        self._debounce.timeout.connect(self._apply_pending)
        # Live preview (Part A): mirrors the PI-drag start/tick/end pattern.
        # A "gesture" is one continuous stretch of ticks on the SAME
        # (pi_index, field) — history is pushed once, at its first tick, not
        # on every tick and not (again) when the debounce above commits.
        self._live_preview_enabled = True   # synced from App._prefs
        self._preview_gesture: tuple[int, str] | None = None
        self._preview_pending: tuple[int, str, float] | None = None
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.setInterval(0)
        self._preview_timer.timeout.connect(self._apply_preview_tick)
        # Set by App: on_before_edit(label) is called just BEFORE every
        # model mutation below, so the toolbar's Back/Forward undo/redo
        # (Part B) has a snapshot of the pre-edit state; on_edit_failed()
        # discards that snapshot when the attempted edit turned out to be a
        # no-op (the mutator reported failure). Both None outside an
        # editing step.
        self.on_before_edit = None
        self.on_edit_failed = None
        self._build()

    def _push_history(self, label: str):
        if self.on_before_edit is not None and self._model is not None:
            self.on_before_edit(label)

    def _discard_history(self):
        if self.on_edit_failed is not None:
            self.on_edit_failed()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        # ── Search, filters, the main action ──────────────────────────
        top = QHBoxLayout()
        top.setContentsMargins(10, 8, 10, 8)
        top.setSpacing(8)
        self._search = QLineEdit()
        self._search.setPlaceholderText(tr("km, type or number"))
        self._search.setAccessibleName(tr("Find an element by km, type or number"))
        self._search.setClearButtonEnabled(True)
        self._search.setMinimumWidth(100)
        self._search.setMaximumWidth(170)
        self._search.textChanged.connect(self._apply_filter)
        top.addWidget(self._search, 1)

        segments = QHBoxLayout()
        segments.setSpacing(0)
        self._filter_group = QButtonGroup(self)
        self._filter_btns: dict[str, QPushButton] = {}
        for key, place in ((FILTER_ALL, "first"), (FILTER_CURVES, "middle"),
                           (FILTER_CHECK, "last")):
            btn = QPushButton()
            btn.setCheckable(True)
            btn.setProperty("segment", place)
            sk.compact(btn)
            btn.clicked.connect(lambda _=False, k=key: self.set_filter(k))
            self._filter_group.addButton(btn)
            self._filter_btns[key] = btn
            segments.addWidget(btn)
        self._filter_btns[FILTER_ALL].setChecked(True)
        top.addLayout(segments)
        top.addStretch()

        # Merges are near-instant (span-local rebuild), so a full progress
        # worker isn't warranted — this indeterminate bar just keeps a rare
        # slow case (a very long alignment) from reading as a frozen UI.
        self._merge_busy_bar = QProgressBar()
        self._merge_busy_bar.setRange(0, 0)
        self._merge_busy_bar.setTextVisible(False)
        self._merge_busy_bar.setFixedSize(40, 12)
        self._merge_busy_bar.setVisible(False)
        top.addWidget(self._merge_busy_bar)

        self._accept_btn = QPushButton(tr("Accept alignment"))
        self._accept_btn.setProperty("primary", True)
        self._accept_btn.setToolTip(tr("Use this alignment and go on to the stations."))
        self._accept_btn.clicked.connect(self.accept_requested.emit)
        top.addWidget(self._accept_btn)
        v.addLayout(top)

        # ── Table ─────────────────────────────────────────────────────
        self._table = QTableWidget(0, len(COLS))
        self._empty = EmptyNote(self._table, self._empty_text(""))
        self._table.setHorizontalHeaderLabels(COLS)
        for col, tip in enumerate(COL_TIPS):
            self._table.horizontalHeaderItem(col).setToolTip(tip)
            if col >= COL_STA:
                self._table.horizontalHeaderItem(col).setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | (Qt.AlignmentFlag.AlignLeft if col == COL_STATE
                       else Qt.AlignmentFlag.AlignRight))
        self._table.horizontalHeaderItem(COL_TYPE).setTextAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self._table.setProperty("frameless", True)
        self._table.setAccessibleName(tr("Alignment elements"))
        self._table.verticalHeader().setVisible(False)
        self._table.setWordWrap(False)
        self._table.setShowGrid(False)      # the rows carry their own line
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        hdr = self._table.horizontalHeader()
        hdr.setHighlightSections(False)
        # Interactive with sane defaults and a horizontal scrollbar: sizing a
        # column to its contents never asks the number fields in the cells.
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        hdr.setMinimumSectionSize(40)
        for col, width in (
            (COL_ID, 55), (COL_TYPE, 138), (COL_STA, 70), (COL_LEN, 62),
            (COL_R, 74), (COL_SL, 58), (COL_DEFL, 48), (COL_DEV, 46),
        ):
            self._table.setColumnWidth(col, width)
        hdr.setSectionResizeMode(COL_STATE, QHeaderView.ResizeMode.Stretch)
        self._table.setColumnHidden(COL_ID, True)
        self._table.setHorizontalScrollMode(
            QAbstractItemView.ScrollMode.ScrollPerPixel)
        self._table.verticalHeader().setDefaultSectionSize(29)
        self._table.itemSelectionChanged.connect(self._on_selection)
        v.addWidget(self._table, 1)

        # ── Commands of the selected element ──────────────────────────
        from gui.scroll_row import mount_horizontal_scroll
        bar = QWidget()
        row = QHBoxLayout(bar)
        row.setContentsMargins(10, 6, 10, 6)
        row.setSpacing(6)
        self._bar_lbl = QLabel("")
        self._bar_lbl.setProperty("columnTitle", True)
        row.addWidget(self._bar_lbl)
        self._bar_btns: dict[str, QPushButton] = {}
        for key, text, tip, run in (
            ("restore", tr("Restore"), tr("Put the omitted curve back."), self._restore_pi),
            ("omit", tr("Omit"),
             tr("Leave this curve out. Its neighbours take over the angle and it "
                "can be restored at the end of the table."), self._omit_pi),
            ("reset", tr("Default values"),
             tr("Put the radius and the transition length back to the values the "
                "program estimated."), self._reset_pi),
            ("spirals_off", tr("No transition curves"),
             tr("Remove the transition curves here, the circular curve then meets "
                "the straights directly."), self._remove_spirals),
            ("spirals_on", tr("With transition curves"),
             tr("Add transition curves of the default length on both sides."),
             self._add_spirals),
            ("split", tr("Insert vertex"),
             tr("Insert a vertex (PI) in the middle of this straight, for a curve "
                "the first fit left out."), None),
            ("join", tr("Join curves"),
             tr("Remove this short straight by making the transition curves on "
                "both sides longer."), None),
            ("delete", tr("Delete…"),
             tr("Remove the vertex (PI) of this curve for good. Omit only leaves "
                "it out and can be taken back."), self._delete_pi),
        ):
            btn = sk.compact(QPushButton(text))
            btn.setToolTip(tip)
            btn.setVisible(False)
            if run is not None:
                btn.clicked.connect(
                    lambda _=False, f=run: self._run_on_selected_pi(f))
            row.addWidget(btn)
            self._bar_btns[key] = btn
        self._bar_btns["delete"].setProperty("destructiveAction", True)
        self._bar_btns["split"].clicked.connect(self._split_selected)
        self._bar_btns["join"].clicked.connect(self._join_selected)
        row.addStretch()
        v.addWidget(mount_horizontal_scroll(bar, self))
        self._refresh_filter_texts()
        self._refresh_bar()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def prepare(self, pi_model, elements: list, check_interval: float = 5.0,
                limit: float | None = None):
        """
        Show `elements`; if `pi_model` (PIAlignment) is given, enable editing.
        `limit`: the largest deviation of the project, None keeps the last one.
        """
        self._model          = pi_model
        self._elements       = list(elements or [])
        self._check_interval = check_interval
        if limit is not None:
            self._limit = float(limit)
        self._pending.clear()
        self._preview_gesture = None
        self._preview_pending = None
        self._accept_btn.setEnabled(bool(self._elements))
        self._populate()

    def clear(self):
        self._model    = None
        self._elements = []
        self._pending.clear()
        self._preview_gesture = None
        self._preview_pending = None
        self._table.setRowCount(0)
        self._apply_filter()
        self._accept_btn.setEnabled(False)
        self._refresh_deviations()
        self._refresh_bar()

    def current_elements(self) -> list:
        return self._elements

    def set_live_preview(self, on: bool):
        """Radius/spiral-length edits get a cheap live map preview while
        dragging/typing when on; off reproduces the exact pre-Part-A
        behavior (only the debounced full commit). Mirrors
        MapWidget.set_live_drag_preview — same `live_drag_preview` pref."""
        self._live_preview_enabled = bool(on)

    # ------------------------------------------------------------------
    # Theming
    # ------------------------------------------------------------------

    def applyTheme(self, isDark=None, tokens: dict | None = None):
        """Restyle in place after a theme switch (COYPU's dock convention)."""
        self._tokens = tokens or current_tokens()
        # The state carries a sign and a colour, omitted rows a colour
        if self._elements:
            self._table.setRowCount(0)
            self._populate()

    # ------------------------------------------------------------------
    # Population
    # ------------------------------------------------------------------

    def _mk_item(self, text: str, color: QColor | None = None,
                 align_right: bool = True):
        it = QTableWidgetItem(text)
        it.setFlags(Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled)
        if color:
            it.setForeground(color)
        if align_right:
            it.setTextAlignment(Qt.AlignmentFlag.AlignRight
                                | Qt.AlignmentFlag.AlignVCenter)
        return it

    def _displayed_ids(self) -> list:
        """element_id of every currently displayed row (incl. omitted-PI rows)."""
        out = []
        for r in range(self._table.rowCount()):
            it = self._table.item(r, COL_ID)
            out.append(it.text() if it is not None else None)
        return out

    def _expected_ids(self) -> list:
        """The ids _populate() would produce for the current model/elements."""
        out = [el.get("element_id", f"#{i}") for i, el in enumerate(self._elements)]
        if self._model is not None:
            out += [tr("Vertex {0}", p.index) for p in self._model.pis if p.omitted]
        return out

    def _update_in_place(self) -> bool:
        """
        Fast path: the row structure is unchanged (the usual case for radius /
        spiral-length edits — ids only change on merges and omits), so just
        refresh the value cells instead of tearing down and recreating ~6 300
        Qt objects (items + per-row buttons).
        """
        if self._displayed_ids() != self._expected_ids():
            return False
        self._populating = True
        self._table.setUpdatesEnabled(False)
        try:
            specs = self._row_specs()
            for r, spec in enumerate(specs):
                self._refresh_row(r, spec)
        except Exception:
            return False
        finally:
            self._populating = False
            self._table.setUpdatesEnabled(True)
        return True

    def _row_specs(self) -> list:
        """One spec per row _populate would produce (elements + omitted PIs)."""
        editable = self._model is not None
        specs = []
        for i, el in enumerate(self._elements):
            specs.append({
                "kind": "el", "i": i, "el": el,
                "id": el.get("element_id", f"#{i}"),
                "sig": (el.get("type", "?"), editable and el.get("_pi") is not None),
            })
        if editable:
            for pid in self._model.pis:
                if pid.omitted:
                    specs.append({"kind": "om", "pid": pid,
                                  "id": tr("Vertex {0}", pid.index), "sig": ("omitted",)})
        return specs

    def _fill_row(self, row: int, spec: dict):
        """Create all items and the number field of one row from its spec."""
        editable = self._model is not None
        grey = QColor(self._tokens["inkSoft"]) if spec["kind"] == "om" else None
        for c in range(len(COLS)):
            self._table.setItem(row, c, self._mk_item(
                nf.NO_VALUE_TEXT, color=grey,
                align_right=c not in (COL_ID, COL_TYPE, COL_STATE)))
        self._table.item(row, COL_STATE).setText("")
        if spec["kind"] == "el" and editable and spec["el"].get("_pi") is not None:
            el, pi = spec["el"], spec["el"]["_pi"]
            if el.get("type") == "Arc":
                self._put_spin(row, COL_R, pi, "radius",
                               float(el.get("radius", 0.0)), 1.0, 100000.0)
            elif el.get("type") == "Spiral":
                self._put_spin(row, COL_SL, pi, "spiral_len",
                               float(el.get("length", 0.0)), 0.0, 1000.0)
        self._refresh_row(row, spec)

    def _put_spin(self, row, col, pi, field, value, minimum, maximum):
        self._table.item(row, col).setText("")
        self._table.setCellWidget(row, col, self._mk_value_spin(
            pi, field, value, minimum=minimum, maximum=maximum))

    def _refresh_row(self, row: int, spec: dict):
        """Write the values of one row whose structure already fits."""
        def put(col, text, tip=""):
            it = self._table.item(row, col)
            if it.text() != text:
                it.setText(text)
            if it.toolTip() != tip:
                it.setToolTip(tip)

        id_item = self._table.item(row, COL_ID)
        id_item.setText(spec["id"])
        if spec["kind"] == "om":
            pid = spec["pid"]
            put(COL_TYPE, tr("Vertex {0}, omitted", pid.index),
                tr("A curve left out of the alignment. Select it to restore it."))
            put(COL_DEFL, nf.number(math.degrees(pid.deflection), 2, True))
            put(COL_STATE, tr("Omitted"))
            id_item.setData(Qt.ItemDataRole.UserRole,
                            {"pi": pid.index, "etype": "omitted", "sig": spec["sig"]})
            return

        i, el = spec["i"], spec["el"]
        et     = el.get("type", "?")
        pi     = el.get("_pi")
        length = float(el.get("length", 0.0))
        put(COL_TYPE, f"{i + 1}, {self._element_label(el)}", self._element_tip(el))
        put(COL_STA, nf.number(float(el.get("sta_start", 0.0)) / 1000.0, 3))
        put(COL_LEN, nf.number(length, 1))
        if et == "Arc":
            self._refresh_value_cell(row, COL_R, pi, float(el.get("radius", 0.0)))
            defl = el.get("_deflection")
            put(COL_DEFL, nf.number(abs(math.degrees(defl)), 2)
                if defl is not None else nf.NO_VALUE_TEXT)
        elif et == "Spiral":
            self._refresh_value_cell(row, COL_SL, pi, length)
        else:
            put(COL_R, "∞")
        id_item.setData(Qt.ItemDataRole.UserRole,
                        {"pi": pi, "etype": et, "elem_index": i,
                         "sig": spec["sig"]})

    def _element_label(self, el: dict) -> str:
        """The name inside a row, after the number, so without a capital.
        A German noun keeps its own."""
        name = palette.element_name(el)
        return name if language() == "de" else name[:1].lower() + name[1:]

    def _element_tip(self, el: dict) -> str:
        """What the columns have no room for."""
        lines = []
        if el.get("type") == "Spiral":
            r = self._spiral_R(el)
            into = math.isinf(float(el.get("radius_start", math.inf)))
            lines.append(tr("Into the curve") if into else tr("Out of the curve"))
            if math.isfinite(r):
                lines.append(f"R = {nf.number(r, 1)} m")
            lines.append(f"A = {nf.number(float(el.get('clothoid_A', 0.0)), 1)} m")
        if el.get("_pi") is not None:
            lines.append(tr("Vertex (PI) {0}", el['_pi']))
        return "\n".join(lines)

    # -- distance from the OSM track -----------------------------------

    def _element_deviations(self) -> list:
        """Largest deviation per element from the statistics of the last
        rebuild. An element no OSM point lies on has none."""
        stats = getattr(self._model, "last_stats", None) or {}
        per = stats.get("per_element")
        if per is not None and len(per) == len(self._elements):
            return [float(p[0]) if p[2] else None for p in per]
        return [el.get("_max_dev") for el in self._elements]

    def is_over_limit(self, i: int) -> bool:
        d = self._devs[i] if i < len(self._devs) else None
        return bool(self._limit) and d is not None and d > self._limit

    def check_count(self) -> int:
        return self._check_count

    def _refresh_deviations(self):
        """Fill the deviation and state columns of every row: one edit can
        move the points of its neighbours to another element too."""
        self._devs = self._element_deviations()
        warn = QColor(self._tokens["warning"])
        ink = QColor(self._tokens["ink"])
        for i, d in enumerate(self._devs):
            if i >= self._table.rowCount():
                break
            text = nf.NO_VALUE_TEXT if d is None else nf.number(d, 2)
            dev, state = self._table.item(i, COL_DEV), self._table.item(i, COL_STATE)
            if dev.text() != text:
                dev.setText(text)
            over = self.is_over_limit(i)
            if over != bool(state.text()):
                state.setText(tr("To check") if over else "")
                state.setIcon(self._warning_icon() if over else QIcon())
                state.setForeground(warn if over else ink)
                state.setToolTip(
                    tr("The distance from the OSM track is over the limit of "
                       "{0} m.", nf.number(self._limit, 2)) if over else "")
        count = sum(self.is_over_limit(i) for i in range(len(self._devs)))
        if count != self._check_count:
            self._check_count = count
            self.check_count_changed.emit(count)
        self._refresh_filter_texts()
        self._apply_filter()

    @staticmethod
    def _warning_icon() -> QIcon:
        return icons.makeSign("warning")

    # -- filter and search ---------------------------------------------

    def set_filter(self, key: str):
        self._filter = key
        self._filter_btns[key].setChecked(True)
        self._apply_filter()

    def _refresh_filter_texts(self):
        curves = sum(1 for e in self._elements if e.get("type") == "Arc")
        for key, word, n in ((FILTER_ALL, tr("All"), len(self._elements)),
                             (FILTER_CURVES, tr("Curves"), curves),
                             (FILTER_CHECK, tr("To check"), self._check_count)):
            self._filter_btns[key].setText(f"{word} {nf.number(n)}")

    def _apply_filter(self, *_):
        wanted = self._search.text().strip()
        plain = self._filter == FILTER_ALL and not wanted
        for r in range(self._table.rowCount()):
            hide = not plain and not self._row_matches(r, wanted)
            if hide != self._table.isRowHidden(r):
                self._table.setRowHidden(r, hide)
        self._empty.say(self._empty_text(wanted))

    def _empty_text(self, wanted: str) -> str:
        if not self._elements:
            return (tr("No alignment yet. Choose a candidate in the step "
                       "Candidates, its elements will be listed here."))
        if wanted:
            return tr("No element matches “{0}”. Clear the search to see all.", wanted)
        if self._filter == FILTER_CHECK:
            return tr("Nothing to check. Every element is within the limit.")
        return tr("The alignment has no curves.")

    def _row_matches(self, row: int, wanted: str) -> bool:
        meta = self._table.item(row, COL_ID).data(Qt.ItemDataRole.UserRole) or {}
        i = meta.get("elem_index")
        if self._filter == FILTER_CURVES and meta.get("etype") not in ("Arc", "omitted"):
            return False
        if self._filter == FILTER_CHECK and (i is None or not self.is_over_limit(i)):
            return False
        if not wanted:
            return True
        text = wanted.casefold().removeprefix("km").strip()
        try:
            value = nf.parseInput(text)
        except ValueError:
            return text in self._table.item(row, COL_TYPE).text().casefold()
        if i is None:
            return False
        if text.isdigit() and not wanted.casefold().startswith("km"):
            return i + 1 == int(text)
        start = float(self._elements[i].get("sta_start", 0.0))
        return start <= value * 1000.0 < start + float(self._elements[i].get("length", 0.0))

    # -- commands of the selected element ------------------------------

    def _selected_meta(self) -> dict | None:
        rows = self._table.selectionModel().selectedRows()
        if len(rows) != 1:
            return None
        it = self._table.item(rows[0].row(), COL_ID)
        return (it.data(Qt.ItemDataRole.UserRole) or {}) if it is not None else None

    def _refresh_bar(self):
        """Offer what makes sense for the selection and nothing else."""
        shown: set = set()
        count = len(self._table.selectionModel().selectedRows())
        meta = self._selected_meta()
        if not self._elements:
            label = ""
        elif count == 0:
            label = tr("Select an element in the table or on the map")
        elif count > 1:
            label = tr("{0} elements selected", count)
        elif meta.get("etype") == "omitted":
            label = tr("Vertex {0}", meta['pi'])
            shown = {"restore", "delete"}
        else:
            i = meta["elem_index"]
            label = tr("Element {0}", i + 1)
            if self._model is None:
                label += tr(", this level cannot be edited")
            elif meta["etype"] == "Line":
                shown = {key for key, ok in zip(("join", "split"),
                                                self._line_options(i)) if ok}
            elif meta.get("pi") is not None:
                shown = {"omit", "reset", "delete"} | self._spiral_options(meta["pi"])
        self._bar_lbl.setText(label)
        for key, btn in self._bar_btns.items():
            btn.setVisible(key in shown)

    def _line_options(self, i: int) -> tuple[bool, bool]:
        """(can the curves around straight *i* be joined, can it be split)"""
        els = self._elements
        length = float(els[i].get("length", 0.0))
        join = False
        if 0 < i < len(els) - 1 and length < MERGE_LINE_THRESHOLD:
            a, b = els[i - 1], els[i + 1]
            join = (a.get("type") == b.get("type") == "Spiral"
                    and math.isinf(float(a.get("radius_end", 0.0) or 0.0))
                    and math.isinf(float(b.get("radius_start", 0.0) or 0.0))
                    and a.get("_pi") is not None and b.get("_pi") is not None)
        return join, length >= MIN_SPLIT_LINE_LENGTH

    def _spiral_options(self, pi: int) -> set:
        """Level 2 never offers transition curves, the model would refuse."""
        if any(e.get("type") == "Spiral" and e.get("_pi") == pi for e in self._elements):
            return {"spirals_off"}
        return {"spirals_on"} if self._model.use_spirals else set()

    def _run_on_selected_pi(self, run):
        meta = self._selected_meta()
        if meta is not None and meta.get("pi") is not None:
            run(meta["pi"])
            self._refresh_bar()

    def _split_selected(self):
        meta = self._selected_meta()
        if meta is not None and meta.get("elem_index") is not None:
            self._split_line(meta["elem_index"])

    def _join_selected(self):
        meta = self._selected_meta()
        i = (meta or {}).get("elem_index")
        if i is not None and self._line_options(i)[0]:
            self._merge_spirals(self._elements[i - 1]["_pi"], self._elements[i + 1]["_pi"])

    def _update_diff(self) -> bool:
        """
        Structural diff: keep the common prefix (same id + signature) and
        common suffix (same signature; ids/stations are refreshed in place —
        they shift after a merge renumbers downstream elements), rebuild only
        the middle rows. Turns a merge's table update from ~N rows of Qt
        churn into ~6.
        """
        specs = self._row_specs()
        n_new, n_old = len(specs), self._table.rowCount()
        lim = min(n_old, n_new)

        p = 0
        while p < lim:
            it = self._table.item(p, COL_ID)
            if it is None:
                return False
            meta = it.data(Qt.ItemDataRole.UserRole) or {}
            if it.text() == specs[p]["id"] and meta.get("sig") == specs[p]["sig"]:
                p += 1
            else:
                break

        s = 0
        while s < lim - p:
            it = self._table.item(n_old - 1 - s, COL_ID)
            if it is None:
                return False
            meta = it.data(Qt.ItemDataRole.UserRole) or {}
            if meta.get("sig") == specs[n_new - 1 - s]["sig"]:
                s += 1
            else:
                break

        if p + s == 0:
            return False                     # nothing reusable — full rebuild
        mid_old = n_old - p - s
        mid_new = n_new - p - s

        self._populating = True
        self._table.setUpdatesEnabled(False)
        try:
            for _ in range(mid_old):
                self._table.removeRow(p)
            for q in range(mid_new):
                self._table.insertRow(p + q)
                self._fill_row(p + q, specs[p + q])
            for q in range(s):
                r = p + mid_new + q
                self._refresh_row(r, specs[r])
        finally:
            self._populating = False
            self._table.setUpdatesEnabled(True)
        return True

    def _populate(self):
        self._populate_rows()
        self._refresh_deviations()
        self._refresh_bar()

    def _populate_rows(self):
        # Fast paths first — keep interactive edits snappy on long alignments:
        # identical structure → cell updates only; localized change → diff.
        if self._table.rowCount() and self._update_in_place():
            # Part 2B: the map side just redrew the edited span with fresh,
            # unselected layers (patch_alignment_segmented/
            # update_alignment_segmented reset _last_highlight_ids), so the
            # selected row's halo would silently vanish on every radius/
            # spiral commit unless the selection is re-pushed — same reason
            # _update_diff below re-emits deliberately. reemit: restore the
            # glow only, never move the camera mid-edit.
            self._on_selection(reemit=True)
            return
        if self._table.rowCount() and self._update_diff():
            # rows were removed — re-emit the (possibly shrunken) selection
            # once, deliberately
            self._on_selection(reemit=True)
            return

        # Preserve the current selection (blue rows) across the repopulation
        # that follows every value edit / rebuild.
        prev_sel: set = set()
        sm = self._table.selectionModel()
        if sm is not None:
            for r in (x.row() for x in sm.selectedRows()):
                it = self._table.item(r, COL_ID)
                if it is not None:
                    prev_sel.add(it.text())

        self._populating = True
        self._table.setUpdatesEnabled(False)
        try:
            self._table.setRowCount(0)
            for row, spec in enumerate(self._row_specs()):
                self._table.insertRow(row)
                self._fill_row(row, spec)
        finally:
            self._populating = False
            self._table.setUpdatesEnabled(True)

        # Restore the previous selection so edited rows stay highlighted
        if prev_sel:
            from PySide6.QtCore import QItemSelectionModel
            sm = self._table.selectionModel()
            self._table.blockSignals(True)
            try:
                for r in range(self._table.rowCount()):
                    it = self._table.item(r, COL_ID)
                    if it is not None and it.text() in prev_sel:
                        sm.select(self._table.model().index(r, 0),
                                  QItemSelectionModel.SelectionFlag.Select
                                  | QItemSelectionModel.SelectionFlag.Rows)
            finally:
                self._table.blockSignals(False)
            self._on_selection(reemit=True)   # single re-emit → glow restored

    @staticmethod
    def _spiral_R(el: dict) -> float:
        r_st = float(el.get("radius_start", float("inf")))
        r_en = float(el.get("radius_end",   float("inf")))
        return r_en if math.isinf(r_st) else r_st

    # ------------------------------------------------------------------
    # Editing
    # ------------------------------------------------------------------

    def _mk_value_spin(self, pi_index: int, field: str, value: float,
                       minimum: float, maximum: float,
                       step: float = 5.0, decimals: int = 1) -> QDoubleSpinBox:
        """Embedded radius/spiral-length editor (replaces the old free-text
        cell) — `valueChanged` fires on every tick (arrow click, wheel step,
        or — since keyboard tracking is off — Enter/focus-out, never on a
        mid-typing digit), driving the live preview below; the debounced
        `_pending`/`_apply_pending` commit path is unchanged.

        `setKeyboardTracking(False)` is the actual fix for "typing 2 on the
        way to 200 destroys the spiral": Qt emits `valueChanged` for every
        typed digit by default (9, 99, 999 style), each one a real (if
        transient) geometry rebuild; with it off, typed digits only commit
        once — on Return or focus-out (`editingFinished`, wired below) —
        while arrow-click/wheel stepping (which calls `stepBy()`, not the
        keyboard-typing path) still emits immediately, so that live-preview
        feedback is untouched."""
        spin = nf.DecimalSpinBox()
        spin.setRange(minimum, maximum)
        spin.setDecimals(decimals)
        spin.setSingleStep(step)
        spin.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        # ResizeToContents (this table's header mode) never consults a
        # setCellWidget widget's size hint — without an explicit floor the
        # column can size down to the header text alone and squeeze the
        # step arrows (Req 8) out of the cell entirely.
        spin.setMinimumWidth(56)
        spin.setKeyboardTracking(False)
        spin.setValue(value)   # before connecting — no spurious first tick
        spin.setProperty("pi_index", pi_index)
        spin.setProperty("field", field)
        spin.valueChanged.connect(self._on_value_spin_changed)
        spin.editingFinished.connect(self._on_value_spin_editing_finished)
        spin.setAccessibleName(tr("Radius [m]") if field == "radius" else tr("Transition length [m]"))
        # Looks like a plain number until its row is selected
        self._rest_spin(spin, True)
        spin.installEventFilter(self)
        return spin

    @staticmethod
    def _rest_spin(spin: QDoubleSpinBox, resting: bool):
        if spin.property("resting") == resting:
            return
        spin.setProperty("resting", resting)
        spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons if resting
                              else QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        spin.style().unpolish(spin)
        spin.style().polish(spin)

    def eventFilter(self, watched, event):
        """Number fields in the rows: entering one selects its row, and the
        wheel scrolls the table unless the field is being edited."""
        if isinstance(watched, QDoubleSpinBox):
            if (event.type() == QEvent.Type.FocusIn
                    and event.reason() in (Qt.FocusReason.MouseFocusReason,
                                           Qt.FocusReason.TabFocusReason,
                                           Qt.FocusReason.BacktabFocusReason)):
                row = self._table.indexAt(watched.pos()).row()
                if row >= 0 and not self._table.selectionModel().isRowSelected(row):
                    self._table.selectRow(row)
            elif event.type() == QEvent.Type.Wheel and not watched.hasFocus():
                event.ignore()
                return True
        return super().eventFilter(watched, event)

    def _refresh_value_cell(self, row: int, col: int, pi_index,
                            value: float, decimals: int = 1):
        """Route a radius/spiral-length refresh during a structural-reuse
        table update (_refresh_row/_update_in_place, both called only
        inside a `_populating=True` block, so this never reads as a user
        tick) to whichever widget kind the cell currently holds — a
        QDoubleSpinBox (editable model) or a plain read-only item."""
        w = self._table.cellWidget(row, col)
        if isinstance(w, QDoubleSpinBox):
            w.setProperty("pi_index", pi_index)
            w.setValue(value)
        else:
            it = self._table.item(row, col)
            if it is not None:
                it.setText(nf.number(value, decimals))

    def _on_value_spin_changed(self, value: float):
        if self._populating or self._model is None:
            return
        spin = self.sender()
        pi_index = spin.property("pi_index") if spin is not None else None
        field = spin.property("field") if spin is not None else None
        if pi_index is None or field is None:
            return
        self._on_radius_spiral_tick(int(pi_index), str(field), float(value))

    def _on_value_spin_editing_finished(self):
        """Enter / focus-out on a radius or spiral-length cell — flush the
        pending commit immediately instead of waiting out the debounce
        timer (Part 2A: the debounce only exists to coalesce a burst of
        spin-button/wheel ticks; once the user is clearly done, there's no
        reason to make them wait)."""
        if self._populating or self._model is None or not self._pending:
            return
        self._debounce.stop()
        self._apply_pending()

    def _on_radius_spiral_tick(self, pi_index: int, field: str, value: float):
        # Always arm the debounced full commit (table, metrics, log,
        # staleness) — exactly the pre-Part-A behavior, live preview or not.
        self._pending.setdefault(pi_index, {})[field] = value
        self._debounce.start()
        if not self._live_preview_enabled:
            return
        # Gesture-start: push ONE history entry for the whole preview
        # gesture (mirrors App._on_pi_drag_start) — later ticks on the SAME
        # (pi, field) don't push again, and _apply_pending below skips its
        # own push once this has already happened.
        if self._preview_gesture != (pi_index, field):
            self._push_history(tr("change of radius or transition length"))
            self._preview_gesture = (pi_index, field)
        self._preview_pending = (pi_index, field, value)
        if not self._preview_timer.isActive():
            self._preview_timer.start()

    def _apply_preview_tick(self):
        """Fires the latest coalesced live-preview tick: move the model and
        emit `preview_changed` for a map-only refresh — App's handler
        deliberately skips the element table, metrics chip and staleness,
        which the debounced `_apply_pending` catches up on once the user
        stops (mirrors App._apply_pending_drag)."""
        if self._preview_pending is None or self._model is None:
            return
        pi_index, field, value = self._preview_pending
        self._preview_pending = None
        pid = next((p for p in self._model.pis if p.index == pi_index), None)
        if pid is None:
            return
        from geometry.candidates import rebuild_pi_span
        setattr(pid, field, value)
        rebuild_pi_span(self._model, pi_index, pi_index)
        self._elements = list(self._model.elements)
        self.preview_changed.emit(self._elements, self._model.last_splice)

    def _apply_pending(self):
        if self._model is None or not self._pending:
            return
        if self._preview_gesture is None:
            self._push_history(tr("change of radius or transition length"))
        self._preview_gesture = None
        by_index = {p.index: p for p in self._model.pis}
        labels = {"radius": tr("radius of the curve"), "spiral_len": tr("transition length")}
        for pi_idx, changes in self._pending.items():
            pid = by_index.get(pi_idx)
            if pid is None:
                continue
            for field_name, value in changes.items():
                setattr(pid, field_name, value)
                self.log_message.emit(
                    tr("Vertex {0}: {1} "
                       "{2} m…",
                       pi_idx, labels.get(field_name, field_name), nf.number(value, 1)), "info")
        changed = list(self._pending.keys())
        self._pending.clear()
        if changed:
            self._rebuild(span=(min(changed), max(changed)))
        else:
            self._rebuild()

    def _omit_pi(self, pi_index: int):
        self._set_pi(pi_index, omitted=True)

    def _restore_pi(self, pi_index: int):
        self._set_pi(pi_index, omitted=False)

    def _reset_pi(self, pi_index: int):
        pid = next((p for p in self._model.pis if p.index == pi_index), None)
        if pid is None:
            return
        self._push_history(tr("reset vertex {0}", pi_index))
        pid.radius = -1.0
        pid.spiral_len = -1.0
        pid.merged_with_next = False
        self._rebuild(span=(pi_index, pi_index))

    def _add_spirals(self, pi_index: int):
        from geometry.candidates import add_spirals
        if self._model is None:
            return
        self._push_history(tr("add transition curves at vertex {0}", pi_index))
        ok, msg = add_spirals(self._model, pi_index)
        if not ok:
            self._discard_history()
            self.log_message.emit(tr("Add transition curves at vertex {0}: {1}", pi_index, msg), "warn")
            return
        self.log_message.emit(tr("Add transition curves at vertex {0}: {1}", pi_index, msg), "ok")
        self._rebuild(span=(pi_index, pi_index))

    def _remove_spirals(self, pi_index: int):
        from geometry.candidates import remove_spirals
        if self._model is None:
            return
        self._push_history(tr("remove transition curves at vertex {0}", pi_index))
        ok, msg = remove_spirals(self._model, pi_index)
        if not ok:
            self._discard_history()
            self.log_message.emit(tr("Remove transition curves at vertex {0}: {1}",
                                     pi_index, msg), "warn")
            return
        self.log_message.emit(tr("Remove transition curves at vertex {0}: {1}", pi_index, msg), "ok")
        self._rebuild(span=(pi_index, pi_index))

    def _set_pi(self, pi_index: int, omitted: bool):
        if self._model is None:
            return
        pid = next((p for p in self._model.pis if p.index == pi_index), None)
        if pid is None:
            return
        self._push_history(
            tr("omit vertex {0}", pi_index) if omitted else tr("restore vertex {0}", pi_index))
        pid.omitted = omitted
        self._rebuild(span=(pi_index, pi_index))

    def insert_pi_at_xy(self, point_xy) -> tuple[bool, str]:
        """
        Insert a PI at the OSM point nearest `point_xy` (projected coords —
        the map-click pick mode; app.py projects lat/lon before calling
        this). Returns (ok, message); logs and refreshes on success.
        """
        from geometry.candidates import insert_pi, nearest_xy_ref_index
        if self._model is None:
            return False, tr("No editable model.")
        j_ref = nearest_xy_ref_index(self._model, point_xy)
        self._push_history(tr("split at map point"))
        ok, msg = insert_pi(self._model, j_ref)
        if ok:
            self.log_message.emit(msg, "ok")
            self._rebuild(regenerate=False)
        else:
            self._discard_history()
            self.log_message.emit(tr("Split at picked point: {0}", msg), "warn")
        return ok, msg

    def _split_line(self, elem_index: int):
        from geometry.candidates import insert_pi, nearest_xy_ref_index
        if self._model is None or elem_index >= len(self._elements):
            return
        el = self._elements[elem_index]
        mid = [(el["start"][0] + el["end"][0]) / 2.0,
               (el["start"][1] + el["end"][1]) / 2.0]
        j_ref = nearest_xy_ref_index(self._model, mid)
        self._push_history(tr("split line"))
        ok, msg = insert_pi(self._model, j_ref)
        if not ok:
            self._discard_history()
            self.log_message.emit(tr("Split line: {0}", msg), "warn")
            tell(self, "warning", msg)
            return
        self.log_message.emit(msg, "ok")
        self._rebuild(regenerate=False)   # insert_pi already rebuilt

    def _delete_pi(self, pi_index: int):
        from geometry.candidates import delete_pi
        if self._model is None:
            return
        if not ask(self, tr("Delete vertex"),
                   tr("Delete vertex {0}? The curves beside it will connect "
                      "directly.\n\nOmit leaves the curve out as well, but keeps the "
                      "vertex in the table so it can be brought back.", pi_index),
                   tr("Delete vertex"), tr("Keep vertex")):
            return
        self._push_history(tr("delete vertex {0}", pi_index))
        ok, msg = delete_pi(self._model, pi_index)
        if not ok:
            self._discard_history()
            self.log_message.emit(tr("Delete vertex {0}: {1}", pi_index, msg), "warn")
            tell(self, "warning", msg)
            return
        self.log_message.emit(msg, "ok")
        self._rebuild(regenerate=False)   # delete_pi already rebuilt

    def trim(self, which: str):
        from geometry.candidates import trim_alignment, nearest_xy_ref_index
        el = self._selected_single_element()
        if self._model is None or el is None:
            return
        pt = el["start"] if which == "start" else el["end"]
        j_ref = nearest_xy_ref_index(self._model, pt)
        n = len(self._model.xy_ref)
        j_start, j_end = (j_ref, n - 1) if which == "start" else (0, j_ref)
        removed_pts = j_start + (n - 1 - j_end)
        before = which == "start"
        name = tr("Trim before") if before else tr("Trim after")
        if not ask(self, name,
                   (tr("Remove the alignment before the selected element?") if before
                    else tr("Remove the alignment after the selected element?"))
                   + tr("\n\n{0} of {1} OSM points "
                      "will go. Undo brings them back.", nf.number(removed_pts), nf.number(n)),
                   name, tr("Keep the whole line")):
            return
        self._push_history(name)
        ok, msg = trim_alignment(self._model, j_start, j_end)
        if not ok:
            self._discard_history()
            self.log_message.emit(f"{name}: {msg}", "warn")
            tell(self, "warning", tr("The alignment cannot be trimmed here. {0}", msg))
            return
        self.log_message.emit(msg, "ok")
        self._rebuild(regenerate=False)   # trim_alignment already rebuilt

    def _merge_spirals(self, pi_a: int, pi_b: int):
        from geometry.candidates import merge_intermediate_line
        if self._model is None:
            return
        self._push_history(tr("join curves at vertices {0}+{1}", pi_a, pi_b))
        ok, msg = merge_intermediate_line(self._model, pi_a, pi_b)
        if not ok:
            self._discard_history()
            self.log_message.emit(tr("Join curves at vertices {0}+{1}: {2}", pi_a, pi_b, msg), "warn")
            tell(self, "warning", tr("The curves at vertices {0} and {1} cannot be joined. {2}",
                                     pi_a, pi_b, msg))
            return
        self.log_message.emit(tr("Join curves at vertices {0}+{1}: {2}", pi_a, pi_b, msg), "ok")
        self._rebuild(regenerate=False)   # merge already rebuilt the geometry

    def _undo_merge(self, pi_a: int):
        from geometry.candidates import undo_merge
        if self._model is None:
            return
        self._push_history(tr("undo joining of curves at vertex {0}", pi_a))
        ok, _ = undo_merge(self._model, pi_a)
        if not ok:
            self._discard_history()
        self.log_message.emit(tr("Merge at vertex {0} undone.", pi_a), "info")
        self._rebuild(regenerate=False)   # undo already rebuilt the geometry

    def selected_merge_pi(self) -> int | None:
        """
        The PI a toolbar "Undo merge" quick action would target: the single
        selected row's own merge, or its partner's if it's the second half
        of a pair. None if nothing selected/mergeable is selected.
        """
        if self._model is None:
            return None
        rows = self._table.selectionModel().selectedRows()
        if len(rows) != 1:
            return None
        it = self._table.item(rows[0].row(), COL_ID)
        if it is None:
            return None
        meta = it.data(Qt.ItemDataRole.UserRole) or {}
        pi = meta.get("pi")
        pid = next((p for p in self._model.pis if p.index == pi), None)
        if pid is None:
            return None
        if pid.merged_with_next:
            return pid.index
        if pid.merged_with_prev:
            return pid.merge_partner
        return None

    def undo_selected_merge(self) -> bool:
        """Undo the merge targeted by `selected_merge_pi`. False if none."""
        pi_a = self.selected_merge_pi()
        if pi_a is None:
            return False
        self._undo_merge(pi_a)
        return True

    # ------------------------------------------------------------------
    # Rebuild + metrics
    # ------------------------------------------------------------------

    def _rebuild(self, regenerate: bool = True,
                 span: tuple | None = None):
        """
        Refresh table + map from the model.

        `regenerate=False` is used by the merge/undo handlers: those functions
        already rebuilt the geometry internally. `span=(k_lo, k_hi)` routes a
        value edit / omit / reset through the span-local rebuild — on long
        lines that is ~60x faster than the full reconstruction.
        """
        from geometry.candidates import (rebuild_from_pi_model,
                                         rebuild_pi_span,
                                         metrics_from_stats, evaluate_candidate)
        if regenerate and span is not None:
            rebuild_pi_span(self._model, span[0], span[1])
            els = self._model.elements
        elif regenerate:
            els = rebuild_from_pi_model(self._model)
        else:
            els = self._model.elements
        # The rebuild already made exactly one deviation pass — reuse it.
        stats = getattr(self._model, "last_stats", None)
        if stats:
            metrics = metrics_from_stats(stats, els)
        else:
            metrics = evaluate_candidate(
                els, self._model.xy_ref, self._model.chainages_ref,
                self._check_interval)
        self._elements = els
        self._populate()
        self.rebuilt.emit(els, metrics, getattr(self._model, "last_splice", None))

    # ------------------------------------------------------------------
    # Selection → map highlight
    # ------------------------------------------------------------------

    def _selected_pi_range(self) -> tuple[int, int] | None:
        """
        Derive the PI range from the current row selection.

        Any selection spanning ≥ 2 distinct PIs works: curve rows contribute
        their own PI; selecting the first and last tangent Lines of a section
        contributes every PI of the elements between them.
        """
        rows = sorted(r.row() for r in self._table.selectionModel().selectedRows())
        if len(rows) < 2:
            return None
        # Element indices of the selected rows (skip omitted-PI pseudo rows)
        idxs = []
        for r in rows:
            it = self._table.item(r, COL_ID)
            meta = (it.data(Qt.ItemDataRole.UserRole) or {}) if it else {}
            if meta.get("etype") in (None, "omitted"):
                continue
            idxs.append(meta.get("elem_index", -1))
        idxs = [i for i in idxs if i >= 0]
        if len(idxs) < 2:
            return None
        lo, hi = min(idxs), max(idxs)
        pis = sorted({e.get("_pi") for e in self._elements[lo:hi + 1]
                      if e.get("_pi") is not None})
        if len(pis) < 2:
            return None
        return pis[0], pis[-1]

    def merge_selection(self):
        from geometry.candidates import merge_pi_range, merge_range_ambiguity
        from PySide6.QtWidgets import QApplication
        if self._model is None:
            return
        rng = self._selected_pi_range()
        if rng is None:
            tell(self, "warning",
                 tr("Merging needs at least two curves. Select the rows from the "
                    "first to the last straight of the section in the table."))
            return

        prefer = None
        choice = merge_range_ambiguity(self._model, rng[0], rng[1])
        if choice is not None and choice.needs_choice:
            prefer = self._ask_merge_choice(choice)
            if prefer is None:
                return   # user cancelled

        self._push_history(tr("merge vertices {0}–{1}", rng[0], rng[1]))
        self._merge_busy_bar.setVisible(True)
        QApplication.processEvents()   # let the bar actually paint before the call
        try:
            ok, msg = merge_pi_range(self._model, rng[0], rng[1], prefer=prefer)
        finally:
            self._merge_busy_bar.setVisible(False)
        if not ok:
            self._discard_history()
            self.log_message.emit(tr("Merge vertex range {0}–{1}: {2}", rng[0], rng[1], msg), "warn")
            tell(self, "warning", tr("Vertices {0} to {1} cannot be merged. {2}",
                                     rng[0], rng[1], msg))
            return
        self.log_message.emit(msg, "ok")
        self._rebuild(regenerate=False)   # merge_pi_range already rebuilt

    def _ask_merge_choice(self, choice) -> float | None:
        """
        A range's total turn is genuinely ambiguous (some PI's own reading
        is itself near +-180 deg — see merge_range_ambiguity): let the user
        pick which interpretation they mean. Returns the chosen total in
        radians, or None if cancelled.
        """
        import math as _m
        labels = []
        for c in choice.candidates:
            dev = (tr("deviation {0} m", nf.number(c.max_dev, 2))
                   if c.ok and c.max_dev is not None else tr("cannot be built"))
            labels.append(f"{nf.number(c.total_deg, 0, True)}°, {dev}")
        i = choose(self, tr("Which turn did you mean?"),
                   tr("The curves in this range can be read as a turn to one side "
                      "or to the other."), labels)
        return None if i is None else _m.radians(choice.candidates[i].total_deg)

    def _on_selection(self, reemit: bool = False):
        # Row teardown during (re)population fires selectionChanged too —
        # without this guard every repopulate leaked 2-3 spurious
        # highlightElements IPCs (each a whole-canvas repaint on the map).
        # The tail of _populate re-emits once deliberately.
        # `reemit`: a re-push of the existing selection after an edit —
        # restores the map glow but must not pan the map (a fresh user
        # selection, via itemSelectionChanged, does).
        if self._populating:
            return
        rows = self._table.selectionModel().selectedRows()
        active = {r.row() for r in rows}
        for r in self._active_rows - active:
            self._rest_row(r, True)
        for r in active:
            self._rest_row(r, False)
        self._active_rows = active
        self._refresh_bar()
        self.selection_changed.emit()
        ids = []
        for r in sorted(x.row() for x in rows):
            it = self._table.item(r, COL_ID)
            if it is None:
                continue
            meta = it.data(Qt.ItemDataRole.UserRole) or {}
            if meta.get("etype") not in (None, "omitted"):
                ids.append(it.text())
        self.elements_selected.emit(ids, not reemit)

    def _rest_row(self, row: int, resting: bool):
        for col in (COL_R, COL_SL):
            w = self._table.cellWidget(row, col)
            if isinstance(w, QDoubleSpinBox):
                self._rest_spin(w, resting)

    def _selected_single_element(self) -> dict | None:
        """The one selected row's element dict, or None (0/2+ selected,
        or the selection is an omitted-PI row)."""
        if self._model is None:
            return None
        rows = self._table.selectionModel().selectedRows()
        if len(rows) != 1:
            return None
        it = self._table.item(rows[0].row(), COL_ID)
        if it is None:
            return None
        meta = it.data(Qt.ItemDataRole.UserRole) or {}
        i = meta.get("elem_index")
        if i is None or not (0 <= i < len(self._elements)):
            return None
        return self._elements[i]

    # ------------------------------------------------------------------
    # Map click → table selection (Ctrl toggles into a multi-selection)
    # ------------------------------------------------------------------

    def select_element(self, element_id: str, ctrl: bool = False):
        """
        Select the row of `element_id` (clicked on the map). With ctrl=True
        the row is toggled into the existing selection so a PI range for
        the merge function can be picked directly on the map.
        """
        from PySide6.QtCore import QItemSelectionModel
        row = None
        for r in range(self._table.rowCount()):
            it = self._table.item(r, COL_ID)
            if it is not None and it.text() == element_id:
                row = r
                break
        if row is None:
            return
        self._show_row(row)
        sel_model = self._table.selectionModel()
        idx = self._table.model().index(row, COL_TYPE)
        flag = (QItemSelectionModel.SelectionFlag.Toggle if ctrl
                else QItemSelectionModel.SelectionFlag.ClearAndSelect)
        sel_model.select(idx, flag | QItemSelectionModel.SelectionFlag.Rows)
        self._table.scrollTo(idx)

    def _show_row(self, row: int):
        """A row picked elsewhere (map, strip, command field) must be seen,
        so a filter that hides it is dropped."""
        if self._table.isRowHidden(row):
            self._search.clear()
            self.set_filter(FILTER_ALL)

    def select_pi_curve(self, pi_index: int) -> bool:
        """Select (and scroll the table to) the arc row of PI `pi_index` —
        after an Edit-mode drag/add, so the curve's applied R/L are on
        screen. The map glow follows, but the camera never moves (the user
        is looking at the PI they just edited). False if the PI carries no
        curve (dragged collinear) — the selection is then left alone."""
        from PySide6.QtCore import QItemSelectionModel
        row = None
        for r in range(self._table.rowCount()):
            it = self._table.item(r, COL_ID)
            meta = (it.data(Qt.ItemDataRole.UserRole) or {}) if it else {}
            if meta.get("etype") == "Arc" and meta.get("pi") == pi_index:
                row = r
                break
        if row is None:
            return False
        self._show_row(row)
        idx = self._table.model().index(row, COL_TYPE)
        self._table.blockSignals(True)
        try:
            self._table.selectionModel().select(
                idx, QItemSelectionModel.SelectionFlag.ClearAndSelect
                | QItemSelectionModel.SelectionFlag.Rows)
        finally:
            self._table.blockSignals(False)
        self._table.scrollTo(idx)
        self._on_selection(reemit=True)
        return True
