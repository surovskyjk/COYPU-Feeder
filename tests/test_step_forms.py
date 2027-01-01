"""
What the step panels and the windows have in common: one frame with the main
button always in reach, at most one filled button, and questions whose answers
name what happens.
"""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication, QLabel, QPushButton, QScrollArea,
)

from gui import window  # noqa: E402
from gui.steps.step1_find import Step1Find  # noqa: E402
from gui.steps.step2_section import Step2Section  # noqa: E402
from gui.steps.step3_configure import Step3Configure  # noqa: E402
from gui.steps.step4_candidates import Step4Candidates  # noqa: E402
from gui.steps.step6_crosssection import Step6CrossSection  # noqa: E402
from gui.steps.step6_stations import Step6Stations  # noqa: E402
from gui.steps.step7_export import Step7Export  # noqa: E402
from gui.steps.step8_vertical import Step8Vertical  # noqa: E402

PANELS = [Step1Find, Step2Section, Step3Configure, Step4Candidates,
          Step6Stations, Step6CrossSection, Step8Vertical, Step7Export]


@pytest.fixture(autouse=True)
def _qapp():
    yield QApplication.instance() or QApplication([])


def _filled(panel):
    return [b for b in panel.findChildren(QPushButton)
            if b.property("primary") and b.isVisible()]


def _scrolls(widget):
    while widget is not None:
        if isinstance(widget, QScrollArea):
            return True
        widget = widget.parentWidget()
    return False


@pytest.mark.parametrize("panel_class", PANELS)
def test_at_most_one_filled_button_and_it_never_scrolls_away(panel_class):
    panel = panel_class()
    panel.resize(400, 500)
    panel.show()
    filled = _filled(panel)
    assert len(filled) <= 1
    assert not any(_scrolls(b) for b in filled)
    assert all(b.text() not in ("Next", "OK", "Yes") for b in filled)


@pytest.mark.parametrize("panel_class", PANELS)
def test_the_panel_asks_for_the_width_its_form_needs(panel_class):
    """Nothing may be cut at the right edge: the app takes the width from
    minimumSizeHint, which a plain scroll area does not pass on."""
    panel = panel_class()
    panel.resize(panel.minimumSizeHint().width(), 500)
    panel.show()
    QApplication.processEvents()
    for area in panel.findChildren(_form_area()):
        assert area.widget().width() <= area.viewport().width()


def _form_area():
    from gui.steps._widgets import _FormArea
    return _FormArea


def test_tracks_cannot_be_used_without_a_selection():
    from osm.parser import Track
    panel = Step2Section()
    panel.populate([Track(way_ids=[1], nodes=[(50.0, 14.0), (50.1, 14.1)],
                          tags={}, name="A")])
    assert panel._next_btn.isEnabled() and panel._count_lbl.text() == "1 of 1 selected"
    panel._list.clearSelection()
    assert not panel._next_btn.isEnabled() and panel._next_btn.toolTip()


def test_the_commands_for_tracks_are_shown_only_in_the_ribbon():
    panel = Step2Section()
    panel.show()
    assert not panel._select_all_btn.isVisible()
    assert not panel._split_track_btn.isVisible()


def test_cross_sections_hand_the_main_button_over_to_the_result():
    panel = Step6CrossSection()
    panel.show()
    assert _filled(panel) == [panel._run_btn] and panel._skip_btn.isVisible()
    panel._on_finished([])
    assert _filled(panel) == [panel._continue_btn]
    assert not panel._skip_btn.isVisible()
    panel.prepare([], 5514)
    assert _filled(panel) == [panel._run_btn]


def _answer(press):
    """Press the button with this text in the window that opens."""
    seen = {}

    def act():
        dialog = QApplication.activeModalWidget()
        buttons = dialog.findChildren(QPushButton)
        seen["texts"] = [b.text() for b in buttons]
        seen["default"] = next((b.text() for b in buttons if b.isDefault()), None)
        next(b for b in buttons if b.text() == press).click()

    QTimer.singleShot(0, act)
    return seen


def test_a_loss_is_asked_with_the_safe_answer_ready():
    seen = _answer("Keep vertex")
    assert window.ask(None, "Delete vertex", "Delete?", "Delete vertex", "Keep vertex") is False
    assert seen == {"texts": ["Delete vertex", "Keep vertex"], "default": "Keep vertex"}
    _answer("Delete vertex")
    assert window.ask(None, "Delete vertex", "Delete?", "Delete vertex", "Keep vertex") is True


def test_choose_returns_the_answer_or_none():
    _answer("Do not save")
    assert window.choose(None, "Unsaved", "…", ["Save", "Do not save"]) == 1
    _answer("Cancel")
    assert window.choose(None, "Unsaved", "…", ["Save", "Do not save"]) is None


def test_about_spells_out_coypu_and_names_the_licences():
    from gui.dialogs import AboutDialog
    about = AboutDialog()
    text = " ".join(label.text() for label in about.findChildren(QLabel))
    for word in ("Cant", "Optimizer for", "Yielding", "Potential and",
                 "Utilization", "MIT License", "SIL OFL"):
        assert word in text


def test_enter_in_the_preferences_presses_no_button():
    from gui.dialogs import SettingsDialog
    dialog = SettingsDialog({})
    buttons = dialog.findChildren(QPushButton)
    assert buttons and not any(b.autoDefault() for b in buttons)
