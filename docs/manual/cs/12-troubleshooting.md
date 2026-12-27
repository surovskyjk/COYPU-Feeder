# 12 Řešení potíží

[← Obsah](index.md)

Většina potíží pochází z online služeb, na kterých aplikace závisí: ze serverů Overpass (data
OpenStreetMap), ze služeb terénu ČÚZK a OpenTopoData a z mapových dlaždicových serverů. Hlášení
níže jsou citována tak, jak je aplikace zobrazuje (anglicky), s českým překladem v závorce.
Podrobná hlášení (pro jednotlivé servery nebo technický výpis) se zapisují také do protokolu
**Log**.

## OpenStreetMap a servery Overpass

COYPU Feeder se postupně ptá několika veřejných serverů Overpass (`overpass-api.de` a jeho dvou
výpočetních uzlů `lz4.overpass-api.de` a `z.overpass-api.de`, `overpass.private.coffee`,
`maps.mail.ru`). Server, který odpoví, se po zbytek relace přesune na začátek seznamu. Během čekání
ukazuje stavový řádek kroku, co se děje, například:

- *Asking overpass-api.de (1/5)…* (Dotaz na overpass-api.de)
- *overpass-api.de is rate-limited — waiting N s for a free slot…* (overpass-api.de omezuje počet
  dotazů — čekání N s na volné místo)
- *overpass-api.de: no answer in time — trying the next server…* (bez odpovědi v časovém limitu —
  zkouší se další server)
- *All Overpass servers busy — retrying in 10 s…* (Všechny servery Overpass jsou vytížené — nový
  pokus za 10 s; vyhledávání a dotazy na stanice dostanou druhé kolo)
- *Asking api.openstreetmap.org directly…* (Přímý dotaz na api.openstreetmap.org; při načítání
  trati, když neodpověděl žádný server Overpass, se použije oficiální OSM API)
