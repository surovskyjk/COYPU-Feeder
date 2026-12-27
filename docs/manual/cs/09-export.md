# 9 Export (krok 9)

[← Obsah](index.md)

Poslední krok zapíše výsledek: soubor **LandXML 1.2** se směrovým vedením, niveletou a blokem
převýšení a — pokud seznam stanic z kroku 6 není prázdný — vedle něj také **CSV zastávek** ve
formátu COYPU. Nic v tomto kroku osu nemění; můžete se vrátit, upravovat a exportovat znovu,
kolikrát chcete.

![Krok 9 po úspěšném exportu: výstupní souřadnicový systém S-JTSK, ukazatel průběhu na 100 % a exportovaná osa v mapě](../img/09-export-done.png)

*Krok 9 po úspěšném exportu ukázkové trati (podkladová mapa: ČÚZK Ortofoto).*

## Výstupní souřadnicový systém

Aplikace počítá celou osu v metrech v zóně UTM, kterou vybere automaticky podle polohy koleje
(*pracovní systém*). V rámečku **Output Coordinate System** (Výstupní souřadnicový systém)
zvolíte systém, ve kterém se soubor zapíše; všechny souřadnice se při zápisu transformují.

| Ovládací prvek | Výchozí hodnota | Význam |
|---|---|---|
| **Preset:** (Předvolba) | **UTM zone 33N (EPSG:32633)** | jeden ze systémů uvedených níže |
| **Custom EPSG:** (Vlastní EPSG) | prázdné | libovolný kód EPSG jako číslo (například `5514`); je-li vyplněn, má přednost před **Preset:** |
| **Force all coordinates positive** (Vynutit kladné souřadnice) | vypnuto | odstraní znaménko minus ze všech výstupních souřadnic bez změny číselné hodnoty — pro kladnou konvenci S-JTSK u EPSG:5514 |

Předvolby:

| Předvolba | EPSG |
|---|---|
| **WGS 84 (EPSG:4326)** | 4326 |
| **S-JTSK / Krovak East North (EPSG:5514)** | 5514 |
| **UTM zone 32N (EPSG:32632)** | 32632 |
| **UTM zone 33N (EPSG:32633)** | 32633 |
| **UTM zone 34N (EPSG:32634)** | 32634 |
| **ETRS89 / UTM zone 32N (EPSG:25832)** | 25832 |
| **ETRS89 / UTM zone 33N (EPSG:25833)** | 25833 |
| **Auto UTM (from track centroid)** (Automatické UTM podle těžiště koleje) | samotný pracovní systém |

Pro česká data pracuje COYPU se systémem **S-JTSK / Krovak East North (EPSG:5514)**.

> **Délky a staničení závisí na výstupním systému.** Když se soubor zapisuje v jiném projekčním
> systému, než je pracovní, měří se každá délka, poloměr i parametr přechodnice — a tedy i každé
> staničení v `<CoordGeom>` a `<Cant>` — v kartografickém zobrazení výstupního systému. Staničení
> nivelety a CSV stanic zůstává v pracovním systému. Obě se proto mírně liší a rozdíl roste s délkou
> trati. Pokud se musí shodovat přesně, exportujte s volbou **Auto UTM (from track centroid)**.
>
> **WGS 84 mění jen souřadnice.** S volbou **WGS 84 (EPSG:4326)** jsou souřadnice zeměpisná šířka
> a délka v desetinných stupních; každá délka, poloměr, parametr přechodnice i staničení zůstává
> v metrech přesně tak, jak se spočítaly v pracovním systému, a souhlasí tedy s niveletou i s CSV
> stanic. `<Units>` uvádí obojí: `linearUnit="meter"` a `latLongAngularUnit="decimal degrees"`.
>
> **Pro COYPU nepoužívejte WGS 84.** COYPU kreslí oblouky a přechodnice přímo v souřadnicích
> souboru s jeho délkami a poloměry, potřebuje proto projekční systém v metrech, například S-JTSK.

## Postup exportu

1. Zvolte výstupní systém v poli **Preset:**, nebo napište kód do pole **Custom EPSG:**.
2. Pro S-JTSK s kladnými souřadnicemi zaškrtněte **Force all coordinates positive**.
3. Klikněte na **Browse…** (Procházet). V dialogu **Save LandXML file** (Uložit soubor LandXML)
   zvolte složku a název souboru a klikněte na **Save** (Uložit). Cesta se objeví v poli vedle
   tlačítka (jeho zástupný text zní *Choose output file…* — Zvolte výstupní soubor).
4. Volitelně si soubor před zápisem prohlédněte tlačítkem **👁 Preview LandXML** (Náhled LandXML;
   viz níže).
5. Klikněte na **▶ Start Export** (Spustit export). Ukazatel průběhu a řádek pod ním ukazují fázi:
   - *Reconstructing geometry (1/1): …* (Rekonstrukce geometrie)
   - *Using confirmed vertical profile (1/1): …* (Použití potvrzené nivelety) — nebo, pokud nebyl
     v kroku 8 odečten terén, *Querying DEM elevation (1/1): …* (Dotaz na výšky z DMR) spolu
     s *Chainage: … / … m* (Staničení)
   - *Reprojecting to EPSG:…* (Transformace do EPSG:…)
   - *Building LandXML…* (Sestavení LandXML)
   - *Writing file…* (Zápis souboru)
   - *Wrote N station(s) to ….csv* (Zapsáno N stanic do ….csv; jen pokud existují stanice)
