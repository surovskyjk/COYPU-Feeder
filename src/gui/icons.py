# Taken over from COYPU Speed (icons.py), the icons only Feeder needs are at the end of each list.
# Line icons, the shared ones from the COYPU UI manual and the few only this application needs
from PySide6.QtCore import QLineF, QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QCommonStyle, QProxyStyle, QStyle

from gui import design_look

# Nominal size the SVG markup below is authored against
ICON_VIEWBOX = 24

# Size the generated pixmaps are rasterised at before Qt scales them down
ICON_RENDER_SIZE = 64

# Names used by the application and the shared icon of the manual each of them stands for
SHARED_ICONS = {
    "open": "open",
    "openText": "file",
    "append": "add",
    "clean": "delete",
    "calculate": "calculate",
    "run": "play",
    "clock": "time",
    "direction": "direction",
    "settings": "settings",
    "vehicle": "vehicle",
    "stops": "stop",
    "report": "report",
    "export": "export",
    "import": "import",
    "save": "save",
    "saveAs": "save-as",
    "help": "help",
    "search": "search",
    "layers": "layers",
    "measure": "measure",
    "resetView": "fit",
    "highlight": "edit",
    "close": "close",
    "detach": "link",
    "newProject": "file",
    "library": "library",
    "edit": "edit",
    "optimize": "alignment",
    "remove": "remove",
    "time": "time",
    "delete": "delete",
    "project": "project",
    "link": "link",
    "stop": "stop",
    "alignment": "alignment",
    "add": "add",
    "left": "left",
    "right": "right",
    "more": "more",
    "copy": "copy",
    "guide": "guide",
    "check": "check",
    "undo": "undo",
    "scenario": "scenario",
    "show": "show",
    "home": "home",
    "folder": "project",
    "file": "file",
    "redo": "redo",
    "showAlignment": "alignment",
    "externalLink": "link",
    "download": "import",
    "municipality": "home",
}

# Icons the manual does not have, drawn on its grid of 24 px. The placeholders are filled in by the factory
ICON_BODIES = {
    "openLandxml": "<path d='M4 4h11l5 5v11H4z'/><path d='M15 4v5h5'/><path d='M8 13l-2 2 2 2'/><path d='M13 13l2 2-2 2'/>",
    "openTtp": "<path d='M4 4h11l5 5v11H4z'/><path d='M15 4v5h5'/><path d='M8 14h8'/><path d='M8 17h5'/>",
    "appendLandxml": "<path d='M4 4h9l4 4v5'/><path d='M4 4v16h7'/><path d='M17 15v6'/><path d='M14 18h6'/>",
    "appendTtp": "<path d='M4 4h9l4 4v5'/><path d='M4 4v16h7'/><path d='M7 12h6'/><path d='M17 15v6'/><path d='M14 18h6'/>",
    "cleanPart": "<path d='M4 7h16'/><path d='M9 7V4h6v3'/><path d='M6 7l1 13h10l1-13'/><path d='M10 11v6'/>",
    "calculateAlt": "<rect x='4' y='3' width='16' height='18' rx='2'/><path d='M8 7h8'/><path d='M8 12h8'/><path d='M8 16h4'/>",
    "map": "<path d='M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z'/><path d='M9 4v14'/><path d='M15 6v14'/>",
    "exit": "<path d='M10 4H5v16h5'/><path d='M15 8l4 4-4 4'/><path d='M19 12H9'/>",
    "viewMap": "<circle cx='12' cy='12' r='9'/><path d='M3 12h18'/><path d='M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18z'/>",
    "viewReport": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M7 9h10'/><path d='M7 13h10'/><path d='M7 17h6'/>",
    "layout": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M9 4v16'/><path d='M9 12h12'/>",
    "resetLayout": "<path d='M20.5 13a8.5 8.5 0 1 1-2.5-7'/><path d='M20 3v5h-5'/><path d='M3.5 11a8.5 8.5 0 0 0 2.5 7'/>",
    "foldAll": "<path d='M6 9l6-5 6 5'/><path d='M6 15l6 5 6-5'/><path d='M3 12h18'/>",
    "unfoldAll": "<path d='M6 5l6 5 6-5'/><path d='M6 19l6-5 6 5'/><path d='M3 12h18'/>",
    "themeAuto": "<circle cx='12' cy='12' r='8'/><path d='M12 4a8 8 0 0 0 0 16z' fill='CURRENT' stroke='none'/>",
    "themeLight": "<circle cx='12' cy='12' r='4'/><path d='M12 2v3'/><path d='M12 19v3'/><path d='M2 12h3'/><path d='M19 12h3'/><path d='M5 5l2 2'/><path d='M17 17l2 2'/><path d='M19 5l-2 2'/><path d='M7 17l-2 2'/>",
    "themeDark": "<path d='M20 14a8 8 0 1 1-10-10a7 7 0 0 0 10 10z'/>",
    "units": "<path d='M4 8h16'/><path d='M4 16h16'/><path d='M8 5v6'/><path d='M16 13v6'/>",
    "panel": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M3 9h18'/>",
    "zoomIn": "<circle cx='11' cy='11' r='7'/><path d='M16 16l5 5'/><path d='M11 8v6'/><path d='M8 11h6'/>",
    "zoomOut": "<circle cx='11' cy='11' r='7'/><path d='M16 16l5 5'/><path d='M8 11h6'/>",
    "pan": "<path d='M12 3v18'/><path d='M3 12h18'/><path d='M9 6l3-3 3 3'/><path d='M9 18l3 3 3-3'/><path d='M6 9l-3 3 3 3'/><path d='M18 9l3 3-3 3'/>",
    "exportImage": "<rect x='3' y='4' width='18' height='14' rx='2'/><path d='M3 15l5-4 4 3 3-3 6 5'/><circle cx='9' cy='9' r='1.5'/>",
    "expand": "<path d='M4 10V4h6'/><path d='M20 14v6h-6'/><path d='M4 4l7 7'/><path d='M20 20l-7-7'/>",
    "railway": "<path d='M7 3v18'/><path d='M17 3v18'/><path d='M4 8h16'/><path d='M4 13h16'/><path d='M4 18h16'/>",
    "style": "<path d='M4 18c4 0 4-12 8-12s4 12 8 12'/>",
    "station": "<path d='M4 21h16'/><path d='M6 21V11l6-5 6 5v10'/><path d='M10 21v-6h4v6'/>",
    "details": "<circle cx='12' cy='12' r='9'/><path d='M12 11v5'/><path d='M12 8h.01'/>",
    "grid": "<path d='M3 9h18'/><path d='M3 15h18'/><path d='M9 3v18'/><path d='M15 3v18'/>",
    "float": "<rect x='4' y='7' width='13' height='13' rx='1'/><path d='M8 7V4h12v12h-3'/>",
    "batch": "<rect x='3' y='4' width='18' height='4' rx='1'/><rect x='3' y='10' width='18' height='4' rx='1'/><rect x='3' y='16' width='18' height='4' rx='1'/>",
    "dashboard": "<path d='M4 20V10'/><path d='M10 20V4'/><path d='M16 20V13'/><path d='M20 20H4'/>",
    "merge": "<path d='M4 5l9 7'/><path d='M4 19l9-7'/><path d='M13 12h7'/><path d='M17 8l3 4-3 4'/>",
    "split": "<path d='M3 18l9-10 9 10'/><circle cx='12' cy='8' r='2.5'/><path d='M12 14v7'/>",
    "trimStart": "<path d='M9 4v16'/><path d='M9 12h12'/><path d='M3 12h1'/><path d='M6 12h1'/>",
    "trimEnd": "<path d='M15 4v16'/><path d='M3 12h12'/><path d='M17 12h1'/><path d='M20 12h1'/>",
    "pin": "<path d='M12 3a6 6 0 0 1 6 6c0 4-6 12-6 12S6 13 6 9a6 6 0 0 1 6-6z'/><circle cx='12' cy='9' r='2'/>",
}

