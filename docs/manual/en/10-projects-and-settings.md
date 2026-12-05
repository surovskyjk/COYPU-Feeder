# 10 Projects and settings

[← Contents](index.md)

## Project files (`.coypuf`)

A project file stores the whole session, so you can close the application and continue later. It
is self-contained: reopening it needs no network connection, downloads nothing and does not fit
the alignment again.

### Saving

1. Choose **File ▸ Save project** (Ctrl+S), or click the save icon in the toolbar.
2. The first time, the dialog **Save COYPU Feeder project** opens. The suggested file name is the
   **Project name:** from Step 3 followed by `.coypuf`.
3. Choose a folder and click **Save**. If you type a name without the extension, `.coypuf` is
   added.

Later saves go to the same file without asking. **File ▸ Save project as…** (Ctrl+Shift+S) saves
a copy under a new name; from then on the window works with the new file.

The title bar shows the file name — *Untitled project* before the first save — followed by
*— COYPU Feeder*. An asterisk in front of the name (for example `*kolin_ledecko.coypuf`) means
there are unsaved changes. The log confirms every save with *Project saved: …*.

Before a railway has been loaded there is nothing to save; the application then says *Load a
railway first.*

### Opening

1. Choose **File ▸ Open project…** (Ctrl+O), or click the folder icon in the toolbar.
2. In the dialog **Open COYPU Feeder project** select a `.coypuf` file and click **Open**.

The application restores the tracks, the alignment, the stations and the profile, and opens the
step at which the project was saved (Step 5 if that step is not available, Step 1 if the project
has no alignment). The log summarises
what was loaded: *Project opened: … — N track(s), N elements, N PIs, N station(s).*

**File ▸ Recent projects** lists the last eight projects you opened or saved; *(none)* when the
list is empty. If a listed file has been moved or deleted, a dialog **Not found** says *File no
longer exists: …*.

### Unsaved changes

When the project has unsaved changes, **File ▸ New project**, **File ▸ Open project…** and
closing the window ask first: *This project has unsaved changes. Save before continuing?*

- **Save** saves the project (asking for a file name if it has none) and continues.
- **Discard** continues without saving.
- **Cancel** returns to the project.

> Two commands do **not** ask: opening a file from **File ▸ Recent projects**, and
> **🔄 Export Another Railway** in Step 9. Save first if you want to keep your changes.

### What a project contains

| Stored in the project | Not stored |
|---|---|
| the values of Step 3 — Configure | the element list (it is rebuilt from the PI model on opening, exactly as you left it) |
| the OSM tracks (all nodes) and which of them are selected | the undo/redo history of Step 5 |
| the editable PI model with all your edits: radii, spiral lengths, omitted PIs, merges, moved and added PIs | the results of the cross-section analysis (Step 7) |
| the stations with municipality, population, dwell time, the Os / Sp / Ex flags and manual overrides, and the Sp rule settings | the export settings of Step 9 (output system, file name) |
| the terrain samples, the smoothing settings and the direct connections of Step 8 (the design profile is recomputed on opening) | the chosen basemap and map position |
| the step you were in | |

