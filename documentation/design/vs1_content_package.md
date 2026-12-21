# VS-1 Content Package — master specification, audit and readiness (D-DES-039)

Owner: DES. Date: 2026-12-21. Status labels: **CA** CLIENT-APPROVED · **DIR** director-approved · **P** PROPOSED · **TBD** · **TR** technical requirement.
Companion files: `vs1_first_session.md` (first-session guidance, world text, UX copy), `vs1_content_acceptance.md` (acceptance checklist).
Director direction (2026-12-21): the first external playtest starts only when the **complete VS-1 content package** exists: 1 region · 3 habitats · 8 Beasts · 24 combat cards · 3–4 NPC Tamers incl. 1 regional challenger · 2 discovery locations · 1 Trainer Center (GDD §2.2).
No approved mechanic was changed. Every new number below is **P** and sits in `data/` or in a named table, never in code. No conversion rate, BE value or referral value was invented (`be_to_php` and the four referral fields stay `null`).

## 1. Audit result in one table
"Spec" = a DES document ENG/ART can build from without asking. "Data" = a validated file in `data/`. "Built" = ENG's own report (`implementation_status.md`), not re-verified here.
| Requirement | Count in data | Spec | Data | Built (ENG report) | Verdict |
|---|---|---|---|---|---|
| Region | 1 (`region_ph_01`, ENG placeholder rectangles) | `world/vs1_region.md` | placeholder layout | server only; client world scene is a **17×9 placeholder grid**, not the 96×64 region | **Spec ready. Real map and tiles not started** (ART + ENG) |
| Habitats | 3 | `world/vs1_region.md` §2, §2a below | `data/habitats/` (3) | encounter checks, pity, spacing, persistence on server | **Ready** |
| Beasts | 8 | §3 below, `vs1_roster.md`, `progression.md`, `beast_briefs/` | `data/beasts/` (8) | server species catalogue | **Ready** (names are `PH_`, see §8) |
| Combat cards | 24 + Basic Attack | §4 below, `cards.md`, `combat_rules.md` CR-05…CR-12 | `data/cards/` (25), `data/statuses/` (6) | engine | **Ready** |
| NPC Tamers | 4 (3 regular + 1 challenger) | `world/vs1_region.md` §5, §5a below | `data/npcs/` (4) | server; **no BC reward** | **Ready except rewards (§6)** |
| Discovery locations | 2 | `world/vs1_region.md` §3 | `data/pois/` (2) | server; **no discovery BC** | **Ready except rewards (§6)** |
| Trainer Center | 1 | `world/vs1_region.md` §4, `ux/` (trainer_center) | `data/economy/recovery.json` | recovery + wallet on server; **no Trainer Center screen in a scene** | **Spec ready; screen not built** |
| Essence Capsule (capture needs it) | **0 before this task** | `ux/capture.md`, CR-16 | **`data/items/item_essence_capsule.json` added now (price P)** | server consumes `item_essence_capsule`; **no shop, no gift** | **Gap closed in data; ENG must add shop + starter kit** |
| BC income | none | `bc_rewards_analysis.md` (structure DIR, D-DES-014) | amounts were TBD | **no BC reward code, no schema fields** | **Gap: amounts now P in §6; ENG schema needed** |
| First-time player guidance | none without quests | quest M01 held (D-DES-023) | — | — | **Gap: quest-free plan in `vs1_first_session.md`** |
| Audio | no spec anywhere | — | — | — | **TBD, out of DES scope: director decision (§9 DD-6)** |

## 2. What is final, what is not
- **Final (DIR/CA or approved):** three-row Front→Mid→Back priority; per-Beast AP; formation setup, lock, Switch, faint and refill rules (D-DES-035…038); encounter persistence and lifecycle (D-DES-037/038); NPC party cap 3 (D-DES-016); Warden L7 (D-DES-024); BC reward *structure* (D-DES-014); taming prices ₱300/₱600/₱1,500 for Common/Rare/Epic; ₱300 initial Beast; harvest at L10/L30; Healing Potion 500 BC.
- **Proposed (production may build on it; tuning allowed):** all Beast stats, cards, habitat weights and levels, NPC rosters, capture base %, EXP, and every value in §6.
- **TBD (never guessed):** BE→PHP, referral basis/threshold/settlement, capsule appearance (Q-V1), final names, audio, repeatable POIs, the client questions in §8.

