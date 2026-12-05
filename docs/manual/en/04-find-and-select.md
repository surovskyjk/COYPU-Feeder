# 4 Finding a line and selecting tracks (steps 1 and 2)

[← Contents](index.md)

## Step 1 — Find Railway

The step panel has three tabs — **Search**, **In View** and **Czech Railways** — and, under the
**Search** tab, a field for a direct relation ID. Whichever way you choose, the line is loaded by
**Fetch selected** (or by double-clicking a result) and the application moves on to Step 2.

### Search tab

1. Under **Search by:** choose one of:
   - **Timetable line number (ref tag)** — exact match of the OSM `ref` tag, for example `210`;
   - **Name** — part of the relation name, for example `Praha`;
   - **Number in relation name** — finds lines whose name contains the number even when the `ref`
     tag is missing (*e.g. '212' → '212 – Čerčany – Světlá nad Sázavou'*).
2. Type the term into the field **Enter search term…**.
3. Click **Search**.
4. Click a result in the list.
5. Click **Fetch selected**.

**By relation ID:** if you know the numeric OSM relation ID, type it into the field
(**e.g. 3128446**) and click **Fetch**. A value that is not a number is refused with
*Please enter a numeric OSM relation ID.*

### In View tab

1. Zoom the map to the area you are interested in — at most about 20 × 20 km.
2. Click **Search Railway Lines in Current View**.
3. Click a result under **Results:**.
4. Click **Fetch selected**.

If the view is larger than 20 km in either direction the search is not sent; the tab shows
*⚠ View too large (… km). Zoom in to ≤ 20 km and try again.*

### Czech Railways tab

![Czech Railways tab: the bundled snapshot, filtered by "Kolín"](../img/04-czech-railways.png)

The tab lists all member relations of OSM relation 2332889 (*Railways in Czech Republic*). The
list ships with the application, so it appears instantly and works offline. The line under
**🔄 Update list** says which snapshot is used, for example
*Snapshot 2026-07-17 · bundled · 237 lines. Type to filter.*

1. Type into **Filter:** — the list is filtered as you type by line number, name and the
   terminal stations.
2. Click a line.
3. Click **Fetch selected** (or double-click the line).

To refresh the list from OpenStreetMap, click **🔄 Update list**. The new list is saved in your user
data folder and used from then on (the status then says `updated` instead of `bundled`). If the
update fails, the current list is kept and the status says why.

### While the line is loading

The status line names the server being asked. The public Overpass servers are often busy; the
application tries several of them, waits briefly for a rate-limited server, and for the line's
geometry falls back to the official OSM API. Results are cached on disk (searches for an hour,
line geometry for 24 hours), so fetching the same line again is quick. If everything fails, a
**Fetch error** message explains why — see [Troubleshooting](12-troubleshooting.md).

## Step 2 — Select Section

![Step 2 with the example line loaded as one track](../img/04-select-section.png)

*Step 2 with the prepared example line (one track of 139 nodes).*

The relation's ways are shown as one or more tracks, listed under **Select tracks to export:**
and drawn on the map in different colours. All tracks are selected when the step opens.

| Control | What it does |
|---|---|
| click a row | highlights that track on the map |
| Ctrl / Shift + click | selects several tracks |
| **Select all** / **Clear selection** | selects all / no tracks |
| **👁 Highlight selected** | highlights the focused track |
| **🔄 Reset colours** | returns all tracks to their default colours |
| **📍 Fit map to tracks** | zooms the map to all tracks |

> The alignment is fitted to **one** track — the first selected one. If the line consists of
> several tracks that form one route, merge them first (see below); otherwise select only the track
> you want.

### Editing tracks

Under **Edit tracks:**:

- **📍 Split at map point** — select exactly one track, click the button, then click the map. The
  track is split at the nearest node into two tracks. A point too close to the end of the track is
  refused.
- **🔗 Merge selected** — select two or more tracks and click the button. They are chained end to
  end; the closest endpoints are matched and a track is reversed when needed. Tracks whose ends are
  more than 50 m apart are refused (*Cannot merge*).
- **🗑 Remove selected** — removes the selected tracks from the list after a confirmation (the OSM
  data can be fetched again at any time).

Editing tracks invalidates an alignment already fitted from the old tracks: the log says
*Tracks changed — re-select and confirm the section before continuing*, and you go through
steps 3 and 4 again.

### Continue

1. Make sure the right track is selected.
2. Click **Next → Configure**. With no track selected you get *Please select at least one track.*

---

[← Previous: The main window](03-main-window.md) · [Contents](index.md) · [Next: Configuration and candidate alignments →](05-configure-and-candidates.md)
