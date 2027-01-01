# COYPU Feeder — User manual

[Language chooser](../README.md) · [Česky](../cs/index.md)

COYPU Feeder is a Windows desktop application that turns a railway line mapped in
OpenStreetMap (OSM) into a geometric alignment for railway design work. It:

- finds a line in OSM (by timetable number, name, relation ID, map view, or from a bundled list of
  Czech railway lines),
- fits a horizontal alignment without kinks to the OSM track — straight lines, clothoid transition curves and circular curves,
- lets you edit that alignment interactively (radii, transition lengths, vertices),
- builds a station list with COYPU's stopping patterns (Os / Sp / Ex),
- samples the terrain (ČÚZK DMR 5G lidar model, or OpenTopoData) along the fitted centreline and
  smooths it into a vertical profile with a hard maximum gradient,
- exports a LandXML 1.2 file plus a stations CSV, and saves the whole session as a `.coypuf`
  project.

## Where it sits in the COYPU chain

COYPU Feeder is the first tool of the COYPU family. It prepares the input for **COYPU**, the
application that designs cant, the permissible speed profile and runs the train simulation:

```
OpenStreetMap + ČÚZK terrain ──► COYPU Feeder ──► LandXML 1.2 (.xml) + stops CSV (.csv) ──► COYPU
```

The LandXML carries the horizontal alignment, the vertical profile and a cant block with 0 mm
placeholders (cant is designed later in COYPU). The CSV is in the format of COYPU's stop list, so
COYPU's **Stops ▸ Import CSV** reads it as it is.

> Railway geometry derived from OpenStreetMap is crowd-sourced data, not a surveyed alignment.
> The application says so itself (About, Data and licences): verify the result before any
> engineering use.

## Contents

1. [Installation](01-installation.md) — requirements, download, first start, settings, update, uninstall
2. [Quick start](02-quick-start.md) — from a Czech line to a LandXML file for COYPU
3. [The main window](03-main-window.md) — ribbon, workflow, map, strip and messages
4. [Finding a line and selecting tracks](04-find-and-select.md) — steps 1 and 2
5. [Settings and candidates](05-configure-and-candidates.md) — steps 3 and 4
6. [Editing the alignment](06-refine-and-consolidate.md) — step 5
7. [Stations and cross-sections](07-stations-and-cross-section.md) — steps 6 and 7
8. [Vertical alignment](08-vertical-profile.md) — step 8
9. [Export](09-export.md) — step 9, LandXML and stations CSV
10. [Projects and settings](10-projects-and-settings.md) — `.coypuf` files, preferences, CARTO key
11. [File formats](11-file-formats.md) — every file the application reads and writes
12. [Troubleshooting](12-troubleshooting.md) — error messages, network problems, FAQ

The interface is in English or German, see [Preferences](10-projects-and-settings.md#preferences). This manual quotes the English labels exactly as the application shows them. The pictures show the light theme.
