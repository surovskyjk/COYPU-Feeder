"""
Step 1 — Find Railway.

Three tabs:
  • Search           — ref / name / number-in-name / direct relation ID
  • Lines in View    — search for all railway lines visible in the current map view
                       (available only when the view is ≤ ~20 km wide/tall)
  • Czech lines   — browse / filter all members of OSM relation 2332889
                       ("Railways in the Czech Republic") from a bundled offline
                       snapshot; 🔄 Update refreshes it from OSM and stores
                       the copy in the user data folder
"""


from __future__ import annotations

from shiboken6 import isValid
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QRadioButton, QButtonGroup, QListWidget, QListWidgetItem, QTabWidget,
    QFrame,
)
from PySide6.QtCore import Signal, Qt

from gui.worker import SearchWorker, FetchWorker

from gui import style_kit as sk
from gui.states import EmptyNote, settle, tell
from gui.style_kit import ThemedPanel
from i18n import tr

# OSM relation ID for the Czech lines collection
CZ_RAILWAYS_RELATION = 2332889


# Worker `failed` messages are already user-facing (osm.query.friendly_error):
# a one-line summary, then per-server detail lines where there are any.


def _needs_a_line(button: QPushButton, lines: QListWidget):
    """The button waits until a line is selected and says so."""
    def refresh():
        # The model resets itself once more while the list is being deleted
        if not isValid(lines) or not isValid(button):
            return
        chosen = lines.currentItem() is not None
        button.setEnabled(chosen)
        button.setToolTip("" if chosen else tr("Select a line in the list first"))
    lines.currentItemChanged.connect(lambda *_: refresh())
    lines.model().modelReset.connect(refresh)
    refresh()