# Icons whose glyph should always be tinted with the accent colour instead
ACCENT_ICONS = ("run", "calculate", "calculateAlt")

# Smallest width in which the dash pattern of a series is still told apart, in viewbox units
LINE_SAMPLE_WIDTH = 3.0

# Icon size given to the dock widget title bar buttons
DOCK_TITLE_ICON_SIZE = 18

# Margin kept around the dock widget title bar buttons
DOCK_TITLE_BUTTON_MARGIN = 4


class IconFactory:
    def __init__(self):
        self.cache = {}

    # Drop every previously rendered icon, the next ones take the colours of the active look
    def applyTheme(self):
        self.cache.clear()

    # Return a cached QIcon for one of the shared or own icon names
    def icon(self, name):
        cacheKey = ("icon", name)
        if cacheKey not in self.cache:
            tokens = design_look.currentTokens()
            self.cache[cacheKey] = self.renderIcon(
                name, tokens["accent"] if name in ACCENT_ICONS else tokens["ink"], tokens["inkOff"])
        return self.cache[cacheKey]

    # Draw one icon in its colour and in the colour of a command that is not available
    def renderIcon(self, name, colour, disabledColour):
        icon = QIcon()
        for iconColour, iconMode in ((colour, QIcon.Mode.Normal), (disabledColour, QIcon.Mode.Disabled)):
            markup = self.markupFor(name, iconColour)
            if markup:
                icon.addPixmap(self.renderMarkup(markup), iconMode)
        return icon

    # SVG document of one icon in one colour, empty for an unknown name
    def markupFor(self, name, colour):
        if name in SHARED_ICONS:
            return design_look.iconMarkup(SHARED_ICONS[name], colour)
        body = ICON_BODIES.get(name)
        if body is None:
            return ""
        strokeWidth = design_look.currentTokens()["control"]["iconStroke"]
        return (
            f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {ICON_VIEWBOX} {ICON_VIEWBOX}' "
            f"fill='none' stroke='{colour}' stroke-width='{strokeWidth}' "
            f"stroke-linecap='round' stroke-linejoin='round'>"
            f"{body.replace('CURRENT', colour)}</svg>"
        )

    # Rasterise one SVG document, Qt scales the pixmap down to the size of the button
    def renderMarkup(self, markup):
        pixmap = QPixmap(ICON_RENDER_SIZE, ICON_RENDER_SIZE)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        QSvgRenderer(markup.encode("utf-8")).render(painter)
        painter.end()
        return pixmap

    # Sample of the line a data series is drawn with, so its button works as the legend too
    def lineSample(self, pen):
        cacheKey = ("line", pen.color().name(), pen.widthF(), tuple(pen.dashPattern()))
        if cacheKey not in self.cache:
            size = ICON_RENDER_SIZE
            pixmap = QPixmap(size, size)
            pixmap.fill(Qt.GlobalColor.transparent)

            samplePen = type(pen)(pen)
            samplePen.setCosmetic(False)
            samplePen.setWidthF(LINE_SAMPLE_WIDTH * pen.widthF())
            painter = QPainter(pixmap)
            painter.setPen(samplePen)
            painter.drawLine(QLineF(0, size / 2, size, size / 2))
            painter.end()
            self.cache[cacheKey] = QIcon(pixmap)
        return self.cache[cacheKey]

    # Close glyph used by the dock widget title bars
    def closeIcon(self):
        return self.icon("close")

    # Float or restore glyph used by the dock widget title bars
    def floatIcon(self):
        return self.icon("float")