## 3. The eight Beasts (identity, element, rarity, attributes, capture, taming)
Identity text, silhouette and "must not resemble" lists are in `beast_briefs/beast_ph_0N.md` (ART production input, size classes S/M/L set). Data: `data/beasts/beast_ph_0N.json`. Formation is free: "role" is a design label, not a rule.
| ID | Name | Element | Rarity | Role | Size | Habitats (wild) | Starter | Taming price (CA) |
|---|---|---|---|---|---|---|---|---|
| `beast_ph_01` | PH_Sprigdeer | Flora | Common | Support (ally Guard, small heal) | S | dense_forest | yes | ₱300 |
| `beast_ph_02` | PH_Mudhorn | Terra | Common | Tank (Guard self, all-enemies stomp) | M | dense_forest, cave | yes | ₱300 |
| `beast_ph_03` | PH_Hoodfang | Venom | Common | Striker (Poison, back-row bypass, self Empower) | M | dense_forest | yes | ₱300 |
| `beast_ph_04` | PH_Sailback | Aqua | Common | Striker, fast (cheap hits, Slow) | S | river_lake | - | ₱300 |
| `beast_ph_05` | PH_Sparkeel | Volt | Rare | Controller (Stun, Slow) | M | river_lake | - | ₱600 |
| `beast_ph_06` | PH_Scalewall | Mecha | Rare | Tank (team Guard) | M | cave | - | ₱600 |
| `beast_ph_07` | PH_Glimmerbat | Arcane | Epic | Caster (any-target bypass, team Empower) | L | cave | - | ₱1,500 |
| `beast_ph_08` | PH_Stinkbloom | Flora | Rare | Healer (heal ally, heal all) | L | dense_forest | - | ₱600 |

Attributes: `stat(L) = base + floor(growth_tenths × (L−1) / 10)` (CR-09), integers; every Beast has 6 AP, +2 per turn, 3 cards unlocked at L1 / L5 / L12 (L20 slot empty in VS-1, KI-DES-008). A new Beast starts at its own level (starter at **L1**, captured Beasts at the level met).
| ID | HP/ATK/DEF/SPD L1 | L5 | L10 | L30 | EXP yield | Capture base % | Capture chance at 100% / 50% HP |
|---|---|---|---|---|---:|---:|---|
| `beast_ph_01` | 44/10/9/10 | 49/12/11/13 | 56/14/15/18 | 84/24/29/36 | 100 | 45 | 45 % / 67 % |
| `beast_ph_02` | 56/8/11/7 | 64/10/14/8 | 74/13/19/10 | 114/25/37/18 | 100 | 45 | 45 % / 67 % |
| `beast_ph_03` | 36/13/7/11 | 40/17/9/13 | 45/22/11/17 | 65/42/21/31 | 100 | 45 | 45 % / 67 % |
| `beast_ph_04` | 40/10/8/12 | 44/12/10/15 | 50/16/13/19 | 74/30/25/35 | 100 | 45 | 45 % / 67 % |
| `beast_ph_05` | 36/10/8/15 | 40/12/10/19 | 45/16/12/24 | 65/30/22/44 | 180 | 30 | 30 % / 45 % |
| `beast_ph_06` | 52/8/15/6 | 58/10/19/7 | 66/12/25/9 | 98/22/49/17 | 180 | 30 | 30 % / 45 % |
| `beast_ph_07` | 40/13/9/12 | 44/16/11/15 | 49/21/13/19 | 69/39/23/35 | 300 | 15 | 15 % / 22 % |
| `beast_ph_08` | 64/8/11/7 | 72/10/14/9 | 83/12/18/12 | 127/22/34/24 | 180 | 30 | 30 % / 45 % |


**Capture requirements (CR-16, P):** wild battles only; one target; costs the acting Beast's turn and 0 AP; one **Essence Capsule** per attempt, spent whether it works or not; `chance = clamp(floor(base × (200 − hp%) / 100), 5, 95)`; one roll; success creates a `captured` Beast at the level met (CA) and ends the battle. Disabled with a message if no capsule or the collection (100) is full. The activation is **not thrown** (CA); no device is drawn until Q-V1.
**Taming requirements (CA, GDD §4.5):** a captured Beast must be *tamed* by a PHP payment before it is battle-ready: ₱300 Common · ₱600 Rare · ₱1,500 Epic, server-side price only (`data/economy/taming.json`, `data/skus/`). VS-1 uses the **sandbox payment adapter**: no real money moves; the UI must say so (acceptance A-7). **Initial Beast:** ₱300, pick one of 01/02/03 (CA price; flow Q-B1/Q-B3 interim, `ux/tamer_creation.md`). Harvest tiers L10 / L30 (CA) are in `data/economy/harvest.json`.
Per-Beast capture and taming facts follow the rarity: nothing in VS-1 is capture-exempt except the **two discovery Beasts**, which are fixed wild encounters (capture allowed, once per account).

