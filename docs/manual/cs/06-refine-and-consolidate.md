# 6 Úpravy osy (krok 5)

[← Obsah](index.md)

V tomto kroku osu kontrolujete a upravujete. Tabulka prvků stojí vedle mapy, pás dole ukazuje
křivost a odchylku podél celé trati.

![Krok Edit alignment s kruhovým obloukem vybraným v tabulce, v mapě i v pásu](../img/06-refine.png)

Každá úprava zachovává osu bez zlomů. Úprava, která by to porušila, je odmítnuta a zpráva uvede
důvod. **Undo** (Zpět, Ctrl+Z) úpravu vrátí, **Redo** (Znovu, Ctrl+Y) ji zopakuje. **Alignment ▸
Default alignment…** (Osa ▸ Výchozí osa) vrátí všechny úpravy a smaže i jejich historii.

## Tabulka prvků

| Sloupec | Obsah |
|---|---|
| **Element** (Prvek) | pořadí od začátku trati a druh: přímá, levý nebo pravý oblouk, přechodnice |
| **From [km]** (Od) | staničení začátku prvku |
| **L [m]** | délka |
| **R [m]** | poloměr kruhového oblouku, lze upravit |
| **Lt [m]** | délka přechodnice, lze upravit |
| **α [°]** | úhel, o který oblouk mění směr |
| **Δ [m]** | největší vzdálenost od koleje z OSM |
| **State** (Stav) | **To check** (Ke kontrole), když vzdálenost překročí mez z kroku 3 |

Kliknutí vybere prvek v tabulce, v mapě i v pásu. Ctrl+kliknutí jich vybere více. Nápověda řádku
ukazuje parametr A a číslo vrcholu.

Nad tabulkou je pole pro hledání podle km, druhu nebo čísla a tři filtry: **All** (Vše), **Curves**
(Oblouky) a **To check** (Ke kontrole).

### Změna poloměru nebo délky přechodnice

1. Vyberte řádek kruhového oblouku nebo přechodnice.
2. Klikněte do pole ve sloupci **R [m]** nebo **Lt [m]**, napište hodnotu nebo použijte šipky.

Mapa změnu ihned sleduje. Hodnota je omezena tím, co dovolí přímé vedle oblouku.

### Příkazy vybraného prvku

Pod tabulkou stojí příkazy, které mají pro vybraný prvek smysl.

| Příkaz | Pro | Co dělá |
|---|---|---|
| **Omit** (Vynechat) | oblouk | oblouk vynechá, jeho úhel převezmou sousední oblouky. Vrchol se přesune na konec tabulky, odkud jej vrátí **Restore** (Vrátit). |
| **Default values** (Výchozí hodnoty) | oblouk | vrátí poloměr a délku přechodnice na odhadnuté hodnoty |
| **No transition curves**, **With transition curves** (Bez přechodnic, S přechodnicemi) | oblouk | odebere přechodnice, nebo je přidá na obou stranách ve výchozí délce |
| **Delete…** (Smazat) | oblouk | po dotazu vrchol natrvalo odstraní. Vrátí jej jen Zpět. |
| **Insert vertex** (Vložit vrchol) | přímá delší než 15 m | vloží doprostřed vrchol, pro skutečný oblouk, který první proložení vynechalo |
| **Join curves** (Spojit oblouky) | přímá kratší než 30 m mezi dvěma přechodnicemi | odstraní přímou tím, že prodlouží přechodnice obou oblouků na obou stranách, takže oblouky zůstanou souměrné |

### Příkazy na pásu karet

- **Merge curves** (Sloučit oblouky) nahradí několik oblouků jedním. Vyberte první a poslední
  přímou úseku a klikněte na příkaz. Obě přímé zůstanou, nový vrchol je jejich průsečík. Možné jsou
  i změny směru o více než 180°. Lze-li oblouky číst jako změnu směru na jednu i na druhou stranu,
  okno **Which turn did you mean?** (Kterou změnu směru máte na mysli?) ukáže obě i s odchylkou.
- **Undo merge** (Zrušit sloučení) zruší sloučení vybraného oblouku.
- **Insert vertex** (Vložit vrchol) vloží vrchol tam, kam kliknete v mapě. Zůstane zapnutý pro další
  body, dalším stisknutím jej vypnete.
