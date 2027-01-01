# 5 Settings and candidates (steps 3 and 4)

[← Contents](index.md)

## Step 3: Settings

![The step Settings with the default values](../img/05-configure.png)

The values apply to the current project. The values of the geometry are filled in from
**Project ▸ Preferences… ▸ Default values of new projects**, see
[chapter 10](10-projects-and-settings.md). Point at a field to read more about it.

| Group | Field | Default | Range | Meaning |
|---|---|---|---|---|
| **Project** | **Project name:** | `Railway Alignment` when left empty | – | written into the LandXML element `<Project>` and offered as the name of the project file |
| **Alignment geometry** | **Largest deviation:** | 1.00 m | 0.1–10 m | tolerance (Douglas-Peucker) with which the tangent polygon and its vertices are taken from the OSM track. 0.5 m follows the data closely with many short elements, 3.0 m simplifies a lot. It is also the limit used in the later steps. |
| | **Smallest radius:** | 150 m | 50–10,000 m | lower limit of the radius of all circular curves. Where two vertices are so close that even this radius does not fit, a smaller one is used, because an alignment without kinks comes first. |
| | **Transition length:** | 20 m | 0–200 m, 0 = **Disabled** | length of every transition curve (clothoid) in level 3. It is shortened where the straights are too short. A curve without room for transition curves stays a plain circular curve. |
| | **Merge curve runs** | on | – | merges curves of the same direction joined by short straights into one curve, within the largest deviation |
| **Export settings** | **Sample interval:** | 20.00 m | 1–500 m | first value of the sample interval in step 8 |
| | **Vertical curve length:** | 100.00 m | 10–2000 m | first value of the length of vertical curves in step 8 |
| | **Elevation source:** | **ČÚZK DMR 5G (~0.2 m)** | or **OpenTopoData (~25–30 m)** | first value of the terrain source in step 8 |

The export settings do not change the horizontal alignment.

Click **Calculate candidates** to go on.

## Step 4: Candidates

![The three candidates of line 092](../img/05-candidates.png)

The application calculates three *levels* and draws each one on the map as soon as it is ready:

| Level | What it is |
|---|---|
| **Level 1 — OSM track** | the OSM geometry itself, one straight between every two points. Exact, but not a design alignment, because it has kinks. For comparison only. |
| **Level 2 — Straights and circular curves** | a tangent polygon made from the OSM track, with a circular curve at every vertex. No kinks. |
| **Level 3 — With transition curves** | as level 2, with transition curves (clothoids) at every curve. No kinks and no jumps in the radius. |

For levels 2 and 3 the application tries 0.5, 1 and 2.5 times the **Largest deviation:** from
step 3 and keeps the best result. The alignment starts and ends exactly at the ends of the OSM
track.

Each level shows:

- **Largest deviation:** the largest distance between the alignment and the OSM track, beside its
  limit, with a warning when it is over;
- **RMS deviation:** the root mean square of that distance;
- **Elements:** their number, and how many curve runs were merged;
- **Largest kink:** the largest change of direction at a joint.

Point at a level to highlight its line on the map.

1. Wait until the panel says *3 of 3 levels are ready.*
2. Compare the levels. For COYPU Speed you normally want **Level 3 — With transition curves**.
3. Click **Select**. The step **Edit alignment** opens.

**Back** returns to the settings, for example to change a value and calculate again.

> Only levels 2 and 3 have vertices, so only they can be edited in step 5.

---

[← Previous: Finding a line and selecting tracks](04-find-and-select.md) · [Contents](index.md) · [Next: Editing the alignment →](06-refine-and-consolidate.md)
