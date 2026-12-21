# BC and drop rewards — analysis (DES-008, phase 1; director review 2, item 5)

Owner: DES. Date: 2026-12-21. **Director approved the §4 structure on 2026-12-21 (D-DES-014); amounts, `bc_yield`, capsule price and prices stay TBD/PROPOSED.** Original status: analysis and a proposed structure only. No BC amount is final, no data file is written, EXP is untouched
(the director decided: no EXP level-gap scaling). Labels: **CA** · **P** PROPOSED · **SIM** (prototype, `review_runs.py bc`, `balance/out/bc.md`) · **TBD** · **DECISION**.
Goal (from the director): remove risk-free low-level farming **without penalising exploration or collection**.

## 1. What is fixed
| Item | Status |
|---|---|
| BC sources: quests, defeating wild Beasts, boss raids, exploring, selling items/materials | CA (GDD §10.2) |
| BC uses: consumables, crafting, equipment upgrades, Beast training, healing, NPC services | CA; VS-1 implements quest, battle and exploration rewards and consumable/healing spending (P) |
| Amounts, prices, sinks "balanced during development" | CA (so every number below is mine to propose) |
| Healing Potion 500 BC | CA price; heals 30 % of max HP is P (D-DES-010) |
| Essence Capsule: BC consumable, price in data | CA system, **price TBD (P)** |
| Beasts do not regenerate; Trainer Center recovery takes time and costs nothing (30 s per damaged Beast, 2 min per fainted, P) | CA principle, times P |
| BC and BE are separate ledgers, no automatic conversion | CA |

## 2. Inputs measured (SIM, team 02/03/01, wild forest enemies, n = 300 per row)
**Attrition is low**, so potions are an emergency sink, not a routine one:

