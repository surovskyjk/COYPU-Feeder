"""
QThread workers for background tasks.
All network / CPU work runs off the main thread;
results are returned via Qt signals.
"""

from __future__ import annotations

import numpy as np

from PySide6.QtCore import QThread, Signal

from gui import number_format as nf
from gui.palette import level_color

import math
from i18n import tr


def _serialise_element_params(el: dict) -> dict:
    """
    Return a JSON-safe copy of an element dict for embedding in a Leaflet
    tooltip. Non-finite floats (∞ / NaN) on spirals' radius_start /
    radius_end are mapped to None (rendered as ∞ on the JS side). Lists
    (start / end / center coordinate triples) are dropped — they aren't
    used by the tooltip. Strings pass through. Anything number-like is
    coerced via float().
    """
    out: dict = {}
    for k, v in el.items():
        # Skip coordinate lists / numpy arrays etc.
        if isinstance(v, (list, tuple)):
            continue
        if isinstance(v, str):
            out[k] = v
            continue
        # Try to coerce to a number (handles Python int/float, numpy scalars,
        # boolean, anything that float() accepts).
        try:
            f = float(v)
        except (TypeError, ValueError):
            continue
        if math.isfinite(f):
            out[k] = f
        else:
            out[k] = None
    return out


# ---------------------------------------------------------------------------
# Search worker
# ---------------------------------------------------------------------------

class SearchWorker(QThread):
    """
    mode: "ref" | "name" | "number_in_name" | "bbox" | "relation_members"
    query: str for text modes; (south, west, north, east) tuple for bbox
    """
    results_ready  = Signal(list)
    failed         = Signal(str)
    status_update  = Signal(str)   # live progress string (endpoint attempts, cache hit…)

    def __init__(self, mode: str, query, parent=None):
        super().__init__(parent)
        self._mode  = mode
        self._query = query

    def run(self):
        try:
            from osm.query import (
                search_by_ref,
                search_railways_by_name,
                search_by_number_in_name,
                search_relations_in_bbox,
                fetch_relation_members,
            )
            cb = lambda msg: self.status_update.emit(msg)
            q = self._query
            if self._mode == "ref":
                results = search_by_ref(q, progress_cb=cb)
            elif self._mode == "name":
                results = search_railways_by_name(q, progress_cb=cb)
            elif self._mode == "number_in_name":
                results = search_by_number_in_name(q, progress_cb=cb)
            elif self._mode == "bbox":
                s, w, n, e = q
                results = search_relations_in_bbox(s, w, n, e, progress_cb=cb)
            elif self._mode == "relation_members":
                results = fetch_relation_members(int(q), progress_cb=cb)
            else:
                results = []
            self.results_ready.emit(results)
        except Exception as exc:
            from osm.query import friendly_error
            self.failed.emit(friendly_error(exc))


# ---------------------------------------------------------------------------
# Fetch worker
# ---------------------------------------------------------------------------

class FetchWorker(QThread):
    """Fetches full way/node data + metadata for a single OSM relation."""
    data_ready    = Signal(object, dict)   # (overpass_data, relation_info)
    failed        = Signal(str)
    status_update = Signal(str)            # live progress string

    def __init__(self, relation_id: int, parent=None):
        super().__init__(parent)
        self._rid = relation_id

    def run(self):
        from osm.query import (
            fetch_relation_ways, fetch_relation_metadata,
            relation_info_from_data, friendly_error,
        )
        try:
            cb   = lambda msg: self.status_update.emit(msg)
            data = fetch_relation_ways(self._rid, progress_cb=cb)
        except Exception as exc:
            self.failed.emit(friendly_error(exc))
            return
        # The relation's tags normally ride along with its ways; a separate
        # metadata request is only a backstop, and its failure must not
        # throw away the geometry that already arrived.
        info = relation_info_from_data(data, self._rid)
        if info is None:
            try:
                info = fetch_relation_metadata(self._rid, progress_cb=None)
            except Exception:
                info = None
        self.data_ready.emit(data, info or {"id": self._rid, "name": str(self._rid)})


