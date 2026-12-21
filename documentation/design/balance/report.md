# Balance report — DES prototype simulator (DES-007)

Status: **PROPOSED, non-authoritative.** Produced by `proto_sim.py` (Python, own implementation of
`combat_rules.md`), not by `tools/balance_sim` (ENG-009, not built). Re-run there before trusting any figure.

Reproduce (repo data, seed 1, 2,000 runs per line):

```bash
python3 -I documentation/design/balance/proto_sim.py mirror     --level 10 --runs 2000 --seed 1
python3 -I documentation/design/balance/proto_sim.py element    --level 10 --runs 2000 --seed 1
python3 -I documentation/design/balance/proto_sim.py challenger --level 10 --runs 2000 --seed 1
python3 -I documentation/design/balance/proto_sim.py roster     --level 10 --runs 200  --seed 1
```

Known limits: one AI profile for both sides (value heuristic from `cards.md` §4; never uses Defend or
Switch/Reposition; picks the lowest-HP ally to heal); no capture, flee or items; teams are formed from the
8 VS-1 Beasts only; battle cap 60 rounds (a capped fight counts as a draw = 0.5 win). Python's `random`
replaces the named PCG streams, so results will differ in detail from the real engine.

## 1. Mirror matches (target 45–55 %, PROPOSED)

Side A win rate with identical teams (A and B use the same team; the difference is SPD tie-breaks and RNG).

| Team | L5 | L8 | L10 | Avg rounds (L10) | Draws (L10) |
|---|---|---|---|---|---|
| starters 01/02/03 | 50.1 % | 49.6 % | 48.8 % | 7.7 | 0 % |
| river+cave 04/05/06 | 49.4 % | 48.4 % | 46.9 % | 16.5 | 0 % |
| forest 01/03/08 | 48.6 % | 49.4 % | 50.6 % | 20.2 | 10 % |
| caster+tank 07/06/08 | 50.0 % | 50.1 % | 50.0 % | 60.0 | **100 %** |

**Result:** win rates are inside 45–55 %. **Problem:** the caster+tank team is a stalemate (§2).

## 2. Stalemate finding (needs a rule, KI-DES-012)

After both Arcane Beasts faint, Scalewall (tank, def 25 at L10, Plate Bash power 14) and Stinkbloom
(Pollen Mend 15 % of 83 HP) on each side deal about 7 per hit and heal about 8–12 per cast. Neither side
can win; 60 rounds pass. Lowering heals (20/30/20 % → 10/15/8 %) shortened the forest team's fights (average 42 → 20 rounds, 10 % draws left) but not for tank+healer pairs, because the cause is the mix of
damage-over-DEF and healing, not just the healing number. Changing stats until it stops would hide a
rules gap, so the sim leaves it visible. PROPOSED fix, awaiting director approval, not in `combat_rules.md`:
a round cap (e.g. 40) after which the side with more total remaining HP % wins.

## 3. Element advantage (target 60–70 %, PROPOSED)

Random 3v3 teams from the roster at equal level; "favored" = the team with the higher summed
element-matchup score (attacker modifier minus defender modifier over all 9 pairs). Pairs with a score of
0 are skipped; teams with identical members are skipped.

| Level | All pairs | Large edge (\|score\| > 100) | Small edge |
|---|---|---|---|
| 5 | 58.8 % | 62.6 % (n=462) | 57.7 % |
| 8 | 58.1 % | 60.8 % (n=462) | 57.3 % |
| 10 | 58.6 % | 60.4 % (n=462) | 58.0 % |

**Result:** just under the 60 % floor for all pairs, in range (60–63 %) for clear matchups. Not tuned
further: the multipliers 125 / 80 / 100 come from GDD §7.4 and variance is 90–110 %. If the director wants
60 % overall, the PROPOSED levers are a narrower variance (e.g. 95–105) or larger element multipliers
(which would change a CLIENT-APPROVED table: needs approval). KI-DES-013.

## 4. Starter team vs a regional challenger (target 40–60 %, PROPOSED)

Starters 01/02/03 vs provisional challenger 04/06/05 (DES-009 sets the real one). Starter win rate with
the challenger at **starter level + offset**:

| Starter level | +0 | +1 | +2 | +3 | +4 | Avg rounds (+0) |
|---|---|---|---|---|---|---|
| 5 | 100 % | 52 % | 32 % | 3 % | 0 % | 8.0 |
| 8 | 100 % | 99 % | 80 % | 9 % | 2 % | 8.0 |
| 10 | 100 % | 98 % | 91 % | 42 % | 11 % | 8.0 |

**Result:** same-level challengers are far too weak, and the curve is steep (about 1 level ≈ 20–40
points). The 40–60 % target is met at roughly **+1 level at L5** and **+3 levels at L10** (L8 sits
between +2 and +3). Challenger teams including Glimmerbat (07) swing hardest (17 % at L5, 77 % at L10).
Input for DES-009: set challenger levels from this table.

## 5. 1v1 matrix (L10, informational)

1v1 is almost deterministic (variance is only 90–110 %), so it measures matchup and role, not team play.

```
         01    02    03    04    05    06    07    08
   01     -     0     0    12     0     0     0     0
   02   100     -   100    90   100    91     5     2
   03   100     0     -    56    14     5     0   100
   04    88    10    44     -     0    38    36    11
   05   100     0    86   100     -     0    12    50
   06   100     9    95    62   100     -     0    50
   07   100    95   100    59    88   100     -   100
   08   100    98     0    89    50    50     0     -
average: 01 2% · 02 70% · 03 39% · 04 32% · 05 50% · 06 59% · 07 92% · 08 55%
```

Notes: 01 (support) cannot win alone, which is intended for a support role but it is a starter, so a new
player's first solo fights need care (DES-009/DES-010). 02 (tank starter) is still the strongest starter
in 1v1 (70 %). 07 (Epic) wins ~92 % of 1v1s: acceptable for an Epic but near the upper edge.

## 6. Inputs for DES-008 (economy)

Fight length (rounds) at L10: starter team vs challenger +3 about 9–10; forest mirror about 20 rounds. Rounds
and HP lost per fight are not yet exported per side; add them in ENG-009 before pricing potions.

## 7. What changed in the data because of these runs

See `progression.md` §5. Everything else in `data/` is untouched.

## 8. Validation pass (director directive) — see `progression_balance_review.md`

`review_runs.py` adds the EXP, distribution, rarity, stalemate, level-gap and challenger analyses; raw outputs are in `balance/out/*.md`.
Corrections to this report: §4 "provisional challenger" results hold only for starter order 01/02/03 and are formation-dependent (review §6);
the stalemate recommendation (round 40 + HP % tie-break) and the progression pacing numbers (1.15 enemies per battle) are in the review.
`proto_sim.py` gained participant tracking, a variable number of active slots, an experimental `rules` option and a no-target guard; with no rules it reproduces §1–§5 above.

## 9. Follow-up analyses (director review 2)
`review_runs.py` modes `econ`, `duration`, `bc` add the economy, combat-duration and BC-farming analyses; outputs `balance/out/{econ,duration,bc}.md`; documents `economy_progression_impact.md`, `combat_duration_analysis.md`, `bc_rewards_analysis.md`. `proto_sim.py` now records damage, heal, hits, 1-damage floors and card usage per fight and supports the experimental `ps` (level-scaled damage) rule; with no rules it reproduces the numbers above.