| Player L | enemy gap | team HP lost per battle | potion-equivalents per battle | rounds |
|--:|--:|--:|--:|--:|
| 10 | 0 | 9 % | 0.94 | 3.9 |
| 20 | 0 | 11 % | 1.07 | 5.2 |
| 20 | 10 | 3 % | 0.29 | 2.5 |
| 20 | 15 | 1 % | 0.05 | 1.7 |
| 30 | 0 | 7 % | 0.71 | 6.0 |
(A potion heals 30 % of **one** Beast's HP; buying one per battle would cost 500 BC per battle, so players will wait at the Trainer Center instead. The Trainer Center is the main recovery loop; potions are the convenience.)

**Capsules per capture** (P chance formula): Common 2.2 at full HP, 1.5 at 50 % HP; Rare 3.3 / 2.2; Epic 6.7 / 4.5 (B2 table).

**Farming index** (L20 team; BC per hour relative to on-level fighting, time = 80 s + 5 s per round):

| gap | O1 flat BC per battle | O2 proportional to enemy level | O3 = O2 with gap damping | HP lost |
|--:|--:|--:|--:|--:|
| 0 | 100 | 100 | 100 | 11 % |
| 5 | 107 | 80 | 80 | 8 % |
| 10 | 114 | 57 | 29 | 3 % |
| 15 | 120 | 30 | 8 | 1 % |

**Finding:** with flat rewards (O1), farming enemies 15 levels below is **20 % more BC per hour** than on-level play, at 1 % HP loss, and the fights are faster. That is the risk-free farm.
Making the reward proportional to the enemy's level (O2) already removes the incentive (30 % at gap 15). Gap damping (O3) closes it further but also cuts the reward for returning to low areas (alts, collectors, new teams).

## 3. Options compared
| Option | Idea | Farming | Exploration / collection | Verdict (P) |
|---|---|---|---|---|
| O1 | Flat BC per battle | worst: faster and safer than on-level (+20 %) | neutral | reject |
| **O2** | BC per defeated enemy grows with enemy level and species rarity (`floor(enemy_level × bc_yield ÷ 5)` style, `bc_yield` data per species) | self-limiting (30 % at gap 15) | neutral; rare species pay more, rewarding hunting them | **adopt as the base** |
| O3 | O2 × gap damping on BC (free up to gap 5, −10 points per extra level) | strongest (8 % at gap 15 with floor 25 %) | hurts returning players and alts if applied to everything | adopt **only with exemptions** (§4) and a high floor (25 %) |
| O4 | Fatigue: reward drops with kills per hour per species/area | strong, but punishes dedicated play and hunting a rare spawn | penalises collection (many attempts needed for Epic) | reject |
| O5 | One-time bonuses: first defeat of a species, first capture of a species, first visit of a landmark/POI, quest steps | no farm possible (once) | **rewards exploration and collection directly** | **adopt, never damped** |
| O6 | Drops independent of gap | farmable | neutral | adopt only with damped **chance** (§5) |

## 4. Structure — APPROVED by the director 2026-12-21 (D-DES-014); amounts TBD (P, all amounts TBD; "R" = BC for one on-level battle at the player's level band)
1. **Base battle BC (O2):** per defeated wild enemy, `bc = floor(enemy_level × species.bc_yield ÷ 5)`; `bc_yield` is a per-species data field (Common < Rare < Epic), set in DES-008 data. No BC for fleeing, defeat, or captured enemies? **TBD** (a capture gives the Beast; proposed: a captured enemy pays no BC).
2. **Gap damping on repeat battle BC only (O3):** `m = clamp(100 − 10 × (gap − 5), 25, 100) %` with `gap = average active level − enemy level`; floor 25 % so low areas stay worth something. Rounding down; `bc ≥ 1`.
3. **Never damped (exploration and collection protected):**
   - first defeat of each species per Tamer (one-time, O5);
   - first capture of each species (collection), and captures themselves (a capture has no BC, its reward is the Beast);
   - landmark/POI discovery, exploration objectives, quests, Tamer-battle and challenger rewards (first defeat);
   - items found in the world (one-time or timed respawn, TBD).
4. **Why not damp EXP:** the director kept the EXP formula; EXP per hour is already self-limiting (29–58 % at gap 15, review §5), so the farm that remains is BC and drops, which is where damping sits.
5. **Anti-bot / fatigue:** not proposed here; **DECISION** for later (it affects dedicated players).

Effect on the farming index (L20 team): proportional + damping gives 100 / 80 / 29 / 8 for gap 0 / 5 / 10 / 15. Exploration objectives, first-time rewards and quests are unaffected by that column.

## 5. Drops (P, small in VS-1)
Crafting, equipment and materials are later milestones (CA, not removed; GDD §10.2). VS-1 drops are limited to **consumables** (e.g. Healing Potion). Proposed: drop **chance** follows the same damping as BC (so low-level farming does not yield potions),
drop **value** does not change, and rarer species drop more. Concrete tables arrive with DES-009 (habitat/encounter data) and are TBD.

## 6. Faucet / sink sheet in units of R (P; no BC number invented)
| Per hour at 30 battles/hour (P) | Faucet | Sink |
|---|--:|--:|
| Battle BC on-level | 30 R | |
| Capsules: 3 captures/h × ~2 capsules × capsule price | | ≈ 12 R at price 2 R (P ratio) |
| Potions (emergency, about 1 per hour) at 500 BC | | ≈ 10 R (500 BC at R ≈ 50) |
| Quests and first-time bonuses | one-time, TBD | |
| Net | ≈ +8 R per hour (about a quarter of the faucet) | left for later sinks: crafting, upgrades, training, services (CA, later milestones) |

Proposed ratios to calibrate in DES-013: capsule price ≈ **2 R** (a Common capture costs about 3–4 battles of income, an Epic about 9 R at 50 % HP); a Healing Potion (500 BC, CA) should be about **10 R** so potions stay a convenience, which means **R ≈ 50 BC** as a starting point (P, TBD). These are starting ratios, not final values.

## 7. Findings and decisions
| # | Finding | Status |
|---|---|---|
| 1 | Flat BC makes low-level farming 20 % better per hour than on-level and nearly free of damage | SIM |
| 2 | BC proportional to enemy level removes the incentive; damping with a 25 % floor and exemptions removes the rest | P, **DECISION** |
| 3 | One-time first-defeat / first-capture / discovery rewards protect exploration and collection | P |
| 4 | Potions are a convenience sink; Trainer Center time is the main recovery loop | SIM (attrition 1–11 % per battle) |
| 5 | BC amounts, capsule price and `bc_yield` are TBD; start from R ≈ 50 BC and the ratios above and calibrate with play-tests | TBD |
| 6 | Anti-bot/fatigue limits | **DECISION**, later |

Next (DES-008 phase 2, after approval of §4): write `data/` for capsule/potion prices, `bc_yield` per species and first-time bonuses; this needs a small schema change from ENG (`bc_yield`, one-time reward entries) — request R-DES-007.
