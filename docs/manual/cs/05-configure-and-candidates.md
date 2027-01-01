# 5 Hodnoty a varianty osy (kroky 3 a 4)

[← Obsah](index.md)

## Krok 3: Settings (Hodnoty)

![Krok Settings s výchozími hodnotami](../img/05-configure.png)

Hodnoty platí pro aktuální projekt. Hodnoty geometrie se předvyplní z **Project ▸ Preferences… ▸
Default values of new projects** (Projekt ▸ Předvolby ▸ Výchozí hodnoty nových projektů), viz
[kapitola 10](10-projects-and-settings.md). Po najetí myší na pole se o něm dozvíte více.

| Skupina | Pole | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|---|
| **Project** (Projekt) | **Project name:** (Název projektu) | `Railway Alignment`, když pole zůstane prázdné | – | zapisuje se do prvku `<Project>` v LandXML a nabízí se jako název souboru projektu |
| **Alignment geometry** (Geometrie osy) | **Largest deviation:** (Největší odchylka) | 1,00 m | 0,1–10 m | tolerance (Douglas-Peucker), se kterou se z koleje OSM odvozuje tečnový polygon a jeho vrcholy. 0,5 m sleduje data těsně s mnoha krátkými prvky, 3,0 m hodně zjednodušuje. Je to také mez používaná v dalších krocích. |
| | **Smallest radius:** (Nejmenší poloměr) | 150 m | 50–10 000 m | dolní mez poloměru všech kruhových oblouků. Kde jsou dva vrcholy tak blízko, že se nevejde ani tento poloměr, použije se menší, protože osa bez zlomů má přednost. |
| | **Transition length:** (Délka přechodnice) | 20 m | 0–200 m, 0 = **Disabled** (vypnuto) | délka každé přechodnice (klotoidy) v úrovni 3. Kde jsou přímé příliš krátké, zkrátí se. Oblouk bez místa pro přechodnice zůstane prostým kruhovým obloukem. |
| | **Merge curve runs** (Slučovat sledy oblouků) | zapnuto | – | sloučí oblouky stejného směru spojené krátkými přímými do jednoho, v mezích největší odchylky |
| **Export settings** (Hodnoty pro export) | **Sample interval:** (Interval odečtu) | 20,00 m | 1–500 m | počáteční interval odečtu v kroku 8 |
| | **Vertical curve length:** (Délka zakružovacího oblouku) | 100,00 m | 10–2000 m | počáteční délka zakružovacích oblouků v kroku 8 |
| | **Elevation source:** (Zdroj výšek) | **ČÚZK DMR 5G (~0.2 m)** | nebo **OpenTopoData (~25–30 m)** | počáteční zdroj terénu v kroku 8 |

Hodnoty pro export směrové vedení nemění.

Pokračujte tlačítkem **Calculate candidates** (Spočítat varianty).

## Krok 4: Candidates (Varianty)

![Tři varianty osy trati 092](../img/05-candidates.png)

Aplikace spočítá tři *úrovně* a každou vykreslí do mapy, jakmile je hotová:

| Úroveň | Co to je |
|---|---|
| **Level 1 — OSM track** (Kolej z OSM) | samotná geometrie z OSM, přímá mezi každými dvěma body. Přesná, ale není to návrhová osa, protože má zlomy. Jen pro srovnání. |
| **Level 2 — Straights and circular curves** (Přímé a kruhové oblouky) | tečnový polygon odvozený z koleje OSM s kruhovým obloukem v každém vrcholu. Bez zlomů. |
| **Level 3 — With transition curves** (S přechodnicemi) | jako úroveň 2, navíc s přechodnicemi (klotoidami) u každého oblouku. Bez zlomů a bez skoků v poloměru. |

Pro úrovně 2 a 3 aplikace vyzkouší 0,5násobek, 1násobek a 2,5násobek hodnoty **Largest deviation:**
z kroku 3 a ponechá nejlepší výsledek. Osa začíná a končí přesně v koncích koleje z OSM.

U každé úrovně je uvedeno:

- **Largest deviation:** největší vzdálenost osy od koleje z OSM, vedle ní mez, a při překročení
  varování;
- **RMS deviation:** kvadratický průměr této vzdálenosti;
- **Elements:** počet prvků a kolik sledů oblouků bylo sloučeno;
- **Largest kink:** největší změna směru ve styku prvků.

Najetím myši na úroveň zvýrazníte její čáru v mapě.

1. Počkejte, až panel ohlásí *3 of 3 levels are ready.* (Hotové jsou 3 úrovně ze 3.)
2. Porovnejte úrovně. Pro COYPU Speed obvykle chcete **Level 3 — With transition curves**.
3. Klikněte na **Select** (Vybrat). Otevře se krok **Edit alignment** (Upravit osu).

**Back** (Zpět) vás vrátí k hodnotám, například když chcete některou změnit a počítat znovu.

> Vrcholy mají jen úrovně 2 a 3, proto jen ty lze v kroku 5 upravovat.

---

[← Předchozí: Vyhledání trati a výběr kolejí](04-find-and-select.md) · [Obsah](index.md) · [Další: Úpravy osy →](06-refine-and-consolidate.md)