# ---------------------------------------------------------------------------
# Candidate worker
# ---------------------------------------------------------------------------

class CandidateWorker(QThread):
    """
    Runs all four candidate alignment algorithms sequentially in the background.

    Signals
    -------
    candidate_ready(str, object)    algorithm_id, CandidateAlignment (final)
    candidate_preview(str, object)  algorithm_id, CandidateAlignment (intermediate —
                                    emitted periodically by Progressive MC for live
                                    map updates while the algorithm is still running)
    progress_update(str, str)       algorithm_id, human-readable status message
    candidate_error(str, str)       algorithm_id, error message (per-algo failure)
    all_done()                      all algorithms finished
    failed(str)                     fatal setup error (e.g. no data)
    """
    candidate_ready   = Signal(str, object)
    candidate_preview = Signal(str, object)   # intermediate result
    progress_update   = Signal(str, str)      # (algo_id, message)
    candidate_error   = Signal(str, str)
    all_done          = Signal()
    failed            = Signal(str)


    def __init__(self, xy_list, chainages_list, settings: dict, parent=None):
        super().__init__(parent)
        self._xy_list        = xy_list        # list of np.ndarray
        self._chainages_list = chainages_list # list of np.ndarray
        self._settings       = settings

    def run(self):
        try:
            from geometry.candidates import CandidateGenerator, CandidateAlignment
            from geometry.projection import projected_to_wgs84
            from geometry.alignment import (
                reconstruct_alignment_projected,
                reconstruct_alignment_per_element,
            )

            # Use first track only for candidate generation (multi-track is Phase F)
            xy        = self._xy_list[0]
            chs       = self._chainages_list[0]
            work_epsg = self._settings.get("_work_epsg", 32633)

            # Unit sanity DEBUG log (one-shot per worker run).
            try:
                xs, ys = xy[:, 0], xy[:, 1]
                bbox_xy = (float(xs.min()), float(ys.min()),
                           float(xs.max()), float(ys.max()))
                width  = bbox_xy[2] - bbox_xy[0]
                height = bbox_xy[3] - bbox_xy[1]
                print(f"[CandidateWorker] working CRS EPSG:{work_epsg} | "
                      f"bbox {bbox_xy[0]:.1f},{bbox_xy[1]:.1f} → "
                      f"{bbox_xy[2]:.1f},{bbox_xy[3]:.1f} m "
                      f"(extent {width:.0f}×{height:.0f} m)")
            except Exception:
                pass

            gen = CandidateGenerator(xy, chs, self._settings)

            algo_ids = ["level1", "level2", "level3"]
            sweep_n = int(self._settings.get("sweep_n", 3))

            for algo_id in algo_ids:
                color = level_color(algo_id)

                # --- progress text callback (called from algorithm internals) ---
                def _pcb(msg, _id=algo_id):
                    self.progress_update.emit(_id, msg)

                # --- preview callback (MC only: intermediate element list → WGS84) ---
                def _prev_cb(elements, _id=algo_id, _color=color):
                    if not elements:
                        return
                    try:
                        geo_xy    = reconstruct_alignment_projected(elements, sample_interval=5.0)
                        geo_wgs84 = projected_to_wgs84(geo_xy, work_epsg)
                        preview = CandidateAlignment(
                            algorithm_id=_id,
                            label=gen.LABELS.get(_id, _id),
                            elements=elements,
                            n_elements=len(elements),
                            color_hex=_color,
                            geo_wgs84=geo_wgs84,
                        )
                        self.candidate_preview.emit(_id, preview)
                    except Exception:
                        pass

                try:
                    _pcb(tr("Starting…"))
                    c = gen.run_one_with_sweep(
                        algo_id, n=sweep_n,
                        progress_cb=_pcb, preview_cb=_prev_cb,
                    )
                    c.color_hex = color
                    # Compute dense WGS84 points + per-element WGS84 segments
                    if c.elements:
                        geo_xy      = reconstruct_alignment_projected(
                            c.elements, sample_interval=5.0)
                        c.geo_wgs84 = projected_to_wgs84(geo_xy, work_epsg)
                        # Per-element segments (for tooltip-rendering).
                        # Length-adaptive sampling + ONE batched projection
                        # for all samples (a per-element call ran the
                        # transformer 1000+ times on long corridors).
                        try:
                            total_len = sum(
                                float(e.get("length", 0.0)) for e in c.elements)
                            interval = min(20.0, max(2.0, total_len / 4000.0))
                            per_el = reconstruct_alignment_per_element(
                                c.elements, sample_interval=interval)
                            flat: list = []
                            spans: list = []
                            for el, pts in per_el:
                                spans.append((el, len(flat), len(pts)))
                                flat.extend(pts)
                            wgs_all = (projected_to_wgs84(flat, work_epsg)
                                       if flat else [])
                            seg_payload = []
                            for el, off, n in spans:
                                if not n:
                                    continue
                                seg_payload.append({
                                    "type":   el.get("type", "Line"),
                                    "params": _serialise_element_params(el),
                                    "points": [list(p)
                                               for p in wgs_all[off:off + n]],
                                })
                            c.geo_segments_wgs84 = seg_payload
                        except Exception:
                            c.geo_segments_wgs84 = []
                    else:
                        c.geo_wgs84 = []
                        c.geo_segments_wgs84 = []
                    self.candidate_ready.emit(algo_id, c)
                except Exception as exc:
                    import traceback
                    err_msg = f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}"
                    self.candidate_error.emit(algo_id, err_msg)

            self.all_done.emit()
        except Exception as exc:
            self.failed.emit(str(exc))


