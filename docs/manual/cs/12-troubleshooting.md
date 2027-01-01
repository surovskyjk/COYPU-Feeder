# 12 Řešení potíží

[← Obsah](index.md)

Většina potíží pochází z online služeb, na kterých aplikace závisí: ze serverů Overpass (data
OpenStreetMap), ze služeb terénu ČÚZK a OpenTopoData a z mapových dlaždicových serverů. Hlášení
níže jsou citována tak, jak je aplikace zobrazuje (anglicky), s českým překladem v závorce.
Zpráva se zobrazí nad mapou. Podrobnosti, například odpověď každého serveru, jsou v její nápovědě a v záznamu (**View ▸ Log**).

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
| *The requested OSM relation was not found. Please check the relation ID.* (Požadovaná relace OSM nebyla nalezena. Zkontrolujte ID relace.) | zkontrolujte číslo v poli **Or by the ID of the OSM relation** |
| *The OpenStreetMap server is busy (HTTP …). Please try again in a minute or two.* (Server OpenStreetMap je vytížený.) | počkejte a zkuste to znovu |
| *The OpenStreetMap server refused the request (HTTP …).* (Server OpenStreetMap požadavek odmítl.) | zkuste to později |
| *Could not reach the OpenStreetMap servers. Please check your internet connection.* / *Could not connect to the OpenStreetMap servers. Please check your internet connection.* (Nepodařilo se spojit se servery OpenStreetMap. Zkontrolujte připojení k internetu.) | zkontrolujte připojení |
| *The OpenStreetMap servers did not answer in time. Please try again in a minute or two.* (Servery OpenStreetMap neodpověděly včas.) | počkejte a zkuste to znovu |
| *The OpenStreetMap server sent an unreadable response. Please try again.* (Server OpenStreetMap poslal nečitelnou odpověď.) | zkuste to znovu |

Kde se hlášení zobrazují:

- **Vyhledávání v kroku 1**: *The search failed.* (Hledání selhalo.) a důvod, s tlačítkem **Try again** (Zkusit znovu).
- **Načítání trati** : *Relation … could not be loaded.* (Relaci se nepodařilo načíst.) a důvod.
- **Update list** (Czech Railways) — *Update failed: … — keeping the current snapshot (N
  lines).* (Aktualizace selhala — ponechává se dosavadní snímek.) Dosavadní seznam zůstává
  použitelný.
- **Auto-detect** (krok 6) — *The search for stations failed.* (Hledání stanic selhalo.) a důvod.
- **Municipality and population** (krok 6) — *The search for municipalities failed.* (Hledání obcí selhalo.) a důvod.

## Vyhledání a načtení trati

| Hlášení | Příčina | Co dělat |
|---|---|---|
| *View too large (… km). Zoom in to ≤ 20 km and try again.* (Výřez je příliš velký. Přibližte na ≤ 20 km a zkuste to znovu.) | hledání na kartě **In view** funguje jen pro výřez mapy nejvýše asi 20 × 20 km | přibližte mapu a znovu klikněte na hledání |
| *The ID of an OSM relation is a whole number …* (ID relace OSM je celé číslo.) | pole ID relace obsahuje něco jiného než číslice | napište jen číslo |
| *This relation holds no continuous track.* (Relace neobsahuje souvislou kolej.) | relace nemá žádné cesty, nebo její cesty nejsou propojené | zvolte jinou relaci, nebo data opravte v OpenStreetMap |
| *The tracks of this line could not be read.* (Koleje této trati se nepodařilo přečíst.) | stažená data nelze přečíst | zkuste to znovu; pokud potíž trvá, zkuste jinou relaci |
| *No track is selected.* (Není vybrána žádná kolej.) | **Use selected tracks** v kroku 2 bez vybrané koleje | vyberte kolej v seznamu |
| *These tracks cannot be joined. Their ends are more than 50 m apart …* (Tyto koleje nelze spojit. Jejich konce jsou od sebe dál než 50 m.) | **Join tracks** s kolejemi, které na sebe nenavazují | vyberte jen koleje, které na sebe navazují |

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
- ***The terrain could not be sampled.*** (Terén se nepodařilo odečíst.) Odečet skončil chybou, důvod je ve zprávě.
- ***Out of date: …*** (Neaktuální) Po odečtu jste upravili osu. Klikněte na **Sample again** (Odečíst znovu).
- **Analýza příčných řezů** (krok 7) při selhání ohlásí *The cross-sections could not be measured.* (Příčné řezy se nepodařilo změřit.) a důvod.

