# 1 Installation

[← Contents](index.md)

## System requirements

- **Operating system:** 64-bit Windows. The released build is a Windows x64 bundle; no Python
  installation is needed.
- **Disk space:** the download is a ZIP of about 275 MB (version 1.3.0); unpacked it is larger.
- **Internet access** for most of the work:

  | Service | Used for |
  |---|---|
  | Overpass API servers (`overpass-api.de`, `lz4.overpass-api.de`, `z.overpass-api.de`, `overpass.private.coffee`, `maps.mail.ru`) | searching lines, loading track geometry, station detection, municipality lookup |
  | OSM API (`api.openstreetmap.org`) | fallback for line geometry and the Czech line list |
  | Wikidata | population of municipalities (Step 6) |
  | ČÚZK DMR 5G (`ags.cuzk.gov.cz`) | terrain elevation (default) |
  | OpenTopoData (`api.opentopodata.org`) | terrain elevation (alternative and fallback) |
  | map tile servers (OpenStreetMap, OpenTopoMap, Esri, ČÚZK, OpenRailwayMap, CARTO) | map background |

  The bundled list of Czech railway lines and opening a saved project work without a network
  connection.

## Download

1. Open the project's GitHub Releases page — in the application this is
   **Help ▸ Check for updates (Releases)…**.
2. Download the asset named `COYPU-Feeder-vX.Y.Z-windows-x64.zip` (for example
   `COYPU-Feeder-v1.3.0-windows-x64.zip`).
3. Extract the ZIP to a folder of your choice, for example `<your programs folder>`. The archive
   contains one folder, `Coypu-Feeder`, with the program `Coypu-Feeder.exe` and a sub-folder
   `_internal` holding the libraries. Keep the two together.

The application can also be installed and updated from COYPU Launcher once that is released.

## First start

1. Double-click `Coypu-Feeder.exe` in the extracted `Coypu-Feeder` folder.
2. A splash screen with the message *Loading map engine & geometry libraries…* appears while the
   map engine loads.
3. The main window opens on **Step 1 — Find Railway** with an empty map of central Europe.

![Main window right after the first start, Step 1 — Find Railway; the ČÚZK Ortofoto basemap is selected](../img/01-first-start.png)

*The main window after start. In this picture the basemap was switched to **ČÚZK Ortofoto (CZ)**;
the default basemap is OpenStreetMap.*

The application does not take command-line options and does not open a file passed on the command
line; open projects with **File ▸ Open project…** instead.

To see which version you run, choose **Help ▸ About COYPU Feeder…** — the **About** tab shows
the version number (for example `v1.3.0`).

## Where settings and data are stored

| What | Where (Windows) |
|---|---|
| Preferences (theme, font size, panel visibility, engineering defaults, list of recent projects, map colour mode, OSM reference style) | registry key `HKEY_CURRENT_USER\Software\COYPU\COYPU-Feeder` |
| CARTO basemap key (only if you enter one) | Windows Credential Manager, entry `COYPU-Feeder` — never in the registry or in project files |
| Your own updated copy of the Czech line list (only after **🔄 Update list**) | `%APPDATA%\COYPU Feeder\cz_railways.json` |
| Cache of OSM query results (searches 1 hour, track geometry 24 hours) | `%TEMP%\coypu_osm_cache` |
| Projects, LandXML and CSV files | wherever you save them |

## Updating

The application does not update itself.

1. Choose **Help ▸ Check for updates (Releases)…** — the Releases page opens in your web browser.
2. If there is a newer version, download its ZIP.
3. Close COYPU Feeder.
4. Delete the old `Coypu-Feeder` folder (or rename it) and extract the new ZIP in its place.

Your preferences, the CARTO key and your projects are stored outside the program folder and are
kept. Projects saved by an older version open in a newer one. A project saved by a *newer* version
still opens in an older one, but the log warns that data the older version does not know is lost
when you save.

## Uninstalling

1. If you entered a CARTO key and want to remove it, open **Settings ▸ Preferences…**, clear the
   **CARTO API key** field and click **OK**.
2. Close COYPU Feeder and delete the `Coypu-Feeder` folder.
3. Optionally delete the leftovers listed in [Where settings and data are stored](#where-settings-and-data-are-stored):
   the registry key, the `%APPDATA%\COYPU Feeder` folder and the `%TEMP%\coypu_osm_cache` folder.

## Running from source (for developers)

The repository README describes running the application with Python:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

[← Contents](index.md) · Next: [Quick start →](02-quick-start.md)
