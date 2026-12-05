# Domain model and known limitations

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [Tech stack](Tech-Stack-and-Key-Decisions.md) · [Architecture design](Architecture-Design.md) · [Domain rules](../intent-and-change/C02-Domain-Rules.md) · [States](../intent-and-change/C02-States-and-Transitions.md) · [Operations](../intent-and-change/C02-Operations-and-Requirements.md)

## Domain model

Aplikace `reservation` definuje pět doménových modelů a model alokace sedadel
([models.py](../../src/rezervace_divadlo/backend/reservation/models.py)):

- **Play** — divadelní hra (název, popis, délka trvání).
- **Hall** — fyzický sál.
- **Seat** — patří k `Hall`; unikátní podle `(hall, row, number)`
  (`unique_seat_in_hall`) a obsahuje příznak `is_active`.
- **Performance** — konkrétní uvedení `Play` v daném `Hall` v čase `start_at`.
- **Reservation** — jedna rezervace pro konkrétní `Performance` s jedním nebo
  více sedadly. Vlastník (`owner`) je volitelný kvůli historickým záznamům.
  Stavy `DRAFT`, `PENDING_APPROVAL`, `CONFIRMED`, `CANCELLED`, `REJECTED` a
  `EXPIRED` hlídá constraint `valid_reservation_status`. `DRAFT` drží sedadla
  do `hold_until` (`draft_has_hold_deadline`); `PENDING_APPROVAL` je blokuje do
  `approval_deadline` (`pending_has_approval_deadline`); `CONFIRMED` je blokuje
  trvale; `CANCELLED`, `REJECTED` a `EXPIRED` sedadla neblokují. Oprávnění
  `approve_reservation` určuje schvalovatele.
- **ReservationSeat** — vazba rezervace na sedadlo a představení. Uchovává
  historii; příznak `active` odlišuje aktuální blokování. Podmíněný unikátní
  constraint `unique_active_performance_seat` dovolí jen jednu aktivní
  alokaci pro `(performance, seat)`.

Aplikace `notification` přidává model **NotificationRequest** (outbox), viz
[Detailed design](Detailed-Design.md).

Uživatel nejdříve zobrazí sál a vybere jedno nebo více sedadel. Teprve po
odeslání výběru vznikne jedna `Reservation` pro všechna vybraná sedadla.
Rezervace více než deseti sedadel je hromadná a vyžaduje schválení. Rezervace
celého sálu vyžaduje schválení bez ohledu na počet sedadel; „celý sál“ počítá
i neaktivní sedadla, takže sál s neaktivním sedadlem tuto podmínku splnit nemůže.

Kontaktní formulář (`ContactForm`) ukládá jméno, příjmení a e-mail do
uživatele (`User`), ne do rezervace.

## Business logic placement

[`reservation/services.py`](../../src/rezervace_divadlo/backend/reservation/services.py)
obsahuje OP-01 až OP-05 (`create_reservation`, `check_availability`,
`confirm_reservation`, `cancel_reservation`, `approve_reservation`), validaci
držení `touch_reservation` (OP-01a), uvolnění vlastních držení
`release_draft_reservations`, expiraci `expire_reservations` a read-only
`current_draft` (aktivní `DRAFT` uživatele). Je to jediné místo business zápisů.

Volající:

- **webové pohledy** ([views.py](../../src/rezervace_divadlo/backend/reservation/views.py)):
  výběr sedadel volá expiraci, uvolnění vlastních držení, dostupnost a
  vytvoření (s `replace_draft` po potvrzení náhrady); kontaktní formulář
  `touch_reservation`; souhrn `confirm_reservation`;
- **context processor** `reservation.context_processors.active_draft`: na každé
  stránce volá `current_draft` pro odpočet a tlačítko „Zpět k rezervaci“;
- **management command** `expire_reservations` (časovač);
- **testy a shell** — jediná cesta pro `cancel_reservation` a
  `approve_reservation`, které nemají UI.

Modely popisují data a databázová omezení. `notification.services.record_notification`
zapisuje outboxové požadavky v rezervační transakci; samostatný dispatcher je doručuje.

Expiraci spouští časovač `expire_reservations --watch` a navíc každá zapisující
služba „líně“ expiruje prošlá držení, se kterými pracuje. I bez běžícího
časovače tak služby odmítnou operaci po deadline a dostupnost ignoruje
vypršené držení; pro přepsání stavu do `EXPIRED` bez další operace musí
časovač běžet.

## Known limitations

- SQLite serializuje všechny spisovatele. Souběh je ověřen jen lokálně
  (`tests_concurrency.py`, příkaz `measure_reservation_concurrency`);
  jiný databázový engine vyžaduje nové ověření zámků (R-01).
- Doručení notifikací je at-least-once; příjemce musí deduplikovat podle ID.
  Výchozí `LoggingSender` zprávu jen zapíše do logu (R-02).
- Bez běžícího `dispatch_notifications` se nic nedoručí; bez
  `expire_reservations` zůstávají prošlá držení ve stavu `DRAFT` /
  `PENDING_APPROVAL`, dokud na ně nenarazí jiná operace (R-03).
- Schválení, zamítnutí a zrušení nemají UI ani akci v administraci; dostupné
  jsou jen voláním služby.
- Záznamy z jednosedadlového modelu převede migrace `0002` na `CONFIRMED` bez
  známého vlastníka; spravovat je smí uživatel s oprávněním `change_reservation`.
  Návrat této migrace je záměrně nepodporovaný, protože by ztratil historii (R-04).
- Přímé změny stavů či alokací přes ORM obcházejí pravidla služeb; proto je
  administrace rezervací pouze pro čtení.
- Hold `DRAFT` je pevně 15 minut od vytvoření. Kontaktní formulář volá
  `touch_reservation` jen jako validaci; neprodlužuje deadline. GET na výběru
  sedadel volá `release_draft_reservations` jen pro vlastníka a dané
  představení, takže návrat do výběru neuvolní cizí holdy.
- Jedna aktivní `DRAFT` na uživatele (BR-09) hlídá `create_reservation` a
  podmíněný constraint `one_draft_per_owner`. Vytvoření zamyká nové představení
  i představení staré `DRAFT` vzestupně podle `pk`.
- Přehled vlastních potvrzených rezervací v UI chybí; uživatel se k nim po
  opuštění stránky potvrzení nevrátí.
