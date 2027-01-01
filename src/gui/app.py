"""
Main application window — PySide6.

Header and ribbon at the top; the workflow, the map and the panel of the step
side by side; the strip along the line under them; the status bar.

"""

from __future__ import annotations

import math

from PySide6.QtCore import QPoint, Qt, QSettings, QTimer
from PySide6.QtGui import QAction, QActionGroup, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QSizePolicy, QApplication, QSplitter, QMenu, QToolButton, QFrame,
   
)

from gui import number_format as nf
from gui import design_look, icons
from gui import palette
from gui.palette import osm_reference_default
from gui.states import OUTDATED, MessageBar, reason
from gui.window import first_window
from gui.theme import (
    ACCENT_CHOICES, SERIES_CHOICES, THEME_CHOICES, theme_choice, theme_prefs,
)
from .map_widget import MapWidget
from .element_table import ElementTableDock
from .metrics_chip import MetricsChip
from .edit_history import EditHistory
from .log_panel import LogPanel
from .dialogs import AboutDialog, SettingsDialog
from .command_field import CommandField
from .line_strip import DEFAULT_HEIGHT, LineStrip
from .ribbon import RibbonBar
from .window import ask, choose
from .status_bar import StatusBar
from .step_sidebar import (
    COLUMN_WIDTH, STATE_DONE, STATE_OUTDATED, STATE_WAITING, STATE_WARNING,
    STEPS, StepSidebar,
)
from .steps.step1_find import Step1Find
from .steps.step2_section import Step2Section
from .steps.step3_configure import Step3Configure
from .steps.step4_candidates import Step4Candidates
from .steps.step5_design        import Step5Design
from .steps.step6_stations      import Step6Stations
from .steps.step6_crosssection  import Step6CrossSection
from .steps.step8_vertical      import Step8Vertical
from .steps.step7_export        import Step7Export
from .profile_canvas import ProfileCanvas
import i18n
from i18n import tr

# Stack indices — the UI numbers them 1-9. Steps 5 (Refine) and 6
# (Consolidate) were merged into one "Refine & Design" workspace;
# Vertical Profile was later inserted between Cross-Section and Export.
S_FIND, S_SELECT, S_CONFIG, S_CANDIDATES, S_DESIGN, \
    S_STATIONS, S_CROSSSEC, S_VERTICAL, S_EXPORT = range(9)
N_STEPS = 9

# Maximum map-view span (km) allowed for "search in view"
_MAX_VIEW_KM = 20.0


def _replay_tail(log: list, already_replayed: int) -> tuple[list, int]:
    """`log` (e.g. a PIAlignment's `.log`) only ever GROWS across edits
    within one model's lifetime — only a full rebuild resets it to `[]`.
    Returns (new_entries_since_last_call, updated_replayed_count):
    just the new tail on an ordinary edit; the whole (usually short/empty)
    log again if `log` is shorter than what was already replayed, which
    only happens right after a reset."""
    if len(log) < already_replayed:
        already_replayed = 0
    return log[already_replayed:], len(log)


# Width of the panel right of the map: a form, or the element table
FORM_WIDTH = 340
TABLE_WIDTH = 592
TABLE_MIN_WIDTH = 440
PROFILE_HEIGHT = 300

# What the chosen candidate is, said beside its step
_LEVEL_NOTES = {
    "level1": tr("Track as drawn in OSM"),
    "level2": tr("Without transition curves"),
    "level3": tr("With transition curves"),
}