# ---------------------------------------------------------------------------
# Station auto-detection worker
# ---------------------------------------------------------------------------

class StationDetectWorker(QThread):
    """
    Fetch passenger stations/halts/stop-positions near the alignment via
    Overpass, snap them to the fitted element chain, dedupe by name.

    When every Overpass server fails, *fallback_stops* (the stop-like nodes
    that came with the fetched relation, see osm.query.stops_from_elements)
    stand in — only stops lying on the track itself, so the result carries
    a warning note.

    Emits stations_ready(list[Station], note) — chainage/dist already
    computed; note is "" for a full Overpass result.
    """
    stations_ready = Signal(list, str)
    status_update  = Signal(str)
    failed         = Signal(str)

    FALLBACK_NOTE = (
        tr("Overpass unavailable — used the stops mapped on the track itself; "
           "stations mapped beside the track may be missing. "
           "Try Auto-detect again later."))

    def __init__(self, elements: list, tracks: list, work_epsg: int,
                 max_dist_m: float = 100.0, fallback_stops: list | None = None,
                 parent=None):
        super().__init__(parent)
        self._elements   = elements
        self._tracks     = tracks
        self._work_epsg  = work_epsg
        self._max_dist_m = max_dist_m
        self._fallback   = list(fallback_stops or [])

    def run(self):
        from osm.query import (
            fetch_stations_in_bbox, OverpassUnavailable, friendly_error,
        )
        try:
            from geometry.stationing import Station, snap_stations, dedupe_by_name

            # Bounding box of the selected tracks (WGS84) + small margin
            lats, lons = [], []
            for t in self._tracks:
                for lat, lon in t.nodes:
                    lats.append(lat); lons.append(lon)
            if not lats:
                self.failed.emit(tr("No track nodes available for the search box."))
                return
            m = 0.01   # ≈ 1 km margin
            s, w, n, e = min(lats) - m, min(lons) - m, max(lats) + m, max(lons) + m
            cb = lambda msg: self.status_update.emit(msg)
            note = ""
            try:
                raw = fetch_stations_in_bbox(s, w, n, e, progress_cb=cb)
            except OverpassUnavailable as exc:
                if exc.category == "bad_query" or not self._fallback:
                    raise
                print(f"[StationDetectWorker] {exc}")
                raw = [r for r in self._fallback
                       if s <= r["lat"] <= n and w <= r["lon"] <= e]
                note = self.FALLBACK_NOTE
            self.status_update.emit(tr("{0} candidate nodes — snapping to alignment…", len(raw)))

            stations = [
                Station(name=r["name"], latlon=(r["lat"], r["lon"]), source="auto",
                        osm_id=r.get("id"), kind=r.get("kind", ""))
                for r in raw
            ]
            snap_stations(stations, self._elements, self._work_epsg)
            near = [s for s in stations if s.dist_m <= self._max_dist_m]
            unique = dedupe_by_name(near)
            self.status_update.emit(tr("{0} stations on this alignment.", len(unique)))
            self.stations_ready.emit(unique, note)
        except Exception as exc:
            import traceback
            import requests
            if isinstance(exc, (OverpassUnavailable,
                                requests.exceptions.RequestException)):
                self.failed.emit(friendly_error(exc))
            else:
                self.failed.emit(f"{exc}\n{traceback.format_exc()}")


