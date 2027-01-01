# 3 The main window

[← Contents](index.md)

![The main window: ribbon at the top, workflow on the left, map and element table side by side, strip of the line below](../img/06-refine.png)

*The step Edit alignment with line 092.*

| Area | Position | Content |
|---|---|---|
| Header and ribbon | top | the tabs **Project**, **Line**, **Alignment** and **View** with all commands, the name of the project, undo and redo, the command field |
| **Workflow** | left | the nine steps with their results |
| Map | centre | OSM tracks, candidates, the alignment, vertices (PI), stations |
| Panel of the step | right | the controls of the current step; in **Edit alignment** the element table |
| Strip | below, full width | curvature, deviation from OSM and chainage of the whole line; in **Vertical alignment** the profile |
| Status bar | bottom | saved or not, the coordinate system, the data source, the last message, how many elements are to be checked |

## Workflow

The nine steps are **Find line**, **Select section**, **Settings**, **Candidates**,
**Edit alignment**, **Stations**, **Cross-sections**, **Vertical alignment** and **Export**. Under
the name of a step stands its result, for example *125 elements, 28 to check*.

| Sign | Meaning |
|---|---|
| empty circle | not done yet |
| tick | done |
| orange triangle | done, but something is to be checked |
| round arrow, *Out of date* | the alignment has changed since this result was made |

The order is a suggestion, not a lock. You can go back to **Edit alignment** at any time, even
after the export. The later steps take the new geometry when you open them again. A step whose data
does not exist yet is grey, and its tooltip says what is missing.

## Ribbon

When the window is too narrow for a tab, the row scrolls with the arrows at its ends or with the
mouse wheel. **Appearance** at the right end holds the theme, the accent and the chart colours.

| Tab | Commands |
|---|---|
| **Project** | **New** (Ctrl+N), **Open…** (Ctrl+O), **Recent** (the last eight projects), **Save** (Ctrl+S), **Save as…** (Ctrl+Shift+S), **Preferences…**, **Manual**, **New versions**, **COYPU Speed** (opens its page in the browser), **About…**, **Exit** (Alt+F4) |
| **Line** | **Find line**, **In view**, **Czech lines**; for the tracks **Select all**, **Clear selection**, **Split on map**, **Join tracks**, **Remove**, **Highlight**, **Reset colours**, and **Whole line** |
| **Alignment** | **Edit mode**, **Merge curves**, **Undo merge**, **Insert vertex**, **Trim before**, **Trim after**, **Curve runs…**, **Transition curves…**, **Default alignment…** |
| **View** | **Base map**, **Railway layer**, **Cadastre**, **Original track**, **Alignment colours**, **Legend**, **Deviations**, **Log**, **Live preview**, **Redraw alignment**, **Default layout** |

**Live preview** (on by default) changes the map while you drag a vertex or tune a value. Turn it
off when a very long line reacts slowly.

### Undo and redo

The two arrows in the header are **Undo** (Ctrl+Z) and **Redo** (Ctrl+Y). In **Edit alignment**
they take back and repeat edits. When there is nothing left, and in every other step, they go to
the previous or the next step. The tooltip says which of the two will happen.

### Command field

Press **Ctrl+K** and type part of a command, the name of a station, or a chainage in km such as
`6.5`. Enter runs the command or moves the cursor to that place on the line.

## Map

Drag to move the map, use the mouse wheel or the buttons to zoom. The third button shows the whole
line. **Base map** in the corner of the map holds the same choice as the tab **View**.

The legend explains the lines: **Straight** black, **Circular curve** in the accent colour,
**Transition curve** grey, **OSM track** dashed, **Vertex (PI)** a diamond. **View ▸ Alignment
colours ▸ By deviation from OSM** colours the alignment from pale to dark instead, and in red where
it is at or over the limit.

| Base map | Note |
|---|---|
| **OpenStreetMap** | default |
| **CARTO Dark Matter**, **CARTO Voyager** | need your own CARTO API key, see [chapter 10](10-projects-and-settings.md#the-carto-basemap-key) |
| **OpenTopoMap** | topographic map |
| **Esri Satellite** | aerial pictures |
| **ČÚZK Ortofoto (CZ)** | Czech aerial orthophoto |
| **OpenRailwayMap (railway only)** | the railway layer alone |

**Railway layer** draws the lines of OpenRailwayMap over the base map. **Cadastre** draws the land
register map of ČÚZK. It appears only when you zoom in close, and it is for orientation only, not a
legally binding extract.

Point at an element to highlight it. After about three seconds its values appear. A click selects
the element in the table and in the strip.

## Strip of the line

The strip shows the whole line over its chainage: the curvature (curves to the right above the
axis, to the left below it), the deviation from the OSM track with the limit, and the stations. One
cursor joins the strip, the map and the table. The column on the left reads the values under it.

- Click or use the keys Left and Right to move the cursor.
- The mouse wheel zooms, dragging moves the strip, a double click shows the whole line again.

## Messages and log

A window opens only when you have to decide something. Everything else is a message above the map.

- **Orange:** something was not possible. The message leaves with the next step or edit.
- **Red:** something failed. The message stays until the same thing works or you close it, and it
  offers a way on, for example **Try again**.
- **Dashed:** a result is out of date.

**View ▸ Log** shows everything the program has done, under the map.

---

[← Previous: Quick start](02-quick-start.md) · [Contents](index.md) · [Next: Finding a line and selecting tracks →](04-find-and-select.md)
