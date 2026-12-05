# 6 Refine & Consolidate (step 5)

[← Contents](index.md)

In this step you check and edit the fitted alignment. Every element is listed in the
**Alignment Elements** table under the map, the map shows the elements in colour together with the
Points of Intersection (PIs), and the step panel on the right holds the summary and two
whole-alignment tools.

![Step 5 with the arc A1 selected in the table and highlighted on the map](../img/06-refine.png)

*Step 5 with the prepared example line; the selected arc is highlighted on the map.*

All edits keep the alignment on its tangent polygon and C1-continuous (no kinks); an edit that
would break this is refused and the log says why. Every edit can be undone with **Undo**
(Ctrl+Z) and redone with **Redo** (Ctrl+Y). **Restore default** discards all edits made here.

## The step panel

The header names the chosen level, for example **Refine & Consolidate: Level 3 — Lines + Spirals
+ Arcs**. Under the short instructions is a summary box: **Elements**, **Mean deviation**,
**Max deviation**, **RMSE** and **C1 mismatch** of the current alignment. Below it are two
collapsible tools, **Consolidate curve runs** and **Batch extend spirals** (described at the end of
this chapter), and at the bottom **← Back** and **Accept →**.

## The element table

![The element table: Line, entry spiral, arc, exit spiral, with the action buttons](../img/06-element-table.png)

The header row shows **Alignment Elements** with the element count and the buttons **Show
alignment**, **⟳ Sync**, **Merge PI range → single curve**, **✂ Trim start**, **✂ Trim end** and
**Pick split point** (use the small arrows at the ends to scroll if they do not all fit).

| Column | Content |
|---|---|
| **ID** | element ID, for example `L1` (line), `S1-in` / `S1-out` (entry / exit spiral of curve 1), `A1` (arc) |
| **Type** | **Line**, **Spiral (entry)**, **Arc**, **Spiral (exit)** |
| **Station [km]** | chainage of the element start |
| **Length [m]** | element length |
| **Radius [m]** | arc radius (editable on Arc rows); the end radius on spiral rows |
| **A [m]** | clothoid parameter A of a spiral |
| **Defl [°]** | deflection angle of the curve (sign = direction of the turn) |
| **Spiral L [m]** | spiral length (editable on spiral rows) |
| **Actions** | buttons for the row (see below) |

Click a row to highlight the element on the map; click an element on the map to select its row.
Ctrl+click selects several rows or elements.

### Changing a radius or a spiral length

1. Click into the **Radius [m]** field of an Arc row, or the **Spiral L [m]** field of a spiral
   row.
2. Type a value or use the arrows / mouse wheel.

The curve is rebuilt at once and the map follows (with **View ▸ Live preview while editing** on,
continuously while you change the value). Values are limited to what the tangent geometry allows.

### Row actions

On an **Arc** row:

| Button | Effect |
|---|---|
| **Omit PI** | removes the curve; the neighbouring curves absorb its deflection. The PI stays in the table (struck through) and can be brought back with **Restore PI**. |
| **Reset** | returns radius and spiral length to the automatically estimated values |
| **🗑 Delete** | physically removes the PI after a confirmation — unlike Omit, the neighbours connect directly and it cannot be restored (except by Undo) |
| **− Spirals** / **+ Spirals** | removes the curve's transition curves (Line–Arc–Line), or adds symmetric ones of the project's spiral length |
| **Undo merge** | shown on a curve created by a merge; reverts that merge |

On a **Line** row:

| Button | Effect |
|---|---|
| **✂ Split here** | (lines longer than 15 m) inserts a new PI at the middle of the line — useful when the simplification removed a real curve |
| **Merge spirals ↔** | (straights shorter than 30 m between two transition curves) removes the straight by lengthening the adjacent spirals; the spirals on the far side of both curves are lengthened identically, so both curves stay symmetric |

### Header buttons

- **Merge PI range → single curve** (also **Merge selection** in the toolbar): select the rows of
  the first and the last tangent of a section spanning two or more curves (or Ctrl+click them on the
  map), then click the button. All PIs in between are replaced by **one** curve — Spiral–Arc–Spiral,
  or a plain Arc at Level 2. Both outer tangents are kept; the new PI is their intersection. Turns
  of more than 180° are possible. When a total turn can be read in two ways, the dialog
  **Which turn did you mean?** lists both readings with their deviation.
