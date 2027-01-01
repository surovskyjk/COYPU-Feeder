# German terms to check

COYPU Feeder speaks German since step 4f. The words follow the table in
`docs/language.md` of the COYPU UI manual, which itself says that its German
terms still need a check by someone who works with them. The terms below are
**not in that table** or were chosen between several possible ones. Please
check them with someone who designs railway alignments in German.

To change a word, change it in `src/translations/de.json`. The left side is the
English text and must stay as it is.

| English | German used | Not sure because |
| --- | --- | --- |
| vertex (PI) | Schnittpunkt (PI) | Tangentenschnittpunkt is exact but too long for the ribbon and the table |
| curve run | Bogenfolge | could also mean compound curves with different radii (Korbbogen) |
| merge curves, undo merge | Bögen zusammenfassen, Zusammenfassung aufheben | |
| join curves (longer transition curves replace the straight) | Bögen verbinden | for curves in opposite directions the result is a Wendelinie, in the same direction an Eilinie |
| omit a curve | Bogen auslassen | |
| kink | Knick | the manual has no word for a sudden change of direction |
| deviation | Abweichung | |
| largest deviation as a limit | Größte Abweichung, Grenzwert | Toleranz may be more usual |
| transition curve length, Lt | Übergangsbogenlänge, Lü | the sign differs between rule books (lU, L) |
| deflection | Richtungsänderung, in the table Winkel | |
| level 1, 2, 3 | Stufe 1, 2, 3 | |
| candidates | Varianten | |
| trim before, trim after | Davor abschneiden, Danach abschneiden | |
| vertical alignment | Gradiente | from the manual; the step also shows the terrain (Längsprofil) |
| PVI | Neigungswechsel | |
| vertical curve | Ausrundung, Länge der Ausrundung | |
| sag, crest | Wanne, Kuppe | |
| maximum gradient | Größte Neigung, Grenzwert der Neigung | |
| cut, fill | Einschnitt, Damm | |
| sample the terrain | Gelände abtasten | |
| direct connection (tunnel, bridge) | Direkte Verbindung | |
| cross-section | Querprofil | Querschnitt is also used |
| station, stop | Station, Halt | Bahnhof and Haltepunkt differ in German, the data do not separate them |
| dwell | Haltezeit | |
| Os, Sp, Ex | Os, Sp, Ex | Czech train types, explained as Nahverkehrszüge, Eilzüge, Schnellzüge |
| stopping pattern | Haltemuster | |
| basemap, cadastre | Grundkarte, Kataster | |
| track, line | Gleis, Strecke | |
| alignment | Achse | Trassierung im Grundriss is used only for the whole horizontal alignment |

Not translated on purpose: everything written into LandXML, CSV and project
files, the default project name, names of map services, and answers of the map
and terrain servers.
