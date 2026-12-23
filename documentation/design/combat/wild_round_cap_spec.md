# Wild battle round cap and draw (director decision F4, D-DES-087)

Owner: DES. 2026-12-23. **Approved by the director: a 40-round cap for WILD encounters that ends in a draw. Not approved: any cap for the Warden, NPC Tamer or POI-guard battles (separate approval needed). Implementation: NOT started** (R-ENG-033). The value 40 is the director-approved proposal; everything below that restates existing rules is existing behavior, and the few choices marked **(P)** are DES proposals inside the approved scope for ENG to confirm.

## 1. Why
A wild Beast that out-heals its attacker (Pollen Mend, `beast_ph_08`) stalls forever: the server has no round limit (D1 evidence F4, 900 commands without a result). Flee exists but a player gets no reason why the fight does not end.

## 2. Rule
- Applies to `kind = wild` battles only: habitat encounters and POI wild fights (the guided first fight too, which is wild).
- Round counter: the engine's existing `round`. When **round 40 has finished** (the end-of-round step of round 40, after statuses and AP regeneration) and neither side has won, the battle ends at once with outcome **`draw`**. A win, defeat, capture or flee that happens during round 40 still wins over the cap. (P) "Round 40 finished" means the 41st round does not begin.
- Not applied to NPC, Warden, POI-guard or PvP battles: those keep no cap until separately approved.
- The cap is a configuration value (`wild_round_cap`, default 40) in combat params, not a literal in code.

## 3. Effects of a draw (every line is the existing `fled` treatment unless stated)
| Aspect | Draw behavior |
|---|---|
| Battle result | new outcome `draw`; battle status ends; no winner |
| EXP | **none** (EXP is paid at victory or capture only, CR-18 X9) |
| Rewards (BC, items) | **none** |
| Capture | **not eligible after the draw**: the wild Beast is gone and no Beast is gained. Capture attempts during the 40 rounds work normally; a capture in round 40 succeeds and ends as `captured` |
| Capsules | already thrown capsules stay spent (the F5 fix consumes a capsule per throw); a draw refunds nothing |
| Beast HP | **persists as it was at the end of round 40** (CR-19 HP persists, no auto regeneration); fainted Beasts stay fainted; AP, statuses, cooldowns and Defend reset (CR-19) |
| Recovery | damaged or fainted Beasts recover at the Tamer Center as after any fight; a draw adds no extra penalty or cost, and Healing Potions still work |
| Tamer | returns to the overworld at the saved position with the standard 2 s no-encounter, sight-immunity window (CR-19). No Tamer Center return (that is for defeat only) |
| Wild Beast | removed; it can be met again later by a new roll. It is **not** a defeat of that species: no kill record |
| Encounter counters | counts as a resolved wild encounter (`wild_resolved + 1`, early band counter moves, same as flee); pity resets as for any encounter |
| Guided first fight | a draw counts as not won: `guided_attempts + 1`, like a defeat or flee, up to the existing maximum |
| Quests and flags | nothing is set; a draw never satisfies a "win" objective |
| Statistics and logs | battle log ends with `battle_end` outcome `draw`; evidence and playtest sheets count draws separately from losses |
| Protocol, client | new result value `draw` in the battle result message; the client shows the draw text and returns to the world |

## 4. Text (PROPOSED)
`ui.result.draw` = "The fight was a stalemate. {beast_name} slipped away." (not shown with a reward). Result panel shows no EXP. Hint when round 30 is reached (P, one line, dismissible): "This fight is dragging on. You can flee, or switch your Beasts." Keys to be added to `text/prototype_strings_v1.json` when the rule is implemented.

## 5. Tests to expect (ENG implements; DES lists, does not write ENG tests)
T-CAP40-1 round 40 with no winner gives `draw`; T-CAP40-2 a kill in round 40 is a victory, not a draw; T-CAP40-3 capture success in round 40 is `captured`; T-CAP40-4 draw: no EXP, no rewards, HP persists, capsules not refunded, recovery works; T-CAP40-5 NPC and Warden battles never draw (round 41 and beyond continue); T-CAP40-6 `wild_resolved` and the guided-attempt counters move; T-CAP40-7 the same seed gives the same draw round (determinism); T-CAP40-8 the cap value comes from params; T-CAP40-9 starter-02 rerun with several seeds against wild `beast_ph_08` ends in victory, defeat, flee or draw and never exceeds 40 rounds.

## 6. Open, not decided
Pollen Mend stays at 15 % and L5 (director). Reassess only after the cap exists and starter-02 has been rerun with several seeds. Warden and NPC caps need their own approval. Whether a draw should give a tiny EXP consolation is **not** proposed (no economy change).

## 7. DES confirmations answering ENG's dependency request (R-ENG-033, H-ENG-0112; D-DES-091)
(a) **Confirmed:** a draw on a POI wild fight is treated exactly like a flee: the POI is **not** used up (no `poi_state` use) and can be tried again. A stalemate earns nothing, so this opens no exploit. Habitat wild fights: no counter other than `wild_resolved` moves (section 3).
(b) **Confirmed:** the round-30 hint is client-only text (PROPOSED, `ui.hint.round30`); the server only knows the cap (default 40) and the `draw` result.
(c) **Confirmed:** `battle_settlements.outcome` gets a new migration that allows `draw`; the result protocol gains the value `draw`; ENG chooses the migration shape. No other state, ledger, reward or flag is written on a draw.
Still not approved: any cap on Warden, NPC Tamer, POI-guard or PvP battles. The wording keys are in `text/prototype_strings_v1.json` (`ui.result.draw`, `ui.hint.round30`, status PROPOSED). ENG may implement now; no further DES input is needed.

## 7a. Explicit answers to ENG's three questions, restated with settlement implications (D-DES-101, 2026-12-23)
These repeat section 7 so they sit in one place; **DECISIONS** are the DES game-rule answers; nothing here changes an approved value. The wild-only 40-round cap itself was **approved by the director** (D-DES-087); the draw texts are PROPOSED.
| Q | Answer (DECISION) | Settlement implication |
|---|---|---|
| (a) POI wild fight ending in a draw | counts like a flee: the discovery location is **not used up** and can be tried again (Eel Pool is once-only on a win or capture; a draw leaves it available) | no `poi_state` use row; no flag; no reward |
| (b) the round-30 hint | **client-only** text (PROPOSED `ui.hint.round30`); the server knows only the cap and the `draw` result | none; no protocol field |
| (c) settlements | `battle_settlements.outcome` allows `draw` (new migration; `0015_battle_settlements.sql` today allows victory, defeat, fled, captured); the result message gains the value `draw` | one settlement row with outcome `draw` and the result JSON; **no** BC, BE, EXP, item, referral or purchase ledger row; capsules thrown stay spent; Beast HP persists as at round 40; no kill record |
Expected draw behaviour in one line: round 40 ends with no winner, the wild Beast leaves, the player gets nothing and loses nothing beyond what the fight already cost, and returns to the overworld with the standard 2 s quiet window. A kill or a capture in round 40 resolves as victory or captured, not a draw. The cap never applies to Warden, NPC, POI-guard or PvP battles.
**Tests:** the expected cases are T-CAP40-1 to 9 in section 5 (ENG implements). `tools/des_check/wild_cap_contract.test.ts` (DES) is a contract check that stays **skipped until the migration exists** and then asserts the schema accepts `draw` and rejects an unknown outcome; it proves nothing about the cap until ENG implements it.
