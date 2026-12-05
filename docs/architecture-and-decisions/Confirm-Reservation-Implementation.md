# Confirm Reservation implementation

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [Architecture design](Architecture-Design.md) · [Detailed design](Detailed-Design.md)

Mapa operace OP-03 (Confirm Reservation) na aktuální kód: kde se kontroluje
každá podmínka, kde se rozhoduje a kde se mění stav.

## Traced scenario

| Položka | Hodnota |
|---|---|
| Operace | OP-03 — Confirm Reservation |
| Požadavky | REQ-03, REQ-04 — [C02 operations](../intent-and-change/C02-Operations-and-Requirements.md) |
| Pravidla | BR-02 (Exclusive Resource invariant), BR-04 (Confirmation policy), BR-06 (Concurrent outcome), BR-07 (Fixed hold and return-to-selection policy), BR-08 (Bulk approval lead time) — [C02 rules](../intent-and-change/C02-Domain-Rules.md) |
| Vstupní bod | POST na `reservation_summary` ([views.py][views]) → `services.confirm_reservation` |

## Main scenario path → code

| Krok | Realizace v kódu | Doklad |
|---|---|---|
| Přijmout požadavek. | Pohled `reservation_summary` načte vlastní rezervaci; jen `DRAFT` pokračuje, jinak přesměruje. | [views.py][views]: `reservation_summary`, `_owned_reservation`, `_not_draft` |
| Načíst a zamknout data. | V transakci `IMMEDIATE` zamknout nejdřív představení, potom rezervaci. | [services.py][services]: `_atomic_operation`, `_reservation`, `_performance(lock=True)` |
| Ověřit oprávnění. | Vlastník nebo uživatel s `change_reservation`. | [services.py][services]: `_authorize_owner` |
| Líná expirace. | Prošlý `DRAFT` (nebo `PENDING_APPROVAL`) přejde do `EXPIRED`, zapíše outbox `expired` a vrátí chybu `expired`. | [services.py][services]: `_expire_one` |
| Ověřit stav a sedadla. | Jen `DRAFT`, všechna sedadla aktivní. | [services.py][services]: `confirm_reservation` |
| Ověřit časovou politiku. | Do začátku víc než 15 min; u více než 10 sedadel nebo celého sálu alespoň 24 h. | [services.py][services]: `_requires_approval`, `_check_lead_time` |
| Změnit a uložit stav. | `CONFIRMED`, nebo `PENDING_APPROVAL` s `approval_deadline = now + 24 h`. `hold_until` se vynuluje. Blokování sedadel zůstává, kolize se znovu nekontroluje. | [services.py][services]: `_set_status`, `confirm_reservation` |
| Zaznamenat notifikaci. | Jen ve schvalovací větvi: `record_notification(…, "approval_requested")` ve stejné transakci. Přímé potvrzení notifikaci nezapisuje. | [services.py][services]: `_notify`; [notification/services.py][notification-services] |
| Vrátit výsledek. | Úspěch → `reservation_success`; `ReservationError` → zpráva a návrat na výběr sedadel, kde GET uvolní vlastní `DRAFT`. | [views.py][views]: `reservation_summary`, `seat_selection` |

## Failure branches

| Podmínka | Kde se zjistí | Výsledek pro volajícího | Co zůstane v DB |
|---|---|---|---|
| Vypršelé držení | `_expire_one`, `now >= hold_until` | `ReservationError("expired")` | `EXPIRED`, neaktivní alokace, outbox `expired` (`_atomic_operation` commitne a pak vyhodí chybu) |
| Jiný stav než `DRAFT` | `confirm_reservation` | `invalid_state` | nic |
| Neaktivní sedadlo | `confirm_reservation` | `inactive_seat` | nic |
| Pozdě (≤ 15 min, resp. < 24 h pro schvalování) | `_check_lead_time` | `too_late` / `approval_too_late` | nic |
| Zamčená databáze | `_atomic_operation` | `busy` (log L-06) | nic |

Test hranice držení: `test_confirm_at_hold_deadline_expires_reservation`.
Test hranice 10/11 sedadel: `test_ten_seats_confirm_directly_but_eleven_require_approval`.
Souběh: `test_concurrent_confirm_has_one_winner_for_one_reservation`
([tests_concurrency.py][concurrency]).

## Main implementation parts

| Část | Obsah | Role v Confirm |
|---|---|---|
| Webový pohled | `reservation_summary` v [views.py][views] | Vstupní bod a mapování chyb na zprávy. |
| Rezervační služby | [services.py][services] | Kontroly, rozhodnutí, transakce. |
| Doménové modely | `Reservation`, `ReservationSeat`, `Seat`, `Performance`, `Hall`, `Play` v [models.py][models] | Stav, vztahy a DB omezení. |
| Konfigurace | [settings.py][settings] | Limity politiky (`RESERVATION_*`), SQLite `IMMEDIATE`, timeout 20 s. |
| Notifikace | [notification/services.py][notification-services], [dispatcher.py][dispatcher] | Zápis outboxu v transakci; doručení později v samostatném procesu. |

## State, state change and rule

| Otázka | Odpověď | Doklad |
|---|---|---|
| Kde je stav trvale uložen? | SQLite: `reservation_reservation` (stav, deadline), `reservation_reservationseat` (blokování), `notification_notificationrequest` (outbox). | [models.py][models] |
| Kdo rozhoduje a provádí přechod? | `confirm_reservation` rozhoduje, `_set_status` ukládá; `_expire_one` rozhoduje o expiraci. | [services.py][services] |
| Kde platí BR-02? | Create a DB constraint `unique_active_performance_seat`; Confirm blokování jen zachovává. | [models.py][models] |

## Relevant dependencies

| Závislost | Kde se napojuje | Která část zná technické API |
|---|---|---|
| SQLite přes Django ORM | Načtení, zámky, uložení. | `services.py` (ORM, `transaction.atomic`); modely definují constrainty. |
| Notification Service | `_notify` zapíše outbox; `dispatch_notifications` doručí přes sender. | Jen `notification.adapters` (`LoggingSender`, `HttpSender`). |
| Django auth | Přihlášení (`login_required`) a oprávnění. | `views.py`, `services.py`: `is_authenticated`, `is_active`, `has_perm`. |

## Structural diagram

[Implementace Confirm Reservation (PlantUML)](../diagrams/architecture/confirm-reservation-implementation.puml)

![Implementace Confirm Reservation](../diagrams/architecture/confirm-reservation-implementation.png)

[views]: ../../src/rezervace_divadlo/backend/reservation/views.py
[services]: ../../src/rezervace_divadlo/backend/reservation/services.py
[models]: ../../src/rezervace_divadlo/backend/reservation/models.py
[settings]: ../../src/rezervace_divadlo/backend/config/settings.py
[concurrency]: ../../src/rezervace_divadlo/backend/reservation/tests_concurrency.py
[notification-services]: ../../src/rezervace_divadlo/backend/notification/services.py
[dispatcher]: ../../src/rezervace_divadlo/backend/notification/dispatcher.py
