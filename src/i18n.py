"""
The language of everything people read.

The English text stands in the code and is the key: ``tr("{0} of {1}", a, b)``
looks it up in ``translations/<language>.json`` and puts the values in. A text
without a translation stays English. Numbers with a decimal point inside a
text take the mark of the language.

Files and exports never go through here. Many texts are made when a module is
imported, so ``set_language`` comes before the first import of the interface
(main.py) and a change of the language needs a restart.
"""

from __future__ import annotations

import json
import string
from pathlib import Path

LANGUAGES = {"en": "English", "de": "Deutsch"}
DEFAULT_LANGUAGE = "en"
_FOLDER = Path(__file__).with_name("translations")

_language = DEFAULT_LANGUAGE
_texts: dict[str, str] = {}


def load_texts(code: str) -> dict[str, str]:
    path = _FOLDER / f"{code}.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def set_language(code: str):
    global _language, _texts
    _language = code if code in LANGUAGES else DEFAULT_LANGUAGE
    _texts = {} if _language == DEFAULT_LANGUAGE else load_texts(_language)


def language() -> str:
    return _language


class _Formatter(string.Formatter):
    def format_field(self, value, format_spec):
        text = format(value, format_spec)
        if _language != DEFAULT_LANGUAGE and format_spec and isinstance(value, float):
            text = text.replace(".", ",")
        return text


_formatter = _Formatter()


def tr(text: str, *values) -> str:
    text = _texts.get(text, text)
    return _formatter.format(text, *values) if values else text
