# C11 — Validation plan

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [C10 operations and logs](C10-Operations-and-Logs.md) · [C02 operations and requirements](../intent-and-change/C02-Operations-and-Requirements.md) · [C12 validation execution](C12-Validation-Execution.md) · **Status:** snapshot @ C11 (`12c49cb`)

## Společný základ

| Položka | Návrh pro C11/C12 |
|---|---|
| **Tým / repozitář** | HAH, [jn-flk/SWI](https://github.com/jn-flk/SWI) |
| **Verze / commit** | Příprava ověřuje předcházející merge z C10: commit `1a4d5df58b673b6f17d615fadf34f23b2eb830dc`. Finální commit návrhu zaznamenat před C12. |
| **Produkt a běh** | Django divadelní rezervační aplikace. Z kořene repozitáře: `python src\rezervace_divadlo\manage.py migrate --noinput`, `python src\rezervace_divadlo\manage.py seed_demo`, `python src\rezervace_divadlo\manage.py runserver`. UI běží na `http://127.0.0`. |
| **Cílová role a skutečný účel** | Návštěvník divadla vybírá sedadlo nebo sedadla pro konkrétní nadcházející představení a chce bezpečně zajistit nebo zrušit rezervační záměr. |
| **Podporované rozhraní** | Webové UI podporuje výběr sedadel, kontaktní údaje, potvrzení a odpočet držení. V reálném kódu je zobrazení stavu a seznamu rezervací omezené; potvrzenou rezervaci nelze z tohoto UI zrušit. Operace `cancel_reservation` existuje jako servisní rozhraní, ale není napojena na view nebo HTTP URL. |
| **Běžná dokumentace** | Stránky aplikace, nápověda pod sedadlovou mapou a dokumentace repozitáře. Účastník nedostane interní stavovou dokumentaci ani očekávaný stav. |
| **Prostředí a přístupy** | Lokální Django instance, účet zaregistrovaný před studií nebo účet `demo` / `demo`. Každá metoda používá samostatná testovací data nebo dojde k resetu předem. |
| **Testovací data** | `seed_demo` vytvoří sál, sedadla, hry Hamlet a Lakomec a nadcházející termíny. Při přípravě se záznamem vybere první `Performance` alespoň 24 hodin dopředu a uloží jeho ID, začátek a volná sedadla. |
| **Nezávislý readback** | Django admin `/admin/` zobrazí rezervaci a její stav pouze ke kontrole. Tým si ověřuje ID, vlastníka, představení, sedadla a stav přímo přes Django ORM nebo admin. Pouhá stránka `Rezervace je potvrzena` není oracle. |
| **Reset** | Před relací vytvořit nový testovací účet a odstranit rezervace tohoto účtu spolu s vazbami `ReservationSeat`. Katalog her, představení a sedadel ponechat. Po relaci záznamy testovacího účtu odstranit. `seed_demo` je idempotentní, ale samo nezruší staré rezervace účtu. |
| **Proxy účastník** | Student z jiného týmu může být proxy návštěvníka divadla. Výsledek nelze zobecnit na všechny návštěvníky ani na reálného zákazníka. |

## A — Pozorované uživatelské úlohy

**Validační otázka:** Dokáže účastník bez technické nápovědy vytvořit a potvrdit rezervaci a správně vyhodnotit dokončení, rozlišení držení a zrušení?

### Participant card — předat účastníkovi

**Úloha A1 — zajistit sedadla:** Přihlaste se do divadelní aplikace. Vyberte nadcházející představení a zajistěte jedno až deset sedadel pro sebe. Dokončete celý běžný postup a řekněte, až budete přesvědčeni, že je rezervace hotová.

**Úloha A2 — vrátit se k výběru:** Máte rozpracovanou rezervaci (ještě jste ji nepotvrdili). Vraťte se k výběru sedadel pro stejné představení a poté sdělte, zda se váš nedokončený výběr ještě počítá jako rezervace.

Účastník může použít běžnou nápovědu. Nebude mu sděleno, že se má proklikat konkrétní obrazovkou ani očekávaný stav.

### Internal protocol — nepředávat

| Bod | Předem daná příprava |
|---|---|
| **Start A1** | Nový účet; Performance alespoň 24 hodin dopředu; všechna sedadla v testu jsou volná. Vybrat 1–10 sedadel, aby šlo o přímé `CONFIRMED`, nikoli schvalovací větev. |
| **Start A2** | Nezávislá `DRAFT` pro jedno sedadlo stejného termínu. Účastník musí použít normální cestu zpět na výběr sedadel. |
| **Úspěch A1** | Úkol je splněn pouze pokud ID rezervace patří účtu, sedadla odpovídají výběru a readback je `CONFIRMED`. Účastníkova věta o dokončení je pouze uživatelský výrok. |
| **Úspěch A2** | Vlastní `DRAFT` byla přes GET výběru sedadel zrušena a sedadla se uvolnila; rezervace je `CANCELLED`. Ověří se přes ORM/admin. |
| **Pozorování** | Záznam akcí, zastavení, chybných očekávání, čas, použitá nápověda a přesná slova účastníka o dokončení. |
| **Pravidlo pomoci** | Běžné vysvětlení textu obrazovky je povoleno a zaznamená se jako pomoc. Tým neprozradí tlačítko, stav nebo databázový stav. |
| **Oracle** | Po A1 načíst rezervaci podle ID a ověřit vlastnictví, Performance, sedadla a stav. Po A2 načíst původní rezervaci a dostupnost sedadla. |
| **Limity** | Metoda ukazuje obtížnost jedné práce; nerozhodne o úspěšnosti všech uživatelů ani o příčině každého zaváhání. |

### Observation form — vyplnit až po C12

| Úloha | Čas / pozorované kroky | Chyby | Pomoc | Uživatelský výrok | Skutečný readback | Interpretace |
|---|---|---:|---|---|---|---|
| A1 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| A2 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |

## B — Strukturovaný rozhovor a použití

**Validační otázka:** Jak účastník rozumí termínům `DRAFT`, `CONFIRMED`, `PENDING_APPROVAL` a `CANCELLED` a odpovídá to tomu, co UI skutečně vysvětluje?

### Five open-ended questions

1. Jak poznáte, že jste u divadelní rezervace skutečně dosáhli konečného výsledku?
2. Které informace byste očekávali vidět mezi výběrem sedadla a dokončenou rezervací?
3. Co pro vás znamená, že rezervace může čekat na schválení?
4. Co byste chtěli vědět po zrušení nebo uvolnění rezervovaného sedadla?
5. Ve kterém okamžiku byste přestali pokračovat, a co byste potřebovali vědět před opuštěním stránky?

### Practical probe

Účastník vytvoří jednu `DRAFT` rezervaci pro libovolné volné sedadlo, otevře souhrn a nejprve sám řekne, zda podle něj rezervace platí. Poté ji potvrzením dokončí a rozdíl mezi stavem před a po potvrzení popíše vlastními slovy.

### Recording and interpretation

Ke každé otázce uložit krátký doslovný výrok a vedle něj stručnou poznámku o očekávání. Samostatně uložit pozorovaný průchod a readback ID, sedadel a stavu. Odpověď účastníka neautomaticky znamená, že aplikace je funkční nebo funkčně správná.

**Oracle:** Readback přes Django ORM/admin porovná očekávání účastníka se skutečností. Rozdíl se zaznamená jako uživatelský nebo informační problém, nikoli jako důkaz vady bez reprodukovatelného technického stavu.

**Co metoda neprokáže:** Technickou správnost, reprezentativnost většiny návštěvníků ani funkčnost bez odpovědi účastníka.

## C — Scénářové akceptační posouzení

**Validační otázka:** Jsou běžné scénáře rezervace a zrušení přijatelné pro zamýšlené použití a poskytuje produkt nezávisle ověřitelný výsledek?

| Scénář / význam | Předem dané akceptační podmínky | Karta účastníka / otázky k námitkám | Reálný výsledek (vyplnit až v C12) |
|---|---|---|---|
| **C1 — zajistit sedadlo pro představení** | Tímto účtem vznikne pro zvolený termín jedna rezervace obsahující správná sedadla. Rezervace je po potvrzení `CONFIRMED`, pokud má nejvýše 10 sedadel. `DRAFT` drží sedadla nejvýše 15 minut bez prodloužení krokem. | Účastník dostane uživatelský cíl a běžnou dokumentaci. Je výsledek pro něj jednoznačný? Chybí mu důležitá informace? Co by ho přinutilo akci opakovat? | `NOT RUN` (Relace se provede přes webové UI; tým z Django adminu/ORM ověří ID, vlastníka, Performance, sedadla a stav.) |
| **C2 — zrušit nepotřebnou potvrzenou rezervaci** | Před začátkem existující `CONFIRMED` rezervace přejde přes `cancel_reservation` do `CANCELLED`; sedadla přestanou být aktivně blokovaná. Opakované zrušení vrátí stejný `CANCELLED` stav. | Účastník posoudí, zda je výsledek přijatelný a zda by očekával možnost zrušení přímo v UI. Je absence zrušovacího tlačítka významná nebo zásadní? | `NOT RUN` (Aktuálně není C2 dostupné přes webový view ani HTTP URL. Za běhu se ověří služba `cancel_reservation` s rolí vlastníka; stav a dostupnost se ověří ORM/adminem.) |

**Proxy-posouzení:** „Považujete tento výsledek za uspokojivý pro svůj úkol?“, „Je zde důležitá chybějící podmínka?“, „Který předpoklad nebyl jasný?“.

**Co metoda neprokáže:** Formální přijetí zákazníkem ani vhodnost pro celý rozsah uživatelů. U C2 metoda současně odhalí funkční mezeru rozhraní, nikoli automaticky chybu doménové služby.

## D — Krátký realistický pilot

**Validační otázka:** Přežije souvislý běžný příběh návštěvníka od výběru přes potvrzení po změnu plánu a uvolnění sedadla bez rozporu stavu?

### Participant card — předat účastníkovi

Jste návštěvník, který si chce zajistit sedadlo pro nadcházející představení. Po vytvoření a potvrzení rezervace dostanete zprávu, že plánujete návštěvu zrušit. Sdělte, co aplikace musí ukázat předtím i poté, a dojde-li ke změně plánu, řekněte týmu, že chcete rezervaci zrušit.

### Internal protocol

| Fáze | Zahájení a sledování | Ověření skutečného stavu |
|---|---|---|
| **Volba a vytvoření** | Účastník otevře seznam her, vybere termín a jedno sedadlo. Sledovat nalezení termínu, výběr, počet sedadel a případné zastavení. | Výsledná `DRAFT` má správnou Performance, vlastníka a sedadlo. |
| **Potvrzení** | Účastník vyplní kontaktní údaje a potvrzení. Sledovat, zda rozumí rozdílu mezi držením a potvrzením. | `CONFIRMED`, držící sedadlo mimo závislou rezervaci. |
| **Změna plánu** | Účastník sdělí zrušení; protože veřejná cesta zatím neexistuje, tým zavolá `cancel_reservation(owner, reservation_id)` nejpozději před začátkem Performance. | Stav je `CANCELLED`; sedadlo se vrátí do mapy jako volné. |
| **Debrief** | „Kde jste museli něco domyslet?“, „Co byste očekávali po zrušení?“ | Odpovědi oddělit od readbacku stavu. |

**Počáteční podmínky:** nová instance; lokální databáze; 1–10 sedadel; nová nebo čistě testovací vlastníková role; představení aspoň o něco později než čas pilotu.

**Délka:** orientačně 15–25 minut, bez čekání na deadline. Běžná dokumentace aplikace je k dispozici.

