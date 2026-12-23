# VS-1 region: layout, habitats, discovery points, Tamer Center, NPC Tamers and the regional challenger (DES-009)

> **2026-12-23 (D-DES-078):** the layout and distances in this document describe the 96x64 placeholder layout. The current layout is v2 (96x70): `tilemap/region_ph_01_tilemap_v2.txt` (data on the DES branch until ENG tests are updated). Forest is now 32 steps and river 29 steps from spawn; the Tamer Center entrance is (45,50); the bridge is at x62-66, y54-56; the Angler stands at (68,55). Habitats, species, levels and encounter rules are unchanged.


Owner: DES. Date: 2026-12-21. Status: **PROPOSED** unless a line says CLIENT-APPROVED (CA). Names are placeholders (`PH_`).
Written data: `data/habitats/*.json` (3 files, validated). Region, POI, NPC and challenger **data files wait for ENG's schemas** (R-DES-006); the tables below are written in the shape those files will take.
Evidence: DES prototype sim (`balance/review_runs.py npc`, `balance/npc/*.py`, outputs `balance/out/npc_*.md`); not `tools/balance_sim`.
**Formation is free (director, 2026-12-21):** there are no row roles. Every ordering of a team is a legal formation and every test below uses all orderings.
Cultural care (DESIGN.md §4): no NPC, place or Beast refers to a real ethnic or indigenous group or to a sacred site; all names are generic placeholders.

## 1. Region `region_ph_01` — "PH_Region One" (ENG's placeholder id)
CA: one region with its own identity, encounter pools, NPC Tamers, landmarks and objectives (GDD §3.1). VS-1 count: 1 region (P), 3 habitats, 2 discovery locations, 3–4 NPC Tamers incl. 1 regional challenger, 1 Tamer Center (GDD §2.2).

Size (P, answers the map part of **Q-W2**): **96 × 64 tiles** (64 px tiles = 6,144 × 4,096 px). Players cross the whole region in a few minutes; most time is spent in habitats.

```
 N
 ┌──────────────────────────────────────────────────────────────────┐
 │                         PH_CAVE habitat (hab_cave)                │
 │                 ┌─── PH_Glimmer Hollow (POI B, deep) ───┐         │
 │   ═══ Cave Gate (opens when the challenger is defeated) ═══        │
 │                          ◆ PH_Warden (regional challenger)         │
 │  FOREST            hub road               RIVER / LAKE             │
 │  hab_dense_forest  ───────●───────  hab_river_lake                 │
 │  ◆ PH_Scout     PH_Hub town (spawn,    ◆ PH_Angler  PH_Eel Pool    │
 │                 Tamer Center)          (POI A)                   │
 │                       ◆ PH_Prospector (cave road, optional)        │
 └──────────────────────────────────────────────────────────────────┘
```
- **PH_Hub** (centre-south, spawn tile **(48, 51)**; coordinates are (x, y) with **y = 0 at the north edge and y growing southward**, the convention of `data/regions/region_ph_01.json`; an earlier draft wrote "48, 12", which counted from the south edge, 64 − 51 = 13): spawn point, Tamer Center (exterior only, art counts), shop counter, Tamer-creation exit.
- **Dense forest** (west and north-west of the hub): starts 8 tiles from the hub, about 30 × 40 tiles. First habitat the player meets.
- **River and lake** (east): 12 tiles from the hub, about 28 × 36 tiles; a footbridge crosses the river.
- **Cave** (north): entrance through the **Cave Gate** (a blocked passage). Beyond it: cave mouth, tunnels, deep chamber (POI B). About 30 × 24 tiles.
- Gate rule (P, GDD §3.3 CA lists defeating regional challengers as a region/objective unlock): the Cave Gate opens for a Tamer once they have defeated PH_Warden. Defeat has no penalty (return to the Tamer Center, no loss of Beasts, BC or BE; CR-19) and the challenger can be retried at once.
- Distances are design targets (P); tile speed is an ENG/ART value (TBD).

