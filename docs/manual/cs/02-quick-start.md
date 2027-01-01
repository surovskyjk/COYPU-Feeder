# 2 Rychlý start

[← Obsah](index.md)

Tato kapitola vás provede jednou celou prací: od výběru české železniční trati až po soubor
LandXML a CSV se stanicemi, které načte COYPU Speed. Všechny kroky používají výchozí hodnoty,
další kapitoly popisují jednotlivé obrazovky podrobně.

Potřebujete připojení k internetu (data OpenStreetMap a terén ČÚZK).

> Obrázky v této příručce ukazují skutečnou trať 092 Neratovice – Kralupy nad Vltavou, načtenou
> z OpenStreetMap 31. prosince 2026, s terénem ČÚZK DMR 5G. Vaše čísla se mohou trochu lišit, pokud
> trať mezitím někdo upravil.

## A. Načtení trati

1. Spusťte `Coypu-Feeder.exe`. Okno se otevře na kroku **Find line** (Najít trať).
2. V panelu vpravo klikněte na kartu **Czech lines** (České tratě). Seznam se zobrazí okamžitě, je
   součástí aplikace.
3. Do pole **Filter:** napište část čísla trati, názvu nebo koncové stanice, například
   `Neratovice`.
4. Klikněte na trať **[092] 092 – Neratovice – Kralupy nad Vltavou**.
5. Klikněte na **Fetch selected** (Načíst vybranou). Aplikace stáhne geometrii trati a otevře krok
   **Select section** (Vybrat úsek).

![Karta Czech lines vyfiltrovaná podle „Neratovice“](../img/04-czech-railways.png)

## B. Volba koleje a hodnot

6. Ponechte v seznamu vybranou právě jednu kolej. Pokud trať přišla jako několik kolejí, které
   k sobě patří, vyberte je všechny a nejprve klikněte na pásu karet na **Join tracks** (Spojit
   koleje). Osa se prokládá jednou kolejí.
7. Klikněte na **Use selected tracks** (Použít vybrané koleje).
8. Do pole **Project name:** (Název projektu) napište název, například `Neratovice – Kralupy`.
   Ostatní hodnoty ponechte.
9. Klikněte na **Calculate candidates** (Spočítat varianty).

## C. Proložení a kontrola osy

10. Počkejte, až panel ohlásí *3 of 3 levels are ready.* (Hotové jsou 3 úrovně ze 3.)
11. U varianty **Level 3 — With transition curves** (Úroveň 3 — s přechodnicemi) klikněte na
    **Select** (Vybrat).
12. Otevře se krok **Edit alignment** (Upravit osu) s tabulkou prvků vedle mapy. Prvky, které leží
    od koleje z OSM dál, než dovoluje mez, jsou označeny **To check** (Ke kontrole). Při prvním
    průchodu můžete osu ponechat tak, jak je.
13. Klikněte na **Accept alignment** (Přijmout osu).

![Tři varianty osy trati 092](../img/05-candidates.png)

## D. Stanice, terén a export

14. V kroku **Stations** (Stanice) klikněte na **Auto-detect** (Najít automaticky). Stanice podél
    trati se objeví v tabulce pod mapou.
15. Pokud chcete, klikněte na **Municipality and population** (Obec a počet obyvatel). Podle počtu
    obyvatel se určuje, kde zastavuje spěšný vzor Sp.
16. Klikněte na **Confirm stations** (Potvrdit stanice).
17. V kroku **Cross-sections** (Příčné řezy) klikněte na **Skip** (Přeskočit). Analýza je
    volitelná.
18. V kroku **Vertical alignment** (Niveleta) klikněte na **Sample terrain** (Odečíst terén)
    a počkejte na hlášení *Sampled … points.* (Odečteno … bodů.) Pod mapou se objeví podélný
    profil.
19. Zkontrolujte **Largest gradient:** (Největší sklon) a klikněte na **Confirm profile**
    (Potvrdit niveletu).
20. V kroku **Export** zvolte v poli **Preset:** (Předvolba) systém **S-JTSK / Krovak East North
    (EPSG:5514)**, český národní souřadnicový systém.
21. Klikněte na **Browse…** (Procházet), zvolte složku a název souboru, například `092.xml`,
    a klikněte na **Save** (Uložit).
22. Klikněte na **Export**. Jakmile panel ohlásí **Export finished.** (Export je hotový.), složka
    obsahuje `092.xml` (LandXML 1.2) a, protože existují stanice, také `092.csv` (seznam zastávek).

![Po exportu: osa v mapě a hotový krok v postupu](../img/09-export-done.png)

## E. Uložení práce

23. Stiskněte **Ctrl+S** (**Project ▸ Save**, Projekt ▸ Uložit), zvolte složku a klikněte na
    **Save**. Projekt se uloží jako soubor `.coypuf`. Později jej můžete otevřít i bez připojení
    k síti a pokračovat v úpravách.

## F. Předání do COYPU Speed

Soubor LandXML obsahuje směrové vedení, potvrzenou niveletu a blok převýšení s hodnotami 0 mm. CSV
má formát seznamu zastávek v COYPU Speed.

---

[← Předchozí: Instalace](01-installation.md) · [Obsah](index.md) · [Další: Hlavní okno →](03-main-window.md)
