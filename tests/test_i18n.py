"""
Every text people read goes through ``i18n.tr`` and has its German form, with
the same values in it.
"""

import ast
import os
import re
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import i18n  # noqa: E402

GERMAN = i18n.load_texts("de")


def _name(call):
    return getattr(call.func, "attr", None) or getattr(call.func, "id", "")


def _texts_in_code():
    for path in SRC.rglob("*.py"):
        if "coypu_ui" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            if _name(node) == "tr":
                args = node.args[:1]
            elif _name(node) == "count" and len(node.args) == 3:
                args = node.args[1:]
            else:
                continue
            for arg in args:
                if isinstance(arg, ast.JoinedStr):
                    pytest.fail(f"{path.name}:{node.lineno} an f-string cannot "
                                "be looked up, pass its values to tr()")
                if isinstance(arg, ast.Constant):
                    yield arg.value
    from gui.map_widget import _PAGE_WORD
    page = (SRC / "gui" / "static" / "map.html").read_text(encoding="utf-8")
    yield from (word for _, word in _PAGE_WORD.findall(page))


@pytest.fixture()
def german():
    from gui import number_format as nf
    i18n.set_language("de")
    nf.setLanguage("de")
    yield
    i18n.set_language("en")
    nf.setLanguage("en")


def test_every_text_has_its_german_form_and_none_is_left_over():
    used = set(_texts_in_code())
    assert len(used) > 900
    assert sorted(used - set(GERMAN)) == []
    assert sorted(set(GERMAN) - used) == []


@pytest.mark.parametrize("english", sorted(GERMAN))
def test_both_forms_hold_the_same_values_and_edges(english):
    def values(text):
        return sorted(re.findall(r"\{[^}]*\}", text))

    german = GERMAN[english]
    assert values(english) == values(german)
    assert german.strip()
    # parts of a sentence are joined, so a space at an edge matters
    assert english[:1].isspace() == german[:1].isspace()
    assert english[-1:].isspace() == german[-1:].isspace()


def test_values_and_the_decimal_mark(german):
    assert i18n.tr("Vertex {0} moved.", 3) == "Schnittpunkt 3 wurde verschoben."
    assert "0,25°" in i18n.tr(
        "there would be a kink between {0} and {1} ({2:.2f}°)", "L1", "C1.5", 0.25)
    assert "C1.5" in i18n.tr(
        "there would be a kink between {0} and {1} ({2:.2f}°)", "L1", "C1.5", 0.25)
    from gui import number_format as nf
    assert nf.count(2, "track", "tracks") == "2 Gleise"


def test_an_unknown_language_or_text_stays_english():
    i18n.set_language("xx")
    assert i18n.language() == "en"
    assert i18n.tr("Not in the table {x}") == "Not in the table {x}"


def test_the_export_knows_its_stages_in_english():
    from gui.steps.step7_export import STAGE_PCT
    assert sorted(STAGE_PCT.values()) == [10, 40, 80, 92]
    assert any("Reconstructing geometry (1/2): x…".startswith(k) for k in STAGE_PCT)
