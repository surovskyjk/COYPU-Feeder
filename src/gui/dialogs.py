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
    QWidget, QTextBrowser, QComboBox, QSpinBox, QFormLayout, QFrame, QGridLayout,
    QGroupBox, QCheckBox, QDoubleSpinBox, QScrollArea, QLineEdit,
)

import app_meta as meta
import basemap_key
from . import design_look
from .steps._widgets import note
from .theme import THEME_CHOICES, theme_choice, theme_prefs
from .window import window_buttons
import i18n
from i18n import tr


# ---------------------------------------------------------------------------
# About / Help
# ---------------------------------------------------------------------------

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("About {0}", meta.APP_NAME))
        self.resize(640, 560)
        self._build()

    def _build(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(16, 16, 16, 12)
        v.setSpacing(12)

        head = QHBoxLayout()
        head.setSpacing(24)
        logo = QLabel()
        logo.setPixmap(design_look.aboutLogo(128, self.devicePixelRatioF()))
        head.addWidget(logo, 0, Qt.AlignmentFlag.AlignTop)

        words = QVBoxLayout()
        words.setSpacing(4)
        name = QLabel(tr("<b>COYPU</b> Feeder"))
        name.setProperty("role", "title")
        words.addWidget(name)
        words.addWidget(QLabel(meta.APP_PURPOSE))
        words.addSpacing(8)
        letters = QGridLayout()
        letters.setHorizontalSpacing(12)
        letters.setVerticalSpacing(2)
        for row, (letter, word) in enumerate(meta.COYPU_LETTERS):
            first = QLabel(letter)
            first.setProperty("aboutLetter", True)
            letters.addWidget(first, row, 0)
            letters.addWidget(QLabel(word), row, 1)
        letters.setColumnStretch(1, 1)
        words.addLayout(letters)
        words.addSpacing(8)
        words.addWidget(note(
            tr("Version {0}. {1}. {2}, "
               "font IBM Plex Sans (SIL OFL), icons and logo from the COYPU UI manual (MIT). A coypu is a "
               "large rodent that lives by the water.",
               meta.APP_VERSION, meta.COPYRIGHT, meta.LICENSE)))
        head.addLayout(words, 1)
        v.addLayout(head)

        tabs = QTabWidget()
        tabs.addTab(self._algorithm_tab(), tr("How it works"))
        tabs.addTab(self._data_tab(), tr("Data and licences"))
        v.addWidget(tabs, stretch=1)

        buttons = []
        for text, slot in ((tr("Source code"), lambda: webbrowser.open(meta.REPO_URL)),
                           (tr("New versions"), lambda: webbrowser.open(meta.RELEASES_URL)),
                           (tr("Read me"), self._open_readme)):
            button = QPushButton(text)
            button.clicked.connect(slot)
            buttons.append(button)
        window_buttons(v, self, others=buttons, close=tr("Close")).setFocus()

    def _algorithm_tab(self) -> QWidget:
        w = QTextBrowser()
        html = tr("<h3>How the alignment is built</h3><p>") + \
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
            tr("<h3>Data sources</h3><ul>{0}</ul>"
               "<h3>License</h3><p>{1} — {2}.</p>"
               "<p>Railway geometry is derived from crowd-sourced "
               "OpenStreetMap data and is <b>not</b> a surveyed or design "
               "alignment — verify before any engineering use. Cant values in "
               "the LandXML export are 0&nbsp;mm placeholders.</p>",
               rows, meta.LICENSE, meta.COPYRIGHT)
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
        "feeder": tr("A key is saved in Windows Credential Manager."),
        "coypu": tr("Using the key saved by COYPU. Enter one here to give "
                    "the Feeder its own; clearing the field keeps COYPU's."),
        "environment": tr("Using the key from the COYPU_FEEDER_MAP_API_KEY / "
                          "COYPU_MAP_API_KEY environment variable."),
        "": tr("No key set — the CARTO basemaps stay disabled."),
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
        ("default_max_deviation", tr("Largest deviation of the vertices:"), " m",
         (0.1, 10.0), 2, 1.0,
         tr("Douglas-Peucker tolerance used to extract the tangent polygon.")),
        ("default_min_radius", tr("Minimum curve radius:"), " m",
         (50.0, 10000.0), 0, 150.0,
         tr("Radius floor for all circular curves.")),
        ("default_spiral_length", tr("Transition length:"), " m",
         (0.0, 200.0), 0, 20.0,
         tr("Length of each entry/exit transition curve (clothoid).")),
        ("default_pi_min_tangent", tr("Merge over straights up to:"), " m",
         (0.0, 500.0), 0, 60.0,
         tr("Straights shorter than this between two curves of the same direction\n"
            "auto-merge into one vertex when a project is first fitted.")),
        ("default_min_tangent_length", tr("Shortest straight (first fit):"), " m",
         (0.0, 500.0), 0, 30.0,
         tr("Minimum straight length before two same-sign curves merge\n"
            "during the initial candidate fit.")),
        ("default_min_line_length", tr("Shortest straight:"), " m",
         (0.0, 200.0), 0, 10.0, tr("Shortest straight kept as its own segment.")),
        ("default_min_arc_length", tr("Shortest circular curve:"), " m",
         (0.0, 200.0), 0, 10.0, tr("Shortest circular curve kept as its own segment.")),
        ("default_min_spiral_length", tr("Shortest transition curve:"), " m",
         (0.0, 200.0), 0, 10.0, tr("Shortest transition curve kept as its own segment.")),
    ]

    def __init__(self, current: dict, parent=None, basemap_api_key: str = "",
                 basemap_key_source: str = ""):
        super().__init__(parent)
        self.setWindowTitle(tr("Preferences"))
        self.resize(420, 620)
        self._build(current, basemap_api_key, basemap_key_source)

    def _build(self, cur: dict, api_key: str = "", key_source: str = ""):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(16, 16, 16, 16)
        v.setSpacing(12)

        appearance = QGroupBox(tr("Appearance"))
        form = QFormLayout(appearance)

        self._theme = QComboBox()
        for label, choice in THEME_CHOICES:
            self._theme.addItem(label, choice)
        i = self._theme.findData(theme_choice(cur))
        self._theme.setCurrentIndex(max(0, i))
        form.addRow(tr("Theme:"), self._theme)

        self._language = QComboBox()
        for code, name in i18n.LANGUAGES.items():
            self._language.addItem(name, code)
        self._language.setCurrentIndex(max(0, self._language.findData(
            cur.get("language", i18n.DEFAULT_LANGUAGE))))
        self._language.setToolTip(tr("Applies the next time the app is started."))
        form.addRow(tr("Language:"), self._language)

        self._font = QSpinBox()
        self._font.setRange(8, 18)
        self._font.setSuffix(" pt")
        self._font.setValue(int(cur.get("font_pt", 9)))
        form.addRow(tr("Font size:"), self._font)

        v.addWidget(appearance)

        basemap = QGroupBox(tr("Base map"))
        mform = QFormLayout(basemap)
        self._api_key = QLineEdit(str(api_key or ""))
        self._api_key.setEchoMode(QLineEdit.EchoMode.Password)
        self._api_key.setPlaceholderText(tr("leave empty to use OpenStreetMap"))
        self._api_key.setToolTip(
            tr("Needed for the CARTO Voyager / Dark Matter basemaps."))
        mform.addRow(tr("CARTO API key:"), self._api_key)
        self._show_key = QCheckBox(tr("Show key"))
        self._show_key.toggled.connect(lambda on: self._api_key.setEchoMode(
            QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password))
        mform.addRow("", self._show_key)

        def _link(url: str) -> str:
            return f"<a href='{url}'>{url.split('://', 1)[-1].rstrip('/')}</a>"

        help_lbl = QLabel(
            tr("{0}<br>"
               "The key is stored encrypted for your Windows account (Credential "
               "Manager) — never in settings or project files. Clear the field "
               "to remove the Feeder's own key.<br>"
               "Get a free key at {1}, "
               "or ask the author at {2}.",
               self._KEY_SOURCE_NOTES.get(key_source, ''), _link(basemap_key.CARTO_KEY_SIGNUP_URL), _link(basemap_key.AUTHOR_CONTACT_URL)))
        help_lbl.setWordWrap(True)
        help_lbl.setTextFormat(Qt.TextFormat.RichText)
        help_lbl.setOpenExternalLinks(True)
        help_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        mform.addRow(help_lbl)
        v.addWidget(basemap)

        behaviour = QGroupBox(tr("Behaviour"))
        bform = QFormLayout(behaviour)
        self._show_log = QCheckBox(tr("Show the log under the map"))
        self._show_log.setChecked(bool(cur.get("show_log_drawer", False)))
        bform.addRow(self._show_log)
        self._confirm_start_over = QCheckBox(tr("Confirm before 'Start over'"))
        self._confirm_start_over.setChecked(bool(cur.get("confirm_start_over", True)))
        bform.addRow(self._confirm_start_over)
        v.addWidget(behaviour)

        engineering = QGroupBox(tr("Default values of new projects"))
        engineering.setToolTip(
            tr("They fill the step Settings of a new project. Each project "
               "can still override these there; changing them here only "
               "affects projects started after this change."))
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

        foot = QVBoxLayout()
        foot.setContentsMargins(16, 8, 16, 12)
        save = QPushButton(tr("Save preferences"))
        save.clicked.connect(self.accept)
        window_buttons(foot, self, save)
        outer.addLayout(foot)
        self._theme.setFocus()

    def values(self) -> dict:
        out = {
            **theme_prefs(self._theme.currentData()),
            "language":   self._language.currentData(),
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
