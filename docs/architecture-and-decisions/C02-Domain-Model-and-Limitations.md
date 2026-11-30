# C02 — Domain model and known limitations

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [Domain rules](../intent-and-change/C02-Domain-Rules.md) · [States](../intent-and-change/C02-States-and-Transitions.md) · [Operations](../intent-and-change/C02-Operations-and-Requirements.md) · [C02 evidence](../evidence-and-evolution/C02-Specification-to-Running-App.md) · **Status:** snapshot @ C02 (`6ebfcc1`)

## Domain model

Aplikace `reservation` definuje pět doménových modelů a model alokace sedadel:

- **Play** — divadelní hra (název, popis, délka trvání)
- **Hall** — fyzický prostor/sál
- **Seat** — patří k `Hall`; unikátní podle kombinace `(hall, row, number)`
  a obsahuje příznak `is_active`.
- **Performance** — konkrétní uvedení `Play` v daném `Hall` v daný čas (`start_at`)
- **Reservation** — reprezentuje jednu rezervaci pro konkrétní `Performance` a
  může obsahovat jedno nebo více vybraných `Seat`. Jedno sedadlo nesmí být pro
  stejné představení součástí více aktivních rezervací. Rezervace používá
  stavy `DRAFT`, `PENDING_APPROVAL`, `CONFIRMED`, `CANCELLED`, `REJECTED` a
  `EXPIRED`. Aktivní `DRAFT` drží všechna vybraná sedadla po dobu
  `hold_until`; `PENDING_APPROVAL` je blokuje do rozhodnutí nebo vypršení;
  `CONFIRMED` je blokuje trvale pro dané představení; `CANCELLED`,
  `REJECTED` a `EXPIRED` sedadla neblokují.
- **ReservationSeat** — vazba rezervace na sedadlo a představení. Uchovává
  historii sedadel; příznak `active` odlišuje aktuální blokování. Podmíněný
  unikátní constraint dovolí pouze jednu aktivní alokaci pro `(performance, seat)`.

Uživatel nejdříve zobrazí sál a vybere jedno nebo více sedadel. Teprve po
stisku tlačítka pro pokračování s rezervací vznikne jedna `Reservation` pro
všechna vybraná sedadla. Rezervace pro více než deset sedadel je hromadná a
vyžaduje schválení oprávněnou osobou. Rezervace celého sálu schválení vyžaduje
bez ohledu na počet sedadel.



## Business logic placement

`reservation/services.py` obsahuje OP-01 až OP-05, validaci aktivního držení a expiraci.
Modely popisují data a databázová omezení. Testy v `reservation/tests.py`
volají služby přímo; reservation nemá HTTP API. `notification` zapisuje
outboxové požadavky v rezervační transakci a samostatný dispatcher je doručuje.

`expire_reservations --watch` zajišťuje časovač. I při jeho zpoždění služby
odmítnou operaci po deadline a dostupnost ignoruje vypršené držení bez
změny stavu. Pro pravidelné přepisování stavu do `EXPIRED` musí časovač běžet.

## Known limitations (as of C02)

- Notification Service zatím pouze zapisuje události do lokálního logu;
  externí doručování a jeho retry nejsou implementované.
  → **Superseded:** od C05 transakční outbox a dispatcher s retry, viz
  [C05-Detailed-Design.md](C05-Detailed-Design.md).
- SQLite serializuje všechny spisovatele. Současná jednoduchá sada testuje
  hraniční případy sekvenčně; neověřuje paralelní zápisy ani produkční výkon.
- Záznamy C01 migrace zachová jako `CONFIRMED` bez známého vlastníka;
  spravovat je smí uživatel s oprávněním `change_reservation`.
- Návrat migrace více sedadel na původní jednosedadlový model je záměrně
  nepodporovaný, protože by mohl ztratit historii. Před migrací existující
  databáze je třeba zachovat její zálohu.
- Přímé změny stavů či alokací přes ORM obcházejí pravidla služeb;
  aplikace používá pro všechny business operace `services.py`.
- Hold `DRAFT` je pevně 15 minut od vytvoření. Kontaktní formulář volá
  `touch_reservation` pouze jako validaci; neprodlužuje deadline. GET na výběru
  sedadel volá `release_draft_reservations` jen pro vlastníka a dané
  představení, takže návrat do výběru neuvolní cizí holdy.
