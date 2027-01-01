"""
Step 7 — Export.
CRS selection, file chooser, progress bar with named stages, start button.
After success: shows alignment on map and offers 'Export another railway'.

The internal geometry is always fitted in auto-UTM.  Here the user picks
the output CRS; FinalExportWorker reprojects element coordinates before
writing LandXML.
"""

from __future__ import annotations

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QProgressBar, QFileDialog, QFrame, QComboBox, QCheckBox,
    QFormLayout, QGroupBox,
)
from PySide6.QtCore import Signal

from geometry.projection import CRS_PRESETS
from gui import number_format as nf
from gui.worker import FinalExportWorker

from gui import style_kit as sk
from gui.steps._widgets import step_footer, step_form
from gui.style_kit import ThemedPanel
from gui.states import reason, settle, tell
from gui.window import window_buttons
from i18n import tr

STAGE_PCT = {
    # The worker names its stages in the language of the interface, so they
    # are known by the words before the first value.
    tr(text).partition("{")[0]: pct for text, pct in (
        ("Reconstructing geometry ({0}/{1}): {2}…", 10),
        ("Querying DEM elevation ({0}/{1}): {2}…", 40),
        ("Building LandXML…", 80),
        ("Writing file…", 92))
}


class Step7Export(ThemedPanel, QWidget):
    # Emitted after successful export
    export_finished            = Signal(str, int)  # filepath, output_epsg
    osm_track_ready            = Signal(list)      # raw OSM [[lat,lon],...] per track
    alignment_ready            = Signal(list)      # reconstructed geometric points
    alignment_segments_ready   = Signal(list)      # per-element WGS84 segments
    log_message                = Signal(str, str)  # (text, level) -> log panel
    fit_to_alignment_requested = Signal()
    start_over_requested       = Signal()
    back_requested             = Signal()          # user wants to go back to Vertical Profile

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tracks    = []
        self._settings: dict = {}
        self._elements_list: list[list[dict]] = []
        self._work_epsg: int = 32633   # internal auto-UTM
        self._xy_list: list  = []
        self._stations: list = []
        self._vertical_list: list = []
        self._worker: FinalExportWorker | None = None
        self._build()

    def _build(self):
        layout = step_form(
            self, tr("Export"),
            tr("Writes the alignment to a LandXML file, and the stations beside "
               "it to a CSV file for COYPU Speed."))

        # ── Output CRS ────────────────────────────────────────────────
        crs_group = QGroupBox(tr("Coordinate system"))
        cf = QFormLayout(crs_group)

        self._crs_combo = sk.shrinkable(QComboBox())
        for label, _ in CRS_PRESETS:
            self._crs_combo.addItem(label)
        # Default to UTM 33N — a reasonable European starting point
        # (the internal work CRS is auto-UTM so this is a sensible match)
        default_idx = next(
            (i for i, (_, epsg) in enumerate(CRS_PRESETS) if epsg == 32633), 0
        )
        self._crs_combo.setCurrentIndex(default_idx)
        cf.addRow(tr("Preset:"), self._crs_combo)

        self._epsg_edit = QLineEdit()
        self._epsg_edit.setPlaceholderText(tr("e.g. 5514, overrides preset"))
        self._epsg_edit.textChanged.connect(
            lambda: sk.set_state(self._epsg_edit, ""))
        cf.addRow(tr("Custom EPSG:"), self._epsg_edit)

        self._force_pos_chk = QCheckBox(tr("Force all coordinates positive"))
        self._force_pos_chk.setToolTip(
            tr("Applies abs() to output coordinates — strips the minus sign\n"
               "without changing the numeric value.\n"
               "Use for S-JTSK positive convention (EPSG:5514).")
        )
        cf.addRow("", self._force_pos_chk)

        layout.addWidget(crs_group)

        # ── File path ──────────────────────────────────────────────────
        layout.addWidget(QLabel(tr("Output file")))
        file_row = QHBoxLayout()
        self._path_edit = QLineEdit()
        self._path_edit.setPlaceholderText(tr("Name of the .xml file"))
        self._path_edit.textChanged.connect(
            lambda: sk.set_state(self._path_edit, ""))
        browse_btn = QPushButton(tr("Browse…"))
        browse_btn.clicked.connect(self._browse)
        file_row.addWidget(self._path_edit)
        file_row.addWidget(browse_btn)
        layout.addLayout(file_row)

        # ── Progress ────────────────────────────────────────────────────
        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.hide()
        layout.addWidget(self._progress)

        self._stage_lbl = QLabel("")
        self.themed(self._stage_lbl, lambda t: sk.muted_label(t, "label"))
        layout.addWidget(self._stage_lbl)

        self._station_lbl = QLabel("")
        self.themed(self._station_lbl, sk.muted_label)
        layout.addWidget(self._station_lbl)

        layout.addStretch()

        # ── Post-export actions (hidden until done) ────────────────────
        self._post_frame = QFrame()
        self._post_frame.setVisible(False)
        pv = QVBoxLayout(self._post_frame)
        pv.setContentsMargins(0, 0, 0, 0)
        pv.setSpacing(6)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sk.set_role(sep, "separator")
        pv.addWidget(sep)

        ok_lbl = QLabel(
            tr("Both overlays drawn on map:\n"
               "  Solid line  — fitted LandXML alignment\n"
               "  Dashed line — original OSM track")
        )
        self.themed(ok_lbl, sk.ok_label)
        ok_lbl.setWordWrap(True)
        pv.addWidget(ok_lbl)

        post_btn_row = QHBoxLayout()
        self._fit_aln_btn = QPushButton(tr("Show exported line"))
        sk.set_icon(self._fit_aln_btn, "resetView")
        self._fit_aln_btn.clicked.connect(self.fit_to_alignment_requested.emit)

        self._restart_btn = QPushButton(tr("Export another railway"))
        sk.set_icon(self._restart_btn, "newProject")
        self._restart_btn.clicked.connect(self.start_over_requested.emit)

        post_btn_row.addWidget(self._fit_aln_btn)
        post_btn_row.addWidget(self._restart_btn)
        pv.addLayout(post_btn_row)

        layout.addWidget(self._post_frame)

        self._back_btn = QPushButton(tr("Back"))
        self._back_btn.clicked.connect(self.back_requested.emit)
        self._preview_btn = QPushButton(tr("Preview…"))
        self._preview_btn.setToolTip(
            tr("Show the LandXML that will be exported: horizontal geometry and\n"
               "Cant block in the chosen output CRS, plus the vertical <Profile>\n"
               "once it has been confirmed in the Vertical alignment step.")
        )
        self._preview_btn.clicked.connect(self._show_preview)
        self._start_btn = QPushButton(tr("Export"))
        self._start_btn.clicked.connect(self._start_export)
        step_footer(self, self._back_btn, self._start_btn, [self._preview_btn])

    # ------------------------------------------------------------------
    # Public
    # ------------------------------------------------------------------

    def prepare(self, elements_list: list, tracks, settings: dict,
                work_epsg: int, xy_list: list, stations: list | None = None,
                vertical_list: list | None = None):
        """
        Called by App after the Stations step.

        Parameters
        ----------
        elements_list : list of element lists — one per track
        tracks        : list of Track objects (for OSM reference + elevation)
        settings      : dict from Step3Configure (no epsg/force_positive here)
        work_epsg     : internal auto-UTM EPSG used during candidate fitting
        xy_list       : projected coordinates per track in work_epsg (for display)
        stations      : list[stationing.Station] — written next to the
                        LandXML file as COYPU's stops CSV (see
                        geometry.stationing)
        vertical_list : list of vertical-element lists (one per track) as
                        confirmed in the Vertical Profile step. When given,
                        the export uses them verbatim instead of querying
                        the DEM again — they were already sampled along the
                        fitted centreline, which is the axis <CoordGeom>
                        uses. None ⇒ the worker samples the OSM polyline as
                        it always did.
        """
        self._elements_list = elements_list
        self._tracks        = tracks
        self._settings      = settings
        self._work_epsg     = work_epsg
        self._xy_list       = xy_list
        self._stations      = stations or []
        self._vertical_list = vertical_list or []
        self._progress.setValue(0)
        self._progress.hide()
        self._stage_lbl.setText("")
        self._station_lbl.setText("")
        self._start_btn.setEnabled(True)
        self._back_btn.setEnabled(True)
        self._post_frame.setVisible(False)

    def set_stations(self, stations: list):
        """Swap in the current station list without resetting the step
        (stations do not change the geometry being exported)."""
        self._stations = list(stations or [])

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _resolve_output_epsg(self) -> int | None:
        """Return the chosen output EPSG, or None if invalid."""
        custom = self._epsg_edit.text().strip()
        if custom:
            if not custom.isdigit():
                sk.set_state(self._epsg_edit, "error")
                self._epsg_edit.setFocus()
                tell(self, "warning",
                     tr("“{0}” is not an EPSG code. Enter a whole number, for "
                        "example 5514, or leave the field empty.", custom))
                return None
            return int(custom)
        idx = self._crs_combo.currentIndex()
        epsg = CRS_PRESETS[idx][1]
        if epsg == -1:
            # "Auto UTM" preset — use the same as the internal work CRS
            return self._work_epsg
        return epsg

    def _browse(self):
        path, _ = QFileDialog.getSaveFileName(
            self, tr("Save LandXML file"), "",
            tr("LandXML files (*.xml);;All files (*.*)"),
        )
        if path:
            self._path_edit.setText(path)
            settle(self)

    def _show_preview(self):
        """
        Build the LandXML in-memory (horizontal geometry + Cant, output CRS
        applied) and show it in a read-only dialog. The vertical profile is
        produced during the real export (DEM queries) and is omitted here.
        """
        if not self._elements_list or not self._elements_list[0]:
            tell(self, "warning", tr("There is no alignment to preview. Choose a candidate first."))
            return
        output_epsg = self._resolve_output_epsg()
        if output_epsg is None:
            return
        try:
            from lxml import etree
            from geometry.projection import transform_elements
            from landxml.builder import build_landxml

            force_positive = self._force_pos_chk.isChecked()
            project_name   = self._settings.get("project_name", "Railway Alignment")

            alignments = []
            for i, els in enumerate(self._elements_list):
                if not els:
                    continue
                els_out = transform_elements(
                    els, from_epsg=self._work_epsg, to_epsg=output_epsg,
                    force_positive=force_positive,
                )
                name = (self._tracks[i].name
                        if i < len(self._tracks) else f"Alignment {i + 1}")
                vertical = (self._vertical_list[i]
                            if i < len(self._vertical_list) else [])
                alignments.append({
                    "name": name, "elements": els_out,
                    "vertical": list(vertical), "sta_start": 0.0,
                })
            root = build_landxml(
                alignments, output_epsg=output_epsg,
                project_name=project_name, force_positive=force_positive,
            )
            xml_text = etree.tostring(
                root, xml_declaration=True, encoding="UTF-8",
                pretty_print=True,
            ).decode("utf-8")
        except Exception as exc:
            tell(self, "error", tr("The preview could not be made. {0}", reason(exc)), key="preview",
                 action=(tr("Try again"), self._show_preview))
            return

        from PySide6.QtWidgets import QDialog, QVBoxLayout, QPlainTextEdit, QLabel
        from PySide6.QtGui import QFontDatabase
        dlg = QDialog(self)
        dlg.setWindowTitle(tr("LandXML preview — EPSG:{0}", output_epsg))
        dlg.resize(860, 640)
        lay = QVBoxLayout(dlg)
        has_vertical = any(self._vertical_list)
        note = QLabel(
            tr("The horizontal alignment and the cant in the chosen coordinate "
               "system. ")
            + (tr("The confirmed vertical alignment is included.")
               if has_vertical else
               tr("There is no vertical alignment yet. Confirm one in the step "
                  "Vertical alignment, otherwise it is measured during the export."))
        )
        self.themed(note, sk.muted_label)
        note.setWordWrap(True)
        lay.addWidget(note)
        txt = QPlainTextEdit()
        txt.setReadOnly(True)
        txt.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        txt.setPlainText(xml_text)
        txt.setProperty("code", True)
        lay.addWidget(txt)
        window_buttons(lay, dlg, close=tr("Close"))
        dlg.exec()

    def _start_export(self):
        filepath = self._path_edit.text().strip()
        if not filepath:
            sk.set_state(self._path_edit, "error")
            self._path_edit.setFocus()
            tell(self, "warning", tr("There is no file to write to. Choose its name first."),
                 action=(tr("Browse…"), self._browse))
            return
        if not self._tracks:
            tell(self, "warning", tr("There is nothing to export. Load a line first."))
            return

        output_epsg = self._resolve_output_epsg()
        if output_epsg is None:
            return

        force_positive = self._force_pos_chk.isChecked()

        settle(self)
        settle(self, "export")
        self._start_btn.setEnabled(False)
        self._progress.show()
        self._back_btn.setEnabled(False)
        self._post_frame.setVisible(False)
        self._progress.setValue(0)
        self._stage_lbl.setText(tr("Starting…"))
        self._station_lbl.setText("")

        self._worker = FinalExportWorker(
            self._elements_list, self._tracks, self._settings,
            filepath,
            work_epsg=self._work_epsg,
            output_epsg=output_epsg,
            force_positive=force_positive,
            xy_list=self._xy_list,
            stations=self._stations,
            vertical_list=self._vertical_list,
            parent=self,
        )
        self._worker.stage_changed.connect(self._on_stage)
        self._worker.station_progress.connect(self._on_station_progress)
        self._worker.osm_track_ready.connect(self.osm_track_ready.emit)
        self._worker.alignment_ready.connect(self.alignment_ready.emit)
        self._worker.alignment_segments_ready.connect(self.alignment_segments_ready.emit)
        self._worker.segment_build_warning.connect(
            lambda msg: self.log_message.emit(msg, "warn"))
        self._worker.finished.connect(self._on_finished)
        self._worker.failed.connect(self._on_failed)
        self._worker.start()

    def _on_stage(self, stage: str):
        self._stage_lbl.setText(stage)
        pct = self._progress.value()
        for key, val in STAGE_PCT.items():
            if stage.startswith(key):
                pct = val
                break
        self._progress.setValue(pct)

    def _on_station_progress(self, current: float, total: float):
        if total > 0:
            self._station_lbl.setText(
                tr("Chainage: {0} / {1} m", nf.number(current, 0), nf.number(total, 0))
            )

    def _on_finished(self, filepath: str, output_epsg: int):
        self._progress.setValue(100)
        self._stage_lbl.setText(tr("Export finished."))
        self._start_btn.setEnabled(True)
        self._back_btn.setEnabled(True)
        self._post_frame.setVisible(True)
        self.export_finished.emit(filepath, output_epsg)

    def _on_failed(self, error: str):
        self._stage_lbl.setText(tr("Export failed."))
        self._start_btn.setEnabled(True)
        self._back_btn.setEnabled(True)
        self._progress.hide()
        tell(self, "error",
             tr("The export to {0} failed. {1}", self._path_edit.text().strip(), error),
             key="export", action=(tr("Try again"), self._start_export))
