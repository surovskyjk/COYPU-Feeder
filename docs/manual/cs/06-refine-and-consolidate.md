# 6 Úpravy a slučování — Refine & Consolidate (krok 5)

[← Obsah](index.md)

V tomto kroku proloženou osu kontrolujete a upravujete. Každý prvek je uveden v tabulce
**Alignment Elements** (Prvky osy) pod mapou, mapa ukazuje barevně odlišené prvky spolu
s vrcholy tečnového polygonu (PI) a panel kroku vpravo obsahuje souhrn a dva nástroje pro celou
osu.

![Krok 5 s obloukem A1 vybraným v tabulce a zvýrazněným v mapě](../img/06-refine.png)

*Krok 5 s připravenou ukázkovou tratí; vybraný oblouk je v mapě zvýrazněn.*

Všechny úpravy zachovávají osu na jejím tečnovém polygonu a se spojitou tečnou C1 (bez zlomů);
úprava, která by to porušila, je odmítnuta a protokol uvede důvod. Každou úpravu lze vrátit
tlačítkem **Undo** (Zpět, Ctrl+Z) a znovu provést tlačítkem **Redo** (Znovu, Ctrl+Y). **Restore
default** (Obnovit výchozí) zahodí všechny zde provedené úpravy.

## Panel kroku

Záhlaví uvádí zvolenou úroveň, například **Refine & Consolidate: Level 3 — Lines + Spirals +
Arcs**. Pod krátkým návodem je rámeček se souhrnem: **Elements** (Prvky), **Mean deviation**
(Průměrná odchylka), **Max deviation** (Největší odchylka), **RMSE** a **C1 mismatch** (Nesoulad
C1) aktuální osy. Pod ním jsou dva rozbalovací nástroje, **Consolidate curve runs** (Sloučit sledy
oblouků) a **Batch extend spirals** (Hromadně prodloužit přechodnice), popsané na konci kapitoly,
a úplně dole tlačítka **← Back** (Zpět) a **Accept →** (Přijmout).

## Tabulka prvků

![Tabulka prvků: přímá, vstupní přechodnice, oblouk, výstupní přechodnice a tlačítka akcí](../img/06-element-table.png)

Záhlaví tabulky ukazuje **Alignment Elements** s počtem prvků a tlačítka **Show alignment**
(Zobrazit osu), **⟳ Sync** (Synchronizovat), **Merge PI range → single curve** (Sloučit rozsah PI →
jeden oblouk), **✂ Trim start** (Oříznout začátek), **✂ Trim end** (Oříznout konec) a **Pick split
point** (Zvolit bod rozdělení); pokud se všechna nevejdou, posuňte je malými šipkami na koncích.

| Sloupec | Obsah |
|---|---|
| **ID** | ID prvku, například `L1` (přímá), `S1-in` / `S1-out` (vstupní / výstupní přechodnice oblouku 1), `A1` (oblouk) |
| **Type** (Typ) | **Line** (přímá), **Spiral (entry)** (vstupní přechodnice), **Arc** (oblouk), **Spiral (exit)** (výstupní přechodnice) |
| **Station [km]** (Staničení) | staničení začátku prvku |
| **Length [m]** (Délka) | délka prvku |
| **Radius [m]** (Poloměr) | poloměr oblouku (v řádcích Arc lze upravit); v řádcích přechodnic koncový poloměr |
| **A [m]** | parametr klotoidy A přechodnice |
| **Defl [°]** (Úhel) | středový úhel (úhel odbočení) oblouku (znaménko = směr odbočení) |
| **Spiral L [m]** (Délka přechodnice) | délka přechodnice (v řádcích přechodnic lze upravit) |
| **Actions** (Akce) | tlačítka pro daný řádek (viz níže) |

Kliknutím na řádek zvýrazníte prvek v mapě; kliknutím na prvek v mapě vyberete jeho řádek.
Ctrl+kliknutí vybere více řádků nebo prvků.

### Změna poloměru nebo délky přechodnice

1. Klikněte do pole **Radius [m]** v řádku Arc, nebo do pole **Spiral L [m]** v řádku přechodnice.
2. Napište hodnotu nebo použijte šipky či kolečko myši.

