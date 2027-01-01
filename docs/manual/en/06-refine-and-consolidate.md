# 6 Editing the alignment (step 5)

[← Contents](index.md)

In this step you check and edit the alignment. The element table stands beside the map, the strip
below shows the curvature and the deviation along the whole line.

![The step Edit alignment with a circular curve selected in the table, on the map and in the strip](../img/06-refine.png)

Every edit keeps the alignment without kinks. An edit that would break this is refused, and a
message says why. **Undo** (Ctrl+Z) takes an edit back, **Redo** (Ctrl+Y) repeats it.
**Alignment ▸ Default alignment…** takes back all edits and also clears the undo history.

## Element table

| Column | Content |
|---|---|
| **Element** | number from the start of the line and the kind: straight, left-hand or right-hand curve, transition curve |
| **From [km]** | chainage where the element starts |
| **L [m]** | length |
| **R [m]** | radius of a circular curve, can be edited |
| **Lt [m]** | length of a transition curve, can be edited |
| **α [°]** | angle the curve turns by |
| **Δ [m]** | largest distance from the OSM track |
| **State** | **To check** when the distance is over the limit from step 3 |

A click selects an element in the table, on the map and in the strip. Ctrl+click selects more. The
tooltip of a row shows the parameter A and the number of the vertex.

Above the table is a search field for km, kind or number, and three filters: **All**, **Curves**
and **To check**.

### Changing a radius or a transition length

1. Select the row of a circular curve or of a transition curve.
2. Click into the field in the column **R [m]** or **Lt [m]**, type a value or use the arrows.

The map follows at once. The value is limited to what the straights beside the curve allow.

### Commands of the selected element

Under the table stand the commands that make sense for the selected element.

| Command | For | What it does |
|---|---|---|
| **Omit** | curve | leaves the curve out; its neighbours take over the angle. The vertex moves to the end of the table, where **Restore** puts it back. |
| **Default values** | curve | puts the radius and the transition length back to the estimated values |
| **No transition curves**, **With transition curves** | curve | removes the transition curves, or adds them with the default length on both sides |
| **Delete…** | curve | removes the vertex for good after a question. Only Undo brings it back. |
| **Insert vertex** | straight longer than 15 m | inserts a vertex in the middle, for a real curve that the first fit left out |
| **Join curves** | straight shorter than 30 m between two transition curves | removes the straight by making the transition curves of both curves longer on both sides, so the curves stay symmetric |

### Commands in the ribbon

- **Merge curves** replaces several curves by one. Select the first and the last straight of the
  section, then click the command. Both straights stay, the new vertex is their intersection. Turns
  of more than 180° are possible. When the curves can be read as a turn to one side or to the other,
  the window **Which turn did you mean?** shows both with their deviation.
- **Undo merge** takes back the merge of the selected curve.
- **Insert vertex** inserts a vertex where you click on the map. It stays on for more points, press
  it again to stop.
- **Trim before** and **Trim after** leave out everything before or after the selected element,
  after a question.

## Edit mode: moving vertices on the map

![Edit mode: the tangent polygon with its vertices, locked, and the handles on the straights](../img/06-edit-mode.png)

Normally the vertices are locked, and you edit in the table. To move them by hand:

1. Click **Alignment ▸ Edit mode**. The tangent polygon appears as a thin line. Every vertex is
   locked and bounces when you point at it.
2. Click the lock of a vertex to unlock it.
3. Drag the vertex. The curves beside it are calculated while you drag.
4. Release the mouse. The whole move is one step for Undo.

- A **red** ring means that a curve would no longer fit. When you release the mouse, the vertex goes
  back to its last valid position, and a message says why.
- An **orange** ring means that a curve beside it became tight: the radius is below the smallest
  one, or there is no room for its transition curve. This is allowed.
- The small round arrow at an unlocked vertex puts it back to its fitted position. Another click on
  the lock locks it.
- To **add a vertex**, drag the small handle in the middle of a straight.
- When you leave Edit mode, all vertices are locked again.

## Curve runs

![The window Curve runs with the runs found on line 092](../img/06-curve-runs.png)

The first fit sometimes splits one real curve into several of the same direction. Most of these
runs are merged already when **Merge curve runs** is on in step 3. This window handles the rest.

1. Click **Alignment ▸ Curve runs…**.
2. Set **Longest straight between:** (30 m; curves with a longer straight between them stay as they
   are, 0 = only curves that touch) and **Largest deviation:** (2.00 m from the OSM track).
3. Click **Find runs**. The table lists the vertices, the number of curves, the radii before and
   after, and the deviation of the new curve. Runs within the limit are ticked. The others are grey
   and say why.
4. Untick the runs you want to keep.
5. Click **Merge selected**. The result is one step for Undo.

## Transition curves

![The window Transition curves](../img/06-transition-curves.png)

Makes the transition curves of the whole alignment longer, wherever the straights beside them leave
room. No transition curve gets shorter.

1. Click **Alignment ▸ Transition curves…**.
2. Set **Target transition length:** (60 m).
3. Choose **Mode:**. **Minimise deviation** also searches the radius of each curve that follows the
   OSM track best. **Keep radius** changes only the transition curves.
4. If needed, tick **Override minimum radius** and set **Minimum radius:** for the first mode.
5. Click **Extend transition curves**. The window then says how many curves were lengthened, limited
   or skipped. The whole change is one step for Undo.

## Finishing the step

Click **Accept alignment**. You can come back at any time, the later steps take the edited
alignment.

---

[← Previous: Settings and candidates](05-configure-and-candidates.md) · [Contents](index.md) · [Next: Stations and cross-sections →](07-stations-and-cross-section.md)
