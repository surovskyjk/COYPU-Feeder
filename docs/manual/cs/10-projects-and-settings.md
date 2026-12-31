# 10 Projekty a nastavení

[← Obsah](index.md)

## Soubory projektu (`.coypuf`)

Soubor projektu uchovává celou relaci, takže můžete aplikaci zavřít a pokračovat později. Je
soběstačný: jeho otevření nevyžaduje připojení k síti, nic nestahuje a osu znovu neprokládá.

### Uložení

1. Zvolte **Project ▸ Save** (Projekt ▸ Uložit, Ctrl+S).
2. Poprvé se otevře dialog **Save COYPU Feeder project** (Uložit projekt COYPU Feeder). Nabízený
   název souboru je **Project name:** (Název projektu) z kroku 3, za nímž následuje `.coypuf`.
3. Zvolte složku a klikněte na **Save** (Uložit). Napíšete-li název bez přípony, `.coypuf` se
   doplní.

Další uložení jdou do stejného souboru bez dotazu. **Project ▸ Save as…** (Uložit jako…, Ctrl+Shift+S) uloží kopii pod novým názvem; od té chvíle okno pracuje s novým souborem.

Titulek okna a záhlaví ukazují název projektu — před prvním uložením *Untitled project* (Projekt bez názvu) —
a za ním *— COYPU Feeder*. Hvězdička před názvem (například `*kolin_ledecko.coypuf`) znamená
neuložené změny. Záznam každé uložení potvrdí zprávou *Project saved: …* (Projekt uložen).

Dokud není načtena žádná trať, není co ukládat; aplikace pak ohlásí *There is nothing to save yet. Load a line first.*
(Zatím není co uložit. Nejprve načtěte trať.)

### Otevření

1. Zvolte **Project ▸ Open…** (Projekt ▸ Otevřít…, Ctrl+O).
2. V dialogu **Open COYPU Feeder project** (Otevřít projekt COYPU Feeder) vyberte soubor `.coypuf`
   a klikněte na **Open** (Otevřít).

Aplikace obnoví koleje, osu, stanice i niveletu a otevře krok, ve kterém byl projekt uložen
(krok 5, pokud tento krok není dostupný; krok 1, pokud projekt nemá osu). Záznam shrne, co bylo
načteno: *Project opened: … — N track(s), N elements, N vertices, N station(s).* (Projekt otevřen: …
— N kolejí, N prvků, N vrcholů, N stanic.)

**Project ▸ Recent** (Projekt ▸ Poslední) obsahuje posledních osm projektů, které jste
otevřeli nebo uložili; když je seznam prázdný, ukazuje *(none)* (žádné). Pokud byl soubor ze
seznamu přesunut nebo smazán, zpráva oznámí, že projekt nebyl otevřen, a nabídne **Open another…** (Otevřít jiný).

### Neuložené změny

Má-li projekt neuložené změny, zeptají se nejprve příkazy **Project ▸ New** (Nový),
**Project ▸ Open…** a zavření okna: *This project has changes that are not saved.* (Projekt obsahuje neuložené změny.)

- **Save** (Uložit) projekt uloží (a zeptá se na název souboru, pokud jej projekt ještě nemá)
  a pokračuje.
- **Do not save** (Neukládat) pokračuje bez uložení.
- **Cancel** (Zrušit) se vrátí k projektu.

> Dva příkazy se **neptají**: otevření souboru z **Project ▸ Recent** a **Export another
> railway** v kroku 9. Chcete-li změny zachovat, nejprve projekt uložte.

### Co projekt obsahuje

| Uloženo v projektu | Neukládá se |
|---|---|
| hodnoty kroku 3 | seznam prvků (při otevření se znovu sestaví z modelu vrcholů PI, přesně tak, jak jste jej opustili) |
| koleje z OSM (všechny uzly) a informace, které z nich jsou vybrané | historie Zpět/Znovu z kroku 5 |
| upravitelný model vrcholů PI se všemi vašimi úpravami: poloměry, délky přechodnic, vynechané vrcholy, sloučení, posunuté a přidané vrcholy | výsledky analýzy příčných řezů (krok 7) |
| stanice s obcí, počtem obyvatel, dobou pobytu, příznaky Os / Sp / Ex a ručními přepisy a nastavení pravidla Sp | nastavení exportu z kroku 9 (výstupní systém, název souboru) |
| body odečtu terénu, nastavení vyhlazení a přímá propojení z kroku 8 (niveleta se při otevření přepočítá) | zvolená podkladová mapa a poloha mapy |
| krok, ve kterém jste byli | |