def _make_splitter(orientation, panes: list, stretch: list, sizes: list) -> QSplitter:
    """A splitter whose panes never collapse.

    Children must be made non-collapsible BEFORE the first setSizes():
    a pane that setSizes() gives 0 px while collapsing is still allowed is
    flagged collapsed, and that flag survives setChildrenCollapsible(False)
    — which is how the profile canvas used to start hidden behind a
    splitter handle."""
    splitter = QSplitter(orientation)
    for pane in panes:
        splitter.addWidget(pane)
    splitter.setChildrenCollapsible(False)
    splitter.setHandleWidth(1)
    for i, factor in enumerate(stretch):
        splitter.setStretchFactor(i, factor)
    splitter.setSizes(sizes)
    return splitter


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("COYPU Feeder — OSM Railway to LandXML"))
        first = first_window(self.screen().availableGeometry(), 1340, 820)
        self.setMinimumSize(min(1050, first.width()), min(680, first.height()))
        self.resize(first.size())
        self.move(first.topLeft())

        self._tracks: list          = []
        self._selected_tracks: list = []
        self._settings: dict        = {}
        self._bbox_workers: list    = []
        self._selected_candidate    = None
        # App owns the working alignment: every step reads these, and Refine /
        # Consolidate edit the SAME PI model — so edits remain possible at any
        # point, including after consolidating or exporting.
        self._pi_model              = None    # PIAlignment | None (Level 1 → None)
        # Undo/redo for alignment edits (merge, radius/spiral, omit, split,
        # delete, trim, PI drag) — the toolbar Back/Forward buttons drain
        # this first while in Refine/Consolidate before falling back to
        # ordinary step navigation (see _on_toolbar_back/_on_toolbar_forward).
        self._edit_history           = EditHistory()
        # Freshly-fitted baseline stashed whenever a candidate is chosen or a
        # project is loaded — "Restore default" reverts to this and wipes
        # the undo/redo history (Part D).
        self._refine_baseline        = None   # PIAlignment | None
        self._elements: list        = []
        self._level: str            = ""
        # Level 1 (raw OSM polyline) has no PI model to read live stats from
        # — its metrics are computed once at candidate selection and cached
        # here for the persistent metrics chip.
        self._level1_metrics: dict | None = None
        # Live PI-drag preview (Phase 8): dragstart pushes ONE history
        # entry for the whole gesture; drag ticks move the model directly
        # without re-pushing. _drag_history_pushed tracks whether dragend
        # needs to push its own (live preview was off, or never started).
        self._drag_history_pushed = False
        self._pending_drag: tuple[int, float, float] | None = None
        self._drag_preview_timer: QTimer | None = None
        # Edit mode's "add a PI" ghost drag: the first accepted live tick
        # inserts the PI (one history entry) and records its index here;
        # later ticks move it with its curve re-fitted (auto_curve).
        self._adding_pi: int | None = None
        self._pending_add: tuple[int, float, float] | None = None
        self._add_preview_timer: QTimer | None = None
        self._stations: list        = []
        # Stop-like nodes (stop positions, halts, stations) that came WITH the
        # fetched relation's track nodes — Step 6's fallback when every
        # Overpass server is down. Not persisted: empty after a project load.
        self._osm_stop_nodes: list  = []
        # The vertical counterpart of _pi_model: App is the single owner,
        # Step8Vertical mutates it in place and never replaces it.
        self._profile               = None   # VerticalProfile | None
        # (s, lat, lon) along the current elements for the profile ↔ map
        # hover link, built on first use; keyed on the elements list itself
        # (every alignment change assigns a new list).
        self._chainage_lookup       = None
        self._chainage_lookup_for   = None
        self._xy_list: list         = []
        self._chainages_list: list  = []
        self._work_epsg: int        = 32633
        self._current_step: int     = 0
        self._suggested_step: int | None = None
        self._stale: set            = set()
        # Results the user has already seen that no longer match the alignment.
        # Narrower than _stale, which a freshly opened project sets as well.
        self._outdated: set         = set()
        self._n_cross_sections      = 0
        self._export_path           = ""
        self._project_path          = None
        self._dirty                 = False
        self._split_pick_target: str | None = None   # "line" | "track" | None
        # How much of model.log (candidates.rebuild_pi_span's accumulating
        # clamp/skip notes — only ever reset by a full rebuild) has already
        # been replayed to the log panel. Without this, _on_elements_rebuilt
        # used to re-log the ENTIRE history on every single edit, so a
        # session's Nth radius tweak cost O(N) just for logging — the one
        # part of "editing gets slower the more you've done" that scaled
        # with edits-so-far rather than alignment size (see _on_elements_rebuilt).
        self._pi_log_replayed = 0

        self._qsettings = QSettings("COYPU", "COYPU-Feeder")
        self._prefs = self._load_prefs()

        self._build_layout()
        self._build_commands()
        self._build_ribbon()
        self._wire_signals()
        self._connect_scheme_changes()
        self._apply_prefs()
        self._update_title()
        self._goto_step(S_FIND)

    # ------------------------------------------------------------------
    # Preferences (persisted via QSettings)
    # ------------------------------------------------------------------

    def _load_prefs(self) -> dict:
        s = self._qsettings
        return {
            "theme_mode": s.value("theme_mode", "auto", str),
            # Refinements of the shared look. They have keys of their own, so
            # an older version still understands theme_mode.
            "theme_variant": s.value("theme_variant", "", str),
            "theme_accent":  s.value("theme_accent", design_look.DEFAULT_ACCENT, str),
            "theme_series":  s.value("theme_series",
                                     design_look.DEFAULT_SERIES_PALETTE, str),
            "language":   s.value("language", i18n.DEFAULT_LANGUAGE, str),
            "font_pt":    int(s.value("font_pt", 9, int)),
            # Keys of their own: the older show_log, show_toolbar and
            # show_metrics_chip belong to the former layout and stay as they
            # are for a user who goes back to an older version.
            "show_log_drawer": s.value("show_log_drawer", False, bool),
            "show_deviations": s.value("show_deviations", False, bool),
            "show_map_legend": s.value("show_map_legend", True, bool),
            # Req 9b: "type" (Line/Arc/Spiral colours) or "deviation" (green
            # -> yellow -> red heatmap against the project's max-deviation
            # tolerance).
            "map_color_mode": s.value("map_color_mode", "type", str),
            "live_drag_preview": s.value("live_drag_preview", True, bool),
            "confirm_start_over": s.value("confirm_start_over", True, bool),
            # Original-alignment (OSM reference) appearance — Part E
            "osm_ref_visible": s.value("osm_ref_visible", True, bool),
            "osm_ref_color":   s.value("osm_ref_color", osm_reference_default(), str),
            "osm_ref_opacity": float(s.value("osm_ref_opacity", 0.45, float)),
            # Engineering defaults pre-filling Step 3 for a NEW project (see
            # SettingsDialog.ENGINEERING_DEFAULTS for the matching fallbacks
            # — every one a railway-engineering parameter, never an
            # internal numerical-stability constant).
            "default_max_deviation":     float(s.value("default_max_deviation", 1.0, float)),
            "default_min_radius":        float(s.value("default_min_radius", 150.0, float)),
            "default_spiral_length":     float(s.value("default_spiral_length", 20.0, float)),
            "default_pi_min_tangent":    float(s.value("default_pi_min_tangent", 60.0, float)),
            "default_min_tangent_length": float(s.value("default_min_tangent_length", 30.0, float)),
            "default_min_line_length":   float(s.value("default_min_line_length", 10.0, float)),
            "default_min_arc_length":    float(s.value("default_min_arc_length", 10.0, float)),
            "default_min_spiral_length": float(s.value("default_min_spiral_length", 10.0, float)),
        }

    def _save_prefs(self):
        s = self._qsettings
        for k, val in self._prefs.items():
            s.setValue(k, val)
        s.sync()

    def _save_prefs_debounced(self):
        """Coalesce rapid pref writes (opacity slider drags fired a
        synchronous QSettings disk sync per tick) into one save."""
        t = getattr(self, "_prefs_save_timer", None)
        if t is None:
            t = QTimer(self)
            t.setSingleShot(True)
            t.setInterval(500)
            t.timeout.connect(self._save_prefs)
            self._prefs_save_timer = t
        t.start()

    def _apply_prefs(self):
        from gui.theme import apply_theme_mode, apply_font_size, apply_colours
        app = QApplication.instance()
        # Font size first: the theme fanout re-derives every bold label font
        # from the application font, so the new size must already be set.
        apply_font_size(app, self._prefs["font_pt"])
        # Passing the mode (not a resolved bool) keeps "auto" tracking the OS.
        # This emits themeChanged, which drives _on_theme_changed below.
        apply_colours(self._prefs["theme_accent"], self._prefs["theme_series"])
        apply_theme_mode(self._prefs["theme_mode"], self._prefs["theme_variant"])
        self.log_panel.setVisible(self._prefs["show_log_drawer"])
        self.map_widget.set_osm_reference_style(
            self._prefs["osm_ref_visible"], self._prefs["osm_ref_color"],
            self._prefs["osm_ref_opacity"])
        self.map_widget.set_legend_visible(self._prefs["show_map_legend"])
        self.map_widget.set_live_drag_preview(self._prefs["live_drag_preview"])
        self.element_table.set_live_preview(self._prefs["live_drag_preview"])
        self.map_widget.set_legend_mode(self._prefs["map_color_mode"])

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def _command(self, key: str, text: str, icon: str, slot=None, tip: str = "",
                 shortcut=None, checkable: bool = False, checked: bool = False,
                 menu: QMenu | None = None) -> QAction:
        """One command. The ribbon, the header and the command field all use
        the same action, so its state is the same everywhere."""
        act = QAction(icons.makeIcon(icon) if icon else QIcon(), text, self)
        if tip:
            act.setToolTip(tip)
        if shortcut is not None:
            act.setShortcut(shortcut)
        if checkable:
            act.setCheckable(True)
            act.setChecked(checked)
            if slot is not None:
                act.toggled.connect(slot)
        elif slot is not None:
            act.triggered.connect(lambda _=False: slot())
        if menu is not None:
            act.setMenu(menu)
        self.addAction(act)       # shortcuts work whatever tab is open
        self._cmd[key] = act
        self._cmd_icons[key] = icon
        return act

    def _build_commands(self):
        self._cmd: dict[str, QAction] = {}
        self._cmd_icons: dict[str, str] = {}
        c, prefs = self._command, self._prefs

        # Undo / Redo are dual-purpose: while the alignment is edited they
        # drain the edit history first; everywhere else (and once it is
        # empty) they step through the workflow — see _on_toolbar_back.
        c("back", tr("Undo"), "undo", self._on_toolbar_back,
          shortcut=QKeySequence.StandardKey.Undo)
        c("forward", tr("Redo"), "redo", self._on_toolbar_forward,
          shortcut=QKeySequence.StandardKey.Redo)

        # Project
        c("new", tr("New"), "newProject", self._on_new_project,
          tr("Start with an empty project."), "Ctrl+N")
        c("open", tr("Open…"), "open", self._on_open_project,
          tr("Open a saved .coypuf project."), "Ctrl+O")
        self._recent_menu = QMenu(self)
        self._recent_menu.setToolTipsVisible(True)
        c("recent", tr("Recent"), "time", tip=tr("Projects opened lately"),
          menu=self._recent_menu)
        self._rebuild_recent_menu()
        c("save", tr("Save"), "save", self._on_save_project,
          tr("Save the project to its .coypuf file."), "Ctrl+S")
        c("save_as", tr("Save as…"), "saveAs", self._on_save_project_as,
          tr("Save the project to another file."), "Ctrl+Shift+S")
        c("preferences", tr("Preferences…"), "settings", self._open_settings,
          tr("Theme, text size, base map key and default values"))
        c("manual", tr("Manual"), "guide", self._open_readme, tr("Open the README."))
        c("versions", tr("New versions"), "download", self._open_releases,
          tr("Open the list of released versions in the browser."))
        c("speed", "COYPU Speed", "externalLink", self._open_coypu_repo,
          tr("COYPU Speed calculates running times on the exported line. Opens "
             "its page in the browser."))
        c("about", tr("About…"), "help", self._open_about, tr("About COYPU Feeder"))
        c("exit", tr("Exit"), "exit", self.close, tr("Close COYPU Feeder"), "Alt+F4")

        # Line
        c("find", tr("Find line"), "search", lambda: self._open_find(0),
          tr("Find a line by its number, name or OSM relation."))
        c("find_view", tr("In view"), "viewMap", lambda: self._open_find(1),
          tr("Find the lines in the part of the map that is shown."))
        c("find_cz", tr("Czech lines"), "library", lambda: self._open_find(2),
          tr("Pick a line from the list of Czech lines."))
        for key, text, icon, button in (
            ("tracks_all", tr("Select all"), "check", "_select_all_btn"),
            ("tracks_none", tr("Clear selection"), "close", "_clear_sel_btn"),
            ("tracks_split", tr("Split on map"), "split", "_split_track_btn"),
            ("tracks_join", tr("Join tracks"), "merge", "_merge_tracks_btn"),
            ("tracks_remove", tr("Remove"), "delete", "_remove_track_btn"),
            ("tracks_show", tr("Highlight"), "show", "_highlight_btn"),
            ("tracks_reset", tr("Reset colours"), "resetLayout", "_reset_hl_btn"),
        ):
            source = getattr(self.step2, button)
            c(key, text, icon, source.click, " ".join(source.toolTip().split()))
        c("fit", tr("Whole line"), "resetView", self._on_fit_whole_line,
          tr("Show the whole line on the map."))

        # Alignment
        c("edit_mode", tr("Edit mode"), "edit", self._on_edit_mode_toggled,
          tr("Move the vertices (PI) on the map or add new ones. Without it the "
             "vertices are locked, the table can be edited in both cases."),
          checkable=True)
        c("merge", tr("Merge curves"), "merge",
          self.element_table.merge_selection,
          tr("Replace the curves between the selected elements by one curve. "
             "Select the first and the last straight of the section first."))
        c("undo_merge", tr("Undo merge"), "close",
          self.element_table.undo_selected_merge,
          tr("Take back the merge of the selected curve."))
        c("insert_pi", tr("Insert vertex"), "add", self._on_split_pick_mode,
          tr("Click a point on the map to insert a vertex (PI) there. Stays on "
             "for more points, press again to stop."), checkable=True)
        c("trim_start", tr("Trim before"), "trimStart",
          lambda: self.element_table.trim("start"),
          tr("Leave out everything before the selected element."))
        c("trim_end", tr("Trim after"), "trimEnd",
          lambda: self.element_table.trim("end"),
          tr("Leave out everything after the selected element."))
        c("runs", tr("Curve runs…"), "batch",
          lambda: self.step5_design.open_window(self.step5_design.runs_window),
          tr("Replace runs of curves in the same direction by single curves."))
        c("transitions", tr("Transition curves…"), "style",
          lambda: self.step5_design.open_window(
              self.step5_design.transitions_window),
          tr("Lengthen the transition curves of the whole alignment."))
        c("default", tr("Default alignment…"), "resetLayout",
          self._on_restore_default,
          tr("Take back every edit and return to the alignment of the chosen "
             "candidate."))

        # View
        c("base_map", tr("Base map"), "layers", tip=tr("Map under the line"),
          menu=self._build_base_map_menu())
        c("rail_layer", tr("Railway layer"), "railway",
          self.map_widget._rail_chk.setChecked,
          tr("Railway lines of OpenRailwayMap over the base map"),
          checkable=True, checked=self.map_widget._rail_chk.isChecked())
        c("cadastre", tr("Cadastre"), "grid",
          self.map_widget._cadastre_chk.setChecked,
          tr("Land register map of ČÚZK, for orientation only. It is drawn only "
             "when zoomed in close."),
          checkable=True, checked=self.map_widget._cadastre_chk.isChecked())
        c("original", tr("Original track"), "showAlignment",
          tip=tr("How the track from OSM is drawn under the alignment"),
          menu=self._build_original_menu())
        c("colours", tr("Alignment colours"), "highlight",
          tip=tr("What the colours of the alignment mean"),
          menu=self._build_colour_menu())
        c("legend", tr("Legend"), "panel", self._on_toggle_map_legend,
          tr("Legend on the map"), checkable=True,
          checked=prefs["show_map_legend"])
        c("deviations", tr("Deviations"), "measure", self._on_toggle_deviations,
          tr("Mean and largest deviation in the status bar"), checkable=True,
          checked=prefs["show_deviations"])
        c("log", tr("Log"), "report", self._on_toggle_log,
          tr("Everything the program has done, under the map"), checkable=True,
          checked=prefs["show_log_drawer"])
        c("live", tr("Live preview"), "show", self._on_toggle_live_drag_preview,
          tr("Change the map while a vertex is dragged or a value is tuned. "
             "Turn it off when a very long line reacts slowly."), checkable=True,
          checked=prefs["live_drag_preview"])
        c("redraw", tr("Redraw alignment"), "run", self._on_redraw_alignment,
          tr("Draw the alignment again and bring the table, the map and the "
             "strip into step."))
        c("layout", tr("Default layout"), "layout", self._reset_layout,
          tr("Put the sizes of the panels back."))

    def _build_look_menu(self) -> QMenu:
        menu = QMenu(self)
        self._theme_group = QActionGroup(self)
        self._theme_group.setExclusive(True)
        for label, choice in THEME_CHOICES:
            a = QAction(label, self, checkable=True)
            a.setData(choice)
            a.triggered.connect(lambda _=False, c=choice: self._set_theme(c))
            self._theme_group.addAction(a)
            menu.addAction(a)
        menu.addSeparator()
        self._accent_group = self._add_look_menu(
            menu, tr("Accent"), "theme_accent", ACCENT_CHOICES)
        self._series_group = self._add_look_menu(
            menu, tr("Chart colours"), "theme_series", SERIES_CHOICES)
        self._sync_look_menu()
        return menu

    def _build_base_map_menu(self) -> QMenu:
        """The same menu opens from the ribbon and from the map."""
        from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidgetAction
        from .map_widget import TILE_PROVIDERS
        menu = QMenu(self)
        menu.setToolTipsVisible(True)
        group = QActionGroup(self)
        providers = []
        for i, provider in enumerate(TILE_PROVIDERS):
            a = QAction(provider["label"], self, checkable=True)
            a.triggered.connect(
                lambda _=False, k=i: self.map_widget.choose_provider(k))
            group.addAction(a)
            menu.addAction(a)
            providers.append(a)
        menu.addSeparator()
        opacity = QWidget()
        v = QVBoxLayout(opacity)
        v.setContentsMargins(12, 4, 12, 6)
        v.setSpacing(2)
        v.addWidget(QLabel(tr("Opacity of the cadastre")))
        v.addWidget(self.map_widget._cadastre_opacity_slider)
        slider_act = QWidgetAction(menu)
        slider_act.setDefaultWidget(opacity)
        menu.addAction(slider_act)

        def sync():
            for i, a in enumerate(providers):
                available, tip = self.map_widget.provider_state(i)
                a.setEnabled(available)
                a.setToolTip(tip)
                a.setChecked(i == self.map_widget.current_provider())
        menu.aboutToShow.connect(sync)
        self._base_map_menu = menu
        return menu

    def _on_base_map_menu(self, x: float, y: float):
        """The Base map button on the map asks for the menu at its corner."""
        self._base_map_menu.popup(
            self.map_widget.mapToGlobal(QPoint(round(x), round(y))))

    def _build_colour_menu(self) -> QMenu:
        menu = QMenu(self)
        group = QActionGroup(self)
        for label, mode in ((tr("By type of element"), "type"),
                            (tr("By deviation from OSM"), "deviation")):
            a = QAction(label, self, checkable=True)
            a.setChecked(self._prefs["map_color_mode"] == mode)
            a.triggered.connect(lambda _=False, m=mode: self._set_color_mode(m))
            group.addAction(a)
            menu.addAction(a)
        return menu

    # ------------------------------------------------------------------
    # Ribbon
    # ------------------------------------------------------------------

    _RIBBON = (
        ("project", tr("Project"), (
            "new", "open", "recent", "save", "save_as", None, "preferences",
            None, "manual", "versions", "speed", "about", None, "exit")),
        ("line", tr("Line"), (
            "find", "find_view", "find_cz", None, "tracks_all", "tracks_none",
            None, "tracks_split", "tracks_join", "tracks_remove", None,
            "tracks_show", "tracks_reset", "fit")),
        ("alignment", tr("Alignment"), (
            "edit_mode", None, "merge", "undo_merge", "insert_pi", None,
            "trim_start", "trim_end", None, "runs", "transitions", None,
            "default")),
        ("view", tr("View"), (
            "base_map", "rail_layer", "cadastre", "original", "colours", None,
            "legend", "deviations", "log", "live", None, "redraw", "layout")),
    )

    # The tab that opens with a step. Other steps leave the open one alone.
    _STEP_TABS = {S_FIND: "line", S_SELECT: "line", S_DESIGN: "alignment"}

    def _build_ribbon(self):
        self.command_field = CommandField(self)
        self.command_field.entries_provider = self._command_entries
        self.command_field.chainage_requested.connect(self._on_chainage_picked)
        self.command_field.nothing_found.connect(
            lambda text: self.statusBar().showMessage(
                tr("Nothing found for “{0}”.", text)))
        look = QToolButton()
        look.setText(tr("Appearance"))
        look.setToolTip(tr("Theme, accent and chart colours"))
        look.setMenu(self._build_look_menu())
        self._look_button = look
        self.ribbon = RibbonBar(self.command_field, look,
                                (self._cmd["back"], self._cmd["forward"]))
        for key, title, commands in self._RIBBON:
            page = self.ribbon.addPage(key, title)
            for name in commands:
                if name is None:
                    page.addSeparator()
                else:
                    page.addAction(self._cmd[name])
        self.ribbon.orderFocus()
        self._central_layout.insertWidget(0, self.ribbon)

        # Where Back leads: each step's OWN way back (some clean up what they
        # drew) keyed by the step it goes back FROM.
        self._toolbar_back_map = {
            S_SELECT:      lambda: self._goto_step(S_FIND),
            S_CONFIG:      lambda: self._goto_step(S_SELECT),
            S_CANDIDATES:  self._on_candidates_back,
            S_DESIGN:      self._on_refine_back,
            S_STATIONS:    lambda: self._goto_step(S_DESIGN),
            S_CROSSSEC:    lambda: self._goto_step(S_STATIONS),
            S_VERTICAL:    lambda: self._goto_step(S_CROSSSEC),
            S_EXPORT:      lambda: self._goto_step(S_VERTICAL),
        }

    def _command_entries(self) -> list:
        """What the command field can find right now."""
        entries = []
        for act in self._cmd.values():
            if act.isEnabled() and act.menu() is None:
                entries.append((act.text(), act.trigger))
        locked = self._step_reasons()
        for i, (_num, label) in enumerate(STEPS):
            if i not in locked:
                entries.append((tr("Step: {0}", label),
                                lambda k=i: self._on_step_clicked(k)))
        for st in self._stations:
            entries.append((f"{st.name}, km {nf.number(st.chainage_m / 1000.0, 3)}",
                            lambda s=st.chainage_m: self._on_chainage_picked(s)))
        return entries

    def _open_find(self, tab: int):
        self._goto_step(S_FIND)
        self.step1._tabs.setCurrentIndex(tab)

    def _on_fit_whole_line(self):
        if self._elements:
            self.map_widget.fly_to_alignment()
            self.line_strip.show_whole()
        else:
            self._on_fit_to_tracks()

    def _on_step_clicked(self, idx: int):
        # Going back to the candidates shows them on the map again, whichever
        # way the user takes.
        if idx == S_CANDIDATES and self._current_step >= S_DESIGN:
            self._on_refine_back()
        else:
            self._goto_step(idx)

    def _build_original_menu(self) -> QMenu:
        """
        Part E: a small popover (visible / opacity / colour) controlling the
        original (OSM reference) alignment overlay. Applied to the map via
        `set_osm_reference_style` (restyles the current layers, no redraw)
        and persisted in `_prefs` like the theme settings.
        """
        from PySide6.QtWidgets import (
            QWidgetAction, QCheckBox, QSlider, QPushButton, QLabel,
        )
        from PySide6.QtGui import QColor
        from gui.palette import contrast_text

        panel = QWidget()
        v = QVBoxLayout(panel)
        v.setContentsMargins(10, 8, 10, 8)
        v.setSpacing(6)

        chk = QCheckBox(tr("Show original alignment"))
        chk.setChecked(bool(self._prefs["osm_ref_visible"]))
        v.addWidget(chk)

        op_row = QHBoxLayout()
        op_row.addWidget(QLabel(tr("Opacity:")))
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(5, 100)
        slider.setValue(int(round(float(self._prefs["osm_ref_opacity"]) * 100)))
        slider.setFixedWidth(120)
        op_row.addWidget(slider)
        v.addLayout(op_row)

        color_btn = QPushButton(tr("Colour…"))
        color_btn.setFixedHeight(24)

        def _swatch(hex_color: str):
            color_btn.setStyleSheet(
                f"background-color: {hex_color};"
                f" color: {contrast_text(hex_color)};")

        _swatch(self._prefs["osm_ref_color"])
        v.addWidget(color_btn)

        def apply_style():
            self._prefs["osm_ref_visible"] = chk.isChecked()
            self._prefs["osm_ref_opacity"] = slider.value() / 100.0
            self._save_prefs_debounced()
            self.map_widget.set_osm_reference_style(
                self._prefs["osm_ref_visible"], self._prefs["osm_ref_color"],
                self._prefs["osm_ref_opacity"])

        def pick_color():
            from PySide6.QtWidgets import QColorDialog
            c = QColorDialog.getColor(
                QColor(self._prefs["osm_ref_color"]), self,
                tr("Original alignment colour"))
            if c.isValid():
                self._prefs["osm_ref_color"] = c.name()
                _swatch(c.name())
                apply_style()

        chk.toggled.connect(apply_style)
        slider.valueChanged.connect(apply_style)
        color_btn.clicked.connect(pick_color)

        menu = QMenu(self)
        wa = QWidgetAction(menu)
        wa.setDefaultWidget(panel)
        menu.addAction(wa)
        return menu

    def _history_push(self, label: str):
        """Called by the element table just before it mutates the PI model —
        snapshots the pre-edit state for the toolbar's Back/Forward undo."""
        self._edit_history.push(self._pi_model, label)

    def _make_baseline(self, model):
        if model is None:
            return None
        from geometry.candidates import _light_copy
        return _light_copy(model)

    def _on_restore_default(self):
        if self._pi_model is None or self._refine_baseline is None:
            return
        if not ask(self, tr("Default alignment"),
                   tr("Discard every edit and return to the alignment as it was "
                      "when it was selected or the project was opened?\n\nThis "
                      "cannot be undone."),
                   tr("Discard edits"), tr("Keep edits")):
            return
        from gui.edit_history import apply_model_snapshot
        apply_model_snapshot(self._pi_model, self._refine_baseline)
        self._edit_history.clear()
        self._refine_baseline = self._make_baseline(self._pi_model)
        self._on_consolidation_model_changed()
        self.log_panel.log(tr("Alignment restored to its default (unedited) state."), "ok")

    def _on_edit_mode_toggled(self, on: bool):
        if on:
            self._deactivate_all_tools(keep="edit")
        self.map_widget.set_pi_edit_mode(on)
        if not on:
            # Defensive: leaving edit mode mid-drag (shouldn't normally
            # happen — the marker holds the mouse — but never leave a
            # dangling history push a dragend will never arrive to close).
            self._drag_history_pushed = False
            self._pending_drag = None
            self._adding_pi = None
            self._pending_add = None
        self.log_panel.log(
            tr("Edit mode ON — unlock a vertex and drag it to move it; drag the "
               "small handle on a tangent to add a vertex there.")
            if on else tr("Edit mode off — vertex markers are locked again."),
            "info")

    # -- Edit-mode feedback ---------------------------------------------

    def _curve_warnings(self, ks, adding: int | None = None) -> list[str]:
        """Squeezed curves among the PIs `ks` after an Edit-mode move/add:
        still C1 (so allowed), but worth an amber ring — a radius below the
        minimum-radius setting, or no room for the transition spiral the PI
        asks for (`adding`: a just-added PI, which asks for the Step 3
        default length)."""
        from geometry.candidates import _PI_L_MIN
        m = self._pi_model
        n = len(m.V)
        built = {e.get("_pi") for e in m.elements if e.get("type") == "Arc"}
        out = []
        for j in ks:
            if not (1 <= j <= n - 2):
                continue
            p = m.pis[j - 1]
            if p.omitted or j not in built:
                continue
            if p.radius_applied < m.min_radius - 1e-6:
                out.append(tr("Vertex {0}: R {1} m is below the "
                              "{2} m minimum radius",
                              j, nf.number(p.radius_applied, 0), nf.number(m.min_radius, 0)))
            if m.use_spirals:
                want = (m.spiral_default if (j == adding or p.spiral_len < 0)
                        else p.spiral_len)
                if want >= _PI_L_MIN and p.spiral_len_applied + 0.05 < want:
                    out.append(tr("Vertex {0}: no room for its {1} m "
                                  "transition curve", j, nf.number(want, 0)))
        return out

    def _log_new_geometry_notes(self, n0: int):
        """Log the ⚠ notes the FINAL rebuild of a drag/add appended
        (`model.log[n0:]`) — not every live tick's — and mark the whole log
        replayed, so the next table edit doesn't replay the gesture."""
        log = self._pi_model.log
        for note in log[n0:]:
            if note.startswith("⚠"):
                self.log_panel.log(note, "warn")
        self._pi_log_replayed = len(log)

    def _on_pi_dragged(self, pi_index: int, lat: float, lon: float):
        """A PI marker was dragged to (lat, lon) — the drag-END position.

        If live-drag preview ran during the gesture, `_on_pi_drag_start`
        already pushed the ONE history entry for this whole drag and
        `_apply_pending_drag` already moved the model repeatedly (no
        further history pushes) — this call just finalizes with the exact
        release position and performs the full refresh (element table,
        metrics chip, staleness) those cheap live ticks deliberately skip.

        A release where C1 would break is refused: the PI stays at its last
        valid position (the last accepted live tick, or where it started)
        and its marker snaps back there. Either way the moved PI's arc row
        gets selected — without moving the camera.
        """
        from geometry.candidates import move_pi
        from geometry.projection import wgs84_to_projected
        if self._pi_model is None:
            return
        # A pending preview tick for THIS drag may still be queued — apply
        # it first so it can't fire after we've already finalized below.
        if self._pending_drag is not None and self._pending_drag[0] == pi_index:
            self._pending_drag = None
        live_preview_ran = self._drag_history_pushed
        self._drag_history_pushed = False
        if not live_preview_ran:
            self._history_push(tr("move vertex {0}", pi_index))
        xy = wgs84_to_projected([(lat, lon)], self._work_epsg)[0]
        n0 = len(self._pi_model.log)
        ok, msg = move_pi(self._pi_model, pi_index, xy)
        self.map_widget.set_pi_marker_state(pi_index, "")
        if not ok:
            self.log_panel.log(
                tr("Move vertex {0}: {1} It stays at its last valid "
                   "position.", pi_index, msg), "warn")
            self.message_bar.tell(
                "warning", tr("{0} It stays at its last valid position.", msg))
            if live_preview_ran:
                # The model still reflects the last accepted live tick — a
                # real edit the map already shows; the table/chip catch up
                # and the marker snaps back to it.
                self._on_consolidation_model_changed(moved_pi=pi_index,
                                                     render_map=False)
                self.element_table.select_pi_curve(pi_index)
            else:
                self._edit_history.discard_last_push()
                self._show_pi_overlay(self._pi_model, moved_only=pi_index)
            return
        self._on_consolidation_model_changed(moved_pi=pi_index)
        self.element_table.select_pi_curve(pi_index)
        self.log_panel.log(msg, "ok")
        self._log_new_geometry_notes(n0)

    def _on_pi_drag_start(self, pi_index: int):
        """First event of a drag gesture (live preview only) — push the
        ONE history entry that covers the whole gesture."""
        if self._pi_model is None:
            return
        self._history_push(tr("move vertex {0}", pi_index))
        self._drag_history_pushed = True

    def _on_pi_drag_preview(self, pi_index: int, lat: float, lon: float):
        """A live, throttled (~20/s) position update while dragging.

        Coalesced through a zero-interval timer so a burst of ticks that
        arrive before Qt processes the last one collapses to the latest
        position only — never a backlog."""
        if self._pi_model is None or not self._drag_history_pushed:
            return   # no matching dragstart (pref toggled mid-drag) — ignore
        self._pending_drag = (pi_index, lat, lon)
        if self._drag_preview_timer is None:
            t = QTimer(self)
            t.setSingleShot(True)
            t.setInterval(0)
            t.timeout.connect(self._apply_pending_drag)
            self._drag_preview_timer = t
        if not self._drag_preview_timer.isActive():
            self._drag_preview_timer.start()

    def _apply_pending_drag(self):
        """Fires the latest coalesced live-preview tick: move the model and
        refresh only the map + PI overlay — deliberately skipping the
        element table (full Qt rebuild), metrics chip and staleness, which
        `_on_pi_dragged` catches up on once at the end of the gesture."""
        if self._pending_drag is None or self._pi_model is None:
            return
        pi_index, lat, lon = self._pending_drag
        self._pending_drag = None
        from geometry.candidates import move_pi
        from geometry.projection import wgs84_to_projected
        xy = wgs84_to_projected([(lat, lon)], self._work_epsg)[0]
        ok, _msg = move_pi(self._pi_model, pi_index, xy)
        if not ok:
            # C1 would break here: the alignment stays at the last valid
            # position while the marker (ringed red) keeps following the
            # mouse; releasing here snaps it back (see _on_pi_dragged).
            self.map_widget.set_pi_marker_state(pi_index, "invalid")
            return
        self._elements = list(self._pi_model.elements)
        self._render_elements_on_map(self._elements, splice=self._pi_model.last_splice)
        self._show_pi_overlay(self._pi_model, moved_only=pi_index)
        squeezed = self._curve_warnings((pi_index - 1, pi_index, pi_index + 1))
        self.map_widget.set_pi_marker_state(pi_index, "warn" if squeezed else "")

    # -- Edit mode: add a PI (ghost handle on a polygon leg) ----------------

    def _on_pi_add_preview(self, leg: int, lat: float, lon: float):
        """A live, throttled tick of a ghost-handle drag on polygon leg
        `leg` — coalesced exactly like `_on_pi_drag_preview`."""
        if self._pi_model is None:
            return
        self._pending_add = (leg, lat, lon)
        if self._add_preview_timer is None:
            t = QTimer(self)
            t.setSingleShot(True)
            t.setInterval(0)
            t.timeout.connect(self._apply_pending_add)
            self._add_preview_timer = t
        if not self._add_preview_timer.isActive():
            self._add_preview_timer.start()

    def _apply_pending_add(self):
        """The latest coalesced add tick. The first accepted one inserts the
        PI (ONE history entry for the whole gesture); later ones move it
        with its curve re-fitted to the new corner (`auto_curve`). A map-
        only refresh like `_apply_pending_drag`, and only the stubs/polygon
        of the PI overlay — the markers' ids are stale (renumbered) until
        the full redraw on release."""
        if self._pending_add is None or self._pi_model is None:
            return
        leg, lat, lon = self._pending_add
        self._pending_add = None
        from geometry.candidates import add_pi, move_pi
        from geometry.projection import wgs84_to_projected
        xy = wgs84_to_projected([(lat, lon)], self._work_epsg)[0]
        if self._adding_pi is None:
            self._history_push(tr("add vertex {0}", leg + 1))
            ok, _msg = add_pi(self._pi_model, leg, xy)
            if ok:
                self._adding_pi = leg + 1
            else:
                self._edit_history.discard_last_push()
        else:
            ok, _msg = move_pi(self._pi_model, self._adding_pi, xy,
                               auto_curve=True)
        if not ok:
            self.map_widget.set_ghost_state("invalid")
            return
        self._elements = list(self._pi_model.elements)
        self._render_elements_on_map(self._elements, splice=self._pi_model.last_splice)
        self._show_pi_overlay(self._pi_model, tangents_only=True)
        k = self._adding_pi
        squeezed = self._curve_warnings((k - 1, k, k + 1), adding=k)
        self.map_widget.set_ghost_state("warn" if squeezed else "")

    def _on_pi_added(self, leg: int, lat: float, lon: float):
        """The ghost handle was released at (lat, lon): finalize the add.

        Locks in the new PI's curve at the release point (or, without live
        preview, adds the PI right there). A PI released (nearly) back on
        its tangent builds no curve — that is no PI at all, so the gesture
        is undone without leaving an undo entry. Otherwise the whole PI
        overlay is redrawn (the PIs were renumbered) with every padlock's
        state kept and the new PI unlocked, and its arc row is selected —
        without moving the camera."""
        from geometry.candidates import add_pi, move_pi
        from geometry.projection import wgs84_to_projected
        if self._pi_model is None:
            return
        self._pending_add = None
        model = self._pi_model
        xy = wgs84_to_projected([(lat, lon)], self._work_epsg)[0]
        n0 = len(model.log)
        k, self._adding_pi = self._adding_pi, None
        if k is None:
            self._history_push(tr("add vertex {0}", leg + 1))
            ok, msg = add_pi(model, leg, xy)
            if not ok:
                self._edit_history.discard_last_push()
                self.log_panel.log(tr("Add vertex: {0}", msg), "warn")
                self.message_bar.tell(
                    "warning", msg)
                self.map_widget.invalidate_pi_overlay()
                self._show_pi_overlay(model)        # the ghost back on its leg
                return
            k = leg + 1
        else:
            ok, msg = move_pi(model, k, xy, auto_curve=True)
            if not ok:
                self.log_panel.log(
                    tr("Add vertex {0}: {1} It stays at its last valid "
                       "position.", k, msg), "warn")
        if not any(e.get("type") == "Arc" and e.get("_pi") == k
                   for e in model.elements):
            self._edit_history.cancel_last(model)
            self.log_panel.log(
                tr("No curve there (released on the tangent) — vertex not added."),
                "info")
            self.map_widget.invalidate_pi_overlay()
            self._on_consolidation_model_changed()
            return
        self.map_widget.shift_pi_locks(k, 1, unlock=k)
        self.map_widget.invalidate_pi_overlay()
        self._on_consolidation_model_changed(splice=model.last_splice)
        self.element_table.select_pi_curve(k)
        p = model.pis[k - 1]
        spiral = (tr(", transition curves {0} m", nf.number(p.spiral_len_applied, 0))
                  if model.use_spirals else "")
        self.log_panel.log(
            tr("Vertex {0} added (R={1} m{2}).", k, nf.number(p.radius_applied, 0), spiral), "ok")
        self._log_new_geometry_notes(n0)

    def _on_radius_spiral_preview(self, elements: list, splice: dict | None):
        """A live radius/spiral-length preview tick (element_table's own
        coalesced timer — see ElementTableDock._apply_preview_tick).
        Map-only refresh, same deliberate omissions as _apply_pending_drag:
        no element-table rebuild, metrics chip or staleness marking — the
        debounced full commit (element_table._apply_pending) catches up on
        those once the user stops. No PI-overlay refresh either: unlike a
        drag, a radius/spiral edit never moves a PI vertex."""
        self._elements = list(elements)
        self._render_elements_on_map(self._elements, splice=splice)

    def _on_pi_restore(self, pi_index: int):
        """The map's restore badge (Part H) asked to snap PI `pi_index`
        back to its position in `_refine_baseline`."""
        from geometry.candidates import move_pi
        if self._pi_model is None or self._refine_baseline is None:
            return
        # Restoring a single PI's position only makes sense if no merge/
        # insert/delete has changed the vertex topology since the baseline
        # was stashed — those renumber indices, and a drag/restore never
        # does, so a length mismatch means index k no longer refers to the
        # same PI in both models.
        if len(self._pi_model.V) != len(self._refine_baseline.V):
            self.log_panel.log(
                tr("Restore is only available when the vertex layout hasn't "
                   "changed since fitting (no merges/inserts/deletes) — use "
                   "Restore default to revert everything instead."), "warn")
            return
        target_xy = self._refine_baseline.V[pi_index]
        self._history_push(tr("restore vertex {0}", pi_index))
        ok, msg = move_pi(self._pi_model, pi_index, target_xy)
        if not ok:
            self._edit_history.discard_last_push()
            self.log_panel.log(tr("Restore vertex {0}: {1}", pi_index, msg), "warn")
            self.message_bar.tell(
                "warning", msg)
            return
        self._on_consolidation_model_changed(moved_pi=pi_index)
        self.log_panel.log(tr("Vertex {0} restored to its fitted position.", pi_index), "ok")

    def _on_toolbar_back(self):
        """In the Refine & Consolidate step, Back drains the undo stack
        first (like a normal program's Ctrl+Z) before falling back to step
        navigation — so it only leaves the step once there's nothing left
        to undo."""
        if (self._current_step == S_DESIGN
                and self._edit_history.can_undo()):
            label = self._edit_history.undo(self._pi_model)
            self._after_history_change(
                tr("Undone: {0}.", label) if label else tr("Last edit undone."))
            return
        handler = self._toolbar_back_map.get(self._current_step)
        if handler:
            handler()

    def _on_toolbar_forward(self):
        if (self._current_step == S_DESIGN
                and self._edit_history.can_redo()):
            label = self._edit_history.redo(self._pi_model)
            self._after_history_change(
                tr("Redone: {0}.", label) if label else tr("Last edit redone."))
            return
        if self._suggested_step is not None:
            self._goto_step(self._suggested_step)

    def _after_history_change(self, message: str):
        """Undo/redo restores the PI model's V/idx/pis/elements/stats
        in place — refresh exactly like a Consolidate-driven model change
        (same shared-model rebind, no rebuild needed)."""
        self._on_consolidation_model_changed()
        self.log_panel.log(message, "info")

    def _refresh_commands(self):
        """Offer the commands that make sense for the step and the selection."""
        et = self.element_table
        editing = self._current_step == S_DESIGN and self._pi_model is not None
        single = editing and et._selected_single_element() is not None
        selecting = self._current_step == S_SELECT and bool(self._tracks)
        for key, on in (
            ("edit_mode", editing),
            ("merge", editing and et._selected_pi_range() is not None),
            ("undo_merge", editing and et.selected_merge_pi() is not None),
            ("insert_pi", editing),
            ("trim_start", single), ("trim_end", single),
            ("runs", editing), ("transitions", editing),
            ("default", editing and self._refine_baseline is not None),
            ("redraw", bool(self._elements)),
            ("fit", bool(self._elements or self._tracks)),
            *((key, selecting) for key in self._cmd if key.startswith("tracks_")),
        ):
            self._cmd[key].setEnabled(bool(on))

    def _on_toggle_log(self, on: bool):
        self._prefs["show_log_drawer"] = bool(on)
        self.log_panel.setVisible(on)
        self._save_prefs()

    def _on_toggle_deviations(self, on: bool):
        self._prefs["show_deviations"] = bool(on)
        self._save_prefs()
        self._update_metrics_chip()

    def _on_toggle_map_legend(self, on: bool):
        self._prefs["show_map_legend"] = bool(on)
        self._save_prefs()
        self.map_widget.set_legend_visible(on)

    def _set_color_mode(self, mode: str):
        self._prefs["map_color_mode"] = mode
        self._save_prefs()
        self.map_widget.set_legend_mode(mode)
        if self._elements:
            self._render_elements_on_map(self._elements, color_mode=mode)

    def _on_toggle_live_drag_preview(self, on: bool):
        self._prefs["live_drag_preview"] = bool(on)
        self._save_prefs()
        self.map_widget.set_live_drag_preview(on)
        self.element_table.set_live_preview(on)

    def _reset_layout(self):
        self._strip_heights = {}
        self._side_width = TABLE_WIDTH
        self._map_column.setSizes([460, 220, 160])
        self._apply_side_width(self._current_step)
        self._show_strip_page(force=True)
        self.log_panel.log(tr("Panel layout reset."), "info")

    def _add_look_menu(self, menu, title: str, key: str, choices) -> QActionGroup:
        """A submenu with one preference of the shared look."""
        group = QActionGroup(self)
        group.setExclusive(True)
        submenu = menu.addMenu(title)
        for label, value in choices:
            a = QAction(label, self, checkable=True)
            a.setData(value)
            a.triggered.connect(lambda _=False, v=value: self._set_look({key: v}))
            group.addAction(a)
            submenu.addAction(a)
        return group

    def _sync_look_menu(self):
        """Tick the entries that match the preferences in force."""
        p = self._prefs
        for group, current in (
            (self._theme_group, theme_choice(p)),
            (self._accent_group, p["theme_accent"]),
            (self._series_group, p["theme_series"]),
        ):
            for a in group.actions():
                a.setChecked(a.data() == current)

    def _set_theme(self, choice: str):
        self._set_look(theme_prefs(choice))
        self.log_panel.log(tr("Theme set to '{0}'.", choice), "info")

    def _set_look(self, changes: dict):
        self._prefs.update(changes)
        self._save_prefs()
        self._apply_prefs()
        self._sync_look_menu()

    def _open_settings(self):
        import basemap_key
        dlg = SettingsDialog(self._prefs, self,
                             basemap_api_key=self.map_widget.carto_api_key,
                             basemap_key_source=basemap_key.keySource())
        if dlg.exec():
            self._prefs.update(dlg.values())
            self._save_prefs()
            self._apply_prefs()
            self._store_carto_api_key(dlg.basemap_api_key())
            # keep the menu toggles in sync
            self._cmd["log"].setChecked(self._prefs["show_log_drawer"])
            self._sync_look_menu()
            self.log_panel.log(tr("Preferences updated."), "info")
            if self._prefs["language"] != i18n.language():
                self.message_bar.tell(
                    "warning", tr("The language changes the next time COYPU "
                                  "Feeder is started."))

    def _store_carto_api_key(self, api_key: str):
        """Vault the CARTO key (ported from COYPU's storeCartoApiKey).

        An unchanged key is never re-written, so a key that came from COYPU's
        entry or the environment is not copied into the Feeder's own entry.
        An empty field removes the Feeder's entry. The map then follows
        whatever `loadKey()` resolves (COYPU's key may still apply). Never
        logs the key itself.
        """
        import basemap_key
        if api_key == self.map_widget.carto_api_key:
            return
        stored = basemap_key.saveKey(api_key) if api_key else basemap_key.deleteKey()
        if not stored:
            self.log_panel.log(
                tr("The CARTO key could not be saved securely (credential vault "
                   "unavailable) — it applies to this session only."), "warn")
            effective = api_key
        else:
            effective = basemap_key.loadKey() if not api_key else api_key
        self.map_widget.set_carto_api_key(effective)
        if api_key:
            self.log_panel.log(tr("CARTO API key saved."), "info")
        elif effective:
            self.log_panel.log(tr("CARTO API key removed — the key saved by "
                                  "COYPU (or the environment) still applies."), "info")
        else:
            self.log_panel.log(tr("CARTO API key removed — CARTO basemaps disabled."),
                               "info")

    def _open_about(self):
        AboutDialog(self).exec()

    def _open_readme(self):
        AboutDialog(self)._open_readme()

    def _open_releases(self):
        import webbrowser
        import app_meta as meta
        webbrowser.open(meta.RELEASES_URL)

    def _open_coypu_repo(self):
        import webbrowser
        import app_meta as meta
        webbrowser.open(meta.COYPU_REPO_URL)

    # ------------------------------------------------------------------
    # Project files (.coypuf)
    # ------------------------------------------------------------------

    def _set_dirty(self, dirty: bool = True):
        self._dirty = dirty
        self._update_title()

    def _update_title(self):
        import os
        name = (os.path.basename(self._project_path) if self._project_path
                else tr("Untitled project"))
        star = "*" if getattr(self, "_dirty", False) else ""
        self.setWindowTitle(f"{star}{name} — COYPU Feeder")
        shown = (os.path.splitext(name)[0] if self._project_path
                 else self._line_name() or name)
        self.ribbon.setProjectName(shown)
        self.statusBar().set_saved(not getattr(self, "_dirty", False))

    def _line_name(self) -> str:
        """The name the tracks were found under."""
        track = next(iter(self._selected_tracks or self._tracks), None)
        return str(getattr(track, "name", "") or "")

    def _rebuild_recent_menu(self):
        self._recent_menu.clear()
        recent = self._qsettings.value("recent_projects", [], list) or []
        if not recent:
            act = QAction(tr("(none)"), self)
            act.setEnabled(False)
            self._recent_menu.addAction(act)
            return
        for path in recent[:8]:
            act = QAction(path, self)
            act.triggered.connect(lambda _=False, p=path: self._load_project(p))
            self._recent_menu.addAction(act)

    def _push_recent(self, path: str):
        recent = self._qsettings.value("recent_projects", [], list) or []
        recent = [p for p in recent if p != path]
        recent.insert(0, path)
        self._qsettings.setValue("recent_projects", recent[:8])
        self._qsettings.sync()
        self._rebuild_recent_menu()

    def _confirm_discard(self) -> bool:
        """Ask to save when there are unsaved changes. False = cancel."""
        if not getattr(self, "_dirty", False):
            return True
        answer = choose(self, tr("Unsaved changes"),
                        tr("This project has changes that are not saved."),
                        [tr("Save"), tr("Do not save")])
        if answer is None:
            return False
        if answer == 0:
            return self._on_save_project()
        return True

    def _collect_state(self) -> dict:
        sel_idx = [i for i, t in enumerate(self._tracks)
                   if t in self._selected_tracks]
        return {
            "project_name": self._settings.get("project_name", "Railway Alignment"),
            "work_epsg":    self._work_epsg,
            "level":        self._level,
            "step":         self._current_step,
            "settings":     self._settings,
            "tracks":       self._tracks,
            "selected_indices": sel_idx,
            "pi_model":     self._pi_model,
            "stations":     self._stations,
            "station_rules": self.step6_stations.rule_settings(),
            "profile":      self._profile,
        }

    def _on_new_project(self):
        if not self._confirm_discard():
            return
        self._project_path = None
        self._start_over()
        self._set_dirty(False)
        self.log_panel.log(tr("New project."), "step")

    def _on_open_project(self):
        from PySide6.QtWidgets import QFileDialog
        if not self._confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(
            self, tr("Open COYPU Feeder project"), "",
            tr("COYPU Feeder project (*.coypuf);;All files (*.*)"))
        if path:
            self._load_project(path)

    def _on_save_project(self) -> bool:
        if not self._project_path:
            return self._on_save_project_as()
        return self._save_project(self._project_path)

    def _on_save_project_as(self) -> bool:
        from PySide6.QtWidgets import QFileDialog
        suggested = self._settings.get("project_name", "project") + ".coypuf"
        path, _ = QFileDialog.getSaveFileName(
            self, tr("Save COYPU Feeder project"), suggested,
            tr("COYPU Feeder project (*.coypuf)"))
        if not path:
            return False
        if not path.lower().endswith(".coypuf"):
            path += ".coypuf"
        return self._save_project(path)

    def _save_project(self, path: str) -> bool:
        from project_io import save_project
        if not self._tracks:
            self.message_bar.tell(
                "warning", tr("There is nothing to save yet. Load a line first."))
            return False
        try:
            save_project(path, self._collect_state())
        except Exception as exc:
            self.message_bar.tell(
                "error", tr("The project was not saved to {0}. {1} "
                   "Your changes are kept here.", path, reason(exc)), key="save",
                action=(tr("Save as…"), self._on_save_project_as))
            self.log_panel.log(tr("Save failed: {0}", reason(exc)), "error")
            return False
        self.message_bar.settle("save")
        self._project_path = path
        self._set_dirty(False)
        self._push_recent(path)
        self.log_panel.log(tr("Project saved: {0}", path), "ok")
        self.statusBar().showMessage(tr("Project saved: {0}", path))
        return True

    def _load_project(self, path: str):
        from project_io import load_project
        import os
        if not os.path.exists(path):
            self.message_bar.tell(
                "error", tr("The project was not opened, {0} does not exist any "
                   "more. It may have been moved or renamed.", path), key="open",
                action=(tr("Open another…"), self._on_open_project))
            return
        try:
            st = load_project(path)
        except Exception as exc:
            self.message_bar.tell(
                "error", tr("{0} could not be opened. {1}", path, reason(exc)), key="open",
                action=(tr("Open another…"), self._on_open_project))
            self.log_panel.log(tr("Open failed: {0}", reason(exc)), "error")
            return

        self._start_over()
        self._settings        = st["settings"]
        self._work_epsg       = st["work_epsg"]
        self._level           = st["level"]
        self._tracks          = st["tracks"]
        self._selected_tracks = st["selected_tracks"]
        self._xy_list         = st["xy_list"]
        self._chainages_list  = st["chainages_list"]
        self._pi_model        = st["pi_model"]
        self._elements        = st["elements"]
        self._stations        = st["stations"]
        self._profile         = st.get("profile")
        self._project_path    = path
        self.statusBar().set_crs(self._work_epsg)
        if st.get("version_warning"):
            self.log_panel.log(st["version_warning"], "warn")
        self._refine_baseline = self._make_baseline(self._pi_model)

        # Repopulate the steps that own UI state
        self.step2.populate(self._tracks)
        self.map_widget.show_tracks(self._tracks)
        if not self._elements and self._tracks:
            # No alignment to draw at all — the map shows only the raw OSM
            # tracks (non-interactive, no per-element click/hover), which
            # reads exactly like "everything is a plain red line and nothing
            # is clickable" if this goes unnoticed. Surface it loudly rather
            # than silently falling back to that.
            self.log_panel.log(
                tr("This project has no alignment elements to display "
                   "(no vertex model in the file, or it rebuilt to nothing) — only "
                   "the raw OSM track is shown, and it isn't interactive. Re-run "
                   "Candidates for this section to rebuild the alignment."), "warn")
        if self._elements:
            self.element_table.prepare(
                self._pi_model, self._elements,
                check_interval=self._settings.get("check_interval", 5.0),
                limit=self._limit())
            self.step5_design.bind(self._pi_model)
            self.step5_design.set_elements(self._elements)
            self._render_elements_on_map(self._elements)
            self._fly_once_laid_out()
            self._show_pi_overlay(self._pi_model)
            if self._pi_model is None:
                # Level 1 (raw) — no PI model to read live stats from; the
                # metrics chip needs a one-off pass against the OSM baseline.
                from geometry.candidates import evaluate_candidate
                xy        = self._xy_list[0]        if self._xy_list        else None
                chainages = self._chainages_list[0] if self._chainages_list else None
                self._level1_metrics = evaluate_candidate(
                    self._elements, xy, chainages,
                    self._settings.get("check_interval", 5.0))
            self._update_metrics_chip()
        # Always: the Sp rule settings are restored even without stations.
        # set_stations announces the list (→ _on_stations_changed).
        self.step6_stations.set_stations(self._stations,
                                         rules=st.get("station_rules"))
        self._mark_stale()
        self._outdated.clear()      # what the file holds belongs together
        self._set_dirty(False)
        self._push_recent(path)
        n_pi = len(self._pi_model.pis) if self._pi_model else 0
        self.log_panel.log(
            tr("Project opened: {0} — {1}, "
               "{2} elements, {3} vertices, "
               "{4}.",
               path, nf.count(len(self._tracks), 'track', 'tracks'), len(self._elements), n_pi, nf.count(len(self._stations), 'station', 'stations')), "ok")
        step = st.get("step", S_DESIGN)
        if step not in self._step_reasons():
            self._goto_step(step)
        else:
            self._goto_step(S_DESIGN if self._elements else S_FIND)

    def _build_layout(self):
        central = QWidget()
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self._central_layout = outer      # _build_ribbon puts the ribbon on top

        self.setStatusBar(StatusBar())
        self._metrics_chip = MetricsChip()
        self.statusBar().insertPermanentWidget(0, self._metrics_chip)

        self.sidebar = StepSidebar()
        self.sidebar.setFixedWidth(COLUMN_WIDTH)
        line = QFrame()
        line.setProperty("ribbonSeparator", True)
        line.setFixedWidth(1)

        # The map, under it the stations table (Step 6 only, its columns do
        # not fit into the form of the step) and the log when it is wanted.
        self.map_widget = MapWidget()
        self.map_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.map_widget.setMinimumSize(300, 160)
        self._detail_panel = QWidget()
        detail = QVBoxLayout(self._detail_panel)
        detail.setContentsMargins(0, 0, 0, 0)
        self._detail_panel.setVisible(False)
        self.log_panel = LogPanel()
        self.log_panel.setMinimumHeight(90)
        self._map_column = _make_splitter(
            Qt.Orientation.Vertical,
            [self.map_widget, self._detail_panel, self.log_panel],
            [5, 2, 1], [460, 220, 160])

        self.element_table = ElementTableDock()
        self.stack = QStackedWidget()
        self.stack.setObjectName("sidePanel")
        self.step1              = Step1Find()
        self.step2              = Step2Section()
        self.step3              = Step3Configure(defaults=self._prefs)
        self.step4_candidates   = Step4Candidates()
        self.step5_design       = Step5Design()          # step 5 in the UI
        self.step5_design.set_table(self.element_table)
        self.step6_stations     = Step6Stations()        # step 6 in the UI
        self.step6_crosssec     = Step6CrossSection()    # step 7 in the UI
        self.step8_vertical     = Step8Vertical()        # step 8 in the UI
        self.step7_export       = Step7Export()          # step 9 in the UI

        # In the order of the steps, S_FIND … S_EXPORT
        self._step_panels = [
            self.step1, self.step2, self.step3, self.step4_candidates,
            self.step5_design, self.step6_stations, self.step6_crosssec,
            self.step8_vertical, self.step7_export]
        for panel in self._step_panels:
            self.stack.addWidget(panel)
        detail.addWidget(self.step6_stations.table_panel())

        self._side_splitter = _make_splitter(
            Qt.Orientation.Horizontal, [self._map_column, self.stack],
            [1, 0], [800, FORM_WIDTH])
        self._side_width = TABLE_WIDTH    # of the element table, the user can drag it

        body = QWidget()
        h = QHBoxLayout(body)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        h.addWidget(self.sidebar)
        h.addWidget(line)
        h.addWidget(self._side_splitter, 1)

        # Along the whole width: the strip, or the profile in its own step
        self.line_strip = LineStrip()
        self.profile_canvas = ProfileCanvas()
        self._strip_stack = QStackedWidget()
        self._strip_stack.addWidget(self.line_strip)
        self._strip_stack.addWidget(self.profile_canvas)
        self._strip_heights: dict = {}
        self._main_splitter = _make_splitter(
            Qt.Orientation.Vertical, [body, self._strip_stack],
            [1, 0], [560, DEFAULT_HEIGHT])
        self._strip_stack.setVisible(False)
        # Above the work: what was refused, what failed, what is out of date
        self.message_bar = MessageBar()
        outer.addWidget(self.message_bar)
        outer.addWidget(self._main_splitter, 1)

        self.statusBar().showMessage(
            tr("Search for a line, or zoom in and use In view."))

    def _form_width(self) -> int:
        """One width for all forms, so that the map keeps its place between
        the steps: the widest form decides, with room for a scroll bar."""
        needed = max(panel.minimumSizeHint().width()
                     for panel in self._step_panels
                     if panel is not self.step5_design)
        return max(FORM_WIDTH, needed + 2)

    def _apply_side_width(self, idx: int):
        """The forms have one width. The element table is wide and the user
        can drag it, that width is kept for the next visit."""
        if idx == S_DESIGN:
            if self.stack.minimumWidth() == TABLE_MIN_WIDTH:
                self._side_width = max(TABLE_MIN_WIDTH, self.stack.width())
            self.stack.setMinimumWidth(TABLE_MIN_WIDTH)
            self.stack.setMaximumWidth(16777215)
            width = self._side_width
        else:
            if self.stack.minimumWidth() == TABLE_MIN_WIDTH:
                self._side_width = self.stack.width()
            width = self._form_width()
            self.stack.setFixedWidth(width)
        whole = self._side_splitter.width()
        self._side_splitter.setSizes([max(1, whole - width - 1), width])

    # ------------------------------------------------------------------
    # Signal wiring
    # ------------------------------------------------------------------

    def _wire_signals(self):
        # Sidebar back-navigation
        self.sidebar.step_clicked.connect(self._on_step_clicked)

        # Map JS errors → status bar
        self.map_widget.js_error.connect(
            self.statusBar().showMessage
        )

        # Map bounds → "Lines in View" search
        self.step1.search_in_view_requested.connect(self._on_search_in_view)
        self.map_widget.bounds_ready.connect(self._on_map_bounds_ready)

        # Step 1 → fetch railway
        self.step1.railway_fetched.connect(self._on_railway_fetched)

        # Step 2 → highlight / fit / confirm / back / track editing
        self.step2.highlight_changed.connect(self._on_highlight_changed)
        self.step2.fit_to_tracks_requested.connect(self._on_fit_to_tracks)
        self.step2.section_confirmed.connect(self._on_section_confirmed)
        self.step2.back_requested.connect(lambda: self._goto_step(S_FIND))
        self.step2.log_message.connect(self.log_panel.log)
        self.step2.tracks_changed.connect(self._on_step2_tracks_changed)
        self.step2.split_pick_mode.connect(self._on_track_split_pick_mode)

        # Step 3 → config confirmed / back
        self.step3.config_confirmed.connect(self._on_config_confirmed)
        self.step3.back_requested.connect(lambda: self._goto_step(S_SELECT))

        # Step 4 (candidates) → map update + selection + hover emphasis + back
        self.step4_candidates.candidate_map_update.connect(self._on_candidate_map_update)
        self.step4_candidates.result_ready.connect(self.statusBar().showMessage)
        self.step4_candidates.candidate_selected.connect(self._on_candidate_selected)
        self.step4_candidates.candidate_hovered.connect(
            self.map_widget.emphasize_candidate)
        self.step4_candidates.back_requested.connect(self._on_candidates_back)

        # Step 5 (Refine & Consolidate) → done / back / model edits / highlight
        self.step5_design.design_done.connect(self._on_design_done)
        self.element_table.accept_requested.connect(self.step5_design.accept)
        self.step5_design.model_changed.connect(
            self._on_consolidation_model_changed)
        self.step5_design.log_message.connect(self.log_panel.log)
        # a consolidation row click is a fresh user selection → may pan
        self.step5_design.highlight_span.connect(
            lambda ids: self.map_widget.highlight_elements(ids, pan=True))
        self.step5_design.on_before_edit = self._history_push
        self.step5_design.on_edit_failed = self._edit_history.discard_last_push

        # Element table (bottom dock) → rebuilds + row selection + log
        self.element_table.rebuilt.connect(self._on_elements_rebuilt)
        self.element_table.preview_changed.connect(self._on_radius_spiral_preview)
        self.element_table.elements_selected.connect(self._on_element_rows_selected)
        self.element_table.log_message.connect(self.log_panel.log)
        self.element_table.selection_changed.connect(self._refresh_commands)
        self.element_table.check_count_changed.connect(
            self.statusBar().set_check_count)
        self.statusBar().check_clicked.connect(self._on_show_elements_to_check)
        self.log_panel.logged.connect(self.statusBar().show_logged)
        self.line_strip.chainage_picked.connect(self._on_chainage_picked)
        self.map_widget.base_map_menu_requested.connect(self._on_base_map_menu)
        self.element_table.on_before_edit = self._history_push
        self.element_table.on_edit_failed = self._edit_history.discard_last_push
        self.map_widget.split_point_clicked.connect(self._on_split_point_clicked)
        self.map_widget.pi_dragged.connect(self._on_pi_dragged)
        self.map_widget.pi_restore_requested.connect(self._on_pi_restore)
        self.map_widget.pi_drag_start.connect(self._on_pi_drag_start)
        self.map_widget.pi_drag_preview.connect(self._on_pi_drag_preview)
        self.map_widget.pi_add_preview.connect(self._on_pi_add_preview)
        self.map_widget.pi_added.connect(self._on_pi_added)
        # Map element click (Ctrl = toggle into multiselect) → table selection
        self.map_widget.element_clicked.connect(self.element_table.select_element)
        # Metrics chip click (Req 9a) → highlight + pan to the worst element,
        # same round trip a table-row click already does.
        self._metrics_chip.metric_clicked.connect(self._on_metric_clicked)

        # Step 6 (stations) → map markers / click mode / navigation
        self.step6_stations.stations_changed.connect(self._on_stations_changed)
        self.step6_stations.stations_edited.connect(lambda: self._set_dirty(True))
        # Vertical profile ↔ map hover link (Step 8)
        self.profile_canvas.hover_changed.connect(self._on_profile_hover)
        self.map_widget.alignment_hovered.connect(self._on_map_alignment_hover)
        self.step6_stations.map_click_mode.connect(self._on_station_pick_mode)
        self.step6_stations.stations_done.connect(self._on_stations_done)
        self.step6_stations.back_requested.connect(lambda: self._goto_step(S_DESIGN))
        self.map_widget.map_clicked.connect(self.step6_stations.on_map_clicked)

        self.step6_crosssec.back_requested.connect(lambda: self._goto_step(S_STATIONS))
        self.step6_crosssec.analysis_done.connect(self._on_analysis_done)
        self.step6_crosssec.cross_section_ready.connect(self._on_cross_section_ready)

        # Step 7 (export) → back
        self.step7_export.back_requested.connect(lambda: self._goto_step(S_VERTICAL))

        # Step 8 (Vertical Profile) → confirm / back / edits / pick mode
        self.step8_vertical.profile_confirmed.connect(self._on_profile_confirmed)
        self.step8_vertical.back_requested.connect(
            lambda: self._goto_step(S_CROSSSEC))
        self.step8_vertical.profile_changed.connect(self._on_profile_changed)
        self.step8_vertical.log_message.connect(self.log_panel.log)

        # Step 7 (export) → alignment display / fit / export / restart
        self.step7_export.osm_track_ready.connect(self._on_osm_track_ready)
        self.step7_export.alignment_ready.connect(self._on_alignment_ready)
        self.step7_export.alignment_segments_ready.connect(self._on_alignment_segments_ready)
        self.step7_export.log_message.connect(self.log_panel.log)
        self.step7_export.fit_to_alignment_requested.connect(self._on_fit_to_alignment)
        self.step7_export.export_finished.connect(self._on_export_finished)
        self.step7_export.start_over_requested.connect(self._start_over)

    # ------------------------------------------------------------------
    # System colour-scheme changes (dark ↔ light)
    # ------------------------------------------------------------------

    def _connect_scheme_changes(self):
        """Restyle whenever the theme changes, whoever triggered it.

        ThemeManager already listens to the OS colour-scheme signal and
        re-applies itself while the mode is "auto", so this only has to
        react to the result rather than duplicate the detection.
        """
        from gui.theme import manager
        manager().themeChanged.connect(self._on_theme_changed)

    def _on_theme_changed(self, mode: str = ""):
        """Fan the new tokens out to every widget that owns local styling."""
        from gui.theme import current_tokens, is_dark_active
        tokens = current_tokens()
        dark   = is_dark_active()

        # Cached QIcons hold pixmaps painted in the previous foreground
        # colour, so clear the factory first, then re-fetch every icon.
        icons.iconFactory.applyTheme()
        self._retint_action_icons()

        self.ribbon.applyTheme()
        self.message_bar.retheme()
        for w in (self.sidebar, self.element_table, self.profile_canvas,
                  self.line_strip, self.log_panel, self.map_widget):
            fn = getattr(w, "applyTheme", None)
            if fn is not None:
                fn(dark, tokens)
        for panel in self._step_panels:
            fn = getattr(panel, "applyTheme", None)
            if fn is not None:
                fn(dark, tokens)

    def _retint_action_icons(self):
        """Re-fetch every QAction icon from the refreshed factory."""
        for key, act in self._cmd.items():
            if self._cmd_icons.get(key):
                act.setIcon(icons.makeIcon(self._cmd_icons[key]))

    # ------------------------------------------------------------------
    # Step transitions
    # ------------------------------------------------------------------

    _STEP_TIPS = {
        S_FIND: (tr("Step 1 — Find line"), [
            tr("Search by line number, name or OSM relation ID,"),
            tr("or zoom the map and use 'In view'."),
        ]),
        S_SELECT: (tr("Step 2 — Select section"), [
            tr("Select the tracks that belong to your section;"),
            tr("click a row to highlight it on the map."),
        ]),
        S_CONFIG: (tr("Step 3 — Settings"), [
            tr("Max deviation = vertex extraction tolerance;"),
            tr("transition length applies to Level 3."),
        ]),
        S_CANDIDATES: (tr("Step 4 — Candidates"), [
            tr("Three levels are computed; point at a card to highlight"),
            tr("its line on the map, then select one."),
        ]),
        S_DESIGN: (tr("Step 5 — Edit alignment"), [
            tr("Edit the radius or the transition length in the table; the map updates live."),
            tr("Click an element in the table, on the map or in the strip to select it; Ctrl+click adds more."),
            tr("Select the first and the last straight, then 'Merge curves'."),
            tr("Short straights between curves offer 'Join curves' under the table."),
            tr("'Curve runs' replaces runs of same-direction curves joined by short straights"),
            tr("with one curve that has transition curves; most runs are merged already."),
            tr("'Redraw alignment' draws everything again after a map reload."),
        ]),
        S_STATIONS: (tr("Step 6 — Stations"), [
            tr("Auto-detect stations from OSM, place on map, or add rows."),
            tr("Municipality & population fills in where each stop lies (Sp rule)."),
            tr("COYPU's stops CSV is written next to the LandXML."),
        ]),
        S_CROSSSEC: (tr("Step 7 — Cross-sections"), [
            tr("Optional terrain cross-slope check at perpendicular offsets."),
        ]),
        S_VERTICAL: (tr("Step 8 — Vertical alignment"), [
            tr("'Sample terrain' reads the heights along the fitted axis."),
            tr("Pick a smoothing algorithm; the profile redraws as you tune it."),
            tr("The gradient limit always holds, steeper terrain becomes cut or fill."),
            tr("Add tunnel/bridge ranges to connect two points in a straight line."),
            tr("Drag to pan the profile, wheel to zoom, double-click to reset."),
        ]),
        S_EXPORT: (tr("Step 9 — Export"), [
            tr("Choose the coordinate system and the file; the preview shows the LandXML first."),
        ]),
    }

    # Steps that consume the alignment and must be refreshed after an edit
    _DOWNSTREAM = (S_STATIONS, S_CROSSSEC, S_VERTICAL, S_EXPORT)

    # ------------------------------------------------------------------
    # Prerequisites — steps suggest an order, they do not gate it
    # ------------------------------------------------------------------

    def _step_reasons(self) -> dict:
        """{step_index: why it is locked}. Absent key ⇒ available."""
        r = {}
        if not self._tracks:
            for i in (S_SELECT, S_CONFIG, S_CANDIDATES):
                r[i] = tr("Find and fetch a railway first (step 1).")
        elif not self._selected_tracks:
            for i in (S_CONFIG, S_CANDIDATES):
                r[i] = tr("Select at least one track (step 2).")
        elif not self._settings:
            r[S_CANDIDATES] = tr("Confirm the geometry settings (step 3).")
        if not self._elements:
            for i in (S_DESIGN,) + self._DOWNSTREAM:
                r[i] = tr("Select a candidate level first (step 4).")
        # Level 1 (raw OSM polyline) has no PI model — the step stays
        # available (read-only refine metrics), but Step5Design's own
        # Consolidate section self-disables (see prepare()/bind()).
        return r

    def _refresh_nav(self):
        reasons = self._step_reasons()
        available = {i for i in range(N_STEPS) if i not in reasons}
        suggested = None
        for i in range(self._current_step + 1, N_STEPS):
            if i in available:
                suggested = i
                break
        self.sidebar.set_states(available, self._step_results(), reasons)
        self._suggested_step = suggested
        in_edit_step = self._current_step == S_DESIGN
        can_undo = in_edit_step and self._edit_history.can_undo()
        can_redo = in_edit_step and self._edit_history.can_redo()
        self._cmd["back"].setEnabled(
            can_undo or self._current_step in self._toolbar_back_map)
        self._cmd["back"].setToolTip(
            tr("Undo: {0}", self._edit_history.peek_undo_label()) if can_undo
            else tr("Go to the previous step"))
        self._cmd["forward"].setEnabled(can_redo or suggested is not None)
        self._cmd["forward"].setToolTip(
            tr("Redo: {0}", self._edit_history.peek_redo_label()) if can_redo
            else tr("Go to the next suggested step"))
        self._refresh_commands()

    def _goto_step(self, idx: int):
        changed_step = idx != self._current_step
        # Refresh a downstream step from the current alignment if it went stale
        if idx in self._DOWNSTREAM and idx in self._stale:
            self._refresh_downstream(idx)
        # A sidebar jump can reach the vertical step without passing
        # through the forward path; it cannot show anything unbound.
        elif idx == S_VERTICAL and self._profile is None and self._elements:
            self._refresh_downstream(idx)
        # Cross-section overlays are only meaningful from their own step on;
        # navigating back must not leave thousands of stale sample runs
        # taxing every pan/zoom repaint.
        if idx < S_CROSSSEC and self._current_step >= S_CROSSSEC:
            self.map_widget.clear_cross_section()
        if self._current_step == S_CANDIDATES and idx > S_CANDIDATES:
            self.map_widget.clear_candidates()
        self._current_step = idx
        self.stack.setCurrentIndex(idx)
        self.sidebar.set_step(idx)
        self._detail_panel.setVisible(idx == S_STATIONS)
        self._apply_side_width(idx)
        self._show_strip_page()
        tab = self._STEP_TABS.get(idx)
        if tab and changed_step:
            self.ribbon.setCurrentPage(tab)
        if changed_step:
            self.message_bar.settle()
            self._show_old_heights(idx)
            self._deactivate_all_tools()   # also disarms map dragging/pick modes
            self._sync_profile_link(idx)
            self._ensure_interactive_alignment_shown(idx)
            self._clear_osm_relict_tracks(idx)
        tip = self._STEP_TIPS.get(idx)
        if tip:
            self.log_panel.log_step(tip[0], tip[1])
        self._refresh_nav()

    def _heights_are_old(self) -> bool:
        """The terrain was sampled along another alignment than this one."""
        from geometry.profile import geom_fingerprint
        p = self._profile
        return bool(self._elements and p is not None and p.has_samples
                    and geom_fingerprint(self._elements) != tuple(p.geom_fingerprint))

    def _show_old_heights(self, idx: int):
        """The terrain is sampled once and kept when the alignment changes
        (a new query takes minutes). Where the heights are used, say so."""
        if idx not in (S_VERTICAL, S_EXPORT) or not self._heights_are_old():
            self.message_bar.settle(OUTDATED)
        elif idx == S_VERTICAL:
            self.message_bar.tell(
                "outdated", tr("Out of date: the terrain was sampled before the "
                   "alignment changed, so the heights belong to the old line."),
                key=OUTDATED,
                action=(tr("Sample again"), self.step8_vertical.sample_terrain))
        else:
            self.message_bar.tell(
                "outdated", tr("Out of date: the vertical alignment was measured "
                   "before the alignment changed. The file would hold the old "
                   "heights."), key=OUTDATED,
                action=(tr("Vertical alignment"), lambda: self._goto_step(S_VERTICAL)))

    # ------------------------------------------------------------------
    # Vertical profile ↔ map hover link
    # ------------------------------------------------------------------

    def _get_chainage_lookup(self):
        """(s, lat, lon) along the current alignment, or None."""
        if not self._elements:
            return None
        if self._chainage_lookup is None or self._chainage_lookup_for is not self._elements:
            from geometry.profile import chainage_lookup
            try:
                self._chainage_lookup = chainage_lookup(self._elements, self._work_epsg)
            except Exception as exc:
                self._chainage_lookup = None
                self.log_panel.log(tr("Profile/map hover link unavailable: {0}", exc), "warn")
                return None
            self._chainage_lookup_for = self._elements
        return self._chainage_lookup

    def _sync_profile_link(self, idx: int):
        """Arm the map → profile hover direction in the Vertical Profile
        step only; leaving it removes the link and the dot."""
        if idx == S_VERTICAL:
            lookup = self._get_chainage_lookup()
            if lookup is not None and len(lookup[0]) > 1:
                self.map_widget.set_profile_link(*lookup)
                return
        self.map_widget.clear_profile_link()

    def _on_profile_hover(self, s: float):
        """Profile → map: the dot follows the station under the profile
        cursor and disappears when the cursor leaves the profile."""
        from geometry.profile import latlon_at_s
        ll = None
        if self._current_step == S_VERTICAL and s >= 0:
            ll = latlon_at_s(self._get_chainage_lookup(), s)
        if ll is None:
            self.map_widget.clear_track_cursor()
        else:
            self.map_widget.set_track_cursor(*ll)

    def _on_map_alignment_hover(self, s: float):
        """Map → profile: the crosshair follows the station under the mouse
        while it is near the alignment (-1 clears it)."""
        if self._current_step == S_VERTICAL:
            self.profile_canvas.set_cursor_station(s)

    # ------------------------------------------------------------------
    # Strip along the line
    # ------------------------------------------------------------------

    def _strip_page(self, idx: int):
        """What stands under the map on step *idx*: the profile in its own
        step, otherwise the strip of the alignment once there is one. None
        leaves the room to the map."""
        if idx == S_VERTICAL:
            return self.profile_canvas
        return self.line_strip if self._elements else None

    def _show_strip_page(self, force: bool = False):
        page = self._strip_page(self._current_step)
        shown = (self._strip_stack.currentWidget()
                 if not self._strip_stack.isHidden() else None)
        if page is shown and not force:
            return
        if shown is not None and not force:
            self._strip_heights[shown] = self._strip_stack.height()
        self._strip_stack.setVisible(page is not None)
        if page is None:
            return
        self._strip_stack.setCurrentWidget(page)
        default = PROFILE_HEIGHT if page is self.profile_canvas else DEFAULT_HEIGHT
        whole = self._main_splitter.height()
        # In a low window the workflow and the map need the room more
        height = self._strip_heights.get(page) or min(default, max(150, whole * 3 // 10))
        # A pane that was hidden takes its size only after it is laid out
        QTimer.singleShot(0, self, lambda: self._main_splitter.setSizes(
            [max(1, whole - height - 1), height]))

    def _refresh_strip(self):
        """Hand the strip the alignment as it is now. Nothing is computed,
        the deviations are the ones the last rebuild measured."""
        model = self._pi_model
        self.line_strip.set_alignment(
            self._elements, getattr(model, "last_stats", None),
            getattr(model, "chainages_ref", None),
            self._limit() if self._elements else None)
        self._show_strip_page()

    def _limit(self) -> float:
        """Largest deviation the project allows [m]."""
        return float(self._settings.get("max_deviation", 1.0) or 1.0)

    def _on_chainage_picked(self, s: float):
        """A place on the line picked in the strip or typed in the header."""
        if not self._elements:
            self.statusBar().showMessage(tr("There is no alignment to go to yet."))
            return
        i = self.line_strip.element_at(s)
        self.line_strip.set_cursor(s)
        self.element_table.select_element(self._elements[i].get("element_id"))
        self._place_map_cursor()

    def _fly_once_laid_out(self):
        """Show the whole line after the panels around the map have taken
        their sizes, the page learns its new size a moment later."""
        QTimer.singleShot(200, self, self.map_widget.fly_to_alignment)

    def _move_cursor_to(self, element_ids: list):
        """Keep the cursor on the selected element: in its middle, unless it
        already stands somewhere on it."""
        wanted = set(element_ids)
        el = next((e for e in self._elements if e.get("element_id") in wanted), None)
        if el is None:
            return
        start, length = float(el.get("sta_start", 0.0)), float(el.get("length", 0.0))
        s = self.line_strip.cursor_chainage()
        if s is None or not start <= s <= start + length:
            self.line_strip.set_cursor(start + length / 2.0)
        self._place_map_cursor()

    def _place_map_cursor(self):
        """The dot on the map at the chainage of the cursor. In the vertical
        alignment the dot belongs to the profile."""
        s = self.line_strip.cursor_chainage()
        if s is None or self._current_step == S_VERTICAL or not self._elements:
            return
        from geometry.alignment import reconstruct_alignment_per_element
        from geometry.projection import projected_to_wgs84
        el = self._elements[self.line_strip.element_at(s)]
        length = max(1e-6, float(el.get("length", 0.0)))
        try:
            _el, pts = reconstruct_alignment_per_element(
                [el], sample_interval=max(1.0, length / 400.0))[0]
            part = (s - float(el.get("sta_start", 0.0))) / length
            k = round(min(1.0, max(0.0, part)) * (len(pts) - 1))
            lat, lon = projected_to_wgs84([tuple(pts[k][:2])], self._work_epsg)[0]
        except Exception as exc:
            self.log_panel.log(tr("The point cannot be shown on the map: {0}", exc), "warn")
            return
        self.map_widget.set_track_cursor(lat, lon)

    def _show_worst_point(self):
        """A warning sign on the map where the alignment is farthest from the
        OSM track, once it is over the limit."""
        import numpy as np
        from geometry.projection import projected_to_wgs84
        model = self._pi_model
        stats = getattr(model, "last_stats", None) or {}
        dist = np.asarray(stats.get("point_dist", ()), dtype=float)
        limit = self._limit()
        if (not len(dist) or len(dist) != len(model.xy_ref)
                or float(dist.max()) <= limit):
            self.map_widget.show_worst_point(None)
            return
        k = int(np.argmax(dist))
        latlon = projected_to_wgs84([tuple(model.xy_ref[k])], self._work_epsg)[0]
        self.map_widget.show_worst_point(
            latlon, tr("{0} m from the OSM track, "
                       "limit {1} m", nf.number(float(dist[k]), 2), nf.number(limit, 2)))

    def _on_show_elements_to_check(self):
        from .element_table import FILTER_CHECK
        self._goto_step(S_DESIGN)
        self.element_table.set_filter(FILTER_CHECK)

    # ------------------------------------------------------------------
    # Results of the steps, shown in the workflow
    # ------------------------------------------------------------------

    def _step_results(self) -> dict:
        """{step: (sign, what it gave)}"""
        wait, done = STATE_WAITING, STATE_DONE
        r = {S_FIND: (wait, tr("Not chosen yet")), S_SELECT: (wait, ""),
             S_CONFIG: (wait, ""), S_CANDIDATES: (wait, ""),
             S_DESIGN: (wait, ""), S_STATIONS: (wait, tr("No stations yet")),
             S_CROSSSEC: (wait, tr("Optional")),
             S_VERTICAL: (wait, tr("Not calculated yet")),
             S_EXPORT: (wait, tr("Not created yet"))}
        if self._tracks:
            r[S_FIND] = (done, self._line_name()
                         or nf.count(len(self._tracks), "track", "tracks"))
        if self._selected_tracks:
            points = sum(len(t.nodes) for t in self._selected_tracks)
            r[S_SELECT] = (done, nf.count(len(self._selected_tracks), "track", "tracks")
                           + ", " + nf.count(points, "point", "points"))
        if self._settings:
            r[S_CONFIG] = (done, tr("Deviation up to {0} m", nf.number(self._limit(), 2)))
        if self._elements:
            r[S_CANDIDATES] = (done, _LEVEL_NOTES.get(self._level, "Chosen"))
            text = nf.count(len(self._elements), "element", "elements")
            over = self.element_table.check_count()
            if over:
                text += tr(", {0} to check", nf.number(over))
            r[S_DESIGN] = (STATE_WARNING if over else done, text)
        if self._stations:
            r[S_STATIONS] = (done, nf.count(len(self._stations), "stop", "stations and stops"))
        if self._n_cross_sections:
            r[S_CROSSSEC] = (done, nf.count(self._n_cross_sections, "section", "sections"))
        pvis = getattr(self._profile, "pvis", None)
        if pvis:
            # pvis also holds the vertical curves, one beside each inner PVI
            n = (getattr(self._profile, "stats", None) or {}).get("n_pvi", 0)
            r[S_VERTICAL] = (done, nf.count(n, "PVI", "PVIs"))
        if self._export_path:
            import os
            r[S_EXPORT] = (done, os.path.basename(self._export_path))
        for i in self._outdated | ({S_VERTICAL} if self._heights_are_old() else set()):
            if r[i][0] == done:
                r[i] = (STATE_OUTDATED, tr("Out of date, ") + r[i][1])
        return r

    # Steps whose map view is expected to show the interactive per-element
    # alignment (hover/click/highlight bindings) rather than tracks/
    # candidates/nothing.
    _ALIGNMENT_STEPS = (S_DESIGN, S_STATIONS, S_CROSSSEC, S_VERTICAL,
                        S_EXPORT)

    def _ensure_interactive_alignment_shown(self, idx: int):
        """Req 4, defense-in-depth: if navigation lands on a step that
        expects the interactive alignment view but the map is currently
        showing the non-interactive merged draw (or nothing at all) while
        `self._elements` says there SHOULD be something to show, re-render
        it. `MapWidget._js_aln_count` is 0 after the non-interactive
        `show_alignment`/`clear_alignment` path and None before anything is
        ever drawn; it's the element count after the interactive
        `show_alignment_segmented`/`update_alignment_segmented` path — so a
        falsy value here alongside real elements means "should be
        interactive, isn't", not just "nothing to show yet"."""
        if idx not in self._ALIGNMENT_STEPS or not self._elements:
            return
        if getattr(self.map_widget, "_js_aln_count", None):
            return
        self._render_elements_on_map(self._elements)
        self._show_pi_overlay(self._pi_model)

    def _clear_osm_relict_tracks(self, idx: int):
        """The raw OSM track layer (`tracksPane`, opaque) is drawn once in Step 2 and nothing ever removed it on step
        advance — once the styled dashed OSM reference
        (`show_osm_reference`) takes over for editing, the track layer left
        underneath reads as an uncontrollable relict that the "Original
        appearance" popover can't touch (it only governs the dashed
        reference). Once an alignment is actually being designed, the raw
        tracks have served their purpose (Step 2's own view) — clear them
        and make sure the properly-styled reference is the one showing."""
        if idx not in self._ALIGNMENT_STEPS:
            return
        self.map_widget.clear_tracks()
        if self._selected_tracks:
            osm_ref = [[[lat, lon] for lat, lon in t.nodes]
                       for t in self._selected_tracks]
            if any(len(r) > 0 for r in osm_ref):
                self.map_widget.show_osm_reference(osm_ref)

    def _mark_stale(self):
        """The alignment changed — downstream steps must re-read it."""
        self._stale.update(self._DOWNSTREAM)
        self._outdated.update(self._DOWNSTREAM)
        self._chainage_lookup = None
        self._set_dirty(True)

    def closeEvent(self, event):
        if self._confirm_discard():
            event.accept()
        else:
            event.ignore()

    def _refresh_downstream(self, idx: int):
        """Re-prepare a stale downstream step from the current elements."""
        try:
            if idx == S_STATIONS:
                # Station chainages are re-snapped to the new geometry
                self.step6_stations.prepare(self._elements,
                                            self._selected_tracks, self._work_epsg,
                                            fallback_stops=self._osm_stop_nodes)
            elif idx == S_CROSSSEC:
                self.step6_crosssec.prepare(self._elements, self._work_epsg)
            elif idx == S_VERTICAL:
                self._prepare_vertical()
            elif idx == S_EXPORT:
                self._prepare_export()
            self._stale.discard(idx)
            self._outdated.discard(idx)
            self.log_panel.log(
                tr("Step {0} refreshed from the edited alignment "
                   "({1} elements).", idx + 1, len(self._elements)), "info")
        except Exception as exc:
            self.log_panel.log(tr("Could not refresh step {0}: {1}", idx + 1, exc), "warn")

    # ------------------------------------------------------------------
    # Step 2 map interactions
    # ------------------------------------------------------------------

    def _on_highlight_changed(self, idx: int):
        self.map_widget.highlight_track(idx)
        if idx < 0:
            self.statusBar().showMessage(tr("Track highlight reset — all tracks shown."))
        elif idx < len(self._tracks):
            self.statusBar().showMessage(
                tr("Highlighted track {0}: {1}", idx + 1, self._tracks[idx].name)
            )

    def _on_fit_to_tracks(self):
        if self._tracks:
            self.map_widget.fly_to_tracks()
            self.statusBar().showMessage(
                tr("Zooming map to {0}.", nf.count(len(self._tracks), 'track', 'tracks'))
            )
        else:
            self.statusBar().showMessage(tr("No tracks loaded yet."))

    # ------------------------------------------------------------------
    # Step 6 map interactions
    # ------------------------------------------------------------------

    def _on_osm_track_ready(self, alignments: list):
        """Show the raw OSM polyline as a dashed cyan reference while fitting runs."""
        if alignments and any(len(a) > 0 for a in alignments):
            self.map_widget.show_osm_reference(alignments)
            self.statusBar().showMessage(
                tr("OSM reference drawn (dashed line). Fitting geometry…")
            )

    def _on_alignment_ready(self, alignments: list):
        """Export finished — redraw the alignment.

        Req 4 fix: this used to unconditionally call `show_alignment(...)`
        — the merged, non-interactive draw (no hover/click/highlight
        bindings at all, `map.html`'s `showAlignment`) — and rely on the
        worker's OWN, separately-recomputed `alignment_segments_ready`
        signal to supersede it with the interactive per-element view. That
        signal only fires `if per_element_segments` (`worker.py`), built
        inside a bare `except Exception: pass` — any hiccup there left the
        map permanently non-interactive after export, silently, with no
        error anywhere. `self._elements` is the SAME element list the
        export just wrote to disk (App owns it — CLAUDE.md), so route
        through the one interactive render path every other step already
        uses instead of trusting a second, fragile recomputation.
        """
        if self._elements:
            self._render_elements_on_map(self._elements, fit_view=True)
            self.statusBar().showMessage(
                tr("Export complete — alignment shown on map "
                   "({0} elements). Hover any segment for "
                   "parameters.", len(self._elements)))
            return
        if not alignments or not any(len(a) > 0 for a in alignments):
            self.statusBar().showMessage(
                tr("Export finished but alignment contains no points — "
                   "nothing drawn on map.")
            )
            return
        # No working element list at all (shouldn't normally happen — export
        # requires a selected candidate) — fall back to the old merged draw.
        self.map_widget.show_alignment(alignments)
        total_pts = sum(len(a) for a in alignments)
        self.statusBar().showMessage(
            tr("Both overlays ready — solid: fitted LandXML ({0} pts)  "
               "dashed: OSM reference  ({1}).",
               total_pts, nf.count(len(alignments), 'track', 'tracks'))
        )

    def _on_alignment_segments_ready(self, segments: list):
        """Per-element coloured rendering after final export.

        `_on_alignment_ready` above already draws the interactive view from
        `self._elements` when one exists — this only still draws when it
        didn't (the same rare fallback case), so the two signals never
        race/redraw over each other."""
        if self._elements:
            return
        if not segments:
            return
        self.map_widget.show_alignment_segmented(segments)
        n_line   = sum(1 for s in segments if s.get("type") == "Line")
        n_arc    = sum(1 for s in segments if s.get("type") == "Arc")
        n_spiral = sum(1 for s in segments if s.get("type") == "Spiral")
        self.statusBar().showMessage(
            tr("Per-element view drawn — {0} straights · {1} circular curves · "
               "{2} transition curves. Hover any segment for parameters.",
               n_line, n_arc, n_spiral)
        )

    def _on_fit_to_alignment(self):
        self.map_widget.fly_to_alignment()
        self.statusBar().showMessage(tr("Zooming map to exported alignment."))

    # ------------------------------------------------------------------
    # "Lines in View" search
    # ------------------------------------------------------------------

    def _on_search_in_view(self):
        """Step 1 requested a search — ask the map for its current bounds."""
        self.step1.set_view_search_busy(True)
        self.message_bar.settle("search")
        self.map_widget.request_bounds()

    def _on_map_bounds_ready(self, s: float, w: float, n: float, e: float):
        """Map returned its bounds; run 'In view' search."""
        # ── Overpass "Lines in View" search ──────────────────────────
        center_lat = (s + n) / 2.0
        lat_km = (n - s) * 111.0
        lon_km = (e - w) * 111.0 * math.cos(math.radians(center_lat))

        if lat_km > _MAX_VIEW_KM or lon_km > _MAX_VIEW_KM:
            self.step1.set_view_search_busy(False)
            self.step1.show_view_results(
                [],
                status=(
                    tr("View too large ({0} × {1} km). "
                       "Zoom in to ≤ {2} km and try again.",
                       nf.number(lat_km, 0), nf.number(lon_km, 0), nf.number(_MAX_VIEW_KM, 0))
                ),
            )
            self.statusBar().showMessage(
                tr("View too large for 'In view' search — zoom in more.")
            )
            return

        self.statusBar().showMessage(
            tr("Searching railway lines in {0} × {1} km view…",
               nf.number(lat_km, 1), nf.number(lon_km, 1))
        )

        from gui.worker import SearchWorker
        worker = SearchWorker("bbox", (s, w, n, e), self)
        worker.results_ready.connect(self._on_view_results_ready)
        worker.failed.connect(self._on_view_search_failed)
        worker.finished.connect(lambda: self.step1.set_view_search_busy(False))
        worker.finished.connect(
            lambda: self._bbox_workers.remove(worker)
            if worker in self._bbox_workers else None
        )
        self._bbox_workers.append(worker)
        worker.start()

    def _on_view_results_ready(self, results: list):
        n = len(results)
        status = tr("{0} found in this view.", nf.count(n, 'railway line', 'railway lines'))
        self.step1.show_view_results(results, status)
        self._goto_step(S_FIND)
        self.statusBar().showMessage(status + tr(" Click a result to load it."))

    def _on_view_search_failed(self, error: str):
        summary = (error.splitlines() or [""])[0]   # detail lines → log
        self.step1.show_view_results([], status=tr("The search did not finish."))
        self.message_bar.tell(
            "error", tr("The search in the view failed. {0}", error), key="search",
            action=(tr("Try again"), self._on_search_in_view))
        self.statusBar().showMessage(tr("Lines-in-View search failed: {0}", summary))
        self.log_panel.log(tr("Lines-in-View search failed: {0}", error), "warn")

    # ------------------------------------------------------------------
    # Railway loaded
    # ------------------------------------------------------------------

    def _on_railway_fetched(self, overpass_data, relation_info: dict):
        from osm.parser import parse_tracks
        from osm.query import stops_from_elements
        try:
            self._tracks = parse_tracks(overpass_data)
            self._osm_stop_nodes = stops_from_elements(
                overpass_data.get("elements", []))
        except Exception as exc:
            self.message_bar.tell(
                "error", tr("The tracks of this line could not be read. {0}", reason(exc)),
                key="fetch")
            self.statusBar().showMessage(tr("Parse error: {0}", exc))
            return

        if not self._tracks:
            self.message_bar.tell(
                "warning", tr("This relation holds no continuous track. It may "
                   "have no ways, or they do not follow each other. Choose "
                   "another line."))
            self.statusBar().showMessage(tr("No tracks found in relation."))
            return

        self.map_widget.clear_alignment()
        self.map_widget.show_tracks(self._tracks)
        self.step2.populate(self._tracks)
        n = len(self._tracks)
        name = relation_info.get("name", "")
        self.statusBar().showMessage(
            tr("{0}: {1} on the map. "
               "Select the tracks to use.", name, nf.count(n, 'track', 'tracks'))
        )
        self._goto_step(S_SELECT)

    # ------------------------------------------------------------------
    # Section confirmed
    # ------------------------------------------------------------------

    def _on_section_confirmed(self, selected_tracks: list):
        self._selected_tracks = selected_tracks
        self.statusBar().showMessage(
            tr("{0} selected. Now set the values for the alignment.",
               nf.count(len(selected_tracks), 'track', 'tracks'))
        )
        self._goto_step(S_CONFIG)

    # ------------------------------------------------------------------
    # Config confirmed → project coordinates + launch candidate worker
    # ------------------------------------------------------------------

    def _on_config_confirmed(self, settings: dict):
        from geometry.projection import wgs84_to_projected, auto_utm_epsg
        from geometry.curvature import compute_chainages
        import numpy as np

        self._settings = settings

        # Internal working CRS is always auto-UTM (metric, undistorted).
        # The user chooses the output CRS in Step 6 just before exporting.
        work_epsg = auto_utm_epsg(self._selected_tracks[0].nodes)
        self._work_epsg = work_epsg
        self.statusBar().set_crs(work_epsg)

        xy_list        = []
        chainages_list = []

        for track in self._selected_tracks:
            xy = np.array(wgs84_to_projected(track.nodes, work_epsg))
            xy_list.append(xy)
            chainages_list.append(compute_chainages(xy))

        self._xy_list        = xy_list
        self._chainages_list = chainages_list

        self.map_widget.clear_candidates()
        self.map_widget.clear_alignment()

        # Show dashed cyan OSM reference immediately so it's visible during
        # candidate generation (Step 4) and not just after export.
        osm_ref = [[[lat, lon] for lat, lon in t.nodes]
                   for t in self._selected_tracks]
        if any(len(r) > 0 for r in osm_ref):
            self.map_widget.show_osm_reference(osm_ref)

        self.step4_candidates.prepare(
            self._selected_tracks, settings, xy_list, chainages_list, work_epsg
        )
        self.statusBar().showMessage(
            tr("Calculating the candidates. The map can be moved meanwhile.")
        )
        self._goto_step(S_CANDIDATES)

    # ------------------------------------------------------------------
    # Candidate map overlay update
    # ------------------------------------------------------------------

    def _on_candidate_map_update(self, candidates: list):
        """Called each time a candidate algorithm completes — update map overlays."""
        payload = [
            {
                "nodes": [[lat, lon] for lat, lon in c.geo_wgs84],
                "color": c.color_hex,
                "label": c.label,
                "algo":  c.algorithm_id,
            }
            for c in candidates
            if c.geo_wgs84
        ]
        self.map_widget.show_candidates(payload)

    # ------------------------------------------------------------------
    # Candidate selected → go to Step 5
    # ------------------------------------------------------------------

    def _on_candidate_selected(self, candidate):
        self._selected_candidate = candidate
        # App takes ownership of the working alignment: the PI model chosen
        # here is the one Refine AND Consolidate edit for the rest of the
        # session, so edits stay possible after any later step.
        self._pi_model = getattr(candidate, "pi_model", None)
        self._elements = list(getattr(candidate, "elements", []) or [])
        self._level    = getattr(candidate, "algorithm_id", "")
        # Level 1 (raw OSM polyline) has no PI model — its metrics never
        # change post-selection, so cache the candidate's own numbers
        # (already computed at generation time) for the metrics chip
        # instead of re-running a fresh deviation pass on every refresh.
        self._level1_metrics = None if self._pi_model is not None else {
            "max_deviation":        getattr(candidate, "max_deviation", 0.0),
            "rmse":                 getattr(candidate, "rmse", 0.0),
            "mean_deviation":       getattr(candidate, "mean_deviation", 0.0),
            "n_elements":           len(self._elements),
            "max_heading_jump_deg": getattr(candidate, "max_heading_jump_deg", 0.0),
        }
        self._edit_history.clear()   # fresh working alignment — no prior edits to undo
        self._refine_baseline = self._make_baseline(self._pi_model)
        self._mark_stale()
        # Clear candidate overlays; Step 5 will show the chosen one as
        # per-element coloured alignment with hover tooltips.
        self.map_widget.clear_candidates()
        xy        = self._xy_list[0]        if self._xy_list        else None
        chainages = self._chainages_list[0] if self._chainages_list else None
        self.step5_design.prepare(
            candidate, self._pi_model, xy, chainages, self._settings)

        # One draw only: the per-element coloured polylines when available,
        # else the merged red fallback. (Drawing both used to trigger two
        # full layer builds and two competing 0.8 s flyToBounds animations —
        # a visible red-then-coloured flash on every candidate selection.)
        merged   = getattr(candidate, "geo_wgs84", None)
        segments = getattr(candidate, "geo_segments_wgs84", None) or []
        n_line   = sum(1 for s in segments if s.get("type") == "Line")
        n_arc    = sum(1 for s in segments if s.get("type") == "Arc")
        n_spiral = sum(1 for s in segments if s.get("type") == "Spiral")
        print(f"[App] candidate '{getattr(candidate, 'label', '?')}' selected: "
              f"{len(segments)} segments ({n_line} straights, {n_arc} circular curves, {n_spiral} transition curves); "
              f"merged_pts={len(merged) if merged else 0}")
        if segments:
            self.map_widget.show_alignment_segmented(segments, fit_view=False)
        elif merged:
            self.map_widget.show_alignment([[list(pt) for pt in merged]])

        # Element table dock (editable when the candidate carries a PI model)
        self.element_table.prepare(
            self._pi_model, self._elements,
            check_interval=self._settings.get("check_interval", 5.0),
            limit=self._limit(),
        )
        self._show_pi_overlay(self._pi_model)
        self._update_metrics_chip()

        self.statusBar().showMessage(
            tr("{0} straights, {1} circular curves and "
               "{2} transition curves. Point at one to see its values.",
               n_line, n_arc, n_spiral)
        )
        self._goto_step(S_DESIGN)
        self._fly_once_laid_out()

    def _on_candidates_back(self):
        """Go back from Candidates to Configure — clear overlays."""
        self.map_widget.clear_candidates()
        self.map_widget.clear_alignment()
        self.map_widget.clear_osm_reference()
        self._goto_step(S_CONFIG)

    def _update_metrics_chip(self, metrics: dict | None = None):
        """Single funnel refreshing the persistent deviation-metrics chip —
        call after anything that changes `self._pi_model`/`self._elements`.
        Cheap: reuses whatever stats the triggering rebuild already
        computed (or the cached Level-1 metrics), never a fresh pass.

        `metrics`, when given, is the dict the caller's own rebuild already
        computed (e.g. element_table's `rebuilt` signal) — reuse it instead
        of recomputing via `metrics_from_stats`, which used to run a second,
        redundant O(N_elements) heading-jump scan on every single edit."""
        self._refresh_strip()
        self._show_worst_point()
        chip = self._metrics_chip
        if not self._prefs["show_deviations"]:
            chip.clear()
            return
        if self._pi_model is not None:
            if metrics is None:
                from geometry.candidates import metrics_from_stats
                metrics = metrics_from_stats(
                    getattr(self._pi_model, "last_stats", {}) or {}, self._elements)
            xy_ref = getattr(self._pi_model, "xy_ref", None)
            n_points = len(xy_ref) if xy_ref is not None else 0
            chip.set_metrics(metrics, n_points=n_points, level=self._level,
                             limit=self._limit())
        elif self._elements and self._level1_metrics is not None:
            chip.set_metrics(self._level1_metrics, level=self._level)
        else:
            chip.clear()

    def _on_metric_clicked(self, element_id: str):
        """Metrics chip clicked (Req 9a) — highlight + select the worst-
        deviation element, same round trip a table-row click already does
        (`highlightElements` pans to it automatically when off-screen)."""
        self.map_widget.highlight_elements([element_id], pan=True)
        self.element_table.select_element(element_id)

    def _sample_segments(self, elements: list, interval: float,
                         color_mode: str = "type") -> list | None:
        """Sample + batch-project `elements` into the JS segment payload
        shape ({type, params, points}, one dict per element). None on any
        failure — the caller decides the fallback.

        `color_mode="deviation"` (Req 9b) additionally stamps a `"color"`
        per segment from that element's `_max_dev` — map.html's
        `_addSegmentLayer` prefers `seg.color` over the type-based lookup
        when present, so hover/click/highlight are completely unaffected."""
        from geometry.alignment import reconstruct_alignment_per_element
        from geometry.projection import projected_to_wgs84
        try:
            from gui.worker import _serialise_element_params
            per_el = reconstruct_alignment_per_element(
                elements, sample_interval=interval)
            # One batched projection for ALL samples (was one call per
            # element → hundreds of transformer builds per refresh).
            flat: list = []
            spans: list = []
            for el, pts in per_el:
                spans.append((el, len(flat), len(pts)))
                flat.extend(pts)
            wgs_all = projected_to_wgs84(flat, self._work_epsg) if flat else []
            threshold = float(self._settings.get("max_deviation", 1.0) or 1.0)
            payload = []
            for el, off, n in spans:
                if not n:
                    continue
                seg = {
                    "type":   el.get("type", "Line"),
                    "params": _serialise_element_params(el),
                    "points": [list(p) for p in wgs_all[off:off + n]],
                }
                if color_mode == "deviation":
                    from gui.palette import deviation_color
                    seg["color"] = deviation_color(
                        float(el.get("_max_dev", 0.0) or 0.0), threshold)
                payload.append(seg)
            return payload
        except Exception as exc:
            # Was silent — degraded the ENTIRE map to a non-interactive
            # merged redraw (see _render_elements_on_map's fallback) with no
            # trace of why. The load path and every edit-driven refresh
            # (splits included) go through this every time, unlike the
            # fresh-wizard path which draws a pre-baked payload instead —
            # so a real failure here needs to be visible, not swallowed.
            self.log_panel.log(
                tr("Map: per-element sampling failed ({0}) — falling back "
                   "to a plain merged redraw (no hover/click on the map until "
                   "the next successful refresh).", exc), "warn")
            return None

    def _render_elements_on_map(self, elements: list, fit_view: bool = False,
                                splice: dict | None = None,
                                color_mode: str | None = None):
        """Render an element chain as the segmented alignment overlay.

        fit_view=False (default) keeps the user's current zoom/pan — used
        for edit-driven rebuilds from the element table. `splice` (from
        `model.last_splice` after a `rebuild_pi_span` edit) lets a localized
        change ship only the affected element span to the map — sampling,
        projecting and serializing the WHOLE alignment on every PI drag or
        radius keystroke was the single largest per-edit map cost on long
        corridors, even though the JS side only ever kept the diffed layers.

        `color_mode` (Req 9b): None reuses whatever mode the map prefs say
        (`self._prefs["map_color_mode"]`, "type" or "deviation") — pass it
        explicitly only to override that for one call."""
        from geometry.alignment import reconstruct_alignment_projected
        from geometry.projection import projected_to_wgs84

        if not elements:
            return
        if color_mode is None:
            color_mode = self._prefs.get("map_color_mode", "type")
        try:
            total_len = sum(float(e.get("length", 0.0)) for e in elements)
            # Sample density scales with length: 2 m on short sections, up
            # to 20 m on very long ones — keeps the JSON payload and the
            # Leaflet layer work bounded on 50 km+ alignments.
            interval = min(20.0, max(2.0, total_len / 4000.0))

            if splice is not None and not fit_view:
                start, removed, added = (
                    splice["start"], splice["removed"], splice["added"])
                changed_segments = self._sample_segments(
                    elements[start:start + added], interval, color_mode)
                if changed_segments is not None:
                    from gui.worker import _serialise_element_params
                    # Elements before `start` are untouched by this edit —
                    # no station/id shift, nothing to retarget — so only
                    # [start:] needs sending; that used to be the WHOLE
                    # alignment on every single edit regardless of where
                    # in a long corridor the edit happened.
                    metas = [{"type": el.get("type", "Line"),
                              "params": _serialise_element_params(el)}
                             for el in elements[start:]]
                    if color_mode == "deviation":
                        from gui.palette import deviation_color
                        threshold = float(
                            self._settings.get("max_deviation", 1.0) or 1.0)
                        for meta, el in zip(metas, elements[start:]):
                            meta["color"] = deviation_color(
                                float(el.get("_max_dev", 0.0) or 0.0), threshold)
                    if self.map_widget.patch_alignment_segmented(
                            start, removed, changed_segments, metas):
                        return
                    # bookkeeping mismatch — fall through to a full redraw

            segments_payload = self._sample_segments(elements, interval, color_mode)
            if segments_payload:
                if fit_view:
                    self.map_widget.show_alignment_segmented(segments_payload, True)
                else:
                    # edit-driven refresh: diff-update keeps unchanged layers
                    self.map_widget.update_alignment_segmented(segments_payload)
            else:
                geo_xy     = reconstruct_alignment_projected(elements, sample_interval=5.0)
                geo_latlon = projected_to_wgs84(geo_xy, self._work_epsg)
                # _sample_segments already logged why — draw muted/thin so
                # this unplanned fallback never buries the OSM reference
                # layer the way the bold "selected" export-preview look
                # would (that look stays reserved for its two deliberate
                # call sites: candidate selection and export-ready).
                self.map_widget.show_alignment(
                    [[[lat, lon] for lat, lon in geo_latlon]], style="degraded")
        except Exception as exc:
            self.statusBar().showMessage(tr("Map update failed: {0}", exc))

    def _show_pi_overlay(self, pi_model, moved_only: int | None = None,
                         tangents_only: bool = False):
        """Draw PI markers + dashed virtual tangent stubs for the model, and
        the whole tangent polygon (Edit mode draws it with its "add a PI"
        ghost handles).

        moved_only=k: only PI k's position changed (a drag/restore) and no
        PI was added/removed/reindexed — patch just that marker, the δ of it
        and its neighbours, the tangent stubs and the polygon in place
        instead of tearing down and rebuilding every marker on the map
        (which also made the dragged marker itself visibly snap).

        tangents_only: an add gesture is in progress — the PIs were just
        renumbered under markers that still carry the old ids, so patch
        only the stubs + polygon; the release redraws everything."""
        from geometry.projection import projected_to_wgs84
        if pi_model is None or len(getattr(pi_model, "V", [])) < 3:
            self.map_widget.clear_pi_overlay()
            return
        try:
            import math as _m
            omitted = {p.index for p in pi_model.pis if p.omitted}
            defl    = {p.index: p.deflection for p in pi_model.pis}
            stubs   = list(getattr(pi_model, "tangent_stubs", []))

            # Collect every point first, then project ALL of them in one call
            # (was one call per PI *and* one per stub): every polygon vertex
            # (PIs + the two endpoints), then three points per stub.
            m = len(pi_model.V)
            flat = [(float(pi_model.V[k, 0]), float(pi_model.V[k, 1]))
                    for k in range(m)]
            for stub in stubs:
                tc, pixy, ct = stub["tc"], stub["pi_xy"], stub["ct"]
                flat.extend([(tc[0], tc[1]), (pixy[0], pixy[1]), (ct[0], ct[1])])
            wgs = projected_to_wgs84(flat, self._work_epsg) if flat else []

            polygon = [[wgs[k][0], wgs[k][1]] for k in range(m)]
            pi_pts = [
                {"id": k, "latlon": polygon[k],
                 "omitted": k in omitted,
                 "defl_deg": _m.degrees(defl.get(k, 0.0))}
                for k in range(1, m - 1)
            ]
            tangents = []
            base = m
            for j in range(len(stubs)):
                a, b, c = wgs[base + 3 * j], wgs[base + 3 * j + 1], wgs[base + 3 * j + 2]
                tangents.append({"from": list(a), "to": list(b)})
                tangents.append({"from": list(b), "to": list(c)})
            payload = {"pis": pi_pts, "tangents": tangents, "polygon": polygon}

            if tangents_only:
                self.map_widget.update_pi_tangents(tangents, polygon)
                return
            if (moved_only is not None
                    and getattr(self.map_widget, "_last_pi_overlay", None) is not None):
                moved = next((p for p in pi_pts if p["id"] == moved_only), None)
                if moved is not None:
                    self.map_widget.move_pi_marker(moved_only, moved["latlon"])
                    self.map_widget.set_pi_deflections(
                        [{"id": p["id"], "defl_deg": p["defl_deg"]}
                         for p in pi_pts
                         if abs(p["id"] - moved_only) <= 1])
                    self.map_widget.update_pi_tangents(tangents, polygon)
                    self.map_widget.sync_pi_overlay_cache(payload)
                    return

            self.map_widget.show_pi_overlay(payload)
        except Exception as exc:
            self.statusBar().showMessage(tr("Vertex overlay failed: {0}", exc))

    def _on_elements_rebuilt(self, elements: list, metrics: dict,
                             splice: dict | None = None):
        """Element table edited → refresh Step 5, map, PI overlay and log.

        `splice` is `model.last_splice` from the edit that just ran
        (element_table._rebuild always emits it) — a value edit, omit,
        merge, split, delete, trim or undo-merge all route through
        `rebuild_pi_span` internally, so it correctly describes exactly
        this one change."""
        # App owns the alignment; any edit invalidates the downstream steps,
        # which re-read it when the user next opens them.
        self._elements = list(elements)
        self.message_bar.settle()
        self._mark_stale()
        self._refresh_nav()
        self.step5_design.set_elements(elements)
        self._render_elements_on_map(elements, splice=splice)
        self._show_pi_overlay(self.element_table._model)
        self._update_metrics_chip(metrics)
        n_spirals = sum(1 for e in elements if e.get("type") == "Spiral")
        msg = (tr("Alignment rebuilt — {0} elements "
                  "({1}), "
                  "largest deviation {2} m, "
                  "largest kink {3}°",
                  len(elements), nf.count(n_spirals, 'transition curve', 'transition curves'), nf.number(metrics.get('max_deviation', 0.0), 2), nf.number(metrics.get('max_heading_jump_deg', 0.0), 3)))
        self.statusBar().showMessage(msg)
        self.log_panel.log(msg, "ok")
        # Geometry notes from the rebuild (radius clamps, skipped curves, …)
        # — replay just the new tail, not the whole history every time.
        model = self.element_table._model
        new_notes, self._pi_log_replayed = _replay_tail(
            getattr(model, "log", None) or [], self._pi_log_replayed)
        for note in new_notes:
            self.log_panel.log(note.removeprefix("⚠ "),
                               "warn" if note.startswith("⚠") else "info")
        # The route statistics' C1 number should read ~0.000° (the solver
        # builds elements exactly C1 by construction) — a non-empty report
        # here means a genuine continuity break, not the old small-angle
        # measurement artifact, and is worth a specific warning.
        junctions = metrics.get("c1_junctions") or []
        if junctions:
            worst = max(junctions, key=lambda j: j["jump_deg"])
            self.log_panel.log(
                tr("Kink at {0}, largest "
                   "{1}° between {2} "
                   "{3} and {4} "
                   "{5}.",
                   nf.count(len(junctions), 'joint', 'joints'), nf.number(worst['jump_deg'], 3), palette.kind_name(worst['a_type']), worst.get('a_id') or '?', palette.kind_name(worst['b_type']), worst.get('b_id') or '?'), "warn")

    def _on_element_rows_selected(self, element_ids: list, pan: bool = True):
        # pan=False for the table's re-push after an edit: restoring the
        # glow must never drag the camera away from what is being edited.
        self.map_widget.highlight_elements(element_ids, pan=pan)
        self._move_cursor_to(element_ids)
        self._refresh_commands()

    def _on_step2_tracks_changed(self, tracks: list):
        """Step 2 split/merged/removed a track — the input data itself
        changed, so anything already fitted from the old tracks is invalid."""
        self._tracks = tracks
        # fit=False: a split/merge/remove edit must not throw away the
        # user's current zoom/pan mid-edit.
        self.map_widget.show_tracks(tracks, fit=False)
        if self._selected_tracks or self._elements:
            self.log_panel.log(
                tr("Tracks changed — re-select and confirm the section before "
                   "continuing (previous fit is now stale)."), "warn")
        self._selected_tracks = []
        self._settings = {}
        self._elements = []
        self._pi_model = None
        self._xy_list = []
        self._chainages_list = []
        self._edit_history.clear()
        self._set_dirty(True)
        self._refresh_nav()

    def _on_split_pick_mode(self, on: bool):
        # Refine's "split a Line" and Step 2's "split a track" share the
        # same JS click-mode/signal (the two are never armed at once — one
        # per step's own UI); this flag decides who the next click is for.
        if on:
            self._deactivate_all_tools(keep="split")
        self._split_pick_target = "line" if on else None
        self.map_widget.set_split_click_mode(on)
        if on:
            self.log_panel.log(
                tr("Split-pick mode armed — click a point on the map to "
                   "insert a vertex there."), "info")

    def _on_track_split_pick_mode(self, on: bool):
        if on:
            self._deactivate_all_tools(keep="split")
        self._split_pick_target = "track" if on else None
        self.map_widget.set_split_click_mode(on)

    def _on_station_pick_mode(self, on: bool):
        if on:
            self._deactivate_all_tools(keep="station")
        self.map_widget.set_station_click_mode(on)

    def _deactivate_all_tools(self, keep: str | None = None):
        """Force-disarm every modal map tool (Edit mode, split-pick — shared
        by Refine's "split a Line" and Step 2's "split a track" — and
        Stations' "place station") so switching steps, or arming one of
        these tools, never leaves another one stuck armed with its map
        click-mode flag still live (each tool's own `toggled` handler does
        the actual disarming once its button flips back to unchecked)."""
        if keep != "edit" and self._cmd["edit_mode"].isChecked():
            self._cmd["edit_mode"].setChecked(False)
        if keep != "split" and self._cmd["insert_pi"].isChecked():
            self._cmd["insert_pi"].setChecked(False)
        if keep != "split" and self.step2._split_track_btn.isChecked():
            self.step2._split_track_btn.setChecked(False)
        if keep != "station" and self.step6_stations._place_btn.isChecked():
            self.step6_stations._place_btn.setChecked(False)

    def _on_split_point_clicked(self, lat: float, lon: float):
        if self._split_pick_target == "track":
            self.step2.on_map_split_point(lat, lon)
            return
        from geometry.projection import wgs84_to_projected
        xy = wgs84_to_projected([(lat, lon)], self._work_epsg)[0]
        self.element_table.insert_pi_at_xy(xy)

    def _on_redraw_alignment(self):
        """Draw everything about the alignment again and bring the table, the
        map and the strip back in step — after a map reload, or whenever an
        edit left one of them behind."""
        elements = self._elements or self.element_table.current_elements()
        if not elements:
            self.log_panel.log(tr("No alignment to show yet."), "warn")
            return
        self._render_elements_on_map(elements, fit_view=True)
        self.map_widget.invalidate_pi_overlay()
        self._show_pi_overlay(self._pi_model)
        self.element_table._on_selection(reemit=True)   # re-push the halo
        self._update_metrics_chip()
        self.log_panel.log(tr("Alignment drawn again."), "ok")

    def _on_refine_back(self):
        """Go back from Refine to Candidates — restore all candidate overlays."""
        self.map_widget.clear_track_cursor()
        self.map_widget.clear_alignment()
        self.map_widget.clear_pi_overlay()
        # Re-emit candidate overlays if available
        candidates = [c for c in self.step4_candidates._candidates.values()
                      if c.geo_wgs84]
        if candidates:
            payload = [
                {"nodes": [[lat, lon] for lat, lon in c.geo_wgs84],
                 "color": c.color_hex, "label": c.label, "algo": c.algorithm_id}
                for c in candidates
            ]
            self.map_widget.show_candidates(payload)
        self._goto_step(S_CANDIDATES)

    # ------------------------------------------------------------------
    # Refine & Consolidate accepted → Stations
    # ------------------------------------------------------------------

    def _on_design_done(self, elements: list):
        if elements:
            self._elements = elements
        self._mark_stale()
        self._goto_step(S_STATIONS)

    def _on_consolidation_model_changed(self, moved_pi: int | None = None, *,
                                        splice: dict | None = None,
                                        render_map: bool = True):
        """Consolidation applied/undone (or a PI moved) — refresh table, map
        and downstream.

        `moved_pi`: set ONLY by `_on_pi_dragged`/`_on_pi_restore`, whose
        preceding `move_pi` call is the single `rebuild_pi_span` that
        produced `self._pi_model.last_splice` — every other caller here
        (restore-default, undo/redo, consolidation apply/undo) either
        replaces the model wholesale or applies several splices in one
        call, so they always render the full alignment.

        `splice`: an explicit splice to render when `moved_pi` is not set
        (an Edit-mode add: span-local too, but it renumbered the PIs, so
        the PI overlay is still redrawn in full). `render_map=False`: the
        map already shows exactly this model (a refused drag release after
        live preview) — refresh everything except the alignment layers."""
        if self._pi_model is None:
            return
        from geometry.candidates import metrics_from_stats
        self._elements = list(self._pi_model.elements)
        metrics = metrics_from_stats(
            getattr(self._pi_model, "last_stats", {}) or {}, self._elements)
        # Rebind the element table to the (structurally changed) model
        self.element_table.prepare(
            self._pi_model, self._elements,
            check_interval=self._settings.get("check_interval", 5.0),
            limit=self._limit())
        self.step5_design.set_elements(self._elements)
        if moved_pi is not None:
            splice = self._pi_model.last_splice
        if render_map:
            self._render_elements_on_map(self._elements, splice=splice)
        self._show_pi_overlay(self._pi_model, moved_only=moved_pi)
        self._update_metrics_chip()
        self._mark_stale()
        self._refresh_nav()
        self.statusBar().showMessage(
            tr("Alignment now has {0} elements "
               "(largest deviation {1} m).",
               len(self._elements), nf.number(metrics.get('max_deviation', 0.0), 2)))

    # ------------------------------------------------------------------
    # Stations done → go to Cross-section
    # ------------------------------------------------------------------

    def _on_stations_changed(self, stations: list):
        """Keep App's list current (save/export read it, not only "Next")
        and refresh the live station markers on the map."""
        self._stations = list(stations)
        self.step7_export.set_stations(self._stations)
        payload = [
            {"name": s.name, "latlon": [s.latlon[0], s.latlon[1]],
             "km": s.chainage_m / 1000.0}
            for s in stations
            if s.latlon and (s.latlon[0] or s.latlon[1])
        ]
        self.map_widget.show_stations(payload)
        self._outdated.discard(S_STATIONS)
        self.line_strip.set_stations([(s.chainage_m, s.name) for s in stations])
        self._refresh_nav()

    def _on_stations_done(self, stations: list):
        self._stations = stations
        self.map_widget.set_station_click_mode(False)
        self.step6_crosssec.prepare(self._elements, self._work_epsg)
        self._stale.discard(S_CROSSSEC)
        self.statusBar().showMessage(
            tr("{0} recorded. Run cross-section "
               "analysis or skip to the vertical alignment.",
               nf.count(len(stations), 'station', 'stations'))
        )
        self._goto_step(S_CROSSSEC)

    # ------------------------------------------------------------------
    # Cross-section analysis done → go to the Vertical Profile
    # ------------------------------------------------------------------

    def _on_analysis_done(self, results: list):
        # results may be [] if the step was skipped
        self._prepare_vertical()
        self._stale.discard(S_VERTICAL)
        n = self._n_cross_sections = len(results)
        self._outdated.discard(S_CROSSSEC)
        msg = (
            tr("Cross-section: {0} stations analysed. Now build the "
               "vertical alignment.", n)
            if n else
            tr("Skipped cross-section analysis. Now build the vertical alignment.")
        )
        self.statusBar().showMessage(msg)
        self._goto_step(S_VERTICAL)

    # ------------------------------------------------------------------
    # Vertical profile
    # ------------------------------------------------------------------

    def _prepare_vertical(self):
        """Bind the App-owned profile (creating a default one for a new or
        pre-2.0 project) to the step and the shared canvas."""
        from geometry.profile import make_default_profile
        if self._profile is None:
            self._profile = make_default_profile(self._elements, self._settings)
        self.step8_vertical.prepare(
            self._elements, self._work_epsg, self._settings,
            self._profile, self.profile_canvas)

    def _prepare_export(self):
        """Hand the export the confirmed vertical elements when there are
        any — otherwise it falls back to sampling the DEM itself."""
        pvis = getattr(self._profile, "pvis", None)
        self.step7_export.prepare(
            [self._elements], self._selected_tracks, self._settings,
            self._work_epsg, self._xy_list,
            stations=self._stations,
            vertical_list=[list(pvis)] if pvis else None,
        )

    def _on_profile_changed(self):
        """A smoothing parameter or a manual connection changed. The step
        mutates the shared profile in place, so only the export has to
        re-read it — the vertical step itself is already current."""
        self._stale.add(S_EXPORT)
        self._outdated.add(S_EXPORT)
        self._set_dirty(True)
        self._refresh_nav()      # the workflow says how many PVIs there are

    def _on_profile_confirmed(self, profile):
        self._profile = profile
        self._prepare_export()
        self._stale.discard(S_EXPORT)
        self._set_dirty(True)
        st = getattr(profile, "stats", None) or {}
        self.statusBar().showMessage(
            tr("Vertical alignment confirmed: {0} PVIs, "
               "max gradient {1} ‰. "
               "Choose a file and export.",
               st.get('n_pvi', 0), nf.number(st.get('max_grade_pm', 0.0), 2)))
        self._goto_step(S_EXPORT)

    def _on_cross_section_ready(self, left_pts: list, right_pts: list):
        """Show coloured cross-section overlays on the map."""
        self.map_widget.show_cross_section(left_pts, right_pts)

    # ------------------------------------------------------------------
    # Export finished
    # ------------------------------------------------------------------

    def _on_export_finished(self, filepath: str, work_epsg: int):
        # alignment_ready signal from step6 already triggered map display
        self._export_path = filepath
        self._outdated.discard(S_EXPORT)
        self._refresh_nav()
        self.statusBar().showMessage(
            tr("Export complete (EPSG:{0}) — alignment shown on map. {1}", work_epsg, filepath)
        )

    # ------------------------------------------------------------------
    # Start over
    # ------------------------------------------------------------------

    def _start_over(self):
        self._tracks             = []
        self._selected_tracks    = []
        self._settings           = {}
        self._selected_candidate = None
        self._pi_model           = None
        self._elements           = []
        self._level              = ""
        self._level1_metrics     = None
        self._stations           = []
        self._osm_stop_nodes     = []
        self._profile            = None
        self._chainage_lookup    = None
        self._xy_list            = []
        self._chainages_list     = []
        self._stale              = set()
        self._outdated           = set()
        self._n_cross_sections   = 0
        self._export_path        = ""
        self._edit_history.clear()
        self.message_bar.clear()
        self._refine_baseline    = None
        self.map_widget.clear_all()   # clears tracks + osmRef + alignment + candidates + cross-section + PI/stations
        self.element_table.clear()
        self.step6_stations.reset()
        self.step8_vertical.reset()
        self.profile_canvas.clear()
        self.step5_design.reset()
        self.sidebar.reset()
        self.line_strip.clear()
        self.statusBar().set_crs(None)
        self.map_widget.clear_track_cursor()
        self._update_metrics_chip()
        self._goto_step(S_FIND)
        self.statusBar().showMessage(
            tr("Ready. Search for a new railway or use 'In view'.")
        )
