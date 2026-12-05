# 3 The main window

[← Contents](index.md)

![The main window in Step 5 — sidebar on the left, map in the middle, step panel on the right, log and element table under the map](../img/03-main-window.png)

*Main window with the prepared example line in Step 5 (basemap: ČÚZK Ortofoto).*

The window has five areas:

| Area | Position | Content |
|---|---|---|
| Menu bar and toolbar | top | **File**, **View**, **Edit**, **Settings**, **Help**; the toolbar with the most used actions and the map controls |
| Step sidebar | left | the nine workflow steps |
| Map | centre | the OSM tracks, the candidate and fitted alignments, Points of Intersection (PIs), stations |
| Step panel | right | the controls of the current step |
| Bottom row | under the map | **Log** on the left; on the right the element table, the station table (Step 6) or the profile chart (Step 8) |

The status bar at the bottom shows messages and, from Step 5 on, the deviation metrics of the
current alignment: Δmean, RMSE, Δmax (deviation from the OSM track, in metres), C1 (the largest
heading mismatch at an element joint, in degrees) and the number of elements.

## The step sidebar

The nine steps are **1 Find Railway**, **2 Select Section**, **3 Configure**, **4 Candidates**,
**5 Refine & Consolidate**, **6 Stations**, **7 Cross-Section**, **8 Vertical Profile** and
**9 Export**.

- The current step is filled in blue, completed steps are green.
- The suggested next step is marked with **▸**.
- Steps whose data does not exist yet are greyed out; their tooltip says what is missing (for
  example *Select a candidate level first (step 4).*).

The order is a suggestion, not a lock: *Steps are suggestions — any unlocked step is clickable.*
You can go back to Step 5 at any time — even after exporting — and edit the alignment; the later
steps refresh themselves from the current geometry when you open them again.

## The toolbar

![The toolbar](../img/03-toolbar.png)

From left to right:

| Control | What it does |
|---|---|
| **Undo** (Ctrl+Z) | In Step 5 it undoes the last alignment edit. When there is nothing left to undo, or in any other step, it goes to the previous step. The tooltip says which of the two will happen. |
| **Redo** (Ctrl+Y) | In Step 5 it redoes an undone edit; otherwise it goes to the suggested next step. |
| step label | the name of the current step, for example **Step 5 — Refine & Consolidate** |
| New / Open / Save icons | the same as **File ▸ New project**, **Open project…**, **Save project** |
| **Show alignment** | redraws the edited alignment and the PI markers on the map |
| **Merge selection** | replaces the PIs between the selected rows of the element table with one curve (see [chapter 6](06-refine-and-consolidate.md)) |
| **Undo merge** | undoes the merge of the selected curve |
| **Restore default** | discards every edit made in Step 5 and returns to the freshly fitted alignment (asks for confirmation; it also clears the undo history) |
| **Edit mode** | lets you drag PIs on the map (see [chapter 6](06-refine-and-consolidate.md)) |
| **Original…** | a pop-up for the OSM reference line: **Show original alignment**, **Opacity:** and **Colour…** |
| **Map:** | the basemap (see below) |
| **🚂 Railway overlay** | the OpenRailwayMap railway layer over the basemap (on by default) |
| **🗺️ Land register overlay** and its slider | the ČÚZK cadastral map over the basemap and its opacity; it draws only when you zoom in close, and it is for orientation only, not a legally binding extract |
| **Colour: type** / **Colour: deviation** | colours the alignment by element type, or as a green → yellow → red heat map of the deviation against the project's tolerance |
| **Explore COYPU** | opens the COYPU repository on GitHub in your browser |

When the window is too narrow for the whole toolbar, small **‹ ›** arrows appear at its ends and
the mouse wheel scrolls it sideways. **View ▸ Show toolbar** hides or shows it.

## Menus

| Menu | Items |
|---|---|
| **File** | **New project** (Ctrl+N), **Open project…** (Ctrl+O), **Save project** (Ctrl+S), **Save project as…** (Ctrl+Shift+S), **Recent projects** (the last 8), **Exit** (Alt+F4) |
| **View** | **Show log panel**, **Show deviation metrics**, **Show map legend**, **Live preview while editing**, **Reset panel layout**, **Show toolbar** |
| **Edit** | the toolbar's alignment actions: **Show alignment**, **Merge selection**, **Undo merge**, **Restore default**, **Edit mode**, **Original…** |
| **Settings** | **Preferences…**, **Theme** ▸ **Automatic (system)** / **Dark** / **Light** |
| **Help** | **About COYPU Feeder…**, **Open README**, **Check for updates (Releases)…** |

**Live preview while editing** (on by default) redraws the map continuously while you drag a PI
or change a radius or spiral length; turn it off if editing a very long line feels slow.

## The map

The map is an interactive Leaflet map: drag to pan, use the mouse wheel or the **+ / −** buttons
to zoom. The legend in the bottom-left corner (**View ▸ Show map legend**) explains the colours:
**Line** blue, **Arc** red, **Spiral** green, **OSM reference** grey dashed. The attribution of the
current basemap is shown in the bottom-right corner.

Basemaps in **Map:**

| Basemap | Note |
|---|---|
| **OpenStreetMap** | default |
| **CARTO Dark Matter**, **CARTO Voyager** | need your own CARTO API key (see [chapter 10](10-projects-and-settings.md)); greyed out without one |
| **OpenTopoMap** | topographic map |
| **Esri Satellite** | aerial imagery |
| **ČÚZK Ortofoto (CZ)** | Czech aerial orthophoto |
| **OpenRailwayMap (railway only)** | railway layer alone |

Hovering an element of the alignment highlights it; keeping the mouse on it for about 3 seconds
shows its ID, parameters and deviation statistics. Clicking an element selects its row in the
element table.

## The log

The **Log** panel lists what the application did, with time stamps, and shows short tips each time
you enter a step. **Clear** empties it. **View ▸ Show log panel** hides or shows it.

---

[← Previous: Quick start](02-quick-start.md) · [Contents](index.md) · [Next: Finding a line and selecting tracks →](04-find-and-select.md)