# ---------------------------------------------------------------------------
# Station municipality / population lookup worker
# ---------------------------------------------------------------------------

class StationInfoWorker(QThread):
    """
    Look up the municipality each station lies in (Overpass is_in) and the
    municipality's population (Wikidata P1082, falling back to the OSM
    population tag).

    The input is a snapshot of (lat, lon) positions — the worker never
    touches Station objects; Step 6 applies the results on the GUI thread.

    Emits info_ready(list, note): one entry per position — None when no
    municipality was found, else {"municipality", "population",
    "population_year", "population_source"}; note is "" unless some
    populations had to fall back to OSM.
    """
    info_ready    = Signal(list, str)
    status_update = Signal(str)
    failed        = Signal(str)

    def __init__(self, points: list, parent=None):
        super().__init__(parent)
        self._points = [(float(lat), float(lon)) for lat, lon in points]

    def run(self):
        from osm.query import (
            fetch_municipalities, OverpassUnavailable, friendly_error,
        )
        try:
            from osm.wikidata import fetch_populations
            cb = lambda msg: self.status_update.emit(msg)
            found = fetch_municipalities(self._points, progress_cb=cb)
            pops, failed = fetch_populations(
                [m["wikidata"] for m in found if m], progress_cb=cb)
            results = []
            for m in found:
                if m is None:
                    results.append(None)
                    continue
                wd = pops.get(m["wikidata"])
                if wd is not None:
                    pop, year, src = wd[0], wd[1], "wikidata"
                elif m["population"] is not None:
                    pop, year, src = m["population"], m["population_year"], "osm"
                else:
                    pop, year, src = None, None, ""
                results.append({"municipality": m["name"], "population": pop,
                                "population_year": year,
                                "population_source": src})
            note = (tr("Wikidata did not answer for "
                       "{0} — OSM "
                       "population tags used there (may be outdated).",
                       nf.count(failed, 'municipality', 'municipalities'))) if failed else ""
            self.info_ready.emit(results, note)
        except Exception as exc:
            import traceback
            import requests
            if isinstance(exc, (OverpassUnavailable,
                                requests.exceptions.RequestException)):
                self.failed.emit(friendly_error(exc))
            else:
                self.failed.emit(f"{exc}\n{traceback.format_exc()}")


# ---------------------------------------------------------------------------
# Final export worker (uses pre-fitted elements — no re-fitting)
# ---------------------------------------------------------------------------

