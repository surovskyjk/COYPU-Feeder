"""
Colours of what Feeder draws on the map and in the element table.

No colour value is written here. Everything is taken from the shared COYPU
look (:mod:`gui.design_look`) and only its *meaning* for Feeder is decided in
this module: which chart colour an arc has, which form the third track has,
how a deviation is coloured. The colours follow the accent and the chart
colours the user picked, so they are functions, not constants.

The map is not coloured by the theme but by its ground: the tiles are light in
a dark theme too, and an aerial photo is dark in a light one. The map widget
says which ground is under the lines (``set_map_ground``).
"""

from __future__ import annotations

from gui import design_look
from i18n import tr

# Position in the chart colours and line width for every element type. The
# width tells the types apart where the colours do not (black and white).
ELEMENT_FORMS = {
    "Line":   {"series": 1, "weight": 3},
    "Arc":    {"series": 0, "weight": 5},
    "Spiral": {"series": 2, "weight": 4},
}

# Tracks told apart on the map before their forms start to repeat.
TRACK_FORM_COUNT = 10

# Position in the chart colours and in the line patterns, by algo_id.
LEVEL_FORMS = {
    "level1": {"series": 2, "dash": 2, "weight": 3},   # OSM polyline
    "level2": {"series": 1, "dash": 1, "weight": 4},   # Lines + Arcs
    "level3": {"series": 0, "dash": 0, "weight": 5},   # Lines + Spirals + Arcs
}

_map_ground_dark = False


def set_map_ground(is_dark: bool) -> None:
    """Remember whether dark tiles lie under the lines of the map."""
    global _map_ground_dark
    _map_ground_dark = bool(is_dark)


def map_tokens() -> dict:
    """Tokens the map is drawn from: the side that is readable on its tiles."""
    return design_look.groundTokens(_map_ground_dark)


# ---------------------------------------------------------------------------
# Elements
# ---------------------------------------------------------------------------

def element_color(kind: str, tokens: dict | None = None) -> str:
    """Colour of an element type ('Line' | 'Arc' | 'Spiral').

    On the map without *tokens*, in a table with the tokens of the theme.
    """
    t = tokens or map_tokens()
    form = ELEMENT_FORMS.get(kind)
    return t["series"][form["series"]] if form else t["inkSoft"]


def element_forms() -> dict:
    """{type: {"color", "weight"}} for the map page."""
    return {kind: {"color": element_color(kind), "weight": form["weight"]}
            for kind, form in ELEMENT_FORMS.items()}


# ---------------------------------------------------------------------------
# Tracks and candidates
# ---------------------------------------------------------------------------

def _line_form(series: int, dash: int, weight: int) -> dict:
    t = map_tokens()
    return {"color": t["series"][series], "weight": weight,
            "dash": " ".join(str(n) for n in t["dash"][dash])}


