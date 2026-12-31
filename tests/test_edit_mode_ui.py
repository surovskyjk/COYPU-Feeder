"""
Edit-mode UX (gui/app.py, gui/element_table.py, gui/map_widget.py):

* The camera never moves after an edit. The table re-pushes its selection
  after every rebuild (to restore the map glow); that re-push used to pan
  the map to the selected element, throwing the view away from the PI
  being dragged. Only a fresh user selection may pan now.
* A drag or add that would break C1 is refused: the PI stays at its last
  valid position and its marker snaps back; a live tick is ringed red.
* Edit mode's "add a PI" gesture (ghost handle on a polygon leg): one
  history entry, the new PI's curve re-fitted while dragging, padlocks
  remapped, and nothing left behind when released back on the tangent.

`App()` itself can't be constructed offscreen (QWebEngineView), so the App
handlers run unbound against a small stand-in, like
test_post_export_interactivity.py does.
"""

from __future__ import annotations

import os
import sys
from unittest.mock import MagicMock

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import geometry.candidates as C  # noqa: E402
import geometry.projection as projection  # noqa: E402
from gui.app import App  # noqa: E402
from gui.edit_history import EditHistory  # noqa: E402
from gui.element_table import ElementTableDock, COL_R  # noqa: E402
from gui.map_widget import MapWidget  # noqa: E402
from test_span_rebuild import build_model, RUN3  # noqa: E402
from test_move_pi import _exact_state, _onto_next_pi  # noqa: E402


@pytest.fixture(autouse=True)
def _qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture()
def identity_projection(monkeypatch):
    """The synthetic RUN3 track lives in local metres: let the handlers'
    lat/lon → projected step pass coordinates straight through."""
    monkeypatch.setattr(projection, "wgs84_to_projected",
                        lambda pts, epsg: [tuple(map(float, p)) for p in pts])


# ---------------------------------------------------------------------------
# Camera: re-pushes never pan
# ---------------------------------------------------------------------------

class _FakeMap:
    _last_highlight_ids = None

    def __init__(self):
        self.js = []

    def _run_js(self, code, callback=None):
        self.js.append(code)


class TestHighlightPan:

    def test_default_does_not_pan(self):
        fake = _FakeMap()
        MapWidget.highlight_elements(fake, ["A2"])
        assert fake.js == ['highlightElements(["A2"], false)']

    def test_user_selection_pans(self):
        fake = _FakeMap()
        MapWidget.highlight_elements(fake, ["A2"], pan=True)
        assert fake.js == ['highlightElements(["A2"], true)']

    def test_dedupe_only_for_non_panning_calls(self):
        fake = _FakeMap()
        MapWidget.highlight_elements(fake, ["A2"])
        MapWidget.highlight_elements(fake, ["A2"])          # dropped
        MapWidget.highlight_elements(fake, ["A2"], pan=True)  # still sent
        assert len(fake.js) == 2

    def test_app_forwards_the_pan_flag(self):
        fake = MagicMock()
        App._on_element_rows_selected(fake, ["L3"], False)
        fake.map_widget.highlight_elements.assert_called_once_with(
            ["L3"], pan=False)


def _make_table(model):
    table = ElementTableDock()
    table.on_before_edit = lambda label: None
    table.on_edit_failed = lambda: None
    table.prepare(model, model.elements)
    return table


def _arc_row(table, pi=None) -> int:
    for r in range(table._table.rowCount()):
        meta = table._table.item(r, 0).data(256) or {}
        if meta.get("etype") == "Arc" and (pi is None or meta.get("pi") == pi):
            return r
    raise AssertionError("no such Arc row")


