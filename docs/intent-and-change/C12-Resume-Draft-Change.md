# C12 — Resume draft change

← [Navigator](../NAVIGATOR.md) · [Traceability](../TRACEABILITY.md) · Related: [C12 validation execution](../evidence-and-evolution/C12-Validation-Execution.md) · [C02 domain rules](C02-Domain-Rules.md) · [C08 controlled change](C08-Controlled-Change.md) · **Status:** snapshot @ C12 (`a599512`)

Změna reaguje na výsledek úlohy A2 z [C12 validace](../evidence-and-evolution/C12-Validation-Execution.md):
účastník se k rozpracované rezervaci nemohl vrátit, protože UI nemá cestu zpět,
a návrat na výběr sedadel jeho `DRAFT` tiše zrušil.

## Baseline

| Položka | Hodnota |
|---|---|
| **Commit před změnou** | `a599512` (větev `c12-user-validation-execution`) |
| **Schéma** | migrace `reservation.0001` a `reservation.0002` |
| **Odpočet** | jen na krocích Údaje a Souhrn (BR-07); po vypršení přesměruje na výběr sedadel |
| **Počet `DRAFT` na uživatele** | neomezen; GET výběru sedadel ruší vlastní `DRAFT` jen pro dané představení |
| **Testy** | 77/77 |

## New rule

### BR-09 — One active draft per user

Uživatel smí mít nejvýše jednu aktivní `DRAFT` rezervaci napříč všemi
představeními. Počet `CONFIRMED` a `PENDING_APPROVAL` rezervací se neomezuje.

- **Nová rezervace při existující `DRAFT`:** vyžaduje výslovné potvrzení.
  Bez potvrzení služba odmítne vytvoření kódem `draft_exists` a stará `DRAFT`
  zůstane beze změny.
- **Po potvrzení:** stará `DRAFT` přejde v téže transakci do `CANCELLED`,
  její sedadla se ihned uvolní a vznikne nová `DRAFT`. Notifikace se nezapisuje
  (stejně jako u návratu na výběr podle BR-07).
- **Prošlé držení:** pokud starší `DRAFT` už překročila `hold_until`, přejde do
  `EXPIRED` bez potvrzení a s běžnou notifikací `expired`.
- **Databázová pojistka:** podmíněný unikátní constraint `one_draft_per_owner`
  (`owner` pro `status = DRAFT`) odmítne druhou `DRAFT` i při souběhu dvou
  záložek; služba to ohlásí jako `draft_exists`.

BR-07 se nemění: GET výběru sedadel pro **stejné** představení dál ruší vlastní
`DRAFT` (AC-04). Otevření výběru **jiného** představení `DRAFT` nemění.

## UI change

| Místo | Chování |
|---|---|
| **Navbar na každé stránce** | Má-li přihlášený uživatel aktivní `DRAFT`, zobrazí se odpočet (celé minuty) a tlačítko „Zpět k rezervaci“, které vede na krok Údaje. |
| **Kroky Údaje a Souhrn** | Odpočet bez tlačítka; po vypršení přesměrování na výběr sedadel (beze změny). |
| **Ostatní stránky po vypršení** | Odpočet i tlačítko zmizí, bez přesměrování. |
| **Výběr sedadel jiného představení** | Upozornění „Máte rozpracovanou rezervaci na … Pokračováním ji zrušíte.“; tlačítko „Zrušit předchozí výběr a pokračovat“ odešle `replace_draft=1`. |
| **Výběr sedadel stejného představení** | Pokud GET uvolnil vlastní `DRAFT`, zobrazí se zpráva „Předchozí nepotvrzený výběr byl uvolněn.“ |