## 4. The 24 combat cards
Rules for cost, targeting, timing, Guard/Defend/Empower/Poison/Slow/Stun, cooldowns and refresh are in `combat_rules.md` CR-05…CR-12 (authoritative); damage order CR-10; statuses always apply (no resist roll in VS-1). Card art/clip mapping: `cards.md` §3. Basic Attack (0 AP, power 6) and Defend (0 AP, ×50 until next turn) are actions available to every Beast and are not counted.
| Beast | Unlock | Card | Cat. | Elem. | AP | Power | Target | CD | Effect |
|---|---|---|---|---|--:|--:|---|--:|---|
| 01 | L1 | `card_leaf_dart` PH_Leaf Dart | elemental | Flora | 1 | 9 | `priority` | - | - |
| 01 | L5 | `card_sprout_guard` PH_Sprout Guard | defensive | Flora | 2 | 0 | `ally` | - | Guard |
| 01 | L12 | `card_soft_bloom` PH_Soft Bloom | support | Flora | 1 | 0 | `ally` | - | Heal 10% max HP |
| 02 | L1 | `card_horn_ram` PH_Horn Ram | elemental | Terra | 2 | 14 | `priority` | - | - |
| 02 | L5 | `card_mud_guard` PH_Mud Guard | defensive | Terra | 2 | 6 | `priority` | - | Guard (self) |
| 02 | L12 | `card_ground_stomp` PH_Ground Stomp | elemental | Terra | 3 | 10 | `all_enemies` | 1 | - |
| 03 | L1 | `card_venom_spit` PH_Venom Spit | bypass | Venom | 2 | 12 | `row_back` | - | - |
| 03 | L5 | `card_fang_strike` PH_Fang Strike | elemental | Venom | 2 | 8 | `priority` | - | Poison |
| 03 | L12 | `card_rile_up` PH_Rile Up | other | Venom | 2 | 9 | `priority` | - | Empower (self) |
| 04 | L1 | `card_tail_lash` PH_Tail Lash | elemental | Aqua | 1 | 9 | `priority` | - | - |
| 04 | L5 | `card_splash_dash` PH_Splash Dash | elemental | Aqua | 2 | 14 | `priority` | - | - |
| 04 | L12 | `card_murk_spray` PH_Murk Spray | elemental | Aqua | 2 | 10 | `priority` | - | Slow |
| 05 | L1 | `card_static_bite` PH_Static Bite | elemental | Volt | 1 | 9 | `priority` | - | - |
| 05 | L5 | `card_shock_coil` PH_Shock Coil | elemental | Volt | 3 | 8 | `priority` | 2 | Stun |
| 05 | L12 | `card_murk_charge` PH_Murk Charge | elemental | Volt | 2 | 10 | `priority` | - | Slow |
| 06 | L1 | `card_plate_bash` PH_Plate Bash | elemental | Mecha | 2 | 14 | `priority` | - | - |
| 06 | L5 | `card_iron_guard` PH_Iron Guard | defensive | Mecha | 3 | 0 | `all_allies` | 2 | Guard |
| 06 | L12 | `card_echo_plate` PH_Echo Plate | defensive | Mecha | 2 | 6 | `priority` | - | Guard (self) |
| 07 | L1 | `card_star_mote` PH_Star Mote | elemental | Arcane | 2 | 14 | `priority` | - | - |
| 07 | L5 | `card_veil_pierce` PH_Veil Pierce | bypass | Arcane | 2 | 12 | `any` | - | - |
| 07 | L12 | `card_rune_boon` PH_Rune Boon | support | Arcane | 2 | 0 | `all_allies` | 2 | Empower |
| 08 | L1 | `card_petal_slap` PH_Petal Slap | elemental | Flora | 1 | 9 | `priority` | - | - |
| 08 | L5 | `card_pollen_mend` PH_Pollen Mend | support | Flora | 2 | 0 | `ally` | - | Heal 15% max HP |
| 08 | L12 | `card_bloom_haze` PH_Bloom Haze | support | Flora | 3 | 0 | `all_allies` | 1 | Heal 8% max HP |

