"""Names, numbers and units follow docs/language.md of the COYPU UI manual."""
import ast
import os
import re
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from PySide6.QtGui import QValidator  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from gui import number_format as nf  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def test_numbers_in_english():
    assert nf.number(1650.25, 1) == "1,650.2"
    assert nf.number(-4.317, 2) == "−4.32"
    assert nf.number(-0.0004, 2) == "0.00"
    assert nf.number(1.73, 2, True) == "+1.73"
    assert nf.number(None) == nf.number(float("nan")) == "–"
    assert nf.chainageRange(13.3, 13.36) == "km 13.300–13.360"


def test_a_field_accepts_both_decimal_marks(app):
    spin = nf.DecimalSpinBox()
    spin.setRange(0.0, 10000.0)
    spin.setDecimals(1)
    assert spin.valueFromText("12,5") == spin.valueFromText("12.5") == 12.5


def test_an_ambiguous_number_never_turns_into_another_one(app):
    """1,650 could be 1650 or 1.65, so the field does not take it."""
    spin = nf.DecimalSpinBox()
    spin.setRange(50.0, 10000.0)
    spin.setDecimals(0)
    state = spin.validate("1,650", 5)
    state = state[0] if isinstance(state, tuple) else state
    assert state != QValidator.State.Acceptable


def _shown_strings():
    """Every string of the GUI that is not a docstring."""
    for path in sorted((SRC / "gui").rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        docs = {id(n.body[0].value) for n in ast.walk(tree)
                if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef))
                and n.body and isinstance(n.body[0], ast.Expr)}
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                    and id(node) not in docs):
                yield path.name, node.lineno, node.value


def test_no_emoji_or_arrow_in_a_text():
    signs = re.compile("[\u2190-\u21ff\u2600-\u27bf\u2b00-\u2bff\U0001f000-\U0001faff]")
    # app.py reads the sign that starts a note of the geometry module
    found = [f for f in _shown_strings()
             if signs.search(f[2]) and f[2].strip() != "⚠"]
    # The log of the console and of the map page is for developers
    assert [f for f in found if f[0] != "worker.py"] == []


def test_words_of_the_trade():
    words = re.compile(r"\b(spirals?|Spirals|arcs|polyline|RMSE|C1)\b")
    found = [f for f in _shown_strings() if words.search(f[2]) and " " in f[2]
             and "{" not in f[2]]
    assert found == []