## 2. Habitats (data written; PROPOSED, D-DES-015)
GDD §5.1 (P values kept): base chance 10 %, pity +3 % per failed check (reset on encounter), no check in the first 4 steps after a battle. Expected spacing: **9.2 steps per encounter** (SIM of that rule), so ~30 battles per hour needs ~280 steps per hour, which supports the pacing assumption used in the economy documents (P, TBD with play-tests).
Rarity is rolled first, then species, then level (uniform in the range).

| Habitat | File | Levels | Rarity weights | Species (per rarity, equal weights) | Encounter chance per species |
|---|---|---|---|---|---|
| PH_Dense Forest | `data/habitats/hab_dense_forest.json` | 2–7 | Common 80, Rare 20 | Common: 01 Sprigdeer, 02 Mudhorn, 03 Hoodfang · Rare: 08 Stinkbloom | 26.7 % each Common, 20 % Stinkbloom |
| PH_River and Lake | `hab_river_lake.json` | 3–8 | Common 75, Rare 25 | Common: 04 Sailback · Rare: 05 Sparkeel (**Q-W1**) | 75 % Sailback, 25 % Sparkeel |
| PH_Cave | `hab_cave.json` | 5–12 | Common 55, Rare 37, Epic 8 | Common: 02 Mudhorn · Rare: 06 Scalewall · Epic: 07 Glimmerbat (**Q-W1**) | 55 %, 37 %, 8 % |

- **Q-W1:** if the client rejects wild Volt/Arcane (D-25), remove 05 from the river and 07 from the cave (the validator then needs rarity weights adjusted: Rare 0 in the river, Epic 0 in the cave); both species stay obtainable from the discovery locations (§3).
- **Cave level range 5–12** keeps the pacing used in the economy analysis (cave Rare L12 = about 3.5 h per L30 Beast for a team). **Consequence flagged (KI-DES-019):** a wild L10–12 Beast, once captured and tamed, is harvestable at tier 10 without levelling (reference value equals the taming price, no gain; economy analysis §8 item 4). Alternative: cap the cave at L9 and move the L10+ band to a later region. **DECISION.**
- Habitat ↔ element (GDD §5.2): forest Flora/Terra/Venom, cave Mecha/Terra (+ Arcane P), river Aqua (+ Volt P). Matches the roster.

## 3. Discovery locations (2; GDD §5.3, P)
| ID | Name | Where | Outcome | Conditions | Repeat |
|---|---|---|---|---|---|
| `poi_ph_01` | PH_Eel Pool | River bank, east shore | Fixed wild encounter: 05 Sparkeel L7; capture allowed | none | once per account (P); first-visit discovery BC bonus (D-DES-014, amount TBD) |
| `poi_ph_02` | PH_Glimmer Hollow | Cave deep chamber, behind the Cave Gate | Fixed wild encounter: 07 Glimmerbat L9; capture allowed | Cave Gate open | once per account (P); first-visit discovery BC bonus (TBD) |

Both POIs are the guaranteed source of the two Q-W1 species even if the client rejects wild pools. Repeatable POIs (24 h, GDD §5.3) are **TBD**: a repeatable Epic source is a farming risk (KI-DES-006, economy review). No shrine, burial or sacred-site wording is used; they are natural features (a pool, a hollow).

## 4. Tamer Center (1; CA name)
Located in PH_Hub. Exterior only for art (R-ART-004 answer); services are menus.
| Service | Status |
|---|---|
| Beast recovery: free, takes time, runs in real time (30 s per damaged Beast, 2 min per fainted, P; GDD §9) | CA (principle), P (times) |
| Shop: Essence Capsule (BC, **price TBD**), Healing Potion 500 BC (CA, heals 30 % P) | per DES-008 |
| Beast Candy ₱350 (CA), processed as a PHP purchase | CA |
| Return point after defeat (CR-19) | P |
| Starter Beast purchase (₱300, pick 1 of 3) | CA price; flow in DES-010 / Q-B1 |

