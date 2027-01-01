"""
move_pi (src/geometry/candidates.py) — the model-level operation behind
Edit mode's PI-drag interaction (Part C). Dragging never changes the vertex
count; it moves V[k] and re-snaps idx[k], clamped to stay strictly between
the neighbouring PIs' OSM anchors so the deviation-window code's monotonic
idx assumption is never violated.
"""

from __future__ import annotations

import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import geometry.candidates as C  # noqa: E402
from geometry.candidates import _max_heading_jump_rad  # noqa: E402


def _make_model(defl_deg=60.0, R=600.0, straight=500.0, step=4.0):
    pts = [(0.0, 0.0)]
    heading = 0.0
    n = max(2, int(straight / step))
    for i in range(1, n + 1):
        d = straight * i / n
        pts.append((d * math.cos(heading), d * math.sin(heading)))
    ang = math.radians(defl_deg)
    cx = pts[-1][0] + R * math.cos(heading + math.pi / 2)
    cy = pts[-1][1] + R * math.sin(heading + math.pi / 2)
    a0 = math.atan2(pts[-1][1] - cy, pts[-1][0] - cx)
    n2 = max(2, int(abs(ang) * R / step))
    for i in range(1, n2 + 1):
        a = a0 + ang * i / n2
        pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    heading += ang
    start = pts[-1]
    for i in range(1, n + 1):
        d = straight * i / n
        pts.append((start[0] + d * math.cos(heading),
                    start[1] + d * math.sin(heading)))
    xy = np.array(pts, dtype=float)
    d = np.hypot(np.diff(xy[:, 0]), np.diff(xy[:, 1]))
    ch = np.concatenate([[0.0], np.cumsum(d)])
    return C.extract_pi_model(xy, ch, tolerance=1.0, min_radius=100.0,
                              spiral_length=20.0, use_spirals=True)


