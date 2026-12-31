"""
Step 5 — Edit alignment.

The step itself is the element table beside the map (handed over by App with
``set_table``), where radii and transition lengths are edited. What works on
many curves at once stands in two windows opened from the ribbon:

* Curve runs — scan, tick rows, apply: runs of same-direction curves joined by
  short straights become one curve with transition curves.
* Transition curves — lengthen the transition curves of the whole alignment.

Both windows stay open beside the map, so the result can be watched while the
limits are being tuned. Automatic consolidation already runs during candidate
generation (see `geometry.candidates.auto_consolidate`), the first window is
there to push its limits further.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QDialog,
    QGroupBox, QFormLayout, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QProgressBar,
    QComboBox, QCheckBox, QPlainTextEdit,
)
from PySide6.QtCore import Signal, Qt

from gui import number_format as nf
from gui import style_kit as sk
from gui.style_kit import ThemedPanel
from gui.window import window_buttons
from gui.theme import current_tokens
from i18n import tr


COLS = ["", tr("Vertices"), tr("Curves"), tr("R before, after [m]"), "Δ [m]", tr("Status")]
COL_CHK, COL_PIS, COL_N, COL_R, COL_DEV, COL_STATUS = range(6)


class Step5Design(ThemedPanel, QWidget):
    design_done    = Signal(list)   # final list[dict] elements → Stations
    model_changed  = Signal()       # consolidation applied/undone → App refresh
    log_message    = Signal(str, str)
    highlight_span = Signal(list)   # element_ids to emphasize on the map

    def __init__(self, parent=None):
        super().__init__(parent)
        self._model = None
        self._working_elements: list[dict] = []
        self._groups: list = []
        self._worker = None    # ConsolidationScanWorker | ConsolidationApplyWorker | None
        self._timer  = None    # ElapsedTimer, started when the current worker began
        # Set by App, mirroring element_table's undo-history hooks — the
        # consolidation Apply is a real edit and must land in the SAME
        # undo/redo stack as every other Refine action.
        self.on_before_edit = None   # callable(label: str)
        self.on_edit_failed = None   # callable()
        self._build()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self):
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self.runs_window = self._build_runs_window()
        self.transitions_window = self._build_transitions_window()

    def set_table(self, table: QWidget):
        """The element table fills this step (App owns it)."""
        self._layout.addWidget(table)

    def _tool_window(self, title: str, size: tuple) -> tuple[QDialog, QVBoxLayout]:
        window = QDialog(self)
        window.setWindowTitle(title)
        window.resize(*size)
        body = QVBoxLayout(window)
        body.setContentsMargins(12, 12, 12, 12)
        body.setSpacing(8)
        return window, body

    @staticmethod
    def open_window(window: QDialog):
        window.show()
        window.raise_()
        window.activateWindow()

    def _build_runs_window(self) -> QDialog:
        window, body = self._tool_window(tr("Curve runs"), (600, 520))

        info = QLabel(
            tr("Merges curves that follow each other and turn the same way into "
               "one curve with transition curves on both sides. A run is offered "
               "only when the new curve stays within the deviation below.")
        )
        self.themed(info, sk.muted_label)
        info.setWordWrap(True)
        body.addWidget(info)

        params = QGroupBox(tr("Rules"))
        pf = QFormLayout(params)
        # Req 7: the 340 px-wide step stack leaves little room for a label
        # column beside a spinbox (padding-right + step arrows) — wrap
        # instead of letting the row clip or the box shrink to unreadable.
        pf.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

        self._straight_spin = nf.DecimalSpinBox()
        self._straight_spin.setRange(0.0, 1000.0)
        self._straight_spin.setSingleStep(10.0)
        self._straight_spin.setValue(30.0)
        self._straight_spin.setDecimals(0)
        self._straight_spin.setSuffix(" m")
        self._straight_spin.setToolTip(
            tr("Curves separated by a straight longer than this are left alone.\n"
               "0 = only curves that touch directly.")
        )
        pf.addRow(tr("Longest straight between:"), self._straight_spin)

        self._dev_spin = nf.DecimalSpinBox()
        self._dev_spin.setRange(0.1, 50.0)
        self._dev_spin.setSingleStep(0.5)
        self._dev_spin.setValue(2.0)
        self._dev_spin.setDecimals(2)
        self._dev_spin.setSuffix(" m")
        self._dev_spin.setToolTip(
            tr("The merged curve must stay within this distance of the OSM\n"
               "track line, otherwise the run is rejected.")
        )
        pf.addRow(tr("Largest deviation:"), self._dev_spin)
        body.addWidget(params)

        self._progress_bar = QProgressBar()
        self._progress_bar.setVisible(False)
        self._progress_bar.setTextVisible(True)
        body.addWidget(self._progress_bar)

        self._status_lbl = QLabel(tr("Find runs lists the curves that can be merged."))
        self.themed(self._status_lbl, sk.muted_label)
        self._status_lbl.setWordWrap(True)
        body.addWidget(self._status_lbl)

        self._table = QTableWidget(0, len(COLS))
        self._table.setHorizontalHeaderLabels(COLS)
        self._table.verticalHeader().setVisible(False)
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        hdr = self._table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(COL_STATUS, QHeaderView.ResizeMode.Stretch)
        # A long run has many radii, the tooltip lists them all
        hdr.setSectionResizeMode(COL_R, QHeaderView.ResizeMode.Interactive)
        self._table.setColumnWidth(COL_R, 150)
        self._table.verticalHeader().setDefaultSectionSize(28)
        self._table.itemSelectionChanged.connect(self._on_row_selected)
        body.addWidget(self._table, 1)

        self._scan_btn = QPushButton(tr("Find runs"))
        self._scan_btn.clicked.connect(self._on_scan)
        self._apply_btn = QPushButton(tr("Merge selected"))
        self._apply_btn.setEnabled(False)
        self._apply_btn.clicked.connect(self._on_apply)
        window_buttons(body, window, self._apply_btn, [self._scan_btn], close=tr("Close"))
        return window

    def _build_transitions_window(self) -> QDialog:
        window, body = self._tool_window(tr("Transition curves"), (420, 400))

        info = QLabel(
            tr("Makes the transition curves longer, up to the length below, "
               "wherever the straights beside them leave room. No transition "
               "curve gets shorter.")
        )
        self.themed(info, sk.muted_label)
        info.setWordWrap(True)
        body.addWidget(info)

        params = QGroupBox(tr("Target"))
        pf = QFormLayout(params)
        pf.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

        self._target_len_spin = nf.DecimalSpinBox()
        self._target_len_spin.setRange(2.0, 1000.0)
        self._target_len_spin.setSingleStep(5.0)
        self._target_len_spin.setValue(60.0)
        self._target_len_spin.setDecimals(0)
        self._target_len_spin.setSuffix(" m")
        pf.addRow(tr("Target transition length:"), self._target_len_spin)

        self._batch_mode_combo = QComboBox()
        # Req 7: a combo sizes itself to its widest item — shortened so it
        # doesn't force the 340 px step panel wider than it has; the detail
        # moved into the tooltip.
        self._batch_mode_combo.addItem(tr("Minimise deviation"), "minimize_deviation")
        self._batch_mode_combo.addItem(tr("Keep radius"), "fixed_radius")
        self._batch_mode_combo.setToolTip(
            tr("Minimise deviation also searches each curve's radius at the\n"
               "new transition length to hug the OSM track as tightly as\n"
               "possible. Keep radius only changes the transition length.")
        )
        pf.addRow(tr("Mode:"), self._batch_mode_combo)

        self._min_radius_chk = QCheckBox(tr("Override minimum radius"))
        self._min_radius_chk.setToolTip(
            tr("Only matters in \"Minimise deviation\" mode — a floor the\n"
               "re-fitted radius search will never go below."))
        pf.addRow(self._min_radius_chk)

        self._min_radius_spin = nf.DecimalSpinBox()
        self._min_radius_spin.setRange(10.0, 100000.0)
        self._min_radius_spin.setSingleStep(50.0)
        self._min_radius_spin.setValue(150.0)
        self._min_radius_spin.setDecimals(0)
        self._min_radius_spin.setSuffix(" m")
        self._min_radius_spin.setEnabled(False)
        self._min_radius_chk.toggled.connect(self._min_radius_spin.setEnabled)
        pf.addRow(tr("Minimum radius:"), self._min_radius_spin)
        body.addWidget(params)

        self._batch_run_btn = QPushButton(tr("Extend transition curves"))
        self._batch_run_btn.clicked.connect(self._on_batch_extend_run)

        self._batch_progress_bar = QProgressBar()
        self._batch_progress_bar.setVisible(False)
        self._batch_progress_bar.setTextVisible(True)
        body.addWidget(self._batch_progress_bar)

        self._batch_status_lbl = QLabel("")
        self.themed(self._batch_status_lbl, sk.muted_label)
        self._batch_status_lbl.setWordWrap(True)
        body.addWidget(self._batch_status_lbl)
        # The curves that were left alone, and why
        self._batch_report = QPlainTextEdit()
        self._batch_report.setReadOnly(True)
        self._batch_report.setMinimumHeight(120)
        self._batch_report.setVisible(False)
        body.addWidget(self._batch_report, 1)
        body.addStretch(0)
        window_buttons(body, window, self._batch_run_btn, close=tr("Close"))
        return window

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def prepare(self, candidate, pi_model, xy, chainages, settings: dict):
        """Called by App when the user selects a candidate in Step 4."""
        self._model = pi_model
        self._working_elements = list(getattr(candidate, "elements", []) or [])
        editable = pi_model is not None

        self._groups = []
        self._table.setRowCount(0)
        self._progress_bar.setVisible(False)
        self._reset_batch_spiral_ui(editable)
        auto_merged = int(getattr(candidate, "auto_merged", 0) or 0)
        if pi_model is None:
            self._status_lbl.setText(
                tr("This level has no vertices to edit (Level 1 is the raw "
                   "track line) — nothing to consolidate."))
            self._scan_btn.setEnabled(False)
            self._apply_btn.setEnabled(False)
        else:
            self._scan_btn.setEnabled(True)
            self._status_lbl.setText(
                (tr("{0} already merged during "
                    "fitting — Find runs looks for more.",
                    nf.count(auto_merged, 'run', 'runs'))
                 if auto_merged > 0 else
                 tr("Find runs lists the curves that can be merged."))
            )

    def _reset_batch_spiral_ui(self, enabled: bool):
        """Shared by prepare()/bind()/reset() — mirrors how each resets the
        Consolidate section's transient state alongside it."""
        self._batch_progress_bar.setVisible(False)
        self._batch_run_btn.setEnabled(enabled)
        self._batch_status_lbl.setText("")

    def set_elements(self, elements: list):
        """Called by App after every table-driven rebuild."""
        self._working_elements = list(elements or [])

    def bind(self, pi_model):
        """Rebind the working PI model without a full `prepare()` — used by
        project load, where there is no `CandidateAlignment` to read a
        snapshot from. Also resets the Consolidate section's
        transient scan state, matching `prepare()`'s behaviour there."""
        self._model = pi_model
        self._groups = []
        self._table.setRowCount(0)
        self._progress_bar.setVisible(False)
        self._reset_batch_spiral_ui(pi_model is not None)
        if pi_model is None:
            self._status_lbl.setText(
                tr("This level has no vertices to edit (Level 1 is the raw "
                   "track line) — nothing to consolidate."))
            self._scan_btn.setEnabled(False)
            self._apply_btn.setEnabled(False)
        else:
            self._scan_btn.setEnabled(True)
            self._apply_btn.setEnabled(False)
            self._status_lbl.setText(tr("Find runs lists the curves that can be merged."))

    def reset(self):
        """Called by App's Start Over."""
        self._model = None
        self._working_elements = []
        self._groups = []
        self.runs_window.close()
        self.transitions_window.close()
        self._table.setRowCount(0)
        self._progress_bar.setVisible(False)
        self._scan_btn.setEnabled(False)
        self._apply_btn.setEnabled(False)
        self._status_lbl.setText(tr("Find runs lists the curves that can be merged."))
        self._reset_batch_spiral_ui(False)

    def accept(self):
        if self._working_elements:
            self.design_done.emit(list(self._working_elements))

    # ------------------------------------------------------------------
    # Consolidate — Scan
    # ------------------------------------------------------------------

    def _on_scan(self):
        from gui.worker import ConsolidationScanWorker
        from gui.progress_util import ElapsedTimer
        if self._model is None or self._worker is not None:
            return
        self._scan_btn.setEnabled(False)
        self._apply_btn.setEnabled(False)
        self._progress_bar.setRange(0, 0)   # indeterminate until the first progress tick
        self._progress_bar.setValue(0)
        self._progress_bar.setVisible(True)
        self._status_lbl.setText(tr("Looking for runs…"))
        self._timer = ElapsedTimer()
        self._worker = ConsolidationScanWorker(
            self._model, self._straight_spin.value(), self._dev_spin.value(), self)
        self._worker.progress.connect(self._on_scan_progress)
        self._worker.finished.connect(self._on_scan_finished)
        self._worker.failed.connect(self._on_scan_failed)
        self._worker.start()

    def _on_scan_progress(self, done: int, total: int):
        from gui.progress_util import format_eta
        if self._progress_bar.maximum() == 0 and total > 0:
            self._progress_bar.setRange(0, total)
        self._progress_bar.setValue(done)
        elapsed = self._timer.elapsed() if self._timer else 0.0
        self._status_lbl.setText(tr("Looking for runs… {0}", format_eta(elapsed, done, total)))

    def _on_scan_finished(self, groups: list):
        self._worker = None
        self._progress_bar.setVisible(False)
        self._scan_btn.setEnabled(True)
        self._groups = groups
        self._populate()
        n_ok = sum(1 for g in self._groups if g["ok"])
        msg = (tr("{0} found, {1} within tolerance.",
                  nf.count(len(self._groups), 'run', 'runs'), n_ok)
               if self._groups else
               tr("No runs of same-direction curves match the rules."))
        self._status_lbl.setText(msg)
        self.log_message.emit(tr("Consolidate scan: {0}", msg), "info")
        self._apply_btn.setEnabled(n_ok > 0)

    def _on_scan_failed(self, error: str):
        self._worker = None
        self._progress_bar.setVisible(False)
        self._status_lbl.setText(tr("The search failed: {0}", error))
        self.log_message.emit(tr("Consolidate scan failed: {0}", error), "error")
        self._scan_btn.setEnabled(True)

    def _populate(self):
        self._table.setRowCount(0)
        from PySide6.QtGui import QColor
        grey = QColor(current_tokens()["inkSoft"])
        for g in self._groups:
            row = self._table.rowCount()
            self._table.insertRow(row)

            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled
                         | Qt.ItemFlag.ItemIsSelectable)
            chk.setCheckState(Qt.CheckState.Checked if g["ok"]
                              else Qt.CheckState.Unchecked)
            self._table.setItem(row, COL_CHK, chk)

            def mk(text, right=False):
                it = QTableWidgetItem(text)
                it.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                if right:
                    it.setTextAlignment(Qt.AlignmentFlag.AlignRight
                                        | Qt.AlignmentFlag.AlignVCenter)
                if not g["ok"]:
                    it.setForeground(grey)
                return it

            self._table.setItem(row, COL_PIS, mk(f"{g['k_from']}–{g['k_to']}"))
            self._table.setItem(row, COL_N,   mk(str(g["n_curves"]), True))
            radii = ", ".join(f"{nf.number(r, 0)}" for r in g["radii_before"])
            after = f"{nf.number(g['radius_after'], 0)}" if g["radius_after"] else nf.NO_VALUE_TEXT
            self._table.setItem(row, COL_R, mk(f"{radii}, {after}"))
            self._table.setItem(row, COL_DEV, mk(
                f"{nf.number(g['max_dev'], 2)}" if g["max_dev"] is not None else nf.NO_VALUE_TEXT, True))
            self._table.setItem(row, COL_STATUS, mk(g["reason"]))
            for col in (COL_R, COL_STATUS):
                cell = self._table.item(row, col)
                cell.setToolTip(cell.text())

    def _on_row_selected(self):
        """Highlight the elements of the selected run on the map."""
        rows = self._table.selectionModel().selectedRows()
        if not rows or self._model is None:
            return
        g = self._groups[rows[0].row()]
        span = range(g["k_from"], g["k_to"] + 1)
        ids = [e.get("element_id") for e in self._model.elements
               if e.get("_pi") in span and e.get("element_id")]
        self.highlight_span.emit(ids)

    # ------------------------------------------------------------------
    # Consolidate — Apply (folded into the shared EditHistory)
    # ------------------------------------------------------------------

    def _selected_groups(self) -> list:
        out = []
        for row, g in enumerate(self._groups):
            it = self._table.item(row, COL_CHK)
            if it is not None and it.checkState() == Qt.CheckState.Checked:
                out.append(dict(g, ok=True))   # honour a manual tick
        return out

    def _on_apply(self):
        from gui.worker import ConsolidationApplyWorker
        from gui.progress_util import ElapsedTimer
        if self._model is None or self._worker is not None:
            return
        chosen = self._selected_groups()
        if not chosen:
            self._status_lbl.setText(tr("No rows ticked."))
            return
        if self.on_before_edit is not None:
            self.on_before_edit(tr("consolidate {0}", nf.count(len(chosen), 'run', 'runs')))
        self._apply_btn.setEnabled(False)
        self._scan_btn.setEnabled(False)
        self._progress_bar.setRange(0, len(chosen))
        self._progress_bar.setValue(0)
        self._progress_bar.setVisible(True)
        self._status_lbl.setText(tr("Applying…"))
        self._timer = ElapsedTimer()
        self._worker = ConsolidationApplyWorker(self._model, chosen, self)
        self._worker.progress.connect(self._on_apply_progress)
        self._worker.finished.connect(
            lambda applied, msgs: self._on_apply_finished(applied, msgs, len(chosen)))
        self._worker.failed.connect(self._on_apply_failed)
        self._worker.start()

    def _on_apply_progress(self, done: int, total: int):
        from gui.progress_util import format_eta
        self._progress_bar.setValue(done)
        elapsed = self._timer.elapsed() if self._timer else 0.0
        self._status_lbl.setText(tr("Applying… {0}", format_eta(elapsed, done, total)))

    def _on_apply_finished(self, n: int, msgs: list, n_chosen: int):
        self._worker = None
        self._progress_bar.setVisible(False)
        self._scan_btn.setEnabled(True)
        for m in msgs:
            self.log_message.emit(tr("Consolidate: {0}", m), "ok")
        if n == 0 and self.on_edit_failed is not None:
            # Nothing was actually applied — don't leave a do-nothing entry
            # in the undo stack.
            self.on_edit_failed()
        self._status_lbl.setText(
            tr("Applied {0} of {1}. Find runs looks for more.",
               n, nf.count(n_chosen, 'run', 'runs')))
        self.log_message.emit(
            tr("Consolidate: applied {0}; "
               "{1} elements now.", nf.count(n, 'run', 'runs'), len(self._model.elements)), "ok")
        self._groups = []
        self._table.setRowCount(0)
        self.model_changed.emit()

    def _on_apply_failed(self, error: str):
        self._worker = None
        self._progress_bar.setVisible(False)
        self._scan_btn.setEnabled(True)
        if self.on_edit_failed is not None:
            self.on_edit_failed()
        self._status_lbl.setText(tr("Apply failed: {0}", error))
        self.log_message.emit(tr("Consolidate apply failed: {0}", error), "error")

    # ------------------------------------------------------------------
    # Batch extend spirals (Part D)
    # ------------------------------------------------------------------

    def _on_batch_extend_run(self):
        from gui.worker import BatchSpiralExtendWorker
        from gui.progress_util import ElapsedTimer
        if self._model is None or self._worker is not None:
            return
        target = self._target_len_spin.value()
        mode = self._batch_mode_combo.currentData()
        min_radius = (self._min_radius_spin.value()
                     if self._min_radius_chk.isChecked() else None)
        if self.on_before_edit is not None:
            self.on_before_edit(tr("extend transition curves to {0} m", nf.number(target, 0)))
        self._batch_run_btn.setEnabled(False)
        self._batch_progress_bar.setRange(0, 0)   # indeterminate until the first tick
        self._batch_progress_bar.setValue(0)
        self._batch_progress_bar.setVisible(True)
        self._batch_status_lbl.setText(tr("Extending…"))
        self._batch_report.setVisible(False)
        self._timer = ElapsedTimer()
        self._worker = BatchSpiralExtendWorker(
            self._model, target, mode, min_radius, self)
        self._worker.progress.connect(self._on_batch_extend_progress)
        self._worker.finished.connect(self._on_batch_extend_finished)
        self._worker.failed.connect(self._on_batch_extend_failed)
        self._worker.start()

    def _on_batch_extend_progress(self, done: int, total: int):
        from gui.progress_util import format_eta
        if self._batch_progress_bar.maximum() == 0 and total > 0:
            self._batch_progress_bar.setRange(0, total)
        self._batch_progress_bar.setValue(done)
        elapsed = self._timer.elapsed() if self._timer else 0.0
        self._batch_status_lbl.setText(tr("Extending… {0}", format_eta(elapsed, done, total)))

    def _on_batch_extend_finished(self, result):
        self._worker = None
        self._batch_progress_bar.setVisible(False)
        self._batch_run_btn.setEnabled(True)
        if result.lengthened == 0 and result.clamped == 0 and self.on_edit_failed is not None:
            # Nothing was actually applied — don't leave a do-nothing entry
            # in the undo stack.
            self.on_edit_failed()
        summary = (tr("{0} lengthened, {1} clamped, "
                     "{2} skipped.", result.lengthened, result.clamped, result.skipped))
        self._batch_status_lbl.setText(summary)
        self.log_message.emit(tr("Extend transition curves: {0}", summary), "ok")
        for k, status, note in result.notes:
            if status != "lengthened" and note:
                self.log_message.emit(tr("  Vertex {0}: {1}", k, note), "info")
        if result.lengthened or result.clamped:
            self.model_changed.emit()

        # Reasons repeat across many PIs on a real alignment — group
        # identical ones instead of listing every PI in the report.
        reason_groups: dict[str, list[int]] = {}
        for k, status, note in result.notes:
            if status == "lengthened":
                continue
            word = tr("limited") if status == "clamped" else tr("skipped")
            key = f"{word}: {note}" if note else word
            reason_groups.setdefault(key, []).append(k)
        lines = []
        for reason, pis in sorted(reason_groups.items()):
            pis_txt = ", ".join(str(p) for p in pis[:10])
            if len(pis) > 10:
                pis_txt += tr(", +{0} more", len(pis) - 10)
            lines.append(tr("Vertex {0}: {1}", pis_txt, reason))
        self._batch_report.setPlainText("\n".join(lines))
        self._batch_report.setVisible(bool(lines))

    def _on_batch_extend_failed(self, error: str):
        self._worker = None
        self._batch_progress_bar.setVisible(False)
        self._batch_run_btn.setEnabled(True)
        if self.on_edit_failed is not None:
            self.on_edit_failed()
        self._batch_status_lbl.setText(tr("Extending failed: {0}", error))
        self.log_message.emit(tr("Extend transition curves failed: {0}", error), "error")
