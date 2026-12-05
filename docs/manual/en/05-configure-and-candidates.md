# 5 Configuration and candidate alignments (steps 3 and 4)

[← Contents](index.md)

## Step 3 — Configure

![Step 3 — Configure panel with the default values](../img/05-configure.png)

*The Configure panel (the step panel is narrow, so the right edge of the fields is cut off).*

The values in this step apply to the current project. The first three geometry values are
pre-filled from **Settings ▸ Preferences… ▸ Engineering defaults (new projects)** (see
[chapter 10](10-projects-and-settings.md)).

| Group | Field | Default | Range | Meaning |
|---|---|---|---|---|
| **Project** | **Project name:** | `Railway Alignment` (when left empty) | — | written into the LandXML `<Project>` element and suggested as the project file name |
| **Alignment Geometry** | **Max deviation (PI tolerance):** | 1.00 m | 0.1–10 m | Douglas-Peucker tolerance used to extract the tangent polygon (the Points of Intersection, PIs) from the OSM polyline. 0.5 m hugs the OSM data (many short elements), 3.0 m generalises heavily. |
| | **Minimum curve radius:** | 150 m | 50–10 000 m | lower limit for the radius of all circular curves. Where two PIs are so close that even this radius does not fit, a smaller radius is used — C1 continuity has priority. |
| | **Spiral length (Level 3):** | 20 m | 0–200 m (0 = **Disabled**) | length of each entry and exit transition curve (clothoid); shortened automatically where the tangents are too short, and a curve without room for spirals falls back to a plain arc |
| | **Auto-consolidate curve runs (recommended)** | on | — | merges runs of curves turning the same way and joined by short straights into one curve during fitting, within the max deviation |
| **Export Settings** | **Elevation sample interval:** | 20.00 m | 1–500 m | initial value of the sample interval in Step 8 |
| | **Vertical curve length:** | 100.00 m | 10–2000 m | initial length of the parabolic vertical curves in Step 8 |
| | **Elevation source:** | **ČÚZK DMR 5G (CZ, ~0.2 m accuracy)** | or **OpenTopoData (EU-DEM/SRTM, ~25–30 m)** | initial terrain source in Step 8 |

The three **Export Settings** only seed the vertical profile; they do not affect the horizontal
geometry. Step 8 has its own copies of these controls.

1. Fill in **Project name:**.
2. Adjust the values if needed (hover a field for an explanation).
3. Click **Next → Candidates**.

## Step 4 — Candidates

![Step 4 — three candidate alignments of the example line; Level 3 is drawn on the map](../img/05-candidates.png)

*Step 4 with the prepared example line.*

The application computes three alignment *levels* in the background and draws each one on the map
as it finishes:

| Card | Map colour | What it is |
|---|---|---|
| **Level 1 — OSM Polyline** | purple | the raw OSM geometry, one Line per pair of nodes; exact, but not a design alignment (no C1 continuity) — a reference only |
| **Level 2 — Lines + Arcs** | orange | a tangent polygon derived from the OSM line with a circular curve tangent to both tangents at every PI; C1-continuous |
| **Level 3 — Lines + Spirals + Arcs** | teal | as Level 2, plus clothoid transition curves at every curve; the spiral end radius matches the arc exactly; C1-continuous |

For Levels 2 and 3 the application tries three PI tolerances (0.5×, 1× and 2.5× the
**Max deviation (PI tolerance):** from Step 3) and keeps the best result of each level. Curves
that the simplification split into several pieces are merged again; the alignment starts and ends
exactly at the ends of the OSM track.

Each card shows:

- **Max deviation:** — the largest distance between the alignment and the OSM track,
- **RMSE:** — root mean square of that distance,
- **Elements:** — the number of elements, with the number of curve runs merged automatically,
- **C1 mismatch:** — the largest change of direction at an element joint; green below 0.1°,
  amber below 1°, red otherwise.

Move the mouse over a card to emphasise its line on the map.

1. Wait until the panel says *3/3 algorithms succeeded. Select one to continue to Step 5.*
2. Compare the cards. For COYPU you normally want **Level 3 — Lines + Spirals + Arcs**.
3. Click **Select This** on the chosen card. Step 5 opens.

**← Back to Configure** returns to Step 3 to change the settings and compute again.

> Only Levels 2 and 3 have Points of Intersection, so only they can be edited in Step 5.

---

[← Previous: Finding a line and selecting tracks](04-find-and-select.md) · [Contents](index.md) · [Next: Refine & Consolidate →](06-refine-and-consolidate.md)