class TestMovePI:

    def test_moves_vertex_and_rebuilds_c1(self):
        model = _make_model()
        pis = [p.index for p in model.pis if not p.omitted]
        k = pis[len(pis) // 2]
        old_xy = model.V[k].copy()
        new_xy = old_xy + np.array([15.0, -8.0])

        ok, msg = C.move_pi(model, k, new_xy)
        assert ok, msg
        assert np.allclose(model.V[k], new_xy)

        els = model.elements
        assert len(els) > 0
        max_gap = max(
            math.hypot(a["end"][0] - b["start"][0], a["end"][1] - b["start"][1])
            for a, b in zip(els[:-1], els[1:]))
        assert max_gap < 1e-6, f"C0 gap {max_gap} m"
        jj = _max_heading_jump_rad(els)
        assert math.degrees(jj) < 1e-3, f"heading jump {math.degrees(jj)} deg"

    def test_neighbours_untouched(self):
        model = _make_model()
        pis = [p.index for p in model.pis if not p.omitted]
        k = pis[len(pis) // 2]
        before_prev = model.V[k - 1].copy()
        before_next = model.V[k + 1].copy()
        ok, msg = C.move_pi(model, k, model.V[k] + np.array([10.0, 5.0]))
        assert ok, msg
        assert np.allclose(model.V[k - 1], before_prev)
        assert np.allclose(model.V[k + 1], before_next)

    def test_idx_clamped_between_neighbours(self):
        model = _make_model()
        pis = [p.index for p in model.pis if not p.omitted]
        k = pis[len(pis) // 2]
        # Drag far past the NEXT PI's own OSM anchor — idx[k] must still
        # end up strictly inside (idx[k-1], idx[k+1]), never crossing it.
        far_xy = model.V[k + 1] + (model.V[k + 1] - model.V[k]) * 5.0
        ok, msg = C.move_pi(model, k, far_xy)
        assert ok, msg
        assert model.idx[k - 1] < model.idx[k] < model.idx[k + 1]

    def test_out_of_bounds_index_rejected(self):
        model = _make_model()
        m = len(model.V)
        ok, msg = C.move_pi(model, 0, model.V[1])          # endpoint, not a PI
        assert not ok
        ok, msg = C.move_pi(model, m - 1, model.V[1])       # endpoint
        assert not ok

    def test_move_to_collinear_drops_curve_not_crash(self):
        """Dragging a PI onto the straight line through its neighbours makes
        it collinear — the curve should simply vanish (like any tiny-
        deflection PI), not error out."""
        model = _make_model()
        pis = [p.index for p in model.pis if not p.omitted]
        k = pis[0]
        A, B = model.V[k - 1], model.V[k + 1]
        midpoint = (A + B) / 2.0
        ok, msg = C.move_pi(model, k, midpoint)
        assert ok, msg   # must not raise/fail — a vanished curve is valid

    def test_span_rebuild_matches_full_rebuild(self):
        """move_pi's span-local rebuild (rebuild_pi_span) must reproduce
        exactly what a full rebuild_from_pi_model would, per CLAUDE.md's
        behaviour-preservation requirement — fingerprint both paths on an
        identical edit."""
        m1 = _make_model(defl_deg=60.0, straight=500.0)
        m2 = _make_model(defl_deg=60.0, straight=500.0)
        pis = [p.index for p in m1.pis if not p.omitted]
        k = pis[0]
        new_xy = m1.V[k] + np.array([12.0, -6.0])

        ok, msg = C.move_pi(m1, k, new_xy)   # span-local path
        assert ok, msg

        m2.V[k] = new_xy
        j = C.nearest_xy_ref_index(m2, new_xy)
        lo, hi = m2.idx[k - 1], m2.idx[k + 1]
        m2.idx[k] = max(lo + 1, min(hi - 1, j)) if hi - lo > 1 else lo
        C.rebuild_from_pi_model(m2)          # full-rebuild reference

        assert len(m1.elements) == len(m2.elements)
        for e1, e2 in zip(m1.elements, m2.elements):
            assert e1["type"] == e2["type"]
            assert round(e1["length"], 9) == round(e2["length"], 9)
            assert all(abs(a - b) < 1e-9 for a, b in
                      zip(e1["start"], e2["start"]))
            assert all(abs(a - b) < 1e-9 for a, b in
                      zip(e1["end"], e2["end"]))


# ---------------------------------------------------------------------------
# Edit-mode contract: moving a PI keeps the tangent polygon and C1, or the
# move is refused and the model is left exactly as it was.
# ---------------------------------------------------------------------------

from test_span_rebuild import build_model, RUN3  # noqa: E402
from test_reflex_merge import _build_and_merge  # noqa: E402

# The real sample project lives in the user's data folder (COYPU_DATA), outside the repository
_COYPU_DATA = os.environ.get("COYPU_DATA", "")
LITOVEL = (os.path.join(_COYPU_DATA, "CZ", "307 Litovel Mladeč", "307 Litovel Mladeč.coypuf")
           if _COYPU_DATA else "")


def _perp(pt, a, b):
    u = (b - a) / np.hypot(*(b - a))
    r = np.asarray(pt, dtype=float) - a
    return abs(r[0] * u[1] - r[1] * u[0])


def _off_leg(model) -> float:
    """Worst distance (m) of any curve's TC / CT from its polygon legs —
    the effective polygon, i.e. omitted vertices skipped."""
    V, worst = model.V, 0.0
    for k, (i0, i1) in C._zone_spans(model.elements).items():
        prev = k - 1
        while prev >= 1 and model.pis[prev - 1].omitted:
            prev -= 1
        nxt = C._next_active(model, k)
        worst = max(worst,
                    _perp(model.elements[i0]["start"], V[prev], V[k]),
                    _perp(model.elements[i1]["end"], V[k], V[nxt]))
    return worst


def _assert_c1_on_polygon(model, ctx="", leg_tol=1e-6):
    rep = C._c1_junction_report(model.elements)
    assert not rep, f"{ctx}: C1 breaks {rep}"
    deg, _ = C._junction_defect(model.elements, 0, len(model.elements) - 1)
    assert deg < C._EDIT_C1_TOL_DEG, f"{ctx}: junction defect {deg}°"
    off = _off_leg(model)
    assert off < leg_tol, f"{ctx}: TC/CT {off} m off the tangent polygon"


def _exact_state(model):
    """Everything an edit could touch, compared exactly (no rounding)."""
    st = model.last_stats
    return (
        model.V.tolist(), list(model.idx),
        [(p.index, p.xy, p.deflection, p.merged_turn, p.omitted,
          p.radius, p.radius_auto, p.radius_applied,
          p.spiral_len, p.spiral_len_auto, p.spiral_len_applied)
         for p in model.pis],
        [sorted((key, repr(v)) for key, v in e.items())
         for e in model.elements],
        [sorted((key, repr(v)) for key, v in s.items())
         for s in model.tangent_stubs],
        st["point_dist"].tolist(), st["point_elem"].tolist(),
        st["max_deviation"], st["rmse"], list(model.log),
    )


def _merged_run3():
    """RUN3 with its first two curves merged into one PI (fresh merge —
    merged_turn set), so it has a merged PI with ordinary neighbours."""
    model = build_model(RUN3)
    ks = [p.index for p in model.pis if not p.omitted]
    ok, msg = C.merge_pi_range(model, ks[0], ks[1])
    assert ok, msg
    k = ks[0]
    assert model.pis[k - 1].merged_turn is not None
    return model, k


class TestMergedTurnFollowsPolygon:

    def test_move_merged_pi_keeps_c1(self):
        model, k = _merged_run3()
        _assert_c1_on_polygon(model, "after merge")
        ok, msg = C.move_pi(model, k, model.V[k] + np.array([25.0, -15.0]))
        assert ok, msg
        _assert_c1_on_polygon(model, "merged PI moved")

    def test_move_neighbour_of_merged_pi_keeps_c1(self):
        model, k = _merged_run3()
        ok, msg = C.move_pi(model, k + 1,
                            model.V[k + 1] + np.array([-20.0, 30.0]))
        assert ok, msg
        _assert_c1_on_polygon(model, "neighbour of merged PI moved")

    def test_merged_turn_tracks_the_polygon(self):
        model, k = _merged_run3()
        C.move_pi(model, k, model.V[k] + np.array([25.0, -15.0]))
        p = model.pis[k - 1]
        assert abs(p.merged_turn - C._polygon_deflection(model.V, k)) < 1e-12

    def test_stale_merged_turn_rebuilds_like_the_polygon(self):
        """A file saved before the fix carries a stale merged_turn (the
        Litovel project had six) — it must rebuild exactly as if the turn
        were read from the polygon, i.e. C1."""
        model, k = _merged_run3()
        ref, _ = _merged_run3()
        ref.pis[k - 1].merged_turn = None
        C.rebuild_from_pi_model(ref)

        model.pis[k - 1].merged_turn += math.radians(2.0)
        C.rebuild_from_pi_model(model)
        _assert_c1_on_polygon(model, "stale merged_turn")
        assert len(model.elements) == len(ref.elements)
        for a, b in zip(model.elements, ref.elements):
            assert a["type"] == b["type"]
            assert abs(a["length"] - b["length"]) < 1e-9

    def test_reflex_merge_stays_reflex_when_moved(self):
        model, xy, k, ok, msg = _build_and_merge(300.0, straight=2000.0)
        assert ok, msg
        ok, msg = C.move_pi(model, k, model.V[k] + np.array([4.0, 3.0]))
        assert ok, msg
        p = model.pis[k - 1]
        assert abs(p.merged_turn) > math.pi
        assert abs(math.degrees(p.merged_turn) - 300.0) < 2.0
        assert any(e["type"] == "Arc" and e.get("_pi") == k
                   for e in model.elements)
        _assert_c1_on_polygon(model, "reflex merge moved")


def _onto_next_pi(model, k):
    """A target right on top of the next PI: no room left for a curve."""
    return (model.V[k] + 0.995 * (model.V[k + 1] - model.V[k])
            + np.array([0.0, 0.3]))


class TestMoveRefusal:

    def test_infeasible_move_is_refused_and_model_unchanged(self):
        model = build_model(RUN3)
        before = _exact_state(model)
        ok, msg = C.move_pi(model, 5, _onto_next_pi(model, 5))
        assert not ok
        assert "can't go there" in msg and "kink" in msg
        assert _exact_state(model) == before

    def test_model_stays_usable_after_a_refusal(self):
        model = build_model(RUN3)
        assert not C.move_pi(model, 5, _onto_next_pi(model, 5))[0]
        ok, msg = C.move_pi(model, 5, model.V[5] + np.array([8.0, 4.0]))
        assert ok, msg
        _assert_c1_on_polygon(model, "move after refusal")

    def test_refused_live_tick_keeps_last_valid_position(self):
        model = build_model(RUN3)
        good = model.V[5] + np.array([5.0, 2.0])
        assert C.move_pi(model, 5, good)[0]
        assert not C.move_pi(model, 5, _onto_next_pi(model, 5))[0]
        assert np.allclose(model.V[5], good)
        _assert_c1_on_polygon(model, "after refused tick")


class TestPIReadingsRefreshed:

    def test_deflection_and_xy_follow_the_move(self):
        model = build_model(RUN3)
        k = 3
        ok, msg = C.move_pi(model, k, model.V[k] + np.array([12.0, -9.0]))
        assert ok, msg
        for j in (k - 1, k, k + 1):
            p = model.pis[j - 1]
            assert p.xy == (float(model.V[j, 0]), float(model.V[j, 1]))
            assert p.deflection == C._polygon_deflection(model.V, j)


class TestMoveSweep:

    def test_every_accepted_move_is_c1_and_on_polygon(self):
        base = build_model(RUN3)
        n_ok = 0
        for k in range(1, len(base.V) - 1):
            for mag in (5.0, 30.0, 120.0):
                for ang in np.linspace(0.0, 2.0 * math.pi, 8, endpoint=False):
                    model = build_model(RUN3)
                    before = _exact_state(model)
                    target = model.V[k] + mag * np.array([math.cos(ang),
                                                          math.sin(ang)])
                    ok, msg = C.move_pi(model, k, target)
                    ctx = f"PI {k} {mag} m @ {math.degrees(ang):.0f}°"
                    if ok:
                        n_ok += 1
                        assert len(model.V) == len(base.V), ctx
                        # 1 cm: a PI dragged (near-)collinear loses its curve
                        # and the straight cuts its vertex by < leg * 1e-4.
                        _assert_c1_on_polygon(model, ctx, leg_tol=1e-2)
                    else:
                        assert _exact_state(model) == before, ctx
        assert n_ok > 0


@pytest.mark.skipif(not LITOVEL or not os.path.exists(LITOVEL),
                    reason="Litovel–Mladeč sample project not available (set COYPU_DATA)")
class TestLitovelSample:
    """Regression on the real project the edit-mode bug was found on."""

    def _load(self):
        import project_io
        return project_io.load_project(LITOVEL)["pi_model"]

    def test_loads_without_c1_breaks(self):
        model = self._load()
        assert not C._c1_junction_report(model.elements)

    def test_drags_never_break_c1(self):
        import copy
        base = self._load()
        for k in range(1, len(base.V) - 1):
            for mag in (20.0, 200.0):
                for ang in np.linspace(0.0, 2.0 * math.pi, 8, endpoint=False):
                    model = copy.deepcopy(base)
                    before = _exact_state(model)
                    ok, _ = C.move_pi(model, k, model.V[k] + mag * np.array(
                        [math.cos(ang), math.sin(ang)]))
                    ctx = f"PI {k} {mag} m @ {math.degrees(ang):.0f}°"
                    if ok:
                        _assert_c1_on_polygon(model, ctx, leg_tol=1e-2)
                    else:
                        assert _exact_state(model) == before, ctx