# Shared factory so every module renders icons from the same theme state
iconFactory = IconFactory()


class CoypuProxyStyle(QProxyStyle):
    # Swap the dock title bar glyphs without giving up the native title bar behaviour
    def standardIcon(self, standardIcon, option=None, widget=None):
        if standardIcon == QStyle.StandardPixmap.SP_TitleBarCloseButton:
            return iconFactory.closeIcon()
        if standardIcon == QStyle.StandardPixmap.SP_TitleBarNormalButton:
            return iconFactory.floatIcon()

        wrappedStyle = self.wrappedStyle()
        if wrappedStyle is None:
            return QCommonStyle.standardIcon(self, standardIcon, option, widget)
        return wrappedStyle.standardIcon(standardIcon, option, widget)

    # Enlarge only the dock title bar buttons so the close target stays clickable
    def pixelMetric(self, metric, option=None, widget=None):
        if metric == QStyle.PixelMetric.PM_SmallIconSize and self.isDockTitleButton(widget):
            return DOCK_TITLE_ICON_SIZE
        if metric == QStyle.PixelMetric.PM_DockWidgetTitleBarButtonMargin:
            return DOCK_TITLE_BUTTON_MARGIN

        wrappedStyle = self.wrappedStyle()
        if wrappedStyle is None:
            return QCommonStyle.pixelMetric(self, metric, option, widget)
        return wrappedStyle.pixelMetric(metric, option, widget)

    # Buttons of a window carry words only, the coloured icons of the system do not belong to the look
    def styleHint(self, hint, option=None, widget=None, returnData=None):
        if hint == QStyle.StyleHint.SH_DialogButtonBox_ButtonsHaveIcons:
            return 0

        wrappedStyle = self.wrappedStyle()
        if wrappedStyle is None:
            return QCommonStyle.styleHint(self, hint, option, widget, returnData)
        return wrappedStyle.styleHint(hint, option, widget, returnData)

    # Return the wrapped style, or None when delegating to it would recurse
    def wrappedStyle(self):
        # An unset base resolves back to this proxy, so super would never terminate
        baseStyle = self.baseStyle()
        if baseStyle is None or baseStyle is self:
            return None
        return baseStyle

    # True when the widget is one of the buttons Qt places on a dock title bar
    def isDockTitleButton(self, widget):
        if widget is None:
            return False
        try:
            return widget.metaObject().className() == "QDockWidgetTitleButton"
        except RuntimeError:
            # The underlying C++ widget can already be gone during teardown
            return False


# Build a small QIcon for a plain glyph name, kept for call site readability
def makeIcon(name):
    return iconFactory.icon(name)


# Icon for a filled button, in the colour of the text on the fill
def makeIconOnFill(name):
    tokens = design_look.currentTokens()
    cacheKey = ("onFill", name)
    if cacheKey not in iconFactory.cache:
        iconFactory.cache[cacheKey] = iconFactory.renderIcon(name, tokens["onFill"], tokens["inkOff"])
    return iconFactory.cache[cacheKey]


# One of the signs of the manual as an icon, in the colour its meaning has
def makeSign(name, colourName="warning"):
    cacheKey = ("sign", name, colourName)
    if cacheKey not in iconFactory.cache:
        markup = design_look.iconMarkup(f"signs/{name}", design_look.currentTokens()[colourName])
        iconFactory.cache[cacheKey] = QIcon(iconFactory.renderMarkup(markup))
    return iconFactory.cache[cacheKey]


# Build the line sample of a data series, kept for call site readability
def makeLineSample(pen):
    return iconFactory.lineSample(pen)


# Icon size the ribbon uses for its large buttons
def ribbonIconSize():
    return QSize(24, 24)