## 5. NPC Tamers: complete battle configurations (GDD §5.4; director review 2, item 6)
A Tamer battle has no capture and no flee (P). Rewards: BC (amounts TBD, first defeat is never damped, D-DES-014), EXP by rule A to surviving participants, defeated flag; rematch: ordinary NPCs after 24 h, regional challenger once (P).
Common fields per NPC: roster (species, level, formation slot Front → Back, equipped cards), `player_party_cap`, element composition, `ai_profile`, trigger, rewards.

`player_party_cap` (**CLIENT-APPROVED cap 3, D-DES-016**, KI-DES-020): the player brings at most this many Beasts. Evidence (§7): bench depth decides Tamer fights (challenger 3 Beasts: a player with 3 Beasts wins 46 %, with 6 Beasts 100 %). No NPC roster fits both a 3-Beast and a 6-Beast player, so VS-1 uses **cap 3** for all NPC Tamers. The player's full party is unchanged outside Tamer battles.

### AI profiles (ENG's engine names, D-ENG-022; D-DES-017)
DES uses the engine's three profiles and defines none of its own (the earlier DES-sim names `ai_simple`/`ai_tactical` are retired). Heuristics are ENG's (PROPOSED): `aggressive` maximises expected damage (wild Beasts); `defensive` doubles heal and Guard value and Defends below half HP; `elemental` weights damage by the element multiplier squared.
| NPC | `ai_profile` | Why |
|---|---|---|
| PH_Trail Scout | `aggressive` | simplest behaviour for the first Tamer fight; result is the same under all three (77 %) |
| PH_River Angler | `defensive` | angler fights patiently; 67–70 % under any profile |
| PH_Cave Prospector | `defensive` | 70 %; `aggressive` leaves a formation gap (85 % of sets winnable) |
| PH_Gate Warden | `elemental` | the challenger should use matchups; 50 % vs an elemental player |

### 5.1 PH_Scout — forest, optional, introduces Tamer battles
| Field | Value |
|---|---|
| id / name | `npc_ph_01` PH_Trail Scout |
| Where / trigger | forest road 20 tiles from the hub; `challenges_on_sight` true (5-tile cone, P) |
| Roster | **Front** 08 Stinkbloom L4 (cards: `card_petal_slap`) · **Mid** 02 Mudhorn L4 (`card_horn_ram`) (cards unlock at L1/5/12, so only the first card exists at L4; Basic Attack always) |
| Elements | Flora, Terra; vs starters Flora/Terra/Venom: neutral to resisted (Venom beats Flora, Flora beats Terra) |
| `player_party_cap` / AI | 3 / `aggressive` |
| Expected player level | 4 |

### 5.2 PH_Angler — river, optional
| `npc_ph_02` PH_River Angler | bridge, interact (no sight trigger) |
|---|---|
| Roster | **Front** 04 Sailback L6 (`card_tail_lash`, `card_splash_dash`) · **Mid** 03 Hoodfang L6 (`card_venom_spit`, `card_fang_strike`) · **Back** 05 Sparkeel L6 (`card_static_bite`, `card_shock_coil`) |
| Elements | Aqua, Venom, Volt |
| Cap / AI / level | 3 / `defensive` / player L6 |

### 5.3 PH_Prospector — cave road, optional
| `npc_ph_03` PH_Cave Prospector | cave road outside the gate, interact |
|---|---|
| Roster | **Front** 04 Sailback L8 · **Mid** 02 Mudhorn L8 · **Back** 06 Scalewall L8 (first two cards of each: tail_lash/splash_dash, horn_ram/mud_guard, plate_bash/iron_guard) |
| Elements | Aqua, Terra, Mecha |
| Cap / AI / level | 3 / `defensive` / player L8 |