**Interactions that testers can hit and ENG must test (all from existing rules, none new):**
| # | Interaction | Rule |
|---|---|---|
| I1 | Guard ×70 and Defend ×50 stack multiplicatively on one hit | CR-10/CR-12 |
| I2 | Empower (×120, 2 turns) affects the next damage cards only while it lasts; Rile Up hits first, then empowers its user | CR-10, `cards.md` X7 |
| I3 | Same status again refreshes to full duration, no stacking: two Slow cards (Murk Spray, Murk Charge) never stack | CR-11.2 |
| I4 | Shock Coil: Stun 1 turn, cooldown 2, so no permanent stun-lock | CR-11, card data |
| I5 | A Beast cannot use a card with cooldown remaining or AP short of the cost; the UI states why | CR-05/CR-06 |
| I6 | `row_back` hits Back→Mid→Front first occupied; `any` lets the player pick (formation bypass, CA) | CR-08 |
| I7 | Heals cap at max HP and never revive a fainted Beast | CR-23 |
| I8 | Bloom Haze / Iron Guard / Rune Boon hit every active ally only (not reserves, not fainted) | CR-08 |
| I9 | Poison ticks at turn start; a DoT faint ends the turn and removes the Beast at once | CR-11, CR-15 |
Value check and watch-list: `cards.md` §4 (heuristic, not proof). Real balance is evidence from play, see KI-DES-010 and the playtest plan.

## 5. Habitats, encounter pools, environmental identity and exploration content (§2a)
Pools and numbers are in `data/habitats/*.json` and `world/vs1_region.md` §2 (rarity rolled first, then species, then level uniform in range; base 10 %, +3 % pity, 4 free steps; one unresolved encounter per account, D-DES-037/038). This section adds the **identity** each habitat needs (P). Visual style belongs to ART (`documentation/art/`); DES fixes only what the player must be able to read.
| | PH_Dense Forest (west) | PH_River and Lake (east) | PH_Cave (north, behind the gate) |
|---|---|---|---|
| Role in the journey | first habitat; starter species live here; 8 tiles from the hub | second habitat; crosses a footbridge; first water Beasts | third; unlocked by defeating the Warden |
| Wild levels / rarity | L2–7 · Common 80, Rare 20 | L3–8 · Common 75, Rare 25 | L5–12 · Common 55, Rare 37, Epic 8 |
| Species | 01, 02, 03 (Common) · 08 (Rare) | 04 (Common) · 05 (Rare, **Q-W1**) | 02 (Common) · 06 (Rare) · 07 (Epic, **Q-W1**) |
| Elements met | Flora, Terra, Venom | Aqua, Volt | Terra, Mecha, Arcane |
| Feel (what the player should sense) | open, mild, many small encounters; learn the cycle Venom → Flora → Terra → Venom | wet and fast; Aqua is weak to Flora and Volt, so the forest team is useful here | dark, mineral, harder: Mecha walls, an Epic caster rarely seen |
| Read-at-a-glance cues (ART may style freely) | grass/leaf ground, one ground texture family per habitat so the player knows when encounters can start | water edge and shallows | stone floor, crystal glints |
| Landmarks (non-interactive set pieces, P) | forest road, a clearing near the Scout | footbridge, east shore (Eel Pool) | cave mouth, tunnels, deep chamber (Glimmer Hollow) |
| Interactive content | PH_Trail Scout | PH_River Angler, **POI A** PH_Eel Pool | PH_Cave Prospector (cave road, outside the gate), PH_Gate Warden (gate), **POI B** PH_Glimmer Hollow |
| Hazards | none (no environmental damage in VS-1) | none | none |
| Habitat entry feedback | name banner on entering the zone (P, `vs1_first_session.md` §4) | same | same |
Exploration content in VS-1 is deliberately small: **2 discovery locations, 4 Tamer encounters, the gate unlock, and 3 habitats**. No collectibles, chests, shrines or sacred sites (cultural care, DESIGN.md §4). Repeatable POIs and fixed items in the world stay **TBD**.
**Open design risk (KI-DES-019, default below):** cave wild levels reach 12, so a captured L10–12 Beast is harvestable at tier 10 without levelling. **Default for the playtest: keep L5–12** and watch the capture→harvest path in the telemetry; the alternative (cap at L9) is a one-line data change. Needs a director decision only if the playtest shows abuse (DD-4).

