# AP combo re-pricing — PROPOSAL with real-engine simulation (DES, 2026-12-28)

Status: **PROPOSED. Nothing is approved, built or changed in live data.** Combos themselves (AP_COMBO_v2) are not approved. This answers QA's relayed request "reprice the cards first" (Director, relayed, not typed in the DES session): a price proposal for multi-card turns, tested on the real engine. Files: `documentation/design/combat/ap_combo_sim/` (patch, script, raw output).

## 1. Method (so the numbers can be checked)
- Real combat engine and real `/data` from backend `eng/security-s1-s2-sand` @5946bc1 (includes D-DES-097 steps 1–3: Wait, 1 AP basics, 8 signatures). Scratch copy only.
- Scratch patch `engine_multi_card_sim.patch` adds AP_COMBO_v2 rules: several cards per turn, each card once per turn, AP paid per card, regeneration once at turn start, Wait/Switch/Flee/Capsule only as first action, cooldowns of cards used this turn do not count down that turn, new End Turn command. Optional "+1 AP per extra card" tax (option B). It is **not** the production engine.
- AI: the engine's own card valuation, plus a **saving planner** (`des_sim.ts`): looks 3 turns ahead, may bank AP, respects cooldowns, plays buff-before-attack. Profile `aggressive` only. NPC battles (kind `npc`): **no round cap**, so 40+ round fights are counted as they happen (stopped at round 120).
- Scenarios: 1v1 at L5, L12, L20, all 56 pairings × 12 seeds (672 battles per cell); 3v3 L12, 80 random team pairs (small sample: ±3 points on the 40+ rate).
- Metrics: median rounds, share of fights with 40+ rounds, Specials (the 8 signatures) cast per fight, share of Beast turns with 2+ cards, **largest single-turn damage** (95th percentile / maximum), and **one-turn KO** (a full-HP Beast fainting inside one enemy turn; share of fights with at least one). Average max HP at L12 is 60 (L20 72).

## 2. What the simulation says
| Variant | L12 1v1 rounds · 40+% · Specials/fight · KO-in-1-turn% · turn dmg p95/max | L20 1v1 (same) | 3v3 L12 (same) |
|---|---|---|---|
| **R0 today** (1 card/turn) | 7 · 7.1 · 5.0 · 0 · 38/45 | 8 · 7.4 · 5.1 · 0 · 38/44 | 13 · 8.8 · 13.0 · 3 · 45/46 |
| R1 combos, current values | 5 · 3.6 · **0.26** · 0 · 35/46 | 6 · 10.7 · **0.33** · 0 · 36/45 | 9 · 7.5 · 4.5 · 0 · 46/51 |
| A convex curve only (8/18/30/46/65 DE for 1–5 AP), signatures unchanged | 7 · 11.0 · **0.30** · 0 · 37/45 | 8 · 14.3 · 0.34 · 0 · 37/44 | 14 · 12.5 · 4.5 · 3 · 49/60 |
| B +1 AP per extra card, current values | 6 · 7.1 · 1.1 · 4 · 44/53 | 7 · 4.2 · 1.7 · 3 · 43/56 | 11 · 8.8 · 10.1 · 0 · 46/53 |
| Same prices as P1 but signatures stay 4 AP | 7 · 14.3 · 0.46 · 0 · 29/33 | 9 · 10.7 · 0.54 · 0 · 31/44 | 15 · 20.0 · 5.9 · 0 · 43/46 |
| **P1 proposed, AP cap 4** | 6 · 7.1 · 2.8 · 2 · 43/51 | 8 · 10.4 · 3.6 · 0 · 44/50 | 10 · 5.0 · 10.9 · 3 · 48/51 |
| P1 with AP cap kept at 6 | 6 · 7.1 · 2.8 · **8** · 49/59 | 8 · 7.1 · 3.6 · 4 · 53/62 | 11 · 6.3 · 11.3 · 3 · 51/57 |
At L5 (no Specials yet) the largest turn is 26–28 under P1 against 20–23 today, no one-turn KOs, and 40+ round fights are 2–4 % (today 7.7 %).
Share of turns with 2+ cards: P1 40–47 % (1v1), 33 % (3v3); B 24–26 % (1v1), 10 % (3v3).

