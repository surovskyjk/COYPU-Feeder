"""
About and Settings dialogs for COYPU Feeder.
"""

from __future__ import annotations

from gui import number_format as nf
import os
import webbrowser

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget,
    QWidget, QTextBrowser, QComboBox, QSpinBox, QFormLayout, QDialogButtonBox,
    QGroupBox, QCheckBox, QDoubleSpinBox, QScrollArea, QLineEdit,
)
from PySide6.QtGui import QPixmap

import app_meta as meta
import basemap_key
from . import icons
from .branding import make_splash_pixmap
from .theme import THEME_CHOICES, theme_choice, theme_prefs


# ---------------------------------------------------------------------------
# About / Help
# ---------------------------------------------------------------------------

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"About {meta.APP_NAME}")
        self.resize(640, 560)
        self._build()

    def _build(self):
        v = QVBoxLayout(self)
        v.setSpacing(10)

        # Banner (reuse the splash artwork)
        banner = QLabel()
        pm: QPixmap = make_splash_pixmap()
        banner.setPixmap(pm.scaledToWidth(600, Qt.TransformationMode.SmoothTransformation))
        banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(banner)

        tabs = QTabWidget()
        tabs.addTab(self._about_tab(), "About")
        tabs.addTab(self._algorithm_tab(), "Algorithm")
        tabs.addTab(self._data_tab(), "Data and licence")
        v.addWidget(tabs, stretch=1)

        # Buttons: README, Releases, Close
        row = QHBoxLayout()
        readme_btn = QPushButton("Open README")
        readme_btn.setIcon(icons.makeIcon("guide"))
        readme_btn.clicked.connect(self._open_readme)
        row.addWidget(readme_btn)
        rel_btn = QPushButton("Releases")
        rel_btn.setIcon(icons.makeIcon("download"))
        rel_btn.clicked.connect(lambda: webbrowser.open(meta.RELEASES_URL))
        row.addWidget(rel_btn)
        repo_btn = QPushButton("GitHub")
        repo_btn.setIcon(icons.makeIcon("externalLink"))
        repo_btn.clicked.connect(lambda: webbrowser.open(meta.REPO_URL))
        row.addWidget(repo_btn)
        row.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        row.addWidget(close_btn)
        v.addLayout(row)

    def _about_tab(self) -> QWidget:
        from gui.theme import current_tokens
        muted = current_tokens()["inkSoft"]
        w = QTextBrowser()
        w.setOpenExternalLinks(True)
        w.setHtml(
            f"<h2>{meta.APP_NAME} <span style='color:{muted};'>v{meta.APP_VERSION}</span></h2>"
            f"<p>{meta.APP_TAGLINE}</p>"
            f"<p>A desktop tool that queries railway route geometry from "
            f"OpenStreetMap and converts it into a clean "
            f"LandXML 1.2 alignment without kinks, for the COYPU railway software.</p>"
            f"<p><b>Author:</b> {meta.AUTHOR}<br>"
            f"<b>License:</b> {meta.LICENSE}<br>"
            f"<b>{meta.COPYRIGHT}</b></p>"
            f"<p><a href='{meta.REPO_URL}'>{meta.REPO_URL}</a></p>"
        )
        return w

    def _algorithm_tab(self) -> QWidget:
        w = QTextBrowser()
        html = "<h3>How the alignment is built</h3><p>" + \
               meta.ALGORITHM_DESC.replace("\n\n", "</p><p>").replace("\n", "<br>") + \
               "</p>"
        w.setHtml(html)
        return w

    def _data_tab(self) -> QWidget:
        w = QTextBrowser()
        w.setOpenExternalLinks(True)
        rows = "".join(
            f"<li><b>{name}</b><br>{desc}</li>"
            for name, desc in meta.DATA_SOURCES
        )
        w.setHtml(
            f"<h3>Data sources</h3><ul>{rows}</ul>"
            f"<h3>License</h3><p>{meta.LICENSE} — {meta.COPYRIGHT}.</p>"
            f"<p>Railway geometry is derived from crowd-sourced "
            f"OpenStreetMap data and is <b>not</b> a surveyed or design "
            f"alignment — verify before any engineering use. Cant values in "
            f"the LandXML export are 0&nbsp;mm placeholders.</p>"
        )
        return w

    def _open_readme(self):
        # Prefer the local README; fall back to the online copy.
        here = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        local = os.path.join(here, "README.md")
        if os.path.exists(local):
            webbrowser.open("file:///" + local.replace("\\", "/"))
        else:
            webbrowser.open(meta.README_URL)


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

