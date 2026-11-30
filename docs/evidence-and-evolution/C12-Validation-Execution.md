# C12 — Validation execution (method A)

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [C11 validation plan](C11-Validation-Plan.md) · [C02 operations and requirements](../intent-and-change/C02-Operations-and-Requirements.md) · **Status:** snapshot @ C12 (`85b72b9`)

Záznam skutečně provedené validace metodou A (pozorované uživatelské úlohy) z [C11 plánu](C11-Validation-Plan.md#a--pozorované-uživatelské-úlohy).
Plány metod B–D zůstávají v C11 připravené, ale v C12 se neprovádějí.

## Summary

| Úloha | Výsledek | Jednou větou |
|---|---|---|
| **A1** — zajistit sedadla | `PASS` | Účastník bez pomoci vytvořil a potvrdil rezervaci; readback je `CONFIRMED` se správnými sedadly. |
| **A2** — vrátit se k rozpracované rezervaci | `FAIL` | UI nemá stránku „moje rezervace“, takže se účastník k rozpracované `DRAFT` nemohl vrátit. Návrat na výběr sedadel ji tiše zrušil. |

## Method and question

| Položka | Záznam |
|---|---|
| **Zvolená metoda** | A — Pozorované uživatelské úlohy (A1 zajistit sedadla, A2 vrátit se k výběru) |
| **Validační otázka** | Dokáže účastník bez technické nápovědy vytvořit a potvrdit rezervaci a správně vyhodnotit, zda nedokončený výběr ještě platí? |
| **Zdůvodnění výběru** | Obě úlohy vedou celé přes webové UI, takže účastník pracuje s reálným produktem bez zásahu týmu. A1 ověřuje hlavní cíl uživatele: `OP-03 (Confirm Reservation)`. A2 ověřuje funkci deklarovanou jako hotovou: návrat na výběr sedadel ruší jen vlastní `DRAFT` (AC-04). Metody C2 a D by vyžadovaly ruční volání `cancel_reservation`, protože zrušení v UI chybí. |
| **Připravený protokol** | [C11 — A, participant card a internal protocol](C11-Validation-Plan.md#a--pozorované-uživatelské-úlohy) |

## Protocol amendments

**Odchylka zjištěná při provedení:** C11 předpokládal, že tým pro A2 připraví nezávislou `DRAFT`. V relaci si účastník `DRAFT` vytvořil sám přes UI na jiném představení (Lakomec), protože testovací účet začínal bez rezervací. Úloha A2 tedy začala z `DRAFT`, kterou účastník založil, ne z předem připravené.

## Execution

| Položka | Záznam |
|---|---|
| **Datum a čas** | 30. 11. 2026 |
| **Testovaný commit** | `85b72b92aecf5a32d92860c5654577014c58bec1` |
| **Účastník** | Spolubydlící, mimo tým, aplikaci dosud neznal |
| **Role** | Proxy návštěvníka divadla; nejde o reálného zákazníka |
| **Souhlas** | Ano, ústně. Žádné další osobní údaje se neukládají. |
| **Prostředí** | Lokální Django instance, `http://127.0.0.1:8000/`, Ubuntu / Firefox, SQLite |
| **Testovací účet** | Nově zaregistrovaný účet `Davos` |
| **Představení A1** | `Performance` 4 — Hamlet, 2. 12. 2026 19:00 SEČ |
| **Představení A2** | `Performance` 6 — Lakomec, 5. 12. 2026 19:00 SEČ |
| **Výchozí stav** | Nový účet bez rezervací; zvolená sedadla volná |
| **Pozorovatel / zapisovatel** | Jan Filák |
| **Podklady pro účastníka** | Pouze participant card A1/A2 z C11 a běžná nápověda aplikace |

### Pre-session checklist

- [x] Commit zapsán výše a potvrzen v `app.log`
- [x] Testovací účet vytvořen, bez starých rezervací
- [x] Představení alespoň 24 h dopředu
- [x] Souhlas účastníka získán
- [ ] Pro A2 připravena nezávislá `DRAFT` — neprovedeno, viz Protocol amendments

## Results

### Observation form

| Úloha | Čas | Pozorované kroky | Chyby / zaváhání | Pomoc | Skutečný readback | Výsledek |
|---|---|---|---|---|---|---|
| A1 | 2 min | Registrace → seznam představení → Hamlet → „Vybrat sedadla“ → 2 sedadla → kontaktní údaje → souhrn → „Potvrdit rezervaci“ → stránka potvrzení | 0 | Žádná | Rezervace 18, vlastník `Davos`, `Performance` 4, sedadla řada 2 / 5 a 6 (aktivní), stav `CONFIRMED` | `PASS` |
| A2 | 3 min | Vytvoření `DRAFT` na Lakomci → snaha vrátit se k rozpracované rezervaci → hledání v UI bez úspěchu → opakovaný vstup na výběr sedadel a nový výběr | Nenašel cestu zpět k rozpracované rezervaci | Běžná nápověda aplikace nestačila; tým neprozradil cestu ani stav | Rezervace 19–22 (`Performance` 6), všechny `CANCELLED`, žádné sedadlo aktivně blokované | `FAIL` |

**Kritérium úspěchu (z C11, beze změny):**

- **A1:** rezervace patří účtu, sedadla odpovídají výběru a readback je `CONFIRMED`. Splněno.
- **A2:** vlastní `DRAFT` je po GET výběru sedadel `CANCELLED` a sedadla nejsou aktivně blokovaná. Technicky splněno (rezervace 19–22). Uživatelská část úlohy, vrátit se a správně vyhodnotit, zda výběr platí, splněna nebyla.

Výrok účastníka je jen uživatelské přesvědčení. Výsledek určuje readback.

### Belief vs. actual state

| Úloha | Co si účastník myslel | Skutečný stav | Shoda? |
|---|---|---|---|
| A1 | Rezervace je hotová | `CONFIRMED`, rezervace 18, sedadla 2/5 a 2/6 | Ano |
| A2 | Očekával, že se k rozpracované rezervaci dá vrátit a pokračovat v ní | UI žádnou cestu zpět nenabízí. Každý návrat na výběr sedadel předchozí `DRAFT` zrušil (`CANCELLED`) a uvolnil sedadla, aniž to UI účastníkovi oznámilo. | Ne |

### Readback evidence

Readback přes Django ORM po relaci (`python src\rezervace_divadlo\manage.py shell`), časy v UTC:

```text
18 Davos performance 4 Hamlet 2026-12-02T18:00:00+00:00 CONFIRMED created 2026-11-30T11:11:59+00:00 hold_until None
   seat row 2 number 5 active True
   seat row 2 number 6 active True
```

```text
19 Davos performance 6 Lakomec 2026-12-05T18:00:00+00:00 CANCELLED created 2026-11-30T11:14:05+00:00 hold_until None
   seat row 3 number 4..7 active False
20 Davos performance 6 Lakomec 2026-12-05T18:00:00+00:00 CANCELLED created 2026-11-30T11:14:42+00:00 hold_until None
   seat row 3 number 4..7 active False
21 Davos performance 6 Lakomec 2026-12-05T18:00:00+00:00 CANCELLED created 2026-11-30T11:16:41+00:00 hold_until None
   seat row 2 number 4..7 active False
22 Davos performance 6 Lakomec 2026-12-05T18:00:00+00:00 CANCELLED created 2026-11-30T11:16:52+00:00 hold_until None
   seat row 2 number 4..7 active False
```

**Interpretace A2:** čtyři `DRAFT` během tří minut, každá zrušená stavem `CANCELLED`. Stav `CANCELLED` u `DRAFT` nastavuje jen `release_draft_reservations`, tedy GET výběru sedadel. Vypršení držení by dalo `EXPIRED`. Účastník se tedy opakovaně vracel na výběr sedadel a každým návratem nevědomky zrušil svou předchozí rezervaci. Přesné pořadí kliknutí log nezaznamenává (view nelogují GET požadavky).

## Findings

| # | Zjištění | Typ | Podporuje / zpochybňuje |
|---|---|---|---|
| 1 | Hlavní cesta výběr → kontaktní údaje → souhrn → potvrzení je pro nového uživatele srozumitelná; dokončena za 2 min bez pomoci a bez chyb. | Funguje | Podporuje REQ-01 / `OP-01 (Create Reservation)` a REQ-03 / `OP-03 (Confirm Reservation)` |
| 2 | Návrat na výběr sedadel spolehlivě ruší vlastní `DRAFT` a uvolňuje sedadla. | Funguje (technicky) | Podporuje AC-04 (návrat ruší jen vlastní hold) |
| 3 | UI nemá přehled „moje rezervace“. Uživatel se k rozpracované ani potvrzené rezervaci nedostane zpět, jakmile opustí stránku procesu. | Chybějící funkce UI | Zpochybňuje, že je `DRAFT` pro uživatele pochopitelný stav |
| 4 | Zrušení `DRAFT` při návratu proběhne tiše. Uživatel nedostane zprávu, že předchozí výběr přestal platit. | Informační problém | Zpochybňuje srozumitelnost AC-04 pro uživatele, ne jeho technickou správnost |

## Decision

| # | Rozhodnutí | Proč |
|---|---|---|
| 1 | **Ponechat** hlavní rezervační flow beze změny. | A1 proběhla bez chyb a bez pomoci; readback potvrdil `CONFIRMED`. |
| 2 | **Změnit:** přidat stránku „Moje rezervace“ (seznam rezervací přihlášeného uživatele se stavem a odkazem na pokračování u `DRAFT`). | Bez ní nelze A2 splnit čistě přes UI. Stejná stránka je přirozené místo pro budoucí zrušení potvrzené rezervace (C2). |
| 3 | **Změnit:** při návratu na výběr sedadel zobrazit zprávu, že předchozí nepotvrzený výběr byl uvolněn. | Účastník o zrušení nevěděl; očekávání a skutečný stav se rozešly. |
| 4 | **Dále ověřit:** po úpravách zopakovat A2 s jiným účastníkem a s předem připravenou `DRAFT` podle C11. | Tato relace se od protokolu C11 odchýlila a měla jen jednoho účastníka. |

Změny 2 a 3 nejsou v testovaném commitu `85b72b9` implementované. Pokud se aplikace po relaci změní, testovaná verze zůstává `85b72b9` a změny po něm jsou `NOT VERIFIED` touto studií.

## Limitations

- Jeden proxy účastník (P1), nikoli reprezentativní vzorek návštěvníků divadla.
- Lokální instance s testovacími daty; neříká nic o produkčním provozu ani zátěži.
- Pozorování ukazuje překážky jedné konkrétní práce, ne úspěšnost všech budoucích uživatelů.
- Metoda A neověřuje zrušení potvrzené rezervace (C2) ani schvalovací větev `PENDING_APPROVAL` (více než 10 sedadel).
- Doslovné výroky účastníka nebyly zapsány; přesvědčení účastníka je doloženo jen poznámkami zapisovatele.
- A2 začala z `DRAFT` vytvořené účastníkem, ne z předem připravené (odchylka od C11).