class FinalExportWorker(QThread):
    """
    Export a pre-fitted alignment to LandXML.

    Skips projection + geometry fitting (elements already chosen in Step 4/5).
    Does: element reprojection → OSM reference emit → elevation → LandXML build → write.

    The internal elements are in *work_epsg* (auto-UTM).  Before writing,
    all element coordinates are transformed to *output_epsg* via
    ``geometry.projection.transform_elements``.

    Parameters
    ----------
    elements_list   : list[list[dict]] — one fitted element list per track.
                      Coordinates are in work_epsg (auto-UTM).
    tracks          : list of Track objects (for OSM nodes + elevation sampling)
    settings        : dict from Step3Configure (geometry settings only)
    filepath        : output .xml path
    work_epsg       : internal auto-UTM EPSG (coordinate system of elements)
    output_epsg     : user-chosen output EPSG for LandXML
    force_positive  : if True, abs() applied to output coordinates
    xy_list         : list[np.ndarray] projected coords in work_epsg (for elevation)
    vertical_list   : list[list[dict]] | None — pre-computed vertical elements
                      per track, as confirmed in the Vertical Profile step.
                      When an entry is present the DEM is not queried at all:
                      the profile was already sampled against the *fitted*
                      centreline, which is also the axis <CoordGeom> uses.
                      A missing/empty entry falls back to sampling the raw OSM
                      polyline here, as it always did.
    """
    stage_changed             = Signal(str)
    station_progress          = Signal(float, float)
    osm_track_ready           = Signal(list)
    alignment_ready           = Signal(list)
    alignment_segments_ready  = Signal(list)   # per-element segments payload
    # Non-fatal: the per-element-segments build (tooltip-rich map display)
    # failed for one track, but the export itself still completed — Req 4's
    # fix means the map no longer depends on this succeeding, but a silent
    # failure here was undiagnosable before, so it's surfaced now.
    segment_build_warning     = Signal(str)
    finished                  = Signal(str, int)   # filepath, output_epsg
    failed                    = Signal(str)

    def __init__(self, elements_list, tracks, settings: dict,
                 filepath: str, work_epsg: int, output_epsg: int,
                 force_positive: bool = False, xy_list=None,
                 stations=None, vertical_list=None, parent=None):
        super().__init__(parent)
        self._elements_list  = elements_list
        self._vertical_list  = vertical_list or []
        self._tracks         = tracks
        self._settings       = settings
        self._filepath       = filepath
        self._work_epsg      = work_epsg
        self._output_epsg    = output_epsg
        self._force_positive = force_positive
        self._xy_list        = xy_list or []
        self._stations       = stations or []

    def run(self):
        try:
            self._export()
            self.finished.emit(self._filepath, self._output_epsg)
        except Exception as exc:
            import traceback
            self.failed.emit(f"{exc}\n{traceback.format_exc()}")

    def _export(self):
        from geometry.alignment import (
            reconstruct_alignment_projected,
            reconstruct_alignment_per_element,
        )
        from geometry.elevation import (
            interpolate_along_alignment, sample_elevations, fit_vertical_geometry,
        )
        from geometry.curvature import compute_chainages
        from geometry.projection import projected_to_wgs84, transform_elements
        from landxml.builder import build_landxml, write_landxml

        s               = self._settings
        sample_interval = s.get("sample_interval", 20.0)
        vc_length       = s.get("vc_length", 100.0)
        elevation_source = s.get("elevation_source", "cuzk_dmr5g")
        project_name    = s.get("project_name", "Railway Alignment")
        work_epsg       = self._work_epsg
        output_epsg     = self._output_epsg
        force_positive  = self._force_positive

        # ── Emit raw OSM reference overlay (always WGS84) ───────────────────
        self.osm_track_ready.emit(
            [[[lat, lon] for lat, lon in t.nodes] for t in self._tracks]
        )

        alignments: list[dict]            = []
        geo_wgs84_tracks: list[list]      = []
        per_element_segments: list[dict]  = []   # accumulated across tracks

        for idx, track in enumerate(self._tracks):
            # Pre-fitted elements in work_epsg (auto-UTM)
            h_elements_utm = (self._elements_list[idx]
                              if idx < len(self._elements_list) else [])

            self.stage_changed.emit(
                tr("Reconstructing geometry ({0}/{1}): {2}…",
                   idx + 1, len(self._tracks), track.name)
            )

            # Reconstruct dense display geometry in work_epsg (undistorted UTM)
            if h_elements_utm:
                geo_xy_utm = reconstruct_alignment_projected(
                    h_elements_utm, sample_interval=5.0
                )
            else:
                geo_xy_utm = []

            # Convert to WGS84 for map display (always from UTM, no sign flip)
            geo_latlon = projected_to_wgs84(geo_xy_utm, work_epsg) if geo_xy_utm else []
            geo_wgs84_tracks.append([[lat, lon] for lat, lon in geo_latlon])

            # Per-element segments (for tooltip-rich display after export).
            # Length-adaptive sampling + one batched projection call.
            if h_elements_utm:
                try:
                    total_len = sum(
                        float(e.get("length", 0.0)) for e in h_elements_utm)
                    interval = min(20.0, max(2.0, total_len / 4000.0))
                    per_el = reconstruct_alignment_per_element(
                        h_elements_utm, sample_interval=interval)
                    flat = []
                    spans = []
                    for el, pts in per_el:
                        spans.append((el, len(flat), len(pts)))
                        flat.extend(pts)
                    wgs_all = (projected_to_wgs84(flat, work_epsg)
                               if flat else [])
                    for el, off, n in spans:
                        if not n:
                            continue
                        per_element_segments.append({
                            "type":   el.get("type", "Line"),
                            "params": _serialise_element_params(el),
                            "points": [list(p) for p in wgs_all[off:off + n]],
                        })
                except Exception as exc:
                    self.segment_build_warning.emit(
                        tr("Map: per-element segment build failed for "
                           "{0} ({1}) — the post-export map falls "
                           "back to a plain merged view for this track.", track.name, exc))

            # ── Vertical profile ────────────────────────────────────────────
            # Confirmed in the Vertical Profile step? Then it was already
            # sampled along this very element chain and smoothed under the
            # user's gradient limit — re-querying the DEM here would only
            # re-introduce the old OSM-polyline stationing mismatch (and cost
            # several minutes).
            v_elements = (self._vertical_list[idx]
                          if idx < len(self._vertical_list) else None)
            if v_elements:
                self.stage_changed.emit(
                    tr("Using confirmed vertical alignment "
                       "({0}/{1}): {2}…", idx + 1, len(self._tracks), track.name)
                )
            else:
                self.stage_changed.emit(
                    tr("Querying DEM elevation ({0}/{1}): {2}…",
                       idx + 1, len(self._tracks), track.name)
                )
                xy_arr   = (self._xy_list[idx] if idx < len(self._xy_list)
                            else np.array([[0.0, 0.0]]))
                chainages = compute_chainages(xy_arr)
                total_len = float(chainages[-1]) if len(chainages) else 0.0

                sample_ch, sample_latlon = interpolate_along_alignment(
                    track.nodes, chainages, sample_interval=sample_interval
                )
                self.station_progress.emit(0.0, total_len)
                elevs      = sample_elevations(
                    sample_latlon,
                    source=elevation_source,
                    progress_cb=lambda done, tot: self.station_progress.emit(
                        (done / tot) * total_len if tot else total_len, total_len),
                )
                self.station_progress.emit(total_len, total_len)
                v_elements = fit_vertical_geometry(
                    sample_ch, elevs, vc_length=vc_length)

            # ── Reproject element coordinates to output CRS ──────────────────
            self.stage_changed.emit(
                tr("Reprojecting to EPSG:{0}…", output_epsg)
            )
            h_elements_out = transform_elements(
                h_elements_utm,
                from_epsg=work_epsg,
                to_epsg=output_epsg,
                force_positive=force_positive,
            )

            alignments.append({
                "name":      track.name,
                "elements":  h_elements_out,
                "vertical":  v_elements,
                "sta_start": 0.0,
            })

        # ── Emit reconstructed alignment for map display ─────────────────────
        self.alignment_ready.emit(geo_wgs84_tracks)
        if per_element_segments:
            self.alignment_segments_ready.emit(per_element_segments)

        self.stage_changed.emit(tr("Building LandXML…"))
        root = build_landxml(
            alignments,
            output_epsg=output_epsg,
            project_name=project_name,
            force_positive=force_positive,
            elevation_source=elevation_source,
        )

        self.stage_changed.emit(tr("Writing file…"))
        write_landxml(root, self._filepath)

        # ── Stations next to the LandXML, as COYPU's stops CSV ────────────
        if self._stations:
            import os
            from geometry.stationing import write_stations_csv, snap_stations
            base, _ = os.path.splitext(self._filepath)
            csv_path = base + ".csv"
            # Re-snap to the exported element chain so the CSV chainages are
            # exactly consistent with the LandXML internal stationing.
            try:
                if self._elements_list and self._elements_list[0]:
                    snap_stations(self._stations, self._elements_list[0],
                                  self._work_epsg)
            except Exception:
                pass   # keep previously computed chainages
            n = write_stations_csv(self._stations, csv_path)
            self.stage_changed.emit(
                tr("Wrote {0} to {1}",
                   nf.count(n, 'station', 'stations'), os.path.basename(csv_path)))


