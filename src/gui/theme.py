"""
Theme facade over the COYPU-ported :mod:`gui.theme_manager`.

All colours come from ``design_look`` and ``theme_manager`` (taken over from COYPU
Speed) so the two programs share one visual language. This module keeps the
Feeder's existing snake_case entry points working and owns the process-wide
:class:`ThemeManager` instance.

Prefer :func:`apply_theme_mode` over :func:`apply_theme`: it passes the mode
("auto"/"dark"/"light") straight through, so "auto" keeps tracking the OS
colour scheme instead of being flattened to a one-shot boolean.
"""

from __future__ import annotations

from PySide6.QtWidgets import QApplication

from gui.theme_manager import (          # noqa: F401  (re-exported for callers)
    ThemeManager, MODE_AUTO, MODE_DARK, MODE_LIGHT,
)
from i18n import tr

# Font size in points at which the texts have exactly the sizes of the manual.
BASE_FONT_PT = 9

# What the user picks from, in the menu and in Preferences.
THEME_CHOICES = [
    (tr("Automatic (system)"), "auto"),
    (tr("Light"), "light"),
    (tr("Paper"), "paper"),
    (tr("Dark"), "dark"),
    (tr("High contrast"), "contrast"),
]
ACCENT_CHOICES = [(tr("Blue"), "blue"), (tr("Teal"), "teal"),
                  (tr("Violet"), "violet"), (tr("Graphite"), "graphite")]
SERIES_CHOICES = [(tr("Calm"), "calm"), (tr("Colourful"), "colourful"),
                  (tr("Black and white"), "mono")]


def theme_choice(prefs: dict) -> str:
    """The entry of THEME_CHOICES the stored preferences stand for."""
    mode = prefs.get("theme_mode", MODE_AUTO)
    return (prefs.get("theme_variant") or mode) if mode == MODE_LIGHT else mode


def theme_prefs(choice: str) -> dict:
    """The stored preferences of an entry of THEME_CHOICES. Paper and high
    contrast refine the light mode, so a version without them shows light."""
    if choice in (MODE_AUTO, MODE_LIGHT, MODE_DARK):
        return {"theme_mode": choice, "theme_variant": ""}
    return {"theme_mode": MODE_LIGHT, "theme_variant": choice}


_manager: ThemeManager | None = None


# ---------------------------------------------------------------------------
# The shared manager
# ---------------------------------------------------------------------------

def manager() -> ThemeManager:
    """The process-wide ThemeManager, created on first use.

    Requires a live QApplication — ThemeManager installs a QProxyStyle in its
    constructor.
    """
    global _manager
    if _manager is None:
        _manager = ThemeManager()
    return _manager


def apply_theme_mode(mode: str, variant: str | None = None) -> bool:
    """Apply 'auto' | 'dark' | 'light'; return whether dark is now active.

    *variant* ('' | 'paper' | 'contrast') refines the light mode; None keeps
    the one in force.

    Emits ``ThemeManager.themeChanged`` so widgets can restyle in place.
    """
    m = manager()
    m.applyTheme(mode, variant)
    return m.isDarkActive


def apply_colours(accent: str, series_palette: str) -> None:
    """Apply the accent and the chart colours; unknown names keep the current."""
    from gui import design_look
    manager().applyColours(
        accent if accent in design_look.ACCENTS else None,
        series_palette if series_palette in design_look.SERIES_PALETTES else None)


def current_tokens() -> dict:
    """The active tokens, named as in the COYPU UI manual."""
    return manager().currentTokens


def is_dark_active() -> bool:
    """Whether the *applied* theme is dark (not what the OS reports)."""
    return manager().isDarkActive


def token(name: str) -> str:
    """One colour token by its name in the manual."""
    return manager().token(name)


# ---------------------------------------------------------------------------
# Font size — no COYPU equivalent, the Feeder exposes it as a preference
# ---------------------------------------------------------------------------

def apply_font_size(app: QApplication, point_size: int) -> None:
    """Scale every text size of the manual by the user's base font size.

    Takes effect with the next ``apply_theme_mode``."""
    manager().setTextScale(int(point_size) / BASE_FONT_PT)


# ---------------------------------------------------------------------------
# Back-compatible entry points
# ---------------------------------------------------------------------------

def apply_theme(app: QApplication, dark: bool) -> None:
    """Apply an explicit dark/light theme. Kept for callers holding a bool."""
    apply_theme_mode(MODE_DARK if dark else MODE_LIGHT)


def apply_dark_theme(app: QApplication) -> None:
    """Convenience: follow the system theme."""
    apply_theme_mode(MODE_AUTO)


def is_dark_mode() -> bool:
    """Whether the OS is currently in dark mode."""
    return manager().detectSystemDark()


def resolve_dark(mode: str) -> bool:
    """Map a theme-mode preference ('auto'|'dark'|'light') to dark=bool."""
    return manager().resolveDark(mode)
