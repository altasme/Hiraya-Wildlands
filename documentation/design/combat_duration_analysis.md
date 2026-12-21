# Combat duration analysis: why battles get longer with level (director review 2, item 4; KI-DES-017)

Owner: DES. Date: 2026-12-21. **Analysis only; no rule or value changed.** The round-40 limit with an HP-percentage tie-break stays a
**candidate** (P), not an approved rule (**DECISION**, KI-DES-012). Data: `balance/out/duration.md` (`review_runs.py duration --pairs 500`).
Labels: **SIM** = DES prototype simulator (own AI, not `tools/balance_sim`); **P** proposed; **TBD**; **DECISION**. 500 random distinct 3v3 pairs per level, 60-round cap counted as a draw.

## 1. Average battle duration by level (SIM)

| L | mean rounds | median | p90 | > 20 rounds | ≥ 40 rounds | draws (60-round cap) |
|--:|--:|--:|--:|--:|--:|--:|
| 1 | 6.5 | 6 | 10 | 0 % | 0 % | 0 % |
| 5 | 11.2 | 9 | 17 | 6 % | 3 % | 3.0 % |
| 10 | 13.2 | 10 | 23 | 12 % | 3 % | 2.6 % |
| 15 | 19.7 | 13 | 60 | 26 % | 15 % | 12.4 % |
| 20 | 20.2 | 14 | 57 | 30 % | 13 % | 9.8 % |
| 25 | 24.3 | 16 | 60 | 39 % | 21 % | 15.8 % |
| 30 | 25.3 | 18 | 60 | 43 % | 21 % | 16.6 % |

The median fight roughly triples (6 → 18 rounds) and the tail explodes (p90 reaches the cap from L15). Averages hide the tail: it is the 15–20 % of fights
that never end that the round limit handles.

## 2. Root cause: HP grows, damage does not (SIM / arithmetic)

Card damage is `power × ATK ÷ DEF`. Power is fixed per card, and ATK and DEF grow together, so the ratio stays at about 1.0 at every level, while HP keeps growing:

| L | mean HP | mean ATK | mean DEF | ATK ÷ DEF | HP vs L1 | damage per hit, % of target max HP | hits to KO | healing restored ÷ damage dealt |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 46 | 9.8 | 9.8 | 1.00 | ×1.00 | 20.2 % | 5.0 | 0 % |
| 10 | 58 | 15.5 | 15.8 | 0.98 | ×1.27 | 13.7 % | 7.3 | 28 % |
| 20 | 73 | 22.2 | 22.9 | 0.97 | ×1.58 | 10.9 % | 9.2 | 47 % |
| 30 | 87 | 29.0 | 30.0 | 0.97 | ×1.89 | 9.5 % | 10.5 | 55 % |

1. **Hits to KO double** (5.0 → 10.5) because a hit is worth 20 % of an enemy at L1 and 9.5 % at L30. The number of damaging hits per round is steady (about 3), so the fight length follows.
2. **Percentage heals scale with HP, damage does not.** A 15 % Pollen Mend restores about one enemy hit at L10 (≈9 HP against a ≈8 HP hit) but about 1.6 hits at L30 (≈13 against ≈8). Healing restored as a share of damage dealt goes 0 % → 28 % → 55 %.
3. The 1-damage floor is almost never the cause (0–0.4 % of hits).

## 3. Healing relative to incoming damage (SIM)

| L | Side has a healer (01 or 08) | heal restored ÷ damage taken | draws | mean rounds |
|--:|---|--:|--:|--:|
| 10 | yes (625 sides) | 39 % | 4 % | 15.0 |
| 10 | no (375) | – | 1 % | 10.2 |
| 30 | yes (622) | **71 %** | **25 %** | 30.3 |
| 30 | no (378) | – | 3 % | 17.0 |

At L30 a team with a healer restores about 71 % of the damage it takes and a quarter of its fights stall, against 3 % for teams without one. Healing cards are 17 % of all actions at L10 and 27 % at L30
(Pollen Mend alone 17 %). **Caveat:** the AI heals whenever healing restores HP, so it probably over-uses heals; real players may stall less. Stall severity is therefore an upper bound.

## 4. Damage output by team composition (SIM; each team vs the same 60 random teams)