class TestTableSelectionPan:

    def test_user_selection_emits_pan(self):
        table = _make_table(build_model(RUN3))
        got = []
        table.elements_selected.connect(lambda ids, pan: got.append(pan))
        table._table.selectRow(_arc_row(table))
        assert got and got[-1] is True

    def test_repush_after_rebuild_does_not_pan(self):
        model = build_model(RUN3)
        table = _make_table(model)
        row = _arc_row(table)
        table._table.selectRow(row)
        got = []
        table.elements_selected.connect(lambda ids, pan: got.append((ids, pan)))
        spin = table._table.cellWidget(row, COL_R)
        spin.setValue(spin.value() * 0.9)
        table._apply_pending()            # the debounced commit
        assert got, "the glow must still be re-pushed"
        assert got[-1][0] and got[-1][1] is False

    def test_repush_after_a_drag_does_not_pan(self):
        """The reported bug: after a PI drag the table is re-prepared and
        re-emits the selection — that must not move the camera."""
        model = build_model(RUN3)
        table = _make_table(model)
        table._table.selectRow(_arc_row(table))
        got = []
        table.elements_selected.connect(lambda ids, pan: got.append(pan))
        assert C.move_pi(model, 4, model.V[4] + np.array([12.0, -8.0]))[0]
        table.prepare(model, model.elements)
        assert got and all(p is False for p in got)

    def test_select_pi_curve_selects_without_pan(self):
        model = build_model(RUN3)
        table = _make_table(model)
        got = []
        table.elements_selected.connect(lambda ids, pan: got.append((ids, pan)))
        assert table.select_pi_curve(3)
        assert got[-1] == (["A3"], False)
        sel = table._table.selectionModel().selectedRows()
        assert [r.row() for r in sel] == [_arc_row(table, pi=3)]

    def test_select_pi_curve_without_a_curve(self):
        model = build_model(RUN3)
        ok, _ = C.add_pi(model, 1, (model.V[1] + model.V[2]) / 2.0)  # collinear
        assert ok
        table = _make_table(model)
        assert not table.select_pi_curve(2)


# ---------------------------------------------------------------------------
# App handlers — drag refusal and the add gesture
# ---------------------------------------------------------------------------

class _FakeApp:
    """Just what the edit-mode handlers read or write."""

    _curve_warnings = App._curve_warnings
    _log_new_geometry_notes = App._log_new_geometry_notes
    _on_pi_dragged = App._on_pi_dragged
    _apply_pending_drag = App._apply_pending_drag
    _apply_pending_add = App._apply_pending_add
    _on_pi_added = App._on_pi_added

    def __init__(self, model):
        self._pi_model = model
        self._work_epsg = 32633
        self._pi_log_replayed = 0
        self._drag_history_pushed = False
        self._pending_drag = None
        self._adding_pi = None
        self._pending_add = None
        self._edit_history = EditHistory()
        self._elements = list(model.elements)
        self.map_widget = MagicMock()
        self.log_panel = MagicMock()
        self.message_bar = MagicMock()
        self.element_table = MagicMock()
        self.changed = []
        self.overlay = []
        self.rendered = []

    def _history_push(self, label):
        self._edit_history.push(self._pi_model, label)

    def _on_consolidation_model_changed(self, moved_pi=None, *, splice=None,
                                        render_map=True):
        self.changed.append({"moved_pi": moved_pi, "splice": splice,
                             "render_map": render_map})

    def _show_pi_overlay(self, pi_model, moved_only=None, tangents_only=False):
        self.overlay.append({"moved_only": moved_only,
                             "tangents_only": tangents_only})

    def _render_elements_on_map(self, elements, fit_view=False, splice=None):
        self.rendered.append(splice)


def _log_levels(fake):
    return [c.args[1] for c in fake.log_panel.log.call_args_list]


@pytest.mark.usefixtures("identity_projection")
class TestDragRelease:

    def test_accepted_release_selects_the_moved_curve(self):
        model = build_model(RUN3)
        fake = _FakeApp(model)
        target = model.V[3] + np.array([10.0, 6.0])
        fake._on_pi_dragged(3, float(target[0]), float(target[1]))
        assert np.allclose(model.V[3], target)
        assert fake.changed[-1]["moved_pi"] == 3
        fake.element_table.select_pi_curve.assert_called_once_with(3)
        assert fake._edit_history.can_undo()

    def test_refused_release_snaps_back_and_leaves_no_history(self):
        model = build_model(RUN3)
        fake = _FakeApp(model)
        before = _exact_state(model)
        target = _onto_next_pi(model, 5)
        fake._on_pi_dragged(5, float(target[0]), float(target[1]))
        assert _exact_state(model) == before
        assert not fake._edit_history.can_undo()
        assert fake.overlay[-1]["moved_only"] == 5      # marker snapped back
        assert "warn" in _log_levels(fake)
        fake.map_widget.set_pi_marker_state.assert_called_with(5, "")

    def test_refused_release_after_live_ticks_keeps_last_valid(self):
        model = build_model(RUN3)
        fake = _FakeApp(model)
        fake._history_push("move PI 5")          # what dragstart does
        fake._drag_history_pushed = True
        good = model.V[5] + np.array([5.0, 2.0])
        fake._pending_drag = (5, float(good[0]), float(good[1]))
        fake._apply_pending_drag()
        target = _onto_next_pi(model, 5)
        fake._on_pi_dragged(5, float(target[0]), float(target[1]))
        assert np.allclose(model.V[5], good)
        assert fake.changed[-1] == {"moved_pi": 5, "splice": None,
                                    "render_map": False}
        assert fake._edit_history.can_undo()       # the live ticks were real

    def test_refused_live_tick_rings_the_marker_red(self):
        model = build_model(RUN3)
        fake = _FakeApp(model)
        target = _onto_next_pi(model, 5)
        fake._pending_drag = (5, float(target[0]), float(target[1]))
        fake._apply_pending_drag()
        fake.map_widget.set_pi_marker_state.assert_called_with(5, "invalid")
        assert not fake.rendered