Oblouk se okamžitě přepočítá a mapa jej následuje (se zapnutým **View ▸ Live preview while
editing** průběžně během změny hodnoty). Hodnoty jsou omezeny tím, co geometrie tečen dovolí.

### Akce v řádcích

V řádku **Arc** (oblouk):

| Tlačítko | Účinek |
|---|---|
| **Omit PI** (Vynechat PI) | odstraní oblouk; jeho úhel převezmou sousední oblouky. Vrchol PI zůstane v tabulce (přeškrtnutý) a lze jej vrátit tlačítkem **Restore PI** (Obnovit PI). |
| **Reset** (Výchozí) | vrátí poloměr a délku přechodnice na automaticky odhadnuté hodnoty |
| **🗑 Delete** (Smazat) | po potvrzení vrchol PI skutečně odstraní — na rozdíl od Omit se sousedé napojí přímo a nelze jej obnovit (jen pomocí Undo) |
| **− Spirals** / **+ Spirals** (− přechodnice / + přechodnice) | odstraní přechodnice oblouku (přímá–oblouk–přímá), nebo přidá symetrické přechodnice o délce přechodnice projektu |
| **Undo merge** (Zrušit sloučení) | zobrazí se u oblouku vzniklého sloučením; sloučení vrátí |

V řádku **Line** (přímá):

| Tlačítko | Účinek |
|---|---|
| **✂ Split here** (Rozdělit zde) | (přímé delší než 15 m) vloží doprostřed přímé nový vrchol PI — užitečné, když zjednodušení odstranilo skutečný oblouk |
| **Merge spirals ↔** (Sloučit přechodnice) | (přímé kratší než 30 m mezi dvěma přechodnicemi) odstraní přímou prodloužením sousedních přechodnic; přechodnice na vzdálené straně obou oblouků se prodlouží stejně, takže oba oblouky zůstanou symetrické |

### Tlačítka v záhlaví

- **Merge PI range → single curve** (také **Merge selection** v panelu nástrojů): vyberte řádky
  první a poslední tečny úseku, který zahrnuje dva nebo více oblouků (nebo na ně v mapě klikněte se
  stisknutým Ctrl), a klikněte na tlačítko. Všechny vrcholy PI mezi nimi se nahradí **jedním**
  obloukem — přechodnice–oblouk–přechodnice, nebo na úrovni 2 prostým obloukem. Obě krajní tečny
  zůstanou zachovány; novým vrcholem PI je jejich průsečík. Jsou možné i změny směru o více než
  180°. Když lze celkovou změnu směru vyložit dvojím způsobem, dialog **Which turn did you mean?**
  (Kterou změnu směru jste mysleli?) nabídne obě varianty s jejich odchylkou.
- **✂ Trim start** / **✂ Trim end**: zahodí vše před / za vybraným řádkem; osa pak začíná /
  končí v tomto bodě.
- **Pick split point**: dokud je zapnuto, každé kliknutí do mapy vloží v daném bodě vrchol PI
  (přímá pod bodem se rozdělí). Dalším kliknutím na tlačítko režim ukončíte.
- **Show alignment**: znovu vykreslí osu a značky PI (například po opětovném načtení mapy).
- **⟳ Sync**: vynutí úplné obnovení tabulky, mapy a údajů.

## Režim úprav — tažení vrcholů PI v mapě

![Režim úprav: značky PI se zámky podél oblouku; jeden vrchol PI odemčený s odznakem pro obnovení](../img/06-edit-mode.png)

*Režim úprav, přiblíženo na jeden oblouk ukázkové trati.*

Ve výchozím stavu je tečnový polygon uzamčen (všechny úpravy v tabulce přesto fungují). Chcete-li
vrcholy PI posouvat ručně:

1. Klikněte v panelu nástrojů na **Edit mode** (Režim úprav). Tečnový polygon se vykreslí tenkou
   tečkovanou čarou se značkou v každém vrcholu PI; každý vrchol PI je na začátku zamčený (🔒)
   a při najetí myší poskočí.
2. Kliknutím na odznak zámku vrchol PI odemkněte (🔓).
3. Přetáhněte vrchol PI na novou polohu. Sousední oblouky se během tažení přepočítávají.
4. Uvolněte tlačítko myši. Celé tažení je jeden krok pro vrácení a vybere se řádek posunutého
   oblouku.

