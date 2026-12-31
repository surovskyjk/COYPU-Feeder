# Theme manager - OS theme detection, manual override and instant application.
# Taken over from COYPU Speed (theme_manager.py) without pyqtgraph, which Feeder does not use.
# The rules at the end of buildStyleSheet belong to Feeder
import sys

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory

from coypu_ui import coypu_tokens
from gui import design_look, icons

# Theme mode identifiers persisted in QSettings
MODE_AUTO = "auto"
MODE_LIGHT = "light"
MODE_DARK = "dark"

# Looks that refine the light mode. They are stored apart from the mode, so project files and
# presets keep the three mode values every released version understands
VARIANT_NONE = ""
VARIANTS = (VARIANT_NONE, design_look.THEME_PAPER, design_look.THEME_CONTRAST)

# Style the proxy wraps when the current one cannot be identified by name
DEFAULT_STYLE_KEY = "Fusion"


class ThemeManager(QObject):
    # Emitted after a theme switch so widgets can restyle themselves
    themeChanged = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        # Light until the saved choice of the user is applied
        self.currentMode = MODE_LIGHT
        self.currentVariant = VARIANT_NONE
        self.currentAccent = design_look.DEFAULT_ACCENT
        self.currentSeriesPalette = design_look.DEFAULT_SERIES_PALETTE
        self.currentTokens = design_look.currentTokens()
        self.isDarkActive = False
        self.proxyStyle = None

        self.installProxyStyle()
        if QApplication.instance() is not None:
            design_look.installFont(QApplication.instance())

        # React to OS level colour scheme changes while running in auto mode
        styleHints = QGuiApplication.styleHints()
        if hasattr(styleHints, "colorSchemeChanged"):
            styleHints.colorSchemeChanged.connect(self.onSystemSchemeChanged)

    # Wrap the active style so the dock title bars get the generated glyphs
    def installProxyStyle(self):
        app = QApplication.instance()
        if app is None or self.proxyStyle is not None:
            return

        currentStyle = app.style()

        # Wrapping our own proxy again would make it delegate to itself
        if isinstance(currentStyle, icons.CoypuProxyStyle):
            self.proxyStyle = currentStyle
            return

        # The key overload gives the proxy a private base that setStyle cannot delete
        self.proxyStyle = icons.CoypuProxyStyle(self.resolveStyleKey(currentStyle))
        app.setStyle(self.proxyStyle)

    # Name of the style the proxy should wrap, falling back to a always present one
    def resolveStyleKey(self, currentStyle):
        availableKeys = {key.lower(): key for key in QStyleFactory.keys()}

        currentKey = currentStyle.objectName() if currentStyle is not None else ""
        return availableKeys.get(currentKey.lower(), DEFAULT_STYLE_KEY)

    # Return True when the operating system currently reports a dark scheme
    def detectSystemDark(self):
        # Qt does not clear a previous override synchronously, so ask the OS first
        registryValue = self.readWindowsAppsUseLightTheme()
        if registryValue is not None:
            return registryValue == 0

        styleHints = QGuiApplication.styleHints()
        if hasattr(styleHints, "colorScheme"):
            scheme = styleHints.colorScheme()
            if scheme == Qt.ColorScheme.Dark:
                return True
            if scheme == Qt.ColorScheme.Light:
                return False

        # Fallback for platforms that do not report a colour scheme
        palette = QGuiApplication.palette()
        return palette.color(QPalette.ColorRole.Window).lightness() < 128

    # Read the Windows personalisation flag, returns None on other platforms
    def readWindowsAppsUseLightTheme(self):
        if not sys.platform.startswith("win"):
            return None
        try:
            import winreg
            keyPath = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, keyPath) as registryKey:
                value, _ = winreg.QueryValueEx(registryKey, "AppsUseLightTheme")
                return int(value)
        except (OSError, ValueError):
            return None

    # Slot for the OS scheme signal, only relevant while the mode is auto
    def onSystemSchemeChanged(self, scheme=None):
        if self.currentMode == MODE_AUTO:
            self.applyTheme(MODE_AUTO)

    # Resolve the requested mode into an effective dark or light decision
    def resolveDark(self, mode):
        if mode == MODE_DARK:
            return True
        if mode == MODE_LIGHT:
            return False
        return self.detectSystemDark()

    # Theme of the manual that the mode and its variant stand for
    def resolveThemeName(self):
        if self.isDarkActive:
            return design_look.THEME_DARK
        if self.currentMode == MODE_LIGHT and self.currentVariant:
            return self.currentVariant
        return design_look.THEME_LIGHT

    # Follow the font size of Preferences, the next applyTheme draws with it
    def setTextScale(self, textScale):
        design_look.activeLook.setTextScale(textScale)
        self.currentTokens = design_look.currentTokens()
        if QApplication.instance() is not None:
            design_look.installFont(QApplication.instance())

    # Change the accent and the chart colours, both are independent of the theme
    def applyColours(self, accent=None, seriesPalette=None):
        self.currentAccent = accent or self.currentAccent
        self.currentSeriesPalette = seriesPalette or self.currentSeriesPalette
        self.applyTheme(self.currentMode)

    # Apply a theme mode across the whole application and notify listeners. A caller that names
    # no variant, such as a project file, keeps the one the user has chosen
    def applyTheme(self, mode, variant=None):
        self.currentMode = mode
        if variant is not None:
            self.currentVariant = variant

        app = QApplication.instance()
        if app is None:
            return

        # Clear any previous override first so auto mode reads the real OS scheme
        styleHints = QGuiApplication.styleHints()
        if hasattr(styleHints, "setColorScheme"):
            if mode == MODE_AUTO:
                styleHints.setColorScheme(Qt.ColorScheme.Unknown)
            elif mode == MODE_DARK:
                styleHints.setColorScheme(Qt.ColorScheme.Dark)
            else:
                styleHints.setColorScheme(Qt.ColorScheme.Light)

        self.isDarkActive = self.resolveDark(mode)
        design_look.activeLook.apply(self.resolveThemeName(), self.currentAccent,
                                     self.currentSeriesPalette)
        self.currentTokens = design_look.currentTokens()

        # The dock buttons ask for their icons while the style sheet is applied, so the old ones go first
        icons.iconFactory.applyTheme()

        app.setPalette(coypu_tokens.palette(self.currentTokens))
        app.setStyleSheet(self.buildStyleSheet())

        self.themeChanged.emit(mode)

    # Style sheet of the manual, followed by the few widgets only this application has
    def buildStyleSheet(self):
        tokens = self.currentTokens
        sizes, accent, line = tokens["size"], tokens["accent"], tokens["line"]
        arrow, arrowOff = tokens["inkSoft"], tokens["inkOff"]
        pictures = (design_look.manualRoot() / "qt").as_posix()
        return coypu_tokens.style_sheet(tokens) + f"""
* {{
    font-size: {sizes['label']}px;
}}
QLabel[aboutLetter="true"] {{
    color: {accent};
    font-weight: 600;
}}
QLabel[role="title"] {{
    font-size: {sizes['title']}px;
}}
QLabel[role="note"], QToolButton {{
    font-size: {sizes['note']}px;
}}
QTabBar::tab {{
    padding: 6px 12px 4px;
}}
QTabBar::tab:selected:focus {{
    border: 2px solid {accent};
    border-bottom: 3px solid {accent};
    padding: 4px 10px;
}}
QPushButton {{
    padding: 4px 10px;
}}
QPushButton:focus {{
    padding: 3px 9px;
}}
QPushButton[compact="true"] {{
    font-size: {sizes['note']}px;
    padding: 2px 8px;
}}
QPushButton[compact="true"]:focus {{
    padding: 1px 7px;
}}
QPushButton[destructiveAction="true"]:enabled {{
    color: {tokens['error']};
}}
QToolButton[header="true"] {{
    border: none;
    font-size: {sizes['label']}px;
    font-weight: 600;
    padding: 2px;
}}
QToolButton[header="true"]:checked {{
    background: transparent;
}}
QToolButton[header="true"]:focus {{
    border: 2px solid {accent};
    padding: 0px;
}}
QPlainTextEdit[code="true"] {{
    font-family: Consolas, "DejaVu Sans Mono", monospace;
    font-size: {sizes['note']}px;
}}
QLineEdit, QComboBox {{
    padding: 3px 8px;
}}
QLineEdit:focus, QComboBox:focus {{
    padding: 2px 7px;
}}
QHeaderView::section {{
    padding: 4px;
}}
QTableView, QTableView QHeaderView::section {{
    font-size: {sizes['note']}px;
}}
QTableView::item {{
    padding: 4px;
}}
QListView::item, QTreeView::item {{
    padding: 3px 4px;
}}
QScrollArea, QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
#ribbonBar {{
    background: {tokens['surface']};
}}
#ribbonBar QTabBar::tab {{
    padding: 11px 11px 9px;
}}
#ribbonBar QTabBar::tab:selected:focus {{
    padding: 9px;
}}
#ribbonRow {{
    background: {tokens['sunken']};
    border-top: 1px solid {line};
    border-bottom: 1px solid {tokens['lineStrong']};
}}
QFrame[ribbonSeparator="true"] {{
    background: {line};
    border: none;
}}
QLabel[appName="true"] {{
    font-size: {sizes['title']}px;
}}
QToolButton[ribbonCommand="true"] {{
    font-size: {sizes['label']}px;
    padding: 4px 6px;
}}
QToolButton[ribbonCommand="true"]:focus {{
    padding: 3px 5px;
}}
QToolButton[ribbonCommand="true"][popupMode="2"] {{
    padding-right: 22px;
}}
QToolButton[ribbonCommand="true"][popupMode="2"]:focus {{
    padding-right: 21px;
}}
QToolButton[ribbonCommand="true"]::menu-indicator {{
    image: url("{pictures}/down-{tokens['side']}.svg");
    subcontrol-origin: padding;
    subcontrol-position: bottom right;
    width: 14px;
    height: 14px;
    right: 8px;
    bottom: 10px;
}}
QToolButton[square="true"] {{
    background: {tokens['surface']};
    border: 1px solid {tokens['lineStrong']};
    padding: 2px 3px;
}}
QToolButton[square="true"]:hover {{
    background: {tokens['hover']};
}}
QToolButton[square="true"]:disabled {{
    border-color: {line};
}}
QToolButton[square="true"]:focus {{
    border: 2px solid {accent};
    padding: 1px 2px;
}}
QPushButton[segment][compact="true"] {{
    padding: 2px 7px;
}}
QPushButton[segment][compact="true"]:focus {{
    padding: 1px 6px;
}}
QLabel[columnTitle="true"] {{
    font-weight: 600;
}}
QWidget[panelBody="true"] {{
    background: {tokens['surface']};
}}
QStackedWidget#sidePanel {{
    background: {tokens['surface']};
}}
QLabel[soft="true"] {{
    color: {tokens['inkSoft']};
}}
QSplitter::handle {{
    background: {tokens['lineStrong']};
}}
QSplitter::handle:hover {{
    background: {accent};
}}
QTableView[frameless="true"] {{
    border: none;
    gridline-color: transparent;
}}
QTableView QDoubleSpinBox[resting="true"] {{
    background: transparent;
    border: 1px solid transparent;
    font-weight: 400;
}}
QTableView QDoubleSpinBox[resting="true"]:focus {{
    background: {tokens['surface']};
    border: 2px solid {accent};
}}
QStatusBar {{
    background: {tokens['sunken']};
    border-top: 1px solid {tokens['lineStrong']};
}}
QStatusBar::item {{
    border: none;
}}
QStatusBar QLabel[saveState="true"] {{
    color: {tokens['ink']};
    font-weight: 600;
}}
QStatusBar QLabel[tone="warn"] {{
    color: {tokens['warning']};
}}
QStatusBar QLabel[tone="error"] {{
    color: {tokens['error']};
}}
QStatusBar QPushButton {{
    background: transparent;
    border: 1px solid transparent;
    color: {tokens['warning']};
}}
QStatusBar QPushButton:hover {{
    background: {tokens['hover']};
}}
QStatusBar QLabel {{
    padding: 0px 10px;
}}
QLabel[errorState="true"] {{
    color: {tokens['error']};
}}
/* The manual draws number fields without arrows. Feeder keeps them, because radii are tuned by
   small steps while the map shows the result. The room and the arrows must be given explicitly,
   a styled field gets no usable ones from the system */
QSpinBox, QDoubleSpinBox {{
    padding: 3px 8px;
    padding-right: 18px;
}}
QSpinBox:focus, QDoubleSpinBox:focus {{
    padding: 2px 7px;
    padding-right: 17px;
}}
QTableView QDoubleSpinBox, QTableView QDoubleSpinBox:focus {{
    font-size: {sizes['note']}px;
    padding: 1px 16px 1px 4px;
}}
QTableView QDoubleSpinBox[resting="true"], QTableView QDoubleSpinBox[resting="true"]:focus {{
    padding: 1px 3px 1px 4px;
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 16px;
    height: 12px;
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 16px;
    height: 12px;
}}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover,
QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{
    background: {tokens['hover']};
}}
QSpinBox::up-button:pressed, QDoubleSpinBox::up-button:pressed,
QSpinBox::down-button:pressed, QDoubleSpinBox::down-button:pressed {{
    background: {line};
}}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
    image: none;
    width: 0; height: 0;
    border-left: 3px solid transparent;
    border-right: 3px solid transparent;
    border-bottom: 4px solid {arrow};
}}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
    image: none;
    width: 0; height: 0;
    border-left: 3px solid transparent;
    border-right: 3px solid transparent;
    border-top: 4px solid {arrow};
}}
QSpinBox::up-arrow:disabled, QDoubleSpinBox::up-arrow:disabled {{
    border-bottom-color: {arrowOff};
}}
QSpinBox::down-arrow:disabled, QDoubleSpinBox::down-arrow:disabled {{
    border-top-color: {arrowOff};
}}
"""

    # Convenience accessor used by widgets that need a single token
    def token(self, name):
        return self.currentTokens[name]
