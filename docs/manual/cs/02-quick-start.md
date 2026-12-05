# 2 Rychlý start

[← Obsah](index.md)

Tato kapitola vás provede jednou celou relací: od výběru české železniční trati až po soubor
LandXML a CSV se stanicemi, které COYPU načte. Všechny kroky používají výchozí nastavení; další
kapitoly popisují jednotlivé obrazovky podrobně.

Potřebujete připojení k internetu (data OpenStreetMap a terén ČÚZK).

> Snímky obrazovky v této příručce ukazují připravenou ukázkovou trať („Example line Alfa – Gama“,
> tři zastávky Alfa, Beta, Gama), která byla do aplikace načtena místo živého výsledku
> z OpenStreetMap, protože servery OpenStreetMap nebyly v době pořizování snímků dostupné.
> Obrazovky, tlačítka i výsledky vypadají u skutečné trati stejně.

## A. Načtení trati

1. Spusťte `Coypu-Feeder.exe`. Okno se otevře na kroku **Step 1 — Find Railway** (Krok 1 —
   Vyhledání trati).
2. V panelu vpravo klikněte na kartu **Czech Railways** (České železnice). Seznam českých tratí se
   zobrazí okamžitě (je součástí aplikace).
3. Do pole **Filter:** (Filtr) napište část čísla trati, názvu nebo koncové stanice, například
   `Kolín`.
4. Klikněte v seznamu na jednu trať, například **[014] 014 – Kolín – Ledečko**.
5. Klikněte na **Fetch selected** (Načíst vybranou). Aplikace stáhne geometrii trati a otevře
   **Step 2 — Select Section** (Krok 2 — Výběr úseku).

![Karta Czech Railways vyfiltrovaná podle „Kolín“](../img/04-czech-railways.png)

## B. Volba koleje a nastavení

6. V seznamu **Select tracks to export:** (Vyberte koleje k exportu) ponechte vybranou právě
   jednu kolej. Pokud trať přišla jako několik kolejí, které k sobě patří, vyberte je všechny
   a nejprve klikněte na **🔗 Merge selected** (Sloučit vybrané) — osa se prokládá podle jedné
   koleje.
7. Klikněte na **Next → Configure** (Další → Konfigurace).
8. Do pole **Project name:** (Název projektu) napište název osy, například `Kolín – Ledečko`.
   Ostatní hodnoty ponechte výchozí.
9. Klikněte na **Next → Candidates** (Další → Varianty).

## C. Proložení a kontrola osy

10. Počkejte, až se vyplní tři karty s výsledky v **Candidate Alignments** (Varianty osy)
    (*3/3 algorithms succeeded* — 3/3 algoritmů uspělo).
11. Na kartě **Level 3 — Lines + Spirals + Arcs** (Úroveň 3 — přímé + přechodnice + oblouky)
    klikněte na **Select This** (Vybrat tuto).
12. Otevře se **Step 5 — Refine & Consolidate** (Krok 5 — Úpravy a slučování) s tabulkou prvků pod
    mapou. Prohlédněte si údaje o odchylkách ve stavovém řádku (Δmean, RMSE, Δmax, C1) — při prvním
    průchodu můžete osu ponechat tak, jak je.
13. Klikněte na **Accept →** (Přijmout).

![Krok 4 — tři varianty osy ukázkové trati](../img/05-candidates.png)

## D. Stanice, terén a export

14. V kroku **Step 6 — Stations** (Krok 6 — Stanice) klikněte na **⚡ Auto-detect** (Automaticky
    rozpoznat). Stanice podél trati se objeví v tabulce pod mapou.
15. Volitelně klikněte na **🏛 Municipality & population** (Obec a počet obyvatel) a doplňte obce
    a počty obyvatel (podle nich se určuje, ve kterých zastávkách staví spěšný vzor Sp).
16. Klikněte na **Next →** (Další).
17. V kroku **Step 7 — Cross-Section** (Krok 7 — Příčné řezy) klikněte na **Skip →** (Přeskočit);
    analýza je volitelná.
18. V kroku **Step 8 — Vertical Profile** (Krok 8 — Niveleta) klikněte na **Sample terrain**
    (Odečíst terén) a počkejte, až stav ukáže *Sampled … points* (Odečteno … bodů). Pod mapou se
    objeví graf podélného profilu.
19. Zkontrolujte **Max gradient:** (Největší sklon) v rámečku **Profile** (Profil) a klikněte na
    **Apply / Confirm Profile →** (Použít / Potvrdit profil).
20. V kroku **Step 9 — Export** zvolte v poli **Preset:** (Předvolba) systém **S-JTSK / Krovak East
    North (EPSG:5514)** — český národní souřadnicový systém.
21. Klikněte na **Browse…** (Procházet), zvolte složku a název souboru (například
    `kolin_ledecko.xml`) a klikněte na **Save** (Uložit).
22. Klikněte na **▶ Start Export** (Spustit export). Jakmile panel ukáže **Export complete!**
    (Export dokončen), složka obsahuje `kolin_ledecko.xml` (LandXML 1.2) a — protože existují
    stanice — také `kolin_ledecko.csv` (CSV zastávek).

![Krok 9 po úspěšném exportu: ukazatel průběhu na 100 %, „Export complete!“ a exportovaná osa v mapě](../img/09-export-done.png)

## E. Uložení práce

23. Stiskněte **Ctrl+S** (**File ▸ Save project** — Soubor ▸ Uložit projekt), zvolte složku
    a klikněte na **Save**. Projekt se uloží jako soubor `.coypuf`; později jej můžete znovu otevřít
    i bez připojení k síti a pokračovat v úpravách.

## F. Předání do COYPU

Soubor LandXML obsahuje směrové vedení, potvrzenou niveletu a blok převýšení s nulovými
hodnotami 0 mm. CSV má formát zastávek COYPU; podle nápovědy samotného Feederu jej načte funkce
COYPU **Stops ▸ Import CSV** (Zastávky ▸ Import CSV).

---

[← Předchozí: Instalace](01-installation.md) · [Obsah](index.md) · [Další: Hlavní okno →](03-main-window.md)
