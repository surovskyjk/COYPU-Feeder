"""
COYPU-Feeder branding: the application icon and the splash/loading screen.

Both show the shared COYPU logo in the variant of Feeder. The icon and the logo
come from :mod:`gui.design_look`, the splash takes its colours from the active
theme, so it does not flash a light panel when the app opens in dark mode.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QIcon, QPixmap, QPainter, QPen, QColor, QFont

from app_meta import APP_NAME, APP_VERSION, APP_TAGLINE  # noqa: F401

from gui import design_look


def make_app_icon() -> QIcon:
    """Window / taskbar icon, a simpler drawing for every small size."""
    return design_look.applicationIcon()


def make_splash_pixmap() -> QPixmap:
    """Loading-screen pixmap (520 × 320), painted in the active theme."""
    from gui.theme import current_tokens
    t = current_tokens()

    w, h = 520, 320
    pm = QPixmap(w, h)
    pm.fill(QColor(t["surface"]))
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(t["lineStrong"]), 1))
    painter.drawRect(QRectF(0.5, 0.5, w - 1, h - 1))
    painter.drawPixmap(28, 72, design_look.logoPixmap(112))

    def write(rect: QRectF, text: str, size: str, colour: str, bold=False):
        font = QFont(painter.font())
        font.setPixelSize(design_look.sizePx(size))
        font.setBold(bold)
        painter.setFont(font)
        painter.setPen(QColor(t[colour]))
        painter.drawText(rect, Qt.AlignmentFlag.AlignLeft
                         | Qt.AlignmentFlag.AlignVCenter, text)

    write(QRectF(164, 84, w - 184, 48), APP_NAME, "display", "ink", bold=True)
    write(QRectF(164, 132, w - 184, 28), APP_TAGLINE, "read", "inkSoft")
    write(QRectF(28, h - 40, w - 56, 20),
          f"v{APP_VERSION} · data © OpenStreetMap contributors",
          "note", "inkSoft")
    painter.end()
    return pm
