# 10 Projects and settings

[← Contents](index.md)

## Project files (`.coypuf`)

A project file stores the whole session, so you can close the application and continue later. It
is self-contained: reopening it needs no network connection, downloads nothing and does not fit
the alignment again.

### Saving

1. Choose **Project ▸ Save** (Ctrl+S).
2. The first time, the dialog **Save COYPU Feeder project** opens. The suggested file name is the
   **Project name:** from Step 3 followed by `.coypuf`.
3. Choose a folder and click **Save**. If you type a name without the extension, `.coypuf` is
   added.

Later saves go to the same file without asking. **Project ▸ Save as…** (Ctrl+Shift+S) saves
a copy under a new name; from then on the window works with the new file.

The title bar and the header show the name of the project — *Untitled project* before the first save — followed by
*— COYPU Feeder*. An asterisk in front of the name (for example `*kolin_ledecko.coypuf`) means
there are unsaved changes. The log confirms every save with *Project saved: …*.

Before a railway has been loaded there is nothing to save; the application then says *There is nothing to save yet. Load a
line first.*

### Opening

1. Choose **Project ▸ Open…** (Ctrl+O).
2. In the dialog **Open COYPU Feeder project** select a `.coypuf` file and click **Open**.

The application restores the tracks, the alignment, the stations and the profile, and opens the
step at which the project was saved (Step 5 if that step is not available, Step 1 if the project
has no alignment). The log summarises
what was loaded: *Project opened: … — N track(s), N elements, N vertices, N station(s).*

**Project ▸ Recent** lists the last eight projects you opened or saved; *(none)* when the
list is empty. If a listed file has been moved or deleted, a message says that the project was not opened and offers **Open another…**.

### Unsaved changes

When the project has unsaved changes, **Project ▸ New**, **Project ▸ Open…** and
closing the window ask first: *This project has changes that are not saved.*

- **Save** saves the project (asking for a file name if it has none) and continues.
- **Do not save** continues without saving.
- **Cancel** returns to the project.

> Two commands do **not** ask: opening a file from **Project ▸ Recent**, and
> **Export another railway** in Step 9. Save first if you want to keep your changes.

### What a project contains

| Stored in the project | Not stored |
|---|---|
| the values of Step 3, Settings | the element list (it is rebuilt from this model on opening, exactly as you left it) |
| the OSM tracks (all nodes) and which of them are selected | the undo/redo history of Step 5 |
| the editable model of the vertices (PI) with all your edits: radii, transition lengths, omitted vertices, merges, moved and added vertices | the results of the cross-section analysis (Step 7) |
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

Choose **Project ▸ Preferences…**. The window **Preferences** opens. Changes take effect when
you click **Save preferences**; **Cancel** discards them.

![Preferences, upper part](../img/10-preferences-basemap.png)

### Appearance

| Control | Default | Range | Meaning |
|---|---|---|---|
| **Theme:** | **Automatic (system)** | or **Light**, **Paper**, **Dark**, **High contrast** | colour theme of the window; the same choice, with the accent and the chart colours, is under **Appearance** in the ribbon |
| **Language:** | **English** | or **Deutsch** | language of the interface, applies from the next start. Exported files are the same in both languages. |
| **Font size:** | 9 pt | 8–18 pt | font size of the whole user interface |

### Base map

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
| **Show the log under the map** | off | the same as **View ▸ Log** |
| **Confirm before 'Start over'** | on | stored with the other preferences; no command uses it yet (**Export another railway** starts over without asking) |

### Default values of new projects

![Preferences, lower part: Behaviour and Default values of new projects](../img/10-preferences-defaults.png)

These values are the starting point of every new project. The first three pre-fill the fields
of Step 3, Settings, where you can still change them for one project. The other five have no
field in Step 3; they are passed straight to the fitting of a new project.

| Control | Default | Range | Meaning |
|---|---|---|---|
| **Largest deviation of the vertices:** | 1.00 m | 0.1–10 m | Douglas-Peucker tolerance used to extract the tangent polygon |
| **Minimum curve radius:** | 150 m | 50–10 000 m | radius floor for all circular curves |
| **Transition length:** | 20 m | 0–200 m | length of each entry and exit transition curve (clothoid) |
| **Merge over straights up to:** | 60 m | 0–500 m | straights shorter than this between two curves turning the same way are merged into one vertex when a project is first fitted |
| **Shortest straight (first fit):** | 30 m | 0–500 m | minimum straight length before two curves turning the same way merge during the initial candidate fit |
| **Shortest straight:** | 10 m | 0–200 m | shortest straight kept as its own element |
| **Shortest circular curve:** | 10 m | 0–200 m | shortest circular curve kept as its own element |
| **Shortest transition curve:** | 10 m | 0–200 m | shortest transition curve kept as its own element |

> Step 3 reads these defaults when the application starts. After changing them, restart COYPU
> Feeder before you start the next project. Existing projects keep the values they were fitted
> with.

## The CARTO basemap key

The **CARTO Voyager** and **CARTO Dark Matter** basemaps need an API key. Without one they are
greyed out in **Base map** and their tooltip says *Needs a CARTO API key. Add one in Settings, Preferences, Base map.* All other basemaps work without a key.

To enter a key:

1. Get a key of your own — the note in the window links to CARTO's registration page and to the
   author's page.
2. Choose **Project ▸ Preferences…**.
3. Paste the key into **CARTO API key:**.
4. Click **Save preferences**. The log says *CARTO API key saved.* and the CARTO entries in **Base map** become
   available.

To remove the key, clear the field and click **Save preferences**.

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

Apart from this window, the application remembers what you switched on in the tab **View** (log, deviations, legend, live preview), the **Alignment colours**
choice, the appearance of the OSM reference line (**Original track**) and the list of recent projects.
They are stored together with the preferences under the registry key
`HKEY_CURRENT_USER\Software\COYPU\COYPU-Feeder` (see [Installation](01-installation.md#where-settings-and-data-are-stored)).

---

[← Previous: Export](09-export.md) · [Contents](index.md) · [Next: File formats →](11-file-formats.md)
