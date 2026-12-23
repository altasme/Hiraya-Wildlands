# D1 full-loop evidence (ENG-02, ENG-03, ENG-05) — SERVER LEVEL ONLY (updated for the 2026-12-23 D1 priorities)

2026-12-23 · ENG · code commit recorded in `d1_server_run.json` (`header.commit`) · Node `v26.15.1` · data = `data/` as on `main`.

**Proof level: automated bot on the real server code and real data (DES level 2). NOT a Godot run, NOT a human playthrough.** No Warden, Beast, card, rate or economy data was changed. Raw data: `d1_server_run.json`; test output: `server_test_output.txt`.

## How to repeat
```bash
cd server && npm ci
TEST_DATABASE_URL=postgres://postgres:postgres@127.0.0.1:5432/postgres REQUIRE_DB=1 D1_COMMIT=$(git rev-parse --short HEAD) \
  D1_EVIDENCE_DIR=../documentation/review/d1_server_evidence_2026_12_23 \
  npx vitest run tests/d1_full_loop.test.ts tests/demo_taming_switch.test.ts tests/capsule_consumption.test.ts tests/free_starter_kit.test.ts
```
Deterministic (seeds are fixed per run: `seed_start` below). About 80 s. Client suite (separate, GdUnit4): `cd client && GODOT_BIN=<godot 4.8> ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test`.

## What changed in this update
- **Demo-only five-capsule kit** (director): `data/economy/starter_kit_demo.json` (5 capsules + 1 potion, grant id `starter_kit_demo_v1`) is read by the API **only while the demo switch is on**, which is refused in production; the shipped `starter_kit.json` (3 capsules) is untouched. Both kits are run below.
- **Matrix:** 3 starters x 2 kits x 3 seed sets = 18 full journeys (previously 3).
- **Warden retries rotate all six formations** (first three by the fixed rule, then the other permutations); DES standard stays "within three attempts".
- **Negative cases:** L10 single Beast; L4 default formation; L5 in each of the six formations; switch off; production refusal.

## Nine steps: 18 runs
Result: **13 of 18 runs complete all nine steps** (1 of them only after more than three Warden attempts), **3 blocked at step 4** (capsules exhausted before two captures), **2 blocked at step 9** (the Warden won every one of six formations). In-game minutes are the PROPOSED model (0.26 s a step, 4 s a command, 6 s a battle frame, recovery = data seconds), not a measurement.

| Starter | Kit | seed_start | Result | Wild enc. | Capsules thrown | Model min | Warden attempts (v/d) |
|---|---|--:|---|--:|--:|--:|---|
| beast_ph_01 | demo5 | 4000 | pass | 34 | 3 | 42.2 | v |
| beast_ph_01 | demo5 | 104000 | BLOCKED step 4 | 6 | 5 | 13.3 | - |
| beast_ph_01 | demo5 | 204000 | pass | 27 | 2 | 35.4 | v |
| beast_ph_01 | shipped3 | 4000 | pass | 34 | 3 | 42.2 | v |
| beast_ph_01 | shipped3 | 104000 | BLOCKED step 4 | 4 | 3 | 9.6 | - |
| beast_ph_01 | shipped3 | 204000 | pass | 27 | 2 | 35.4 | v |
| beast_ph_02 | demo5 | 4000 | pass | 34 | 2 | 42.2 | v |
| beast_ph_02 | demo5 | 104000 | pass on attempt 4 (over the 3-attempt standard) | 44 | 5 | 67.2 | dddv |
| beast_ph_02 | demo5 | 204000 | pass | 33 | 2 | 43.4 | ddv |
| beast_ph_02 | shipped3 | 4000 | pass | 34 | 2 | 42.2 | v |
| beast_ph_02 | shipped3 | 104000 | BLOCKED step 4 | 5 | 3 | 12.2 | - |
| beast_ph_02 | shipped3 | 204000 | pass | 33 | 2 | 43.4 | ddv |
| beast_ph_03 | demo5 | 4000 | BLOCKED step 9 | 32 | 2 | 60 | dddddd |
| beast_ph_03 | demo5 | 104000 | pass | 40 | 3 | 59.3 | v |
| beast_ph_03 | demo5 | 204000 | pass | 27 | 2 | 32.3 | v |
| beast_ph_03 | shipped3 | 4000 | BLOCKED step 9 | 32 | 2 | 60 | dddddd |
| beast_ph_03 | shipped3 | 104000 | pass | 40 | 3 | 59.3 | v |
| beast_ph_03 | shipped3 | 204000 | pass | 27 | 2 | 63.7 | v |

Step 7 note: one Beast is set to 1 HP by the test to give the Center work; every other recovery came from real battle damage.

## Negative cases (actual outcomes)
| Case | Actual outcome |
|---|---|
| One Beast at L10 vs the Warden | **loses 12 of 12**; gate flag never set |
| Same three Beasts at L4, default formation | **wins 1 of 12** |
| Same three Beasts at L5, all six formations x 4 Tamers | **wins 2 of 24**; per formation below |
| Demo switch off: taming refused | 403 `demo_taming_disabled`; the Beast row is identical before and after |
| Switch cannot be enabled in production | `DEMO_TAMING=1 HIRAYA_ENV=production` exits 1 ("never allowed in production") |

| L5 formation front/mid/back (01 Sprigdeer, 02 Mudhorn, 03 Hoodfang) | Wins |
|---|---|
| 01/02/03 | 2 of 4 |
| 01/03/02 | 0 of 4 |
| 02/01/03 | 0 of 4 |
| 02/03/01 | 0 of 4 |
| 03/01/02 | 0 of 4 |
| 03/02/01 | 0 of 4 |

## Findings for DES (ENG changed nothing)
- **F1 capsule scarcity persists with five capsules.** With the five-capsule kit one seed set still blocks at step 4 (starter 01: five thrown, one capture); the three-capsule kit blocks in more seed sets. Capture needs luck; no capsule source exists.
- **F2 L5 Warden result, refined.** The earlier 7/12 came from the default formation (front 01, mid 02, back 03): that one formation wins about half the time at L5 (2 of 4 here, 7 of 12 earlier); the other five formations won 0 of 20. Across all six formations L5 wins 2 of 24 (about 8 percent), close to DES's earlier 5 percent estimate; the default formation is the outlier. L4 default won 1 of 12. Samples are small.
- **F3 duplicate-species teams lose; F3b** one seed set (starter 03) lost all six formations at L7 with a 03/08/01 team, so a level-7 team is not a guaranteed win.
- **F4 a wild beast_ph_08 can out-heal a weak attacker.** The bot flees after 60 commands; nothing tells a player why the fight does not end. The 40-round wild-battle cap is NOT implemented: it waits for DES to document the exact draw-resolution behaviour.
- **F5 fixed (ENG):** Essence Capsules are consumed when thrown (earlier commit, `capsule_consumption.test.ts`).

## Not done / not proven
Godot run of the journey; human playtest; post-battle panel, objective line (in progress); live Town v2; D1 ZIP; the 40-round cap (waits for DES); Android (Redmi 14C) and Windows. Never read this report as "demo ready".
