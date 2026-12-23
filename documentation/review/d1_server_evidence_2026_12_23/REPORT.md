# D1 full-loop evidence (ENG-02, ENG-03, ENG-05) — SERVER LEVEL ONLY

2026-12-23 · ENG · code commit `0cfd5ec` (server) + the Godot demo-taming button in the commit that adds this file · Node `v26.15.1` · Godot `4.8-stable` (client tests only) · data = `data/` as on `main` (region_ph_01 layout v2, npc_ph_01..04, 8 Beasts, 24 cards).

**Proof level: automated bot on the real server code and real data (DES level 2). It is NOT a Godot run and NOT a human playthrough.** A passing server run does not show that the Godot client can play the journey: the client has no party screen, post-battle panel, Healing Potion UI or Tamer Center interaction yet (known gaps D2/D3). No gameplay data or rule was changed to make a step pass.

## How to repeat
```bash
# Postgres running (see documentation/TECHNICAL_ARCHITECTURE.md); from the repo root
cd server && npm ci
TEST_DATABASE_URL=postgres://postgres:postgres@127.0.0.1:5432/postgres REQUIRE_DB=1 D1_COMMIT=$(git rev-parse --short HEAD) \
  D1_EVIDENCE_DIR=../documentation/review/d1_server_evidence_2026_12_23 \
  npx vitest run tests/d1_full_loop.test.ts tests/demo_taming_switch.test.ts tests/capsule_consumption.test.ts
```
Runs are deterministic: three repeated runs gave identical results. Output: `d1_server_run.json` (every encounter, step, total and negative case) and `server_test_output.txt` (14 tests passed). Client suite (separate, GdUnit4): `cd client && GODOT_BIN=<godot 4.8> ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test`.

## The bot (a player stand-in, not a tuned optimiser)
Walks tile by tile through the real world service (collision, encounters, Scout sight); fights with the highest-power card; throws a capsule only at a species it does not own, after wearing the Beast below 55 % then 40 %; flees from Beasts 2+ levels above the team or after 60 commands in one battle; rests at the Tamer Center (recovery timers are real data seconds; the test only moves the due time) below 70 % HP; sets the formation by a fixed rule (toughest front, hardest hitter back, then the other orderings for attempts 2 and 3). Hunting lane: dense forest x28–36, y36 (reachable without the Scout).

In-game minutes are a PROPOSED model, not a measurement: 0.26 s a step, 4 s a player command, 6 s a battle intro/outro, recovery = data seconds. Raw counts are in the JSON so DES can re-derive.

## Nine steps (three free starters; encounters = resolved wild encounters, forest only)
| # | Step | Starter beast_ph_01 | Starter beast_ph_02 | Starter beast_ph_03 |
|--:|---|---|---|---|
| 1 | Free starter + kit (3 capsules, 1 potion) | pass · 0 enc · 0 min | pass | pass |
| 2 | Guided first encounter | pass · 1 enc · 1.2 min | pass · 1 · 1.0 | pass · 1 · 1.1 |
| 3 | First six wild encounters L2–3 | pass · 6 enc (L2,2,2,3,3,3) | **not reached** | pass · 6 enc (L2,2,2,2,3,3) |
| 4 | Starter developed; two more captured | starter L5; captured 02 L2, 08 L2 · 8.3 min | **BLOCKED** (see F1) | starter L5; captured 01 L2, 08 L3 · 8.0 min |
| 5 | All three tamed via demo switch, developed by field use | pass · 28 enc · 28.8 min | – | pass · 24 enc · 30.5 min |
| 6 | Team L7 | pass (7,7,7) | – | pass (7,7,7) |
| 7 | Recovered at the Tamer Center | pass · 570 s wait | – | pass · 900 s wait |
| 8 | Scout defeated, Warden challenged | pass | – | pass |
| 9 | Warden defeated, gate open, Glimmer Hollow (48,4) | pass · attempt 1 · 32.8 min | – | pass · attempt 1 · 35.4 min |
| | Totals | 34 wild encounters · 42.2 min (model) | 13 enc · 25.8 min when blocked | 29 enc · 56.8 min |

Step 7 note: one Beast is set to 1 HP by the test to give the Center work; every other recovery in the runs came from real battle damage (21–24 recoveries per run).
Earlier bot versions that did not choose capture targets reached step 9 with duplicate-species teams and lost all three Warden attempts at L7 (starters 02 and 03, one team each); the shipped bot's species rule avoids that, but the finding stands as F3.

## Negative cases
| Case | Actual outcome |
|---|---|
| One Beast at L10 vs the Warden | **Loses 12 of 12** (12 fresh Tamers); gate flag never set. As expected. |
| Same three Beasts at L5 vs the Warden | **Wins 7 of 12** (default formation, fresh HP). **Does not match the "L5 loses" expectation; see F2.** |
| Demo switch off: taming refused | 403 `demo_taming_disabled`; the Beast row (state, obtained_via, version) is identical before and after. |
| Switch cannot be enabled in production | `DEMO_TAMING=1 HIRAYA_ENV=production` → the API process exits 1 with "DEMO_TAMING=1 needs HIRAYA_ENV to be one of local, demo, test (got "production"): it is never allowed in production". Also refused for `NODE_ENV=production` and unknown values (unit tests). |

## Findings for DES and the director (ENG does not change these)
- **F1 capsule scarcity.** The free kit gives 3 capsules and the server data has no capsule source. Capturing two Beasts needs two successful throws out of three; with starter beast_ph_02 the bot used all three for one capture (13 encounters) and step 4 cannot continue. This is the already-open KI-DES-026 finding (2), now shown on real data. Options are DES/director decisions (more capsules, a source, or a higher capture rate).
- **F2 L5 Warden win rate.** DES's simulation predicted about 5 % at L5; with this bot the starter trio at L5 wins 58 % (7/12). Either the simulation's policy is weaker than a reasonable player, or the L5 gate is looser than intended. DES to re-run the simulation with this policy; no data was touched.
- **F3 duplicate-species teams lose.** A team of one species repeated (e.g. two beast_ph_02) lost three Warden attempts at L7 in earlier bot runs. A player who captures whatever appears can be stuck at the Warden; the guided hint does not say to collect different species.
- **F4 wild beast_ph_08 out-heals weak attackers** (a lone beast_ph_02 L8 could not finish an L7 beast_ph_08 in 900 commands). The bot now flees after 60 commands; a player would too, but nothing in the UI says why the fight does not end.
- **F5 (fixed, ENG).** Essence Capsules were never deducted from the inventory when thrown (found while running D1). Fixed in `collection/src/service.ts` (`spendCapsules`, same transaction as the battle result) with `tests/capsule_consumption.test.ts`. Thrown capsules are now consumed whether or not they hold, as `data/items/item_essence_capsule.json` states. This makes F1 real; before the fix capsules were infinite.

## Not done / not proven
Godot run of the journey; human playtest; party screen, post-battle panel, Healing Potion UI and Tamer Center interaction in the client; Android (Redmi 14C) and Windows; a runnable D1 ZIP (the existing ZIP baselines do not contain the demo-taming button or the capsule fix); objective line. Never read this report as "demo ready".
