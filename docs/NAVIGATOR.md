# Documentation navigator

Rozcestník všech dokumentů projektu Rezervace divadlo. Dokumenty jsou rozdělené
do čtyř složek podle typu.

- **Living:** [README](../README.md), dokumenty v `architecture-and-decisions/`
  a všechny diagramy vždy popisují aktuální kód.
- **Snapshot:** specifikace a evidence platí ke cvičení a commitu uvedenému
  v jejich navigačním řádku. Pokud se text snapshotu liší od diagramu,
  aktuální kód popisuje diagram.

| Složka | Co v ní je |
|---|---|
| [intent-and-change/](intent-and-change/) | Co má systém dělat: doména, pravidla, stavy, operace |
| [architecture-and-decisions/](architecture-and-decisions/) | Jak je systém postavený a proč |
| [evidence-and-evolution/](evidence-and-evolution/) | Jak víme, že to platí: testy, ověření, assessment, rizika |
| [diagrams/](diagrams/) | Diagramy PlantUML (`.puml`) a jejich obrázky (`.png`) |

Vazby požadavků a pravidel na kód a testy jsou v [TRACEABILITY.md](TRACEABILITY.md).
Pravidla pro úpravy dokumentace (struktura, odkazy, styl) jsou v [AGENTS.md](AGENTS.md).

## Architecture and design (living)

| Dokument | Obsah |
|---|---|
| [Tech stack and key decisions](architecture-and-decisions/Tech-Stack-and-Key-Decisions.md) | Technologie, struktura projektu, příkazy, klíčová rozhodnutí |
| [Domain model and known limitations](architecture-and-decisions/Domain-Model-and-Limitations.md) | Modely, umístění logiky, známá omezení |
| [Architecture design](architecture-and-decisions/Architecture-Design.md) | Drivery, odpovědnosti, alternativy a ADR-01 (outbox) |
| [Confirm Reservation implementation](architecture-and-decisions/Confirm-Reservation-Implementation.md) | Mapa OP-03 (Confirm Reservation) na kód |
| [Detailed design](architecture-and-decisions/Detailed-Design.md) | Outbox a dispatcher, vytvoření rezervace |
| [Logging](architecture-and-decisions/Logging.md) | Loggery a katalog logovacích záznamů |

## By exercise (snapshots)

| Cvičení | Specifikace | Evidence |
|---|---|---|
| C01 | [Project Frame](intent-and-change/C01-Project-Frame.md) | [Engineering Spike](evidence-and-evolution/C01-Engineering-Spike.md) |
| C02 | [Domain rules](intent-and-change/C02-Domain-Rules.md), [States and transitions](intent-and-change/C02-States-and-Transitions.md), [Operations and requirements](intent-and-change/C02-Operations-and-Requirements.md) | [Specification → running application](evidence-and-evolution/C02-Specification-to-Running-App.md) |
| C03 | – | [Architecture Evidence](evidence-and-evolution/C03-Architecture-Evidence.md) |
| C04 | – | Měření souběhu je v [části A dokumentu C07](evidence-and-evolution/C07-Technical-Review-and-Risk-Register.md) |
| C05 | – | [DD Verification Evidence](evidence-and-evolution/C05-DD-Verification.md) |
| C06 | – | [Internal Evidence Assessment](evidence-and-evolution/C06-Internal-Evidence-Assessment.md) |
| C07 | – | [Finding disposition, technical arguments and risk register](evidence-and-evolution/C07-Technical-Review-and-Risk-Register.md) |
| C08 | [Controlled change](intent-and-change/C08-Controlled-Change.md) | – |
| C09 | – | [Implementation, CI and release](evidence-and-evolution/C09-Implementation-CI-Release.md) |
| C10 | – | [Operations and logs](evidence-and-evolution/C10-Operations-and-Logs.md) |
| C11 | – | [Validation plan](evidence-and-evolution/C11-Validation-Plan.md) |
| C12 | [Resume draft change](intent-and-change/C12-Resume-Draft-Change.md) | [Validation execution (method A)](evidence-and-evolution/C12-Validation-Execution.md) |

