"""
Step 4a of the shared COYPU look: every colour, size, icon and logo comes from
`src/coypu_ui` (a copy of the COYPU UI manual) through `gui.design_look`.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from gui import design_look, palette  # noqa: E402
from gui import theme  # noqa: E402

HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")


@pytest.fixture(autouse=True)
def _look():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app
    theme.apply_font_size(app, theme.BASE_FONT_PT)
    theme.apply_colours(design_look.DEFAULT_ACCENT, design_look.DEFAULT_SERIES_PALETTE)
    theme.apply_theme_mode("light", "")
    palette.set_map_ground(False)


def _contrast(a: str, b: str) -> float:
    def luminance(colour):
        parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        lin = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4
               for p in parts]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_no_colour_is_typed_in_the_gui():
    found = []
    for path in [*(SRC / "gui").rglob("*.py"), SRC / "gui" / "static" / "map.html"]:
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if HEX.search(line):
                found.append(f"{path.name}:{n}: {line.strip()}")
    assert found == []


def test_no_text_size_is_typed_in_the_gui():
    size = re.compile(r"font-size: ?\d|setPointSize\(")
    found = [p.name for p in (SRC / "gui").rglob("*.py")
             if size.search(p.read_text(encoding="utf-8"))]
    assert found == []


def test_every_icon_name_used_exists():
    from gui import icons
    call = re.compile(r"(?:makeIcon\(|set_icon\([\w.]+, )\"(\w+)\"")
    for path in (SRC / "gui").rglob("*.py"):
        for name in call.findall(path.read_text(encoding="utf-8")):
            assert not icons.makeIcon(name).isNull(), f"{path.name}: {name}"


@pytest.mark.parametrize("choice", [c for _, c in theme.THEME_CHOICES])
def test_theme_choice_survives_a_round_trip(choice):
    prefs = theme.theme_prefs(choice)
    assert theme.theme_choice(prefs) == choice
    # Released versions know only these three
    assert prefs["theme_mode"] in ("auto", "light", "dark")


def test_unknown_saved_look_is_ignored():
    theme.apply_colours("pink", "")
    assert design_look.activeLook.accent == design_look.DEFAULT_ACCENT


def test_font_size_preference_scales_the_manual_sizes(_look):
    theme.apply_font_size(_look, 18)
    theme.apply_theme_mode("light", "")
    assert theme.current_tokens()["size"]["note"] == 24
    assert "font-size: 24px" in theme.manager().buildStyleSheet()


@pytest.mark.parametrize("series", design_look.SERIES_PALETTES)
@pytest.mark.parametrize("accent", design_look.ACCENTS)
@pytest.mark.parametrize("variant", ["light", "paper", "dark", "contrast"])
def test_warnings_and_lines_stay_visible(variant, accent, series):
    prefs = theme.theme_prefs(variant)
    theme.apply_colours(accent, series)
    theme.apply_theme_mode(prefs["theme_mode"], prefs["theme_variant"])
    t = theme.current_tokens()
    for token in ("warning", "error", "ink", "inkSoft"):
        assert _contrast(t[token], t["surface"]) >= 4.5, token
    # Elements in the table: text on the surface, warning told apart from it
    for kind in palette.ELEMENT_FORMS:
        colour = palette.element_color(kind, t)
        assert _contrast(colour, t["surface"]) >= 3.0
        assert colour not in (t["warning"], t["error"])


@pytest.mark.parametrize("series", design_look.SERIES_PALETTES)
def test_forms_on_the_map_differ(series):
    theme.apply_colours("blue", series)
    for forms in (palette.element_forms().values(), palette.level_forms().values(),
                  palette.track_forms()):
        assert len({tuple(sorted(f.items())) for f in forms}) == len(forms)


def test_map_colours_follow_the_ground_not_the_theme():
    theme.apply_theme_mode("dark")
    light = palette.map_colors()["piBorder"]
    palette.set_map_ground(True)
    dark = palette.map_colors()["piBorder"]
    assert _contrast(light, "#ffffff") > 7 and _contrast(dark, "#000000") > 7