- **✂ Trim start** / **✂ Trim end**: discards everything before / after the selected row; the
  alignment then starts / ends at that point.
- **Pick split point**: while it is on, every click on the map inserts a PI at that point (the line
  under the point is split). Click the button again to stop.
- **Show alignment**: redraws the alignment and the PI markers (for example after the map was
  reloaded).
- **⟳ Sync**: forces a full refresh of the table, the map and the figures.

## Edit mode — dragging PIs on the map

![Edit mode: PI markers with lock badges along a curve; one PI unlocked with its restore badge](../img/06-edit-mode.png)

*Edit mode, zoomed in on a curve of the example line.*

By default the tangent polygon is locked (all table edits still work). To move PIs by hand:

1. Click **Edit mode** in the toolbar. The tangent polygon is drawn as a thin dotted line with a
   marker at every PI; every PI starts locked (🔒) and bounces when you hover it.
2. Click the lock badge of a PI to unlock it (🔓).
3. Drag the PI to its new position. The neighbouring curves are rebuilt while you drag.
4. Release the mouse. The whole drag is one undo step and the moved curve's row is selected.

- A **red** ring means the position is not allowed (a curve would no longer fit between its
  tangents); when you release, the PI jumps back to its last valid position.
- An **amber** ring means a neighbouring curve got squeezed (radius below the minimum, or no room
  for its spiral) — allowed, and noted in the log.
- The small **↺** badge of an unlocked PI returns it to its fitted position. Clicking the lock
  badge again locks it.
- To **add a PI**, drag the small hollow handle in the middle of a tangent; a new curve is fitted
  at the point where you drop it.
- Leaving and re-entering Edit mode locks all PIs again. The map never moves on its own while you
  edit.

## Consolidate curve runs

![The Consolidate curve runs and Batch extend spirals tools](../img/06-consolidate-batch.png)

Fitting sometimes splits one physical curve into several curves turning the same way. Runs joined
by short straights are already merged during fitting when **Auto-consolidate curve runs** is on
(Step 3); this tool handles the wider cases.

1. Click **Consolidate curve runs** to expand the section.
2. Set the **Rules**: **Max intermediate straight:** (default 30 m; curves separated by a longer
   straight are left alone, 0 = only curves that touch) and **Max deviation from OSM:** (default
   2.00 m; a merged curve farther from the OSM track is rejected).
3. Click **🔍 Scan**. The table lists every run found: **PIs**, **Curves**,
   **R before → after [m]**, **Max dev [m]** and **Status**. Runs within the tolerance are ticked;
   rejected runs are greyed out and show the reason. Selecting a row highlights the run on the map.
4. Untick the runs you want to keep as they are.
5. Click **✅ Apply selected**. The result is one undo step.

Scan and Apply run in the background with a progress bar and an estimate of the remaining time.

## Batch extend spirals

Lengthens the transition curves of every eligible curve towards a target length where the
adjoining straights and curves leave room; a spiral already at or above the target is never
shortened.

1. Click **Batch extend spirals** to expand the section.
2. Set **Target spiral length:** (default 60 m).
3. Choose **Mode:** — **Minimize deviation** (also re-fits each curve's radius at the new spiral
   length to follow the OSM track as closely as possible) or **Keep radius** (changes only the
   spiral length).
4. Optionally tick **Override minimum radius** and set **Minimum radius:** (default 150 m) — a floor
   for the re-fitted radius in **Minimize deviation** mode.
5. Click **▶ Extend spirals**. When it finishes, the panel reports how many curves were lengthened,
   limited by the geometry, or skipped. The whole batch is one undo step.

## Finishing the step

Click **Accept →** when the geometry is final. You can come back to this step at any time; the
later steps refresh themselves from the edited alignment.

---

[← Previous: Configuration and candidate alignments](05-configure-and-candidates.md) · [Contents](index.md) · [Next: Stations and cross-section analysis →](07-stations-and-cross-section.md)
