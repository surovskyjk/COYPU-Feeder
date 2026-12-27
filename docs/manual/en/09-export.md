# 9 Export (step 9)

[← Contents](index.md)

The last step writes the result: a **LandXML 1.2** file with the horizontal alignment, the vertical
profile and a cant block, and — when the station list of Step 6 is not empty — COYPU's **stops
CSV** next to it. Nothing in this step changes the alignment; you can go back, edit and export
again as often as you like.

![Step 9 after a successful export: output coordinate system S-JTSK, the progress bar at 100 % and the exported alignment on the map](../img/09-export-done.png)

*Step 9 after a successful export of the example line (basemap: ČÚZK Ortofoto).*

## Output coordinate system

The application computes the whole alignment in metres in a UTM zone chosen automatically from
the position of the track (the *working system*). In the **Output Coordinate System** box you
choose the system the file is written in; all coordinates are transformed when the file is
written.

| Control | Default | Meaning |
|---|---|---|
| **Preset:** | **UTM zone 33N (EPSG:32633)** | one of the systems listed below |
| **Custom EPSG:** | empty | any EPSG code as a number (for example `5514`); when filled in, it overrides **Preset:** |
| **Force all coordinates positive** | off | removes the minus sign from every output coordinate without changing the numeric value — for the positive S-JTSK convention with EPSG:5514 |

The presets:

| Preset | EPSG |
|---|---|
| **WGS 84 (EPSG:4326)** | 4326 |
| **S-JTSK / Krovak East North (EPSG:5514)** | 5514 |
| **UTM zone 32N (EPSG:32632)** | 32632 |
| **UTM zone 33N (EPSG:32633)** | 32633 |
| **UTM zone 34N (EPSG:32634)** | 32634 |
| **ETRS89 / UTM zone 32N (EPSG:25832)** | 25832 |
| **ETRS89 / UTM zone 33N (EPSG:25833)** | 25833 |
| **Auto UTM (from track centroid)** | the working system itself |

For Czech data, COYPU works with **S-JTSK / Krovak East North (EPSG:5514)**.

> **Lengths and chainages depend on the output system.** When the file is written in a projected
> system other than the working system, every length, radius and spiral parameter, and therefore
> every chainage in `<CoordGeom>` and `<Cant>`, is measured in the output system's map projection.
> The chainages of the vertical profile and of the stations CSV stay those of the working system.
> The two therefore differ slightly, and the difference grows with the length of the line. If they
> must match exactly, export with **Auto UTM (from track centroid)**.
>
> **WGS 84 changes only the coordinates.** With **WGS 84 (EPSG:4326)** the coordinates are
> latitude and longitude in decimal degrees; every length, radius, spiral parameter and chainage
> stays in metres, exactly as computed in the working system, so it matches the vertical profile
> and the stations CSV. `<Units>` states both: `linearUnit="meter"` and
> `latLongAngularUnit="decimal degrees"`.
>
> **Do not use WGS 84 for COYPU.** COYPU draws arcs and spirals directly in the file's
> coordinates, with the file's lengths and radii, so it needs a projected system in metres such
> as S-JTSK.

## Exporting

1. Choose the output system in **Preset:**, or type a code into **Custom EPSG:**.
2. For S-JTSK with positive coordinates, tick **Force all coordinates positive**.
3. Click **Browse…**. In the dialog **Save LandXML file** choose a folder and a file name and click
   **Save**. The path appears in the field next to the button (its placeholder reads *Choose
   output file…*).
4. Optionally click **👁 Preview LandXML** to look at the file before it is written (see below).
5. Click **▶ Start Export**. The progress bar and the line under it show the stage:
   - *Reconstructing geometry (1/1): …*
   - *Using confirmed vertical profile (1/1): …* — or, if no terrain was sampled in Step 8,
     *Querying DEM elevation (1/1): …* together with *Chainage: … / … m*
   - *Reprojecting to EPSG:…*
   - *Building LandXML…*
   - *Writing file…*
   - *Wrote N station(s) to ….csv* (only when there are stations)