## Common questions

| Hledám… | Kde |
|---|---|
| který test ověřuje daný požadavek nebo pravidlo | [Traceability](TRACEABILITY.md) |
| pravidla BR-01 až BR-08 | [Doménová pravidla](intent-and-change/C02-Domain-Rules.md) |
| operace OP-01 až OP-05 a požadavky REQ-01 až REQ-07 | [Operace a požadavky](intent-and-change/C02-Operations-and-Requirements.md) |
| stavy rezervace a povolené přechody | [Stavy a přechody](intent-and-change/C02-States-and-Transitions.md), [stavový diagram](diagrams/behaviour/state.png) |
| rozhodnutí o notifikacích (outbox) | ADR-01 v [Návrhu architektury](architecture-and-decisions/Architecture-Design.md) |
| vysvětlení pojmů outbox, claim, lease, fencing | část „Glossary“ v [Detailed Design](architecture-and-decisions/Detailed-Design.md) |
| nálezy F1–F3 a jejich vypořádání | [Assessment C06](evidence-and-evolution/C06-Internal-Evidence-Assessment.md), [vypořádání v C07](evidence-and-evolution/C07-Technical-Review-and-Risk-Register.md) |
| rizika R-01 až R-04 | část B v [C07](evidence-and-evolution/C07-Technical-Review-and-Risk-Register.md) |
| aktuální běh a počet testů | [README](../README.md) |
| historické běhy testů | část A v [C07](evidence-and-evolution/C07-Technical-Review-and-Risk-Register.md), [C09](evidence-and-evolution/C09-Implementation-CI-Release.md) |
| které události se logují, kde a proč | [Logging](architecture-and-decisions/Logging.md) |
| jednu metodu (Create, `create_reservation`) napříč všemi vrstvami | specifikace OP-01 v [Operations](intent-and-change/C02-Operations-and-Requirements.md), [diagram aktivit](diagrams/behaviour/activity-op01-create.puml), [vlastnictví přechodů (G3)](diagrams/architecture/state-ownership.puml), [detailní návrh](architecture-and-decisions/Detailed-Design.md#create-reservation--detailed-design), [DD verifikace](evidence-and-evolution/C05-DD-Verification.md#create-reservation--dd-verification), změna hold v [C08](intent-and-change/C08-Controlled-Change.md), REQ-01 v [Traceability](TRACEABILITY.md) |

## Diagrams

### Behaviour

| Diagram | Obrázek | Zdroj |
|---|---|---|
| Diagram případů užití | [use-case.png](diagrams/behaviour/use-case.png) | [use-case.puml](diagrams/behaviour/use-case.puml) |
| Stavový diagram | [state.png](diagrams/behaviour/state.png) | [state.puml](diagrams/behaviour/state.puml) |
| Aktivity — vytvořit rezervaci (OP-01) | [activity-op01-create.png](diagrams/behaviour/activity-op01-create.png) | [activity-op01-create.puml](diagrams/behaviour/activity-op01-create.puml) |
| Aktivity — zjistit dostupnost (OP-02) | [activity-op02-availability.png](diagrams/behaviour/activity-op02-availability.png) | [activity-op02-availability.puml](diagrams/behaviour/activity-op02-availability.puml) |
| Aktivity — potvrdit rezervaci (OP-03) | [activity-op03-confirm.png](diagrams/behaviour/activity-op03-confirm.png) | [activity-op03-confirm.puml](diagrams/behaviour/activity-op03-confirm.puml) |
| Aktivity — zrušit rezervaci (OP-04) | [activity-op04-cancel.png](diagrams/behaviour/activity-op04-cancel.png) | [activity-op04-cancel.puml](diagrams/behaviour/activity-op04-cancel.puml) |
| Aktivity — schválit / zamítnout (OP-05) | [activity-op05-approve.png](diagrams/behaviour/activity-op05-approve.png) | [activity-op05-approve.puml](diagrams/behaviour/activity-op05-approve.puml) |
| Aktivity — expirace rezervace | [activity-expiration.png](diagrams/behaviour/activity-expiration.png) | [activity-expiration.puml](diagrams/behaviour/activity-expiration.puml) |

### Architecture

| Diagram | Obrázek | Zdroj |
|---|---|---|
| Implementace Confirm Reservation | [confirm-reservation-implementation.png](diagrams/architecture/confirm-reservation-implementation.png) | [confirm-reservation-implementation.puml](diagrams/architecture/confirm-reservation-implementation.puml) |
| Doménový model | [domain-model.png](diagrams/architecture/domain-model.png) | [domain-model.puml](diagrams/architecture/domain-model.puml) |
| Kontextový diagram (G1) | [context.png](diagrams/architecture/context.png) | [context.puml](diagrams/architecture/context.puml) |
| Statická architektura (G2) | [static-architecture.png](diagrams/architecture/static-architecture.png) | [static-architecture.puml](diagrams/architecture/static-architecture.puml) |
| Vlastnictví přechodů stavů (G3) | [state-ownership.png](diagrams/architecture/state-ownership.png) | [state-ownership.puml](diagrams/architecture/state-ownership.puml) |
| Runtime a nasazení (G4) | [runtime-deployment.png](diagrams/architecture/runtime-deployment.png) | [runtime-deployment.puml](diagrams/architecture/runtime-deployment.puml) |
| Sekvence Confirm (H1) | [design-sequence-confirm.png](diagrams/architecture/design-sequence-confirm.png) | [design-sequence-confirm.puml](diagrams/architecture/design-sequence-confirm.puml) |
| Návrhový třídní diagram (H2) | [focused-design-class.png](diagrams/architecture/focused-design-class.png) | [focused-design-class.puml](diagrams/architecture/focused-design-class.puml) |

### Detailed design

| Diagram | Obrázek | Zdroj |
|---|---|---|
| Doručování notifikací přes outbox | [notification-outbox.png](diagrams/design/notification-outbox.png) | [notification-outbox.puml](diagrams/design/notification-outbox.puml) |
| Sekvence vytvoření rezervace (OP-01) | [create-reservation.png](diagrams/design/create-reservation.png) | [create-reservation.puml](diagrams/design/create-reservation.puml) |

## Code and tests

| Co | Soubor |
|---|---|
| Rezervační služby (OP-01 až OP-05, hold, expirace) | [reservation/services.py](../src/rezervace_divadlo/backend/reservation/services.py) |
| Modely a databázová omezení | [reservation/models.py](../src/rezervace_divadlo/backend/reservation/models.py) |
| Webové pohledy a formuláře | [reservation/views.py](../src/rezervace_divadlo/backend/reservation/views.py), [reservation/forms.py](../src/rezervace_divadlo/backend/reservation/forms.py), [frontend/](../src/rezervace_divadlo/frontend/) |
| Testy rezervací | [reservation/tests.py](../src/rezervace_divadlo/backend/reservation/tests.py), [reservation/tests_concurrency.py](../src/rezervace_divadlo/backend/reservation/tests_concurrency.py), [reservation/tests_views.py](../src/rezervace_divadlo/backend/reservation/tests_views.py) |
| Notifikační outbox, dispatcher a sendery | [notification/services.py](../src/rezervace_divadlo/backend/notification/services.py), [notification/dispatcher.py](../src/rezervace_divadlo/backend/notification/dispatcher.py), [notification/adapters.py](../src/rezervace_divadlo/backend/notification/adapters.py) |
| Testy notifikací | [notification/tests.py](../src/rezervace_divadlo/backend/notification/tests.py) |
| Nastavení (limity, databáze, logování) a start aplikace | [settings.py](../src/rezervace_divadlo/backend/config/settings.py), [startup.py](../src/rezervace_divadlo/backend/config/startup.py) |
