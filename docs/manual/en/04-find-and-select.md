# 4 Finding a line and selecting tracks (steps 1 and 2)

[← Contents](index.md)

## Step 1: Find line

The panel has three tabs, **Search**, **In view** and **Czech lines**. Whichever way you choose,
**Fetch selected** or a double click on a result loads the line, and the next step opens. The
button waits until a line is selected.

### Search

1. Under **Search by** choose one of:
   - **Timetable line number**: an exact match of the OSM tag `ref`, for example `210`;
   - **Name**: part of the name of the relation, for example `Praha`;
   - **Number in relation name**: finds lines whose name contains the number even when the tag
     `ref` is missing. For example `212` finds *212 – Čerčany – Světlá nad Sázavou*.
2. Type the term into the field and click **Search**.
3. Click a result, then **Fetch selected**.

If you know the number of the relation in OpenStreetMap, type it into the field under **Or by the
ID of the OSM relation** and click **Fetch**.

### In view

1. Zoom the map to the place you are interested in, at most about 20 × 20 km.
2. Click **Search lines in the view**.
3. Click a result, then **Fetch selected**.

### Czech lines

![Tab Czech lines, filtered by "Neratovice"](../img/04-czech-railways.png)

The tab lists all lines of OSM relation 2332889 (*Railways in Czech Republic*). The list comes with
the application, so it appears at once and works offline. The line under **Update list** says which
list is used, for example *Snapshot 2026-07-17 · bundled · 237 lines.*

1. Type into **Filter:**. The list is filtered by number, name and terminal stations.
2. Click a line, then **Fetch selected**.

**Update list** loads the list again from OpenStreetMap and stores it in your user data folder.
From then on the stored list is used. If the update fails, the current list stays.

### While the line is loading

The panel names the server being asked. The public Overpass servers are often busy. The
application tries several of them, waits briefly where only a few requests are allowed, and falls
back to the official OSM API for the geometry of a line. Results are kept on disk, searches for an
hour and the geometry of a line for 24 hours, so loading the same line again is quick. If
everything fails, a message above the map says why and offers **Try again**. See
[Troubleshooting](12-troubleshooting.md).

## Step 2: Select section

![The step Select section with line 092 loaded as one track](../img/04-select-section.png)

The line appears as one or more tracks, in the list and on the map in different colours. All
tracks are selected when the step opens. A click shows a track on the map, Ctrl and Shift select
more.

> The alignment is fitted to **one** track, the first selected one. If the line consists of several
> tracks that form one route, join them first. Otherwise select only the track you want.

The commands for tracks are in the ribbon, on the tab **Line**:

| Command | What it does |
|---|---|
| **Select all**, **Clear selection** | selects all tracks or none |
| **Split on map** | Select exactly one track, click the command, then click the map. The track is split at the nearest point. A point too close to the end is refused. |
| **Join tracks** | Joins two or more selected tracks end to end. The nearest ends are matched and a track is reversed when needed. Tracks whose ends are more than 50 m apart are refused. |
| **Remove** | removes the selected tracks from the list after a question; they can be fetched again |
| **Highlight**, **Reset colours** | highlights the current track, or gives all tracks their colours back |
| **Whole line** | shows the whole line on the map |

When you change the tracks, an alignment fitted to the old ones no longer applies. Confirm the
section again and go through steps 3 and 4 once more.

Click **Use selected tracks** to go on.

---

[← Previous: The main window](03-main-window.md) · [Contents](index.md) · [Next: Settings and candidates →](05-configure-and-candidates.md)
