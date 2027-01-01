"""
LandXML export to a geographic CRS (WGS 84, EPSG:4326).

The alignment is computed in a projected working CRS in metres. In a
geographic export only the coordinates become degrees: lengths, radii, spiral
constants and stations must stay those metres, and `<Units>` must say both.
They used to be re-measured from the degree coordinates — a 1000 m straight
came out with a length of about 0.014.

The projected export path is not touched by this; its element fingerprints are
pinned by the other export tests.
"""

import math
import os
import sys
from types import SimpleNamespace

import pytest
from lxml import etree
from scipy.special import fresnel

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from geometry.alignment import spiral_tangent_pi  # noqa: E402
from geometry.profile import build_vertical_elements  # noqa: E402
from geometry.projection import (  # noqa: E402
    is_geographic_epsg, projected_to_wgs84, transform_elements,
)
from landxml.builder import build_landxml  # noqa: E402

WORK = 32633                      # UTM 33N — the auto-UTM zone for Czech data
X0, Y0 = 460000.0, 5550000.0      # near Prague
L_LINE, L_SPI, R, SWEEP = 1000.0, 80.0, 600.0, 0.2
L_ARC = R * SWEEP                 # 120 m
TOTAL = L_LINE + L_SPI + L_ARC    # 1200 m


def _line_spiral_arc():
    """Straight → entry clothoid (∞ → R, ccw) → arc, heading east, C1."""
    a = math.sqrt(R * L_SPI)
    s_fr, c_fr = fresnel(L_SPI / (a * math.sqrt(math.pi)))
    k = a * math.sqrt(math.pi)
    p0 = [X0, Y0]
    p1 = [X0 + L_LINE, Y0]
    p2 = [p1[0] + k * float(c_fr), p1[1] + k * float(s_fr)]
    th = L_SPI / (2.0 * R)                       # heading at the spiral end
    c = [p2[0] - R * math.sin(th), p2[1] + R * math.cos(th)]
    p3 = [c[0] + R * math.sin(th + SWEEP), c[1] - R * math.cos(th + SWEEP)]
    return [
        {"type": "Line", "sta_start": 0.0, "length": L_LINE,
         "start": p0, "end": p1, "direction_rad": 0.0},
        {"type": "Spiral", "sta_start": L_LINE, "length": L_SPI,
         "start": p1, "end": p2, "radius_start": float("inf"),
         "radius_end": R, "clothoid_A": a, "rot": "ccw"},
        {"type": "Arc", "sta_start": L_LINE + L_SPI, "length": L_ARC,
         "start": p2, "end": p3, "center": c, "radius": R, "rot": "ccw",
         "chord": math.hypot(p3[0] - p2[0], p3[1] - p2[1])},
    ]


def _lonlat(xy):
    """Work-CRS point → [lon, lat], the order transform_elements stores."""
    lat, lon = projected_to_wgs84([xy], WORK)[0]
    return [lon, lat]


def _find(root, tag):
    """Any namespace: a built tree's children carry none, a parsed file's do."""
    return root.findall(f".//{{*}}{tag}")


def _text_pt(el):
    """LandXML point text 'northing easting' → (lat, lon) for a geographic CRS."""
    a, b = el.text.split()
    return float(a), float(b)


def _check_landxml(root, work):
    """The metre / degree contract on a built (or written) LandXML tree."""
    metric = _find(root, "Metric")[0]
    assert metric.get("linearUnit") == "meter"
    assert metric.get("latLongAngularUnit") == "decimal degrees"
    assert _find(root, "CoordinateSystem")[0].get("epsgCode") == "4326"

    aln = _find(root, "Alignment")[0]
    assert float(aln.get("length")) == pytest.approx(TOTAL, abs=1e-6)

    line, = _find(root, "Line")
    spiral, = _find(root, "Spiral")
    curve, = _find(root, "Curve")
    assert float(line.get("staStart")) == 0.0
    assert float(spiral.get("staStart")) == pytest.approx(L_LINE, abs=1e-6)
    assert float(spiral.get("length")) == pytest.approx(L_SPI, abs=1e-6)
    assert spiral.get("radiusStart") == "INF"
    assert float(spiral.get("radiusEnd")) == pytest.approx(R, abs=1e-6)
    assert float(spiral.get("constant")) == pytest.approx(
        math.sqrt(R * L_SPI), abs=1e-6)
    assert float(curve.get("staStart")) == pytest.approx(
        L_LINE + L_SPI, abs=1e-6)
    assert float(curve.get("radius")) == pytest.approx(R, abs=1e-6)

    cant = [float(s.get("station")) for s in _find(root, "CantStation")]
    assert cant == pytest.approx([0.0, L_LINE, L_LINE + L_SPI, TOTAL], abs=1e-6)

    # Points: latitude then longitude, in degrees, where the working-CRS
    # points are.
    pairs = [(line.find("{*}Start"), work[0]["start"]),
             (line.find("{*}End"), work[0]["end"]),
             (spiral.find("{*}End"), work[1]["end"]),
             (curve.find("{*}Center"), work[2]["center"]),
             (curve.find("{*}End"), work[2]["end"])]
    for el, xy in pairs:
        lon, lat = _lonlat(xy)
        assert _text_pt(el) == pytest.approx((lat, lon), abs=1e-6)
        assert 50.0 < lat < 50.2 and 14.4 < lon < 14.5

    # The spiral PI is the working-CRS PI, transformed.
    lon, lat = _lonlat(spiral_tangent_pi(work[1]))
    assert _text_pt(spiral.find("{*}PI")) == pytest.approx(
        (lat, lon), abs=1e-6)


