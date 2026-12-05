# 8 Vertical profile (step 8)

[← Contents](index.md)

In this step the terrain is sampled along the fitted centreline and smoothed into a vertical
profile of constant-grade tangents with parabolic vertical curves, under a hard maximum gradient.
Because the samples are taken along the *fitted* alignment, the LandXML `<Profile>` and the
horizontal geometry share one chainage axis. A profile chart replaces the element table under the
map.

![Step 8 — sampled terrain (thin line) and design profile (bold line) of the example line; the mouse is over the chart and the matching point is marked on the map](../img/08-vertical.png)

*Step 8 with the prepared example line (terrain from ČÚZK DMR 5G). The read-out at the top of the
chart belongs to the mouse position; the blue dot on the map marks the same chainage.*

## Terrain sampling

| Control | Default | Range | Meaning |
|---|---|---|---|
| **Elevation source:** | from Step 3 (**ČÚZK DMR 5G (CZ, ~0.2 m accuracy)**) | or **OpenTopoData (EU-DEM/SRTM, ~25–30 m)** | ČÚZK DMR 5G is the Czech national lidar terrain model; points outside its coverage are filled from OpenTopoData |
| **Sample interval:** | from Step 3 (20.0 m) | 5–200 m | distance between samples; a smaller value is more faithful but needs proportionally more queries |

1. Choose the source and the interval.
2. Click **Sample terrain**. The progress bar shows the remaining time.
3. Wait for *Sampled N points.* If some points had no terrain data, the message adds how many; the
   gaps are bridged.

## Smoothing

The profile is recomputed immediately whenever you change a value.

| Control | Default | Range | Meaning |
|---|---|---|---|
| **Algorithm:** | **Gradient-constrained (PVI)** | or **Moving window filter** | *Gradient-constrained* simplifies the terrain straight into PVIs. *Moving window* first filters out small terrain spikes, then simplifies. Both then enforce the gradient limit. |
| **Max gradient:** | 15.0 ‰ | 0.5–40 ‰ | hard limit of the gradient. Where the terrain is steeper, the design line leaves the terrain (cut or fill) instead of exceeding the limit. |
| **Δz tolerance:** | 0.50 m | 0.05–5 m | the design line stays within this height of the terrain before the gradient limit is applied; larger ⇒ fewer PVIs |
| **Window:** | 150 m | 50–300 m | filter window length (Moving window only) |
| **Polynomial order:** | 2 | 0–4 | 0 = plain moving average, 1–4 = Savitzky-Golay filter (Moving window only) |
| **Insert vertical curves (ParaCurve)** | on | — | a parabolic vertical curve at every interior PVI; without them the exported profile is a polyline with kinks |
| **Curve length:** | from Step 3 (100 m) | 20–2000 m | nominal vertical-curve length; shortened automatically where the neighbouring tangents are too short |

## Direct connections (tunnels / bridges)

Inside a direct-connection range the terrain is replaced by a straight line between the elevations
at its two ends, and the ends become fixed PVIs that no smoothing removes. Use it for tunnels and
viaducts, where the terrain is not the track level.

![A direct connection between km 2.715 and 2.942 on the profile chart and in the table](../img/08-direct-connection.png)

*A range added with **＋ Add range** is highlighted on the chart and listed in the table.*

To add a range by typing:

1. Click **＋ Add range**. A short range in the middle of the line is added.
2. Edit **Start [km]** and **End [km]** in the table, and optionally a **Label**.

To add a range on the chart:

1. Click **📍 Pick on profile**.
2. Drag across the profile chart from the start to the end of the range.

**✕** in a row deletes the range.

## The profile chart

The chart shows the sampled terrain (thin line), the design profile (bold line) and the direct
connections (highlighted). Chainage is in km, elevation in metres.

- **Mouse wheel** zooms, **dragging** pans, **double-click** resets the view.
- Moving the mouse shows a read-out with the chainage, the terrain and design elevations and the
  design gradient in ‰.
- The chart is linked to the map: a blue dot on the map marks the chainage under the mouse, and
  moving the mouse along the alignment on the map moves the crosshair in the chart.

## Results and confirmation

The **Profile** box shows:

- **Max gradient:** — the steepest design gradient reached, with the limit,
- **Min / max elevation:**,
- **Max cut / fill:** — the largest distance of the design line below / above the terrain,
- **PVIs / samples:** — the number of PVIs and of terrain samples (and of samples without data).

Click **Apply / Confirm Profile →** to hand the profile to the export. Step 9 opens.

If you change the horizontal alignment after sampling, the step warns *⚠ The alignment changed
after sampling — re-sample terrain for an exact profile.* The old samples are kept until you click
**Sample terrain** again.

Step 9 always uses the current profile of this step — also when you open it from the sidebar
without clicking **Apply / Confirm Profile →**. Only when no terrain has been sampled at all does
the export sample the terrain itself, along the original OSM track instead of the fitted alignment
and with a simpler fit that has no gradient limit (see [chapter 9](09-export.md)).

---

[← Previous: Stations and cross-section analysis](07-stations-and-cross-section.md) · [Contents](index.md) · [Next: Export →](09-export.md)