### 5.4 PH_Warden — the regional challenger (opens the Cave Gate)
> Level note: §6–§7 below were measured with the Warden at L8. The level is now L7 (D-DES-024); the new sweep is `balance/out/npc_warden_level.md`. The §7 tables for the formation and party-size sweeps are DES-sim results at L8 and have **not** been re-run at L7.
| Field | Value |
|---|---|
| id / name | `npc_ph_04` PH_Gate Warden (generic title, no group reference) |
| Where / trigger | in front of the Cave Gate; interact (no sight trigger); once per account |
| Roster | **Front** 03 Hoodfang **L7** (`card_venom_spit`, `card_fang_strike`) · **Mid** 06 Scalewall **L7** (`card_plate_bash`, `card_iron_guard`) · **Back** 04 Sailback **L7** (`card_tail_lash`, `card_splash_dash`). Changed from L8 to L7 on the director's decision, D-DES-024 |
| Elements | Venom, Mecha, Aqua; counters nothing in the starter trio, so the fight is won by composition, not by element |
| Cap / AI | 3 / `elemental` |
| Expected player level | **7** after the starter retune (D-DES-041; engine 50 % at L7, 72 % at L8, 91 % at L9, `starter_parity.md` §10.3; before the retune: 33 % at L7, 57 % at L8, 79 % at L9, `playtest/desk_test_report.md` §5). Recommended-level hint text: "Beasts around Level 7" (provisional) |
| Reward | first-defeat BC (TBD), EXP, opens the Cave Gate |
| Note | The Warden's formation is part of the configuration: other orders of the same three Beasts give 4 % to 91 % player win rates (§7). Any change needs a re-test |

Art needs (for ART-003 placeholders): 4 NPC Tamers (art counts doc) incl. a dialogue portrait for the Warden; set pieces: Tamer Center exterior, Cave Gate, footbridge, two POI props (pool nest, glowing hollow), 3 habitat tile sets, hub tile set.

## 6. How the configurations were chosen
Search over **all 336 ordered teams** for the Warden (player at L8, each of 13 player team sets in all 6 formations = 78 formations; acceptance P: mean player win 40–60 % **and** at least 85 % of team sets have a formation that wins ≥ 55 %): 14 teams pass (`balance/out/npc_search.md`). `03/06/04` was chosen because it passes without an Epic or a Q-W1 species and covers three different elements. Player team sets: the starters; the starters with one replaced by 04, 06 or 08 (9 sets); a tank-heavy, a striker-heavy and a support-heavy team. Regular NPCs: target 60–80 % mean player win, every team set winnable.

## 7. Results (SIM)
**Warden 03/06/04 L8, player L7–9, 40 runs per formation** (`balance/out/npc_challenger.md`):
| Player team set | best formation | median | worst | mean |
|---|--:|--:|--:|--:|
| starters 01/02/03 | 92 (02/03/01) | 34 | 0 | 38 |
| starters −01 +04 / +06 / +08 | 95 / 100 / 100 | 70 / 94 / 56 | 6 / 19 / 14 | 55 / 61 / 57 |
| starters −02 +04 / +06 / +08 | 64 / 96 / 94 | 42 / 30 / 33 | 22 / 0 / 0 | 39 / 40 / 36 |
| starters −03 +04 / +06 / +08 | 60 / 62 / 98 | 58 / 25 / 65 | 0 / 6 / 34 | 33 / 28 / 64 |
| tank-heavy 06/02/08 | 100 | 98 | 78 | 92 |
| striker-heavy 04/03/05 | 87 | 80 | 5 | 55 |
| support-heavy 02/01/08 | 98 | 65 | 34 | 64 |
Overall: mean player win **51 %**, **100 %** of team sets have a winning formation, 50 % of formations win.

