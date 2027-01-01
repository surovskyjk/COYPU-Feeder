"""
The parts of the main screen: ribbon, command field, workflow, strip under
the map, status bar and the filters of the element table.

`App()` itself cannot be constructed offscreen (see
`test_vertical_step_wiring.py`), so each part is tested on its own and the
wiring between them with the unbound methods of `App`.
"""

from __future__ import annotations

import os
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QAction, QKeyEvent, QWheelEvent  # noqa: E402
from PySide6.QtWidgets import QApplication, QToolButton, QWidget  # noqa: E402

from gui import app as app_module  # noqa: E402
from gui import element_table as et  # noqa: E402
from gui.app import App  # noqa: E402
from gui.command_field import CommandField  # noqa: E402
from gui.line_strip import LineStrip, nice_step, signed_curvature  # noqa: E402
from gui.ribbon import RibbonBar  # noqa: E402
from gui.status_bar import StatusBar  # noqa: E402
from gui.step_sidebar import (  # noqa: E402
    STATE_DONE, STATE_OUTDATED, STATE_WAITING, STATE_WARNING, STEPS,
)
from test_edit_history import _make_model  # noqa: E402


@pytest.fixture(autouse=True)
def _qapp():
    yield QApplication.instance() or QApplication([])


# ---------------------------------------------------------------------------
# Ribbon
# ---------------------------------------------------------------------------

def _ribbon(n: int = 12):
    window = QWidget()
    bar = RibbonBar(CommandField(window), QToolButton())
    page = bar.addPage("line", "Line")
    actions = []
    for i in range(n):
        action = QAction(f"Command number {i}", bar)
        page.addAction(action)
        actions.append(action)
    bar._keep = window
    return bar, page, actions


class TestRibbon:

    def test_a_narrow_window_scrolls_instead_of_hiding_commands(self):
        bar, page, _ = _ribbon()
        bar.resize(420, 110)
        bar.show()
        QApplication.processEvents()
        container = bar.pageStack.currentWidget()
        scroll = container.scrollArea.horizontalScrollBar()
        assert scroll.maximum() > 0
        assert not container.rightArrowButton.isHidden()
        container.scrollRight()
        assert scroll.value() > 0

    def test_a_wide_window_shows_no_arrows(self):
        bar, _page, _ = _ribbon(2)
        bar.resize(1600, 110)
        bar.show()
        QApplication.processEvents()
        container = bar.pageStack.currentWidget()
        assert container.leftArrowButton.isHidden()
        assert container.rightArrowButton.isHidden()

    def test_the_shortcut_is_in_the_tooltip(self):
        bar, page, _ = _ribbon(0)
        action = QAction("Save", bar)
        action.setShortcut("Ctrl+S")
        button = page.addAction(action)
        assert button.toolTip() == "Save (Ctrl+S)"

    def test_tab_enters_the_row_at_a_command_that_is_on(self):
        _bar, page, actions = _ribbon(4)
        actions[0].setEnabled(False)
        entry = [w for w in page.focusOrder
                 if w.focusPolicy() == Qt.FocusPolicy.TabFocus]
        assert entry == [page.focusOrder[1]]

    def test_pages_by_key(self):
        bar, _page, _ = _ribbon(1)
        bar.addPage("view", "View")
        bar.setCurrentPage("view")
        assert bar.currentPageKey() == "view"


# ---------------------------------------------------------------------------
# Command field
# ---------------------------------------------------------------------------

class TestCommandField:

    def _field(self):
        window = QWidget()
        field = CommandField(window)
        field._keep = window
        self.ran = []
        field.entries_provider = lambda: [
            ("Trim before", lambda: self.ran.append("trim")),
            ("Station Úžice", lambda: self.ran.append("station"))]
        field.refresh_entries()
        return field

    def test_a_part_of_the_name_is_enough(self):
        field = self._field()
        field._run_text("úžice")
        assert self.ran == ["station"]
        assert field.text() == ""

    @pytest.mark.parametrize("text", ["6.5", "6,5", "km 6.5"])
    def test_a_number_is_a_chainage_in_kilometres(self, text):
        field, got = self._field(), []
        field.chainage_requested.connect(got.append)
        field._run_text(text)
        assert got == [6500.0] and self.ran == []

    def test_nothing_found_is_reported(self):
        field, got = self._field(), []
        field.nothing_found.connect(got.append)
        field._run_text("xyz")
        assert got == ["xyz"]


