# 3 Hlavní okno

[← Obsah](index.md)

![Hlavní okno: nahoře pás karet, vlevo postup, mapa a tabulka prvků vedle sebe, dole pás trati](../img/06-refine.png)

*Krok Edit alignment (Upravit osu) s tratí 092.*

| Oblast | Umístění | Obsah |
|---|---|---|
| Záhlaví a pás karet | nahoře | karty **Project** (Projekt), **Line** (Trať), **Alignment** (Osa) a **View** (Zobrazení) se všemi příkazy, název projektu, Zpět a Znovu, pole příkazů |
| **Workflow** (Postup) | vlevo | devět kroků s jejich výsledky |
| Mapa | uprostřed | koleje z OSM, varianty, osa, vrcholy (PI), stanice |
| Panel kroku | vpravo | ovládací prvky aktuálního kroku; v kroku **Edit alignment** tabulka prvků |
| Pás trati | dole přes celou šířku | křivost, odchylka od OSM a staničení celé trati; v kroku **Vertical alignment** podélný profil |
| Stavový řádek | úplně dole | uloženo, či ne, souřadnicový systém, zdroj dat, poslední zpráva, počet prvků ke kontrole |

## Postup

Devět kroků: **Find line** (Najít trať), **Select section** (Vybrat úsek), **Settings** (Hodnoty),
**Candidates** (Varianty), **Edit alignment** (Upravit osu), **Stations** (Stanice),
**Cross-sections** (Příčné řezy), **Vertical alignment** (Niveleta) a **Export**. Pod názvem kroku
stojí jeho výsledek, například *125 elements, 28 to check* (125 prvků, 28 ke kontrole).

| Značka | Význam |
|---|---|
| prázdný kroužek | zatím není hotovo |
| fajfka | hotovo |
| oranžový trojúhelník | hotovo, ale něco je třeba zkontrolovat |
| kruhová šipka, *Out of date* (Neaktuální) | osa se od vzniku tohoto výsledku změnila |

Pořadí je doporučení, ne zámek. Do kroku **Edit alignment** se můžete kdykoli vrátit, i po exportu.
Následující kroky převezmou novou geometrii, když je otevřete. Krok, pro který ještě nejsou data, je
šedý a jeho nápověda říká, co chybí.

## Pás karet

Když je okno na kartu příliš úzké, řada se posouvá šipkami na koncích nebo kolečkem myši. Vpravo je
**Appearance** (Vzhled): motiv, barva zvýraznění a barvy grafů.

| Karta | Příkazy |
|---|---|
| **Project** | **New** (Nový, Ctrl+N), **Open…** (Otevřít, Ctrl+O), **Recent** (Poslední, osm projektů), **Save** (Uložit, Ctrl+S), **Save as…** (Uložit jako, Ctrl+Shift+S), **Preferences…** (Předvolby), **Manual** (Příručka), **New versions** (Nové verze), **COYPU Speed** (otevře jeho stránku v prohlížeči), **About…** (O aplikaci), **Exit** (Konec, Alt+F4) |
| **Line** | **Find line** (Najít trať), **In view** (Ve výřezu), **Czech lines** (České tratě); pro koleje **Select all** (Vybrat vše), **Clear selection** (Zrušit výběr), **Split on map** (Rozdělit v mapě), **Join tracks** (Spojit koleje), **Remove** (Odebrat), **Highlight** (Zvýraznit), **Reset colours** (Obnovit barvy) a **Whole line** (Celá trať) |
| **Alignment** | **Edit mode** (Režim úprav), **Merge curves** (Sloučit oblouky), **Undo merge** (Zrušit sloučení), **Insert vertex** (Vložit vrchol), **Trim before** (Oříznout před), **Trim after** (Oříznout za), **Curve runs…** (Sledy oblouků), **Transition curves…** (Přechodnice), **Default alignment…** (Výchozí osa) |
| **View** | **Base map** (Podkladová mapa), **Railway layer** (Železniční vrstva), **Cadastre** (Katastr), **Original track** (Původní kolej), **Alignment colours** (Barvy osy), **Legend** (Legenda), **Deviations** (Odchylky), **Log** (Záznam), **Live preview** (Živý náhled), **Redraw alignment** (Překreslit osu), **Default layout** (Výchozí rozložení) |

