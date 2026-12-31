"""
Step 4 — Candidate alignments.

Runs the three alignment levels in a background thread and shows a metrics
card per level:

  Level 1 — the raw OSM polyline (reference; no C1 continuity)
  Level 2 — Lines + circular Arcs from the tangent polygon (C1)
  Level 3 — Lines + clothoid Spirals + Arcs (C1, spiral radii matched)

Each card has:
  • A thin coloured bar identifying the algorithm
  • A per-card indeterminate progress bar while the algorithm runs
  • A live status label showing what the algorithm is doing
  • Quality metrics once the algorithm finishes
  • A "Select" button to proceed to Step 5

Progressive MC also emits intermediate (preview) results every ~7 s so the map
shows a preliminary alignment before the final result is ready.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QGroupBox, QFrame,
)
from PySide6.QtCore import Signal

from gui import icons
from gui import number_format as nf
from gui import style_kit as sk
from gui.steps._widgets import step_footer, step_form
from gui.states import settle, tell
from gui.style_kit import ThemedPanel
from gui.palette import level_color
from i18n import tr


# ---------------------------------------------------------------------------
# CandidateCard
# ---------------------------------------------------------------------------

class CandidateCard(ThemedPanel, QGroupBox):
    """A single algorithm result card with progress indicator, metrics and Select button."""
    select_clicked = Signal(str)        # algorithm_id
    hover_changed  = Signal(str, bool)  # algorithm_id, hovering

    def enterEvent(self, event):
        self.hover_changed.emit(self._algo_id, True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hover_changed.emit(self._algo_id, False)
        super().leaveEvent(event)

    def __init__(self, algo_id: str, label: str,
                 description: str = "", parent=None):
        super().__init__(label, parent)
        self._algo_id     = algo_id
        self._description = description
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 10, 8, 8)
        layout.setSpacing(4)

        # ── Coloured accent bar ───────────────────────────────────────
        bar = QFrame()
        bar.setFixedHeight(4)
        self.themed(bar, lambda t: (
            f"background:{level_color(self._algo_id, t)}; border-radius:2px;"))
        layout.addWidget(bar)

        # ── Description ───────────────────────────────────────────────
        if self._description:
            desc = QLabel(self._description)
            desc.setWordWrap(True)
            self.themed(desc, sk.muted_label)
            layout.addWidget(desc)

        # ── Per-card progress bar (indeterminate) ─────────────────────
        self._progress_bar = QProgressBar()
        self._progress_bar.setRange(0, 0)   # indeterminate mode
        self._progress_bar.setFixedHeight(6)
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setVisible(False)
        layout.addWidget(self._progress_bar)

        # ── Live status label ─────────────────────────────────────────
        self._status_lbl = QLabel("")
        self.themed(self._status_lbl, lambda t: sk.muted_label(t) + " font-style: italic;")
        self._status_lbl.setWordWrap(True)
        self._status_lbl.setVisible(False)
        layout.addWidget(self._status_lbl)

        # ── Quality metrics ───────────────────────────────────────────
        gform = QVBoxLayout()
        gform.setSpacing(2)

        dev_row = QHBoxLayout()
        dev_row.addWidget(QLabel(tr("Largest deviation:")))
        self._dev_lbl = QLabel(nf.NO_VALUE_TEXT)
        sk.set_role(self._dev_lbl, "value")
        # Over the limit is said by a sign and not only by the colour
        self._dev_sign = QLabel()
        self._dev_sign.setPixmap(icons.makeSign("warning").pixmap(16, 16))
        self._dev_sign.setToolTip(tr("Some elements are farther from the OSM track "
                                     "than the limit from the step Settings."))
        self._dev_sign.hide()
        dev_row.addWidget(self._dev_sign)
        dev_row.addWidget(self._dev_lbl)
        dev_row.addStretch()
        gform.addLayout(dev_row)

        rmse_row = QHBoxLayout()
        rmse_row.addWidget(QLabel(tr("RMS deviation:")))
        self._rmse_lbl = QLabel(nf.NO_VALUE_TEXT)
        sk.set_role(self._rmse_lbl, "value")
        rmse_row.addWidget(self._rmse_lbl)
        rmse_row.addStretch()
        gform.addLayout(rmse_row)

        n_row = QHBoxLayout()
        n_row.addWidget(QLabel(tr("Elements:")))
        self._n_lbl = QLabel(nf.NO_VALUE_TEXT)
        sk.set_role(self._n_lbl, "value")
        n_row.addWidget(self._n_lbl)
        n_row.addStretch()
        gform.addLayout(n_row)

        jump_row = QHBoxLayout()
        jump_lbl = QLabel(tr("Largest kink:"))
        jump_lbl.setToolTip(
            tr("Largest change of direction at a joint between two elements\n"
               "(0° means no kink).")
        )
        jump_row.addWidget(jump_lbl)
        self._jump_lbl = QLabel(nf.NO_VALUE_TEXT)
        sk.set_role(self._jump_lbl, "value")
        self._jump_sign = QLabel()
        self._jump_sign.setPixmap(icons.makeSign("warning").pixmap(16, 16))
        self._jump_sign.setAccessibleName(tr("Warning"))
        self._jump_sign.setToolTip(tr("The direction changes abruptly at a joint."))
        self._jump_sign.hide()
        jump_row.addWidget(self._jump_sign)
        jump_row.addWidget(self._jump_lbl)
        jump_row.addStretch()
        gform.addLayout(jump_row)

        layout.addLayout(gform)

        # ── Select button ─────────────────────────────────────────────
        self._btn = QPushButton(tr("Select"))
        self._btn.setEnabled(False)
        self._btn.clicked.connect(lambda: self.select_clicked.emit(self._algo_id))
        layout.addWidget(self._btn)

    # ------------------------------------------------------------------
    # State transitions
    # ------------------------------------------------------------------

    def set_pending(self):
        """Reset card to 'waiting to start' state."""
        self._dev_sign.hide()
        self._jump_sign.hide()
        self._dev_lbl.setText(nf.NO_VALUE_TEXT)
        sk.set_role(self._dev_lbl, "value")
        self._rmse_lbl.setText(nf.NO_VALUE_TEXT)
        self._n_lbl.setText(nf.NO_VALUE_TEXT)
        self._jump_lbl.setText(nf.NO_VALUE_TEXT)
        sk.set_role(self._jump_lbl, "value")
        self._btn.setEnabled(False)
        self._progress_bar.setVisible(False)
        self._status_lbl.setVisible(False)
        self._status_lbl.setText("")

    def set_running(self, message: str = tr("Starting…")):
        """Mark card as actively computing."""
        self._dev_lbl.setText(tr("computing…"))
        sk.set_role(self._dev_lbl, "muted")
        self._progress_bar.setVisible(True)
        self._status_lbl.setText(message)
        self._status_lbl.setVisible(True)

    def set_progress(self, message: str):
        """Update the live status label while running."""
        self._status_lbl.setText(message)
        if not self._progress_bar.isVisible():
            self._progress_bar.setVisible(True)
        if not self._status_lbl.isVisible():
            self._status_lbl.setVisible(True)

    def set_preview(self, candidate):
        """Show preliminary metrics while the algorithm is still computing."""
        if candidate.n_elements > 0:
            self._n_lbl.setText(tr("{0}  (preliminary)", candidate.n_elements))
            sk.set_role(self._n_lbl, "muted")
        # max_deviation is 0 in preview CandidateAlignment objects (not computed yet)
        # so only show it if it's non-zero
        if candidate.max_deviation > 0:
            self._dev_lbl.setText(tr("{0} m, preliminary", nf.number(candidate.max_deviation, 2)))
            sk.set_role(self._dev_lbl, "muted")

    def set_result(self, candidate):
        """Update card with completed CandidateAlignment metrics."""
        limit = tr(", limit {0} m", nf.number(self.limit, 2)) if self.limit else ""
        self._dev_lbl.setText(f"{nf.number(candidate.max_deviation, 2)} m{limit}")
        over = bool(self.limit) and candidate.max_deviation > self.limit
        sk.set_role(self._dev_lbl, "warn" if over else "value")
        self._dev_sign.setVisible(over)
        self._rmse_lbl.setText(f"{nf.number(candidate.rmse, 2)} m")
        sk.set_role(self._rmse_lbl, "value")
        auto_merged = int(getattr(candidate, "auto_merged", 0) or 0)
        n_text = str(candidate.n_elements)
        if auto_merged > 0:
            n_text += tr("  ({0} merged)", nf.count(auto_merged, 'run', 'runs'))
        self._n_lbl.setText(n_text)
        sk.set_role(self._n_lbl, "value")
        # Heading-jump (C1 sanity)
        jump = float(getattr(candidate, "max_heading_jump_deg", 0.0) or 0.0)
        self._jump_lbl.setText(f"{nf.number(jump, 3)}°")
        kinked = jump >= 0.1
        sk.set_role(self._jump_lbl, "warn" if kinked else "value")
        self._jump_sign.setVisible(kinked)
        self._btn.setEnabled(len(candidate.elements) > 0)
        self._progress_bar.setVisible(False)
        self._status_lbl.setVisible(False)

    def set_error(self):
        """Mark card as failed."""
        self._dev_lbl.setText(tr("error"))
        sk.set_role(self._dev_lbl, "error")
        self._rmse_lbl.setText(nf.NO_VALUE_TEXT)
        self._n_lbl.setText(nf.NO_VALUE_TEXT)
        self._jump_lbl.setText(nf.NO_VALUE_TEXT)
        sk.set_role(self._jump_lbl, "value")
        self._btn.setEnabled(False)
        self._progress_bar.setVisible(False)
        self._status_lbl.setVisible(False)


# ---------------------------------------------------------------------------
# Step4Candidates
# ---------------------------------------------------------------------------

class Step4Candidates(ThemedPanel, QWidget):
    candidate_selected   = Signal(object)     # CandidateAlignment
    candidate_map_update = Signal(list)       # list[CandidateAlignment] for map overlay
    candidate_hovered    = Signal(str)        # algo_id being hovered ("" = none)
    result_ready         = Signal(str)        # what the finished run gave
    back_requested       = Signal()           # user clicked Back

    # (algo_id, card title, description)
    ALGO_DEFS = [
        ("level1", tr("Level 1 — OSM track"),
         tr("The raw OSM geometry, one straight per pair of points. "
            "Exact but not a design alignment (it has kinks).")),
        ("level2", tr("Level 2 — Straights and circular curves"),
         tr("Tangent polygon from the OSM line; a circular curve tangent "
            "to both tangents at every vertex. No kinks.")),
        ("level3", tr("Level 3 — With transition curves"),
         tr("As Level 2, plus transition curves (clothoids) at every curve. "
            "No kinks and no jumps in the radius.")),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._candidates: dict = {}   # algo_id → final CandidateAlignment
        self._previews:   dict = {}   # algo_id → preliminary CandidateAlignment
        self._worker = None
        self._cards: list[CandidateCard] = []
        self._n_done = 0
        self._build()

    def _build(self):
        layout = step_form(self, tr("Candidates"))

        # Overall progress bar (determinate: 0 → number of algorithms)
        self._progress = QProgressBar()
        self._progress.setRange(0, len(self.ALGO_DEFS))
        self._progress.setValue(0)
        self._progress.setFixedHeight(10)
        self._progress.setTextVisible(False)
        self._progress.setVisible(False)
        layout.addWidget(self._progress)

        self._status_lbl = QLabel(tr("The candidates are calculated from the step Settings."))
        self.themed(self._status_lbl, sk.muted_label)
        self._status_lbl.setWordWrap(True)
        layout.addWidget(self._status_lbl)

        # Algorithm cards
        for algo_id, label, desc in self.ALGO_DEFS:
            card = CandidateCard(algo_id, label, desc, self)
            card.select_clicked.connect(self._on_select)
            card.hover_changed.connect(
                lambda aid, on: self.candidate_hovered.emit(aid if on else ""))
            layout.addWidget(card)
            self._cards.append(card)

        layout.addStretch()

        self._back_btn = QPushButton(tr("Back"))
        self._back_btn.clicked.connect(self.back_requested.emit)
        step_footer(self, self._back_btn)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def prepare(self, tracks, settings: dict, xy_list: list,
                chainages_list: list, work_epsg: int):
        """
        Called by App after Step 3 config confirmed and coordinates projected.

        Parameters
        ----------
        tracks        : list of Track objects (raw OSM)
        settings      : dict from Step3Configure
        xy_list       : list of np.ndarray, one per track, projected coords
        chainages_list: list of np.ndarray, one per track
        work_epsg     : EPSG of the projected coordinate system
        """
        from gui.worker import CandidateWorker

        self._tracks         = tracks
        self._settings       = settings
        self._xy_list        = xy_list
        self._chainages_list = chainages_list
        self._work_epsg      = work_epsg
        self._candidates.clear()
        self._previews.clear()
        self._n_done = 0
        settle(self, "candidates")
        for algo in self.ALGO_DEFS:
            settle(self, f"candidate-{algo[0]}")

        # Reset all cards
        for card in self._cards:
            card.limit = float(settings.get("max_deviation", 0.0) or 0.0)
            card.set_pending()

        if not xy_list:
            self._status_lbl.setText(tr("No projected coordinates available."))
            self._progress.setVisible(False)
            return

        n_algos = len(self.ALGO_DEFS)
        self._status_lbl.setText(tr("Computing {0} levels…", n_algos))
        self._progress.setRange(0, n_algos)
        self._progress.setValue(0)
        self._progress.setVisible(True)

        # Stop any existing worker
        if self._worker is not None:
            try:
                self._worker.candidate_ready.disconnect()
                self._worker.candidate_preview.disconnect()
                self._worker.progress_update.disconnect()
                self._worker.all_done.disconnect()
                self._worker.failed.disconnect()
            except Exception:
                pass
            self._worker = None

        settings_copy = dict(settings)
        settings_copy["_work_epsg"] = work_epsg

        self._worker = CandidateWorker(xy_list, chainages_list, settings_copy, self)
        self._worker.candidate_ready.connect(self._on_candidate_ready)
        self._worker.candidate_preview.connect(self._on_candidate_preview)
        self._worker.progress_update.connect(self._on_progress_update)
        self._worker.candidate_error.connect(self._on_candidate_error)
        self._worker.all_done.connect(self._on_all_done)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

        # Mark first card as running immediately (algorithms run sequentially)
        if self._cards:
            self._cards[0].set_running()

    # ------------------------------------------------------------------
    # Worker callbacks
    # ------------------------------------------------------------------

    def _on_progress_update(self, algo_id: str, message: str):
        """Route live status messages to the matching card."""
        for card in self._cards:
            if card._algo_id == algo_id:
                card.set_progress(message)

    def _on_candidate_preview(self, algo_id: str, preview):
        """Intermediate result from MC — update map but don't mark card as done."""
        self._previews[algo_id] = preview
        for card in self._cards:
            if card._algo_id == algo_id:
                card.set_preview(preview)
        self._emit_map_update()

    def _on_candidate_ready(self, algo_id: str, candidate):
        """Final result — update card metrics and map overlay."""
        self._candidates[algo_id] = candidate
        self._previews.pop(algo_id, None)   # final result supersedes any preview
        self._n_done += 1
        self._progress.setValue(self._n_done)

        for card in self._cards:
            if card._algo_id == algo_id:
                if candidate.elements:
                    card.set_result(candidate)
                else:
                    card.set_error()

        self._emit_map_update()

        # Mark the next card as running if algorithms run sequentially
        algo_ids = [d[0] for d in self.ALGO_DEFS]
        if algo_id in algo_ids:
            next_idx = algo_ids.index(algo_id) + 1
            if next_idx < len(self._cards) and next_idx >= self._n_done:
                self._cards[next_idx].set_running()

        remaining = len(self.ALGO_DEFS) - self._n_done
        if remaining > 0:
            self._status_lbl.setText(
                tr("{0}/{1} done — "
                   "{2} still computing…",
                   self._n_done, len(self.ALGO_DEFS), nf.count(remaining, 'level', 'levels'))
            )

    def _on_all_done(self):
        self._progress.setVisible(False)
        n = sum(1 for c in self._candidates.values() if c.elements)
        text = (tr("{0} of {1} levels are ready. "
                   "Select the one you want to work with.", n, len(self.ALGO_DEFS)))
        self._status_lbl.setText(text)
        self.result_ready.emit(text)

    def _on_candidate_error(self, algo_id: str, error: str):
        """One algorithm failed — mark its card, keep others running."""
        self._n_done += 1
        self._progress.setValue(self._n_done)
        for card in self._cards:
            if card._algo_id == algo_id:
                card.set_error()
        short = error.split("\n")[0][:120]
        name = next((d[1] for d in self.ALGO_DEFS if d[0] == algo_id), algo_id)
        tell(self, "error", tr("{0} could not be calculated. {1}", name, short),
             key=f"candidate-{algo_id}")

    def _on_failed(self, error: str):
        self._progress.setVisible(False)
        self._status_lbl.setText(tr("The candidates were not calculated."))
        tell(self, "error", tr("The calculation of the candidates failed. {0}", error),
             key="candidates", action=(tr("Change the values"), self.back_requested.emit))

    def _on_select(self, algo_id: str):
        c = self._candidates.get(algo_id)
        if c and c.elements:
            self.candidate_selected.emit(c)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _emit_map_update(self):
        """Combine final results with any in-flight previews and update the map."""
        # Final results take precedence over previews for the same algo_id
        combined: dict = {**self._previews, **self._candidates}
        self.candidate_map_update.emit(list(combined.values()))
