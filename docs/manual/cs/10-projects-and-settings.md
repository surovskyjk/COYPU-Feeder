# 10 Projekty a nastavení

[← Obsah](index.md)

## Soubory projektu (`.coypuf`)

Soubor projektu uchovává celou relaci, takže můžete aplikaci zavřít a pokračovat později. Je
soběstačný: jeho otevření nevyžaduje připojení k síti, nic nestahuje a osu znovu neprokládá.

### Uložení

1. Zvolte **Project ▸ Save** (Soubor ▸ Uložit projekt, Ctrl+S), nebo klikněte na ikonu
   uložení v panelu nástrojů.
2. Poprvé se otevře dialog **Save COYPU Feeder project** (Uložit projekt COYPU Feeder). Nabízený
   název souboru je **Project name:** (Název projektu) z kroku 3, za nímž následuje `.coypuf`.
3. Zvolte složku a klikněte na **Save** (Uložit). Napíšete-li název bez přípony, `.coypuf` se
   doplní.

Další uložení jdou do stejného souboru bez dotazu. **Project ▸ Save as…** (Uložit projekt
jako…, Ctrl+Shift+S) uloží kopii pod novým názvem; od té chvíle okno pracuje s novým souborem.

Titulek okna ukazuje název souboru — před prvním uložením *Untitled project* (Projekt bez názvu) —
a za ním *— COYPU Feeder*. Hvězdička před názvem (například `*kolin_ledecko.coypuf`) znamená
neuložené změny. Protokol každé uložení potvrdí zprávou *Project saved: …* (Projekt uložen).

Dokud není načtena žádná trať, není co ukládat; aplikace pak ohlásí *There is nothing to save yet. Load a line first.*
(Nejprve načtěte trať.)

### Otevření

1. Zvolte **Project ▸ Open…** (Soubor ▸ Otevřít projekt…, Ctrl+O), nebo klikněte na ikonu
   složky v panelu nástrojů.
2. V dialogu **Open COYPU Feeder project** (Otevřít projekt COYPU Feeder) vyberte soubor `.coypuf`
   a klikněte na **Open** (Otevřít).

Aplikace obnoví koleje, osu, stanice i niveletu a otevře krok, ve kterém byl projekt uložen
(krok 5, pokud tento krok není dostupný; krok 1, pokud projekt nemá osu). Protokol shrne, co bylo
načteno: *Project opened: … — N track(s), N elements, N PIs, N station(s).* (Projekt otevřen: …
— N kolejí, N prvků, N vrcholů PI, N stanic.)

**Project ▸ Recent** (Soubor ▸ Poslední projekty) obsahuje posledních osm projektů, které jste
otevřeli nebo uložili; když je seznam prázdný, ukazuje *(none)* (žádné). Pokud byl soubor ze
seznamu přesunut nebo smazán, dialog **Not found** (Nenalezeno) ohlásí *File no longer exists: …*
(Soubor už neexistuje).

### Neuložené změny

Má-li projekt neuložené změny, zeptají se nejprve příkazy **Project ▸ New** (Nový projekt),
**Project ▸ Open…** a zavření okna: *This project has unsaved changes. Save before
continuing?* (Projekt obsahuje neuložené změny. Uložit před pokračováním?)

- **Save** (Uložit) projekt uloží (a zeptá se na název souboru, pokud jej projekt ještě nemá)
  a pokračuje.
- **Do not save** (Zahodit) pokračuje bez uložení.
- **Cancel** (Zrušit) se vrátí k projektu.

> Dva příkazy se **neptají**: otevření souboru z **Project ▸ Recent** a **🔄 Export Another
> Railway** v kroku 9. Chcete-li změny zachovat, nejprve projekt uložte.

### Co projekt obsahuje

| Uloženo v projektu | Neukládá se |
|---|---|
| hodnoty kroku 3 — Configure | seznam prvků (při otevření se znovu sestaví z modelu vrcholů PI, přesně tak, jak jste jej opustili) |
| koleje z OSM (všechny uzly) a informace, které z nich jsou vybrané | historie Zpět/Znovu z kroku 5 |
| upravitelný model vrcholů PI se všemi vašimi úpravami: poloměry, délky přechodnic, vynechané vrcholy PI, sloučení, posunuté a přidané vrcholy PI | výsledky analýzy příčných řezů (krok 7) |
| stanice s obcí, počtem obyvatel, dobou pobytu, příznaky Os / Sp / Ex a ručními přepisy a nastavení pravidla Sp | nastavení exportu z kroku 9 (výstupní systém, název souboru) |
| body odečtu terénu, nastavení vyhlazení a přímá propojení z kroku 8 (niveleta se při otevření přepočítá) | zvolená podkladová mapa a poloha mapy |
| krok, ve kterém jste byli | |

