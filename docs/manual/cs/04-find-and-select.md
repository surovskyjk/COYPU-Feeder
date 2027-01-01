# 4 Vyhledání trati a výběr kolejí (kroky 1 a 2)

[← Obsah](index.md)

## Krok 1: Find line (Najít trať)

Panel má tři karty, **Search** (Hledat), **In view** (Ve výřezu) a **Czech lines** (České tratě). Ať
zvolíte kteroukoli, trať načte tlačítko **Fetch selected** (Načíst vybranou) nebo poklepání na
výsledek a otevře se další krok. Tlačítko čeká, dokud není vybrána trať.

### Search

1. V části **Search by** (Hledat podle) zvolte jednu z možností:
   - **Timetable line number** (Číslo trati v jízdním řádu): přesná shoda s tagem OSM `ref`,
     například `210`;
   - **Name** (Název): část názvu relace, například `Praha`;
   - **Number in relation name** (Číslo v názvu relace): najde tratě, jejichž název číslo obsahuje,
     i když tag `ref` chybí. Například `212` najde *212 – Čerčany – Světlá nad Sázavou*.
2. Napište hledaný výraz do pole a klikněte na **Search**.
3. Klikněte na výsledek a pak na **Fetch selected**.

Znáte-li číslo relace v OpenStreetMap, napište je do pole pod nadpisem **Or by the ID of the OSM
relation** (Nebo podle ID relace OSM) a klikněte na **Fetch** (Načíst).

### In view

1. Přibližte mapu na místo, které vás zajímá, nejvýše asi 20 × 20 km.
2. Klikněte na **Search lines in the view** (Hledat tratě ve výřezu).
3. Klikněte na výsledek a pak na **Fetch selected**.

### Czech lines

![Karta Czech lines vyfiltrovaná podle „Neratovice“](../img/04-czech-railways.png)

Karta obsahuje všechny tratě relace OSM 2332889 (*Railways in Czech Republic*). Seznam je součástí
aplikace, proto se zobrazí okamžitě a funguje i bez připojení. Řádek pod tlačítkem **Update list**
(Aktualizovat seznam) uvádí, který seznam se používá, například *Snapshot 2026-07-17 · bundled ·
237 lines.* (Stav k 17. 7. 2026, přibalený, 237 tratí.)

1. Pište do pole **Filter:**. Seznam se filtruje podle čísla, názvu a koncových stanic.
2. Klikněte na trať a pak na **Fetch selected**.

**Update list** načte seznam znovu z OpenStreetMap a uloží jej do vaší složky s uživatelskými daty.
Od té chvíle se používá uložený seznam. Když se aktualizace nezdaří, zůstane dosavadní seznam.

### Během načítání trati

Panel uvádí, kterého serveru se aplikace právě ptá. Veřejné servery Overpass bývají vytížené.
Aplikace jich vyzkouší několik, chvíli počká tam, kde je počet dotazů omezen, a geometrii trati
v nouzi načte z oficiálního OSM API. Výsledky zůstávají na disku, vyhledávání hodinu a geometrie
trati 24 hodin, takže opakované načtení téže trati je rychlé. Když selže všechno, zpráva nad mapou
uvede důvod a nabídne **Try again** (Zkusit znovu). Viz [Řešení potíží](12-troubleshooting.md).

## Krok 2: Select section (Vybrat úsek)

![Krok Select section s tratí 092 načtenou jako jedna kolej](../img/04-select-section.png)

Trať se zobrazí jako jedna nebo více kolejí, v seznamu a různými barvami v mapě. Při otevření kroku
jsou vybrány všechny. Kliknutí ukáže kolej v mapě, Ctrl a Shift vyberou více kolejí.

> Osa se prokládá **jednou** kolejí, první vybranou. Skládá-li se trať z několika kolejí, které
> tvoří jednu trasu, nejprve je spojte. Jinak vyberte jen kolej, kterou chcete.

Příkazy pro koleje jsou na pásu karet, na kartě **Line** (Trať):

| Příkaz | Co dělá |
|---|---|
| **Select all**, **Clear selection** (Vybrat vše, Zrušit výběr) | vybere všechny koleje, nebo žádnou |
| **Split on map** (Rozdělit v mapě) | Vyberte právě jednu kolej, klikněte na příkaz a pak do mapy. Kolej se rozdělí v nejbližším bodě. Bod příliš blízko konce je odmítnut. |
| **Join tracks** (Spojit koleje) | Spojí dvě nebo více vybraných kolejí konec na konec. Spárují se nejbližší konce a kolej se v případě potřeby obrátí. Koleje, jejichž konce jsou od sebe dál než 50 m, jsou odmítnuty. |
| **Remove** (Odebrat) | po dotazu odebere vybrané koleje ze seznamu; lze je načíst znovu |
| **Highlight**, **Reset colours** (Zvýraznit, Obnovit barvy) | zvýrazní aktuální kolej, nebo vrátí všem kolejím jejich barvy |
| **Whole line** (Celá trať) | ukáže v mapě celou trať |

Když koleje změníte, osa proložená těmi starými už neplatí. Potvrďte úsek znovu a projděte ještě
jednou kroky 3 a 4.

Pokračujte tlačítkem **Use selected tracks** (Použít vybrané koleje).

---

[← Předchozí: Hlavní okno](03-main-window.md) · [Obsah](index.md) · [Další: Hodnoty a varianty osy →](05-configure-and-candidates.md)
