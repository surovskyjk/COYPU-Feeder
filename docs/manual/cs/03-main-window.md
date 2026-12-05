# 3 Hlavní okno

[← Obsah](index.md)

![Hlavní okno v kroku 5 — vlevo boční panel kroků, uprostřed mapa, vpravo panel kroku, pod mapou protokol a tabulka prvků](../img/03-main-window.png)

*Hlavní okno s připravenou ukázkovou tratí v kroku 5 (podkladová mapa: ČÚZK Ortofoto).*

Okno má pět oblastí:

| Oblast | Umístění | Obsah |
|---|---|---|
| Řádek nabídek a panel nástrojů | nahoře | **File**, **View**, **Edit**, **Settings**, **Help** (Soubor, Zobrazit, Úpravy, Nastavení, Nápověda); panel nástrojů s nejpoužívanějšími akcemi a ovládáním mapy |
| Boční panel kroků | vlevo | devět kroků pracovního postupu |
| Mapa | uprostřed | koleje z OSM, varianty a proložená osa, vrcholy tečnového polygonu (PI), stanice |
| Panel kroku | vpravo | ovládací prvky aktuálního kroku |
| Spodní řada | pod mapou | vlevo **Log** (protokol); vpravo tabulka prvků, tabulka stanic (krok 6) nebo graf podélného profilu (krok 8) |

Stavový řádek dole zobrazuje zprávy a od kroku 5 také ukazatele odchylek aktuální osy: Δmean,
RMSE, Δmax (odchylka od koleje z OSM v metrech), C1 (největší rozdíl směrů ve styku prvků ve
stupních) a počet prvků.

## Boční panel kroků

Devět kroků: **1 Find Railway** (Vyhledání trati), **2 Select Section** (Výběr úseku),
**3 Configure** (Konfigurace), **4 Candidates** (Varianty), **5 Refine & Consolidate** (Úpravy
a slučování), **6 Stations** (Stanice), **7 Cross-Section** (Příčné řezy), **8 Vertical Profile**
(Niveleta) a **9 Export**.

- Aktuální krok je vyplněn modře, dokončené kroky jsou zelené.
- Doporučený další krok je označen **▸**.
- Kroky, pro které ještě neexistují data, jsou šedé; jejich bublinová nápověda říká, co chybí
  (například *Select a candidate level first (step 4).* — Nejprve vyberte úroveň varianty
  (krok 4).).

Pořadí je doporučení, ne zámek: *Steps are suggestions — any unlocked step is clickable.* (Kroky
jsou doporučení — na každý odemčený krok lze kliknout.) Do kroku 5 se můžete kdykoli vrátit — i po
exportu — a osu upravit; následující kroky se při dalším otevření samy obnoví z aktuální
geometrie.

## Panel nástrojů

![Panel nástrojů](../img/03-toolbar.png)

Zleva doprava:

| Ovládací prvek | Co dělá |
|---|---|
| **Undo** (Zpět, Ctrl+Z) | V kroku 5 vrátí poslední úpravu osy. Když už není co vracet, nebo v jakémkoli jiném kroku, přejde na předchozí krok. Bublinová nápověda říká, co z toho nastane. |
| **Redo** (Znovu, Ctrl+Y) | V kroku 5 znovu provede vrácenou úpravu; jinak přejde na doporučený další krok. |
| název kroku | název aktuálního kroku, například **Step 5 — Refine & Consolidate** |
| ikony Nový / Otevřít / Uložit | totéž jako **File ▸ New project**, **Open project…**, **Save project** (Nový projekt, Otevřít projekt…, Uložit projekt) |
| **Show alignment** (Zobrazit osu) | znovu vykreslí upravenou osu a značky PI v mapě |
| **Merge selection** (Sloučit výběr) | nahradí vrcholy PI mezi vybranými řádky tabulky prvků jedním obloukem (viz [kapitola 6](06-refine-and-consolidate.md)) |
| **Undo merge** (Zrušit sloučení) | zruší sloučení vybraného oblouku |
| **Restore default** (Obnovit výchozí) | zahodí všechny úpravy z kroku 5 a vrátí se k čerstvě proložené ose (vyžádá si potvrzení; smaže také historii vracení) |
| **Edit mode** (Režim úprav) | umožní tažení vrcholů PI v mapě (viz [kapitola 6](06-refine-and-consolidate.md)) |
| **Original…** (Původní…) | rozbalovací panel pro referenční linii z OSM: **Show original alignment** (Zobrazit původní osu), **Opacity:** (Krytí) a **Colour…** (Barva…) |
| **Map:** (Mapa) | podkladová mapa (viz níže) |
| **🚂 Railway overlay** (Železniční vrstva) | železniční vrstva OpenRailwayMap nad podkladovou mapou (ve výchozím stavu zapnutá) |
| **🗺️ Land register overlay** (Vrstva katastru) a její posuvník | katastrální mapa ČÚZK nad podkladovou mapou a její krytí; kreslí se jen při velkém přiblížení a slouží pouze k orientaci, není právně závazným výpisem |
| **Colour: type** / **Colour: deviation** (Barva: typ / Barva: odchylka) | obarví osu podle typu prvku, nebo jako tepelnou mapu zelená → žlutá → červená podle odchylky vůči toleranci projektu |
| **Explore COYPU** (Prozkoumat COYPU) | otevře v prohlížeči repozitář COYPU na GitHubu |

