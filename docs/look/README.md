# COYPU Feeder in the shared look: overview and proposals

Source: [COYPU_UI](https://github.com/surovskyjk/COYPU_UI), manual 1.0.0 (commit `287e103`). This is the plan from before the redesign. Jakub chose proposal B on 2026-12-31 and it is built (#5 to #12, #14). Section 5 is the list for the design project.

## 1. Feeder today

![Main screen, step 5](img/today-refine.png)

1440 × 900, light theme. The line in all pictures is 092, read back from the drawing in the manual, because the test machine cannot reach OpenStreetMap. Its values are therefore only approximate, but Feeder really calculated them: 81 elements, 18,183 km, largest deviation 4,32 m against a tolerance of 1,00 m. The ground of the map is empty for the same reason.

**Main window:** 5 menus, a toolbar, a sidebar with 9 steps, the map in the middle, the form of the step on the right, and below the map the element table, the station table or the vertical profile, next to the log.

**Windows:** Preferences, About (3 tabs), LandXML preview, "Which turn did you mean?", colour picker, file dialogs and messages.

**Colours, fonts and sizes written in the code**

| Where | What |
|---|---|
| `palette.py` | 40 colours: element types, 10 tracks, 3 candidates, markers, green-yellow-red scale |
| `theme_manager.py` | 39 colours: two palettes and the whole style sheet |
| `static/map.html` | 16 colours, labels 8 and 11 px |
| `icons.py`, `map_widget.py`, `theme.py` | 7 single colours |
| `element_table.py`, `steps/*.py`, `step_sidebar.py`, `log_panel.py`, `style_kit.py` | text from 9 to 15 px, set one by one |
| `branding.py`, `app.py` | 9, 11 and 26 pt, 13 px |
| `app.py`, `steps/*.py`, `scroll_row.py` | fixed widths and heights |

About 100 emoji and signs stand on buttons and in messages, most often ⚠, 📍 and 🔄. All texts are in English only, and there is no layer for translation.

**Works well and should stay:** free movement between the steps, with the reason why a step is not ready. Live preview while a vertex is dragged. Undo that names the step it takes back. The link between map, table and profile. The offline list of Czech lines. The guard that refuses an edit which would break the alignment. One place for the theme.

**Does not work well:** the toolbar is cut off at 1440 px and scrolls. The panel on the right cuts its own title and results. The buttons in the rows of the element table shrink to slivers. The sign & is lost in names ("Refine_Consolidate"). Small texts have 8 to 11 px. The log takes about a quarter of the bottom row all the time.

## 2. Proposals

All three use the same ribbon, the same parts and the same line. They differ in what is beside the map.

### A. Large map with a strip of the line below (recommended)

![A, light](img/A-light.png)

Good for the main job of Feeder, which is dragging vertices and seeing at once where the axis leaves the track: the map is the largest of the three, and the element, the warnings and the whole axis are beside it. It costs the element table, which is one click away in a drawer, and the strip is narrower than in B.

[Dark](img/A-dark.png) · [1280 × 720](img/A-1280x720.png) · [first step of a new project](img/A-start.png)

### B. Map and element table side by side

![B, light](img/B-light.png)

Good for checking element by element and for long lines, because the table is always visible and the strip has the full width. It costs a large part of the width of the map, and the panel of the element with its warnings disappears.

### C. One sheet, as in Speed

![C, light](img/C-light.png)

Good for people who go from Feeder to Speed: map, curvature, deviation and vertical alignment are rows of one sheet with one cursor. It costs height of the map, so dragging vertices in tight curves needs more zooming.

## 3. Where every command went

![All four tabs at 1280 px](img/ribbon-tabs.png)

It is the same in A, B and C. All shortcuts stay.

| Today | New place |
|---|---|
| **File:** New, Open, Recent, Save, Save as, Exit | Projekt, same names |
| Preferences, Explore COYPU, Manual, Releases, About | Projekt: Nastavení, COYPU Speed, Příručka, Nové verze, O aplikaci |
| **Theme** menu | Vzhled at the right end of the ribbon |
| **Find:** search, in the view, Czech lines | Trať, the form stays in the right panel |
| **Select:** Select all, Clear, Split, Join, Remove | Trať: Vybrat vše, Zrušit výběr, Rozdělit v mapě, Spojit koleje, Odebrat |
| Highlight, reset of colours, zoom to the line | Trať: Zvýraznit, Výchozí barvy, Celá trať |
| **Refine:** Edit mode | Osa, Režim úprav |
| Merge selection, Merge PI range, Undo merge | Osa: Sloučit oblouky (one command for both), Zrušit sloučení |
| Pick split point, Split here | Osa, Vložit vrchol |
| Trim before, Trim after | Osa: Oříznout před, Oříznout za |
| Consolidate curve runs, Batch extend spirals, Restore default | Osa: Sledy oblouků, Přechodnice, Výchozí osa |
| In the row of the table: Omit PI, Restore PI, Reset, ± Spirals, Delete, Merge spirals | panel of the element: Vynechat (Vrátit when omitted), Výchozí hodnoty, Bez přechodnic (S přechodnicemi), Smazat. Merge spirals appears there only for a short straight |
| **View:** base map, railway layer, cadastre with opacity | Zobrazení, and Podklad on the map |
| Original, colour by type or deviation, legend | Zobrazení: Původní trasa, Barvy osy, Legenda |
| Live preview, Show alignment, reset layout | Zobrazení: Živý náhled, Překreslit osu, Výchozí rozložení |
| Deviations, Log | Zobrazení: Odchylky, Záznam. The log is also a drawer under the map |
| Show toolbar | gone, the ribbon is always visible |
| Name of the step above the panel | gone, the workflow shows it |
| Steps 3, 4, 6, 7, 8 and 9: all fields and commands | right panel of their step |

## 4. New work hidden in the pictures

These things are in the manual, but Feeder cannot do them today:

- the strip with curvature and deviation along the line, with one cursor
- the list "Ke kontrole" of elements over the tolerance, from values Feeder already has
- the panel of the element with arrows to the previous and the next one
- the field for a command, a station or a kilometre (Ctrl K)
- Czech and other languages

**Two questions that change behaviour**, so nothing happens without an answer:

- Ctrl Z outside step 5 goes back one step today. The two arrows in the header look like a plain undo.
- COYPU Launcher can start Feeder, but Feeder does not open a `.coypuf` file given on the command line. That needs its own small pull request.

## 5. For the design project: what the manual does not solve

1. **No screen for Feeder.** The other apps have their own drawing.
2. **Icons.** Missing: merge, insert or split a vertex, trim, length of transition, base map, restore the default, clear colours.
3. **Scale for deviation.** Feeder uses green, yellow and red. The manual gives no scale to use instead.
4. **Many tracks at once.** Feeder tells apart 10 tracks and 3 variants. The manual has 4 series colours.
5. **Element types on the map.** No rule for straight, arc and transition.
6. **Lines and labels over an aerial photo.** No rule for a halo.
7. **Workflow.** No sign for an optional step, and nothing on 9 steps in a low window.
8. **Terrain and cross-sections** have no colours.
9. **Symbols** for deviation, its mean square and the kink at a joint.
10. **Font with fixed width** for the LandXML preview.
11. **Movable panes.** People can drag the edges today. The manual knows only fixed places.
12. **State "refused".** The manual has no state for an edit that is not possible. Feeder shows it as a warning.
13. **Old heights in an export.** The manual says an out of date result cannot be exported. Feeder exports it with a message: Jakub decided on 2027-01-01 that it only warns.
14. **Vertex, curve run, joining curves, kink, PVI, cut and fill** are not in the table of terms, in any language. The German words chosen here are in `docs/look/german-terms.md` (step 4f).
15. **Wide ribbon.** In German the ribbon is wider than 1280 px. Feeder scrolls it as Speed does, the manual gives no rule.

## 6. Where the project and the manual disagree

- Feeder follows the theme of the system by default. The manual says light is the default. A choice the user has saved stays in any case.
- `CLAUDE.md` says the theme and icon files are close copies of COYPU Speed. The conversion of Speed is in open pull requests, so Feeder takes the same files from there.
- The manual says Czech is the source text. Feeder is written in English, and the redesign asks for English and German.
- The manual leaves out the small arrows in number fields. Feeder keeps them, because people use them to step a radius.
