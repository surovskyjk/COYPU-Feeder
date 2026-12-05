# 5 Konfigurace a varianty osy (kroky 3 a 4)

[← Obsah](index.md)

## Krok 3 — Configure (Konfigurace)

![Krok 3 — panel Configure s výchozími hodnotami](../img/05-configure.png)

*Panel Configure (panel kroku je úzký, proto je pravý okraj polí oříznutý).*

Hodnoty v tomto kroku platí pro aktuální projekt. První tři geometrické hodnoty jsou předvyplněny
z **Settings ▸ Preferences… ▸ Engineering defaults (new projects)** (Nastavení ▸ Předvolby… ▸
Inženýrské výchozí hodnoty pro nové projekty; viz [kapitola 10](10-projects-and-settings.md)).

| Skupina | Pole | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|---|
| **Project** (Projekt) | **Project name:** (Název projektu) | `Railway Alignment` (když pole zůstane prázdné) | — | zapisuje se do prvku `<Project>` v LandXML a nabízí se jako název souboru projektu |
| **Alignment Geometry** (Geometrie osy) | **Max deviation (PI tolerance):** (Největší odchylka, tolerance PI) | 1,00 m | 0,1–10 m | tolerance Douglas-Peuckerova algoritmu, kterou se z polylinie OSM odvozuje tečnový polygon (vrcholy PI). 0,5 m se drží dat OSM (mnoho krátkých prvků), 3,0 m výrazně zobecňuje. |
| | **Minimum curve radius:** (Nejmenší poloměr oblouku) | 150 m | 50–10 000 m | dolní mez poloměru všech směrových oblouků. Kde jsou dva vrcholy PI tak blízko, že se nevejde ani tento poloměr, použije se menší — spojitost C1 má přednost. |
| | **Spiral length (Level 3):** (Délka přechodnice, úroveň 3) | 20 m | 0–200 m (0 = **Disabled** — vypnuto) | délka každé vstupní a výstupní přechodnice (klotoidy); kde jsou tečny příliš krátké, automaticky se zkrátí, a oblouk bez místa pro přechodnice se vrátí k prostému oblouku |
| | **Auto-consolidate curve runs (recommended)** (Automaticky slučovat sledy oblouků, doporučeno) | zapnuto | — | během prokládání sloučí sledy oblouků stejného směru spojené krátkými přímými do jednoho oblouku, v mezích největší odchylky |
| **Export Settings** (Nastavení exportu) | **Elevation sample interval:** (Interval odečtu výšek) | 20,00 m | 1–500 m | počáteční interval odečtu v kroku 8 |
| | **Vertical curve length:** (Délka zakružovacího oblouku) | 100,00 m | 10–2000 m | počáteční délka parabolických zakružovacích oblouků v kroku 8 |
| | **Elevation source:** (Zdroj výšek) | **ČÚZK DMR 5G (CZ, ~0.2 m accuracy)** | nebo **OpenTopoData (EU-DEM/SRTM, ~25–30 m)** | počáteční zdroj terénu v kroku 8 |

Tři hodnoty skupiny **Export Settings** jen předvyplňují niveletu; na směrové vedení nemají vliv.
Krok 8 má vlastní kopie těchto ovládacích prvků.

1. Vyplňte **Project name:**.
2. Podle potřeby upravte hodnoty (po najetí myší na pole se zobrazí vysvětlení).
3. Klikněte na **Next → Candidates** (Další → Varianty).

## Krok 4 — Candidates (Varianty)

![Krok 4 — tři varianty osy ukázkové trati; v mapě je vykreslena úroveň 3](../img/05-candidates.png)

*Krok 4 s připravenou ukázkovou tratí.*

Aplikace na pozadí vypočte tři *úrovně* osy a každou vykreslí do mapy, jakmile je hotová:

| Karta | Barva v mapě | Co to je |
|---|---|---|
| **Level 1 — OSM Polyline** (Úroveň 1 — polylinie OSM) | fialová | surová geometrie z OSM, jedna přímá na každou dvojici uzlů; přesná, ale není to návrhová osa (bez spojitosti C1) — slouží jen jako reference |
| **Level 2 — Lines + Arcs** (Úroveň 2 — přímé + oblouky) | oranžová | tečnový polygon odvozený z linie OSM se směrovým obloukem tečným k oběma tečnám v každém vrcholu PI; spojitost C1 |
| **Level 3 — Lines + Spirals + Arcs** (Úroveň 3 — přímé + přechodnice + oblouky) | tyrkysová | jako úroveň 2, navíc s přechodnicemi (klotoidami) u každého oblouku; koncový poloměr přechodnice přesně odpovídá oblouku; spojitost C1 |

Pro úrovně 2 a 3 aplikace vyzkouší tři tolerance PI (0,5×, 1× a 2,5× hodnota **Max deviation (PI
tolerance):** z kroku 3) a z každé úrovně ponechá nejlepší výsledek. Oblouky, které zjednodušení
rozdělilo na několik částí, se opět sloučí; osa začíná a končí přesně v koncových bodech koleje
z OSM.

Každá karta ukazuje:

- **Max deviation:** (Největší odchylka) — největší vzdálenost mezi osou a kolejí z OSM,
- **RMSE:** — kvadratický průměr této vzdálenosti,
- **Elements:** (Prvky) — počet prvků a počet automaticky sloučených sledů oblouků,
- **C1 mismatch:** (Nesoulad C1) — největší změna směru ve styku prvků; zeleně pod 0,1°, žlutě pod
  1°, jinak červeně.

Najetím myší na kartu zvýrazníte její linii v mapě.

1. Počkejte, až panel ukáže *3/3 algorithms succeeded. Select one to continue to Step 5.* (3/3
   algoritmů uspělo. Vyberte jeden a pokračujte krokem 5.)
2. Porovnejte karty. Pro COYPU obvykle chcete **Level 3 — Lines + Spirals + Arcs**.
3. Na zvolené kartě klikněte na **Select This** (Vybrat tuto). Otevře se krok 5.

**← Back to Configure** (Zpět na konfiguraci) vás vrátí do kroku 3, kde můžete změnit nastavení
a výpočet zopakovat.

> Vrcholy tečnového polygonu (PI) mají jen úrovně 2 a 3, proto jen ty lze v kroku 5 upravovat.

---

[← Předchozí: Vyhledání trati a výběr kolejí](04-find-and-select.md) · [Obsah](index.md) · [Další: Úpravy a slučování →](06-refine-and-consolidate.md)