# ---------------------------------------------------------------------------
# Cross-section worker
# ---------------------------------------------------------------------------

class CrossSectionWorker(QThread):
    """
    Background worker for cross-section elevation analysis.

    Samples terrain elevation at the central alignment and at left/right
    perpendicular offsets every *interval_m* metres (ČÚZK DMR 5G by default,
    or OpenTopoData).

    Signals
    -------
    progress(current: int, total: int)  — stations processed so far
    finished(results: list)             — list of result dicts
    failed(error: str)
    """

    progress = Signal(int, int)
    finished = Signal(list)
    failed   = Signal(str)

    def __init__(
        self,
        elements:   list,
        work_epsg:  int,
        offset_m:   float,
        interval_m: float = 5.0,
        elevation_source: str = "cuzk_dmr5g",
        parent=None,
    ):
        super().__init__(parent)
        self._elements   = elements
        self._work_epsg  = work_epsg
        self._offset_m   = offset_m
        self._interval_m = interval_m
        self._elevation_source = elevation_source

    def run(self):
        try:
            from geometry.cross_section import compute_cross_section
            results = compute_cross_section(
                self._elements,
                self._work_epsg,
                self._offset_m,
                self._interval_m,
                elevation_source=self._elevation_source,
                progress_cb=lambda cur, tot: self.progress.emit(cur, tot),
            )
            self.finished.emit(results)
        except Exception as exc:
            self.failed.emit(str(exc))