class Step1Find(ThemedPanel, QWidget):
    railway_fetched          = Signal(object, dict)   # (overpass_data, info)
    search_in_view_requested = Signal()               # → App requests map bounds

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workers: list = []
        # Cache for the Czech lines member list (fetched once)
        self._cz_all_results: list[dict] = []
        self._cz_loaded = False
        self._build()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 4, 6, 6)
        layout.setSpacing(4)

        self._tabs = QTabWidget()
        self._tabs.addTab(self._build_search_tab(),  tr("Search"))
        self._tabs.addTab(self._build_view_tab(),    tr("In view"))
        self._tabs.addTab(self._build_cz_tab(),      tr("Czech lines"))
        layout.addWidget(self._tabs)

        # The Czech list comes from the bundled/user snapshot — instant, and
        # works without a network connection.
        self.load_cz_offline()

        # Shared fetch-status bar (visible only while a FetchWorker is running)
        self._fetch_status_lbl = QLabel("")
        self.themed(self._fetch_status_lbl, lambda t: sk.muted_label(t) + " padding:2px 4px;")
        self._fetch_status_lbl.setWordWrap(True)
        self._fetch_status_lbl.setVisible(False)
        layout.addWidget(self._fetch_status_lbl)

    # ── Search tab ────────────────────────────────────────────────────

    def _build_search_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 10, 6, 6)
        v.setSpacing(8)

        v.addWidget(QLabel(tr("Search by")))

        self._mode_group = QButtonGroup(self)
        self._radio_ref  = QRadioButton(tr("Timetable line number"))
        self._radio_name = QRadioButton(tr("Name"))
        self._radio_num  = QRadioButton(tr("Number in relation name"))
        self._radio_ref.setChecked(True)
        for i, r in enumerate([self._radio_ref, self._radio_name, self._radio_num]):
            self._mode_group.addButton(r, i)
            v.addWidget(r)

        self._num_hint = QLabel(
            tr("Searches the number inside the name field.\n"
               "e.g. '212' finds '212 – Čerčany – Světlá nad Sázavou'")
        )
        self.themed(self._num_hint, sk.muted_label)
        self._num_hint.setVisible(False)
        v.addWidget(self._num_hint)
        self._radio_num.toggled.connect(self._num_hint.setVisible)

        # Query row
        row = QHBoxLayout()
        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText(tr("Enter search term…"))
        self._search_edit.returnPressed.connect(self._do_search)
        self._search_btn = QPushButton(tr("Search"))
        self._search_btn.clicked.connect(self._do_search)
        row.addWidget(self._search_edit)
        row.addWidget(self._search_btn)
        v.addLayout(row)

        # Results
        self._results_list = QListWidget()
        self._results_list.setAlternatingRowColors(True)
        self._results_empty = EmptyNote(
            self._results_list, tr("Nothing searched yet. Enter the number or the "
               "name of a line."))
        self._results_list.itemDoubleClicked.connect(self._on_result_double_clicked)
        v.addWidget(self._results_list, stretch=1)

        fetch_row = QHBoxLayout()
        self._fetch_btn = QPushButton(tr("Fetch selected"))
        self._fetch_btn.setProperty("primary", True)
        _needs_a_line(self._fetch_btn, self._results_list)
        self._fetch_btn.clicked.connect(self._fetch_selected)
        fetch_row.addStretch()
        fetch_row.addWidget(self._fetch_btn)
        v.addLayout(fetch_row)

        # Divider
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sk.set_role(sep, "separator")
        v.addWidget(sep)

        # Direct relation ID
        v.addWidget(QLabel(tr("Or by the ID of the OSM relation")))

        rel_row = QHBoxLayout()
        self._rel_edit = QLineEdit()
        self._rel_edit.setPlaceholderText(tr("e.g. {0}", 3128446))
        self._rel_edit.returnPressed.connect(self._fetch_by_relation)
        self._rel_edit.textEdited.connect(
            lambda: sk.set_state(self._rel_edit, ""))
        self._rel_fetch_btn = QPushButton(tr("Fetch"))
        self._rel_fetch_btn.clicked.connect(self._fetch_by_relation)
        rel_row.addWidget(self._rel_edit)
        rel_row.addWidget(self._rel_fetch_btn)
        v.addLayout(rel_row)

        return w

    # ── Lines in View tab ─────────────────────────────────────────────

    def _build_view_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 10, 6, 6)
        v.setSpacing(8)

        hint = QLabel(
            tr("Finds the railway lines in the part of the map that is shown. "
               "Zoom to about 20 × 20 km or less, larger areas take the map "
               "server too long.")
        )
        self.themed(hint, sk.muted_label)
        hint.setWordWrap(True)
        v.addWidget(hint)

        self._view_search_btn = QPushButton(tr("Search lines in the view"))
        sk.set_icon(self._view_search_btn, "search")
        self._view_search_btn.clicked.connect(self.search_in_view_requested.emit)
        v.addWidget(self._view_search_btn)

        self._view_status = QLabel("")
        self.themed(self._view_status, sk.muted_label)
        self._view_status.setWordWrap(True)
        v.addWidget(self._view_status)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sk.set_role(sep, "separator")
        v.addWidget(sep)

        v.addWidget(QLabel(tr("Results")))

        self._view_results_list = QListWidget()
        self._view_results_list.setAlternatingRowColors(True)
        self._view_empty = EmptyNote(
            self._view_results_list, tr("Nothing searched yet. Zoom the map to the "
               "line and search in the view."))
        self._view_results_list.itemDoubleClicked.connect(self._on_view_result_double_clicked)
        v.addWidget(self._view_results_list, stretch=1)

        view_fetch_row = QHBoxLayout()
        self._view_fetch_btn = QPushButton(tr("Fetch selected"))
        self._view_fetch_btn.setProperty("primary", True)
        _needs_a_line(self._view_fetch_btn, self._view_results_list)
        self._view_fetch_btn.clicked.connect(self._fetch_view_selected)
        view_fetch_row.addStretch()
        view_fetch_row.addWidget(self._view_fetch_btn)
        v.addLayout(view_fetch_row)

        return w

    # ── Czech lines tab ────────────────────────────────────────────

    def _build_cz_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(6, 10, 6, 6)
        v.setSpacing(6)

        hint = QLabel(
            tr("The railway lines of the Czech Republic. The list comes with the "
               "app and works offline.")
        )
        self.themed(hint, sk.muted_label)
        hint.setWordWrap(True)
        v.addWidget(hint)

        # Refresh the bundled/user snapshot from Overpass
        self._cz_load_btn = QPushButton(tr("Update list"))
        sk.set_icon(self._cz_load_btn, "resetLayout")
        self._cz_load_btn.setToolTip(
            tr("Re-fetch the line list from OpenStreetMap and store it in your\n"
               "user data folder. The stored copy is used from then on.")
        )
        self._cz_load_btn.clicked.connect(self._update_cz_railways)
        v.addWidget(self._cz_load_btn)

        self._cz_status = QLabel("")
        self.themed(self._cz_status, sk.muted_label)
        self._cz_status.setWordWrap(True)
        v.addWidget(self._cz_status)

        # Filter box (always visible, useful after load)
        filter_row = QHBoxLayout()
        filter_lbl = QLabel(tr("Filter:"))
        self._cz_filter = QLineEdit()
        self._cz_filter.setPlaceholderText(tr("Type to filter by name, ref, from/to…"))
        self._cz_filter.textChanged.connect(self._apply_cz_filter)
        filter_row.addWidget(filter_lbl)
        filter_row.addWidget(self._cz_filter)
        v.addLayout(filter_row)

        self._cz_count_lbl = QLabel("")
        self.themed(self._cz_count_lbl, sk.muted_label)
        v.addWidget(self._cz_count_lbl)

        self._cz_list = QListWidget()
        self._cz_list.setAlternatingRowColors(True)
        self._cz_empty = EmptyNote(self._cz_list, "")
        self._cz_list.itemDoubleClicked.connect(self._on_cz_result_double_clicked)
        v.addWidget(self._cz_list, stretch=1)

        cz_fetch_row = QHBoxLayout()
        self._cz_fetch_btn = QPushButton(tr("Fetch selected"))
        self._cz_fetch_btn.setProperty("primary", True)
        _needs_a_line(self._cz_fetch_btn, self._cz_list)
        self._cz_fetch_btn.clicked.connect(self._fetch_cz_selected)
        cz_fetch_row.addStretch()
        cz_fetch_row.addWidget(self._cz_fetch_btn)
        v.addLayout(cz_fetch_row)

        return w

    # ------------------------------------------------------------------
    # Search actions
    # ------------------------------------------------------------------

    def _do_search(self):
        term = self._search_edit.text().strip()
        if not term:
            return
        self._search_btn.setEnabled(False)
        self._search_btn.setText(tr("Searching…"))
        self._results_empty.say(tr("Searching…"))
        settle(self, "search")
        self._results_list.clear()

        mode = ["ref", "name", "number_in_name"][self._mode_group.checkedId()]
        worker = SearchWorker(mode, term, self)
        worker.results_ready.connect(self._on_search_results)
        worker.failed.connect(lambda e: self._on_search_failed(e))
        worker.status_update.connect(self._fetch_status_lbl.setText)
        worker.finished.connect(lambda: self._search_btn.setText(tr("Search")))
        worker.finished.connect(lambda: self._search_btn.setEnabled(True))
        worker.finished.connect(lambda: self._fetch_status_lbl.setVisible(False))
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        self._workers.append(worker)
        self._fetch_status_lbl.setText(tr("Connecting to Overpass API…"))
        self._fetch_status_lbl.setVisible(True)
        worker.start()

    def _on_search_results(self, results: list):
        self._results_empty.say(
            tr("No line found. Check the spelling, or search by the name "
               "instead of the number."))
        self._populate_list(self._results_list, results)

    def _on_search_failed(self, error: str):
        self._fetch_status_lbl.setVisible(False)
        self._results_empty.say(tr("The search did not finish."))
        tell(self, "error", tr("The search failed. {0}", error), key="search",
             action=(tr("Try again"), self._do_search))

    def _on_result_double_clicked(self, item: QListWidgetItem):
        r = item.data(Qt.ItemDataRole.UserRole)
        if r:
            self._do_fetch(r["id"])

    def _fetch_selected(self):
        item = self._results_list.currentItem()
        if item:
            r = item.data(Qt.ItemDataRole.UserRole)
            if r:
                self._do_fetch(r["id"])

    def _fetch_by_relation(self):
        text = self._rel_edit.text().strip()
        if not text.isdigit():
            sk.set_state(self._rel_edit, "error")
            self._rel_edit.setFocus()
            tell(self, "warning",
                 tr("The ID of an OSM relation is a whole number, for example "
                    "3128446. It is the number at the end of the address of the "
                    "relation on openstreetmap.org."))
            return
        self._do_fetch(int(text))

    # ── Lines in View actions ─────────────────────────────────────────

    def _on_view_result_double_clicked(self, item: QListWidgetItem):
        r = item.data(Qt.ItemDataRole.UserRole)
        if r:
            self._do_fetch(r["id"])

    def _fetch_view_selected(self):
        item = self._view_results_list.currentItem()
        if item:
            r = item.data(Qt.ItemDataRole.UserRole)
            if r:
                self._do_fetch(r["id"])

    # ── Czech lines actions ────────────────────────────────────────

    def load_cz_offline(self):
        """Populate the tab instantly from the bundled/user snapshot."""
        from data.cz_lines import load_cz_lines
        lines, meta = load_cz_lines()
        self._cz_all_results = lines
        self._cz_loaded = bool(lines)
        if lines:
            self._cz_status.setText(
                tr("Snapshot {0} · {1} · "
                   "{2} lines. Type to filter.",
                   meta['generated'], meta['source'], meta['count'])
            )
        else:
            self._cz_status.setText(
                tr("No offline snapshot available — press Update list.")
            )
        self._apply_cz_filter(self._cz_filter.text())

    def _update_cz_railways(self):
        """Refresh the list from OSM and persist it to the user data folder."""
        self._cz_load_btn.setEnabled(False)
        self._cz_load_btn.setText(tr("Updating…"))
        self._cz_status.setText(tr("Fetching the line list from OpenStreetMap…"))

        worker = SearchWorker("relation_members", str(CZ_RAILWAYS_RELATION), self)
        worker.results_ready.connect(self._on_cz_loaded)
        worker.failed.connect(self._on_cz_load_failed)
        worker.status_update.connect(self._cz_status.setText)
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        self._workers.append(worker)
        worker.start()

    def _on_cz_loaded(self, results: list):
        from data.cz_lines import save_cz_lines
        self._cz_all_results = results
        self._cz_loaded = True
        self._cz_load_btn.setEnabled(True)
        self._cz_load_btn.setText(tr("Update list"))
        try:
            save_cz_lines(results)
            from datetime import date
            self._cz_status.setText(
                tr("Snapshot {0} · updated · "
                   "{1} lines. Type to filter.", date.today().isoformat(), len(results))
            )
        except Exception as exc:
            self._cz_status.setText(
                tr("Loaded {0} lines, but saving the snapshot "
                   "failed: {1}", len(results), exc)
            )
        self._apply_cz_filter(self._cz_filter.text())

    def _on_cz_load_failed(self, error: str):
        """Keep the existing snapshot; just report why the update failed."""
        self._cz_load_btn.setEnabled(True)
        self._cz_load_btn.setText(tr("Update list"))
        n = len(self._cz_all_results)
        self._cz_status.setText(
            tr("Update failed: {0} — "
               "keeping the current snapshot ({1} lines).",
               (error.splitlines() or [''])[0], n)
        )

    def _apply_cz_filter(self, text: str):
        """Filter the already-loaded list client-side (no network call)."""
        term = text.strip().lower()
        if term:
            filtered = [
                r for r in self._cz_all_results
                if term in (r.get("name") or "").lower()
                or term in (r.get("ref") or "").lower()
                or term in (r.get("from") or "").lower()
                or term in (r.get("to") or "").lower()
            ]
        else:
            filtered = self._cz_all_results

        self._cz_list.clear()
        self._cz_empty.say(
            tr("No line matches “{0}”. Clear the filter to see all.", text.strip())
            if self._cz_all_results else tr("The list is empty. Update list fetches it."))
        for r in filtered:
            ref  = r.get("ref", "")
            name = r.get("name") or tr("Relation {0}", r['id'])
            fr   = r.get("from", "")
            to   = r.get("to", "")
            if ref:
                label = f"[{ref}]  {name}"
            else:
                label = name
            if fr and to:
                label += f"  ({fr} – {to})"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, r)
            self._cz_list.addItem(item)

        total = len(self._cz_all_results)
        shown = len(filtered)
        if total:
            self._cz_count_lbl.setText(
                tr("Showing {0} of {1} lines", shown, total)
                if term else tr("{0} lines total", total)
            )

    def _on_cz_result_double_clicked(self, item: QListWidgetItem):
        r = item.data(Qt.ItemDataRole.UserRole)
        if r:
            self._do_fetch(r["id"])

    def _fetch_cz_selected(self):
        item = self._cz_list.currentItem()
        if item:
            r = item.data(Qt.ItemDataRole.UserRole)
            if r:
                self._do_fetch(r["id"])

    # ── Shared fetch ──────────────────────────────────────────────────

    def _do_fetch(self, relation_id: int):
        self.setEnabled(False)
        settle(self)
        settle(self, "fetch")
        self._fetch_status_lbl.setText(tr("Fetching relation {0}…", relation_id))
        self._fetch_status_lbl.setVisible(True)
        worker = FetchWorker(relation_id, self)
        worker.data_ready.connect(self._on_data_ready)
        worker.failed.connect(lambda e: self._on_fetch_failed(relation_id, e))
        worker.status_update.connect(self._fetch_status_lbl.setText)
        worker.finished.connect(lambda: self.setEnabled(True))
        worker.finished.connect(lambda: self._fetch_status_lbl.setVisible(False))
        worker.finished.connect(lambda: self._cleanup_worker(worker))
        self._workers.append(worker)
        worker.start()

    def _on_fetch_failed(self, relation_id: int, error: str):
        self._fetch_status_lbl.setVisible(False)
        tell(self, "error",
             tr("Relation {0} could not be loaded. {1}", relation_id, error), key="fetch",
             action=(tr("Try again"), lambda: self._do_fetch(relation_id)))

    def _on_data_ready(self, data, info: dict):
        settle(self, "fetch")
        self.railway_fetched.emit(data, info)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _populate_list(self, lst: QListWidget, results: list):
        lst.clear()
        for r in results:
            label = r.get("name") or tr("Relation {0}", r['id'])
            sub   = ""
            if r.get("from") and r.get("to"):
                sub = f"  {r['from']} – {r['to']}"
            elif r.get("network"):
                sub = f"  {r['network']}"
            item = QListWidgetItem(label + sub)
            item.setData(Qt.ItemDataRole.UserRole, r)
            lst.addItem(item)

    def _cleanup_worker(self, worker):
        if worker in self._workers:
            self._workers.remove(worker)

    # ------------------------------------------------------------------
    # Public API (called from App)
    # ------------------------------------------------------------------

    def show_view_results(self, results: list, status: str = ""):
        """Populate the 'In View' tab and switch to it."""
        self._view_empty.say(
            tr("No line to show. Move or zoom the map and search again."))
        self._populate_list(self._view_results_list, results)
        if status:
            self._view_status.setText(status)
        self._tabs.setCurrentIndex(1)

    def set_view_search_busy(self, busy: bool):
        self._view_search_btn.setEnabled(not busy)
        self._view_search_btn.setText(
            tr("Searching…") if busy
            else tr("Search lines in the view")
        )

    def populate_results(self, results: list):
        """Compatibility: populate Search tab results list."""
        self._populate_list(self._results_list, results)
