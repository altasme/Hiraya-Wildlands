# Progression — EXP, stat growth, species stats (DES-007)

Status: **PROPOSED** (D-09, D-22, D-DES-011) unless a line says CLIENT-APPROVED.
Data: `data/beasts/beast_ph_01…08.json`, `data/combat/params.json`.
Verification: the **DES prototype simulator** (`documentation/design/balance/proto_sim.py`), not the
real engine. Re-run on `tools/balance_sim` (ENG-009) when it exists. Results: `balance/report.md`.

## 1. What is fixed and what is tunable

| Item | Status | Source |
|---|---|---|
| Harvest levels 10 and 30; level cap 30 | CLIENT-APPROVED | GDD §6.2 |
| No Tamer EXP; only Beasts level | CLIENT-APPROVED | GDD §0.1 |
| `exp_to_next(L) = 20 + 6 × L²` | PROPOSED in the GDD (§6.2) | `params.json` |
| Battle EXP `floor(enemy_level × exp_yield / 5)` per defeated or captured enemy, split among surviving participants | PROPOSED | CR-18 |
| Stat growth `stat(L) = base + floor(growth_tenths × (L−1) / 10)` | PROPOSED | CR-09 |
| Rarity lift Common +0 / Rare +5 / Epic +10 % of the base-stat total | PROPOSED | D-22 |
| Species base stats, growth, `exp_yield`, capture % | PROPOSED | this file |

## 2. EXP table (from the formula, integer)

| L | EXP to next | Cumulative EXP to reach L |
|--:|--:|--:|
| 1 | 26 | 0 |
| 2 | 44 | 26 |
| 3 | 74 | 70 |
| 4 | 116 | 144 |
| 5 | 170 | 260 |
| 6 | 236 | 430 |
| 7 | 314 | 666 |
| 8 | 404 | 980 |
| 9 | 506 | 1,384 |
| 10 | 620 | **1,890** |
| 12 | 884 | 3,256 |
| 15 | 1,370 | 6,370 |
| 20 | 2,420 | 15,200 |
| 25 | 3,770 | 29,880 |
| 29 | 5,066 | 46,844 |
| 30 | — | **51,910** |

The full table is derived from `params.json` (`exp_to_next`), so it is not stored as a second data file.

## 3. Species stats (HP / ATK / DEF / SPD)

Base stats follow the budget `hp/4 + atk + def + spd` = **40** Common, **42** Rare, **44** Epic (exactly the
D-22 lift). Growth totals are about 24–25.

| Beast | L1 | L5 | L10 | L20 | L30 |
|---|---|---|---|---|---|
| 01 PH_Sprigdeer | 44/10/9/10 | 49/12/11/13 | 56/14/15/18 | 70/19/22/27 | 84/24/29/36 |
| 02 PH_Mudhorn | 56/8/11/7 | 64/10/14/8 | 74/13/19/10 | 94/19/28/14 | 114/25/37/18 |
| 03 PH_Hoodfang | 36/13/7/11 | 40/17/9/13 | 45/22/11/17 | 55/32/16/24 | 65/42/21/31 |
| 04 PH_Sailback | 40/10/8/12 | 44/12/10/15 | 50/16/13/19 | 62/23/19/27 | 74/30/25/35 |
| 05 PH_Sparkeel | 36/10/8/15 | 40/12/10/19 | 45/16/12/24 | 55/23/17/34 | 65/30/22/44 |
| 06 PH_Scalewall | 52/8/15/6 | 58/10/19/7 | 66/12/25/9 | 82/17/37/13 | 98/22/49/17 |
| 07 PH_Glimmerbat | 40/13/9/12 | 44/16/11/15 | 49/21/13/19 | 59/30/18/27 | 69/39/23/35 |
| 08 PH_Stinkbloom | 64/8/11/7 | 72/10/14/9 | 83/12/18/12 | 105/17/26/18 | 127/22/34/24 |

`exp_yield`: Common 100, Rare 180, Epic 300. Capture base %: Common 45, Rare 30, Epic 15 (CR-16).
All species: `max_ap` 6, three cards unlocked at L1/5/12 (KI-DES-008 still open).