The file format is described in [File formats](11-file-formats.md#project-file-coypuf).

### Projects from other versions

- Projects saved by an older version open in a newer one; the step numbering of older files is
  converted automatically.
- A project saved by a *newer* version still opens, but the log warns: *This project was written
  by a newer build (format …; this one writes …). It will open, but any data this version does not
  understand is lost on save.*

## Preferences

Choose **Settings ▸ Preferences…**. A dialog titled **Settings** opens. Changes take effect when
you click **OK**; **Cancel** discards them.

![Settings dialog, upper part: Appearance and Map basemap with an empty CARTO API key field](../img/10-preferences-basemap.png)

### Appearance

| Control | Default | Range | Meaning |
|---|---|---|---|
| **Theme:** | **Automatic (follow system)** | or **Dark**, **Light** | colour theme of the window; the same choice is in **Settings ▸ Theme** |
| **Font size:** | 9 pt | 8–18 pt | font size of the whole user interface |

### Map basemap

| Control | Meaning |
|---|---|
| **CARTO API key:** | your key for the **CARTO Voyager** and **CARTO Dark Matter** basemaps. The field is masked; its placeholder reads *leave empty to use OpenStreetMap*. |
| **Show key** | shows the typed key in plain text |

The note under the field says where the key in effect comes from — for example *No key set — the
CARTO basemaps stay disabled.* or *A key is saved in Windows Credential Manager.* See
[The CARTO basemap key](#the-carto-basemap-key) below.

### Behaviour

| Control | Default | Meaning |
|---|---|---|
| **Show the log panel** | on | the same as **View ▸ Show log panel** |
| **Confirm before 'Start over'** | on | stored with the other preferences; in version 1.3.0 no command uses it (**🔄 Export Another Railway** starts over without asking) |

### Engineering defaults (new projects)

![Settings dialog, lower part: Behaviour and Engineering defaults (new projects) with their default values](../img/10-preferences-defaults.png)

These values are the starting point of every new project. The first three pre-fill the fields
of Step 3 — Configure, where you can still change them for one project. The other five have no
field in Step 3; they are passed straight to the fitting of a new project.

| Control | Default | Range | Meaning |
|---|---|---|---|
| **Max deviation (PI tolerance):** | 1.00 m | 0.1–10 m | Douglas-Peucker tolerance used to extract the tangent polygon |
| **Minimum curve radius:** | 150 m | 50–10 000 m | radius floor for all circular curves |
| **Spiral length:** | 20 m | 0–200 m | length of each entry and exit transition curve (clothoid) |
| **Auto-merge tangent gate:** | 60 m | 0–500 m | straights shorter than this between two curves turning the same way are merged into one PI when a project is first fitted |
| **Min. tangent (initial fit):** | 30 m | 0–500 m | minimum straight length before two curves turning the same way merge during the initial candidate fit |
| **Min. line length:** | 10 m | 0–200 m | shortest straight (Line) kept as its own element |
| **Min. arc length:** | 10 m | 0–200 m | shortest circular curve (Arc) kept as its own element |
| **Min. spiral length:** | 10 m | 0–200 m | shortest transition curve (Spiral) kept as its own element |

> Step 3 reads these defaults when the application starts. After changing them, restart COYPU
> Feeder before you start the next project. Existing projects keep the values they were fitted
> with.

## The CARTO basemap key

The **CARTO Voyager** and **CARTO Dark Matter** basemaps need an API key. Without one they are
greyed out in **Map:** and their tooltip says *Needs a CARTO API key — add one in Settings ▸
Preferences ▸ Map basemap.* All other basemaps work without a key.

To enter a key:

1. Get a key of your own — the note in the dialog links to CARTO's registration page and to the
   author's page.
2. Choose **Settings ▸ Preferences…**.
3. Paste the key into **CARTO API key:**.
4. Click **OK**. The log says *CARTO API key saved.* and the CARTO entries in **Map:** become
   available.

To remove the key, clear the field and click **OK**.

How the key is kept:

- It is stored encrypted for your Windows account in **Windows Credential Manager** (entry
  `COYPU-Feeder`) — never in the preferences, the registry or a project file.
- It is sent only with the tiles of the CARTO basemaps, and it is masked (`key=***`) in map error
  messages.
- If COYPU Feeder has no key of its own, it uses a key saved by COYPU on the same computer. In
  that case the note reads *Using the key saved by COYPU. Enter one here to give the Feeder its
  own; clearing the field keeps COYPU's.* Saving or removing a key in COYPU Feeder never changes
  COYPU's key.
- For scripted runs the key can also come from the environment variable
  `COYPU_FEEDER_MAP_API_KEY` (or COYPU's `COYPU_MAP_API_KEY`); it is used only when neither
  application has a stored key.
- If the credential vault cannot be used, the log says *The CARTO key could not be saved securely
  (credential vault unavailable) — it applies to this session only.*

## Other remembered settings

Apart from the dialog, the application remembers the state of the **View** menu items (log panel,
deviation metrics, map legend, live preview, toolbar), the **Colour: type / Colour: deviation**
choice, the appearance of the OSM reference line (**Original…**) and the list of recent projects.
They are stored together with the preferences under the registry key
`HKEY_CURRENT_USER\Software\COYPU\COYPU-Feeder` (see [Installation](01-installation.md#where-settings-and-data-are-stored)).

---

[← Previous: Export](09-export.md) · [Contents](index.md) · [Next: File formats →](11-file-formats.md)