class SettingsDialog(QDialog):
    """
    Edits UI preferences. Returns the chosen values via `values()`; the
    caller persists them (QSettings) and applies them live.

    The CARTO API key is the one exception: it is read back separately via
    `basemap_api_key()` and stored in the OS credential vault by the caller
    (basemap_key) — it must never enter `values()`, which lands in
    plaintext QSettings.
    """

    # Where the key currently in effect came from (basemap_key.keySource()).
    _KEY_SOURCE_NOTES = {
        "feeder": "A key is saved in Windows Credential Manager.",
        "coypu": "Using the key saved by COYPU. Enter one here to give "
                 "the Feeder its own; clearing the field keeps COYPU's.",
        "environment": "Using the key from the COYPU_FEEDER_MAP_API_KEY / "
                       "COYPU_MAP_API_KEY environment variable.",
        "": "No key set — the CARTO basemaps stay disabled.",
    }

    # Engineering-default keys this dialog edits, with (label, suffix,
    # range, decimals, fallback, tooltip) — every one a genuine railway
    # engineering parameter (radius/length floors and tolerances), never an
    # internal numerical-stability constant (span-rebuild tolerances, the
    # ~180° singular-band threshold, etc. stay hardcoded — see CLAUDE.md's
    # "bit-identical" proof obligation, which makes those correctness
    # knobs, not design knobs). Pre-fills Step 3 for a NEW project; Step 3
    # remains the per-project override point, this only changes what it
    # starts from.
    ENGINEERING_DEFAULTS = [
        ("default_max_deviation", "Largest deviation of the PIs:", " m",
         (0.1, 10.0), 2, 1.0,
         "Douglas-Peucker tolerance used to extract the tangent polygon."),
        ("default_min_radius", "Minimum curve radius:", " m",
         (50.0, 10000.0), 0, 150.0,
         "Radius floor for all circular curves."),
        ("default_spiral_length", "Transition length:", " m",
         (0.0, 200.0), 0, 20.0,
         "Length of each entry/exit transition curve (clothoid)."),
        ("default_pi_min_tangent", "Merge over straights up to:", " m",
         (0.0, 500.0), 0, 60.0,
         "Straights shorter than this between two curves of the same direction\n"
         "auto-merge into one PI when a project is first fitted."),
        ("default_min_tangent_length", "Shortest straight (first fit):", " m",
         (0.0, 500.0), 0, 30.0,
         "Minimum straight length before two same-sign curves merge\n"
         "during the initial candidate fit."),
        ("default_min_line_length", "Shortest straight:", " m",
         (0.0, 200.0), 0, 10.0, "Shortest straight kept as its own segment."),
        ("default_min_arc_length", "Shortest circular curve:", " m",
         (0.0, 200.0), 0, 10.0, "Shortest circular curve kept as its own segment."),
        ("default_min_spiral_length", "Shortest transition curve:", " m",
         (0.0, 200.0), 0, 10.0, "Shortest transition curve kept as its own segment."),
    ]

    def __init__(self, current: dict, parent=None, basemap_api_key: str = "",
                 basemap_key_source: str = ""):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(420, 620)
        self._build(current, basemap_api_key, basemap_key_source)

    def _build(self, cur: dict, api_key: str = "", key_source: str = ""):
        outer = QVBoxLayout(self)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        v = QVBoxLayout(inner)

        appearance = QGroupBox("Appearance")
        form = QFormLayout(appearance)

        self._theme = QComboBox()
        for label, choice in THEME_CHOICES:
            self._theme.addItem(label, choice)
        i = self._theme.findData(theme_choice(cur))
        self._theme.setCurrentIndex(max(0, i))
        form.addRow("Theme:", self._theme)

        self._font = QSpinBox()
        self._font.setRange(8, 18)
        self._font.setSuffix(" pt")
        self._font.setValue(int(cur.get("font_pt", 9)))
        form.addRow("Font size:", self._font)

        v.addWidget(appearance)

        basemap = QGroupBox("Base map")
        mform = QFormLayout(basemap)
        self._api_key = QLineEdit(str(api_key or ""))
        self._api_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._api_key.setPlaceholderText("leave empty to use OpenStreetMap")
        self._api_key.setToolTip(
            "Needed for the CARTO Voyager / Dark Matter basemaps.")
        mform.addRow("CARTO API key:", self._api_key)
        self._show_key = QCheckBox("Show key")
        self._show_key.toggled.connect(lambda on: self._api_key.setEchoMode(
            QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password))
        mform.addRow("", self._show_key)

        def _link(url: str) -> str:
            return f"<a href='{url}'>{url.split('://', 1)[-1].rstrip('/')}</a>"

        help_lbl = QLabel(
            f"{self._KEY_SOURCE_NOTES.get(key_source, '')}<br>"
            "The key is stored encrypted for your Windows account (Credential "
            "Manager) — never in settings or project files. Clear the field "
            "to remove the Feeder's own key.<br>"
            f"Get a free key at {_link(basemap_key.CARTO_KEY_SIGNUP_URL)}, "
            f"or ask the author at {_link(basemap_key.AUTHOR_CONTACT_URL)}.")
        help_lbl.setWordWrap(True)
        help_lbl.setTextFormat(Qt.TextFormat.RichText)
        help_lbl.setOpenExternalLinks(True)
        help_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        mform.addRow(help_lbl)
        v.addWidget(basemap)

        behaviour = QGroupBox("Behaviour")
        bform = QFormLayout(behaviour)
        self._show_log = QCheckBox("Show the log under the map")
        self._show_log.setChecked(bool(cur.get("show_log_drawer", False)))
        bform.addRow(self._show_log)
        self._confirm_start_over = QCheckBox("Confirm before 'Start over'")
        self._confirm_start_over.setChecked(bool(cur.get("confirm_start_over", True)))
        bform.addRow(self._confirm_start_over)
        v.addWidget(behaviour)

        engineering = QGroupBox("Engineering defaults (new projects)")
        engineering.setToolTip(
            "Pre-fills Step 3 — Configure for a new project. Each project "
            "can still override these there; changing them here only "
            "affects projects started after this change.")
        eform = QFormLayout(engineering)
        self._engineering_spins: dict[str, QDoubleSpinBox] = {}
        for key, label, suffix, rng, decimals, fallback, tip in self.ENGINEERING_DEFAULTS:
            spin = nf.DecimalSpinBox()
            spin.setRange(*rng)
            spin.setDecimals(decimals)
            spin.setSuffix(suffix)
            spin.setValue(float(cur.get(key, fallback)))
            spin.setToolTip(tip)
            eform.addRow(label, spin)
            self._engineering_spins[key] = spin
        v.addWidget(engineering)

        v.addStretch()
        scroll.setWidget(inner)
        outer.addWidget(scroll)

        bb = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        outer.addWidget(bb)

    def values(self) -> dict:
        out = {
            **theme_prefs(self._theme.currentData()),
            "font_pt":    self._font.value(),
            "show_log_drawer": self._show_log.isChecked(),
            "confirm_start_over": self._confirm_start_over.isChecked(),
        }
        for key, spin in self._engineering_spins.items():
            out[key] = spin.value()
        return out

    def basemap_api_key(self) -> str:
        """The CARTO key as typed — deliberately NOT part of `values()`."""
        return self._api_key.text().strip()
