# 2 Quick start

[← Contents](index.md)

This chapter takes you through one complete session: from picking a Czech railway line to a
LandXML file and a stations CSV that COYPU Speed can read. Every step uses the default settings;
the later chapters explain each screen in detail.

You need an internet connection (OpenStreetMap data and ČÚZK terrain).

> The pictures in this manual show the real line 092 Neratovice – Kralupy nad Vltavou, loaded from
> OpenStreetMap on 31 December 2026, with terrain from ČÚZK DMR 5G. Your numbers can differ a
> little when somebody has edited the line since.

## A. Load a line

1. Start `Coypu-Feeder.exe`. The window opens on the step **Find line**.
2. In the panel on the right, click the tab **Czech lines**. The list appears at once, it comes
   with the application.
3. Type part of a line number, a name or a terminal station into **Filter:**, for example
   `Neratovice`.
4. Click the line **[092] 092 – Neratovice – Kralupy nad Vltavou**.
5. Click **Fetch selected**. The application downloads the geometry of the line and opens the step
   **Select section**.

![Tab Czech lines, filtered by "Neratovice"](../img/04-czech-railways.png)

## B. Choose the track and the settings

6. Keep exactly one track selected in the list. If the line came as several tracks that belong
   together, select them all and click **Join tracks** in the ribbon first. The alignment is fitted
   to one track.
7. Click **Use selected tracks**.
8. Type a name into **Project name:**, for example `Neratovice – Kralupy`. Leave the other values
   as they are.
9. Click **Calculate candidates**.

## C. Fit and check the alignment

10. Wait until the panel says *3 of 3 levels are ready.*
11. Under **Level 3 — With transition curves**, click **Select**.
12. The step **Edit alignment** opens with the element table beside the map. Elements that lie
    farther from the OSM track than the limit are marked **To check**. For a first run you can keep
    the alignment as it is.
13. Click **Accept alignment**.

![The three candidates of line 092](../img/05-candidates.png)

## D. Stations, terrain and export

14. In the step **Stations**, click **Auto-detect**. The stations along the line appear in the
    table under the map.
15. If you like, click **Municipality and population**. The number of inhabitants decides which
    stops the semi-fast pattern Sp serves.
16. Click **Confirm stations**.
17. In the step **Cross-sections**, click **Skip**. The analysis is optional.
18. In the step **Vertical alignment**, click **Sample terrain** and wait until the panel says
    *Sampled … points.* The profile appears under the map.
19. Check **Largest gradient:**, then click **Confirm profile**.
20. In the step **Export**, choose **S-JTSK / Krovak East North (EPSG:5514)** in **Preset:**. It is
    the Czech national coordinate system.
21. Click **Browse…**, choose a folder and a file name, for example `092.xml`, and click **Save**.
22. Click **Export**. When the panel says **Export finished.**, the folder contains `092.xml`
    (LandXML 1.2) and, because there are stations, `092.csv` (the list of stops).

![After the export: the alignment on the map and the finished step in the workflow](../img/09-export-done.png)

## E. Save your work

23. Press **Ctrl+S** (**Project ▸ Save**), choose a folder and click **Save**. The project is
    stored as a `.coypuf` file. You can open it later without a network connection and go on
    editing.

## F. Hand over to COYPU Speed

The LandXML file carries the horizontal alignment, the confirmed vertical alignment and a cant
block with 0 mm placeholders. The CSV has the format of the list of stops in COYPU Speed.

---

[← Previous: Installation](01-installation.md) · [Contents](index.md) · [Next: The main window →](03-main-window.md)