Findings, in order of importance:
1. **With combos and today's values the signatures disappear** (0.26 Specials per 1v1 fight vs 5.0). With +2 AP and one 1 AP basic available, the AI spends its AP every turn and never reaches 4 AP.
2. **A convex price curve does not fix it** (A: 0.30). **Correction to my review (e055f2e):** I argued "the cheapest card wins on damage per AP". The sim shows the real brake is that each card can be used once per turn and a Beast has only four cards, so cheap cards cannot be spammed. What kills the Special is its **4 AP price against +2 AP income**, not the curve. Option A as I described it should be dropped.
3. **What works (P1):** lower the damage of all non-signature attack cards by about 13–25 % (more at the high end) because a turn now carries more cards, and make signatures cost **3 AP** instead of 4 (power ×0.85, cooldown 2 unchanged). Fight length, long-fight rate and Specials per Beast turn return close to today's.
4. **Burst is the new risk.** Largest single-turn damage rises from 45 to 51 (max HP 60, 85 % of a full bar) and full-HP one-turn KOs appear (2 % of L12 1v1 fights, 0 % at L20, 3 % in 3v3, the same as today's 3 %). Keeping the AP cap at 6 raises one-turn KOs to 8 % (L12 1v1): **P1 needs the cap lowered to 4.** Cap 4 still allows a signature (3) plus a basic (1) in one turn.
5. **Long fights (40+ rounds):** they come from a fixed handful of pairings, not from random drift. Today's L12 stalls are Sprigdeer–Scalewall and Glimmerbat–Stinkbloom (24 of 24 seeds each, 7.1 % of the 56 pairings). **P1 stalls exactly the same two pairings**; other variants move them (R1 gives Scalewall–Stinkbloom, A also adds Sprigdeer–Stinkbloom). All involve a high-DEF/low-ATK or healing Beast, so QA's 7 % → 14 % is a few pairings changing places. Pricing does not fix them; the wild 40-round draw covers wild battles only. NPC, Warden, POI-guard and PvP stay uncapped (**decision for the Director, not asked now**).
6. **B is the cheapest change** (no re-pricing, one extra rule) and its 3v3 numbers are close to today's (10.1 Specials, median 11, 40+ 8.8 %). Its price: fewer real combos (10 % of 3v3 turns) and 1v1 Specials still low (1.1).

## 3. PROPOSED values for P1 (only if the Director approves combos and picks P1)
Values are `power`; damage-equivalent = power × 1.2 (reference attacker ATK 12 vs DEF 10).
- **Price curve (DE, non-signature attacks):** 1 AP 8 · 2 AP 14 · 3 AP 21 · 4 AP 28 · 5 AP 36 (today 10.8 / 16.8 / 24 / 32.4 / 42).
- **All Beasts:** AP cap 6 → **4** (`max_ap`); AP income +2 and 4 AP on turn 1 unchanged.
- **Signatures:** cost 4 → **3**, cooldown 2, power ×0.85, effects unchanged.
| Card | AP | power now → proposed | Card | AP | power now → proposed |
|---|---|---|---|---|---|
| Leaf Dart, Horn Ram, Petal Slap, Plate Bash, Star Mote, Static Bite, Tail Lash | 1 | 9 → 7 | Splash Dash | 2 | 14 → 12 |
| Venom Spit | 1 | 8 → 6 | Veil Pierce | 2 | 12 → 10 |
| Echo Plate, Mud Guard | 2 | 6 → 5 | Murk Charge, Murk Spray | 2 | 10 → 8 |
| Fang Strike | 2 | 8 → 7 | Rile Up | 2 | 9 → 8 |
| Ground Stomp | 3 | 10 → 9 | Shock Coil | 3 | 8 → 7 |
| Verdant Tempest (Sprigdeer) | 4 → 3 | 11 → 9 | Seismic Ruin (Mudhorn) | 4 → 3 | 12 → 10 |
| Venomous Eclipse (Hoodfang) | 4 → 3 | 20 → 17 | Breaker Crest (Sailback) | 4 → 3 | 12 → 10 |
| Stormcoil (Sparkeel) | 4 → 3 | 14 → 12 | Bastion Protocol (Scalewall) | 4 → 3 | 0 (unchanged) |
| Miasma Bloom (Stinkbloom) | 4 → 3 | 7 → 6 | Starfall Sigil (Glimmerbat) | 4 → 3 | 13 → 11 |
Unchanged: every card with `power` 0 (Pollen Mend, Soft Bloom, Bloom Haze, Sprout Guard, Iron Guard, Rune Boon), heal percentages, status values and durations.
Not re-priced (known gap): **Stun, Slow, Guard, Empower** are worth more in a turn with several cards (a Stun now removes a whole combo turn). The whole-battle sim shows no problem at the values above, but this was not tested on its own.

## 4. What is NOT done / limits
- DES-written saving AI, `aggressive` profile only; defensive/elemental profiles, PvP (human players save AP differently) and Warden/NPC loadouts of 4 identical-level Beasts were not simulated. A different AI may give different numbers.
- Single-turn damage is measured on the damage events of one Beast's turn; Empower/element stacking is included, crits do not exist.
- Level range: L5, L12, L20 only; species stats unchanged; no catch-up for Beasts below the signature unlock level.
- Not verified: client End Turn flow, timers, saved battles, EXP `actions` (turns, not cards), the engine in production, ENG's build `ac352e8`. No data, rule or card file was changed.
- Option C (keep one card per turn) needs none of this.

## 5. Decisions needed (Director)
1. Combos at all? (C = no; B = minimal; P1 = full.)
2. If P1: AP cap 6 → 4 and signatures 4 → 3 AP (changes approved D-DES-097 step 3 values).
3. NPC/Warden/PvP round cap: not asked; recommend tracking only.
