"""
Step 2 — Select Section.
Shows the fetched tracks; user picks which ones to export.

Highlight: clicking a row in the list auto-highlights it on the map.
The commands for tracks (select, split, join, remove, highlight) stand in the
ribbon on the tab Line.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QPushButton,
    QListWidget, QListWidgetItem, QAbstractItemView,
)
from PySide6.QtCore import Signal, Qt

from gui import number_format as nf
from gui.steps._widgets import note, step_footer, step_form
from gui.style_kit import ThemedPanel
from gui.states import EmptyNote, tell
from gui.window import ask


class Step2Section(ThemedPanel, QWidget):
    section_confirmed       = Signal(list)   # selected Track objects
    highlight_changed       = Signal(int)    # track index  (-1 = reset all)
    fit_to_tracks_requested = Signal()
    back_requested          = Signal()       # user wants to go back to Find Railway
    tracks_changed          = Signal(list)   # self._tracks mutated (split/merge/remove)
    log_message             = Signal(str, str)   # (text, level) → log panel
    split_pick_mode         = Signal(bool)   # "Split on map" toggled

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tracks: list = []
        self._build()

    def _build(self):
        layout = step_form(
            self, "Select tracks",
            "Click a track to show it on the map. Ctrl and Shift select more. "
            "The commands for tracks are in the ribbon, on the tab Line.",
            scrolls=False)

        self._list = QListWidget()
        self._list.setAlternatingRowColors(True)
        self._empty = EmptyNote(
            self._list, "No tracks. Go back and load a line.")
        self._list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        # Single-click on a row → highlight that track on map
        self._list.currentRowChanged.connect(self._on_row_changed)
        self._list.itemSelectionChanged.connect(self._refresh_count)
        layout.addWidget(self._list, stretch=1)
        self._count_lbl = note("")
        layout.addWidget(self._count_lbl)

        # The ribbon shows these commands. The buttons stay as their switches
        # (App forwards the actions to them) and are never seen themselves.
        self._commands = QWidget(self)
        self._commands.hide()
        self._select_all_btn = QPushButton("Select all")
        self._select_all_btn.clicked.connect(self._list.selectAll)

        self._clear_sel_btn = QPushButton("Clear selection")
        self._clear_sel_btn.clicked.connect(self._list.clearSelection)

        self._highlight_btn = QPushButton("Highlight")
        self._highlight_btn.setToolTip("Highlight the currently focused track on the map")
        self._highlight_btn.clicked.connect(self._on_highlight_btn)

        self._reset_hl_btn = QPushButton("Reset colours")
        self._reset_hl_btn.setToolTip("Reset all track colours to defaults")
        self._reset_hl_btn.clicked.connect(lambda: self.highlight_changed.emit(-1))

        self._fit_btn = QPushButton("Show all")
        self._fit_btn.setToolTip("Zoom and pan the map to show all loaded tracks")
        self._fit_btn.clicked.connect(self.fit_to_tracks_requested.emit)

        self._split_track_btn = QPushButton("Split on map")
        self._split_track_btn.setCheckable(True)
        self._split_track_btn.setToolTip(
            "Select exactly one track, click this, then click a point on\n"
            "the map — the track splits there into two.")
        self._split_track_btn.toggled.connect(self._on_split_toggled)

        self._merge_tracks_btn = QPushButton("Join tracks")
        self._merge_tracks_btn.setToolTip(
            "Select 2+ tracks and chain them end-to-end (closest endpoints\n"
            "matched automatically, reversed if needed).")
        self._merge_tracks_btn.clicked.connect(self._on_merge_tracks)

        self._remove_track_btn = QPushButton("Remove")
        self._remove_track_btn.setToolTip(
            "Drop the selected tracks from the list (the OSM data can\n"
            "always be re-fetched).")
        self._remove_track_btn.clicked.connect(self._on_remove_tracks)

        for button in (self._select_all_btn, self._clear_sel_btn,
                       self._highlight_btn, self._reset_hl_btn, self._fit_btn,
                       self._split_track_btn, self._merge_tracks_btn,
                       self._remove_track_btn):
            button.setParent(self._commands)

        self._back_btn = QPushButton("Back")
        self._back_btn.clicked.connect(self.back_requested.emit)
        self._next_btn = QPushButton("Use selected tracks")
        self._next_btn.clicked.connect(self._on_next)
        step_footer(self, self._back_btn, self._next_btn)
        self._refresh_count()

    def _refresh_count(self):
        chosen, whole = len(self._list.selectedItems()), self._list.count()
        self._count_lbl.setText(f"{nf.number(chosen)} of {nf.number(whole)} selected")
        self._next_btn.setEnabled(chosen > 0)
        self._next_btn.setToolTip("" if chosen else "Select at least one track first.")

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def populate(self, tracks):
        self._tracks = tracks
        self._list.clear()
        for i, t in enumerate(tracks):
            node_count = len(t.nodes) if hasattr(t, "nodes") else 0
            item = QListWidgetItem(f"{t.name}  ({nf.number(node_count)} points)")
            item.setData(Qt.ItemDataRole.UserRole, i)
            self._list.addItem(item)
        self._list.selectAll()

    def get_selected_tracks(self) -> list:
        selected = self._list.selectedItems()
        indices  = [item.data(Qt.ItemDataRole.UserRole) for item in selected]
        return [self._tracks[i] for i in indices if i < len(self._tracks)]

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _on_row_changed(self, row: int):
        """Single-click on a row → highlight that track."""
        self.highlight_changed.emit(row)

    def _on_highlight_btn(self):
        """Explicit highlight button — highlight the current (focused) item."""
        row = self._list.currentRow()
        self.highlight_changed.emit(row)

    def _on_next(self):
        selected = self.get_selected_tracks()
        if not selected:
            tell(self, "warning",
                 "No track is selected. Click the tracks to use in the list.")
            return
        self.section_confirmed.emit(selected)

    def _selected_indices(self) -> list:
        items = self._list.selectedItems()
        return sorted(item.data(Qt.ItemDataRole.UserRole) for item in items)

    def _on_split_toggled(self, on: bool):
        self.split_pick_mode.emit(on)
        if on:
            idxs = self._selected_indices()
            if len(idxs) != 1:
                self.log_message.emit(
                    "Select exactly one track before picking a split point.",
                    "warn")
            else:
                self.log_message.emit(
                    f"Split-pick mode armed for '{self._tracks[idxs[0]].name}' "
                    "— click a point on the map.", "info")

    def on_map_split_point(self, lat: float, lon: float):
        """Forwarded from App while the split-pick mode is armed."""
        from osm.parser import split_track, nearest_track_node_index
        idxs = self._selected_indices()
        if len(idxs) != 1:
            self.log_message.emit(
                "Split: select exactly one track first.", "warn")
            return
        i = idxs[0]
        track = self._tracks[i]
        j = nearest_track_node_index(track, (lat, lon))
        parts = split_track(track, j)
        if parts is None:
            self.log_message.emit(
                "Split: picked point is too close to a track end.", "warn")
            return
        self._tracks = self._tracks[:i] + list(parts) + self._tracks[i + 1:]
        self.populate(self._tracks)
        self._list.setCurrentRow(i)
        self.log_message.emit(
            f"Track split into '{parts[0].name}' ({len(parts[0].nodes)} nodes) "
            f"and '{parts[1].name}' ({len(parts[1].nodes)} nodes).", "ok")
        self.tracks_changed.emit(self._tracks)

    def _on_merge_tracks(self):
        from osm.parser import chain_polylines
        idxs = self._selected_indices()
        if len(idxs) < 2:
            tell(self, "warning",
                 "Joining needs two or more tracks. Select them in the list "
                 "with Ctrl or Shift.")
            return
        chosen = [self._tracks[i] for i in idxs]
        merged = chain_polylines(chosen, gap_tol_m=50.0)
        if merged is None:
            tell(self, "warning",
                 "These tracks cannot be joined. Their ends are more than 50 m "
                 "apart, so they are not one line. Select tracks that follow "
                 "each other.")
            self.log_message.emit(
                "Join tracks: endpoints too far apart (limit 50 m).", "warn")
            return
        idxset = set(idxs)
        insert_at = idxs[0]
        before = [t for k, t in enumerate(self._tracks)
                 if k not in idxset and k < insert_at]
        after = [t for k, t in enumerate(self._tracks)
                if k not in idxset and k >= insert_at]
        self._tracks = before + [merged] + after
        self.populate(self._tracks)
        self._list.setCurrentRow(len(before))
        self.log_message.emit(
            f"Joined {len(idxs)} tracks into '{merged.name}' "
            f"({len(merged.nodes)} nodes).", "ok")
        self.tracks_changed.emit(self._tracks)

    def _on_remove_tracks(self):
        idxs = self._selected_indices()
        if not idxs:
            tell(self, "warning",
                 "No track is selected. Click the tracks to remove in the list.")
            return
        names = ", ".join(self._tracks[i].name for i in idxs)
        if not ask(self, "Remove tracks",
                   f"Remove from the list?\n{names}\n\nThe tracks can be fetched "
                   "again.", "Remove", "Keep"):
            return
        idxset = set(idxs)
        self._tracks = [t for k, t in enumerate(self._tracks) if k not in idxset]
        self.populate(self._tracks)
        self.log_message.emit(f"Removed {nf.count(len(idxs), 'track', 'tracks')}.", "ok")
        self.tracks_changed.emit(self._tracks)
