# Guided first fight and early band: implementation specification (D-DES-041)

Owner: DES. Date: 2026-12-21. Status: **director-approved for the VS-1 playtest (DD-2b, DD-2c, 2026-12-21)**; every number is a PROPOSED balance value, not CLIENT-APPROVED, and is validated by simulation only (not by human play). Implements `starter_parity.md` §6. **No quest system is used or needed** (quests are deferred, D-DES-023).
Why this is a spec and not a data change: `data/_schema/habitat.schema.json` has `additionalProperties: false` and `data/_schema/` is ENG's. DES therefore cannot add fields; ENG adds the schema and the rule. DES supplies the exact values below.

## 1. Rules (RFC 2119)
| ID | Rule |
|---|---|
| G1 | The account stores `wild_encounters_resolved` (integer, starts 0) and `guided_fight_state` (`pending` / `done` / `skipped`, starts `pending`). Both live on the account, server-side |
| G2 | `wild_encounters_resolved` increases by 1 when a wild encounter **resolves**: win by KO, capture, loss, flee or expiry. A pending encounter (shown, not yet fought) and a cancelled confirmation do not count, and a cancelled one stays Pending and is never rerolled (approved U2–U6, D-DES-038) |
| G3 | **Guided fight.** If `guided_fight_state = pending`, the account owns a tamed starter (the species bought with `sku_starter_beast`) and the next wild encounter check in `hab_dense_forest` succeeds, the server creates a fixed encounter instead of a rolled one: species from the table in G4, **level 2**, capture allowed, single Beast. Encounter chance, pity and `min_steps_after_battle` are unchanged (they still decide *when* it appears) |
| G4 | Table (starter -> fixed wild Beast it beats; element cycle Venom > Flora > Terra > Venom): `beast_ph_01` PH_Sprigdeer -> `beast_ph_02` PH_Mudhorn · `beast_ph_02` PH_Mudhorn -> `beast_ph_03` PH_Hoodfang · `beast_ph_03` PH_Hoodfang -> `beast_ph_01` PH_Sprigdeer. The fixed table must live in data (proposed file in §3), never in code |
| G5 | The guided fight resolves as a normal fight with a normal reward. It adds no EXP, BC, stat or damage help. On a win or capture `guided_fight_state = done`. On a loss, flee or expiry it stays `pending` and the same fixed encounter is offered at the next successful check, up to **3 attempts**; after the third unsuccessful attempt it becomes `skipped` and the account plays on with normal rolls |
| G6 | **Early band.** While `wild_encounters_resolved < 6`, every wild encounter in a habitat takes its level uniformly from `[max(2, habitat min level), 3]` instead of the habitat range (forest: 2 or 3; river: 3). Species, rarity and everything else roll normally. The guided fight counts as encounter 1 (its level 2 is inside the band). From the 7th encounter the habitat's own `level_range` applies |
| G7 | Cave encounters are never inside the band: the cave needs the Warden first, and by then the counter is at least 6. If a future build opens the cave earlier, the band does not apply to a habitat whose minimum level is above 3 |
| G8 | The pre-battle confirmation (approved U2/U3) shows the guided encounter exactly like any other: species and level only. Nothing marks it as scripted. The hint **H3b** is shown when the card dock first opens in a guided fight: "This Beast is weak to your element. Use your first card." (names the card) |
| G9 | The wild-encounter payload sent to the client is the same message as today; only the server's choice of species and level changes. The client contains no guided-fight logic |

## 2. Acceptance tests for ENG (server integration)
1. New account, starter 01: first successful forest check returns species 02, level 2; starters 02 and 03 return 03 and 01.
2. Lose the guided fight twice and win the third: state is `done`, not `skipped`. Lose three times: `skipped`, 4th encounter rolls normally (and is inside the band).
3. Counter: encounters 1–6 return levels in {2,3} in the forest and 3 in the river; encounter 7 can return up to 7 (forest) over many seeds.
4. Cancelling the confirmation keeps the encounter Pending, keeps the counter and the fixed species and does not consume an attempt.
5. Replaying the settlement of a resolved encounter (idempotent, D-ENG-041) does not increment the counter twice.
6. An account without a tamed starter (not possible in the intended flow) gets a normal rolled encounter and the counter still runs.
7. Capture is allowed in the guided fight and uses the normal capture formula.

## 3. Proposed data (for ENG to schema; DES will add the file once the schema exists)
```json
{
  "id": "onboarding_vs1",
  "comment": "PROPOSED (D-DES-041). Director-approved for the VS-1 playtest build; simulation-validated only; NOT client-approved.",
  "guided_fight": { "habitat": "hab_dense_forest", "level": 2, "max_attempts": 3,
    "by_starter": { "beast_ph_01": "beast_ph_02", "beast_ph_02": "beast_ph_03", "beast_ph_03": "beast_ph_01" } },
  "early_band": { "encounters": 6, "level_min": 2, "level_max": 3 }
}
```
## 4. Simulation evidence (engine; not human play)
**Guided paths (player L1 vs wild L2, 100 runs each; `balance/out/final_guided_paths.md`)**
| Path | win % | average rounds |
|---|--:|--:|
| PH_Sprigdeer -> PH_Mudhorn | 100 | 4.4 |
| PH_Mudhorn -> PH_Hoodfang | 100 | 2.1 |
| PH_Hoodfang -> PH_Sprigdeer | 100 | 3.0 |
Before the retune the Sprigdeer path was **0 %**: the guided fight only works because of S-1/S-2.
**After the guided fight: the early band for the post-win level**
| Starter (level) | vs L2 pool | vs L3 pool |
|---|--:|--:|
| beast_ph_01 (L2) | 62 | 24 |
| beast_ph_01 (L3) | 90 | 63 |
| beast_ph_02 (L2) | 52 | 26 |
| beast_ph_02 (L3) | 70 | 47 |
| beast_ph_03 (L2) | 66 | 42 |
| beast_ph_03 (L3) | 72 | 65 |
First-hour campaigns for the three paths, applied data (`final_A/B/C.md`, 600 simulated accounts): see `starter_parity.md` §10.
Not verified: the real server flow, the client hint, capture in the guided fight, a human player.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-041) |