> **Update 2026-12-21:** the pacing figures in this section counted one enemy per battle; with the 1.15 enemies per battle used in
> `progression_balance_review.md` they are about 15 % faster (three Beasts to L10 in ~49 forest battles). The director kept the EXP formula and Option A (survivors);
> see `progression_decision_summary.md`. The L30 target is a director decision (KI-DES-015).

## 4. Time targets (PROPOSED)

Assumption: ~30 battles per hour of play (one wild enemy per battle; 15% chance of two, `wild_two_chance_percent`).
A team of three active Beasts splits EXP, so the team needs 3 × 1,890 EXP for three Beasts at L10.

| Goal | Target | Result with these numbers |
|---|---|---|
| Three Beasts to L10 on forest enemies (L2–7, avg ~L5, yield 100 = 100 EXP) | about 1.5–2.5 h | **~57–71 battles ≈ 2 h** |
| Same, on cave/river enemies (L8–12, Rare yield 180 = 288–432 EXP) | much faster | 13–20 battles |
| One Beast alone (others benched) | n/a | ×3 faster, see §6 |
| Three Beasts to L30 | about 15–25 h total | forest: ~1,500+ battles (**too slow**); cave L12 Rare: ~360 battles ≈ 12 h; see §6 |

An earlier draft used `exp_yield` 40/70/120. The sim-free EXP arithmetic showed ~118 forest battles to L10
for three Beasts, so the yields were raised ×2.5 instead of changing the GDD formula (`exp_divisor` stays 5;
GDD §6.2 and the test vectors in `combat_rules.md` §25 are unchanged).

Provisional wild levels (DES-009 decides): forest L2–7, river/lake L3–8, cave L5–12.

## 5. Tuning done with the sim (what changed from the first draft)

| Change | Why (sim evidence, `balance/report.md`) |
|---|---|
| Heal cards lowered: Soft Bloom 20→10 %, Pollen Mend 30→15 %, Bloom Haze 20→8 % | A tank + healer pair could not be killed (heal ≥ damage): 100 % draws at the 60-round cap |
| 07 Glimmerbat: ATK 15→13, HP 36→40, DEF 8→9 (budget stays 44); growth ATK 10→9 | 1v1 win rate ~93 % was too dominant even for an Epic |
| 02 Mudhorn: ATK 9→8, SPD 6→7 (budget stays 40) | starter tank won ~100 % of its 1v1s against 5 of 7 opponents |
| `exp_yield` ×2.5 | EXP pacing (§4) |

Healing is now below the DES-006 heuristic value (ratios 0.33–0.5 in `cards.md` §4). The heuristic counts
HP restored as damage-equivalent 1:1, which the sim shows over-values healing when damage per hit is low.

## 6. Flags for the director (not decided here)

1. **No stalemate rule.** Two teams that cannot out-damage each other's healing never finish
   (`balance/report.md` §2: Arcane/Mecha/Flora mirror 100 % draws). PROPOSED fix, not written into
   `combat_rules.md` until approved: a round cap (e.g. 40) after which the side with more remaining HP %
   wins. KI-DES-012.
2. **L30 is far away with VS-1 enemies.** Wild L12 enemies give ~360 team-battles to L30. Reaching L30 is
   a post-VS-1 content question (higher-level habitats); not solved by raising yields.
3. **Benching speeds levelling ×3.** EXP is split among survivors (CR-18), so one active Beast levels
   three times faster. Accepted for VS-1; a PROPOSED rule such as "EXP split among all participants,
   fainted included" is a decision for later.
4. **No level-gap scaling.** A L30 Beast farming L3 enemies still gets full EXP. This is bot-friendly;
   a scaling rule would be PROPOSED and is not implemented.
5. **Element advantage is ~58–60 %, just under the 60–70 % target** because the multipliers (125/80) are
   CLIENT-APPROVED-adjacent and variance is only 90–110 %. See the report §3; no table change.
6. **Challenger level.** A same-level challenger loses 100 % to the starters. About one level of offset
   moves the win rate by ~20–40 points; challenger level is a DES-009 value (see report §4).

## 7. What to do next

- ENG-009: run `tools/balance_sim` on `data/` and compare with `balance/report.md`.
- DES-008: faucet/sink numbers use the fight length and HP loss in the report.
- DES-009: create habitat files with the exact IDs `hab_dense_forest`, `hab_river_lake`, `hab_cave`
  (the 9 validator warnings go away) and set the challenger team and levels.