- **Trim before** a **Trim after** (Oříznout před, Oříznout za) po dotazu vynechají vše před
  vybraným prvkem nebo za ním.

## Režim úprav: posun vrcholů v mapě

![Režim úprav: tečnový polygon se zamčenými vrcholy a úchyty na přímých](../img/06-edit-mode.png)

Běžně jsou vrcholy zamčené a upravujete v tabulce. Chcete-li je posouvat ručně:

1. Klikněte na **Alignment ▸ Edit mode** (Osa ▸ Režim úprav). Tečnový polygon se zobrazí tenkou
   čarou. Každý vrchol je zamčený a při najetí myši poskočí.
2. Kliknutím na zámek vrchol odemkněte.
3. Přetáhněte jej. Sousední oblouky se během tažení přepočítávají.
4. Uvolněte myš. Celý posun je jeden krok pro Zpět.

- **Červený** kroužek znamená, že by se některý oblouk už nevešel. Po uvolnění myši se vrchol vrátí
  na poslední platné místo a zpráva uvede důvod.
- **Oranžový** kroužek znamená, že sousední oblouk je stísněný: poloměr je pod nejmenším poloměrem,
  nebo není místo pro přechodnici. To je dovoleno.
- Malá kruhová šipka u odemčeného vrcholu jej vrátí na proložené místo. Dalším kliknutím na zámek
  vrchol zamknete.
- **Nový vrchol** přidáte tažením malého úchytu uprostřed přímé.
- Po opuštění režimu úprav se všechny vrcholy zase zamknou.

## Sledy oblouků

![Okno Curve runs se sledy nalezenými na trati 092](../img/06-curve-runs.png)

První proložení někdy rozdělí jeden skutečný oblouk na několik oblouků stejného směru. Většina
takových sledů je už sloučena, je-li v kroku 3 zapnuto **Merge curve runs**. Zbytek řeší toto okno.

1. Klikněte na **Alignment ▸ Curve runs…** (Osa ▸ Sledy oblouků).
2. Nastavte **Longest straight between:** (Nejdelší přímá mezi oblouky, 30 m; oblouky s delší přímou
   zůstanou beze změny, 0 = jen oblouky, které se dotýkají) a **Largest deviation:** (Největší
   odchylka od koleje z OSM, 2,00 m).
3. Klikněte na **Find runs** (Najít sledy). Tabulka uvádí vrcholy, počet oblouků, poloměry před a po
   a odchylku nového oblouku. Sledy v mezích jsou zaškrtnuté, ostatní jsou šedé a uvádějí důvod.
4. Zrušte zaškrtnutí u sledů, které chcete ponechat.
5. Klikněte na **Merge selected** (Sloučit vybrané). Výsledek je jeden krok pro Zpět.

## Přechodnice

![Okno Transition curves](../img/06-transition-curves.png)

Prodlouží přechodnice celé osy všude, kde jim přímé vedle nich nechávají místo. Žádná přechodnice
se nezkrátí.

1. Klikněte na **Alignment ▸ Transition curves…** (Osa ▸ Přechodnice).
2. Nastavte **Target transition length:** (Cílová délka přechodnice, 60 m).
3. Zvolte **Mode:** (Způsob). **Minimise deviation** (Nejmenší odchylka) hledá také poloměr každého
   oblouku, který nejlépe sleduje kolej z OSM. **Keep radius** (Zachovat poloměr) mění jen
   přechodnice.
4. Pokud potřebujete, zaškrtněte **Override minimum radius** (Vlastní nejmenší poloměr) a pro první
   způsob nastavte **Minimum radius:** (Nejmenší poloměr).
5. Klikněte na **Extend transition curves** (Prodloužit přechodnice). Okno pak uvede, kolik oblouků
   bylo prodlouženo, omezeno nebo přeskočeno. Celá změna je jeden krok pro Zpět.

## Dokončení kroku

Klikněte na **Accept alignment** (Přijmout osu). Kdykoli se můžete vrátit, další kroky převezmou
upravenou osu.

---

[← Předchozí: Hodnoty a varianty osy](05-configure-and-candidates.md) · [Obsah](index.md) · [Další: Stanice a příčné řezy →](07-stations-and-cross-section.md)
