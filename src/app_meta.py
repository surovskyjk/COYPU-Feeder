"""
Single source of truth for application metadata (name, version, authorship,
data sources, license). Imported by the GUI (splash, About dialog), the
LandXML builder and the packaging spec.
"""

from __future__ import annotations

from i18n import tr

APP_NAME    = "COYPU Feeder"
APP_VERSION = "1.3.0"
APP_TAGLINE = "OSM railways → LandXML alignments"

# What the app does, in one sentence, and what the five letters stand for.
APP_PURPOSE = tr("Railway lines from OpenStreetMap as LandXML alignments")
COYPU_LETTERS = (("C", "Cant"), ("O", "Optimizer for"), ("Y", "Yielding"),
                 ("P", "Potential and"), ("U", "Utilization"))

REPO_URL    = "https://github.com/surovskyjk/COYPU-Feeder"
README_URL  = "https://github.com/surovskyjk/COYPU-Feeder#readme"
RELEASES_URL = "https://github.com/surovskyjk/COYPU-Feeder/releases/latest"
COYPU_REPO_URL = "https://github.com/surovskyjk/COYPU"

AUTHOR      = "Jakub Surovsky"
LICENSE     = "MIT License"
COPYRIGHT   = "© 2025–2026 Jakub Surovsky"

# Short human-readable descriptions reused by the About dialog.
ALGORITHM_DESC = (
    tr("COYPU Feeder turns a railway line from OpenStreetMap into a horizontal "
       "alignment without kinks. The points of the line are simplified into "
       "tangents, the places where two tangents meet are the vertices (PI). "
       "There are three levels:\n\n"
       "  • Level 1: the points of OpenStreetMap as they are, for comparison.\n"
       "  • Level 2: straights and circular curves, one curve at every vertex.\n"
       "  • Level 3: straights, transition curves (clothoids) and circular "
       "curves.\n\n"
       "The transition curves are calculated exactly, so every curve ends on the "
       "next tangent, and the alignment starts and ends in the end points of the "
       "OSM line. Radii, transition lengths and vertices can be edited, and a "
       "short straight between two curves can be replaced by longer transition "
       "curves.\n\n"
       "The heights come from a terrain model along the alignment. They are "
       "smoothed into straight gradients within the limit you set, with "
       "parabolic vertical curves between them. Tunnels and bridges can be "
       "joined by a straight line.\n\n"
       "The output is LandXML 1.2 with cant set to 0 mm, and a CSV list of "
       "stations.")
)

DATA_SOURCES = [
    (tr("OpenStreetMap (railway geometry)"),
     "© OpenStreetMap contributors, ODbL — https://www.openstreetmap.org"),
    (tr("Overpass API (data queries)"),
     "https://overpass-api.de"),
    (tr("OpenTopoData / DEM (elevation)"),
     "https://www.opentopodata.org"),
    (tr("ČÚZK DMR 5G (elevation)"),
     "© ČÚZK – on-line. Lidar terrain model, ~0.2 m accuracy. Free network service; "
     "underlying data CC BY 4.0. "
     "<a href='https://cuzk.gov.cz/Predpisy/Podminky-poskytovani-prostor-dat-a-sitovych-sluzeb/"
     "Podminky-poskytovani-sitovych-sluzeb-CUZK.aspx'>Terms of use</a>"),
    (tr("ČÚZK Ortofoto / Katastrální mapa (map layers)"),
     "© ČÚZK – on-line. Aerial orthophoto and land-register (cadastral) overlay. "
     "The land-register layer is for orientation only — <b>not</b> a legally binding "
     "cadastre extract. "
     "<a href='https://cuzk.gov.cz/Predpisy/Podminky-poskytovani-prostor-dat-a-sitovych-sluzeb/"
     "Podminky-poskytovani-sitovych-sluzeb-CUZK.aspx'>Terms of use</a>"),
    (tr("CARTO basemaps (map layers)"),
     "© CARTO, © OpenStreetMap contributors — https://carto.com/attributions. "
     "Needs your own API key (Settings ▸ Preferences ▸ Map basemap)."),
    ("Leaflet (map rendering)",
     "© Leaflet contributors, BSD-2 — https://leafletjs.com"),
]
