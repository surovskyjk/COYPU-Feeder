# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Coypu-Feeder.

Build from project root:
    venv\Scripts\pyinstaller.exe coypu_feeder.spec
"""

import os
from pathlib import Path

project_root = Path(SPECPATH)
src_dir      = project_root / "src"

# ── Data files to bundle ─────────────────────────────────────────────────────
datas = [
    # Leaflet map assets (served via local HTTP from QWebEngineView)
    (str(src_dir / "gui" / "static" / "map.html"),  "gui/static"),
    (str(src_dir / "gui" / "static" / "leaflet.js"), "gui/static"),
    (str(src_dir / "gui" / "static" / "leaflet.css"),"gui/static"),
    # Values, font, icons and logo of the COYPU UI manual (gui/design_look.py)
    *[(str(src_dir / "coypu_ui" / folder), f"coypu_ui/{folder}")
      for folder in ("fonts", "icons", "logo", "qt")],
    # Words of the interface (i18n.py)
    (str(src_dir / "translations" / "de.json"),      "translations"),
    # Curated railway lines database
    (str(src_dir / "data" / "suggested_lines.py"),   "data"),
    # Offline snapshot of the Czech railway line list (relation 2332889)
    (str(src_dir / "data" / "cz_railways.json"),     "data"),
]

# ── Hidden imports ────────────────────────────────────────────────────────────
# Modules that PyInstaller's static analyser misses (dynamic imports, plugins)
hidden_imports = [
    # scipy submodules loaded at runtime
    "scipy.special._cdflib",
    "scipy.special._ufuncs",
    "scipy.signal",
    "scipy.interpolate",
    "scipy._lib.messagestream",
    # shapely geometry engine
    "shapely.geometry",
    "shapely.ops",
    # pyproj / PROJ
    "pyproj",
    "pyproj.transformer",
    # lxml serialisation
    "lxml.etree",
    "lxml._elementpath",
    # overpy (Overpass API client)
    "overpy",
    # PySide6 WebEngine (embedded Chromium for the Leaflet map)
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebChannel",
    "PySide6.QtSvg",
    "PySide6.QtNetwork",
    "PySide6.QtPrintSupport",
    # project modules (dynamic path insertion in main.py)
    # (keyring's backends + dist-info come from PyInstaller's own hook-keyring)
    "app_meta",
    "basemap_key",
    "project_io",
    "data.cz_lines",
    "gui.app",
    "coypu_ui",
    "coypu_ui.coypu_tokens",
    "gui.design_look",
    "gui.theme",
    "gui.theme_manager",
    "gui.icons",
    "gui.palette",
    "gui.style_kit",
    "gui.branding",
    "gui.dialogs",
    "gui.log_panel",
    "gui.number_format",
    "gui.element_table",
    "gui.edit_history",
    "gui.metrics_chip",
    "gui.progress_util",
    "gui.scroll_row",
    "i18n",
    "gui.states",
    "gui.window",
    "gui.ribbon",
    "gui.command_field",
    "gui.line_strip",
    "gui.status_bar",
    "gui.map_widget",
    "gui.profile_canvas",
    "gui.step_sidebar",
    "gui.worker",
    "gui.steps.step1_find",
    "gui.steps.step2_section",
    "gui.steps.step3_configure",
    "gui.steps.step4_candidates",
    "gui.steps.step5_design",
    "gui.steps.step6_stations",
    "gui.steps.step6_crosssection",
    "gui.steps.step8_vertical",
    "gui.steps.step7_export",
    "gui.steps._widgets",
    "osm.query",
    "osm.wikidata",
    "osm.parser",
    "geometry.alignment",
    "geometry.candidates",
    "geometry.cross_section",
    "geometry.curvature",
    "geometry.elevation",
    "geometry.profile",
    "geometry.projection",
    "geometry.spiral_insertion",
    "geometry.stationing",
    "landxml.builder",
    "data.suggested_lines",
]

# ── Excludes (reduce bundle size) ────────────────────────────────────────────
excludes = [
    "tkinter",
    "matplotlib",
    "IPython",
    "notebook",
    "pytest",
    "setuptools",
    "distutils",
]

# ── Analysis ─────────────────────────────────────────────────────────────────
a = Analysis(
    [str(project_root / "main.py")],
    pathex=[str(src_dir)],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=1,
)

pyz = PYZ(a.pure)

# ── Executable ───────────────────────────────────────────────────────────────
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # --onedir mode (faster startup, easier distribution)
    name="Coypu-Feeder",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,               # UPX is unreliable with Qt; leave off
    console=False,           # no console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# ── One-directory bundle ─────────────────────────────────────────────────────
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="Coypu-Feeder",
)
