# 12 Troubleshooting

[← Contents](index.md)

Most problems come from the online services the application depends on: the Overpass servers
(OpenStreetMap data), the ČÚZK and OpenTopoData terrain services and the map tile servers. The
messages below are quoted as the application shows them. Detailed messages (per server, or a
technical traceback) are also written to the **Log**.

## OpenStreetMap and the Overpass servers

COYPU Feeder asks several public Overpass servers in turn (`overpass-api.de` and its two
back-ends `lz4.overpass-api.de` and `z.overpass-api.de`, `overpass.private.coffee`,
`maps.mail.ru`). A server that answers moves to the front of the list for the rest of the
session. While it waits, the status line of the step shows what is happening, for example:

- *Asking overpass-api.de (1/5)…*
- *overpass-api.de is rate-limited — waiting N s for a free slot…*
- *overpass-api.de: no answer in time — trying the next server…*
- *All Overpass servers busy — retrying in 10 s…* (searches and station queries get a second
  round)
- *Asking api.openstreetmap.org directly…* (when a line is loaded and no Overpass server answered,
  the official OSM API is used instead)
- *Loaded from cache.* (the same query was answered recently; see [OSM cache](11-file-formats.md#osm-cache))

Busy servers can keep a request in a queue for up to half a minute before they answer; the
application gives up on one query after about two and a half minutes.

When every server fails, the first line of the message says why, and one line per server
follows (for example `  • overpass-api.de: overloaded (HTTP 504)`):

| Message | Meaning | What to do |
|---|---|---|
| *The Overpass servers are busy right now (rate-limited or overloaded). Please try again in a minute or two.* | the servers refused the request because of load (HTTP 429, 502, 503, 504) | wait a minute or two and try again |
| *The Overpass servers did not answer in time — they are probably overloaded. Please try again in a minute or two.* | no answer within the time limit | as above |
| *Could not reach any Overpass server. Please check your internet connection.* | no server could be reached at all | check your internet connection, proxy or firewall |
| *Overpass rejected the query (HTTP 400) — the search text may contain characters it cannot handle.* | the server could not process the search | change the search text |
| *The Overpass servers returned errors. Please try again later.* | other server errors | try again later |

Messages from the OSM API:

| Message | What to do |
|---|---|
| *The requested OSM relation was not found. Please check the relation ID.* | check the number in **By relation ID:** |
| *The OpenStreetMap server is busy (HTTP …). Please try again in a minute or two.* | wait and try again |
| *The OpenStreetMap server refused the request (HTTP …).* | try again later |
| *Could not reach the OpenStreetMap servers. Please check your internet connection.* / *Could not connect to the OpenStreetMap servers. Please check your internet connection.* | check your connection |
| *The OpenStreetMap servers did not answer in time. Please try again in a minute or two.* | wait and try again |
| *The OpenStreetMap server sent an unreadable response. Please try again.* | try again |

Where the messages appear:

- **Step 1 searches** — a dialog **Search error**.
- **Loading a line** — a dialog **Fetch error**: *Could not load relation N.* followed by the
  reason.
- **In View** tab — the status line under the button: *Search failed: …*
- **🔄 Update list** (Czech Railways) — *Update failed: … — keeping the current snapshot (N
  lines).* The list you had stays usable.
- **⚡ Auto-detect** (Step 6) — *⚠ Auto-detect failed: …*; hover the message for the details per
  server.
- **🏛 Municipality & population** (Step 6) — *⚠ Municipality lookup failed: …*

## Finding and loading a line

| Message | Cause | What to do |
|---|---|---|
| *⚠ View too large (… km). Zoom in to ≤ 20 km and try again.* | the **In View** search works only for a map view of at most about 20 × 20 km | zoom in and click the search again |
| **Invalid ID** — *Please enter a numeric OSM relation ID.* | the relation ID field contains something other than digits | type only the number |
| **No tracks found** — *The relation was fetched but no continuous track could be extracted.* | the relation has no ways, or its ways are not connected | choose another relation, or fix the data in OpenStreetMap |
| **Parse error** — *Failed to parse track data: …* | the downloaded data could not be read | try again; if it persists, try another relation |
| **No tracks** — *Please select at least one track.* | **Next → Configure** in Step 2 without a selected track | select a track in the list |
| **Cannot merge** — *These tracks' endpoints are more than 50 m apart — they don't look like one continuous line.* | **🔗 Merge selected** with tracks that do not continue each other | select only tracks that follow each other |

**A line looks outdated.** Search results are cached for 1 hour and line geometry for 24 hours.
To get the current OpenStreetMap data sooner, close the application and delete the folder
`%TEMP%\coypu_osm_cache`.

## Terrain elevation

- **Sampling takes long.** ČÚZK DMR 5G is queried point by point (8 at a time) — on a long line
  this takes several minutes. The progress bar shows the remaining time. A larger **Sample
  interval:** in Step 8 means fewer queries.
- ***Sampled N points (M without DEM data, bridged).*** Some points got no elevation — outside
  the Czech Republic or because a request failed. With ČÚZK DMR 5G, missing points are first asked
  from OpenTopoData; whatever is still missing is bridged by a straight line between its
  neighbours. If many points are missing, check your connection and click **Sample terrain**
  again.
- **The profile is a flat line at 0 m.** No point got any elevation — neither ČÚZK nor
  OpenTopoData could be reached. Check your connection and sample again.
- ***Sampling failed: …*** — the sampling stopped with an error; the log has the details.
- ***⚠ The alignment changed after sampling — re-sample terrain for an exact profile.*** You
  edited the alignment after sampling; click **Sample terrain** again.
- **Cross-section analysis** (Step 7) shows *Error: …* in its status line when it fails.

## Editing the alignment

An edit that would leave a kink in the alignment or move it off its tangent polygon is refused,
and everything stays as it was. The log, or a dialog such as **Cannot delete PI**, **Cannot merge
PI range**, **Cannot trim**, **Cannot merge spirals** or **Cannot split here**, gives the reason.
When you drag a PI in **Edit mode** to a position where a curve no longer fits, its ring turns red
and the PI jumps back to its last valid position when you release it. See [chapter 6](06-refine-and-consolidate.md).

**Editing feels slow on a very long line.** Turn off **View ▸ Live preview while editing**; the
map is then redrawn when you finish an edit instead of continuously.

## Export

| Message | Cause | What to do |
|---|---|---|
| **No file** — *Please choose an output file first.* | no file name | click **Browse…** |
| **Invalid EPSG** — *Custom EPSG must be a number.* | **Custom EPSG:** contains something other than digits | type only the number, or clear the field to use **Preset:** |
| **No data** — *No tracks to export.* / *No alignment to preview.* | there is no alignment yet | select a candidate in Step 4 first |
| **Export failed** / **Preview failed** | an error while building or writing the file, for example an EPSG code that does not exist or a folder you cannot write to | read the first line of the message; choose another code or folder |

**COYPU draws the alignment wrongly from a WGS 84 file.** With **WGS 84 (EPSG:4326)** the
coordinates are degrees while lengths and radii stay in metres; COYPU needs both in the same unit.
Export in a projected system such as S-JTSK. See [chapter 9](09-export.md#output-coordinate-system).

**Chainages in LandXML and CSV differ slightly.** LandXML chainages are measured in the output
system, the stations CSV and the vertical profile in the working UTM system. See
[chapter 9](09-export.md#output-coordinate-system).

**The export queries the terrain and takes minutes.** No terrain was sampled in Step 8, so the
export samples it itself. Sample and confirm the profile in Step 8 instead.

## Project files

| Message | Cause | What to do |
|---|---|---|
| **Open failed** — *Not a COYPU Feeder project file.* | the file is not a `.coypuf` project | open the project file, not an exported LandXML |
| **Open failed** with another text | the file is damaged or incomplete | use a backup copy |
| **Not found** — *File no longer exists: …* | an entry of **Recent projects** points to a moved or deleted file | open the file from its new place with **File ▸ Open project…** |
| **Save failed** | the file cannot be written (read-only folder, file opened elsewhere) | save to another folder with **File ▸ Save project as…** |
| **Nothing to save** — *Load a railway first.* | an empty project | load a line first |
| log: *⚠ This project has no alignment elements to display …* | the project has no alignment model | open Step 4 — Candidates and select a level again |
| log: *⚠ This project was written by a newer build …* | the file comes from a newer version | update COYPU Feeder; saving in the older version loses the data it does not know |

## The map

- **The map background stays empty.** The tile server of the chosen basemap cannot be reached.
  Choose another basemap in **Map:**. The alignment and the tracks are drawn without a basemap,
  too.
- **CARTO Voyager / CARTO Dark Matter are greyed out.** They need a CARTO API key — see
  [chapter 10](10-projects-and-settings.md#the-carto-basemap-key).
- ***The CARTO key could not be saved securely (credential vault unavailable) — it applies to this
  session only.*** Windows Credential Manager could not be used; the key works until you close the
  application.
- **The land register overlay shows nothing.** It is drawn only when you zoom in close.

## Frequently asked questions

**Why is the cant 0 mm everywhere?**
OpenStreetMap contains no cant. The LandXML carries 0 mm placeholders; cant is designed in COYPU.

**Is the result a surveyed alignment?**
No. It is fitted to crowd-sourced OpenStreetMap data. Check it before any engineering use.

**Can I work offline?**
Partly. Opening and editing a saved project and the bundled list of Czech lines work without a
connection. Searching and loading lines, detecting stations, looking up municipalities, sampling
terrain and the map background need the internet.

**Can I open a LandXML file in COYPU Feeder?**
No. COYPU Feeder opens only its own `.coypuf` projects. Keep the project file if you want to
change the alignment later.

**Can I change the alignment after exporting?**
Yes. Go back to **5 Refine & Consolidate**, edit, and export again. Stations are snapped to the
new geometry automatically; re-sample the terrain in Step 8.

**Where are my settings and the CARTO key?**
See [Installation](01-installation.md#where-settings-and-data-are-stored) and
[chapter 10](10-projects-and-settings.md).

---

[← Previous: File formats](11-file-formats.md) · [Contents](index.md)
