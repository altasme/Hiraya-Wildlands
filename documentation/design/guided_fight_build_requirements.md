# KI-DES-048: build requirements for the guided first battle and the early encounter band

Owner: DES. Date: 2026-12-22. Status: **D-DES-041 remains approved for the VS-1 build and is not withdrawn (director clarification 2026-12-22, D-DES-046).** The guided first-fight scope is exactly D-DES-041 and is not expanded. (Only the *fixture scenario* N1 is pending separately; see `vfx_fixture_scenarios.md`.) Rules **DIRECTOR-APPROVED FOR THE VS-1 PLAYTEST (D-DES-041), simulation-validated only**; the data-file shape is PROPOSED. This page is the checklist for ENG; the rules are in `guided_first_battle_spec.md` G1–G9 and are not repeated.

## Requirements
| # | Requirement | Source | Acceptance |
|---|---|---|---|
| 1 | Server creates the fixed guided encounter (species by starter, level 2, single Beast, capture allowed) in place of the first rolled forest encounter that appears; encounter chance, pity and steps unchanged | G3, G4 | spec §2 test 1 |
| 2 | Per-account guided state `pending → done / skipped`; up to 3 attempts; a loss, flee or expiry keeps `pending`; cancelling the confirmation uses no attempt | G5, U2 | tests 2, 4 |
| 3 | Early band: first 6 resolved wild encounters take their level uniformly from [max(2, habitat min), 3] | G6, G7 | test 3 |
| 4 | Counter increments once per resolved encounter, also on replayed settlement | D-ENG-041 | test 5 |
| 5 | Same wild-encounter payload as today; no scripted marker; no guided logic in the client | G8, G9 | UI shows species and level only |
| 6 | Data in a file, not code: `data/onboarding/…` (name and schema are ENG's; DES supplies the values of spec §3 once the schema exists) | spec §3 | validator passes |
| 7 | Hint H3b appears when the card dock first opens in the guided fight (text in `vs1_first_session.md`) | G8 | play |
| 8 | Starter data in force: Sprigdeer 44/10/9/10, Leaf Dart cost 2 / power 14 | D-DES-041 | existing tests green |
| 9 | New-player order for the playtest build: create Tamer → choose starter (₱300 sandbox) → [starter kit, **only if the director approves DD-1**] → forest → guided fight → capture | `vs1_first_session.md` | S-1 dry run |

## Dependencies
- **ENG:** schema/file name for the onboarding data (request: tell DES the path); an ENG task ID (none yet).
- **Director:** DD-1 for requirement 9's kit step. Without capsules the guided fight can still be won but capture (H5/H6) cannot be done.
- **Evidence so far:** engine simulation only: the three guided paths win 100 % (about 4.4 / 2.1 / 3.0 rounds); no server build, no play.
## Not decided
Whether the habitat banner mentions the first encounter; telemetry events for the guided state (R-DES-009).