**Live preview** (ve výchozím stavu zapnutý) mění mapu, zatímco táhnete vrchol nebo ladíte hodnotu.
Pokud velmi dlouhá trať reaguje pomalu, vypněte jej.

### Zpět a Znovu

Dvě šipky v záhlaví jsou **Undo** (Zpět, Ctrl+Z) a **Redo** (Znovu, Ctrl+Y). V kroku **Edit
alignment** vracejí a opakují úpravy. Když už není co vracet, a ve všech ostatních krocích,
přecházejí na předchozí nebo další krok. Nápověda šipky říká, co z toho nastane.

### Pole příkazů

Stiskněte **Ctrl+K** a napište část příkazu, název stanice nebo staničení v km, například `6.5`.
Enter spustí příkaz nebo přesune kurzor na dané místo trati.

## Mapa

Tažením mapu posunete, kolečkem myši nebo tlačítky měníte přiblížení. Třetí tlačítko ukáže celou
trať. Tlačítko **Base map** v rohu mapy nabízí totéž co karta **View**.

Legenda vysvětluje čáry: **Straight** (přímá) černě, **Circular curve** (kruhový oblouk) barvou
zvýraznění, **Transition curve** (přechodnice) šedě, **OSM track** (kolej z OSM) čárkovaně,
**Vertex (PI)** (vrchol) jako kosočtverec. Volba **View ▸ Alignment colours ▸ By deviation from
OSM** (Podle odchylky od OSM) obarví osu od světlé po tmavou a červeně tam, kde odchylka dosáhla
meze.

| Podkladová mapa | Poznámka |
|---|---|
| **OpenStreetMap** | výchozí |
| **CARTO Dark Matter**, **CARTO Voyager** | vyžadují vlastní klíč API CARTO, viz [kapitola 10](10-projects-and-settings.md#klíč-k-podkladové-mapě-carto) |
| **OpenTopoMap** | topografická mapa |
| **Esri Satellite** | letecké snímky |
| **ČÚZK Ortofoto (CZ)** | česká ortofotomapa |
| **OpenRailwayMap (railway only)** | jen železniční vrstva |

**Railway layer** kreslí nad podkladovou mapu tratě z OpenRailwayMap. **Cadastre** kreslí katastrální
mapu ČÚZK. Objeví se jen při velkém přiblížení a slouží pouze k orientaci, není právně závazným
výpisem.

Najetím myši prvek zvýrazníte, asi po třech sekundách se zobrazí jeho hodnoty. Kliknutí vybere prvek
v tabulce i v pásu trati.

## Pás trati

Pás ukazuje celou trať podle staničení: křivost (pravé oblouky nad osou, levé pod ní), odchylku od
koleje z OSM s mezí a stanice. Jeden kurzor spojuje pás, mapu a tabulku. Sloupec vlevo čte hodnoty
pod ním.

- Kliknutím nebo klávesami vlevo a vpravo posunete kurzor.
- Kolečko myši mění přiblížení, tažení pás posouvá, poklepání ukáže zase celou trať.

## Zprávy a záznam

Okno se otevře, jen když je třeba o něčem rozhodnout. Vše ostatní je zpráva nad mapou.

- **Oranžová:** něco nebylo možné. Zpráva zmizí s dalším krokem nebo úpravou.
- **Červená:** něco selhalo. Zpráva zůstane, dokud se totéž nepodaří nebo ji nezavřete, a nabízí
  další postup, například **Try again** (Zkusit znovu).
- **Čárkovaná:** výsledek je neaktuální.

**View ▸ Log** ukáže pod mapou vše, co program provedl.

---

[← Předchozí: Rychlý start](02-quick-start.md) · [Obsah](index.md) · [Další: Vyhledání trati a výběr kolejí →](04-find-and-select.md)
