"""
add_pi (src/geometry/candidates.py) — Edit mode's "add a PI": a new vertex
at a free position on a tangent-polygon leg, with its own auto curve
(Spiral–Arc–Spiral at Level 3, a plain Arc at Level 2). Like every polygon
edit it keeps the chain on the polygon and C1, or is refused with the model
left exactly as it was.
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import geometry.candidates as C  # noqa: E402
from test_span_rebuild import build_model, RUN3, assert_identical  # noqa: E402
from test_move_pi import _assert_c1_on_polygon, _exact_state  # noqa: E402

# RUN3's legs 4 and 5 are 147 m / 97 m: split in two they leave no room for
# both R >= min radius and a 20 m spiral, so the new curve is a plain arc.
ROOMY_LEGS = (0, 1, 2, 3, 6)


def _normal(model, a, b):
    u = (model.V[b] - model.V[a]) / np.hypot(*(model.V[b] - model.V[a]))
    return np.array([-u[1], u[0]])


def _offset_point(model, leg, off):
    mid = (model.V[leg] + model.V[leg + 1]) / 2.0
    return mid + off * _normal(model, leg, leg + 1)


def _zone_types(model, k):
    return [e["type"] for e in model.elements if e.get("_pi") == k]


class TestAddPi:

    @pytest.mark.parametrize("use_spirals", [True, False])
    def test_add_on_every_leg(self, use_spirals):
        base = build_model(RUN3, use_spirals=use_spirals)
        for leg in range(len(base.V) - 1):
            for off in (10.0, 30.0, 60.0):
                model = build_model(RUN3, use_spirals=use_spirals)
                n_v = len(model.V)
                ok, msg = C.add_pi(model, leg, _offset_point(model, leg, off))
                ctx = f"leg {leg} +{off} m"
                assert ok, f"{ctx}: {msg}"
                assert len(model.V) == n_v + 1, ctx
                assert [p.index for p in model.pis] == \
                    list(range(1, len(model.V) - 1)), ctx
                types = _zone_types(model, leg + 1)
                if not use_spirals:
                    assert types == ["Arc"], f"{ctx}: {types}"
                elif leg in ROOMY_LEGS:
                    assert types == ["Spiral", "Arc", "Spiral"], f"{ctx}: {types}"
                else:
                    assert "Arc" in types, f"{ctx}: {types}"
                _assert_c1_on_polygon(model, ctx)

    def test_vertex_is_not_snapped_to_osm(self):
        model = build_model(RUN3)
        target = _offset_point(model, 1, 40.0)
        ok, msg = C.add_pi(model, 1, target)
        assert ok, msg
        assert np.allclose(model.V[2], target)
        assert model.idx[1] < model.idx[2] < model.idx[3]

    def test_span_equals_full_rebuild(self, monkeypatch):
        m_span = build_model(RUN3)
        m_full = build_model(RUN3)
        target = _offset_point(m_span, 2, 35.0)
        assert C.add_pi(m_span, 2, target)[0]

        def _full(model, k_lo, k_hi, **kw):
            C.rebuild_from_pi_model(model)
            return None
        monkeypatch.setattr(C, "rebuild_pi_span", _full)
        assert C.add_pi(m_full, 2, target)[0]
        monkeypatch.undo()
        assert_identical(m_span, m_full, "add_pi")

    def test_collinear_add_builds_no_curve(self):
        model = build_model(RUN3)
        ok, msg = C.add_pi(model, 1, (model.V[1] + model.V[2]) / 2.0)
        assert ok, msg
        assert _zone_types(model, 2) == []
        _assert_c1_on_polygon(model, "collinear add")

    def test_out_of_bounds_leg_rejected(self):
        model = build_model(RUN3)
        assert not C.add_pi(model, -1, model.V[0])[0]
        assert not C.add_pi(model, len(model.V) - 1, model.V[-1])[0]


class TestAutoCurveWhileDragging:
    """While a just-added PI is still being dragged its curve re-fits at
    every tick (move_pi auto_curve=True); a plain move keeps the request."""

    def _added(self):
        model = build_model(RUN3)
        assert C.add_pi(model, 1, _offset_point(model, 1, 15.0))[0]
        return model, 2

    def test_plain_move_keeps_the_locked_radius(self):
        model, k = self._added()
        r_first = model.pis[k - 1].radius
        further = model.V[k] + 45.0 * _normal(model, k - 1, k + 1)
        assert C.move_pi(model, k, further)[0]
        assert model.pis[k - 1].radius == r_first

    def test_auto_curve_refits_and_locks_in(self):
        model, k = self._added()
        r_first = model.pis[k - 1].radius_applied
        further = model.V[k] + 45.0 * _normal(model, k - 1, k + 1)
        assert C.move_pi(model, k, further, auto_curve=True)[0]
        p = model.pis[k - 1]
        assert p.radius > 0 and p.spiral_len >= 0      # concrete again
        assert p.radius_applied != pytest.approx(r_first)
        _assert_c1_on_polygon(model, "auto-curve drag")


class TestRollbackOnRefusal:
    """Force the C1 guard to refuse, and check every polygon edit rolls
    back exactly — V, idx, the PI list with its indices, every PIData
    field, elements, stubs, stats and the log."""

    @pytest.fixture()
    def always_refuse(self, monkeypatch):
        calls = {"n": 0}

        def _defect(elements, i_lo, i_hi):
            calls["n"] += 1
            # odd calls measure the edited window, even ones the original
            return (90.0, max(0, i_lo)) if calls["n"] % 2 else (0.0, 0)
        monkeypatch.setattr(C, "_junction_defect", _defect)
        return calls

    def test_add_pi(self, always_refuse):
        model = build_model(RUN3)
        before = _exact_state(model)
        ok, msg = C.add_pi(model, 2, _offset_point(model, 2, 30.0))
        assert not ok and msg.startswith("No vertex added")
        assert _exact_state(model) == before

    def test_insert_pi(self, always_refuse):
        model = build_model(RUN3)
        before = _exact_state(model)
        ok, msg = C.insert_pi(model, (model.idx[1] + model.idx[2]) // 2 + 3)
        assert not ok and msg.startswith("No vertex inserted")
        assert _exact_state(model) == before

    def test_delete_pi(self, always_refuse):
        model = build_model(RUN3)
        before = _exact_state(model)
        ok, msg = C.delete_pi(model, 3)
        assert not ok and "can't be deleted" in msg
        assert _exact_state(model) == before

    def test_move_pi(self, always_refuse):
        model = build_model(RUN3)
        before = _exact_state(model)
        ok, msg = C.move_pi(model, 3, model.V[3] + np.array([10.0, 5.0]),
                            auto_curve=True)
        assert not ok
        assert _exact_state(model) == before


class TestInsertPiUnchanged:

    def test_insert_still_snaps_to_osm_point(self):
        model = build_model(RUN3)
        j = (model.idx[1] + model.idx[2]) // 2 + 3
        ok, msg = C.insert_pi(model, j)
        assert ok, msg
        assert np.allclose(model.V[2], model.xy_ref[j])
        assert model.idx[2] == j
        _assert_c1_on_polygon(model, "insert_pi")
