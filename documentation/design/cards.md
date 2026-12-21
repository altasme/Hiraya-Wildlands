# Cards and Statuses — VS-1 (DES-006)

Owner: Game Design (DES). Task: DES-006. Data: `data/cards/*.json` (25 files) and `data/statuses/*.json`
(6 files), both passing `npm run validate:data`. Rules they feed: `combat_rules.md` CR-05…CR-12, CR-23.
Roster they belong to: `vs1_roster.md`; Beast briefs: `beast_briefs/` (card *concepts*).

**Status:** every number here is **PROPOSED** (D-09, D-DES-009). Nothing in this file is CLIENT-APPROVED
except what the GDD already fixes: each Beast has its own cards (GDD §8.6, CA), the card categories (CA),
the element modifiers (CA), and the existence of per-Beast AP (CA). The model "fixed loadout, up to 4
equipped, unlock by level" is PROPOSED. Card sources other than level unlock are **Q-C2** (TBD).
Names are placeholders (`PH_`). The task is split from the 3-file guideline as follows: one document, one
group of 25 card files, one group of 6 status files (content data counts as a file group, like Art's asset batches).

## 1. Pricing model (PROPOSED)
One action per turn and +2 AP per turn means a Beast can sustain about 2 AP of spending per turn, and
may save AP up to the cap (6) for a bigger card. The curve below prices damage by AP cost; Basic Attack
(cost 0) is the floor everyone always has.
| AP cost | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Power | 6 | 9 | 14 | 20 | 27 | 35 |
Saving AP pays off slightly: alternating a cost-4 card with a Basic Attack averages (27+6)/2 = 16.5 per
turn versus 14 for a cost-2 card every turn. VS-1 cards use costs 1–3 only; costs 4–5 stay free for later content.

**Modifiers to the curve (design rules):**
| Card kind | Rule |
|---|---|
| Bypass (`row_back`, `any`) | power x0.85, rounded (the player gets to pick the target) |
| `all_enemies` | power per target about x0.6, plus a 1-turn cooldown |
| Applies a status | power reduced so the status is "paid for" (see value column) |
| Heal | cost 1 = 10%, cost 2 = 15%, all allies cost 3 = 8% each (max HP, capped at max, CR-23). Lowered from 20/30/20 in DES-007: higher heals made tank+healer teams unkillable (`balance/report.md` §2) |
| Team-wide (`all_allies`) | cost 3, or cost 2 with a cooldown of 2, so it cannot be repeated every turn |
| Defend | is an **action**, not a card (CR-06, CR-12). No card file exists for it; Basic Attack has `card_basic_attack` with `always_available` |

**Why Guard and Empower come with a hit.** Defend (0 AP, -50% until the Beast's next turn) already beats a
pure self-Guard card (-30% for 2 turns), and +20% damage for 2 turns is worth less than just attacking. So
single-target self buffs are attached to a weak attack (Mud Guard, Echo Plate, Rile Up), and the pure buffs
affect the whole team (Iron Guard, Rune Boon). If the sim shows another picture, change the data, not the code.

## 2. Statuses (`data/statuses/`, GDD §8.9, unchanged values)
| ID | Kind | Percent | Duration (holder's turns) | Notes |
|---|---|---:|---:|---|
| `status_burn` | dot | 6 | 3 | tick order 1. **No VS-1 card applies it** (no Pyro Beast); kept so ENG-008 tests all six |
| `status_poison` | dot | 8 | 3 | tick order 2 |
| `status_stun` | skip_turn | — | 1 | |
| `status_guard` | damage_taken | 70 | 2 | damage x70/100 |
| `status_empower` | damage_dealt | 120 | 2 | damage x120/100 |
| `status_slow` | speed | 70 | 2 | from the next round |
Timing, refresh and no-stacking rules: `combat_rules.md` CR-11. Applying a status from a card always
succeeds (no resist roll in VS-1; a resist or accuracy mechanic would be a new rule, not added).

## 3. Cards by Beast (unlock levels 1 / 5 / 12; the level-20 slot is empty in VS-1)
`target` is the CR-08 type. **Clip** is the presentation clip (asset spec §3.2): `attack` for contact
strikes, `cast` for ranged or magical use. The card schema has no clip field, so this column is the
source for ENG-011 until ENG adds one (R-DES-005).
| Beast | Unlock | Card ID | Name | Element | Cost | Power | Target | Cooldown | Effects | Clip |
|---|---|---|---|---|---:|---:|---|---:|---|---|
| `beast_ph_01` PH_Sprigdeer | L1 | `card_leaf_dart` | PH_Leaf Dart | Flora | 2 | 14 | `priority` | — | — | `cast` |
| `beast_ph_01` PH_Sprigdeer | L5 | `card_sprout_guard` | PH_Sprout Guard | Flora | 2 | 0 | `ally` | — | Guard | `cast` |
| `beast_ph_01` PH_Sprigdeer | L12 | `card_soft_bloom` | PH_Soft Bloom | Flora | 1 | 0 | `ally` | — | heal 10% max HP | `cast` |
| `beast_ph_02` PH_Mudhorn | L1 | `card_horn_ram` | PH_Horn Ram | Terra | 2 | 14 | `priority` | — | — | `attack` |
| `beast_ph_02` PH_Mudhorn | L5 | `card_mud_guard` | PH_Mud Guard | Terra | 2 | 6 | `priority` | — | Guard on self | `cast` |
| `beast_ph_02` PH_Mudhorn | L12 | `card_ground_stomp` | PH_Ground Stomp | Terra | 3 | 10 | `all_enemies` | 1 | — | `cast` |
| `beast_ph_03` PH_Hoodfang | L1 | `card_venom_spit` | PH_Venom Spit | Venom | 2 | 12 | `row_back` | — | — | `cast` |
| `beast_ph_03` PH_Hoodfang | L5 | `card_fang_strike` | PH_Fang Strike | Venom | 2 | 8 | `priority` | — | Poison | `attack` |
| `beast_ph_03` PH_Hoodfang | L12 | `card_rile_up` | PH_Rile Up | Venom | 2 | 9 | `priority` | — | Empower on self | `cast` |
| `beast_ph_04` PH_Sailback | L1 | `card_tail_lash` | PH_Tail Lash | Aqua | 1 | 9 | `priority` | — | — | `attack` |
| `beast_ph_04` PH_Sailback | L5 | `card_splash_dash` | PH_Splash Dash | Aqua | 2 | 14 | `priority` | — | — | `attack` |
| `beast_ph_04` PH_Sailback | L12 | `card_murk_spray` | PH_Murk Spray | Aqua | 2 | 10 | `priority` | — | Slow | `cast` |
| `beast_ph_05` PH_Sparkeel | L1 | `card_static_bite` | PH_Static Bite | Volt | 1 | 9 | `priority` | — | — | `attack` |
| `beast_ph_05` PH_Sparkeel | L5 | `card_shock_coil` | PH_Shock Coil | Volt | 3 | 8 | `priority` | 2 | Stun | `cast` |
| `beast_ph_05` PH_Sparkeel | L12 | `card_murk_charge` | PH_Murk Charge | Volt | 2 | 10 | `priority` | — | Slow | `cast` |
| `beast_ph_06` PH_Scalewall | L1 | `card_plate_bash` | PH_Plate Bash | Mecha | 2 | 14 | `priority` | — | — | `attack` |
| `beast_ph_06` PH_Scalewall | L5 | `card_iron_guard` | PH_Iron Guard | Mecha | 3 | 0 | `all_allies` | 2 | Guard | `cast` |
| `beast_ph_06` PH_Scalewall | L12 | `card_echo_plate` | PH_Echo Plate | Mecha | 2 | 6 | `priority` | — | Guard on self | `cast` |
| `beast_ph_07` PH_Glimmerbat | L1 | `card_star_mote` | PH_Star Mote | Arcane | 2 | 14 | `priority` | — | — | `cast` |
| `beast_ph_07` PH_Glimmerbat | L5 | `card_veil_pierce` | PH_Veil Pierce | Arcane | 2 | 12 | `any` | — | — | `cast` |
| `beast_ph_07` PH_Glimmerbat | L12 | `card_rune_boon` | PH_Rune Boon | Arcane | 2 | 0 | `all_allies` | 2 | Empower | `cast` |
| `beast_ph_08` PH_Stinkbloom | L1 | `card_petal_slap` | PH_Petal Slap | Flora | 1 | 9 | `priority` | — | — | `attack` |
| `beast_ph_08` PH_Stinkbloom | L5 | `card_pollen_mend` | PH_Pollen Mend | Flora | 2 | 0 | `ally` | — | heal 15% max HP | `cast` |
| `beast_ph_08` PH_Stinkbloom | L12 | `card_bloom_haze` | PH_Bloom Haze | Flora | 3 | 0 | `all_allies` | 1 | heal 8% max HP | `cast` |
| (all) | always | `card_basic_attack` | Basic Attack | none | 0 | 6 | `priority` | — | — | `attack` |

Where this file and the card concepts in `beast_briefs/` disagree, **this file wins**; the briefs' effect
text was written before pricing. Differences: Mud Guard, Rile Up and Echo Plate are weak attacks with a self
status (they were pure buffs); Echo Plate has **no damage-return effect** (no such rule exists in combat_rules,
and adding one would be a new mechanic); Iron Guard and Rune Boon affect all active allies; Rune Boon costs 2
(cooldown 2) and Iron Guard costs 3 (cooldown 2). Clips are unchanged, so ART's briefs stay valid.

## 4. Value check (a heuristic, not a balance run)
Each effect is converted to "damage-equivalent" (DE) against a reference attacker (ATK 12) hitting DEF 10 at
neutral element, then compared with the damage of the pricing curve at the same AP cost. DE values assumed:
Poison 8, Slow 3, Stun 16, Guard on an ally 14, on self 9, on the whole team 23, Empower on self 6, on the team
13, heal = % of 50 HP (x2 targets for team cards), `all_enemies` hits 2 targets. The assumptions are guesses used
only for this check; **they are not game rules and are not stored in `data/`**.
| Card | Cost | Value (DE) | Curve reference | Ratio |
|---|---:|---:|---:|---:|
| PH_Leaf Dart | 2 | 16 | 16 | 1.00 |
| PH_Sprout Guard | 2 | 14 | 16 | 0.88 |
| PH_Soft Bloom | 1 | 5 | 10 | 0.50 |
| PH_Horn Ram | 2 | 16 | 16 | 1.00 |
| PH_Mud Guard | 2 | 16 | 16 | 1.00 |
| PH_Ground Stomp | 3 | 24 | 24 | 1.00 |
| PH_Venom Spit | 2 | 14 | 16 | 0.88 |
| PH_Fang Strike | 2 | 17 | 16 | 1.06 |
| PH_Rile Up | 2 | 16 | 16 | 1.00 |
| PH_Tail Lash | 1 | 10 | 10 | 1.00 |
| PH_Splash Dash | 2 | 16 | 16 | 1.00 |
| PH_Murk Spray | 2 | 15 | 16 | 0.94 |
| PH_Static Bite | 1 | 10 | 10 | 1.00 |
| PH_Shock Coil | 3 | 25 | 24 | 1.04 |
| PH_Murk Charge | 2 | 15 | 16 | 0.94 |
| PH_Plate Bash | 2 | 16 | 16 | 1.00 |
| PH_Iron Guard | 3 | 23 | 24 | 0.96 |
| PH_Echo Plate | 2 | 16 | 16 | 1.00 |
| PH_Star Mote | 2 | 16 | 16 | 1.00 |
| PH_Veil Pierce | 2 | 14 | 16 | 0.88 |
| PH_Rune Boon | 2 | 13 | 16 | 0.81 |
| PH_Petal Slap | 1 | 10 | 10 | 1.00 |
| PH_Pollen Mend | 2 | 8 | 16 | 0.47 |
| PH_Bloom Haze | 3 | 8 | 24 | 0.33 |
Basic Attack: 7 (6 x 12 / 10).

**DES-007 update:** heals were lowered (10/15/8 %) after the sim showed unkillable tank+healer teams, so the three heal cards now rate 0.33-0.50 here. The heuristic counts HP restored 1:1 as damage and over-values healing; the sim result wins. **Original result (before DES-007):** all 24 cards were between 0.81 and 1.06 of the curve, so none is free value or dead weight in
this model. **Watch-list for the simulator (DES-007, needs ENG-009):** Rune Boon (0.81) and Bloom Haze (0.83),
whose team-wide value depends on the situation and on cooldowns; Fang Strike (1.06) and Shock Coil (1.04),
where Poison and Stun may be worth more than assumed (Stun-lock risk: Shock Coil has a cooldown of 2, Stun is
1 turn). The three bypass cards sit at 0.88 on purpose: choosing the target is worth a discount.
No simulation has been run; nothing here proves the roster is balanced.

## 5. Worked examples (damage per CR-10; every number computed with integer math)
| # | Case | Steps | Result |
|---|---|---|---:|
| X1 | PH_Horn Ram (power 14), user ATK 11, defender Aqua DEF 9. Terra attacking Aqua is resisted (Aqua strong vs Terra) | 14x11/9 = 17; x80/100 = 13; variance 100 | **13** |
| X2 | PH_Fang Strike (power 8), ATK 13, DEF 10, neutral | 8x13/10 = 10 damage, and Poison | **10** damage |
| X3 | The Poison from X2 on a target with max HP 50 | floor(50 x 8 / 100) = 4 per turn start, 3 turns (CR-11) | **4**/tick, 12 total |
| X4 | PH_Veil Pierce (power 12, `any`), ATK 14, Arcane attacking a Mecha with DEF 9 (Arcane strong vs Mecha) | 12x14/9 = 18; x125/100 | **22** |
| X5 | PH_Pollen Mend on an ally with max HP 55 | floor(55 x 15 / 100), capped at max HP | **8** HP |
| X6a | PH_Ground Stomp (power 10), ATK 12, vs a Venom with DEF 10 (Terra strong vs Venom) | 10x12/10 = 12; x125/100 | **15** |
| X6b | The same card vs a Flora with DEF 10 (Flora strong vs Terra, so resisted); variance rolled per target | 12; x80/100 | **9** |
| X7 | PH_Rile Up (power 9), ATK 12, DEF 10, neutral: the hit, then the user is Empowered. Its next damage card gets x120/100 | hit: 9x12/10 = 10; if the user later uses a 14-power card: 14x12/10 = 16, x120/100 | **10** now; Empowered 14-power card does 19 |
| X8 | PH_Echo Plate (power 6), ATK 8, DEF 12, neutral, 100 variance | 6x8/12 = 4 | **4** (user also gains Guard) |

## 6. Level-up unlock table (for `beast.cards` in DES-007)
| Beast | L1 | L5 | L12 |
|---|---|---|---|
| `beast_ph_01` | card_leaf_dart | card_sprout_guard | card_soft_bloom |
| `beast_ph_02` | card_horn_ram | card_mud_guard | card_ground_stomp |
| `beast_ph_03` | card_venom_spit | card_fang_strike | card_rile_up |
| `beast_ph_04` | card_tail_lash | card_splash_dash | card_murk_spray |
| `beast_ph_05` | card_static_bite | card_shock_coil | card_murk_charge |
| `beast_ph_06` | card_plate_bash | card_iron_guard | card_echo_plate |
| `beast_ph_07` | card_star_mote | card_veil_pierce | card_rune_boon |
| `beast_ph_08` | card_petal_slap | card_pollen_mend | card_bloom_haze |
A new Beast therefore starts with one card plus Basic Attack and Defend. Because a Beast may equip up to 4
cards (`card_slots`) and has only 3, no equip choice exists in VS-1; the equip screen becomes meaningful
only with Q-C2 sources or more cards (a UX point for DES-010).

## 7. Open points
| Item | Where |
|---|---|
| Add a 4th card per Beast (level 20) or leave the slot empty? Today 24 cards match "~24" (GDD §2.2); a 4th would make 32 | KI-DES-008 |
| No equip choice with 3 cards and 4 slots | §6; decide with Q-C2 |
| Presentation clip per card needs a field or a rule | R-DES-005 (ENG) |
| Real balance (stats, EXP, sim runs) | DES-007, needs ENG-009 |
| Card sources other than level unlock | Q-C2 |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-006: created with `data/cards/` and `data/statuses/` |