Když je okno na celý panel nástrojů příliš úzké, objeví se na jeho koncích malé šipky **‹ ›**
a panel lze posouvat do stran kolečkem myši. **View ▸ Show toolbar** (Zobrazit ▸ Zobrazit panel
nástrojů) jej skryje nebo zobrazí.

## Nabídky

| Nabídka | Položky |
|---|---|
| **File** (Soubor) | **New project** (Nový projekt, Ctrl+N), **Open project…** (Otevřít projekt…, Ctrl+O), **Save project** (Uložit projekt, Ctrl+S), **Save project as…** (Uložit projekt jako…, Ctrl+Shift+S), **Recent projects** (Poslední projekty, posledních 8), **Exit** (Konec, Alt+F4) |
| **View** (Zobrazit) | **Show log panel** (Zobrazit protokol), **Show deviation metrics** (Zobrazit ukazatele odchylek), **Show map legend** (Zobrazit legendu mapy), **Live preview while editing** (Živý náhled při úpravách), **Reset panel layout** (Obnovit rozložení panelů), **Show toolbar** (Zobrazit panel nástrojů) |
| **Edit** (Úpravy) | akce panelu nástrojů pro úpravy osy: **Show alignment**, **Merge selection**, **Undo merge**, **Restore default**, **Edit mode**, **Original…** |
| **Settings** (Nastavení) | **Preferences…** (Předvolby…), **Theme** (Motiv) ▸ **Automatic (system)** / **Dark** / **Light** (Automaticky (podle systému) / Tmavý / Světlý) |
| **Help** (Nápověda) | **About COYPU Feeder…** (O aplikaci COYPU Feeder…), **Open README** (Otevřít README), **Check for updates (Releases)…** (Vyhledat aktualizace) |

**Live preview while editing** (ve výchozím stavu zapnuto) překresluje mapu průběžně, zatímco
táhnete vrchol PI nebo měníte poloměr či délku přechodnice; pokud jsou úpravy velmi dlouhé trati
pomalé, vypněte jej.

## Mapa

Mapa je interaktivní mapa Leaflet: tažením ji posunete, kolečkem myši nebo tlačítky **+ / −**
měníte přiblížení. Legenda v levém dolním rohu (**View ▸ Show map legend**) vysvětluje barvy:
**Line** (přímá) modře, **Arc** (oblouk) červeně, **Spiral** (přechodnice) zeleně, **OSM
reference** (referenční linie OSM) šedě čárkovaně. Údaj o autorských právech aktuální podkladové
mapy je v pravém dolním rohu.

Podkladové mapy v poli **Map:**

| Podkladová mapa | Poznámka |
|---|---|
| **OpenStreetMap** | výchozí |
| **CARTO Dark Matter**, **CARTO Voyager** | vyžadují vlastní klíč API CARTO (viz [kapitola 10](10-projects-and-settings.md)); bez něj jsou šedé |
| **OpenTopoMap** | topografická mapa |
| **Esri Satellite** | letecké snímky |
| **ČÚZK Ortofoto (CZ)** | česká ortofotomapa |
| **OpenRailwayMap (railway only)** | pouze železniční vrstva |

Najetí myší na prvek osy jej zvýrazní; když na něm myš zůstane asi 3 sekundy, zobrazí se jeho ID,
parametry a statistika odchylek. Kliknutí na prvek vybere jeho řádek v tabulce prvků.

## Protokol

Panel **Log** (protokol) vypisuje s časovými značkami, co aplikace provedla, a při každém vstupu
do kroku zobrazí krátké tipy. **Clear** (Vymazat) jej vyprázdní. **View ▸ Show log panel** jej skryje
nebo zobrazí.

---

[← Předchozí: Rychlý start](02-quick-start.md) · [Obsah](index.md) · [Další: Vyhledání trati a výběr kolejí →](04-find-and-select.md)
