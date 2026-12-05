# 8 Niveleta — Vertical Profile (krok 8)

[← Obsah](index.md)

V tomto kroku se odečte terén podél proložené osy a vyhladí se do nivelety složené z úseků
konstantního sklonu s parabolickými zakružovacími oblouky, při pevně omezeném největším sklonu.
Protože se body odečítají podél *proložené* osy, mají `<Profile>` v LandXML a směrové vedení
společnou osu staničení. Místo tabulky prvků se pod mapou zobrazí graf podélného profilu.

![Krok 8 — odečtený terén (tenká čára) a niveleta (silná čára) ukázkové trati; myš je nad grafem a odpovídající bod je vyznačen v mapě](../img/08-vertical.png)

*Krok 8 s připravenou ukázkovou tratí (terén z ČÚZK DMR 5G). Údaje v horní části grafu patří
k poloze myši; modrá tečka v mapě označuje totéž staničení.*

## Odečet terénu

| Ovládací prvek | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Elevation source:** (Zdroj výšek) | z kroku 3 (**ČÚZK DMR 5G (CZ, ~0.2 m accuracy)**) | nebo **OpenTopoData (EU-DEM/SRTM, ~25–30 m)** | ČÚZK DMR 5G je český národní lidarový model terénu; body mimo jeho pokrytí se doplní z OpenTopoData |
| **Sample interval:** (Interval odečtu) | z kroku 3 (20,0 m) | 5–200 m | vzdálenost mezi body odečtu; menší hodnota je věrnější, ale vyžaduje úměrně více dotazů |

1. Zvolte zdroj a interval.
2. Klikněte na **Sample terrain** (Odečíst terén). Ukazatel průběhu ukazuje zbývající čas.
3. Počkejte na hlášení *Sampled N points.* (Odečteno N bodů.) Pokud pro některé body chyběla data
   terénu, hlášení uvede i jejich počet; mezery se překlenou.

## Vyhlazení

Niveleta se přepočítá okamžitě při každé změně hodnoty.

| Ovládací prvek | Výchozí hodnota | Rozsah | Význam |
|---|---|---|---|
| **Algorithm:** (Algoritmus) | **Gradient-constrained (PVI)** (s omezením sklonu) | nebo **Moving window filter** (klouzavé okno) | *Gradient-constrained* zjednoduší terén přímo na lomy nivelety (PVI). *Moving window* nejprve odfiltruje drobné výkyvy terénu a teprve pak zjednodušuje. Obě metody poté vynutí omezení sklonu. |
| **Max gradient:** (Největší sklon) | 15,0 ‰ | 0,5–40 ‰ | pevná mez sklonu. Kde je terén strmější, niveleta od terénu odejde (zářez nebo násyp), místo aby mez překročila. |
| **Δz tolerance:** (Tolerance Δz) | 0,50 m | 0,05–5 m | niveleta zůstává v této výšce od terénu ještě před uplatněním omezení sklonu; větší hodnota ⇒ méně lomů nivelety |
| **Window:** (Okno) | 150 m | 50–300 m | délka okna filtru (jen Moving window) |
| **Polynomial order:** (Stupeň polynomu) | 2 | 0–4 | 0 = prostý klouzavý průměr, 1–4 = filtr Savitzky-Golay (jen Moving window) |
| **Insert vertical curves (ParaCurve)** (Vložit zakružovací oblouky) | zapnuto | — | parabolický zakružovací oblouk v každém vnitřním lomu nivelety; bez nich je exportovaná niveleta lomená čára se zlomy |
| **Curve length:** (Délka oblouku) | z kroku 3 (100 m) | 20–2000 m | jmenovitá délka zakružovacího oblouku; tam, kde jsou sousední úseky příliš krátké, se automaticky zkrátí |

## Přímá propojení (tunely / mosty)

Uvnitř rozsahu přímého propojení se terén nahradí přímkou mezi výškami na jeho dvou koncích a konce
se stanou pevnými lomy nivelety, které žádné vyhlazení neodstraní. Použijte je pro tunely
a viadukty, kde terén neodpovídá výšce koleje.

![Přímé propojení mezi km 2,715 a 2,942 v grafu podélného profilu a v tabulce](../img/08-direct-connection.png)

*Rozsah přidaný tlačítkem **＋ Add range** (Přidat rozsah) je v grafu zvýrazněn a uveden
v tabulce.*

Přidání rozsahu zadáním hodnot:

1. Klikněte na **＋ Add range**. Přidá se krátký rozsah uprostřed trati.
2. V tabulce upravte **Start [km]** (Začátek) a **End [km]** (Konec), případně i **Label**
   (Popisek).

Přidání rozsahu v grafu:

1. Klikněte na **📍 Pick on profile** (Vybrat v profilu).
2. Táhněte myší přes graf podélného profilu od začátku ke konci rozsahu.

**✕** v řádku rozsah smaže.

## Graf podélného profilu

Graf ukazuje odečtený terén (tenká čára), niveletu (silná čára) a přímá propojení (zvýrazněná).
Staničení je v km, výška v metrech.

- **Kolečko myši** mění přiblížení, **tažení** posouvá, **poklepání** obnoví výchozí zobrazení.
- Při pohybu myši se zobrazuje staničení, výška terénu a nivelety a sklon nivelety v ‰.
- Graf je propojen s mapou: modrá tečka v mapě označuje staničení pod myší a pohyb myši podél osy
  v mapě posouvá zaměřovací kříž v grafu.

## Výsledky a potvrzení

Rámeček **Profile** (Profil) ukazuje:

- **Max gradient:** (Největší sklon) — nejstrmější dosažený sklon nivelety spolu s mezí,
- **Min / max elevation:** (Nejmenší / největší výška),
- **Max cut / fill:** (Největší zářez / násyp) — největší vzdálenost nivelety pod / nad terénem,
- **PVIs / samples:** (Lomy nivelety / body odečtu) — počet lomů nivelety a bodů odečtu terénu
  (a bodů bez dat).

Kliknutím na **Apply / Confirm Profile →** (Použít / Potvrdit profil) předáte niveletu exportu.
Otevře se krok 9.

Pokud po odečtu změníte směrové vedení, krok upozorní *⚠ The alignment changed after sampling —
re-sample terrain for an exact profile.* (Osa se po odečtu změnila — pro přesnou niveletu odečtěte
terén znovu.) Staré body odečtu zůstanou zachovány, dokud znovu nekliknete na **Sample terrain**.

Krok 9 vždy použije aktuální niveletu z tohoto kroku — i tehdy, když jej otevřete z bočního panelu
bez kliknutí na **Apply / Confirm Profile →**. Jen když nebyl terén odečten vůbec, odečte jej export
sám, a to podél původní koleje z OSM místo proložené osy a jednodušším proložením bez omezení
sklonu (viz [kapitola 9](09-export.md)).

---

[← Předchozí: Stanice a příčné řezy](07-stations-and-cross-section.md) · [Obsah](index.md) · [Další: Export →](09-export.md)