## 5a. NPC Tamers and discovery locations (final specifications)
Full battle configurations (species, levels, formation slot, cards, `ai_profile`, cap 3) are final in `world/vs1_region.md` §5 and `data/npcs/` (validated, tests on ENG's side). Added here: what the player **sees and gets**. Texts are in `vs1_first_session.md` §3.
| NPC | Where / trigger | Roster (Front/Mid/Back) | Level (player expected) | AI | Rematch | Win result |
|---|---|---|---|---|---|---|
| `npc_ph_01` PH_Trail Scout | forest road, tile (28,51) on the ENG placeholder map; sight cone 5 | 08 L4, 02 L4 | 4 | aggressive | 24 h | first-defeat BC (§6) |
| `npc_ph_02` PH_River Angler | bridge, interact | 04 L6, 03 L6, 05 L6 | 6 | defensive | 24 h | first-defeat BC |
| `npc_ph_03` PH_Cave Prospector | cave road outside the gate, interact | 04 L8, 02 L8, 06 L8 | 8 | defensive | 24 h | first-defeat BC |
| `npc_ph_04` PH_Gate Warden (regional challenger) | at the Cave Gate, interact, once per account | 03 L7, 06 L7, 04 L7 | **8** (recommended-level hint, not a block) | elemental | none | first-defeat BC, **opens the Cave Gate** (`flag_ph_warden_defeated`) |
Tamer battles: no capture, no flee (P); defeat has no penalty (CR-19); EXP rule A to survivors. The Warden's own formation is part of the configuration (4 %–91 % player win by order), do not reorder without a re-test.
| POI | Where | Outcome | Condition | Repeat |
|---|---|---|---|---|
| `poi_ph_01` PH_Eel Pool | east shore | fixed wild encounter: 05 Sparkeel L7, capture allowed | none | once per account |
| `poi_ph_02` PH_Glimmer Hollow | cave deep chamber | fixed wild encounter: 07 Glimmerbat L9, capture allowed (15 % base) | Cave Gate open | once per account |
Both POIs are the guaranteed sources of the two Q-W1 species even if the client rejects wild Volt/Arcane.

## 6. BC, capsules and the starter kit (PROPOSED values; **director approval requested, DD-1**)
Structure is **DIR** (D-DES-014): battle BC grows with enemy level and species rarity, repeat-battle BC is damped by level gap (floor 25 %), first-time rewards are never damped, captures give the Beast not BC. This section only supplies the missing **amounts**, from the analysis ratios (`bc_rewards_analysis.md` §6: R ≈ 50 BC, capsule ≈ 2 R, potion = 500 BC (CA) ≈ 10 R). They are starting values for the playtest, labelled **P**.
| Item | Proposed value | Basis |
|---|---|---|
| Essence Capsule shop price | **100 BC** (written in `data/items/item_essence_capsule.json`) | 2 R |
| Starter kit on first Tamer creation | **3 capsules + 1 Healing Potion** | replaces quest M01/M02 gifts while the quest system is deferred (D-DES-023) |
| Battle BC per defeated wild enemy | `floor(enemy_level × bc_yield ÷ 5)`; `bc_yield`: **Common 50, Rare 75, Epic 125** | one on-level Common L5 battle = 50 BC = 1 R |
| Gap damping (repeat battles only) | `m = clamp(100 − 10 × (gap − 5), 25, 100) %`, `bc ≥ 1` | D-DES-014 |
| Captured enemy pays BC | **no** | capture gives the Beast (analysis §4.1, resolves its TBD) |
| First defeat of an NPC Tamer (never damped) | Scout **100 BC** (2 R) · Angler **250** · Prospector **250** (5 R) · Warden **1,000** (20 R) | quest tiers S/M/XL |
| NPC rematch (24 h) | ordinary battle BC per defeated Beast, damped; **no** first-defeat bonus | no new rule |
| First visit of a discovery location (never damped) | Eel Pool **100 BC** · Glimmer Hollow **250 BC** | S / M |
| First defeat of each species per Tamer (optional, §6a) | **50 BC** | 1 R |
**Faucet/sink check (30 battles/h, P):** about 1,500 BC/h faucet on-level; capsules ≈ 6 × 100 BC and potions ≈ 500 BC/h as sinks; the net stays positive, so BC is never the blocker. Capture cost: Common 45 % at full HP → about 2.2 capsules (≈ 220 BC ≈ 4–5 battles); Epic 15 % → about 6.7 capsules at full HP (≈ 670 BC), 4.5 at half HP.
**ENG dependencies:** (a) schema fields (ENG-owned): `bc_yield` on Beast, one-time reward entries on NPC and POI, a starter-kit config; (b) the BC ledger credit with idempotent settlement (D-ENG-041 pattern); (c) the Trainer Center shop sale of capsules; (d) the starter-kit grant after the starter purchase. Until (a) exists these values live only here (DES does not edit `data/_schema/`). **Not decided:** anti-bot fatigue (DEFERRED), drop tables (VS-1 has none), selling items.

## 7. Formation and pre-battle review against the approved design (item 7)
Reviewed: `documentation/review/formation/` (6 screenshots, desktop container render only), `client/src/ui/formation_screen.gd`, `client/src/battle/prebattle_flow.gd`, `server/tests/encounter_persistence.test.ts` (titles read), D-ENG-039…043. **Not run:** Godot or server tests (no Godot/DB here), nothing on a phone.
| Approved rule (source) | Finding |
|---|---|
| Title/line/buttons Fight · Edit formation · Not now; "The Beast will still be here." (U3) | **Matches** the screenshots and constants (`TITLE`, `LINE`, `WILD_STAYS`) |
| Enemy preview shows only the first-frame facts: species, level, count; never reserves, stats, cards, rarity, capture chance, rewards (U2/Q-FM4) | **Matches**: server test "discloses only species, level and count" and redacted setup state (D-ENG-042) |
| Unknown entry = silhouette with "?" (U2) | **Matches** in `formation_confirm_unknown.png` (dark box with a "?", no name, no level); the look is a placeholder (class I) |
| Corrected formation shown, changed position highlighted, neutral line, player confirms (U6) | **Matches** (`formation_confirm_adjusted.png`: yellow Mid slot + neutral line, Fight still required) |
| Cancel returns the same encounter to Pending, never rerolls; seed kept; pity/steps untouched; one unresolved encounter; expiry on leaving the zone or 10 min, then spacing; idempotent resolution (D-DES-037/038) | **Matches by test titles** 1–10 and D-ENG-041 (`battle_settlements`, PK `battle_id`). Cancellation-vs-expiration are separate paths in the tests (5, 6) |
| Switch same position, Reposition refused with `formation_locked`, faint positions fixed (D-DES-035/036) | Matches ENG's report (D-ENG-039); not re-run |
| Reserve and party limits | Screen text "Reserve … at most three" consistent with party 6 / active 3 |
**Findings to fix (none changes a rule):**
- **F1 (S2):** player-facing names are the raw id, capitalised: "Beast Ph 04", "Beast Ph 01". The species `name` from data (PH_Sailback…) must be shown (see DD-3 on the `PH_` prefix). Same pattern in `battle_screen.gd:482` ("PH 04"). A tester cannot tell which Beast is which. Needs ENG.
- **F2 (S3):** the U6 line says "is unavailable" although the server knows why (fainted vs resting); the approved example says "fainted". Use the reason when known (class I).
- **F3 (S3):** the opponent block is a bare list (Name / Lv); no portrait/sprite as U2 says "the Beast(s) as they will appear". Layout is ART/ENG work (R-ART-018 pending wireframes).
- **F4 (S2):** no phone-layout evidence (Redmi 14C); 1920×1080 only. Stays blocked with T4/T5 (`vfx_followthrough.md` §10).
- **F5 (S3):** R-ENG-014 asked for UX texts for 11 reason codes: answered in `vs1_first_session.md` §5 (final English wording; Filipino with the localisation pass).
Verdict: **conforms to the approved design on rules and disclosure; presentation (names, portraits, phone layout) is not yet at playtest quality.**

## 8. Design questions: resolved, defaulted, or still open
| ID | Question | Resolution | Blocks playtest? |
|---|---|---|---|
| KI-DES-026(2) | capsule source | **P:** shop 100 BC + starter kit of 3 (§6) | no, once ENG builds it |
| KI-DES-026(3) | Healing Potion on a fainted Beast | **P default: not allowed**; only Trainer Center time or Beast Candy revive. ENG already implements this (`recovery.ts`) | no |
| KI-DES-018 | BC amounts, capsule price, `bc_yield` | **P** values in §6; DD-1 | until approved |
| KI-DES-019 | cave wild levels 5–12 | default keep, watch telemetry (DD-4) | no |
| KI-DES-021 | Warden L7 first-attempt win | 33 % at player L7, 57 % at L8 (engine): recommended level 8 hint; confirm in playtest | no |
| KI-DES-008/011 | 3 cards, 4 slots, no equip choice | **default: accept for VS-1** (three cards, nothing to choose); do not add a 4th card | no |
| Q-W1 | wild Volt/Arcane | interim D-25 stands; POIs guarantee both species either way | no |
| Q-B1/Q-B3 | starter purchase flow | interim: ₱300 pick of 3, required before leaving the hub | no |
| Q-C2 | other card sources | interim: level unlock only | no |
| Q-V1 | capsule appearance | no device drawn; "Capsule activated" cue | no (art stays neutral) |
| Q-E1, Q-R1…R4 | BE→PHP, referral fields | **never invented**; withdrawals `not_configured`; referral/withdrawal off for the playtest via feature flags (CA) | no |
| Q-P2 | refund policy | interim: record and flag | no (sandbox only) |
| **S1** | **first-hour viability of the starters** | **NEW, §8a** | **yes, needs decision DD-2** |
| KI-DES-012/016/017 | round cap, determinism, long fights | fights are short at low level (about 6.5 rounds at L1 in the DES sim) and only grow later, so not needed for a short playtest | no for a short playtest |

### 8a. New finding S1 — a new player with one L1 starter loses most early fights (engine measurement)
A new account owns **one** L1 Beast. Engine runs (`tools/balance_sim`, 200 runs each, starter solo at L1 vs one wild forest Beast, elemental vs aggressive AI, 12 matchups per level; my script, not committed): mean win **L2 wild 41 %, L3 34 %, L4 32 %, L5 25 %, L6 20 %, L7 3 %**. Results are near-deterministic (KI-DES-016): per matchup mostly 0 % or 100 %. **PH_Sprigdeer (Support) wins no solo fight against any forest wild Beast except an equal Flora**; PH_Hoodfang wins 100 % against Sprigdeer and Stinkbloom; PH_Mudhorn wins against Hoodfang. Forest wild levels run L2–7 and the player has no second Beast until a capture (needs capsules and ₱300–₱600 to tame). Defeat has no penalty and flee exists, but a first-time tester who picks Sprigdeer will lose or flee most early fights.
This was not visible earlier because all balance runs used three-Beast teams. **Options (P, DD-2):**
| Option | Effect | Cost |
|---|---|---|
| A. Guided first fight is a fixed L1 wild Beast the chosen starter beats (server picks from the forest pool by element) | the first win and first capture are safe | no rule change; needs a rule for "tutorial encounter" (ENG) and does not help Sprigdeer (no beatable forest species) |
| B. Starter parity pass: retune the three starters' L1 numbers (P values, DES-owned) so each wins ≥ 55 % solo vs equal-level forest Beasts; re-run Warden/NPC sweeps | fixes the cause | DES work; invalidates NPC/Warden sweeps until re-run; **recommended** |
| C. Forest levels L1–4 for the first hours | softer | changes the economy analysis; Sprigdeer still loses |
| D. Accept and rely on flee/no penalty | none | worst first impression for novices |
**Recommendation:** B, then A. **Done as a proposal (D-DES-040):** see `starter_parity.md`. Until the director approves it and it is applied, the playtest build is **not** ready for novices.

## 9. Director decisions requested (all with a default)
**Update (D-DES-040):** DD-1 is on **HOLD**; the complete BC table and worked examples are in `bc_economy_vs1.md`. DD-2 is **approved to proceed**; results, proposed changes and the onboarding flow are in `starter_parity.md` (decisions DD-2a…DD-2f there). The rows below keep their original text.
| ID | Decision | Default if no answer |
|---|---|---|
| DD-1 | Approve the §6 amounts (capsule 100 BC, starter kit, `bc_yield`, NPC/POI first rewards) as playtest starting values | build from §6; recalibrate after the dry run |
| DD-2 | S1 option (recommend B then A) | DES starts B |
| DD-3 | Player-facing names in the playtest: show `PH_` names as written, show them without `PH_`, or give the Beasts temporary non-final names | show without the prefix and label the build "prototype names" |
| DD-4 | Cave levels L5–12 vs L9 | keep L5–12 |
| DD-5 | Playtest build scope: harvest (L10) included or on a seeded account (plan §9) | seeded account for harvest |
| DD-6 | Audio: none, free placeholders, or a plan | none (silent build; testers told) |
The client-facing questions in §8 stay with the client; none blocks the build.

## 10. Production readiness by department
| Spec | For | State |
|---|---|---|
| 8 Beast briefs, size classes, card clips | ART | **Ready** (ART has built battlers/portraits/cards for all 8) |
| 3 habitat identities (§5), landmarks, zone cues | ART | **Ready**; ART needs the real map layout from DES/ENG first |
| 4 NPC Tamers: roles, positions, text (`vs1_first_session.md` §3) | ART | **Ready** for outfit/hair layers; only the Warden gets a dialogue portrait (`world/vs1_art_counts.md`) |
| Trainer Center (exterior only), Cave Gate, footbridge, 2 POI props | ART | **Ready**; no interior (R-ART-004 answered) |
| Formation / pre-battle screens (R-ART-018) | ART | **Ready**: `ux/formation_setup.md` is the rule source; wireframes still ART's |
| Cards, statuses, interactions I1–I9 | ENG | **Ready** (already built and tested) |
| Region map layout (real, 96×64) | ENG+ART | **Not specified beyond zone sizes/distances**: DES will supply a tile-level layout on request (next task N3) |
| BC rewards, capsule shop, starter kit | ENG | **Blocked on DD-1 and ENG schema** |
| First-session hints (`vs1_first_session.md`) | ENG+ART | **Ready** once DD-2/DD-3 are answered |
| Telemetry (R-DES-009), seeded-account tool | ENG | open since DES-013; needed by the playtest plan |
ART requests to DES still shown OPEN on ART's table: R-ART-001 and R-ART-004 were delivered (`beast_briefs/`, `world/vs1_art_counts.md`) and can be closed by ART; R-ART-005 (world questions D-1…D-6) is answered by `world/vs1_region.md` §1–§3 but I have not walked the six sub-questions one by one (listed in KI-DES-040); R-ART-008/009 (brief template wording, combat-personality vocabulary) are **not yet answered by DES**; R-ART-018 and R-ART-019 are answered by `ux/formation_setup.md` §2 and §4 (fainted wording reconciled, D-DES-036).

## 11. Next tasks (DES)
N1 starter parity pass (S1 option B) with engine re-runs · N2 answer R-ART-005/008/009 line by line · N3 tile-level region layout · N4 Beast/NPC/habitat display-name decision with sources `[VERIFY]` (KI-DES-007) · N5 re-run the Warden formation and party-size sweeps at L7 on the engine (KI-DES-021).

## 12. Answers to ART's playtest-package requests (H-ART-0075; added after merging `main`)
All **P**; none changes a rule. ART may build on them; the director may change any.
| ID | Answer |
|---|---|
| R-ART-020 backdrops | **3 backdrops, one per habitat** (forest, river/lake, cave), no shared fallback. A battle uses the backdrop of the zone where it starts: wild encounters by habitat; Scout = forest; Angler and Eel Pool = river; Prospector, Warden and Glimmer Hollow = cave. The hub has no encounters and no battles. The open centre of at least 280 game px (P, `battlefield_scale.md` R2) stays empty; positions and scale are unchanged until ENG's Redmi 14C measurements |
| R-ART-021 hub scope | P0: Trainer Center exterior with a shop-counter prop, the three exit roads (forest west, river east via bridge, cave gate north) with signposts, spawn point. P1 (only if credits remain): two background buildings. No other NPC in the hub (the keeper in the quests is held with the quest system). NPC visual cues proposed by ART are accepted if they are function-based (hat, pack, tool); no named-group motif (DESIGN.md §4) |
| R-ART-023 card anatomy | A card shows: **name** (longest is 15 characters with the `PH_` prefix, so a 16-character limit; shown without the prefix if DD-3 says so), **AP cost 0–3**, **element**, **power number** (none on pure buffs/heals), **target glyph** for non-default targets, **effect strip** (status or heal), **cooldown badge**. Effect text limit 24 characters ("Heal 15% max HP"). **Five** cards have cooldowns, not four: Ground Stomp 1, Bloom Haze 1, Shock Coil 2, Iron Guard 2, Rune Boon 2 (data). Target glyphs needed: `row_back`, `any`, `ally`, `all_allies`, `all_enemies` (`priority` is the default and needs none; `self` is unused by cards). Effect glyphs: Guard, Heal, Poison, Slow, Stun, Empower (Burn is a status badge only; no VS-1 card applies it). Elements: 7 (Flora, Terra, Venom, Aqua, Volt, Mecha, Arcane) plus none for Basic Attack. Cost gems for 0–3 (Basic Attack is 0; no card costs 4–5 in VS-1). "Guard on self" cards show the Guard glyph plus the attack, as ART says. **Dock vs detail:** the combat dock must show name, cost, element, target and effect glyphs, cooldown; card art is **not required in the dock** (legibility first) and may appear in the collection/detail view. **24 is final for the playtest; the level-20 slot stays empty** (KI-DES-008 default) |
| R-ART-024 (director) | DES view only: option A (no new card art) is enough for play. DES does not decide credits |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-039): audit, Beast and card sheets, habitat identities, NPC/POI spec, BC and capsule proposals, formation review, readiness |
