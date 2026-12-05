# Logging

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [Detailed design](Detailed-Design.md) · [Tech stack](Tech-Stack-and-Key-Decisions.md) · [C10 evidence](../evidence-and-evolution/C10-Operations-and-Logs.md)

Přehled všech logovacích záznamů, které aplikace zapisuje: kde vznikají,
proč a s jakou úrovní.

## Format and storage

- **Formát:** `čas ÚROVEŇ logger operation=… <identifikátory> failure=… detail=… outcome=…`.
  Každý záznam tak obsahuje čas, komponentu (název loggeru), operaci, typ
  problému a pozorovaný výsledek.
- **Úložiště:** soubor `src/rezervace_divadlo/app.log`, nastavení v `LOGGING` v
  [settings.py](../../src/rezervace_divadlo/backend/config/settings.py).

## Loggers

`LOGGING` v `settings.py` konfiguruje rodičovské loggery; moduly logují pod
vlastním jménem (`logging.getLogger(__name__)`) a dědí jejich úroveň.

| Konfigurovaný logger | Minimální úroveň | Loggery modulů | Část aplikace |
|---|---|---|---|
| `config` | INFO | `config.startup` | start a stop aplikace, kontrola konfigurace |
| `reservation` | WARNING | `reservation.services` | rezervační služby; doménová zamítnutí (`ReservationError`) se nelogují |
| `notification` | INFO | `notification.dispatcher`, `notification.adapters` | dispatcher a odesílací adaptéry |
| `django.request` | ERROR | – | neošetřené výjimky (HTTP 500) i při `DEBUG=False` |

## Log catalog

| # | Úroveň | Logger | Co loguje | Kde v kódu |
|---|---|---|---|---|
| L-01 | INFO | `config.startup` | Start aplikace (PID, commit, režim, databáze, odesílač notifikací). | [`log_startup`](../../src/rezervace_divadlo/backend/config/startup.py) |
| L-02 | ERROR | `config.startup` | Neexistující třída odesílače notifikací. | [`_check_notification_sender`](../../src/rezervace_divadlo/backend/config/startup.py) |
| L-03 | ERROR | `config.startup` | Chybějící URL notifikační služby. | [`_check_notification_sender`](../../src/rezervace_divadlo/backend/config/startup.py) |
| L-04 | ERROR | `reservation.services` | Neočekávané porušení integrity dat. | `_atomic_operation` v [services.py](../../src/rezervace_divadlo/backend/reservation/services.py) |
| L-05 | ERROR | `reservation.services` | Technická chyba databáze (např. nedostupná DB). | `_atomic_operation` v [services.py](../../src/rezervace_divadlo/backend/reservation/services.py) |
| L-06 | WARNING | `reservation.services` | Zamčená databáze, požadavek odmítnut. | `_atomic_operation` v [services.py](../../src/rezervace_divadlo/backend/reservation/services.py) |
| L-07 | WARNING | `notification.dispatcher` | Neúspěšný pokus o odeslání notifikace, bude zopakován. | [`dispatch_notifications`](../../src/rezervace_divadlo/backend/notification/dispatcher.py) |
| L-08 | ERROR | `notification.dispatcher` | Notifikace definitivně selhala. | [`dispatch_notifications`](../../src/rezervace_divadlo/backend/notification/dispatcher.py) |
| L-09 | WARNING | `notification.adapters` | Pomalá odpověď notifikační služby (déle než polovina `NOTIFICATION_TIMEOUT_SECONDS`); zpráva je odeslaná. | `HttpSender.send` v [adapters.py](../../src/rezervace_divadlo/backend/notification/adapters.py) |
| L-10 | INFO | `notification.adapters` | Notifikace zapsaná lokálně do logu (vývoj). | `LoggingSender.send` v [adapters.py](../../src/rezervace_divadlo/backend/notification/adapters.py) |
| L-11 | ERROR | `django.request` | Neošetřená výjimka při požadavku (HTTP 500). | `LOGGING` v [settings.py](../../src/rezervace_divadlo/backend/config/settings.py) |
| L-12 | INFO | `config.startup` | Zastavení aplikace (PID shodné s L-01, doba běhu). | `_log_shutdown` v [startup.py](../../src/rezervace_divadlo/backend/config/startup.py) |

**Kdy se L-12 zapíše:** při Ctrl+C, při normálním ukončení a při `kill`
(SIGTERM) u `runserver --noreload`. Nezapíše se při SIGTERM s autoreloaderem
`runserver` ani při `kill -9` (SIGKILL) nebo pádu interpretu; chybějící L-12 po
L-01 tedy znamená neřízené ukončení.

## What is not logged

- **Worker procesy:** L-01 a L-12 zapisuje jen webový proces (`log_startup`
  se volá z `wsgi.py`). Příkazy `expire_reservations` a
  `dispatch_notifications` start ani konec do `app.log` nezapisují.
- **Zamčená databáze ve workerech:** v režimu `--watch` jde chyba jen na
  stderr příkazu, ne do `app.log`.
- **Sweep do `FAILED`:** záznam, který dosáhl maxima pokusů po pádu workeru,
  přejde do `FAILED` při dalším převzetí bez logu L-08; stav je vidět jen
  v tabulce outboxu (`last_error`).
- **Pole záznamů:** L-01, L-10 a L-12 nemají `failure=` ani `detail=`.