| Team | L | win % | damage per round (% of enemy team max HP) | heal per round (% of own max HP) | mean rounds | draws |
|---|--:|--:|--:|--:|--:|--:|
| starters 01/02/03 | 10 | 58 | 10.3 | 0.0 | 9.6 | 0 % |
| strikers + control 03/04/05 | 10 | 18 | 9.0 | 0.0 | 7.8 | 0 % |
| tanks + healer 06/08/02 | 10 | 78 | 7.5 | 3.3 | 21.3 | 8 % |
| caster + control + striker 07/05/03 | 10 | 63 | 13.2 | 0.0 | 6.9 | 0 % |
| support + striker + caster 01/03/07 | 10 | 92 | 15.5 | 0.0 | 7.2 | 0 % |
| mixed 06/04/07 | 10 | 93 | 14.6 | 0.0 | 8.0 | 0 % |
| starters 01/02/03 | 30 | 62 | 7.8 | 1.1 | 17.2 | 3 % |
| strikers + control 03/04/05 | 30 | 10 | 6.7 | 0.0 | 11.1 | 3 % |
| tanks + healer 06/08/02 | 30 | 76 | 5.5 | 2.8 | **39.8** | **45 %** |
| caster + control + striker 07/05/03 | 30 | 42 | 9.5 | 0.0 | 10.8 | 0 % |
| support + striker + caster 01/03/07 | 30 | 88 | 10.5 | 1.5 | 15.8 | 8 % |
| mixed 06/04/07 | 30 | 72 | 8.7 | 0.0 | 18.0 | 2 % |