Formát souboru popisuje kapitola [Formáty souborů](11-file-formats.md#soubor-projektu-coypuf).

### Projekty z jiných verzí

- Projekty uložené starší verzí se v novější verzi otevřou; číslování kroků ve starších souborech
  se převede automaticky.
- Projekt uložený *novější* verzí se také otevře, ale protokol upozorní: *This project was written
  by a newer build (format …; this one writes …). It will open, but any data this version does not
  understand is lost on save.* (Projekt zapsalo novější sestavení. Otevře se, ale data, kterým tato
  verze nerozumí, se při uložení ztratí.)

## Předvolby

Zvolte **Project ▸ Preferences…** (Nastavení ▸ Předvolby…). Otevře se dialog s titulkem
**Settings** (Nastavení). Změny se projeví po kliknutí na **Save preferences**; **Cancel** (Zrušit) je zahodí.

![Dialog Settings, horní část: Appearance a Base map s prázdným polem CARTO API key](../img/10-preferences-basemap.png)

### Appearance (Vzhled)

| Ovládací prvek | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Theme:** (Motiv) | **Automatic (follow system)** (Automaticky podle systému) | nebo **Dark** (Tmavý), **Light** (Světlý) | barevný motiv okna; tutéž volbu nabízí **Appearance** |
| **Font size:** (Velikost písma) | 9 pt | 8–18 pt | velikost písma celého uživatelského rozhraní |

### Base map (Podkladová mapa)

| Ovládací prvek | Význam |
|---|---|
| **CARTO API key:** (Klíč API CARTO) | váš klíč pro podkladové mapy **CARTO Voyager** a **CARTO Dark Matter**. Pole je maskované; jeho zástupný text zní *leave empty to use OpenStreetMap* (ponechte prázdné pro OpenStreetMap). |
| **Show key** (Zobrazit klíč) | zobrazí zadaný klíč jako čitelný text |

Poznámka pod polem uvádí, odkud pochází klíč, který právě platí — například *No key set — the CARTO
basemaps stay disabled.* (Klíč není nastaven — podkladové mapy CARTO zůstávají vypnuté.) nebo
*A key is saved in Windows Credential Manager.* (Klíč je uložen ve Správci pověření systému
Windows.) Viz [Klíč k podkladové mapě CARTO](#klíč-k-podkladové-mapě-carto) níže.

### Behaviour (Chování)

| Ovládací prvek | Výchozí hodnota | Význam |
|---|---|---|
| **Show the log under the map** (Zobrazit protokol) | zapnuto | totéž jako **View ▸ Log** |
| **Confirm before 'Start over'** (Potvrdit před „Začít znovu“) | zapnuto | ukládá se s ostatními předvolbami; ve verzi 1.3.0 jej žádný příkaz nepoužívá (**Export another railway** začne znovu bez dotazu) |

### Default values of new projects (Inženýrské výchozí hodnoty pro nové projekty)

![Dialog Settings, dolní část: Behaviour a Default values of new projects s výchozími hodnotami](../img/10-preferences-defaults.png)

Tyto hodnoty jsou výchozím bodem každého nového projektu. První tři předvyplňují pole kroku 3 —
Configure, kde je pro jeden projekt můžete ještě změnit. Zbylých pět v kroku 3 pole nemá; předávají
se přímo prokládání nového projektu.

| Ovládací prvek | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Largest deviation of the vertices:** (Největší odchylka, tolerance PI) | 1,00 m | 0,1–10 m | tolerance Douglas-Peuckerova algoritmu pro odvození tečnového polygonu |
| **Minimum curve radius:** (Nejmenší poloměr oblouku) | 150 m | 50–10 000 m | dolní mez poloměru všech směrových oblouků |
| **Transition length:** (Délka přechodnice) | 20 m | 0–200 m | délka každé vstupní a výstupní přechodnice (klotoidy) |
| **Merge over straights up to:** (Mez pro automatické sloučení) | 60 m | 0–500 m | přímé kratší než tato hodnota mezi dvěma oblouky stejného směru se při prvním proložení projektu sloučí do jednoho vrcholu PI |
| **Shortest straight (first fit):** (Nejmenší mezipřímá při prvním proložení) | 30 m | 0–500 m | nejmenší délka přímé, pod kterou se dva oblouky stejného směru při prvním proložení variant sloučí |
| **Shortest straight:** (Nejmenší délka přímé) | 10 m | 0–200 m | nejkratší přímá (Line), která se ponechá jako samostatný prvek |
| **Shortest circular curve:** (Nejmenší délka oblouku) | 10 m | 0–200 m | nejkratší směrový oblouk (Arc), který se ponechá jako samostatný prvek |
| **Shortest transition curve:** (Nejmenší délka přechodnice) | 10 m | 0–200 m | nejkratší přechodnice (Spiral), která se ponechá jako samostatný prvek |

> Krok 3 načítá tyto výchozí hodnoty při spuštění aplikace. Po jejich změně COYPU Feeder před
> založením dalšího projektu restartujte. Existující projekty si ponechají hodnoty, se kterými byly
> proloženy.

## Klíč k podkladové mapě CARTO

Podkladové mapy **CARTO Voyager** a **CARTO Dark Matter** vyžadují klíč API. Bez něj jsou v poli
**Base map** šedé a jejich bublinová nápověda říká *Needs a CARTO API key — add one in Settings ▸
Preferences ▸ Base map.* (Vyžaduje klíč API CARTO — přidejte jej v Settings ▸ Preferences ▸ Map
basemap.) Všechny ostatní podkladové mapy fungují bez klíče.

Zadání klíče:

1. Opatřete si vlastní klíč — poznámka v dialogu odkazuje na registrační stránku CARTO a na stránku
   autora.
2. Zvolte **Project ▸ Preferences…**.
3. Vložte klíč do pole **CARTO API key:**.
4. Klikněte na **Save preferences**. Protokol ohlásí *The CARTO API key was saved.* (Klíč API CARTO uložen.) a položky
   CARTO v poli **Base map** se zpřístupní.

Chcete-li klíč odstranit, vymažte pole a klikněte na **Save preferences**.

Jak se s klíčem zachází:

- Ukládá se šifrovaně pro váš účet Windows ve **Správci pověření systému Windows** (Windows
  Credential Manager, položka `COYPU-Feeder`) — nikdy v předvolbách, v registru ani v souboru
  projektu.
- Odesílá se jen s dlaždicemi podkladových map CARTO a v chybových hlášeních mapy je maskován
  (`key=***`).
- Pokud COYPU Feeder nemá vlastní klíč, použije klíč uložený na stejném počítači aplikací COYPU.
  Poznámka pak zní *Using the key saved by COYPU. Enter one here to give the Feeder its own;
  clearing the field keeps COYPU's.* (Používá se klíč uložený aplikací COYPU. Zadáním klíče zde
  dáte Feederu vlastní; vymazáním pole zůstane klíč COYPU.) Uložení nebo odstranění klíče
  v COYPU Feeder klíč COYPU nikdy nezmění.
- Při skriptovaném spouštění může klíč pocházet také z proměnné prostředí
  `COYPU_FEEDER_MAP_API_KEY` (nebo `COYPU_MAP_API_KEY` aplikace COYPU); použije se jen tehdy, když
  žádná z obou aplikací nemá klíč uložený.
- Pokud úložiště přihlašovacích údajů nelze použít, protokol ohlásí *The CARTO key could not be
  saved securely (credential vault unavailable) — it applies to this session only.* (Klíč CARTO
  nebylo možné bezpečně uložit — úložiště pověření není k dispozici; platí jen pro tuto relaci.)

## Další zapamatovaná nastavení

Kromě dialogu si aplikace pamatuje stav položek nabídky **View** (protokol, ukazatele odchylek,
legenda mapy, živý náhled, panel nástrojů), volbu **Alignment colours**, vzhled
referenční linie z OSM (**Original track**) a seznam posledních projektů. Ukládají se spolu
s předvolbami pod klíčem registru `HKEY_CURRENT_USER\Software\COYPU\COYPU-Feeder` (viz
[Instalace](01-installation.md#kde-se-ukládají-nastavení-a-data)).

---

[← Předchozí: Export](09-export.md) · [Obsah](index.md) · [Další: Formáty souborů →](11-file-formats.md)