→ **Superseded (BR-07):** věta „V rezervačních krocích se odpočet zobrazuje
v navbaru“ z [C02](C02-Domain-Rules.md#br-07--fixed-hold-and-return-to-selection-policy)
platí od této změny pro všechny stránky, dokud má uživatel aktivní `DRAFT`.

## Acceptance conditions

| ID | Podmínka přijetí | Test |
|---|---|---|
| AC-06 | Druhá `DRAFT` bez potvrzení je odmítnuta `draft_exists`; první zůstane `DRAFT`. | `test_second_draft_without_confirmation_is_rejected` |
| AC-07 | S potvrzením se předchozí `DRAFT` zruší (`CANCELLED`, sedadla volná, bez notifikace) a vznikne nová; platí i pro stejné představení. | `test_confirmed_replacement_cancels_previous_draft_without_notification`, `test_replacement_on_same_performance_frees_overlapping_seats` |
| AC-08 | Prošlá předchozí `DRAFT` přejde do `EXPIRED` bez potvrzení. | `test_lapsed_previous_draft_expires_without_confirmation` |
| AC-09 | Omezení se netýká potvrzených rezervací ani jiných uživatelů; databáze odmítne druhou `DRAFT` stejného vlastníka a souběh se ohlásí jako `draft_exists`. | `test_confirmed_and_other_users_reservations_are_not_limited`, `test_database_allows_only_one_draft_per_owner`, `test_parallel_draft_constraint_is_reported_as_draft_exists`, `test_current_draft_ignores_lapsed_hold` |
| AC-10 | Navbar ukazuje odpočet a „Zpět k rezervaci“ na ostatních stránkách; na krocích Údaje a Souhrn jen odpočet; bez aktivní `DRAFT` nic. | `test_navbar_shows_timer_and_resume_button_on_other_pages`, `test_reservation_steps_show_timer_without_resume_button`, `test_navbar_is_empty_without_active_draft`, `test_resume_button_leads_back_to_the_draft` |
| AC-11 | Výběr jiného představení ukáže upozornění a potvrzovací tlačítko a `DRAFT` nezmění; odeslání s potvrzením ji nahradí; odeslání bez potvrzení (jiná záložka) se vrátí s chybou a upozorněním. | `test_other_performance_shows_replacement_notice_and_keeps_draft`, `test_confirmed_replacement_cancels_previous_draft`, `test_draft_created_in_another_tab_asks_for_confirmation` |
| AC-12 | Návrat na výběr stejného představení ohlásí uvolnění výběru; bez uvolnění se zpráva neukáže. | `test_returning_to_same_performance_reports_released_selection`, `test_plain_seat_selection_has_no_release_message` |
| AC-05 | Regrese: stávající lifecycle, souběh a frontend beze změny chování. | celá sada `reservation` a `notification` |

## Code change

| Oblast | Změna |
|---|---|
| **Model a migrace** | `UniqueConstraint one_draft_per_owner` v `Reservation.Meta`; migrace `reservation.0003_one_draft_per_owner` |
| **Služby** | `create_reservation(..., replace_draft=False)` zamyká nové představení i představení starých `DRAFT` vzestupně podle `pk`; `_replace_previous_drafts`; read-only `current_draft`; `_atomic_operation` převádí porušení constraintu na `draft_exists` |
| **Pohledy** | `seat_selection` předá `replace_draft`, zobrazí zprávu po uvolnění a předá `other_draft` šabloně |
| **Šablony a statika** | context processor `reservation.context_processors.active_draft`; `navigation.html`, `hold_countdown.html`, `seat_selection.html`; `hold_countdown.js` se načítá v `base.html`; styly odpočtu přesunuty do `style.css` |
| **Testy** | Úprava přípravy dvou testů, které blokovaly sedadla druhou `DRAFT` téhož uživatele (`test_one_occupied_seat_rejects_entire_selection`, `test_create_expires_stale_hold_before_collision_check`); jejich aserce se nemění. 17 nových testů. |

## Out of scope

- Přehled potvrzených rezervací uživatele v UI.
- Zrušení potvrzené rezervace v UI (scénář C2).

## Verification

- `python src/rezervace_divadlo/manage.py test reservation notification`: 94/94.
- `makemigrations --check`: žádné chybějící migrace.
- Ruční kontrola na kopii databáze: navbar na seznamu her, upozornění na výběru
  jiného představení, tlačítko vede na krok Údaje bez tlačítka v navbaru, návrat
  na stejné představení ukáže zprávu o uvolnění.
- Skrytí odpočtu a tlačítka po vypršení mimo kroky Údaje a Souhrn
  (`hold_countdown.js`): `NOT VERIFIED`, ručně ani testem neověřeno.
- Úloha A2 s novým účastníkem na verzi s touto změnou: `NOT VERIFIED`.
  [C12 evidence](../evidence-and-evolution/C12-Validation-Execution.md) zůstává
  měřením na commitu `85b72b9`.