6. Wait for **Export complete!**. The status bar repeats the result with the EPSG code and the
   path of the file.

While the export runs, **▶ Start Export** and **← Back to Vertical Profile** are disabled. If something
goes wrong, a dialog **Export failed** shows the reason (see
[Troubleshooting](12-troubleshooting.md)).

## What is written

| File | When | Content |
|---|---|---|
| the LandXML file you chose (`.xml`) | always | the horizontal alignment (`<CoordGeom>`), the vertical profile (`<Profile>`), a `<Cant>` block and the coordinate system — see [File formats](11-file-formats.md#landxml-12-xml) |
| `<same name>.csv` in the same folder | only when the station list of Step 6 is not empty | COYPU's stops CSV — see [File formats](11-file-formats.md#stops-csv-csv) |

For example, exporting to `kolin_ledecko.xml` also writes `kolin_ledecko.csv`. A CSV file of that
name that already exists is replaced. Before the CSV is written, the station chainages are
projected once more onto the exported alignment.

**The vertical profile.** The export writes the profile of Step 8 as it is — the PVIs and, if
switched on, the parabolic vertical curves (`<ParaCurve>`). The terrain is not queried again.
Only when no terrain was sampled in Step 8 does the export sample it itself: along the original
OSM track (not the fitted alignment), with **Elevation sample interval:**, **Vertical curve
length:** and **Elevation source:** from Step 3, and with a simpler fit that has no gradient limit.
This takes several minutes on a long line. Sample and confirm the profile in Step 8 instead —
see [chapter 8](08-vertical-profile.md).

**Cant.** OpenStreetMap does not contain cant, so the `<Cant>` block carries a station at every
element joint with an applied cant of 0 mm (gauge 1.435 m, superelevation base 1.500 m). Cant is
designed later in COYPU.

**Disclaimer.** The `<Project>` element of every file carries a description saying that the
geometry was fitted from OpenStreetMap data (© OpenStreetMap contributors, ODbL) and is not a
surveyed or design alignment, that cant values are placeholders, and — when **Elevation source:**
in Step 3 is ČÚZK DMR 5G — the ČÚZK credit.

## Previewing the LandXML

**👁 Preview LandXML** builds the file in memory, in the output system you chose, and shows it in
a read-only window titled **LandXML preview — EPSG:…**. Nothing is written to disk.

![The LandXML preview window: the Project description, units, the coordinate system EPSG:5514 and the first Line, Spiral and Curve elements](../img/09-landxml-preview.png)

*Part of the preview of the example line in S-JTSK (EPSG:5514), without positive coordinates.*

The note at the top of the window says whether the vertical `<Profile>` is included. If no
profile exists yet, it says *No vertical &lt;Profile&gt; yet — confirm one in the Vertical
Profile step, or it is sampled from the DEM during the export itself.*

## After the export

When the export has finished, the exported alignment is drawn on the map again with its usual
element colours (see the map legend); hover an element to see its parameters. Two buttons appear:

| Button | What it does |
|---|---|
| **📍 Zoom to exported line** | zooms the map to the exported alignment |
| **🔄 Export Another Railway** | clears the current project and returns to Step 1 |

> **Save before you start over.** **🔄 Export Another Railway** clears the tracks, the alignment,
> the stations and the profile at once, without asking whether you want to save. Save the project
> first with **File ▸ Save project** (Ctrl+S) if you want to keep it.

The note above the buttons still describes the overlays as a red solid line and a cyan dashed
line; in version 1.3.0 the map uses the colours of the legend instead.

**← Back to Vertical Profile** goes back one step, to **Step 8 — Vertical Profile**. To edit the alignment,
click **5 Refine & Consolidate** in the sidebar. After an edit, Step 9 is refreshed from the new
geometry the next time you open it; export again to update the files.

The export settings (output system, file name) are not stored in the project file — choose them
again after reopening a project.

---

[← Previous: Vertical profile](08-vertical-profile.md) · [Contents](index.md) · [Next: Projects and settings →](10-projects-and-settings.md)
