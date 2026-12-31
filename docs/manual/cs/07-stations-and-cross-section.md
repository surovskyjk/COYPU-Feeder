# 7 Stanice a příčné řezy (kroky 6 a 7)

[← Obsah](index.md)

## Krok 6 — Stations (Stanice)

![Krok 6 — tři automaticky rozpoznané zastávky ukázkové trati v mapě a v tabulce stanic](../img/07-stations.png)

*Krok 6 s připravenou ukázkovou tratí; tři zastávky Alfa, Beta a Gama byly dodány s ukázkou místo
živého dotazu do OpenStreetMap. Obec a počet obyvatel jsou prázdné, protože vyhledání nebylo
spuštěno.*

Staničení každé stanice se měří podél proložené osy, ve stejném staničení jako osa a její
niveleta (v souboru LandXML přesně tehdy, když se exportuje v pracovním systému UTM — viz
[kapitola 9](09-export.md#výstupní-souřadnicový-systém)). Tabulka stanic je v širokém panelu pod
mapou; panel kroku vpravo obsahuje tlačítka a pravidla zastavovacích vzorů.

### Přidání stanic

- **Auto-detect** (Automaticky rozpoznat) — vyhledá v OpenStreetMap osobní stanice, zastávky
  a místa zastavení vlaků (stop positions) do 100 m od osy. Každý název se objeví jen jednou
  (vyhrává výskyt nejblíže ose). Pokud žádný server Overpass neodpoví, aplikace použije zastávky,
  které přišly s tratí v kroku 1 (jen ty zmapované přímo na koleji), a oznámí to; pro úplný seznam
  akci později zopakujte. Tato náhradní možnost není k dispozici po opětovném otevření uloženého
  projektu.
- **Place on map** (Umístit v mapě) — zapne režim kliknutí: klikněte do mapy, v dialogu
  **New station** (Nová stanice) napište název a klikněte na **Save preferences**. Bod se přichytí k ose; kliknutí
  dál než 500 m od osy je odmítnuto (*Too far from alignment* — Příliš daleko od osy).
- **Add row** (Přidat řádek) — napište název a pak **Station chainage [km]:** (staničení stanice
  v km); zastávka se umístí na osu v tomto staničení.

Názvy stanic musí být jedinečné; duplicitní název je odmítnut hlášením *Duplicate name* (Duplicitní
název).

### Obec a počet obyvatel

**Municipality and population** (Obec a počet obyvatel) zjistí pro každou stanici obec, ve které
leží (z administrativních hranic OpenStreetMap), a její počet obyvatel (z Wikidat, nebo z tagu OSM
`population`, pokud Wikidata údaj nemají). Je to samostatné vyhledávání, takže chybějící zdroj
nikdy nezastaví rozpoznání stanic. Řádky, u nichž jste obec nebo počet obyvatel zadali sami,
zůstanou beze změny; chcete-li řádek vyhledat znovu, vymažte obě buňky.

### Tabulka stanic

| Sloupec | Obsah | Lze upravit |
|---|---|---|
| **km** | staničení v km (3 desetinná místa); úpravou se značka posune podél osy | ano |
| **Dwell [s]** (Pobyt) | doba pobytu v sekundách, výchozí 30 | ano |
| **Name** (Název) | název stanice (jedinečný) | ano |
| **Municipality** (Obec) | obec | ano |
| **Population** (Počet obyvatel) | počet obyvatel; `12 500`, `12,500` i `12.500` se čtou jako 12 500 | ano |
| **Os**, **Sp**, **Ex** | které kategorie vlaků zde zastavují (zaškrtávací políčka) | ano |
| **Source** (Zdroj) | `auto` nebo `manual` a typ v OSM (`station`, `halt`, `stop_position`) | ne |
| **×** | smaže řádek | — |

Tabulka je vždy seřazena podle staničení. Popisek nad ní uvádí počet stanic a počet zastávek
v každém vzoru.

### Zastavovací vzory (COYPU)

Sloupce **Os / Sp / Ex** se řídí stejnými pravidly jako COYPU:

- **Os** (osobní vlaky) — každá zastávka, pokud ji neodškrtnete;
- **Sp** (spěšné vlaky) — první a poslední zastávka a každá zastávka, jejíž obec má alespoň počet
  obyvatel nastavený v **Sp threshold:** (práh Sp; výchozí 2 000). Zastávka s neznámým počtem
  obyvatel podle pravidla nikdy nevyhoví;
- **Ex** (expresní vlaky) — první a poslední zastávka.

Ruční zaškrtnutí **Sp** nebo **Ex** je ruční přepis pravidla: buňka ukáže **✎** kurzívou a vaše
volba zůstane zachována i při změně prahu. **Reset overrides** (Zrušit přepisy) odstraní všechna
ruční zaškrtnutí Sp a Ex a znovu použije pravidla. Odškrtnutím **Automatic** (Automaticky)
nastavujete Sp jen ručně (práh je pak neaktivní).

### Uložení seznamu

Stanice se v kroku 9 automaticky zapíší vedle souboru LandXML. **Export CSV…** (Exportovat
CSV…) uloží seznam jako CSV zastávek COYPU kdykoli (výchozí název `stations.csv`). Formát popisuje
kapitola [Formáty souborů](11-file-formats.md).

Pokračujte kliknutím na **Confirm stations** (Další).

## Krok 7 — Cross-Section (Příčné řezy)

![Krok 7 — výsledky analýzy příčných řezů ukázkové trati](../img/07-cross-section.png)

*Krok 7 po **Run analysis** (Spustit analýzu) na připravené ukázkové trati (terén ČÚZK DMR 5G).*

Tento volitelný krok odečte terén v bodech vlevo a vpravo od osy a ukáže, kde by byly potřeba
vysoké násypy nebo hluboké zářezy. Osu ani exportovanou niveletu nemění.

| Parametr | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Offset distance:** (Vzdálenost odsazení) | 10,0 m | 1–500 m | kolmá vzdálenost levého a pravého bodu odečtu od osy |
| **Colour threshold:** (Práh barev) | 2,0 m | 0,1–100 m | výškové rozdíly pod prahem se kreslí zeleně, nad ním stále červeněji |
| **Elevation source:** (Zdroj výšek) | **ČÚZK DMR 5G (~0.2 m)** | nebo **OpenTopoData (~25–30 m)** | model terénu; body ČÚZK bez dat se doplní z OpenTopoData |

1. Nastavte parametry.
2. Klikněte na **Run analysis**. Terén se podél osy odečítá každých 5 m ve třech bodech (osa,
   vlevo, vpravo); ukazatel průběhu ukazuje *Querying elevations… n / N stations* (Dotaz na výšky…
   n / N profilů). Na dlouhé trati to trvá několik minut.
3. Přečtěte si výsledky **Results** (Výsledky): **Stations analysed:** (Analyzované profily),
   **Largest difference left:** (Největší |rozdíl| vlevo), **Largest difference right:** (Největší |rozdíl| vpravo)
   — největší výškový rozdíl mezi bočním bodem a osou — a **Stations over threshold:** (Profily nad
   prahem).
4. Prohlédněte si mapu: levá a pravá linie bodů odečtu jsou obarveny od zelené po červenou.
5. Volitelně uložte výsledky tlačítkem **Export CSV…**.
6. Klikněte na **Continue** (Pokračovat).

![Výřez mapy: levá a pravá linie bodů analýzy příčných řezů, zelené tam, kde je terén rovinatý](../img/07-cross-section-map.png)

Chcete-li krok vynechat, klikněte na **Skip** (Přeskočit) — niveleta na něm nezávisí.

---

[← Předchozí: Úpravy a slučování](06-refine-and-consolidate.md) · [Obsah](index.md) · [Další: Niveleta →](08-vertical-profile.md)
