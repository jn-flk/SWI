# Název týmu

## HAH
**Členové:** Honza, Adam, Honza

**Repozitář:** https://github.com/jn-flk/SWI

**Dokumentace:** [Navigátor dokumentace](docs/NAVIGATOR.md) — rozcestník všech dokumentů, diagramů a klíčových souborů kódu.

Tento README, dokumenty v `docs/architecture-and-decisions/` a všechny
diagramy jsou **živé**: vždy popisují aktuální kód. Specifikace a evidence
v `docs/` jsou snapshoty svého cvičení; tag nebo commit, ke kterému platí,
je uveden v navigačním řádku každého z nich.

**Testy:** 94/94 prochází — 70 v `reservation` (41 služby, 2 souběh,
27 frontendové pohledy) a 24 v `notification`. Neotestované chování je v části
„Gaps“ v [Traceability](docs/TRACEABILITY.md). **Otevřené:** finální commit
návrhu [C11](docs/evidence-and-evolution/C11-Validation-Plan.md) zaznamenat před C12.

## Doména rezervací

- **Zdroj:** sedadlo v divadelním sále.
- **Rezervace:** jedno nebo více sedadel na konkrétní představení; má vlastníka.
- **Uživatelé:** návštěvník divadla a oprávněný schvalovatel.
- **Stavy:** `DRAFT`, `PENDING_APPROVAL`, `CONFIRMED`, `REJECTED`, `CANCELLED`, `EXPIRED`.
- **Operace:** vytvoření, zjištění dostupnosti, potvrzení, zrušení, schválení či zamítnutí, expirace.
- **Společné pravidlo:** stejné sedadlo nesmí být pro stejné představení
  současně blokováno více aktivními rezervacemi.
- **Hranice systému:** služba oznámení (Notification Service).

Úplná pravidla jsou v [Domain rules](docs/intent-and-change/C02-Domain-Rules.md),
stavy v [States and transitions](docs/intent-and-change/C02-States-and-Transitions.md)
a operace v [Operations and requirements](docs/intent-and-change/C02-Operations-and-Requirements.md).

## Current rules

- Vytvoření rezervace atomicky ověří dostupnost a zablokuje všechna vybraná sedadla ve stavu `DRAFT`.
- `DRAFT` drží sedadla přesně 15 minut od vytvoření. Přechody mezi kroky ani
  odeslání kontaktních údajů držení neprodlužují; rozhoduje serverový
  `hold_until`. Návrat na výběr sedadel zruší jen vlastní nedokončená držení
  pro dané představení.
- Uživatel má nejvýše jednu aktivní `DRAFT` (BR-09). Nový výběr ji po
  potvrzení zruší; prošlá `DRAFT` vyprší bez ptaní. Odpočet s tlačítkem
  „Zpět k rezervaci“ je v navbaru na každé stránce, dokud `DRAFT` platí.
- Nejvýše 10 sedadel lze potvrdit přímo. Více než 10 sedadel nebo celý sál
  vyžaduje schválení, i když má sál méně než 11 sedadel.
- Hromadnou rezervaci lze vytvořit i odeslat ke schválení nejpozději 24 hodin
  před začátkem. Běžnou rezervaci nelze vytvořit ani potvrdit 15 minut před
  začátkem nebo později.
- `PENDING_APPROVAL` má lhůtu 24 hodin. Schvalovatel rozhodne před vypršením
  lhůty a před začátkem představení.
- Zrušení je možné před začátkem představení. Opakované zrušení `CANCELLED`
  rezervace je idempotentní, i po začátku představení.
- `DRAFT`, `PENDING_APPROVAL` a `CONFIRMED` blokují sedadla. `CANCELLED`,
  `REJECTED` a `EXPIRED` sedadla uvolní a zachovají historii rezervace.

## Architecture

- **`backend/config`:** nastavení Django, limity politiky
  (`RESERVATION_*`, `NOTIFICATION_*`), logování do `src/rezervace_divadlo/app.log`.
- **`backend/reservation`:** modely, doménové služby v `services.py`
  (jediné místo business zápisů), serverově renderované pohledy a formuláře.
  Exkluzivitu sedadla vynucuje podmíněný unikátní constraint na `ReservationSeat`.
- **`backend/notification`:** transakční outbox (`NotificationRequest`) a
  dispatcher s retry, backoffem a lease; sender loguje lokálně nebo posílá HTTP.
  Rozhodnutí je ADR-01 v [Architecture design](docs/architecture-and-decisions/Architecture-Design.md),
  detailní návrh v [C05](docs/architecture-and-decisions/Detailed-Design.md).
- **`frontend/`:** šablony Django (`base.html`, komponenty) a statické CSS/JS.
  Průchod: seznam her → termíny hry → výběr sedadel → kontaktní údaje →
  souhrn → potvrzení.
- **Procesy:** webový server, volitelně `expire_reservations --watch` a
  `dispatch_notifications --watch`. Bez běžícího časovače služby stejně
  odmítnou operaci po deadline; bez dispatcheru zůstanou notifikace v outboxu.
- **Databáze:** SQLite s `transaction_mode = IMMEDIATE`; HTTP API aplikace nemá.

## Instalace a spuštění

Vyžaduje Python 3.12+ (Django 6.1). Příkazy se spouští z kořene repozitáře.

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Windows (PowerShell; v `cmd` použijte `venv\Scripts\activate.bat`):

```powershell
python3 -m venv venv
venv\Scripts\Activate.ps1
```

Dál stejně na obou systémech:

```bash
python -m pip install -r requirements.txt
python src/rezervace_divadlo/manage.py migrate
python src/rezervace_divadlo/manage.py check
python src/rezervace_divadlo/manage.py test notification reservation
```

Po čistém checkoutu stačí stejný postup; není potřeba kopírovat lokální
databázi ani jiné soubory mimo repozitář. CI spouští stejný build a testovací
postup v [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

Frontend s ukázkovými daty na http://127.0.0.1:8000/ (přihlášení `demo` / `demo`, nebo nový účet přes Registraci):

```bash
python src/rezervace_divadlo/manage.py seed_demo
python src/rezervace_divadlo/manage.py runserver
```

Volitelně v dalším terminálu průběžná expirace držení a doručování notifikací
(pro jednorázové zpracování bez `--watch`):

```bash
python src/rezervace_divadlo/manage.py expire_reservations --watch
python src/rezervace_divadlo/manage.py dispatch_notifications --watch
```

Měření souběhu na SQLite (izolovaná dočasná data, po běhu odstraněna;
výsledky ukazují invariant jednoho vítěze, `busy` výsledky, latenci a propustnost):

```bash
python src/rezervace_divadlo/manage.py measure_reservation_concurrency --workers 20 --rounds 5
```
