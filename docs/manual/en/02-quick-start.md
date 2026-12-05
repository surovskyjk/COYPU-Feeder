# 2 Quick start

[← Contents](index.md)

This chapter takes you through one complete session: from picking a Czech railway line to a
LandXML file and a stations CSV that COYPU can read. Every step uses the default settings; the
later chapters explain each screen in detail.

You need an internet connection (OpenStreetMap data and ČÚZK terrain).

> The screenshots in this manual show a prepared example line ("Example line Alfa – Gama", three
> stops Alfa, Beta, Gama) that was loaded into the application instead of a live OpenStreetMap
> result, because the OpenStreetMap servers were not reachable when the pictures were taken. The
> screens, buttons and results look the same for a real line.

## A. Load a line

1. Start `Coypu-Feeder.exe`. The window opens on **Step 1 — Find Railway**.
2. In the panel on the right, click the **Czech Railways** tab. The list of Czech lines appears
   at once (it ships with the application).
3. Type part of a line number, a name or a terminal station into **Filter:**, for example
   `Kolín`.
4. Click one line in the list, for example **[014] 014 – Kolín – Ledečko**.
5. Click **Fetch selected**. The application downloads the line's geometry and opens
   **Step 2 — Select Section**.

![Czech Railways tab filtered by "Kolín"](../img/04-czech-railways.png)

## B. Choose the track and the settings

6. In **Select tracks to export:** keep exactly one track selected. If the line came as several
   tracks that belong together, select them all and click **🔗 Merge selected** first — the
   alignment is fitted to one track.
7. Click **Next → Configure**.
8. In **Project name:** type a name for the alignment, for example `Kolín – Ledečko`. Leave the
   other values at their defaults.
9. Click **Next → Candidates**.

## C. Fit and check the alignment

10. Wait until the three result cards in **Candidate Alignments** are filled
    (*3/3 algorithms succeeded*).
11. On the card **Level 3 — Lines + Spirals + Arcs**, click **Select This**.
12. **Step 5 — Refine & Consolidate** opens with the element table under the map. Look at the
    deviation figures in the status bar (Δmean, RMSE, Δmax, C1) — for a first run you can keep
    the alignment as it is.
13. Click **Accept →**.

![Step 4 — the three candidate alignments of the example line](../img/05-candidates.png)

## D. Stations, terrain and export

14. In **Step 6 — Stations**, click **⚡ Auto-detect**. The stations along the line appear in the
    table under the map.
15. Optionally click **🏛 Municipality & population** to fill in municipalities and inhabitants
    (it decides which stops the semi-fast pattern Sp serves).
16. Click **Next →**.
17. In **Step 7 — Cross-Section**, click **Skip →** (the analysis is optional).
18. In **Step 8 — Vertical Profile**, click **Sample terrain** and wait until the status reads
    *Sampled … points*. The profile chart appears under the map.
19. Check **Max gradient:** in the **Profile** box, then click **Apply / Confirm Profile →**.
20. In **Step 9 — Export**, choose **Preset:** **S-JTSK / Krovak East North (EPSG:5514)** — the
    Czech national coordinate system.
21. Click **Browse…**, choose a folder and a file name (for example `kolin_ledecko.xml`) and
    click **Save**.
22. Click **▶ Start Export**. When the panel shows **Export complete!**, the folder contains
    `kolin_ledecko.xml` (LandXML 1.2) and, because there are stations, `kolin_ledecko.csv`
    (stops CSV).

![Step 9 after a successful export: the progress bar at 100 %, "Export complete!" and the exported alignment on the map](../img/09-export-done.png)

## E. Save your work

23. Press **Ctrl+S** (**File ▸ Save project**), choose a folder and click **Save**. The project is
    stored as a `.coypuf` file; you can reopen it later without a network connection and continue
    editing.

## F. Hand over to COYPU

The LandXML file carries the horizontal alignment, the confirmed vertical profile and a cant
block with 0 mm placeholders. The CSV is COYPU's stops format; the Feeder's own hint says it is
read by COYPU's **Stops ▸ Import CSV**.

---

[← Previous: Installation](01-installation.md) · [Contents](index.md) · [Next: The main window →](03-main-window.md)