# ---------------------------------------------------------------------------
# Vertical profile sampling worker
# ---------------------------------------------------------------------------

class ProfileSampleWorker(QThread):
    """
    Sample terrain elevation along the *fitted* centreline for the Vertical
    Profile step.

    This is the only slow part of that step — the smoothing itself is pure
    numpy and runs debounced on the GUI thread. A 135 km line at 20 m is
    ~6 750 per-point ČÚZK queries, so progress is reported per point.

    Signals
    -------
    progress(done: int, total: int)
    finished(s: np.ndarray, z: list[float | None])
        ``object`` payloads: the chainage array does not survive a typed
        Signal(list), and ``None`` marks a DEM miss (bridged downstream).
    failed(error: str)
    """

    progress = Signal(int, int)
    finished = Signal(object, object)
    failed   = Signal(str)

    def __init__(
        self,
        elements:  list,
        work_epsg: int,
        interval:  float = 20.0,
        elevation_source: str = "cuzk_dmr5g",
        parent=None,
    ):
        super().__init__(parent)
        self._elements  = elements
        self._work_epsg = work_epsg
        self._interval  = interval
        self._elevation_source = elevation_source

    def run(self):
        try:
            from geometry.elevation import sample_elevations
            from geometry.profile import sample_points_along_elements

            s, latlon = sample_points_along_elements(
                self._elements, self._work_epsg, self._interval)
            if not len(s):
                self.finished.emit(s, [])
                return

            z = sample_elevations(
                latlon,
                source=self._elevation_source,
                progress_cb=lambda done, tot: self.progress.emit(done, tot),
            )
            self.finished.emit(s, z)
        except Exception as exc:
            self.failed.emit(str(exc))