Damage per round falls with level for every team (10 → 5–10 % of the enemy team's HP). The long fights come from **tank + healer** teams, which win a lot (76–78 %) *because* the other side cannot finish them:
a composition that wins by not dying is exactly what a stalemate rule must handle without punishing it excessively. Glass-cannon teams (03/04/05) are fast but lose. This is healthy variety, not a call to nerf tanks.

## 5. Card and ability interactions (SIM)

- Action share at L10: Pollen Mend 17.3 %, Plate Bash 13.7 %, Horn Ram 12.0 %, Leaf Dart 9.1 %, Splash Dash 8.0 %; healing cards 17.3 %, guard cards 9.3 %, Basic Attack 4.4 %.
- At L30: healing cards 27.1 % (Pollen Mend 17.5 %, Soft Bloom 8.5 %), guard cards 9.9 %, Basic Attack 1.0 %.
- Best single-hit damage at L30 against an average target (`power × ATK ÷ DEF`, no element): Glimmerbat 21 % of an average L30 HP (87), Hoodfang 19 %, Sailback 16 %, Mudhorn 13 %, Scalewall 12 %, Sparkeel 11 %, Sprigdeer and Stinkbloom 8 %.
  Sprigdeer and Stinkbloom need about 12 of their own best hits to KO an average target; with Guard (−30 %) and Defend (−50 %) on the target a KO takes far longer. **Guard × Defend × heal stack multiplicatively**, which is the interaction behind the tank stalls (review §4).
- Interaction not exercised in this AI: Defend (never used) and Switch/Reposition. A human using Defend raises stall odds further; the limit rule is more necessary, not less.
- Status cards (Poison, Slow, Stun) are used often enough to matter, but their effect is bounded (DoT 8 % of max HP ×3 turns, Stun ≤ 1 turn): they shorten fights slightly and scale with max HP (a good thing).

## 6. Full-team battle performance (SIM; random species, A has six Beasts unless stated; n = 500)

| Setup | L10: A wins | rounds | L25: A wins | rounds |
|---|--:|--:|--:|--:|
| A 3 active + 3 bench vs B 3 total | **96 %** | 12.5 | **87 %** | 24.8 |
| A 2 active + 4 bench vs B 3 total | 75 % | 21.3 | 70 % | 34.9 |
| A 1 active + 5 bench vs B 3 total | 8 % | 25.4 | 14 % | 36.9 |
| control: A 3 total vs B 3 total | 45 % | 13.1 | 50 % | 22.3 |

Bench depth is decisive against a smaller team (+50 points) and fielding fewer than three Beasts is a heavy handicap in team fights (one active loses 86–92 %), even though one active Beast is the **fastest way to level against single wild enemies** (review §2).
Implications: (1) PvP and challenger fights **must define party size** (CR §22: party 6) or depth decides the result; (2) the benching incentive from rule A is real in PvE, but it is not a good strategy against a full-team opponent, which is a healthy tension.

## 7. Round-40 resolution (SIM; limit 40, higher total HP %; same seeds as an unlimited run)

| L | fights | reach round 40 | decided by HP % (count) | margin < 5 pts | 5–20 pts | > 20 pts | exact tie | agrees with the real winner if played to 60 |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 5 | 500 | 1.4 % | 7 | 3 | 1 | 3 | 0 | 100 % of 1 |
| 10 | 500 | 3.8 % | 19 | 3 | 6 | 10 | 0 | 80 % of 5 |
| 20 | 500 | 18.0 % | 89 | 22 | 18 | 49 | 1 | 100 % of 19 |
| 30 | 500 | 24.2 % | 120 | 26 | 22 | 72 | 1 | 93 % of 29 |

Reading: (a) the limit is **inert** below L10 (≤ 4 % of fights) and **active in about a quarter of L30 fights**; (b) about 60 % of decided stalls are clear (> 20 points), ~20 % are within 5 points (fragile, could feel arbitrary); (c) where the
fight would otherwise have finished before round 60 the HP % winner matches the real winner 93–100 %; most other cases would have been 60-round draws, so the limit gives a result where none existed.
Open for the director: PvP draw handling; whether the limit should depend on level (e.g. 40 at L≤10, more later) rather than one number; whether a 5-point margin should count as a draw.

## 8. Experiment: what would fix the root cause? (SIM, **not a proposal**)

Option explored: card damage grows with the attacker's level by ps % per level above 1 (data untouched; engine-level experiment).

| ps | L | mean rounds | p90 | ≥ 40 rounds | draws | damage per hit, % of target HP |
|--:|--:|--:|--:|--:|--:|--:|
| 0 (now) | 10 | 13.2 | 24 | 3 % | 2.8 % | 14.1 |
| 0 | 20 | 20.8 | 60 | 14 % | 10.4 % | 10.8 |
| 0 | 30 | 27.3 | 60 | 26 % | 21.2 % | 9.2 |
| 2 % | 20 | 15.3 | 30 | 7 % | 5.4 % | 14.0 |
| 2 % | 30 | 17.4 | 41 | 10 % | 7.6 % | 13.5 |
| 4 % | 20 | 11.6 | 19 | 4 % | 3.4 % | 18.5 |
| 4 % | 30 | 12.7 | 22 | 6 % | 5.0 % | 18.9 |

A level-scaled damage factor of about 3 % per level would keep damage per hit at roughly the same share of HP at every level (HP is ×1.9 at L30). Other candidate fixes, none tested here beyond the idea:
slower HP growth, flat or damage-linked heals instead of % of max HP, a stronger level-20 card slot (empty in VS-1, KI-DES-008), or higher ATK than DEF growth. Each changes the GDD §6.2 stat model (P) and the data in `data/beasts/` and `data/cards/`; **none is adopted.**

## 9. Findings and decisions

| # | Finding | Status |
|---|---|---|
| 1 | Fights lengthen because HP grows ×1.9 while damage per hit stays flat (hits to KO 5 → 10.5) | SIM; cause established |
| 2 | Percentage heals scale with HP; at L30 healers restore ~71 % of incoming damage and 25 % of such fights stall | SIM (AI caveat) |
| 3 | Tank + healer compositions drive the stalls and also win most; not a reason to nerf | SIM |
| 4 | Bench depth and fielding three Beasts decide full-team fights; party size must be fixed in PvP and challenger rules | SIM, TBD (CR §22) |
| 5 | Round 40 + HP % is inert at low level and active in ~1/4 of L30 fights; 93–100 % agreement with the true winner where comparable | candidate P |
| 6 | Root-cause fix (level-scaled damage, HP growth, heal model) is not decided | **DECISION**, KI-DES-017 |

Not done: no change to `combat_rules.md`, data or the GDD; not re-run on the real engine; human behaviour (Defend, switching) not modelled.
