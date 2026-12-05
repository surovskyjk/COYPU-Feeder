# 1 Instalace

[← Obsah](index.md)

## Systémové požadavky

- **Operační systém:** 64bitová Windows. Vydávané sestavení je balík pro Windows x64; instalace
  Pythonu není potřeba.
- **Místo na disku:** ke stažení je archiv ZIP o velikosti asi 275 MB (verze 1.3.0); po rozbalení
  je větší.
- **Připojení k internetu** pro většinu práce:

  | Služba | K čemu slouží |
  |---|---|
  | servery Overpass API (`overpass-api.de`, `lz4.overpass-api.de`, `z.overpass-api.de`, `overpass.private.coffee`, `maps.mail.ru`) | vyhledávání tratí, načtení geometrie kolejí, rozpoznání stanic, vyhledání obcí |
  | OSM API (`api.openstreetmap.org`) | záloha pro geometrii trati a pro seznam českých tratí |
  | Wikidata | počet obyvatel obcí (krok 6) |
  | ČÚZK DMR 5G (`ags.cuzk.gov.cz`) | nadmořská výška terénu (výchozí) |
  | OpenTopoData (`api.opentopodata.org`) | nadmořská výška terénu (alternativa a záloha) |
  | mapové dlaždicové servery (OpenStreetMap, OpenTopoMap, Esri, ČÚZK, OpenRailwayMap, CARTO) | podkladová mapa |

  Přibalený seznam českých železničních tratí a otevření uloženého projektu fungují i bez
  připojení k síti.

## Stažení

1. Otevřete stránku GitHub Releases projektu — v aplikaci ji otevře
   **Help ▸ Check for updates (Releases)…** (Nápověda ▸ Vyhledat aktualizace).
2. Stáhněte soubor s názvem `COYPU-Feeder-vX.Y.Z-windows-x64.zip` (například
   `COYPU-Feeder-v1.3.0-windows-x64.zip`).
3. Rozbalte ZIP do libovolné složky, například `<vaše složka s programy>`. Archiv obsahuje jednu
   složku `Coypu-Feeder` s programem `Coypu-Feeder.exe` a podsložkou `_internal` s knihovnami.
   Obě musí zůstat pohromadě.

Aplikaci bude možné instalovat a aktualizovat také z COYPU Launcheru, až bude vydán.

## První spuštění

1. Poklepejte na `Coypu-Feeder.exe` v rozbalené složce `Coypu-Feeder`.
2. Během načítání mapového jádra se zobrazí úvodní obrazovka se zprávou *Loading map engine &
   geometry libraries…* (Načítání mapového jádra a geometrických knihoven…).
3. Hlavní okno se otevře na kroku **Step 1 — Find Railway** (Krok 1 — Vyhledání trati) s prázdnou
   mapou střední Evropy.

![Hlavní okno hned po prvním spuštění, krok 1 — Find Railway; je zvolena podkladová mapa ČÚZK Ortofoto](../img/01-first-start.png)

*Hlavní okno po spuštění. Na tomto obrázku byla podkladová mapa přepnuta na **ČÚZK Ortofoto
(CZ)**; výchozí podkladovou mapou je OpenStreetMap.*

Aplikace nemá žádné parametry příkazové řádky a neotevře soubor předaný na příkazové řádce;
projekty otevírejte příkazem **File ▸ Open project…** (Soubor ▸ Otevřít projekt…).

Verzi aplikace zjistíte v **Help ▸ About COYPU Feeder…** (Nápověda ▸ O aplikaci) — karta
**About** ukazuje číslo verze (například `v1.3.0`).

## Kde se ukládají nastavení a data

| Co | Kde (Windows) |
|---|---|
| Předvolby (motiv, velikost písma, viditelnost panelů, inženýrské výchozí hodnoty, seznam posledních projektů, režim barev mapy, styl referenční linie OSM) | klíč registru `HKEY_CURRENT_USER\Software\COYPU\COYPU-Feeder` |
| Klíč k podkladové mapě CARTO (jen pokud jej zadáte) | Správce pověření systému Windows (Windows Credential Manager), položka `COYPU-Feeder` — nikdy v registru ani v souborech projektu |
| Vaše vlastní aktualizovaná kopie seznamu českých tratí (jen po **🔄 Update list**) | `%APPDATA%\COYPU Feeder\cz_railways.json` |
| Mezipaměť výsledků dotazů do OSM (vyhledávání 1 hodinu, geometrie kolejí 24 hodin) | `%TEMP%\coypu_osm_cache` |
| Projekty, soubory LandXML a CSV | tam, kam je uložíte |

## Aktualizace

Aplikace se sama neaktualizuje.

1. Zvolte **Help ▸ Check for updates (Releases)…** — ve webovém prohlížeči se otevře stránka
   Releases.
2. Pokud je k dispozici novější verze, stáhněte její ZIP.
3. Zavřete COYPU Feeder.
4. Smažte (nebo přejmenujte) starou složku `Coypu-Feeder` a na její místo rozbalte nový ZIP.

Předvolby, klíč CARTO i vaše projekty jsou uloženy mimo složku programu a zůstanou zachovány.
Projekty uložené starší verzí se v novější verzi otevřou. Projekt uložený *novější* verzí se ve
starší verzi také otevře, ale protokol upozorní, že data, která starší verze nezná, se při uložení
ztratí.

## Odinstalace

1. Pokud jste zadali klíč CARTO a chcete jej odstranit, otevřete **Settings ▸ Preferences…**
   (Nastavení ▸ Předvolby…), vymažte pole **CARTO API key** (klíč API CARTO) a klikněte na **OK**.
2. Zavřete COYPU Feeder a smažte složku `Coypu-Feeder`.
3. Případně smažte i zbytky uvedené v části
   [Kde se ukládají nastavení a data](#kde-se-ukládají-nastavení-a-data): klíč registru, složku
   `%APPDATA%\COYPU Feeder` a složku `%TEMP%\coypu_osm_cache`.

## Spuštění ze zdrojového kódu (pro vývojáře)

Soubor README v repozitáři popisuje spuštění aplikace v Pythonu:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

[← Obsah](index.md) · Další: [Rychlý start →](02-quick-start.md)
