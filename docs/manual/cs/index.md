# COYPU Feeder — Uživatelská příručka

[Výběr jazyka](../README.md) · [English](../en/index.md)

COYPU Feeder je desktopová aplikace pro Windows, která z železniční trati zmapované
v OpenStreetMap (OSM) vytvoří geometrickou osu pro projektování železnic. Aplikace:

- vyhledá trať v OSM (podle čísla trati v jízdním řádu, názvu, ID relace, výřezu mapy nebo
  z přibaleného seznamu českých železničních tratí),
- podle koleje z OSM vytvoří směrové vedení se spojitou tečnou (C1) — přímé, přechodnice
  (klotoidy) a směrové oblouky v pořadí přímá → přechodnice → oblouk → přechodnice → přímá,
- umožňuje toto vedení interaktivně upravovat (poloměry, délky přechodnic, vrcholy tečnového
  polygonu — PI),
- sestaví seznam stanic se zastavovacími vzory COYPU (Os / Sp / Ex),
- odečte terén podél proložené osy (lidarový model ČÚZK DMR 5G nebo OpenTopoData) a vyhladí jej
  do nivelety s pevně omezeným největším sklonem,
- exportuje soubor LandXML 1.2 a CSV se stanicemi a celou práci uloží jako projekt `.coypuf`.

## Místo v řetězci COYPU

COYPU Feeder je prvním nástrojem rodiny COYPU. Připravuje vstupní data pro **COYPU**, aplikaci,
která navrhuje převýšení, průběh dovolené rychlosti a simuluje jízdu vlaku:

```
OpenStreetMap + terén ČÚZK ──► COYPU Feeder ──► LandXML 1.2 (.xml) + CSV zastávek (.csv) ──► COYPU
```

Soubor LandXML obsahuje směrové vedení, niveletu a blok převýšení s nulovými hodnotami 0 mm
(převýšení se navrhuje až v COYPU). CSV má formát seznamu zastávek COYPU, takže jej funkce COYPU
**Stops ▸ Import CSV** (Zastávky ▸ Import CSV) načte tak, jak je.

> Geometrie železnice odvozená z OpenStreetMap jsou data sbíraná dobrovolníky, nikoli zaměřená
> osa. Upozorňuje na to i sama aplikace (Help ▸ About ▸ Data & License): před jakýmkoli
> inženýrským použitím výsledek ověřte.

## Obsah

1. [Instalace](01-installation.md) — požadavky, stažení, první spuštění, nastavení, aktualizace, odinstalace
2. [Rychlý start](02-quick-start.md) — od české trati k souboru LandXML pro COYPU
3. [Hlavní okno](03-main-window.md) — boční panel, panel nástrojů, nabídky, mapa, protokol a stavový řádek
4. [Vyhledání trati a výběr kolejí](04-find-and-select.md) — kroky 1 a 2
5. [Konfigurace a varianty osy](05-configure-and-candidates.md) — kroky 3 a 4
6. [Úpravy a slučování (Refine & Consolidate)](06-refine-and-consolidate.md) — krok 5, úpravy osy
7. [Stanice a příčné řezy](07-stations-and-cross-section.md) — kroky 6 a 7
8. [Niveleta](08-vertical-profile.md) — krok 8
9. [Export](09-export.md) — krok 9, LandXML a CSV stanic
10. [Projekty a nastavení](10-projects-and-settings.md) — soubory `.coypuf`, předvolby, klíč CARTO
11. [Formáty souborů](11-file-formats.md) — všechny soubory, které aplikace čte a zapisuje
12. [Řešení potíží](12-troubleshooting.md) — chybová hlášení, problémy se sítí, časté dotazy

Uživatelské rozhraní aplikace je pouze v angličtině. Příručka uvádí každý popisek přesně tak, jak
jej aplikace zobrazuje, a při prvním výskytu k němu doplňuje český překlad v závorce. Všechny
snímky obrazovky pocházejí z verze 1.3.0 ve světlém motivu.
