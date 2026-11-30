# Traceability

← [Navigator](NAVIGATOR.md) · **Status:** snapshot @ `8afd74f`

Každý požadavek a pravidlo s místem v kódu a testy, které ho ověřují.
Požadavky jsou v [Operations and requirements](intent-and-change/C02-Operations-and-Requirements.md),
pravidla v [Domain rules](intent-and-change/C02-Domain-Rules.md).

Kód: [services.py](../src/rezervace_divadlo/backend/reservation/services.py),
[models.py](../src/rezervace_divadlo/backend/reservation/models.py).
Testy: [tests.py](../src/rezervace_divadlo/backend/reservation/tests.py),
[tests_concurrency.py](../src/rezervace_divadlo/backend/reservation/tests_concurrency.py).

## Requirements

| Požadavek | Operace | Pravidla | Kód | Testy |
|---|---|---|---|---|
| **REQ-01** — Create vytvoří jednu `DRAFT` pro všechna volná sedadla | OP-01 (Create Reservation) | BR-02, BR-05, BR-06, BR-07, BR-08 | `create_reservation`, `_check_lead_time`, `_expire_for_performance` | `test_create_confirm_cancel_preserves_history_and_releases_seats`, `test_empty_duplicate_and_unknown_seats_are_rejected`, `test_wrong_hall_and_inactive_seat_are_rejected`, `test_create_for_unknown_performance_is_rejected`, `test_one_occupied_seat_rejects_entire_selection`, `test_create_is_rejected_exactly_fifteen_minutes_before_start`, `test_bulk_create_requires_at_least_twenty_four_hours`, `test_entire_hall_create_requires_twenty_four_hours`, `test_new_draft_holds_seats_exactly_fifteen_minutes`, `test_create_expires_stale_hold_before_collision_check`, `test_create_rejects_invalid_performance_id_and_naive_time`, `test_create_for_play_without_positive_duration_is_rejected`, `test_concurrent_allocation_after_check_is_rolled_back_as_conflict`, `test_locked_database_is_reported_as_busy_without_writing`, `test_entire_hall_counts_inactive_seats`, `test_concurrent_creation_has_one_winner_for_one_seat`; detailní návrh a DD verifikace v [C05](architecture-and-decisions/Detailed-Design.md#create-reservation--detailed-design) |
| **REQ-02** — dostupnost podle aktivních rezervací | OP-02 (Check Availability) | BR-01, BR-05 | `check_availability` | `test_availability_treats_touching_intervals_as_available`, `test_one_occupied_seat_rejects_entire_selection` |
| **REQ-03** — Confirm vede na `CONFIRMED` nebo `PENDING_APPROVAL` | OP-03 (Confirm Reservation) | BR-04, BR-08 | `confirm_reservation`, `_requires_approval`, `_check_lead_time` | `test_ten_seats_confirm_directly_but_eleven_require_approval`, `test_entire_small_hall_requires_approval`, `test_bulk_confirm_also_requires_twenty_four_hours`, `test_confirm_at_hold_deadline_expires_reservation`, `test_confirm_with_seat_deactivated_after_create_is_rejected` |
| **REQ-04** — souběžné potvrzení má jednoho vítěze | OP-03 (Confirm Reservation) | BR-06 | `confirm_reservation` v transakci `_atomic_operation` | `test_concurrent_confirm_has_one_winner_for_one_reservation`, `test_confirm_cannot_be_repeated` (sekvenčně) |
| **REQ-05** — Cancel před začátkem, opakované zrušení je idempotentní | OP-04 (Cancel Reservation) | BR-03 | `cancel_reservation` | `test_create_confirm_cancel_preserves_history_and_releases_seats`, `test_first_cancel_at_start_is_rejected`, `test_repeated_cancel_succeeds_even_after_start` |
| **REQ-06** — schvalovatel změní `PENDING_APPROVAL` na `CONFIRMED` nebo `REJECTED` | OP-05 (Approve Reservation) | BR-06 | `approve_reservation` | `test_only_approver_can_decide_and_rejection_releases_seats`, `test_approval_just_before_deadline_succeeds` |
| **REQ-07** — schválení jen před lhůtou | OP-05 (Approve Reservation) | — | `approve_reservation`, `_expire_one` | `test_approval_just_before_deadline_succeeds`, `test_approval_at_deadline_expires_reservation` |

## Rules without their own requirement

| Pravidlo | Kód | Testy |
|---|---|---|
| **BR-02** (Exclusive Resource invariant) | DB constraint `unique_active_performance_seat` v `models.py`; `create_reservation` | `test_one_occupied_seat_rejects_entire_selection`, `test_concurrent_creation_has_one_winner_for_one_seat` |
| **BR-07** (Fixed hold and return-to-selection policy), OP-01a (Validate Reservation Hold) | `touch_reservation`, `release_draft_reservations`, `_expire_one`, `expire_reservations` | `test_activity_does_not_extend_hold_and_expiration_is_idempotent`, `test_submitting_contact_details_keeps_fixed_hold`, `test_returning_to_seat_selection_releases_own_active_hold`, `test_returning_to_seat_selection_keeps_other_users_hold`, `test_confirm_at_hold_deadline_expires_reservation` |
| **BR-09** (One active draft per user) | `create_reservation` (`replace_draft`), `_replace_previous_drafts`, `current_draft`, DB constraint `one_draft_per_owner`; [C12 change](intent-and-change/C12-Resume-Draft-Change.md) | `test_second_draft_without_confirmation_is_rejected`, `test_confirmed_replacement_cancels_previous_draft_without_notification`, `test_lapsed_previous_draft_expires_without_confirmation`, `test_database_allows_only_one_draft_per_owner` |
| Oprávnění (předpoklad OP-01 až OP-05) | `_authorize`, `_authorize_owner`, oprávnění `approve_reservation` | `test_anonymous_user_and_other_owner_cannot_change_reservation`, `test_only_approver_can_decide_and_rejection_releases_seats` |
| Notifikace přes outbox (ADR-01) | `_notify` → `notification.services.record_notification` | `test_confirmation_enqueues_notification_without_inline_delivery`, `test_outbox_record_and_status_change_share_one_transaction`, `test_decision_and_expiry_enqueue_owner_notifications`, `test_committed_transitions_are_delivered_through_sender`; testy dispatcheru v [C05 evidence](evidence-and-evolution/C05-DD-Verification.md) |

## Gaps

Chování ze specifikace, které žádný test neověřuje:

- zrušení rezervace ve stavu `PENDING_APPROVAL` (REQ-05);
- odmítnutí zrušení `REJECTED` nebo `EXPIRED` rezervace (BR-03);
- souběh schválení, zamítnutí, zrušení a expirace (BR-06);
- UI zobrazuje pouze zbývající celé minuty; formát odpočtu v navbaru žádný
  test neověřuje. Přesnou hranici 15 minut od vytvoření ověřuje
  `test_new_draft_holds_seats_exactly_fifteen_minutes`.


## C08/C09 acceptance conditions

| Podmínka | Kód | Test nebo evidence |
|---|---|---|
| AC-01 — pevný deadline 15 minut od vytvoření | `create_reservation`, `settings.RESERVATION_HOLD_MINUTES` | `test_new_draft_holds_seats_exactly_fifteen_minutes`; [C08](intent-and-change/C08-Controlled-Change.md) |
| AC-02 — aktivita deadline neprodlouží | `touch_reservation`, kontaktní view | `test_activity_does_not_extend_hold_and_expiration_is_idempotent`, `test_submitting_contact_details_keeps_fixed_hold` |
| AC-03 — expirace na hranici uvolní alokace | `_expire_one`, `confirm_reservation` | `test_confirm_at_hold_deadline_expires_reservation` |
| AC-04 — návrat ruší jen vlastní hold | `release_draft_reservations` | `test_returning_to_seat_selection_releases_own_active_hold`, `test_returning_to_seat_selection_keeps_other_users_hold` |
| AC-05 — regrese lifecycle a souběhu | rezervační služby a constrainty | `reservation/tests.py`, `reservation/tests_concurrency.py`; [C09 evidence](evidence-and-evolution/C09-Implementation-CI-Release.md) |

## C12 acceptance conditions

Změna po C12 validaci; detail v [C12 resume draft change](intent-and-change/C12-Resume-Draft-Change.md).

| Podmínka | Kód | Testy |
|---|---|---|
| AC-06 — druhá `DRAFT` bez potvrzení odmítnuta | `_replace_previous_drafts` | `test_second_draft_without_confirmation_is_rejected` |
| AC-07 — potvrzená náhrada zruší předchozí `DRAFT` | `_replace_previous_drafts`, `create_reservation` | `test_confirmed_replacement_cancels_previous_draft_without_notification`, `test_replacement_on_same_performance_frees_overlapping_seats` |
| AC-08 — prošlá `DRAFT` vyprší bez potvrzení | `_replace_previous_drafts` → `_expire_one` | `test_lapsed_previous_draft_expires_without_confirmation` |
| AC-09 — limit jen pro `DRAFT` a jednoho vlastníka; DB pojistka | `one_draft_per_owner`, `_is_draft_conflict`, `current_draft` | `test_confirmed_and_other_users_reservations_are_not_limited`, `test_database_allows_only_one_draft_per_owner`, `test_parallel_draft_constraint_is_reported_as_draft_exists`, `test_current_draft_ignores_lapsed_hold` |
| AC-10 — odpočet a „Zpět k rezervaci“ v navbaru | `context_processors.active_draft`, `navigation.html`, `hold_countdown.js` | `test_navbar_shows_timer_and_resume_button_on_other_pages`, `test_reservation_steps_show_timer_without_resume_button`, `test_navbar_is_empty_without_active_draft`, `test_resume_button_leads_back_to_the_draft` |
| AC-11 — upozornění a potvrzení náhrady | `seat_selection`, `seat_selection.html` | `test_other_performance_shows_replacement_notice_and_keeps_draft`, `test_confirmed_replacement_cancels_previous_draft`, `test_draft_created_in_another_tab_asks_for_confirmation` |
| AC-12 — zpráva po uvolnění výběru | `seat_selection` | `test_returning_to_same_performance_reports_released_selection`, `test_plain_seat_selection_has_no_release_message` |

Skrytí odpočtu po vypršení mimo rezervační kroky (`hold_countdown.js`) žádný
automatický test neověřuje: `NOT VERIFIED`.

## C12 validation evidence

Uživatelská validace metodou A s jedním proxy účastníkem na commitu `85b72b9`; detail v [C12 validation execution](evidence-and-evolution/C12-Validation-Execution.md).

| Požadavek / podmínka | Úloha | Výsledek |
|---|---|---|
| REQ-01 / OP-01 (Create Reservation), REQ-03 / OP-03 (Confirm Reservation) | A1 — zajistit sedadla přes UI | `PASS`; readback rezervace 18 je `CONFIRMED` |
| AC-04 — návrat ruší jen vlastní hold | A2 — vrátit se k rozpracované rezervaci | Technicky splněno (rezervace 19–22 `CANCELLED`, sedadla uvolněna); uživatelská úloha `FAIL`, protože UI nemá přehled vlastních rezervací |
