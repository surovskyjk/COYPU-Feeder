# Taken over from COYPU Speed (design_look.py), only the folder, the logo and the text scale differ.
# The one place through which colours, sizes, the font, icons and the logo of the COYPU UI manual
# reach the application. The values themselves live in coypu_ui and are never retyped here
import sys
from pathlib import Path

from PySide6.QtCore import QSize
from PySide6.QtGui import QFont, QFontDatabase, QIcon

from coypu_ui import coypu_tokens


# Folder of the copied manual. A frozen application keeps it beside its other data
def manualRoot():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "coypu_ui"
    return Path(coypu_tokens.__file__).resolve().parent


THEME_LIGHT = "light"
THEME_PAPER = "paper"
THEME_DARK = "dark"
THEME_CONTRAST = "contrast"
THEMES = (THEME_LIGHT, THEME_PAPER, THEME_DARK, THEME_CONTRAST)

ACCENTS = ("blue", "teal", "violet", "graphite")
SERIES_PALETTES = ("calm", "colourful", "mono")

DEFAULT_ACCENT = ACCENTS[0]
DEFAULT_SERIES_PALETTE = SERIES_PALETTES[0]

# Logo drawings by the size they are meant for, the manual simplifies the small ones
LOGO_FILES = ((16, "icon-16"), (24, "icon-small"), (32, "icon-small"),
              (48, "icon"), (64, "icon"), (128, "icon"), (256, "icon"))


# Theme, accent and chart colours currently in force, replaced as a whole on every switch
class ActiveLook:
    def __init__(self):
        self.textScale = 1.0
        self.apply(THEME_LIGHT, DEFAULT_ACCENT, DEFAULT_SERIES_PALETTE)

    def apply(self, theme, accent, seriesPalette):
        self.theme = theme
        self.accent = accent
        self.seriesPalette = seriesPalette
        self.tokens = coypu_tokens.tokens(theme, accent, seriesPalette)
        self.tokens["size"] = {name: max(1, round(size * self.textScale))
                               for name, size in self.tokens["size"].items()}

    # Every text size of the manual follows the font size the user chose in Preferences
    def setTextScale(self, textScale):
        self.textScale = textScale
        self.apply(self.theme, self.accent, self.seriesPalette)


activeLook = ActiveLook()


# Tokens of the active look, used by a widget themed before the theme manager reached it
def currentTokens():
    return activeLook.tokens


# Tokens of the light look with the active accent and chart colours. The map is drawn from them,
# because its ground is the tiles of the base map and not the theme
def mapTokens():
    return groundTokens(False)


# The same for a ground known to be light or dark, such as an aerial photo
def groundTokens(isDark):
    return coypu_tokens.tokens(THEME_DARK if isDark else THEME_LIGHT, activeLook.accent,
                               activeLook.seriesPalette)


# Accent colours of one name, for scales that must differ from the accent the user chose
def accentColours(name, side):
    return coypu_tokens.DATA["accents"][name][side]


# Load the bundled font and make it the default, so painted text uses it as well as widgets
def installFont(app):
    for fontPath in sorted((manualRoot() / "fonts").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(fontPath))
    fontTokens = activeLook.tokens["font"]
    font = QFont([fontTokens["ui"], *fontTokens["fallback"]])
    font.setPixelSize(sizePx("label"))
    app.setFont(font)


# Text size in pixels by the name the manual gives it
def sizePx(name):
    return activeLook.tokens["size"][name]


# Markup of a shared icon in one colour. Qt does not know currentColor, so it is replaced first
def iconMarkup(name, colour):
    iconPath = manualRoot() / "icons" / f"{name}.svg"
    return iconPath.read_text(encoding="utf-8").replace("currentColor", colour)


# The logo beside the name of the application, in the drawing made for the ground of the active look
def logoPixmap(size, pixelRatio=1.0):
    folder = "icon-window-on-dark" if activeLook.tokens["side"] == "dark" else "icon-window"
    logoPath = manualRoot() / "logo" / folder / "feeder.svg"
    return QIcon(str(logoPath)).pixmap(QSize(size, size), pixelRatio)


# The large logo of the About window, the one place in the app with orange teeth
def aboutLogo(size, pixelRatio=1.0):
    logoPath = manualRoot() / "logo" / "icon" / "feeder.svg"
    return QIcon(str(logoPath)).pixmap(QSize(size, size), pixelRatio)


# Icon of the application in every size the system asks for
def applicationIcon():
    icon = QIcon()
    for size, folder in LOGO_FILES:
        logoPath = manualRoot() / "logo" / folder / "feeder.svg"
        icon.addPixmap(QIcon(str(logoPath)).pixmap(size, size))
    return icon