# ---------------------------------------------------------------------------
# Strip under the map
# ---------------------------------------------------------------------------

def _strip():
    model = _make_model()
    strip = LineStrip()
    strip.resize(900, 210)
    strip.set_alignment(model.elements, model.last_stats, model.chainages_ref, 1.0)
    return strip, model


def _key(strip, key):
    strip.keyPressEvent(QKeyEvent(
        QKeyEvent.Type.KeyPress, key, Qt.KeyboardModifier.NoModifier))


class TestLineStrip:

    def test_right_is_positive_and_a_straight_is_zero(self):
        assert signed_curvature({"type": "Line"}) == (0.0, 0.0)
        model = _make_model()
        arc = next(e for e in model.elements if e["type"] == "Arc")
        a, b = signed_curvature(arc)
        assert a == b and abs(a) == pytest.approx(1.0 / arc["radius"])

    def test_axis_steps_are_round(self):
        assert nice_step(18.0, 9) in (2.0, 2.5)
        assert nice_step(0.9, 9) == pytest.approx(0.1)

    def test_deviation_is_the_one_of_the_last_rebuild(self):
        strip, model = _strip()
        assert strip.deviation_at(0.0) == pytest.approx(
            float(model.last_stats["point_dist"][0]))

    def test_set_cursor_does_not_report_back(self):
        """The table and the strip follow each other, an echo would loop."""
        strip, _ = _strip()
        got = []
        strip.chainage_picked.connect(got.append)
        strip.set_cursor(100.0)
        assert strip.cursor_chainage() == 100.0 and got == []

    def test_arrows_walk_through_the_elements(self):
        strip, model = _strip()
        got = []
        strip.chainage_picked.connect(got.append)
        _key(strip, Qt.Key.Key_Home)
        _key(strip, Qt.Key.Key_Right)
        assert [strip.element_at(s) for s in got] == [0, 1]
        _key(strip, Qt.Key.Key_End)
        assert strip.element_at(got[-1]) == len(model.elements) - 1

    def test_the_wheel_zooms_and_stays_inside_the_line(self):
        strip, _ = _strip()
        whole = strip._view
        strip.wheelEvent(QWheelEvent(
            QPointF(500, 60), QPointF(500, 60), QPoint(0, 0), QPoint(0, 120),
            Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
            Qt.ScrollPhase.NoScrollPhase, False))
        a, b = strip._view
        assert whole[0] <= a < b <= whole[1] and b - a < whole[1] - whole[0]
        strip.show_whole()
        assert strip._view == whole

    def test_paints_with_and_without_an_alignment(self):
        strip, _ = _strip()
        strip.set_stations([(100.0, "A"), (700.0, "B")])
        strip.set_cursor(400.0)
        assert not strip.grab().isNull()
        strip.clear()
        assert not strip.grab().isNull()
        assert strip.element_at(5.0) is None


# ---------------------------------------------------------------------------
# Status bar
# ---------------------------------------------------------------------------

class TestStatusBar:

    def test_shows_only_what_is_known(self):
        bar = StatusBar()
        assert bar._crs.isHidden() and bar._check.isHidden()
        bar.set_crs(5514)
        bar.set_check_count(7)
        assert bar._crs.text() == "EPSG:5514"
        assert bar._check.text() == "7 to check" and not bar._check.isHidden()

    def test_details_of_the_log_do_not_replace_the_message(self):
        bar = StatusBar()
        bar.showMessage("Alignment saved.")
        bar.show_logged("tile 5 of 9", "info")
        assert bar.currentMessage() == "Alignment saved."
        bar.show_logged("No terrain data here.", "warn")
        assert bar.currentMessage() == "Warning: No terrain data here."