def track_forms() -> list[dict]:
    """The first four tracks take a colour and a pattern each, the next ones
    mix them and change the width (the rule COYPU Speed uses for variants)."""
    return [_line_form(i % 4, (i + i // 4) % 4, (4, 3, 5)[i // 4])
            for i in range(TRACK_FORM_COUNT)]


def level_forms() -> dict:
    """{algo_id: form} of the three candidate levels on the map."""
    return {algo: _line_form(f["series"], f["dash"], f["weight"])
            for algo, f in LEVEL_FORMS.items()}


def level_color(algo_id: str, tokens: dict | None = None) -> str:
    """Colour of a candidate level, see element_color for *tokens*."""
    t = tokens or map_tokens()
    form = LEVEL_FORMS.get(algo_id)
    return t["series"][form["series"]] if form else t["inkSoft"]


# ---------------------------------------------------------------------------
# Everything else the Leaflet page draws with
# ---------------------------------------------------------------------------

def map_colors() -> dict:
    """Pushed into the page by MapWidget._push_page_theme."""
    t = map_tokens()
    return {
        "trackFallback":     t["inkSoft"],
        "trackHighlight":    t["accent"],    # the one track under the cursor
        "elementFallback":   t["inkSoft"],
        "osmReference":      t["lineStrong"],
        "glow":              t["surface"],   # halo under an emphasised line
        "selected":          t["accent"],    # the exported alignment preview
        # An unplanned fallback of an edit. Muted and thin, so it never reads
        # as a result and never buries the OSM reference under it.
        "alignmentDegraded": t["inkSoft"],
        "piBorder":          t["ink"],
        "piFill":            t["surface"],
        "piOmitted":         t["lineStrong"],
        "stationBorder":     t["ink"],
        "stationFill":       t["surface"],
        "profileCursor":     t["accent"],
        "profileCursorFill": t["surface"],
    }


def osm_reference_default() -> str:
    """Factory default of the user's OSM reference colour (see app.py)."""
    return design_look.groundTokens(False)["lineStrong"]


def kind_name(kind: str) -> str:
    """The word people see for an element type of the model."""
    return {"Line": tr("Straight"), "Arc": tr("Circular curve"),
            "Spiral": tr("Transition curve")}.get(kind, kind)


def element_name(el: dict) -> str:
    """The word people see for one element, a curve with its direction."""
    if el.get("type") == "Arc":
        return tr("Right-hand curve") if el.get("rot") == "cw" else tr("Left-hand curve")
    return kind_name(el.get("type", "?"))


def legend_entries() -> list[dict]:
    """Map legend. `dashed` gives the swatch the pattern of the reference."""
    return [{"label": kind_name(kind), "color": element_color(kind)}
            for kind in ("Line", "Arc", "Spiral")] + [
        _reference_entry(),
        {"label": tr("Vertex (PI)"), "color": map_colors()["piBorder"],
         "shape": "diamond"}]


def _reference_entry() -> dict:
    return {"label": tr("OSM track"), "color": map_colors()["osmReference"],
            "dashed": True}


# ---------------------------------------------------------------------------
# Deviation ("Colour: deviation")
# ---------------------------------------------------------------------------

# One colour that gets darker towards the limit, then the warning colour from
# the limit on. The share of the limit stands first. The scale does not follow
# the accent, so two users always read the same map.
_PALE  = design_look.accentColours("blue", "dark")["accent"]
_MID   = design_look.accentColours("blue", "light")["accent"]
_DARK  = design_look.groundTokens(False)["ink"]
_LIMIT = design_look.groundTokens(False)["warning"]

DEVIATION_RAMP_STOPS = [(0.00, _PALE), (0.50, _MID), (1.00, _LIMIT)]


def deviation_color(max_dev: float, threshold: float) -> str:
    """Hex colour of one element's `_max_dev` against the tolerance the user
    set. From the tolerance on it is the warning colour, never a new one."""
    threshold = max(1e-6, float(threshold))
    t = max(0.0, float(max_dev) / threshold)
    if t >= 1.0:
        return _LIMIT
    if t <= 0.5:
        return _lerp_hex(_PALE, _MID, t / 0.5)
    return _lerp_hex(_MID, _DARK, (t - 0.5) / 0.5)


def _lerp_hex(c0: str, c1: str, t: float) -> str:
    if t <= 0.0:
        return c0
    if t >= 1.0:
        return c1
    pairs = zip(_rgb(c0), _rgb(c1))
    return "#" + "".join(f"{round(a + (b - a) * t):02x}" for a, b in pairs)


def _rgb(hex_color: str) -> tuple:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def deviation_legend_entries() -> list[dict]:
    """Legend while the map is coloured by deviation."""
    return [
        {"label": tr("Within the limit"),  "color": _PALE},
        {"label": tr("Close to the limit"), "color": _DARK},
        {"label": tr("At or over the limit"),     "color": _LIMIT},
        _reference_entry(),
    ]


def contrast_text(hex_color: str) -> str:
    """Dark or light text, whichever stays readable on *hex_color*, a colour
    the user has chosen and no theme knows."""
    dark = design_look.groundTokens(False)["ink"]
    try:
        r, g, b = _rgb(hex_color)
    except (ValueError, IndexError):
        return dark
    # Rec. 601 luma
    is_light = (0.299 * r + 0.587 * g + 0.114 * b) > 140
    return dark if is_light else design_look.groundTokens(False)["onFill"]