# ---------------------------------------------------------------------------

class TestTransformElementsGeographic:

    def test_straight_1000m_keeps_its_length(self):
        """The reported case: it used to come out as ≈ 0.014."""
        line = [_line_spiral_arc()[0]]
        out = transform_elements(line, WORK, 4326)
        assert out[0]["length"] == L_LINE
        assert out[0]["sta_start"] == 0.0

    def test_lengths_radii_stations_stay_metres(self):
        work = _line_spiral_arc()
        out = transform_elements(work, WORK, 4326)
        assert [e["type"] for e in out] == ["Line", "Spiral", "Arc"]
        for key in ("length", "radius", "radius_start", "radius_end",
                    "clothoid_A", "chord", "direction_rad", "rot"):
            for w, o in zip(work, out):
                assert o.get(key) == w.get(key), (o["type"], key)
        assert [e["sta_start"] for e in out] == [0.0, L_LINE, L_LINE + L_SPI]

    def test_coordinates_become_lon_lat_degrees(self):
        work = _line_spiral_arc()
        out = transform_elements(work, WORK, 4326)
        for w, o in zip(work, out):
            for key in ("start", "end", "center"):
                if key in w:
                    assert o[key] == pytest.approx(_lonlat(w[key]), abs=1e-12)
        lon, lat = out[0]["start"]
        assert 14.4 < lon < 14.5 and 50.0 < lat < 50.2

    def test_spiral_pi_is_computed_in_the_working_crs(self):
        work = _line_spiral_arc()
        out = transform_elements(work, WORK, 4326)
        want = _lonlat(spiral_tangent_pi(work[1]))
        assert out[1]["pi_point"] == pytest.approx(want, abs=1e-12)
        # From the degree coordinates it would be off the tangents.
        naive = spiral_tangent_pi(out[1])
        lat0 = math.radians(want[1])
        off_m = math.hypot((naive[0] - want[0]) * math.cos(lat0),
                           naive[1] - want[1]) * 111_320.0
        assert off_m > 0.01

    def test_input_is_not_mutated(self):
        work = _line_spiral_arc()
        before = [dict(e, start=list(e["start"]), end=list(e["end"]))
                  for e in work]
        transform_elements(work, WORK, 4326, force_positive=True)
        assert work == before

    def test_projected_target_still_remeasures_in_the_grid(self):
        """Unchanged projected behaviour: lengths follow the target grid."""
        work = _line_spiral_arc()
        out = transform_elements(work, WORK, 5514)
        assert out[0]["length"] != L_LINE
        assert out[0]["length"] == pytest.approx(L_LINE, rel=1e-3)
        assert all("pi_point" not in e for e in out)

    def test_is_geographic_epsg(self):
        assert is_geographic_epsg(4326) and is_geographic_epsg(4258)
        assert not is_geographic_epsg(5514)
        assert not is_geographic_epsg(32633)
        assert not is_geographic_epsg(999999)   # unknown: the transform reports it


class TestGeographicLandXML:

    def test_builder_writes_metres_and_degrees(self):
        work = _line_spiral_arc()
        out = transform_elements(work, WORK, 4326)
        root = build_landxml(
            [{"name": "T", "elements": out, "vertical": [], "sta_start": 0.0}],
            output_epsg=4326)
        _check_landxml(root, work)
        assert "decimal degrees" in _find(root, "Project")[0].get("desc")

    def test_projected_units_unchanged(self):
        out = transform_elements(_line_spiral_arc(), WORK, 5514)
        root = build_landxml(
            [{"name": "T", "elements": out, "vertical": [], "sta_start": 0.0}],
            output_epsg=5514)
        metric = _find(root, "Metric")[0]
        assert metric.get("linearUnit") == "meter"
        assert metric.get("latLongAngularUnit") is None
        assert "decimal degrees" not in _find(root, "Project")[0].get("desc")

    def test_export_step_writes_wgs84_file(self, tmp_path):
        """The export step end to end (FinalExportWorker, run inline), with a
        confirmed vertical profile so no DEM is queried."""
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from gui.worker import FinalExportWorker

        work = _line_spiral_arc()
        nodes = [tuple(reversed(_lonlat(p)))
                 for p in (work[0]["start"], work[1]["start"],
                           work[2]["start"], work[2]["end"])]
        vertical = build_vertical_elements([0.0, 600.0, TOTAL],
                                           [300.0, 303.0, 301.0])
        path = tmp_path / "wgs84.xml"
        worker = FinalExportWorker(
            [work], [SimpleNamespace(name="T", nodes=nodes)],
            {"project_name": "Geographic test"}, str(path),
            work_epsg=WORK, output_epsg=4326, vertical_list=[vertical])
        worker._export()

        root = etree.parse(str(path)).getroot()
        _check_landxml(root, work)
        pvi = [float(p.text.split()[0]) for p in _find(root, "PVI")]
        assert pvi[-1] == pytest.approx(TOTAL, abs=1e-6)