| Check | Result |
|---|---|
| Player level (challenger L8) | L6 12 % · L7 29 % · L8 48 % · L9 79 % · L10 87 % · L11 97 % (steep: **about 25 points per level**) |
| Challenger AI (DES sim, retired names) | tactical 51 % player win; simple 65 % (the profile matters in the DES sim; the engine shows less, §7b) |
| Challenger's own formation (same Beasts) | 03/06/04 46 % · 03/04/06 87 % · 04/03/06 65 % · 04/06/03 18 % · 06/04/03 13 % · 06/03/04 4 % |
| Party size, challenger 3 Beasts | player 3 Beasts 46 % · 4 Beasts 92 % · 6 Beasts 100 % |
| Party size, challenger 4 Beasts (+08) | 11 % · 26 % · 70 % |
| Party size, challenger 6 Beasts | 1 % · 7 % · 31 % |

Regular NPCs (player 3 Beasts, all formations of 13 sets): Scout 08/02 L4 **85 %** (100 % of sets winnable, intentionally easy); Angler 04/03/05 L6 **69 %** (100 %, 65 % of formations win); Prospector 04/02/06 L8 **67 %** (100 %). Angler alternatives at L6–7 and why 04/05 (100 %) and 04/08/05 (77 % of sets winnable) were rejected: `balance/out/npc_regulars.md`.

**Verdict (P, SIM):** the Warden meets the acceptance rule at level parity with party cap 3, but it is **sensitive** to level (±1 level ≈ ±25 points), to party size, to the AI profile and to its own formation. Treat all four as part of the configuration, re-run on `tools/balance_sim`, then in a human play-test (DES-013) before trusting it. Unlike the single-lineup tuning the director warned against, no value was tuned to one starter order.

## 7b. Re-check on the real engine (`tools/balance_sim`, D-DES-017)
`documentation/design/balance/npc/engine_check.ts` (reads ENG's sim, changes nothing) runs the same 13 team sets × 6 formations at 20 seeds each; output `balance/out/npc_engine.md`. Draws at the round cap count half.
| Check | Engine result |
|---|---|
| Warden L8 vs player L8, all 9 pairs of player/NPC profile | mean player win **42–57 %**, sets with a winning formation 85–100 %, formations won 41–60 % (acceptance 40–60 % mean, ≥ 85 % sets: met in all 9; one pair, elemental vs defensive, is exactly 85 %) |
| Warden, both elemental, player level | L7 **25 %** · L8 **50 %** · L9 **73 %** (the DES sim said 29/48/79: same steep ±25 points per level) |
| Scout (player elemental) | 77–78 % under all three profiles |
| Angler | 67 % (`aggressive`, `defensive`), 70 % (`elemental`) |
| Prospector | 61 % (`aggressive`), 70 % (`defensive`), 73 % (`elemental`) |
The engine confirms the DES-sim verdict: the configurations hold at level parity and are level-sensitive. Not re-run on the engine: party-size and challenger-formation sweeps (the engine sim has no reserve or formation switches in its CLI; these remain DES-sim results). Still no human play-test.

## 8. Data readiness and requests
| Item | State |
|---|---|
| `data/habitats/` (3) | written, `npm run validate:data` 54 files, 0 errors (the 9 habitat warnings are gone) |
| Region, POI, NPC, challenger files | blocked on ENG schemas (R-DES-006): this document is their content. Requested fields: region (`id`, size, spawn, habitats, gates), POI (conditions, outcome, cooldown), NPC (roster with `beast`, `level`, `slot`, `cards[]`; `player_party_cap`; `ai_profile`; trigger; rewards; unlocks) |
| `ai_profile` ids | `aggressive`, `defensive`, `elemental` (ENG, D-ENG-022) |
| Open decisions | party cap (KI-DES-020), cave level range (KI-DES-019), Q-W1, Q-W2, repeatable POIs, gate rule |

## 9. Reproduce
```bash
python3 -I documentation/design/balance/review_runs.py npc --runs 8
python3 -I documentation/design/balance/npc/challenger_checks.py
python3 -I documentation/design/balance/npc/party_and_regulars.py
python3 -I documentation/design/balance/npc/angler.py
```
