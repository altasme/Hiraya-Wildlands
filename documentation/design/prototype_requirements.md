# Playable prototype: authoritative design requirements (DES, D-DES-053)

Owner: DES. Date: 2026-12-22. Directed by: the director's "PLAYABLE PROTOTYPE CONTENT AND DESIGN PRIORITY". Status: this file **collects and sharpens** what is already approved or PROPOSED; it promotes nothing. Labels: CA = CLIENT-APPROVED, DA = DIRECTOR-APPROVED, P = PROPOSED, TBD. A completed document is not an approval. Names are placeholders (`PH_`). Sources: GDD v2 §3, §4.5–4.6, §5, §7; `vs1_roster.md`, `world/vs1_region.md`, `vs1_first_session.md`, `guided_first_battle_spec.md`, `starter_kit_spec.md`, `data/`, `implementation_status.md`, `decisions.md`, `known_issues.md`.

## A. AMENDMENT 2026-12-22 (D-DES-055): free, non-harvestable starter; no loaners; party built through play
Two director clarifications override every earlier line of this file that conflicts with them (the lines below are patched; the rest stands).
| # | Rule (DIRECTOR DECISION) | Consequence |
|--:|---|---|
| A1 | The player selects exactly **one** of Sprigdeer, Mudhorn, Hoodfang | existing approval kept |
| A2 | The starter is **free of charge**, granted directly to the account, already `tamed`, battle-ready (L1) | no ₱300 purchase, no payment screen, no payment wait for the starter |
| A3 | Only the chosen Beast is granted. The other two options are **not** granted, loaned or added to the party. **No loaners (DR-8 not used) and no additional starter grants** | PS-2 answered |
| A4 | Further Beasts come from normal play: habitat encounter, capture (Essence Capsule), taming (CA prices ₱300 / ₱600 / ₱1,500 by rarity) | a normal player reaches three battle-ready Beasts by taming two more (two Commons = ₱600 in the sandbox) |
| A5 | The starter is **permanently ineligible for harvest**, at any level and under any harvest eligibility rule | enforced by the **server**; hiding it in the client is not enough |
| A6 | Other Beasts keep the normal harvest rules unchanged (L10 / L30 CA, BE, confirmation) | no change |
### A.1 Data and server requirements for ENG (exact; DES supplies content, ENG owns schema and code)
1. **Distinguish the starter from other Beasts in account data.** Each owned Beast row carries an immutable `acquisition` value, set when the row is created: `starter_grant` (the free starter), `capture` (captured then tamed), later values for future sources. The harvest rule reads this field. Do not infer "starter" from species or from the purchase table, because a captured Sprigdeer is an ordinary Beast.
2. **Harvest refusal:** preview and confirm both reject a Beast whose `acquisition = starter_grant`, before any ledger work, with a stable reason code `starter_not_harvestable` and no BE credit, no Beast removal, no state change. A crafted request, a replay or a second device must get the same refusal. The Beast list endpoint returns `harvestable: false` (derived on the server) so the client never offers the action, but the client is not trusted.
3. **Grant, not purchase:** the starter pick endpoint creates the Beast in one transaction with the starter kit grant (C1, C3–C9 unchanged), is idempotent per account (unique key; a second pick is refused), takes no price and writes **no PHP ledger or purchase row**. The client sends only the species id.
4. **Kit trigger (amends C2):** the kit is granted by the successful starter grant (it was "successful fulfilment of the starter purchase"). Quantities (3 Essence Capsules, 1 Healing Potion), atomicity and the unique key are unchanged.
5. **Guided fight (G3):** "the species bought with `sku_starter_beast`" reads "the species granted as the starter".
6. **`sku_starter_beast` and the CA value guard:** the ₱300 SKU file and `tools/validate_data/ca_values.ts` still assert ₱300. DES does **not** edit them (CA value; ENG owns the guard). ENG decides how the validator treats a retired SKU after the director/client confirmation (A.3).
7. **Tests (ENG):** starter harvest preview refused; starter harvest confirm refused with L10 and L30 (seeded levels), BE ledger and Beast row unchanged; a captured-and-tamed Beast of the same species at L10 is harvestable; second starter pick refused; starter creates no purchase or ledger row; a captured Beast never receives `starter_grant`; replay of the grant creates one Beast and one kit.
### A.2 Presentation and text (P)
- Pick screen: no price; the confirm button reads "Choose {name}"; subtitle "Your first Beast is free." One line on the card: "This Beast stays with you. It can't be harvested." (the harvest limit is shown **before** the choice, because it is permanent).
- Beast details of the starter: the harvest area shows "Starter Beast: can't be harvested." instead of a harvest action; the H12 hint (first Beast reaches Level 10) is not shown for the starter, only for a Beast that is harvestable.
- Reason text for `starter_not_harvestable`: "Your starter Beast can't be harvested."
- First-session text: step 3 "Choose the starter (Sprigdeer, Mudhorn or Hoodfang); it is free" replaces the ₱300 purchase; the sandbox banner remains because taming is a purchase.
### A.3 Conflicts and risks the director must see (nothing here is silently resolved)
| # | Item | Why it matters |
|--:|---|---|
| X-1 | **GDD §4.6 and the approved ₱300 initial-Beast price are CLIENT-APPROVED.** A free starter changes a CA item. This is recorded as a DIRECTOR DECISION for the prototype; DES does not edit the CA value or the validator guard. | CLAUDE.md: CA items change only with client approval. Please confirm the client agrees, or mark the free starter as a prototype-only setting |
| X-2 | GDD §12 says the initial Beast purchase qualifies for HIRAYA NETWORK commissions. A free grant creates **no commission**. | Referral income from every new account's first purchase disappears; the first commissionable purchase becomes the first taming |
| X-3 | **Taming needs payment.** Taming is a PHP purchase and `payments_enabled` is off. With payments off the player can capture but never tame, so a party of three tamed Beasts is impossible. | Capability 4 needs the **sandbox payment provider enabled** in the test build (simulated money, banner shown). This is a feature-flag decision for the director (the client controls payment flags) |
| X-4 | "Challenging NPC Tamers that **require** a three-Beast party": no rule requires three today (cap 3, no minimum). | PS-5: keep it advice (an info line and the Warden hint) or add a hard minimum of three tamed Beasts to challenge. DES does not invent the gate. Default used: advice only |
| X-5 | What may happen to the starter other than harvest (release is TBD, Q-B2)? | Not specified. Default: the starter cannot be released in VS-1 (no release exists in VS-1). Confirm when Q-B2 is answered |
| X-6 | Free starter plus 3 capsules and a potion from the kit | The kit stays as approved; its trigger changes (A.1 item 4) |