def _offset_point(model, leg, off):
    A, B = model.V[leg], model.V[leg + 1]
    u = (B - A) / np.hypot(*(B - A))
    return (A + B) / 2.0 + off * np.array([-u[1], u[0]])


@pytest.mark.usefixtures("identity_projection")
class TestAddGesture:

    def _tick(self, fake, leg, xy):
        fake._pending_add = (leg, float(xy[0]), float(xy[1]))
        fake._apply_pending_add()

    def test_live_gesture_adds_one_pi_with_one_history_entry(self):
        model = build_model(RUN3)
        n_v = len(model.V)
        fake = _FakeApp(model)
        for off in (2.0, 15.0, 30.0):
            self._tick(fake, 1, _offset_point(model, 1, off)
                       if off == 2.0 else
                       (model.V[1] + model.V[3]) / 2.0
                       + off * _normal(model, 1, 3))
        assert fake._adding_pi == 2
        assert len(model.V) == n_v + 1
        assert all(o["tangents_only"] for o in fake.overlay)

        release = (model.V[1] + model.V[3]) / 2.0 + 35.0 * _normal(model, 1, 3)
        fake._on_pi_added(1, float(release[0]), float(release[1]))
        assert fake._adding_pi is None
        assert len(model.V) == n_v + 1
        assert [e["type"] for e in model.elements if e.get("_pi") == 2] == \
            ["Spiral", "Arc", "Spiral"]
        fake.map_widget.shift_pi_locks.assert_called_once_with(2, 1, unlock=2)
        fake.element_table.select_pi_curve.assert_called_once_with(2)
        assert len(fake._edit_history._undo) == 1
        assert fake._edit_history.peek_undo_label() == "add vertex 2"
        assert not C._c1_junction_report(model.elements)

    def test_release_without_live_preview(self):
        model = build_model(RUN3)
        n_v = len(model.V)
        fake = _FakeApp(model)
        target = _offset_point(model, 2, 30.0)
        fake._on_pi_added(2, float(target[0]), float(target[1]))
        assert len(model.V) == n_v + 1
        assert fake.changed[-1]["splice"] is not None   # span-local render
        fake.element_table.select_pi_curve.assert_called_once_with(3)

    def test_released_on_the_tangent_adds_nothing(self):
        model = build_model(RUN3)
        before = _exact_state(model)
        fake = _FakeApp(model)
        self._tick(fake, 1, _offset_point(model, 1, 20.0))
        mid = (model.V[1] + model.V[3]) / 2.0          # back onto the leg
        fake._on_pi_added(1, float(mid[0]), float(mid[1]))
        assert _exact_state(model) == before
        assert not fake._edit_history.can_undo()
        assert not fake._edit_history.can_redo()
        fake.map_widget.shift_pi_locks.assert_not_called()

    def test_undo_removes_the_added_pi(self):
        model = build_model(RUN3)
        before = _exact_state(model)
        fake = _FakeApp(model)
        target = _offset_point(model, 2, 30.0)
        fake._on_pi_added(2, float(target[0]), float(target[1]))
        fake._edit_history.undo(model)
        assert _exact_state(model) == before


def _normal(model, a, b):
    u = (model.V[b] - model.V[a]) / np.hypot(*(model.V[b] - model.V[a]))
    return np.array([-u[1], u[0]])


class TestEditHistoryCancel:

    def test_cancel_last_restores_and_forgets(self):
        model = build_model(RUN3)
        before = _exact_state(model)
        hist = EditHistory()
        hist.push(model, "add vertex 2")
        assert C.add_pi(model, 1, _offset_point(model, 1, 25.0))[0]
        assert hist.cancel_last(model)
        assert _exact_state(model) == before
        assert not hist.can_undo() and not hist.can_redo()