- *Loaded from cache.* (Načteno z mezipaměti; na stejný dotaz už nedávno přišla odpověď — viz
  [Mezipaměť OSM](11-file-formats.md#mezipaměť-osm))

Vytížené servery mohou požadavek držet ve frontě až půl minuty, než odpoví; aplikace se jednoho
dotazu vzdá asi po dvou a půl minutách.

Když selžou všechny servery, první řádek hlášení uvádí důvod a následuje jeden řádek za každý
server (například `  • overpass-api.de: overloaded (HTTP 504)`):

| Hlášení | Význam | Co dělat |
|---|---|---|
| *The Overpass servers are busy right now (rate-limited or overloaded). Please try again in a minute or two.* (Servery Overpass jsou právě vytížené. Zkuste to znovu za minutu či dvě.) | servery odmítly požadavek kvůli zatížení (HTTP 429, 502, 503, 504) | počkejte minutu či dvě a zkuste to znovu |
| *The Overpass servers did not answer in time — they are probably overloaded. Please try again in a minute or two.* (Servery Overpass neodpověděly včas — pravděpodobně jsou přetížené.) | v časovém limitu nepřišla odpověď | jako výše |
| *Could not reach any Overpass server. Please check your internet connection.* (Nepodařilo se spojit s žádným serverem Overpass. Zkontrolujte připojení k internetu.) | nepodařilo se spojit vůbec s žádným serverem | zkontrolujte připojení k internetu, proxy nebo bránu firewall |
| *Overpass rejected the query (HTTP 400) — the search text may contain characters it cannot handle.* (Overpass dotaz odmítl — hledaný text možná obsahuje znaky, které nezvládá.) | server nedokázal hledání zpracovat | změňte hledaný text |
| *The Overpass servers returned errors. Please try again later.* (Servery Overpass vrátily chyby. Zkuste to později.) | jiné chyby serveru | zkuste to později |

Hlášení z OSM API:

| Hlášení | Co dělat |
|---|---|
| *The requested OSM relation was not found. Please check the relation ID.* (Požadovaná relace OSM nebyla nalezena. Zkontrolujte ID relace.) | zkontrolujte číslo v poli **By relation ID:** |
| *The OpenStreetMap server is busy (HTTP …). Please try again in a minute or two.* (Server OpenStreetMap je vytížený.) | počkejte a zkuste to znovu |
| *The OpenStreetMap server refused the request (HTTP …).* (Server OpenStreetMap požadavek odmítl.) | zkuste to později |
| *Could not reach the OpenStreetMap servers. Please check your internet connection.* / *Could not connect to the OpenStreetMap servers. Please check your internet connection.* (Nepodařilo se spojit se servery OpenStreetMap. Zkontrolujte připojení k internetu.) | zkontrolujte připojení |
| *The OpenStreetMap servers did not answer in time. Please try again in a minute or two.* (Servery OpenStreetMap neodpověděly včas.) | počkejte a zkuste to znovu |
| *The OpenStreetMap server sent an unreadable response. Please try again.* (Server OpenStreetMap poslal nečitelnou odpověď.) | zkuste to znovu |

Kde se hlášení zobrazují:

- **Vyhledávání v kroku 1** — dialog **Search error** (Chyba hledání).
- **Načítání trati** — dialog **Fetch error** (Chyba načtení): *Could not load relation N.*
  (Relaci N se nepodařilo načíst.) a za ním důvod.
- Karta **In View** — stavový řádek pod tlačítkem: *Search failed: …* (Hledání selhalo.)
- **🔄 Update list** (Czech Railways) — *Update failed: … — keeping the current snapshot (N
  lines).* (Aktualizace selhala — ponechává se dosavadní snímek.) Dosavadní seznam zůstává
  použitelný.
- **⚡ Auto-detect** (krok 6) — *⚠ Auto-detect failed: …* (Automatické rozpoznání selhalo); po
  najetí myší na hlášení se zobrazí podrobnosti za jednotlivé servery.
- **🏛 Municipality & population** (krok 6) — *⚠ Municipality lookup failed: …* (Vyhledání obcí
  selhalo.)

## Vyhledání a načtení trati

| Hlášení | Příčina | Co dělat |
|---|---|---|
| *⚠ View too large (… km). Zoom in to ≤ 20 km and try again.* (Výřez je příliš velký. Přibližte na ≤ 20 km a zkuste to znovu.) | hledání na kartě **In View** funguje jen pro výřez mapy nejvýše asi 20 × 20 km | přibližte mapu a znovu klikněte na hledání |
| **Invalid ID** (Neplatné ID) — *Please enter a numeric OSM relation ID.* (Zadejte číselné ID relace OSM.) | pole ID relace obsahuje něco jiného než číslice | napište jen číslo |
| **No tracks found** (Nenalezeny žádné koleje) — *The relation was fetched but no continuous track could be extracted.* (Relace byla načtena, ale nepodařilo se z ní získat souvislou kolej.) | relace nemá žádné cesty, nebo její cesty nejsou propojené | zvolte jinou relaci, nebo data opravte v OpenStreetMap |
| **Parse error** (Chyba zpracování) — *Failed to parse track data: …* (Data kolejí se nepodařilo zpracovat.) | stažená data nelze přečíst | zkuste to znovu; pokud potíž trvá, zkuste jinou relaci |
| **No tracks** (Žádné koleje) — *Please select at least one track.* (Vyberte alespoň jednu kolej.) | **Next → Configure** v kroku 2 bez vybrané koleje | vyberte kolej v seznamu |
| **Cannot merge** (Nelze sloučit) — *These tracks' endpoints are more than 50 m apart — they don't look like one continuous line.* (Konce těchto kolejí jsou od sebe dál než 50 m — nevypadají jako jedna souvislá trať.) | **🔗 Merge selected** s kolejemi, které na sebe nenavazují | vyberte jen koleje, které na sebe navazují |

**Trať vypadá zastarale.** Výsledky vyhledávání se ukládají do mezipaměti na 1 hodinu a geometrie
trati na 24 hodin. Chcete-li aktuální data OpenStreetMap dříve, zavřete aplikaci a smažte složku
`%TEMP%\coypu_osm_cache`.

## Výšky terénu

- **Odečet trvá dlouho.** ČÚZK DMR 5G se dotazuje bod po bodu (8 současně) — na dlouhé trati to
  trvá několik minut. Ukazatel průběhu ukazuje zbývající čas. Větší **Sample interval:** v kroku 8
  znamená méně dotazů.
- ***Sampled N points (M without DEM data, bridged).*** (Odečteno N bodů, M bez dat DMR,
  překlenuto.) Některé body nezískaly výšku — leží mimo Českou republiku nebo selhal požadavek.
  U ČÚZK DMR 5G se chybějící body nejprve dotáží v OpenTopoData; co chybí i potom, se překlene
  přímkou mezi sousedními body. Chybí-li mnoho bodů, zkontrolujte připojení a znovu klikněte na
  **Sample terrain**.
- **Niveleta je vodorovná čára ve výšce 0 m.** Žádný bod nezískal výšku — nebylo možné spojit se
  ani s ČÚZK, ani s OpenTopoData. Zkontrolujte připojení a odečtěte terén znovu.
- ***Sampling failed: …*** (Odečet selhal) — odečet skončil chybou; podrobnosti jsou v protokolu.
- ***⚠ The alignment changed after sampling — re-sample terrain for an exact profile.*** (Osa se
  po odečtu změnila — pro přesnou niveletu odečtěte terén znovu.) Po odečtu jste upravili osu;
  klikněte znovu na **Sample terrain**.
- **Analýza příčných řezů** (krok 7) při selhání ukáže ve stavovém řádku *Error: …* (Chyba).

## Úpravy osy

Úprava, která by v ose zanechala zlom nebo ji odvedla z tečnového polygonu, je odmítnuta a vše
zůstane tak, jak bylo. Důvod uvede protokol nebo dialog, například **Cannot delete PI** (Vrchol PI
nelze smazat), **Cannot merge PI range** (Rozsah PI nelze sloučit), **Cannot trim** (Nelze
oříznout), **Cannot merge spirals** (Přechodnice nelze sloučit) nebo **Cannot split here** (Zde nelze
rozdělit). Když v režimu **Edit mode** přetáhnete vrchol PI do polohy, kde se oblouk už nevejde,
jeho kroužek zčervená a po uvolnění tlačítka myši se vrchol PI vrátí na poslední platnou polohu.
Viz [kapitola 6](06-refine-and-consolidate.md).

**Úpravy velmi dlouhé trati jsou pomalé.** Vypněte **View ▸ Live preview while editing**; mapa se
pak překreslí až po dokončení úpravy, nikoli průběžně.

## Export

| Hlášení | Příčina | Co dělat |
|---|---|---|
| **No file** (Žádný soubor) — *Please choose an output file first.* (Nejprve zvolte výstupní soubor.) | chybí název souboru | klikněte na **Browse…** |
| **Invalid EPSG** (Neplatný EPSG) — *Custom EPSG must be a number.* (Vlastní EPSG musí být číslo.) | pole **Custom EPSG:** obsahuje něco jiného než číslice | napište jen číslo, nebo pole vymažte a použijte **Preset:** |
| **No data** (Žádná data) — *No tracks to export.* / *No alignment to preview.* (Žádné koleje k exportu. / Žádná osa k náhledu.) | osa ještě neexistuje | nejprve vyberte variantu v kroku 4 |
| **Export failed** / **Preview failed** (Export / Náhled se nezdařil) | chyba při sestavení nebo zápisu souboru, například neexistující kód EPSG nebo složka, do které nelze zapisovat | přečtěte si první řádek hlášení; zvolte jiný kód nebo jinou složku |

**COYPU vykreslí osu ze souboru WGS 84 chybně.** S volbou **WGS 84 (EPSG:4326)** jsou souřadnice
ve stupních, zatímco délky a poloměry zůstávají v metrech; COYPU potřebuje obojí ve stejné
jednotce. Exportujte v projekčním systému, například S-JTSK. Viz
[kapitola 9](09-export.md#výstupní-souřadnicový-systém).

**Staničení v LandXML a v CSV se mírně liší.** Staničení v LandXML se měří ve výstupním systému,
CSV stanic a niveleta v pracovním systému UTM. Viz
[kapitola 9](09-export.md#výstupní-souřadnicový-systém).

**Export se dotazuje na terén a trvá minuty.** V kroku 8 nebyl odečten terén, proto jej export
odečítá sám. Odečtěte a potvrďte raději niveletu v kroku 8.

## Soubory projektu

| Hlášení | Příčina | Co dělat |
|---|---|---|
| **Open failed** (Otevření selhalo) — *Not a COYPU Feeder project file.* (Nejde o soubor projektu COYPU Feeder.) | soubor není projekt `.coypuf` | otevřete soubor projektu, ne exportovaný LandXML |
| **Open failed** s jiným textem | soubor je poškozený nebo neúplný | použijte záložní kopii |
| **Not found** (Nenalezeno) — *File no longer exists: …* (Soubor už neexistuje.) | položka **Recent projects** odkazuje na přesunutý nebo smazaný soubor | otevřete soubor z nového umístění příkazem **File ▸ Open project…** |
| **Save failed** (Uložení selhalo) | soubor nelze zapsat (složka jen pro čtení, soubor otevřený jinde) | uložte do jiné složky příkazem **File ▸ Save project as…** |
| **Nothing to save** (Není co uložit) — *Load a railway first.* (Nejprve načtěte trať.) | prázdný projekt | nejprve načtěte trať |
| protokol: *⚠ This project has no alignment elements to display …* (Projekt nemá žádné prvky osy k zobrazení) | projekt nemá model osy | otevřete krok 4 — Candidates a znovu vyberte úroveň |
| protokol: *⚠ This project was written by a newer build …* (Projekt zapsalo novější sestavení) | soubor pochází z novější verze | aktualizujte COYPU Feeder; uložením ve starší verzi se ztratí data, která nezná |

## Mapa

- **Podklad mapy zůstává prázdný.** Dlaždicový server zvolené podkladové mapy není dostupný.
  Zvolte v poli **Map:** jinou podkladovou mapu. Osa a koleje se vykreslí i bez podkladové mapy.
- **CARTO Voyager / CARTO Dark Matter jsou šedé.** Vyžadují klíč API CARTO — viz
  [kapitola 10](10-projects-and-settings.md#klíč-k-podkladové-mapě-carto).
- ***The CARTO key could not be saved securely (credential vault unavailable) — it applies to this
  session only.*** (Klíč CARTO nebylo možné bezpečně uložit — platí jen pro tuto relaci.) Správce
  pověření systému Windows nebylo možné použít; klíč funguje, dokud aplikaci nezavřete.
- **Vrstva katastru nic neukazuje.** Kreslí se jen při velkém přiblížení.

## Časté dotazy

**Proč je převýšení všude 0 mm?**
OpenStreetMap převýšení neobsahuje. LandXML nese zástupné hodnoty 0 mm; převýšení se navrhuje
v COYPU.

**Je výsledek zaměřenou osou?**
Ne. Je proložen daty OpenStreetMap, která sbírají dobrovolníci. Před jakýmkoli inženýrským použitím
jej ověřte.

**Mohu pracovat bez připojení?**
Částečně. Otevření a úpravy uloženého projektu a přibalený seznam českých tratí fungují bez
připojení. Vyhledání a načtení tratí, rozpoznání stanic, vyhledání obcí, odečet terénu a podkladová
mapa vyžadují internet.

**Mohu v COYPU Feeder otevřít soubor LandXML?**
Ne. COYPU Feeder otevírá jen vlastní projekty `.coypuf`. Pokud chcete osu později měnit, uchovejte
si soubor projektu.

**Mohu osu po exportu změnit?**
Ano. Vraťte se do kroku **5 Refine & Consolidate**, proveďte úpravy a exportujte znovu. Stanice se
k nové geometrii přichytí automaticky; terén v kroku 8 odečtěte znovu.

**Kde jsou moje nastavení a klíč CARTO?**
Viz [Instalace](01-installation.md#kde-se-ukládají-nastavení-a-data) a
[kapitola 10](10-projects-and-settings.md).

---

[← Předchozí: Formáty souborů](11-file-formats.md) · [Obsah](index.md)
