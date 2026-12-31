"""
Coypu-Feeder — entry point (run from project root).
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from PySide6.QtCore import QLibraryInfo, QSettings, Qt, QTranslator
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication, QSplashScreen
import i18n

# Many texts are made when their module is imported, so the language comes
# before the first import of the interface.
i18n.set_language(QSettings("COYPU", "COYPU-Feeder").value(
    "language", i18n.DEFAULT_LANGUAGE, str))

from gui import number_format as nf
from gui.theme import (
    apply_colours, apply_font_size, apply_theme_mode, current_tokens,
)
from gui.branding import make_app_icon, make_splash_pixmap


def _translate_qt(app: QApplication):
    """The words of Qt itself: buttons of its dialogs, menus of text fields."""
    translator = QTranslator(app)
    if translator.load(f"qtbase_{i18n.language()}",
                       QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
        app.installTranslator(translator)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("COYPU Feeder")
    nf.setLanguage(i18n.language())
    _translate_qt(app)

    # Apply the saved preferences before anything is painted, so the splash
    # opens in the theme the main window will use rather than always following
    # the OS. App re-applies the same values once it exists.
    settings = QSettings("COYPU", "COYPU-Feeder")
    apply_font_size(app, int(settings.value("font_pt", 9, int)))
    apply_colours(settings.value("theme_accent", "", str),
                  settings.value("theme_series", "", str))
    apply_theme_mode(settings.value("theme_mode", "auto", str),
                     settings.value("theme_variant", "", str))

    app.setWindowIcon(make_app_icon())

    # Loading screen — visible while the heavy imports (QtWebEngine, scipy,
    # pyproj, …) and the main-window construction run.
    splash = QSplashScreen(make_splash_pixmap())
    splash.show()
    splash.showMessage(
        i18n.tr("Loading the map and the calculations…"),
        Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignRight,
        QColor(current_tokens()["inkSoft"]),
    )
    app.processEvents()

    from gui.app import App          # deferred: pulls in QtWebEngine et al.
    window = App()
    window.setWindowIcon(app.windowIcon())
    window.show()
    splash.finish(window)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
