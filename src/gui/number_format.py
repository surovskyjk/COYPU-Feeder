# The one place that writes numbers, chainages and running times the way the active language does.
# Files and exports never go through here, they keep the decimal point.
import math
import re

from PySide6.QtCore import QLocale
from PySide6.QtWidgets import QDoubleSpinBox

from i18n import tr

NARROW_SPACE = "\u202f"
MINUS_SIGN = "\u2212"
NO_VALUE_TEXT = "–"

# Decimal mark, thousands separator and Qt locale of every language, the default applies to the rest
LANGUAGE_FORMATS = {
    "cz": (",", NARROW_SPACE, "cs_CZ"),
    "en": (".", ",", "en_GB"),
    "de": (",", NARROW_SPACE, "de_DE"),
}
# Until main.py sets the language of the interface
DEFAULT_LANGUAGE_CODE = "en"

PLAIN_NUMBER = re.compile(r"[-+]?\d+(?:\.\d+)?")
ENGLISH_THOUSANDS = re.compile(r"[-+]?\d{1,3}(?:,\d{3})+(?:\.\d+)?")

activeLanguageCode = DEFAULT_LANGUAGE_CODE


# Choose the language every later call writes in
def setLanguage(languageCode):
    global activeLanguageCode
    activeLanguageCode = languageCode if languageCode in LANGUAGE_FORMATS else DEFAULT_LANGUAGE_CODE


def decimalMark():
    return LANGUAGE_FORMATS[activeLanguageCode][0]


def thousandsSeparator():
    return LANGUAGE_FORMATS[activeLanguageCode][1]


# Code of the Qt translation file for the standard buttons and menus
def qtLocaleName():
    return LANGUAGE_FORMATS[activeLanguageCode][2]


# Turn a number already written with a decimal point into the form of the active language
def localise(text):
    text = str(text)
    if not PLAIN_NUMBER.fullmatch(text):
        return text
    sign = ""
    if text[0] in "+-":
        sign = MINUS_SIGN if text[0] == "-" else "+"
        text = text[1:]
    whole, point, fraction = text.partition(".")
    grouped = f"{int(whole):,}".replace(",", thousandsSeparator())
    return sign + grouped + (decimalMark() + fraction if point else "")


# Number with a fixed count of decimals, a dash when the value is unknown
def number(value, decimals=0, isSigned=False):
    if value is None:
        return NO_VALUE_TEXT
    value = float(value)
    if not math.isfinite(value):
        return NO_VALUE_TEXT
    text = f"{value:+.{decimals}f}" if isSigned else f"{value:.{decimals}f}"
    # A value that rounds to zero carries no sign
    if not any(digit in text for digit in "123456789"):
        text = text.lstrip("+-")
    return localise(text)


# Place on the line, the unit stands in front of the number
def chainage(stationKm, decimals=3):
    return f"km {number(stationKm, decimals)}"


# Range of chainages as a value
def chainageRange(startKm, endKm):
    return f"km {number(startKm, 3)}–{number(endKm, 3)}"


# True as soon as one of the times needs hours, a whole column then shares that form
def needsHours(secondsList):
    return any(seconds is not None and seconds >= 3600.0 for seconds in secondsList)


# Running time as min:s or h:min:s, seconds are cut as they always were
def runningTime(seconds, noDataText=NO_VALUE_TEXT, withHours=None):
    if seconds is None:
        return noDataText
    total = int(max(0.0, seconds))
    if withHours is None:
        withHours = needsHours([seconds])
    if withHours:
        return f"{total // 3600}:{total % 3600 // 60:02d}:{total % 60:02d}"
    return f"{total // 60}:{total % 60:02d}"


# Unit of a running time in the form chosen for it
def runningTimeUnit(lan, withHours):
    return lan.get("unitHMinS", "h:min:s") if withHours else lan.get("unitMinS", "min:s")


# Running time standing alone, with its unit behind
def runningTimeWithUnit(lan, seconds, noDataText=NO_VALUE_TEXT):
    if seconds is None:
        return noDataText
    withHours = needsHours([seconds])
    return f"{runningTime(seconds, withHours=withHours)} {runningTimeUnit(lan, withHours)}"


# Text of an editable field: every digit is kept, only the decimal mark follows the language
def inputText(value):
    text = str(value)
    try:
        float(text)
    except ValueError:
        return text
    return text.replace(".", decimalMark())


# Text of an editable field in the form files use, unreadable text stays as it is
def fileText(text):
    try:
        parseInput(text)
    except ValueError:
        return text
    return cleanInput(text)


# Drop spaces and bring both decimal marks and the minus sign to the form float() reads
def cleanInput(text):
    cleaned = str(text).strip().replace(" ", "").replace("\u00a0", "").replace(NARROW_SPACE, "")
    cleaned = cleaned.replace(MINUS_SIGN, "-")
    # 1,650 in English could be 1650 or 1.65, so it is refused instead of guessed
    if activeLanguageCode == "en" and ENGLISH_THOUSANDS.fullmatch(cleaned):
        raise ValueError(f"ambiguous number: {text}")
    return cleaned.replace(",", ".")


# Number typed by the user with a decimal comma or a decimal point, ValueError when it is not one
def parseInput(text):
    return float(cleanInput(text))


# Spin box that shows the decimal mark of the language and accepts both when typing
class DecimalSpinBox(QDoubleSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        locale = QLocale(qtLocaleName())
        locale.setNumberOptions(QLocale.NumberOption.OmitGroupSeparator)
        self.setLocale(locale)

    # The typed text with whichever mark was used replaced by the one of the language
    def withOwnMark(self, text):
        return text.replace("," if decimalMark() == "." else ".", decimalMark())

    def validate(self, text, position):
        return super().validate(self.withOwnMark(text), position)

    def valueFromText(self, text):
        return super().valueFromText(self.withOwnMark(text))


def count(n: int, one: str, many: str) -> str:
    """'1 station', '6 stations'."""
    return f"{number(n)} {tr(one if n == 1 else many)}"