6. Počkejte na **Export complete!** (Export dokončen). Stavový řádek výsledek zopakuje s kódem EPSG
   a cestou k souboru.

Během exportu jsou tlačítka **▶ Start Export** a **← Back to Vertical Profile** neaktivní. Pokud se něco
nepovede, dialog **Export failed** (Export se nezdařil) uvede důvod (viz
[Řešení potíží](12-troubleshooting.md)).

## Co se zapíše

| Soubor | Kdy | Obsah |
|---|---|---|
| zvolený soubor LandXML (`.xml`) | vždy | směrové vedení (`<CoordGeom>`), niveleta (`<Profile>`), blok `<Cant>` a souřadnicový systém — viz [Formáty souborů](11-file-formats.md#landxml-12-xml) |
| `<stejný název>.csv` ve stejné složce | jen když seznam stanic z kroku 6 není prázdný | CSV zastávek COYPU — viz [Formáty souborů](11-file-formats.md#csv-zastávek-csv) |

Například export do `kolin_ledecko.xml` zapíše také `kolin_ledecko.csv`. Existující soubor CSV
téhož názvu se nahradí. Před zápisem CSV se staničení stanic ještě jednou promítne na exportovanou
osu.

**Niveleta.** Export zapíše niveletu z kroku 8 tak, jak je — lomy nivelety (PVI) a, jsou-li
zapnuty, parabolické zakružovací oblouky (`<ParaCurve>`). Terén se znovu nedotazuje. Jen když
v kroku 8 nebyl odečten žádný terén, odečte jej export sám: podél původní koleje z OSM (nikoli
proložené osy), s hodnotami **Elevation sample interval:**, **Vertical curve length:**
a **Elevation source:** z kroku 3 a jednodušším proložením bez omezení sklonu. Na dlouhé trati to
trvá několik minut. Odečtěte a potvrďte proto niveletu raději v kroku 8 — viz
[kapitola 8](08-vertical-profile.md).

**Převýšení.** OpenStreetMap převýšení neobsahuje, proto blok `<Cant>` nese v každém styku prvků
staničení s použitým převýšením 0 mm (rozchod 1,435 m, základna převýšení 1,500 m). Převýšení se
navrhuje až v COYPU.

**Upozornění.** Prvek `<Project>` každého souboru nese popis, že geometrie byla proložena z dat
OpenStreetMap (© přispěvatelé OpenStreetMap, ODbL) a není zaměřenou ani návrhovou osou, že hodnoty
převýšení jsou zástupné, a — pokud je v kroku 3 jako **Elevation source:** zvolen ČÚZK DMR 5G —
také uvedení zdroje ČÚZK.

## Náhled LandXML

**👁 Preview LandXML** sestaví soubor v paměti, ve zvoleném výstupním systému, a zobrazí jej v okně
jen pro čtení s titulkem **LandXML preview — EPSG:…** (Náhled LandXML). Na disk se nic nezapíše.

![Okno náhledu LandXML: popis projektu, jednotky, souřadnicový systém EPSG:5514 a první prvky Line, Spiral a Curve](../img/09-landxml-preview.png)

*Část náhledu ukázkové trati v S-JTSK (EPSG:5514), bez kladných souřadnic.*

Poznámka v horní části okna říká, zda je niveleta `<Profile>` zahrnuta. Pokud niveleta ještě
neexistuje, zní *No vertical &lt;Profile&gt; yet — confirm one in the Vertical Profile step, or it
is sampled from the DEM during the export itself.* (Zatím žádná niveleta — potvrďte ji v kroku
Vertical Profile, jinak se odečte z DMR během samotného exportu.)

## Po exportu

Po dokončení exportu se exportovaná osa znovu vykreslí v mapě obvyklými barvami prvků (viz legenda
mapy); po najetí myší na prvek se zobrazí jeho parametry. Objeví se dvě tlačítka:

| Tlačítko | Co dělá |
|---|---|
| **📍 Zoom to exported line** (Přiblížit na exportovanou osu) | přiblíží mapu na exportovanou osu |
| **🔄 Export Another Railway** (Exportovat další trať) | vymaže aktuální projekt a vrátí se na krok 1 |

> **Před novým začátkem projekt uložte.** **🔄 Export Another Railway** okamžitě vymaže koleje,
> osu, stanice i niveletu a nezeptá se, zda chcete projekt uložit. Chcete-li jej zachovat, nejprve
> jej uložte příkazem **File ▸ Save project** (Soubor ▸ Uložit projekt, Ctrl+S).

Poznámka nad tlačítky stále popisuje vrstvy jako červenou plnou a azurovou čárkovanou čáru; ve
verzi 1.3.0 však mapa používá barvy podle legendy.

**← Back to Vertical Profile** (Zpět na niveletu) se vrátí o jeden krok, na **Step 8 — Vertical Profile**.
Chcete-li upravit osu, klikněte v bočním panelu na **5 Refine & Consolidate**. Po úpravě se krok 9
při dalším otevření obnoví z nové geometrie; soubory aktualizujete opětovným exportem.

Nastavení exportu (výstupní systém, název souboru) se do souboru projektu neukládají — po
opětovném otevření projektu je zvolte znovu.

---

[← Předchozí: Niveleta](08-vertical-profile.md) · [Obsah](index.md) · [Další: Projekty a nastavení →](10-projects-and-settings.md)
