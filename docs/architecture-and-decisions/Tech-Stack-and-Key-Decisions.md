# Tech stack and key decisions

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [Domain model](Domain-Model-and-Limitations.md) · [Architecture design](Architecture-Design.md) · [Project Frame](../intent-and-change/C01-Project-Frame.md)

## Tech stack

- **Jazyk:** Python 3.12+ (CI používá 3.12).
- **Framework:** Django 6.1 (`requirements.txt`: `Django==6.1.1`), serverově
  renderované šablony Django; aplikace nemá HTTP API.
- **Databáze:** SQLite přes Django ORM, `transaction_mode = IMMEDIATE`,
  timeout 20 s.
- **Testování:** vestavěný Django `TestCase` / `TransactionTestCase`. Testy se
  spouští z kořene repozitáře:
  `python src/rezervace_divadlo/manage.py test notification reservation`.
  Samotné `manage.py test` nenajde žádný test, protože `backend/` není balíček.
- **CI:** [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml) — instalace,
  `migrate --noinput`, `check`, testy.

## Project structure

Projekt `src/rezervace_divadlo/`; `manage.py` přidává `backend/` do `sys.path`.

| Část | Obsah |
|---|---|
| `backend/config/` | nastavení (`settings.py`), URL, WSGI/ASGI, `startup.py` (start a stop log, kontrola konfigurace odesílače) |
| `backend/reservation/` | modely `Play`, `Hall`, `Seat`, `Performance`, `Reservation`, `ReservationSeat`; služby `services.py`; pohledy `views.py`, formuláře `forms.py`, URL `urls.py`; context processor `context_processors.py` (aktivní `DRAFT` pro navbar); read-only administrace |
| `backend/notification/` | model `NotificationRequest` (outbox), `services.py` (zápis), `dispatcher.py` (doručování), `adapters.py` (sendery); read-only administrace |
| `frontend/templates/` | `base.html`, komponenty, stránky her, výběru sedadel, rezervace a registrace |
| `frontend/static/` | CSS a JS (`seat_selection.js`, `hold_countdown.js`, `password_toggle.js`) |

Celkem 7 modelů ve 2 aplikacích. Dva soubory jsou ponechané bez funkce:
`reservation/notifications.py` je nepoužívaná kompatibilní vrstva (nic ji
neimportuje; nový kód volá `notification.services.record_notification`) a
`notification/views.py` je prázdný.

## Management commands

| Příkaz | Účel | Přepínače |
|---|---|---|
| `expire_reservations` | časovač expirace (OP expirace) | `--watch`, `--interval` (výchozí 1 s) |
| `dispatch_notifications` | doručování outboxu | `--watch`, `--interval` (1 s), `--batch-size` (100) |
| `seed_demo` | ukázková data a uživatel `demo` / `demo` | – |
| `measure_reservation_concurrency` | lokální měření souběhu na SQLite | `--workers` (20), `--rounds` (5) |

## Administration

Katalog (`Play`, `Hall`, `Seat`, `Performance`) lze v administraci upravovat.
`Reservation`, `ReservationSeat` a `NotificationRequest` jsou pouze pro čtení:
změny stavu jdou výhradně přes `services.py`. Schválení, zamítnutí ani zrušení
rezervace proto aplikace nenabízí v UI ani v administraci; provádí se voláním
služby (shell, testy).

## Key decisions

| Rozhodnutí | Zdůvodnění |
|---|---|
| Použít Django + Django ORM místo samostatné persistentní vrstvy | Nejrychlejší cesta k funkčnímu a testovatelnému doménovému modelu; migrace a constrainty v ORM pokrývají potřebná unikátnostní pravidla bez dalších nástrojů. |
| Použít SQLite | Nulové nastavení, dostatečné pro doménovou logiku, testy a lokální provoz. Souběžné zápisy serializuje `BEGIN IMMEDIATE`; přenositelnost na jinou databázi je riziko R-01 v [C07](../evidence-and-evolution/C07-Technical-Review-and-Risk-Register.md). |
| Vynutit exkluzivitu podmíněným unikátním constraintem na `ReservationSeat` | Databáze odmítne druhou aktivní alokaci stejného sedadla a představení (`unique_active_performance_seat`). Zrušení, zamítnutí a expirace vypnou alokace, ale zachovají historii. Všechny aplikační zápisy procházejí `services.py` v transakci; zámek spisovatele vzniká před čtením dostupnosti. |
| Oddělit notifikace do aplikace `notification` | Rezervační doména vlastní lifecycle; doručování (outbox, retry, sendery) má jiný důvod změny a jiný proces. Rozhodnutí je ADR-01 v [Architecture design](Architecture-Design.md). |
| Serverově renderovaný frontend v téže Django instanci | Pohledy volají přímo `services.py`; není potřeba samostatné API ani další deployable. |
