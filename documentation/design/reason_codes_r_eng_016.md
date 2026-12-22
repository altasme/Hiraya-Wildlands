# R-ENG-016: player-facing wording for the 25 outstanding reason codes

Owner: DES. Date: 2026-12-22. Status: **PARTIALLY APPROVED 2026-12-22 (D-DES-045): messages 1–3 and 5–25, the unknown-code fallback and the acceptance criteria are director-approved (class I, final English; Filipino wording TBD). Message 4 `not_adjacent` is HELD**: ENG must first confirm whether it is player-visible; if it is, DES proposes wording that communicates a failed move without implying the player moved incorrectly. Implementation by ENG is not yet requested as a tracked requirement beyond the approved text. The 11 codes already applied (D-ENG-047) and `network` are in `vs1_first_session.md` §5 and are not changed.
Rules: plain, no blame, at most about 60 characters, no technical term or code on screen, no hidden-rule leaks. `{t}` is the remaining time when the server sends `retryAtMs` ("2 h 5 min", "40 min"); with no time the text ends "later". Where an ID is shown the species name comes from data, never the id (F-4). Filipino text is a separate task (TBD, native reviewer).
Meaning column was checked against the server source on 2026-12-22 (`core/encounter/rules.ts`, `npc.ts`, `world/service.ts`, `battle/service.ts`, `core/combat/engine.ts`); behaviour in a running game is not verified.

| # | Code | Player-facing message | Context (when it appears) | Where shown |
|--:|---|---|---|---|
| 1 | `blocked` | You can't go that way. | step into a blocked rectangle | overworld toast |
| 2 | `occupied` | Someone is standing there. | another entity on the tile | toast |
| 3 | `out_of_bounds` | That is the edge of the map. | step outside the region | toast |
| 4 | `not_adjacent` | Move one step at a time. | step is not exactly one tile (client bug or lag) | toast |
| 5 | `gated` | This way is closed for now. | Cave Gate before `flag_ph_warden_defeated` | toast at the gate |
| 6 | `locked` | This Tamer isn't ready to battle you yet. | NPC `requires` flag missing | NPC prompt |
| 7 | `done` | You have already beaten this Tamer. | Warden rematch mode `once` | NPC prompt |
| 8 | `cooldown` | This Tamer will battle you again in {t}. | 24 h rematch not elapsed | NPC prompt |
| 9 | `in_battle` | Finish your current battle first. | items, shop or recovery used during a battle | toast |
| 10 | `too_far` | Move closer first. | NPC or discovery place not adjacent, or other region | toast |
| 11 | `no_tamer` | Create your Tamer first. | no Tamer on the account | toast |
| 12 | `no_beasts` | You need a healthy, tamed Beast first. | battle started with an empty or fully fainted party | pre-battle |
| 13 | `npc_unavailable` | This Tamer can't battle right now. | availability not ok and no more specific code was shown | NPC prompt |
| 14 | `poi_unavailable` | There is nothing to find here right now. | discovery place used up or not open | toast |
| 15 | `unknown_npc` | That Tamer isn't here. | NPC id not in data | toast |
| 16 | `unknown_poi` | There is nothing here. | POI id not in data | toast |
| 17 | `unknown_region` | This area isn't available. Try again later. | region has no data (server error 500) | full-screen notice |
| 18 | `battle_in_progress` | Finish your current battle or encounter first. | another battle or unresolved encounter exists | toast |
| 19 | `battle_not_started` | Confirm your formation to start the battle. | command sent before the formation is confirmed | battle screen |
| 20 | `battle_over` | This battle has ended. | command after the end | battle screen |
| 21 | `not_your_turn` | It's not your turn. | command during the foe's turn | battle screen |
| 22 | `invalid_battle` | This battle can't be started. Try again. | bad battle configuration | toast |
| 23 | `not_supported` | That isn't available in this test build. | PvP or disabled overworld feature | toast |
| 24 | `unknown_position` | That position can't be used. | client sent a position key outside Front/Mid/Back | formation screen |
| 25 | `beast_not_ready` fallback | That Beast can't be placed: it is fainted or resting. | species name unavailable (with a name the approved line stays: "{A} can't be placed: it is fainted or resting.") | formation screen |

## Acceptance criteria
1. A test (ENG) triggers every code above and asserts the exact text; no raw code or "Beast Ph 04" appears.
2. `cooldown` shows a time when `retryAtMs` exists and "later" otherwise.
3. No text names a rule the player cannot see (no AI, RNG or hidden probability).
4. Unknown future codes still show "That did not work. Try again." and are logged.
## Not decided
Filipino wording; sound/animation on errors; whether `not_adjacent` is ever player-visible (it normally indicates a client fault).