## 0. Findings the director must see first
| # | Finding | Effect |
|--:|---|---|
| **F1** | **ANSWERED 2026-12-22 (D-DES-054): the director chose to keep THREE starters.** The brief says "four starter Beasts"; every approved or proposed source says three** (GDD §4.6 "3 starter species", D-23, `vs1_roster.md`, `data/beasts` flag `starter: true` on 01, 02, 03 only, ENG's `GET /starters` and pick screen built for three). DES has **not** invented a fourth. | Decision **PS-1** (section 1.2). ENG must not add a fourth until it is answered |
| **F2** | **ANSWERED (D-DES-055): no loaners; the player tames two more Beasts.** A new player cannot beat the Scout, Angler or Warden with the starter alone. Tamer battles at parity level are lost with 1–2 Beasts and won 47–57 % (68–83 % after the retune) with 3 (KI-DES-044). Three battle-ready Beasts means the ₱300 starter plus two taming purchases (sandbox in the prototype). The director's loaner decision DR-8 is on HOLD. | Capability 4 is **blocked for a normal new account** until **PS-2** is decided. Server and client can still be built and tested with seeded accounts |
| **F3** | The region layout in `data/regions/region_ph_01.json` is **ENG's placeholder** (KI-ENG-021). DES never wrote the final layout, paths, landmarks or exact positions. | Section 2 supplies them (P); ENG replaces the placeholder from it |
| **F4** | BC rewards for NPC wins and first-visit POI bonuses have **no amounts** (D-DES-014, KI-ENG-024; BC economy DD-1 on HOLD). | Prototype uses EXP, flags and the Cave Gate only; BC rewards stay unimplemented. This blocks nothing in the four capabilities |
| **F5** | No schema exists for the guided fight and early band (KI-DES-048); no schema for dialogue lines or the hub's static props. | ENG schemas, then DES data (section 7) |
| **F6** | Guided first fight and early band are approved for VS-1 (D-DES-041, D-DES-046) but **not built** (KI-DES-048). | Needed for a smooth first fight; a build without them still plays but the first fights are harder (`starter_parity.md`) |

## 1. Capability 1: starter selection
### 1.1 What is defined
| Item | Requirement | Status |
|---|---|---|
| Options | PH_Sprigdeer `beast_ph_01` (Flora, S, Support) · PH_Mudhorn `beast_ph_02` (Terra, M, Tank) · PH_Hoodfang `beast_ph_03` (Venom, M, Striker). Common; closed cycle Venom > Flora > Terra > Venom (+25 % / −20 %) | P (D-23, D-DES-008); the Common price match is CA |
| Rule | Pick **one**; **FREE (D-DES-055; supersedes the ₱300 purchase, see A.3 X-1)**; created directly `tamed` at Level 1; exactly one starter per account, permanently not harvestable; the server grants it, the client sends only the species | price CA; flow P (Q-B1) |
| Presentation | After Tamer creation, a screen shows each option's name, element, size class, role words and the three cards at unlock levels; "free" and the not-harvestable line visible before confirm (A.2); confirm step; result text "Your starter Beast is ready. Starter kit: 3 Essence Capsules and 1 Healing Potion."; no species is labelled "best" | P (`ux/tamer_creation.md`) |
| Grant | 3 Essence Capsules + 1 Healing Potion, once, atomic, no backfill, contract C1–C9 | **DA** (D-DES-044, D-ENG-053); ENG acknowledgment of C1–C9 still pending |
| First fight | Guided fight (fixed L2 wild Beast the starter beats: 01→02, 02→03, 03→01) and early level band (first 6 encounters L2–L3) | DA for VS-1 (D-DES-041/046); unbuilt |
| Data | `data/beasts/beast_ph_01…03.json` complete (stats, cards L1/L5/L12, ids); `data/skus/sku_starter_beast.json`; `data/items/*` for the kit | content-defined, validated |
### 1.2 Decision PS-1: the fourth starter — ANSWERED: keep three (director, D-DES-054)
The options below are kept as a record; S3 is the decision. No fourth starter, no parity re-run, no data change.
Only a director decision may add one. DES facts so nothing is guessed:
| Option | What it means | Cost and risk |
|---|---|---|
| **S3 (as built)** | Keep three; closed cycle; guided table complete; N1 fixture covers three paths | none; contradicts the brief's "four" |
| **S4-a** PH_Sailback (`beast_ph_04`, Aqua, Common, S, Striker) as fourth | Only Common species not yet a starter, so ₱300 stays equal to the Common taming price (CA). Data change is one field (`starter: true`). Guided target Aqua > Terra, so Sailback → PH_Mudhorn (forest species; table is data). Sailback is a river Beast, so the "all starters share the forest art set" rationale no longer holds for the pick screen | Aqua sits **outside** the closed cycle (Aqua resists Flora and Venom attacks, is weak to Volt; strong vs Terra) so a fourth pick is not a fourth cycle member; parity re-test of 4 paths, N1 fixture gets a 4th path, `starter_parity.md` and the first-session numbers need a re-run; ENG pick screen, `GET /starters` tests, schema text "3 starter choices" |
| **S4-b** a new species | Not in the roster; art cost, not recommended for VS-1 | ART and ENG work; not proposed |
**DES recommendation (P):** keep **S3** for the prototype unless the director wants four; if four, **S4-a**, with DES delivering the parity re-run and the fourth guided path before ENG builds. Until PS-1 is answered ENG builds for **N = the number of beasts flagged `starter: true` in data**, never a constant of 3.
### 1.3 Acceptance criteria (capability 1)
1. A new account sees exactly the species flagged `starter` in data, each with name, element, size class, role and cards.
2. Choosing and confirming creates one `tamed` L1 Beast with `acquisition = starter_grant` and the kit, with no payment; a second attempt is refused; the two other species are not granted.
3. Cancel at any step creates nothing; a failed request leaves no Beast.
4. The pick screen shows no price and states that the starter cannot be harvested; harvest preview and confirm for it are refused by the server at any level (A.1 tests).
5. Boot routing: an account with a starter never sees the screen again.
6. Starter order and layout are the same for every account (no promotion of one species).

## 2. Capability 2: the first playable area (`region_ph_01`, PH_Region One)
All numbers are **P** except where marked; (x, y) tiles with **y growing southward**; the region is **96 × 64 tiles** (P, Q-W2). The three habitat rectangles, the spawn and the gate are the values already in `data/regions/region_ph_01.json`; this section adds what was missing.
### 2.1 Boundaries, spawn, zones
| Item | Value |
|---|---|
| Walkable area | tiles x 0–95, y 0–63; the map edge is a hard wall (no clipping, no hidden exit) |
| Spawn | (48, 51) in PH_Hub; also the respawn/return point after defeat or "return to Tamer Center" |
| PH_Hub (safe, **no encounters**) | rect x 40–55, y 46–58; contains the Tamer Center, the spawn and the three road starts |
| Dense forest `hab_dense_forest` | rect [10, 24, 30, 40] (x 10–39, y 24–63) |
| River and lake `hab_river_lake` | rect [60, 24, 28, 36] (x 60–87, y 24–59) |
| Cave `hab_cave` | rect [33, 0, 30, 24] (x 33–62, y 0–23); reachable only through the Cave Gate |
| Cave Gate | [45, 24, 6, 1] (x 45–50, y 24), flag `flag_ph_warden_defeated`; solid walls [33, 24, 12, 1] and [51, 24, 12, 1] |
| Between zones (hub, roads) | no encounters; roads are walkable open ground |
### 2.2 Paths (P)
| Path | Route | Purpose |
|---|---|---|
| West road | hub (40, 52) → (28, 51) Scout → forest interior (14, 44) | first habitat, ~8 tiles to the forest edge (first encounter in under 3 minutes, P) |
| East road | hub (55, 50) → footbridge (66–72, 45) → river interior (84, 40) | second habitat; the bridge is a walkable 7-tile crossing |
| North road | hub (48, 46) → Prospector (52, 30) → Warden and Cave Gate (47, 26) → cave mouth (48, 20) → deep chamber (48, 3) | third habitat; gated |
Roads are visual guidance only (no speed bonus); every habitat tile outside obstacles can trigger encounters.
### 2.3 Landmarks and points of interest
| ID | What | Where | Rule | Art |
|---|---|---|---|---|
| L1 | Tamer Center (exterior; services are menus) | (44–47, 47–49), entrance (46, 50) | interact: recovery, shop, return point (CR-19 P) | existing set piece |
| L2 | Cave Gate | (45–50, 24) | closed text / open text (`vs1_first_session.md` §4) | existing set piece |
| L3 | Footbridge | (66–72, 45) | walkable; Angler stands at its east end | existing set piece |
| P1 | `poi_ph_01` PH_Eel Pool | (86, 40) | fixed wild encounter 05 Sparkeel L7, capture allowed, once per account | existing prop |
| P2 | `poi_ph_02` PH_Glimmer Hollow | (48, 3) | needs the gate open; fixed 07 Glimmerbat L9, capture allowed, once per account | existing prop |
| W1…W3 | Habitat entry banners "PH_Dense Forest", "PH_River and Lake", "PH_Cave" | shown on first tile of each zone per visit, 2 s | presentation only | none |
| W4 | Three signposts (one per road start) showing only the destination name | (38, 51), (57, 50), (48, 44) | **optional**, no rule, no new art if the hub tile set has a sign tile; otherwise omit | none or tile |
**Meaningful exploration (P):** the loop is hub → first habitat → capture → rest → second habitat → optional Tamers → Warden → cave → two discovery points. The player has a reason for each direction (a different Beast pool per habitat, one Tamer per road, one gate with a goal). DES adds **no** new reward, collectible, quest or art beyond the above; more landmarks wait for the region content pass (not prototype scope). The world map or minimap is not specified here (no GDD requirement found); ENG may omit it.
### 2.4 Movement and presence (TECHNICAL, ENG values)
4 steps per second, burst 4 (existing data). Walls and blocked tiles per section 2.1.
### 2.5 Required NPCs and locations (all four exist as data; positions P)
| NPC | Position | Role |
|---|---|---|
| `npc_ph_01` PH_Trail Scout | (28, 51) | forest, optional, challenges on sight, 5-tile cone |
| `npc_ph_02` PH_River Angler | (70, 45) | bridge, optional, interact |
| `npc_ph_03` PH_Cave Prospector | (52, 30) | cave road, optional, interact |
| `npc_ph_04` PH_Gate Warden | (47, 26) | regional challenger, interact, once per account, opens the gate |
| Tamer Center keeper | at L1 | **menu title only, no character**; no art, no battle |
### 2.6 Acceptance criteria (capability 2)
1. A new account appears at (48, 51), cannot leave the 96 × 64 map and cannot enter the cave through the closed gate.
2. Walking onto a habitat tile can start encounter checks; walking in the hub or on a road outside the three rectangles never does.
3. The three habitat entry banners appear once per visit.
4. All four NPCs and both POIs are at the listed tiles and are reachable on foot; the Warden and the Hollow need the flag.
5. Defeating the Warden opens the gate for that account and survives logout (server flag).
6. Reconnect or restart returns the player to a legal tile.
7. From the hub the first encounter can occur within 3 minutes of walking (P).

## 3. Capability 3: habitat encounters
Rules (approved lifecycle kept, GDD §5.1 CA system / P values): rarity roll, then species, then level uniform in the range; base chance 10 %, +3 % pity per failed check (reset on an encounter), no check in the first 4 steps after a battle; wild Beasts do not roam; pending, setup, confirmation, expiry and cancel rules are the approved U1–U6 / D-DES-035…038 and are not repeated or changed here.
| Habitat | Levels | Rarity weights | Pool (equal weights inside a rarity) |
|---|---|---|---|
| `hab_dense_forest` | 2–7 | Common 80, Rare 20 | Common 01 Sprigdeer, 02 Mudhorn, 03 Hoodfang · Rare 08 Stinkbloom |
| `hab_river_lake` | 3–8 | Common 75, Rare 25 | Common 04 Sailback · Rare 05 Sparkeel (Q-W1) |
| `hab_cave` | 5–12 | Common 55, Rare 37, Epic 8 | Common 02 Mudhorn · Rare 06 Scalewall · Epic 07 Glimmerbat (Q-W1) |
**Overlays (DA for VS-1):** guided fight (first forest encounter, fixed species per starter, L2), early band (first 6 encounters level 2–3; river 3; cave never). Species data: `data/beasts/beast_ph_01…08.json` (rarity, element, size class, base stats, cards); habitat data: `data/habitats/*.json`; all validated. Capture, taming prices (₱300/600/1,500 CA), the 10-minute wild idle rule and the capture formula are existing rules, unchanged.
**Open, not blocking:** Q-W1 (wild Volt/Arcane; POIs remain the guaranteed source), KI-DES-019 (cave L10–12 harvest), KI-DES-043 (`wild_two_chance_percent` unused: wild encounters are single).
### Acceptance criteria (capability 3)
1. Over a large seeded sample the species, rarity and level distributions in each habitat match the table (tolerance by sample size).
2. No encounter starts outside a habitat zone, in the hub, or inside the cave before the gate flag.
3. After a battle, no check for 4 steps; pity resets on an encounter.
4. Each encounter flows pending → formation/confirmation → battle → settlement without a path that loses or duplicates it (existing tests).
5. First forest encounter is the guided fight and the first six are L2–L3 once KI-DES-048 is built.
6. A wild Beast can be captured with a capsule; capture creates a `captured` Beast; taming is a separate purchase.
7. POIs produce exactly their fixed encounter, once per account.

## 4. Capability 4: NPC Tamer battles
All four are complete in `data/npcs/npc_ph_01…04.json` (rosters, slots, cards, AI profile, trigger, rematch); balance by DES sim and the engine check (`world/vs1_region.md` §5–§7b).
| NPC | Trigger | Roster, Front → Back | AI | Expected player level | Rematch |
|---|---|---|---|---|---|
| Scout | sight, 5 tiles | 08 Stinkbloom L4 · 02 Mudhorn L4 | `aggressive` | 4 | 24 h |
| Angler | interact | 04 Sailback L6 · 03 Hoodfang L6 · 05 Sparkeel L6 | `defensive` | 6 | 24 h |
| Prospector | interact | 04 Sailback L8 · 02 Mudhorn L8 · 06 Scalewall L8 | `defensive` | 8 (easy for 3 equal-level Beasts, KI-DES-047) | 24 h |
| Warden | interact | 03 Hoodfang L7 · 06 Scalewall L7 · 04 Sailback L7 | `elemental` | 7 | once |
Formation is part of the configuration (the Warden's order changes the result from 4 % to 91 %); do not reorder. Identities and dialogue: generic titles, challenge, win, lose and rematch lines in `vs1_first_session.md` §4 (editable by the director, none is a rule). Interaction text above an NPC is the name only.
**Battle rules (existing):** no capture, no flee; player brings at most 3 Beasts to a Tamer (`player_party_cap` 3, D-DES-016); defeat has no penalty (return to the Tamer Center, no loss of Beasts, BC or BE, CR-19) and the NPC can be retried at once; win gives EXP by rule A to surviving participants and sets the NPC's defeated flag; the Warden's win sets `flag_ph_warden_defeated` and opens the gate; BC rewards are TBD (F4) and not part of the prototype.
**Completion and progression:** Scout, Angler, Prospector: optional, EXP only, rematch after 24 h. Warden: the one required step to the cave, Glimmer Hollow and the cave habitat's Epic Glimmerbat. No other unlock is added.
### Acceptance criteria (capability 4)
1. Each NPC shows its roster at the specified species, levels, slots and cards; the Scout triggers on sight, others on interact.
2. The battle starts only after the existing pre-battle confirmation and formation rules; capture and flee are refused.
3. A loss returns the player to the Tamer Center with all Beasts, BC and BE intact; a retry is allowed at once.
4. A win records the defeated flag once, applies EXP to surviving participants, and respects the 24 h cooldown (Warden: once).
5. Defeating the Warden opens the Cave Gate for that account only.
6. Reproducible: the same seed and the same commands give the same battle.
7. **Blocked by PS-2** for a normal new account: see section 6.

## 5. Dependency list: what ENG cannot (or should not) build until DES or the director supplies it
| # | Needs | From | Blocks | Status |
|--:|---|---|---|---|
| D-1 | ~~PS-1~~ **answered: three starters** | director | none; pick screen, guided table and N1 stay as built | closed (D-DES-054) |
| D-2 | ~~PS-2~~ **answered (D-DES-055): taming two more Beasts, no loaners**. New open items: sandbox payments enabled in the test build (X-3), PS-5 minimum-party gate (X-4) | director | capability 4 for a normal account | answered; X-3 and PS-5 open |
| D-3 | Region layout replacing the placeholder; Tamer Center, hub rect, road and signpost positions | DES (this file) → ENG schema fields for hub zone, static props | none for logic; needed for a navigable hub | defined P (section 2), ENG to adopt |
| D-4 | Guided fight and early band schema + data file | ENG schema (KI-DES-048), then DES file (section 3 of `guided_first_battle_spec.md`) | smooth first hour | DES values ready |
| D-5 | Starter kit data file | DES file already in `data/` per D-DES-044; ENG acknowledgment C1–C9 | kit grant active | pending ENG |
| D-6 | NPC dialogue strings with keys (`world.*`) | DES text exists; ENG needs a string table and key list | NPC speech bubbles | DES to supply key list on request |
| D-7 | BC reward amounts for NPC wins and POIs | director (DD-1 HOLD) | none for the four capabilities | held |
| D-8 | Art for hub tile set, Tamer Center exterior, Cave Gate, footbridge, two POI props, four NPC sprites | ART | looks only; placeholders run | ART-owned |
| D-9 | Android device verification of everything | ENG/director | "playtest-ready" only | outstanding |

## 6. Readiness report
Stages (DR-1): **D** content-defined, **P** content-produced (data or assets exist), **I** integrated (built and wired, tested), **R** playtest-ready (device-verified, acceptance met, no blocker). DES reports ENG's state from `implementation_status.md`; DES did not run the client.
| Capability | D | P | I | R |
|---|---|---|---|---|
| 1 Starter selection | **yes** for three; **no** for four (PS-1) | data for 01–03 yes; kit file yes | pick screen built, tested and routed at boot (D-ENG-051); kit server side built, not active, no client text (D-ENG-053) | **no** (not device-verified; PS-1; guided fight unbuilt; kit not acknowledged) |
| 2 First playable area | **yes (P)** now, in this file | region data = ENG placeholder; POI data placeholder positions; no hub props data | placeholder world scene with encounter initiation built and tested (D-ENG-043); hub, roads, banners unbuilt | **no** |
| 3 Habitat encounters | **yes** | habitat and species data validated | server encounter lifecycle built; client confirmation/formation built; guided fight and early band unbuilt | **no** (human play-test absent; balance by simulation only) |
| 4 NPC Tamer battles | **yes** | four NPC data files validated | server NPC logic built (ENG-014); client integration only as pre-battle cancel/confirm tests; BC rewards absent | **no** (blocked by PS-2 for a normal account; not device-verified) |
Everything above "yes" is a specification or a simulation. **No human play-test has been run; no balance is final.**

## 7. Exact data and requirement requests to ENG (no guessing)
1. Treat the starter list as data (`starter: true`), count not fixed at 3; update the schema description text only after PS-1.
2. Schema for `onboarding_vs1` (guided fight, early band) as in `guided_first_battle_spec.md` §3; DES then adds `data/onboarding/onboarding_vs1.json`.
3. Region fields for the hub (a no-encounter rect) and static props; DES then replaces the placeholder values by section 2 (positions P). Keep spawn (48, 51), habitat rects, the gate and walls.
4. NPC and POI positions: adopt the tiles in 2.3 and 2.5 (they equal the current placeholders except none changes; the hub rect and Tamer Center are new).
5. String keys for NPC and world texts (`vs1_first_session.md` §3–§4).
6. Do not implement BC rewards, loaners, a fourth starter, or any new landmark mechanic until the matching decision exists.
7. Tests to add: starter count from data; no encounters in the hub; guided fight; Warden flag opens the gate for one account only; loss returns to the Tamer Center with nothing lost.

## 8. Decisions requested from the director
| ID | Question | DES recommendation |
|---|---|---|
| PS-1 | ~~Three or four starters~~ **ANSWERED: three (D-DES-054)** | done |
| PS-2 | ~~How a new player reaches three Beasts~~ **ANSWERED: acquire and tame two more, no loaners (D-DES-055)** | done |
| PS-5 | Is a minimum of three tamed Beasts a hard gate for Tamer challenges, or advice only | advice only (no new rule invented) |
| X-1 / X-3 | Client confirmation of the free starter (CA ₱300); enable sandbox payments in the test build so taming works | confirm both |
| PS-3 | Adopt section 2 (hub rect, Tamer Center position, roads, signposts) as the VS-1 region layout | adopt |
| PS-4 | Confirm that BC rewards stay out of the prototype | confirm |