Formát souboru popisuje kapitola [Formáty souborů](11-file-formats.md#soubor-projektu-coypuf).

### Projekty z jiných verzí

- Projekty uložené starší verzí se v novější verzi otevřou; číslování kroků ve starších souborech
  se převede automaticky.
- Projekt uložený *novější* verzí se také otevře, ale záznam upozorní: *This project was written
  by a newer build (format …; this one writes …). It will open, but any data this version does not
  understand is lost on save.* (Projekt zapsalo novější sestavení. Otevře se, ale data, kterým tato
  verze nerozumí, se při uložení ztratí.)

## Předvolby

Zvolte **Project ▸ Preferences…** (Projekt ▸ Předvolby…). Otevře se okno **Preferences** (Předvolby). Změny se projeví po kliknutí na **Save preferences**; **Cancel** (Zrušit) je zahodí.

![Předvolby, horní část](../img/10-preferences-basemap.png)

### Appearance (Vzhled)

| Ovládací prvek | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Theme:** (Motiv) | **Automatic (system)** (Automaticky podle systému) | nebo **Light** (Světlý), **Paper** (Papír), **Dark** (Tmavý), **High contrast** (Vysoký kontrast) | barevný motiv okna; tutéž volbu, s barvou zvýraznění a barvami grafů, nabízí **Appearance** na pásu karet |
| **Language:** (Jazyk) | **English** | nebo **Deutsch** | jazyk rozhraní, platí od příštího spuštění. Exportované soubory jsou v obou jazycích stejné. |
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
| **Show the log under the map** (Zobrazit záznam pod mapou) | vypnuto | totéž jako **View ▸ Log** |
| **Confirm before 'Start over'** (Potvrdit před „Začít znovu“) | zapnuto | ukládá se s ostatními předvolbami; zatím jej žádný příkaz nepoužívá (**Export another railway** začne znovu bez dotazu) |

### Default values of new projects (Výchozí hodnoty nových projektů)

![Předvolby, dolní část: Behaviour a Default values of new projects](../img/10-preferences-defaults.png)

Tyto hodnoty jsou výchozím bodem každého nového projektu. První tři předvyplňují pole kroku 3, kde je pro jeden projekt můžete ještě změnit. Zbylých pět v kroku 3 pole nemá; předávají
se přímo prokládání nového projektu.

| Ovládací prvek | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Largest deviation of the vertices:** (Největší odchylka vrcholů) | 1,00 m | 0,1–10 m | tolerance Douglas-Peuckerova algoritmu pro odvození tečnového polygonu |
| **Minimum curve radius:** (Nejmenší poloměr oblouku) | 150 m | 50–10 000 m | dolní mez poloměru všech směrových oblouků |
| **Transition length:** (Délka přechodnice) | 20 m | 0–200 m | délka každé vstupní a výstupní přechodnice (klotoidy) |
| **Merge over straights up to:** (Sloučit přes přímé do délky) | 60 m | 0–500 m | přímé kratší než tato hodnota mezi dvěma oblouky stejného směru se při prvním proložení projektu sloučí do jednoho vrcholu |
| **Shortest straight (first fit):** (Nejkratší přímá, první proložení) | 30 m | 0–500 m | nejmenší délka přímé, pod kterou se dva oblouky stejného směru při prvním proložení variant sloučí |
| **Shortest straight:** (Nejkratší přímá) | 10 m | 0–200 m | nejkratší přímá, která se ponechá jako samostatný prvek |
| **Shortest circular curve:** (Nejkratší kruhový oblouk) | 10 m | 0–200 m | nejkratší směrový oblouk, který se ponechá jako samostatný prvek |
| **Shortest transition curve:** (Nejkratší přechodnice) | 10 m | 0–200 m | nejkratší přechodnice, která se ponechá jako samostatný prvek |

> Krok 3 načítá tyto výchozí hodnoty při spuštění aplikace. Po jejich změně COYPU Feeder před
> založením dalšího projektu restartujte. Existující projekty si ponechají hodnoty, se kterými byly
> proloženy.

## Klíč k podkladové mapě CARTO

Podkladové mapy **CARTO Voyager** a **CARTO Dark Matter** vyžadují klíč API. Bez něj jsou v poli
**Base map** šedé a jejich bublinová nápověda říká *Needs a CARTO API key. Add one in Settings, Preferences, Base map.* (Vyžaduje klíč API CARTO. Přidejte jej v předvolbách, v části Base map.) Všechny ostatní podkladové mapy fungují bez klíče.

Zadání klíče:

1. Opatřete si vlastní klíč — poznámka v okně odkazuje na registrační stránku CARTO a na stránku
   autora.
2. Zvolte **Project ▸ Preferences…**.
3. Vložte klíč do pole **CARTO API key:**.
4. Klikněte na **Save preferences**. Záznam ohlásí *CARTO API key saved.* (Klíč API CARTO uložen.) a položky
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
- Pokud úložiště přihlašovacích údajů nelze použít, záznam ohlásí *The CARTO key could not be
  saved securely (credential vault unavailable) — it applies to this session only.* (Klíč CARTO
  nebylo možné bezpečně uložit — úložiště pověření není k dispozici; platí jen pro tuto relaci.)

## Další zapamatovaná nastavení

Kromě tohoto okna si aplikace pamatuje, co jste zapnuli na kartě **View** (záznam, odchylky, legenda, živý náhled), volbu **Alignment colours**, vzhled
referenční linie z OSM (**Original track**) a seznam posledních projektů. Ukládají se spolu
s předvolbami pod klíčem registru `HKEY_CURRENT_USER\Software\COYPU\COYPU-Feeder` (viz
[Instalace](01-installation.md#kde-se-ukládají-nastavení-a-data)).

---

[← Předchozí: Export](09-export.md) · [Obsah](index.md) · [Další: Formáty souborů →](11-file-formats.md)