## Úpravy osy

Úprava, která by v ose zanechala zlom nebo ji odvedla z tečnového polygonu, je odmítnuta a vše
zůstane tak, jak bylo. Důvod uvede zpráva nad mapou. Když v režimu **Edit mode** přetáhnete vrchol do polohy, kde se oblouk už nevejde,
jeho kroužek zčervená a po uvolnění tlačítka myši se vrchol vrátí na poslední platnou polohu.
Viz [kapitola 6](06-refine-and-consolidate.md).

**Úpravy velmi dlouhé trati jsou pomalé.** Vypněte **View ▸ Live preview**; mapa se
pak překreslí až po dokončení úpravy, nikoli průběžně.

## Export

| Hlášení | Příčina | Co dělat |
|---|---|---|
| *There is no file to write to. Choose its name first.* (Není kam zapsat. Nejprve zvolte název souboru.) | chybí název souboru | klikněte na **Browse…** |
| *“…” is not an EPSG code. …* (Není kód EPSG.) | pole **Custom EPSG:** obsahuje něco jiného než číslice | napište jen číslo, nebo pole vymažte a použijte **Preset:** |
| *There is nothing to export.* / *There is no alignment to preview.* (Není co exportovat. / Není osa k náhledu.) | osa ještě neexistuje | nejprve vyberte variantu v kroku 4 |
| *The export to … failed.* / *The preview could not be made.* (Export selhal. / Náhled se nepodařilo vytvořit.) | chyba při sestavení nebo zápisu souboru, například neexistující kód EPSG nebo složka, do které nelze zapisovat | přečtěte si první řádek hlášení; zvolte jiný kód nebo jinou složku |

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
| *… could not be opened. Not a COYPU Feeder project file.* (Nelze otevřít, nejde o soubor projektu COYPU Feeder.) | soubor není projekt `.coypuf` | otevřete soubor projektu, ne exportovaný LandXML |
| *… could not be opened.* s jiným důvodem | soubor je poškozený nebo neúplný | použijte záložní kopii |
| *The project was not opened, … does not exist any more.* (Projekt nebyl otevřen, soubor už neexistuje.) | položka **Recent** odkazuje na přesunutý nebo smazaný soubor | otevřete soubor z nového umístění příkazem **Project ▸ Open…** |
| *The project was not saved to …* (Projekt nebyl uložen.) | soubor nelze zapsat (složka jen pro čtení, soubor otevřený jinde) | uložte do jiné složky příkazem **Project ▸ Save as…** |
| *There is nothing to save yet. Load a line first.* (Zatím není co uložit. Nejprve načtěte trať.) | prázdný projekt | nejprve načtěte trať |
| záznam: *This project has no alignment elements to display …* (Projekt nemá žádné prvky osy k zobrazení) | projekt nemá model osy | otevřete krok Candidates a znovu vyberte úroveň |
| záznam: *This project was written by a newer build …* (Projekt zapsalo novější sestavení) | soubor pochází z novější verze | aktualizujte COYPU Feeder; uložením ve starší verzi se ztratí data, která nezná |

## Mapa

- **Podklad mapy zůstává prázdný.** Dlaždicový server zvolené podkladové mapy není dostupný.
  Zvolte v poli **Base map** jinou podkladovou mapu. Osa a koleje se vykreslí i bez podkladové mapy.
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
Ano. Vraťte se do kroku **Edit alignment**, proveďte úpravy a exportujte znovu. Stanice se
k nové geometrii přichytí automaticky; terén v kroku 8 odečtěte znovu.

**Kde jsou moje nastavení a klíč CARTO?**
Viz [Instalace](01-installation.md#kde-se-ukládají-nastavení-a-data) a
[kapitola 10](10-projects-and-settings.md).

---

[← Předchozí: Formáty souborů](11-file-formats.md) · [Obsah](index.md)