# ---------------------------------------------------------------------------
# Consolidate step workers (Part L) — Scan and Apply were synchronous on the
# GUI thread; a long scan/apply on a large alignment made the "progress"
# label a no-op (Qt never got a chance to repaint mid-call) and froze the UI.
# ---------------------------------------------------------------------------

class ConsolidationScanWorker(QThread):
    """
    Runs `find_consolidation_groups` off the GUI thread.

    Signals
    -------
    progress(done: int, total: int)  — runs evaluated so far
    finished(groups: list)
    failed(error: str)
    """

    progress = Signal(int, int)
    finished = Signal(list)
    failed   = Signal(str)

    def __init__(self, model, max_straight_m: float, max_dev_m: float, parent=None):
        super().__init__(parent)
        self._model = model
        self._max_straight_m = max_straight_m
        self._max_dev_m = max_dev_m

    def run(self):
        try:
            from geometry.candidates import find_consolidation_groups
            groups = find_consolidation_groups(
                self._model, max_straight_m=self._max_straight_m,
                max_dev_m=self._max_dev_m,
                progress_cb=lambda done, total: self.progress.emit(done, total),
            )
            self.finished.emit(groups)
        except Exception as exc:
            self.failed.emit(str(exc))


class ConsolidationApplyWorker(QThread):
    """
    Runs `apply_consolidation` off the GUI thread.

    Signals
    -------
    progress(done: int, total: int)  — groups applied so far
    finished(applied: int, messages: list)
    failed(error: str)
    """

    progress = Signal(int, int)
    finished = Signal(int, list)
    failed   = Signal(str)

    def __init__(self, model, groups: list, parent=None):
        super().__init__(parent)
        self._model = model
        self._groups = groups

    def run(self):
        try:
            from geometry.candidates import apply_consolidation
            applied, msgs = apply_consolidation(
                self._model, self._groups,
                progress_cb=lambda done, total: self.progress.emit(done, total),
            )
            self.finished.emit(applied, msgs)
        except Exception as exc:
            self.failed.emit(str(exc))


class BatchSpiralExtendWorker(QThread):
    """
    Runs `batch_extend_spirals` off the GUI thread (Part D).

    Signals
    -------
    progress(done: int, total: int)  — PIs processed so far
    finished(result: BatchExtendResult)
    failed(error: str)
    """

    progress = Signal(int, int)
    finished = Signal(object)
    failed   = Signal(str)

    def __init__(self, model, target_length: float, mode: str,
                min_radius: float | None = None, parent=None):
        super().__init__(parent)
        self._model = model
        self._target_length = target_length
        self._mode = mode
        self._min_radius = min_radius

    def run(self):
        try:
            from geometry.candidates import batch_extend_spirals
            result = batch_extend_spirals(
                self._model, self._target_length, mode=self._mode,
                min_radius=self._min_radius,
                progress_cb=lambda done, total: self.progress.emit(done, total),
            )
            self.finished.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))