# ---------------------------------------------------------------------------
# Element table
# ---------------------------------------------------------------------------

def _table(limit):
    model = _make_model()
    table = et.ElementTableDock()
    table.prepare(model, model.elements, limit=limit)
    return table, model


def _shown(table):
    return [r for r in range(table._table.rowCount())
            if not table._table.isRowHidden(r)]


class TestElementTable:

    def test_elements_over_the_limit_are_marked_in_words_and_with_a_sign(self):
        table, model = _table(limit=1e-9)
        assert table.check_count() > 0
        row = next(i for i in range(len(model.elements)) if table.is_over_limit(i))
        state = table._table.item(row, et.COL_STATE)
        assert state.text() == "To check" and not state.icon().isNull()

    def test_nothing_is_marked_within_the_limit(self):
        table, _ = _table(limit=1000.0)
        assert table.check_count() == 0

    def test_filters_only_hide_rows(self):
        table, model = _table(limit=1000.0)
        table.set_filter(et.FILTER_CURVES)
        assert [model.elements[r]["type"] for r in _shown(table)] == ["Arc"]
        table.set_filter(et.FILTER_CHECK)
        assert _shown(table) == []
        table.set_filter(et.FILTER_ALL)
        assert len(_shown(table)) == len(model.elements)

    def test_search_by_kind_number_and_chainage(self):
        table, model = _table(limit=1.0)
        table._search.setText("straight")
        assert {model.elements[r]["type"] for r in _shown(table)} == {"Line"}
        table._search.setText("2")
        assert _shown(table) == [1]
        table._search.setText("km 0.000")
        assert _shown(table) == [0]

    def test_an_element_picked_elsewhere_is_never_hidden_by_the_filter(self):
        table, model = _table(limit=1.0)
        table.set_filter(et.FILTER_CURVES)
        table.select_element(model.elements[0]["element_id"])
        assert 0 in _shown(table)


# ---------------------------------------------------------------------------
# Results in the workflow
# ---------------------------------------------------------------------------

def _fake(**kw):
    base = dict(_tracks=[], _selected_tracks=[], _settings={}, _elements=[],
                _level="", _stations=[], _n_cross_sections=0, _profile=None,
                _export_path="", _heights_are_old=lambda: False, _outdated=set(),
                element_table=MagicMock(check_count=lambda: 0))
    base.update(kw)
    fake = SimpleNamespace(**base)
    fake._limit = lambda: App._limit(fake)
    fake._line_name = lambda: App._line_name(fake)
    return fake


class TestWorkflowResults:

    def test_every_step_has_a_state(self):
        results = App._step_results(_fake())
        assert set(results) == set(range(len(STEPS)))
        assert all(state == STATE_WAITING for state, _ in results.values())

    def test_the_warning_tells_how_many(self):
        fake = _fake(_elements=[{}] * 81,
                     element_table=MagicMock(check_count=lambda: 7))
        state, text = App._step_results(fake)[app_module.S_DESIGN]
        assert state == STATE_WARNING and text == "81 elements, 7 to check"

    def test_out_of_date_keeps_the_old_result_readable(self):
        fake = _fake(_stations=[1, 2], _outdated={app_module.S_STATIONS})
        state, text = App._step_results(fake)[app_module.S_STATIONS]
        assert state == STATE_OUTDATED and text.startswith("Out of date, 2")

    def test_a_step_without_a_result_cannot_be_out_of_date(self):
        fake = _fake(_outdated={app_module.S_STATIONS})
        assert App._step_results(fake)[app_module.S_STATIONS][0] == STATE_WAITING

    def test_a_calculated_profile_is_done(self):
        fake = _fake(_profile=SimpleNamespace(pvis=[1, 2, 3], stats={"n_pvi": 2}))
        state, text = App._step_results(fake)[app_module.S_VERTICAL]
        assert state == STATE_DONE and text == "2 PVIs"