- **Červený** kroužek znamená, že poloha není povolena (oblouk by se už mezi své tečny nevešel);
  po uvolnění se vrchol PI vrátí na poslední platnou polohu.
- **Jantarový** kroužek znamená, že sousední oblouk byl stísněn (poloměr pod minimem, nebo není
  místo pro přechodnici) — je to povoleno a zaznamenáno v protokolu.
- Malý odznak **↺** odemčeného vrcholu PI jej vrátí na proloženou polohu. Dalším kliknutím na
  odznak zámku se vrchol PI opět zamkne.
- Chcete-li **přidat vrchol PI**, přetáhněte malý dutý úchyt uprostřed tečny; v místě, kam jej
  pustíte, se proloží nový oblouk.
- Opuštěním a opětovným zapnutím režimu úprav se všechny vrcholy PI znovu zamknou. Mapa se během
  úprav nikdy sama neposune.

## Sloučení sledů oblouků (Consolidate curve runs)

![Nástroje Consolidate curve runs a Batch extend spirals](../img/06-consolidate-batch.png)

Prokládání někdy rozdělí jeden skutečný oblouk na několik oblouků stejného směru. Sledy spojené
krátkými přímými se slučují už během prokládání, je-li zapnuto **Auto-consolidate curve runs**
(krok 3); tento nástroj řeší širší případy.

1. Kliknutím na **Consolidate curve runs** sekci rozbalte.
2. Nastavte pravidla **Rules** (Pravidla): **Max intermediate straight:** (Největší mezilehlá
   přímá; výchozí 30 m; oblouky oddělené delší přímou zůstanou beze změny, 0 = jen oblouky, které se
   dotýkají) a **Max deviation from OSM:** (Největší odchylka od OSM; výchozí 2,00 m; sloučený
   oblouk vzdálenější od koleje z OSM se odmítne).
3. Klikněte na **🔍 Scan** (Vyhledat). Tabulka vypíše každý nalezený sled: **PIs** (vrcholy PI),
   **Curves** (oblouky), **R before → after [m]** (R před → po), **Max dev [m]** (největší odchylka)
   a **Status** (stav). Sledy v toleranci jsou zaškrtnuté; odmítnuté sledy jsou šedé a uvádějí důvod.
   Výběr řádku zvýrazní sled v mapě.
4. Zrušte zaškrtnutí u sledů, které chcete ponechat beze změny.
5. Klikněte na **✅ Apply selected** (Použít vybrané). Výsledek je jeden krok pro vrácení.

Vyhledání i použití běží na pozadí s ukazatelem průběhu a odhadem zbývajícího času.

## Hromadné prodloužení přechodnic (Batch extend spirals)

Prodlouží přechodnice všech vhodných oblouků k cílové délce, pokud jim sousední přímé a oblouky
nechávají místo; přechodnice, která už cílovou délku má nebo ji přesahuje, se nikdy nezkrátí.

1. Kliknutím na **Batch extend spirals** sekci rozbalte.
2. Nastavte **Target spiral length:** (Cílová délka přechodnice; výchozí 60 m).
3. Zvolte **Mode:** (Režim) — **Minimize deviation** (Minimalizovat odchylku; při nové délce
   přechodnice také znovu proloží poloměr každého oblouku tak, aby co nejlépe sledoval kolej z OSM)
   nebo **Keep radius** (Zachovat poloměr; mění jen délku přechodnice).
4. Volitelně zaškrtněte **Override minimum radius** (Přepsat nejmenší poloměr) a nastavte
   **Minimum radius:** (Nejmenší poloměr; výchozí 150 m) — dolní mez znovu proloženého poloměru
   v režimu **Minimize deviation**.
5. Klikněte na **▶ Extend spirals** (Prodloužit přechodnice). Po dokončení panel ohlásí, kolik
   oblouků bylo prodlouženo, omezeno geometrií nebo přeskočeno. Celá dávka je jeden krok pro
   vrácení.

## Dokončení kroku

Když je geometrie konečná, klikněte na **Accept →**. Do tohoto kroku se můžete kdykoli vrátit;
následující kroky se samy obnoví z upravené osy.

---

[← Předchozí: Konfigurace a varianty osy](05-configure-and-candidates.md) · [Obsah](index.md) · [Další: Stanice a příčné řezy →](07-stations-and-cross-section.md)
