# 4 Vyhledání trati a výběr kolejí (kroky 1 a 2)

[← Obsah](index.md)

## Krok 1 — Find Railway (Vyhledání trati)

Panel kroku má tři karty — **Search** (Hledat), **In View** (Ve výřezu) a **Czech Railways** (České
železnice) — a na kartě **Search** ještě pole pro přímé zadání ID relace. Ať zvolíte kteroukoli
cestu, trať se načte tlačítkem **Fetch selected** (Načíst vybranou) nebo poklepáním na výsledek
a aplikace přejde na krok 2.

### Karta Search

1. V části **Search by:** (Hledat podle) zvolte jednu z možností:
   - **Timetable line number (ref tag)** (Číslo trati v jízdním řádu, tag ref) — přesná shoda
     s tagem OSM `ref`, například `210`;
   - **Name** (Název) — část názvu relace, například `Praha`;
   - **Number in relation name** (Číslo v názvu relace) — najde tratě, jejichž název obsahuje
     číslo, i když tag `ref` chybí (*e.g. '212' → '212 – Čerčany – Světlá nad Sázavou'*).
2. Napište hledaný výraz do pole **Enter search term…** (Zadejte hledaný výraz).
3. Klikněte na **Search** (Hledat).
4. Klikněte na výsledek v seznamu.
5. Klikněte na **Fetch selected**.

**By relation ID:** (Podle ID relace) pokud znáte číselné ID relace v OSM, napište jej do pole
(**e.g. 3128446**) a klikněte na **Fetch** (Načíst). Hodnota, která není číslem, je odmítnuta
hlášením *Please enter a numeric OSM relation ID.* (Zadejte číselné ID relace OSM.)

### Karta In View

1. Přibližte mapu na oblast, která vás zajímá — nejvýše asi 20 × 20 km.
2. Klikněte na **Search Railway Lines in Current View** (Hledat železniční tratě v aktuálním
   výřezu).
3. Klikněte na výsledek v části **Results:** (Výsledky).
4. Klikněte na **Fetch selected**.

Pokud je výřez v některém směru větší než 20 km, hledání se neodešle; karta ukáže
*⚠ View too large (… km). Zoom in to ≤ 20 km and try again.* (Výřez je příliš velký. Přibližte na
≤ 20 km a zkuste to znovu.)

### Karta Czech Railways

![Karta Czech Railways: přibalený snímek seznamu, vyfiltrovaný podle „Kolín“](../img/04-czech-railways.png)

Karta obsahuje všechny členské relace relace OSM 2332889 (*Railways in Czech Republic* —
Železnice v České republice). Seznam je součástí aplikace, proto se zobrazí okamžitě a funguje
i bez připojení. Řádek pod tlačítkem **🔄 Update list** (Aktualizovat seznam) uvádí, který snímek
se používá, například *Snapshot 2026-07-17 · bundled · 237 lines. Type to filter.* (Snímek
2026-07-17 · přibalený · 237 tratí. Pište pro filtrování.)

1. Pište do pole **Filter:** (Filtr) — seznam se během psaní filtruje podle čísla trati, názvu
   a koncových stanic.
2. Klikněte na trať.
3. Klikněte na **Fetch selected** (nebo na trať poklepejte).

Chcete-li seznam obnovit z OpenStreetMap, klikněte na **🔄 Update list**. Nový seznam se uloží do
vaší složky s uživatelskými daty a od té chvíle se používá on (stav pak místo `bundled` ukazuje
`updated`). Pokud se aktualizace nezdaří, zůstane zachován dosavadní seznam a stav uvede důvod.

### Během načítání trati

Stavový řádek uvádí, kterého serveru se aplikace právě ptá. Veřejné servery Overpass bývají často
vytížené; aplikace jich vyzkouší několik, u serveru s omezením počtu dotazů chvíli počká a pro
geometrii trati se v nouzi obrátí na oficiální OSM API. Výsledky se ukládají do mezipaměti na
disku (vyhledávání na hodinu, geometrie trati na 24 hodin), takže opakované načtení téže trati je
rychlé. Když selže všechno, hlášení **Fetch error** (Chyba načtení) vysvětlí proč — viz
[Řešení potíží](12-troubleshooting.md).

## Krok 2 — Select Section (Výběr úseku)

![Krok 2 s ukázkovou tratí načtenou jako jedna kolej](../img/04-select-section.png)

*Krok 2 s připravenou ukázkovou tratí (jedna kolej o 139 uzlech).*

Cesty (ways) relace se zobrazí jako jedna nebo více kolejí, vypsaných v seznamu **Select tracks to
export:** (Vyberte koleje k exportu) a vykreslených v mapě různými barvami. Při otevření kroku jsou
vybrány všechny koleje.

| Ovládací prvek | Co dělá |
|---|---|
| kliknutí na řádek | zvýrazní kolej v mapě |
| Ctrl / Shift + kliknutí | vybere více kolejí |
| **Select all** / **Clear selection** (Vybrat vše / Zrušit výběr) | vybere všechny / žádné koleje |
| **👁 Highlight selected** (Zvýraznit vybranou) | zvýrazní kolej s fokusem |
| **🔄 Reset colours** (Obnovit barvy) | vrátí všem kolejím výchozí barvy |
| **📍 Fit map to tracks** (Přizpůsobit mapu kolejím) | přiblíží mapu na všechny koleje |

> Osa se prokládá podle **jedné** koleje — první vybrané. Pokud se trať skládá z několika kolejí,
> které tvoří jednu trasu, nejprve je slučte (viz níže); jinak vyberte jen kolej, kterou chcete.

### Úpravy kolejí

V části **Edit tracks:** (Upravit koleje):

- **📍 Split at map point** (Rozdělit v bodě mapy) — vyberte právě jednu kolej, klikněte na
  tlačítko a pak do mapy. Kolej se v nejbližším uzlu rozdělí na dvě koleje. Bod příliš blízko konce
  koleje je odmítnut.
- **🔗 Merge selected** (Sloučit vybrané) — vyberte dvě nebo více kolejí a klikněte na tlačítko.
  Koleje se napojí konec na konec; spárují se nejbližší koncové body a kolej se v případě potřeby
  obrátí. Koleje, jejichž konce jsou od sebe dál než 50 m, jsou odmítnuty (*Cannot merge* — Nelze
  sloučit).
- **🗑 Remove selected** (Odebrat vybrané) — po potvrzení odebere vybrané koleje ze seznamu (data
  z OSM lze kdykoli načíst znovu).

Úprava kolejí zneplatní osu, která už byla proložena starými kolejemi: protokol ohlásí
*Tracks changed — re-select and confirm the section before continuing* (Koleje se změnily — před
pokračováním znovu vyberte a potvrďte úsek) a projdete znovu kroky 3 a 4.

### Pokračování

1. Zkontrolujte, že je vybrána správná kolej.
2. Klikněte na **Next → Configure** (Další → Konfigurace). Bez vybrané koleje se zobrazí *Please
   select at least one track.* (Vyberte alespoň jednu kolej.)

---

[← Předchozí: Hlavní okno](03-main-window.md) · [Obsah](index.md) · [Další: Konfigurace a varianty osy →](05-configure-and-candidates.md)
