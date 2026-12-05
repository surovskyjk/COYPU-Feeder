# 7 Stations and cross-section analysis (steps 6 and 7)

[← Contents](index.md)

## Step 6 — Stations

![Step 6 — three auto-detected stops of the example line on the map and in the station table](../img/07-stations.png)

*Step 6 with the prepared example line; the three stops Alfa, Beta and Gama were supplied with the
example instead of a live OpenStreetMap query. Municipality and population are empty because the
lookup was not run.*

The chainage of every station is measured along the fitted alignment, on the same chainage axis
as the alignment and its vertical profile (in the LandXML file exactly so when it is exported in the
working UTM system — see [chapter 9](09-export.md#output-coordinate-system)). The station table is in the wide panel under the map; the step
panel on the right holds the buttons and the stopping-pattern rules.

### Adding stations

- **⚡ Auto-detect** — asks OpenStreetMap for passenger stations, halts and train stop positions
  within 100 m of the alignment. Each name appears once (the closest occurrence wins). If no
  Overpass server answers, the application falls back to the stops that came with the line in
  Step 1 (only those mapped on the track itself) and says so; run it again later for the full set.
  This fallback is not available after reopening a saved project.
- **📍 Place on map** — switches on click mode: click the map, type the name in **New station**
  and click **OK**. The point is snapped to the alignment; a click more than 500 m from the
  alignment is refused (*Too far from alignment*).
- **＋ Add row** — type the name, then the **Station chainage [km]:**; the stop is placed on the
  alignment at that chainage.

Station names must be unique; a duplicate is refused with *Duplicate name*.

### Municipality and population

**🏛 Municipality & population** looks up, for every station, the municipality it lies in (from the
OpenStreetMap administrative boundaries) and its number of inhabitants (from Wikidata, or the OSM
`population` tag when Wikidata has none). It is a separate lookup, so a missing source never stops
the station detection. Rows whose municipality or population you typed in yourself are left alone;
clear both cells to have a row looked up again.

### The station table

| Column | Content | Editable |
|---|---|---|
| **km** | chainage in km (3 decimals); editing it moves the marker along the alignment | yes |
| **Dwell [s]** | dwell time in seconds, default 30 | yes |
| **Name** | station name (unique) | yes |
| **Municipality** | municipality | yes |
| **Population** | inhabitants; `12 500`, `12,500` and `12.500` are all read as 12 500 | yes |
| **Os**, **Sp**, **Ex** | which train categories stop there (tick boxes) | yes |
| **Source** | `auto` or `manual`, and the OSM type (`station`, `halt`, `stop_position`) | no |
| **✕** | deletes the row | — |

The table is always sorted by chainage. The caption shows the number of stations and of stops in
each pattern.

### Stopping patterns (COYPU)

The **Os / Sp / Ex** columns follow the same rules as COYPU:

- **Os** (local trains) — every stop, unless you untick it;
- **Sp** (semi-fast trains) — the first and the last stop, and every stop whose municipality has at
  least the **Sp threshold:** number of inhabitants (default 2 000). A stop with an unknown
  population never qualifies by the rule;
- **Ex** (express trains) — the first and the last stop.

Ticking **Sp** or **Ex** yourself is a manual override: the cell shows **✎** in italics and keeps
your choice when the threshold changes. **Reset overrides** clears every manual Sp and Ex tick and
applies the rules again. Untick **Automatic** to set Sp only by hand (the threshold is then
disabled).

### Saving the list

The stations are written automatically next to the LandXML file in Step 9. **💾 Export CSV…**
saves the list as COYPU's stops CSV at any time (default name `stations.csv`). The format is
described in [File formats](11-file-formats.md).

Click **Next →** to continue.

## Step 7 — Cross-Section

![Step 7 — results of the cross-section analysis of the example line](../img/07-cross-section.png)

*Step 7 after **Run Analysis** on the prepared example line (ČÚZK DMR 5G terrain).*

This optional step samples the terrain at points to the left and right of the centreline to show
where large embankments or cuttings would be needed. It does not change the alignment or the
exported vertical profile.

| Parameter | Default | Range | Meaning |
|---|---|---|---|
| **Offset distance:** | 10.0 m | 1–500 m | perpendicular distance of the left and right sample points from the centreline |
| **Colour threshold:** | 2.0 m | 0.1–100 m | height differences below it are drawn green, above it increasingly red |
| **Elevation source:** | **ČÚZK DMR 5G (CZ, ~0.2 m accuracy)** | or **OpenTopoData (EU-DEM/SRTM, ~25–30 m)** | terrain model; ČÚZK points without data are filled from OpenTopoData |

1. Set the parameters.
2. Click **Run Analysis**. The terrain is sampled every 5 m along the alignment at three points
   (centre, left, right); the progress bar shows *Querying elevations… n / N stations*. On a long
   line this takes several minutes.
3. Read the **Results**: **Stations analysed:**, **Max |diff| left:**, **Max |diff| right:**
   (the largest height difference between the side point and the centre) and
   **Stations > threshold:**.
4. Look at the map: the left and right sample lines are coloured from green to red.
5. Optionally click **Export CSV…** to save the results.
6. Click **Continue →**.

![Map detail: left and right sample lines of the cross-section analysis, green where the terrain is flat](../img/07-cross-section-map.png)

To leave the step out, click **Skip →** — the vertical profile does not depend on it.

---

[← Previous: Refine & Consolidate](06-refine-and-consolidate.md) · [Contents](index.md) · [Next: Vertical profile →](08-vertical-profile.md)
