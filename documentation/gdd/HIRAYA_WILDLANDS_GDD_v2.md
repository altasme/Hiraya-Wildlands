# HIRAYA WILDLANDS
# Game Design Document — v2.1

| Field | Value | Status |
|---|---|---|
| Project | Hiraya Wildlands | CLIENT-APPROVED |
| Genre | Open-world creature-collection MMORPG | CLIENT-APPROVED |
| Engine (client) | Godot 4.x, latest stable at M0, pinned | CLIENT-APPROVED (engine) / TECHNICAL REQUIREMENT (pinning) |
| Back end | TypeScript (Node.js LTS) + PostgreSQL — see `documentation/TECHNICAL_ARCHITECTURE.md` | PROPOSED (D-06) |
| Business model | Web2: centralized accounts, server-managed gameplay, database-backed currency | CLIENT-APPROVED |
| Visual direction | Painted 2D top-down RPG | CLIENT-APPROVED |
| Platforms | Windows + Android landscape | PROPOSED (D-03) — not stated in v1 |
| Owner | Game Design department (`documentation/departments/DESIGN.md`) | — |

---

## 0. How to read this document

### 0.1 Status labels (client direction, 2026-12-21)
| Label | Short | Meaning |
|---|---|---|
| **CLIENT-APPROVED** | CA | Stated by the client in GDD v1 or later client direction. Preserve exactly. Changing it needs client approval |
| **PROPOSED** | P | A development suggestion. Build prototypes to it, but it is not approved |
| **TBD** | TBD | Not decided, and no default has been chosen. Listed in §19 with the question for the client |
| **TECHNICAL REQUIREMENT** | TR | An implementation detail needed to build the game that does not change the client's mechanics |

Developer assumptions are never CLIENT-APPROVED. Every PROPOSED and TBD item has an ID in
`documentation/decisions.md` (D-xx) or in §19 (Q-xx).

### 0.2 Other conventions
- MUST / SHOULD / MAY have their RFC 2119 meanings.
- Every number the game uses lives in `data/` (TR), so client approval or rebalancing changes data, not code.
- Implementation detail for engineers lives in `documentation/TECHNICAL_ARCHITECTURE.md`.

### 0.3 Change log
| Version | Date | Change |
|---|---|---|
| v1 | — | Client baseline |
| v2 | 2026-12-21 | Lead review draft (superseded) |
| v2.1 | 2026-12-21 | Per client direction: all v1 systems restored as CLIENT-APPROVED; no legal gate; status labels; element table resolved without rebalancing; complete combat, encounter, capture, harvest and economy specs; arithmetic questions raised instead of assumed |
| v2.1.1 | 2026-12-21 | DES-002: §19 adds Q-P2 (taming refund after the Beast was tamed or used); full question log with options and recommendations in `documentation/design/client_questions.md` |
| v2.1.2 | 2026-12-21 | DES-004: §8 points to `documentation/design/combat_rules.md` (rules CR-01…CR-23, worked examples, test vectors); 13 added details N1–N13 are PROPOSED (D-DES-005) |
| v2.1.3 | 2026-12-21 | DES-005a: §2.2 points to the VS-1 roster `documentation/design/vs1_roster.md` (8 species, PROPOSED); sources in `data/_sources.md` |
| v2.1.4 | 2026-12-21 | DES-006: §8.6 and §8.9 point to `documentation/design/cards.md` and `data/cards/`, `data/statuses/` (24 PROPOSED cards + Basic Attack, 6 statuses); status values unchanged |
| v2.1.5 | 2026-12-21 | DES-001/003: §7.4 points to `data/elements/attack_table.json` and `documentation/design/elements.md`; §10 and App. B point to `documentation/design/economy_config.md` and `data/economy/`. No value changed |
| v2.1.6 | 2026-12-21 | DES VFX review: §19 adds Q-V1 (capture device appearance). No rule or value changed |
| v2.1.11 | 2026-12-21 | §5.1 step 3: encounter lifecycle values approved by the director (D-DES-038). No client-approved item changed; §19 Q-FM3 (client) stays open |
| v2.1.10 | 2026-12-21 | §5.1 step 3: pending wild encounter persisted; cancel never rerolls (DIRECTOR-APPROVED, D-DES-037). No client-approved item changed |
| v2.1.9 | 2026-12-21 | §8.3 formation rows updated with director answers (Switch allowed in the same position, cancel/return before confirming, enemy preview limits, fainted-Beast wording; D-DES-036). No client-approved item changed; §19 Q-FM3 (client) stays open |
| v2.1.8 | 2026-12-21 | §8.3 formation setup and lock (DIRECTOR-APPROVED VS-1, D-DES-035); §8.8 Reposition not available in VS-1; §19 adds Q-FM3. No client-approved item changed |
| v2.1.7 | 2026-12-21 | §8.3 note: director approved in principle a future staged formation ladder (D-DES-031). No rule or value changed; VS-1 values stay |
| v2.1.9 | 2026-12-22 | §14.3 production line revised to static battlers (director D-ART-015; DR-6 item 1, D-DES-045); display name "Trainer Center" → "Tamer Center" in §3, §8 and the glossary (D-DES-043; v1 name kept as CA note in the glossary). Appendix B `rig` field unchanged until ENG's schema accepts a battler field. No rule or value changed |

---

# 1. GAME OVERVIEW

## 1.1 Concept — CA
Hiraya Wildlands is an MMORPG combining open-world exploration, creature collection, Beast-centered
progression, tactical turn-based card combat, and a player-driven digital economy.

Players are **Tamers** who explore a shared world divided into regions. They discover and capture
wild **Beasts**, tame them for battle, develop each Beast, complete quests, challenge other Tamers
and take part in multiplayer activities.

The defining mechanic is permanent **Beast harvesting**: a Beast developed to Level 10 or Level 30
may be permanently sacrificed for **Beast Essence (BE)**, the premium currency.

The game operates as Web2 (centralized accounts, server-managed gameplay, database-backed currency
and inventory). Blockchain may be considered in a future phase.

## 1.2 Pillars — CA
1. **Exploration** — regions, habitats, hidden locations, quests, encounters.
2. **Collection** — capture Beasts of different rarities and elements.
3. **Development** — tame and level individual Beasts.
4. **Strategy** — formation-based tactical card battles with elemental matchups and per-Beast AP.
5. **Economy** — earn Beast Coins and Beast Essence through gameplay; take part in the economy.
6. **Community** — other Tamers, PvP, multiplayer activities, invitations through HIRAYA NETWORK.

## 1.3 Target experience — CA
Explore environments to discover Beasts; capture Beasts of different rarities and elements; develop
Beasts rather than a Tamer level; build teams for different encounters; fight NPCs and players;
decide whether to keep or harvest developed Beasts; take part in the BC and BE economy; invite others.

---

# 2. DEVELOPMENT SCOPE AND VERTICAL SLICE

## 2.1 Approach — CA
The ₱18,200 budget is an initial development budget, not a full MMORPG production budget.
Development proceeds incrementally toward the full MMORPG. The architecture MUST allow regions,
Beasts, quests, multiplayer features and economic systems to be added without rebuilding the game.

## 2.2 Vertical Slice VS-1 — CA (contents) / P (counts)
VS-1 demonstrates the actual core gameplay, in this order of build:
1. Tamer creation
2. Overworld exploration
3. Habitat-based encounters
4. Beast capture
5. Beast taming (PHP price, processed through a sandbox payment adapter — TR, no live money)
6. Beast progression
7. Tactical turn-based combat
8. Beast harvesting
9. BC and BE accounting (server ledgers)

| Content | VS-1 count | Status |
|---|---|---|
| Regions | 1 | P |
| Habitats | 3 (dense forest, river/lake, cave) | P |
| Elements | All 12 in data; Beasts in VS-1 cover the elements of its 3 habitats | P |
| Beast species | 8 | P |
| Ability cards | ~24 | P |
| NPC Tamers | 3–4 incl. 1 regional challenger | P |
| Discovery locations | 2 | P |
| Tamer Center | 1 | P |

VS-1 runs against a real server instance (one player at a time is enough) so that capture, taming,
progression, harvesting and both ledgers are server-authoritative from the first build (TR).

Roster (8 species, IDs `beast_ph_01`–`08`, PROPOSED): `documentation/design/vs1_roster.md`.

**Exit criteria (P):** the full loop (create Tamer → explore → encounter → capture → tame → battle →
level → harvest) completes on Windows and Android; ledgers reconcile; combat rules have automated tests;
3 outside playtesters complete the loop.

---

# 3. WORLD AND PLAYER

## 3.1 World — CA
Shared open world divided into regions. Each region has its own environmental identity, encounter
pools, NPC Tamers, quests, landmarks and progression objectives. Environments: forests, caves and
mineral areas, rivers/lakes/coasts, volcanic, frozen, and future specialized habitats.

## 3.2 Tamer — CA
The player's identity for exploration, interaction and multiplayer. Customization: appearance, outfits,
cosmetic accessories, other visual options.

**Tamer Progression Rule — CA:** Tamers have no EXP and no character levels. World progression is
driven by quests, story completion, exploration achievements and designated regional challenges.

Tamer creation (P): body type, skin tone, hair style + color, starting outfit, name (unique,
3–16 characters, profanity-filtered — TR).

## 3.3 Regional progression — CA
Regions unlock through main story completion, required regional quests, exploration achievements,
defeating designated regional challengers, or other world objectives. No Tamer level requirement.
Implementation: each region has a data-driven list of unlock conditions (TR).

## 3.4 Core loop — CA
**Explore → Encounter → Capture → Tame → Develop → Battle → Harvest or Retain → Repeat**

---

# 4. BEASTS

## 4.1 Beast identity — CA
Each Beast has: name and visual design, rarity, element, individual level, health and combat
attributes, attack and ability cards, AP, capture and taming status.

## 4.2 Beast states — TR
| State | Meaning | Can battle | Can level | Can harvest |
|---|---|---|---|---|
| `captured` | Owned, taming not yet paid | No (CA) | No | No |
| `tamed` | Taming paid and confirmed | Yes | Yes | At eligibility (§6.3) |
| `harvested` | Permanently sacrificed | No | No | — (terminal) |

## 4.3 Attributes — P (D-09)
HP, ATK, DEF, SPD, all integers. AP pool per Beast (§8.5).
Growth: `stat(L) = base + floor(growth_tenths × (L − 1) / 10)`. Values per species in data.
Exact formulas remain subject to combat balancing — CA.

## 4.4 Rarity — CA
Common, Rare, Epic, Mythic, Legendary. Rarity affects taming price and harvesting reward (CA).
Effect on stats, encounter probability and ability availability: TBD through balancing (CA wording).
PROPOSED starting point (D-22): encounter weight per rarity in each habitat's data; base-stat total
+0% / +5% / +10% / +15% / +20% by rarity.

## 4.5 Taming — CA
Taming is separate from capture. A captured Beast cannot battle until its taming price is paid.

| Rarity | Taming Price | Reference Multiplier |
|---|---:|---:|
| Common | ₱300 | ×2 |
| Rare | ₱600 | ×2 |
| Epic | ₱1,500 | ×2.5 |
| Mythic | ₱4,500 | ×3 |
| Legendary | ₱15,000 | ×3 |

The reference multiplier's application is not defined in v1 → **Q-E3** (§19).

Taming flow (TR, per TECHNICAL_ARCHITECTURE §9):
1. Player opens a `captured` Beast → "Tame" shows the rarity price.
2. Server creates a purchase for that Beast instance at the server-side price (never a client price).
3. Player pays through the payment provider.
4. Server receives the provider's confirmation → marks the purchase paid → sets the Beast `tamed`
   → records the purchase in purchase history → triggers referral commission processing (§11).
5. Failed, cancelled or expired payment → Beast stays `captured`; nothing is credited.

## 4.6 Initial Beast acquisition — CA (price) / TBD (flow)
New players can acquire an initial usable Beast for ₱300. It introduces capture, taming and collection.
The relationship to the normal capture-and-taming process is TBD → **Q-B1**.
PROPOSED flow (D-23): after Tamer creation, the player is shown 3 starter species, picks one, pays
₱300; the Beast is created directly in `tamed` state at Level 1; a short guided first battle follows.

## 4.7 Captured-Beast storage — P (D-24)
Collection capacity 100 Beasts in VS-1 (TR: server-enforced). Release of captured Beasts: TBD → **Q-B2**.

---

# 5. ENCOUNTERS AND CAPTURE

## 5.1 Wild Habitat Encounters — CA (system) / P (values)
Designated habitat zones hold encounter pools; Beasts do not roam the overworld (CA).

Habitat config fields (CA list; TR format): species, rarity distribution, encounter probability,
environmental conditions, encounter effects, related quests/discovery conditions.

**Flow:**
1. The Tamer moves inside a habitat zone. Every completed tile step (P: 64 px tile) the client
   reports the step; the server validates the movement (TR).
2. The server runs an encounter check on the `encounter` RNG stream: chance = habitat
   `base_chance_percent` (P: 10%) + `pity_percent` (P: +3% per failed check, resets on encounter).
   Minimum spacing (P): no check in the first 4 steps after any battle.
3. On success the server rolls rarity, then species, then level (habitat `level_range`), creates a
   pending wild encounter and tells the client. **The pending encounter is persisted on the server with a stable identity; cancelling or exiting the pre-battle confirmation never rerolls or replaces it, and the player may resume it (DIRECTOR-APPROVED, D-DES-037 and D-DES-038: lifecycle, expiry and idempotent resolution, `ux/formation_setup.md` §9).**
4. Client plays the encounter cue (particles, lighting change, sound, VFX — CA list), P: ≤1.0 s,
   then transitions to the battle interface.
5. Battle (§8) with wild-battle options: capture and flee available.
6. Exit (§5.6).

## 5.2 Habitat ↔ element — CA (v1 table) / P (additions)
| Habitat | v1 affinities (CA) | Proposed additions (P, D-25) |
|---|---|---|
| Dense forests | Flora, Terra, Venom | — |
| Caves and mineral areas | Mecha, Terra | Arcane |
| Rivers and lakes | Aqua | Volt |
| Coastal | Aqua | Aero |
| Volcanic | Pyro, Terra | — |
| Frozen | Cryo | — |
| (new) Shrines/ruins habitat | — | Umbra, Lux |

v1 states these are initial associations and final pools come from content design (CA). Without
additions, Volt, Aero, Umbra, Lux and Arcane have no habitat; they could also be Discovery-only
(**Q-W1**).

## 5.3 Discovery Encounters — CA (system) / P (flow)
Locations: shrines, nests, crystals, abandoned structures, hidden areas, other points of interest (CA).
**Flow:**
1. Player interacts with a point of interest (POI).
2. Server checks the POI's conditions (P fields: required quest step, item, time window, first visit only).
3. Server resolves the POI's outcome: a fixed or rolled rare encounter, a quest discovery, or an item.
4. If an encounter: cue → battle (wild-battle rules, capture allowed unless the POI says otherwise).
5. POI cooldown per player (P: once per account for story POIs; 24 h for repeatable POIs).

## 5.4 Tamer Encounters — CA (system) / P (flow)
NPC Tamers are placed characters near roads, camps, bridges, settlements, landmarks; stationary or on
patrol routes (CA). Interactions: optional battles, quests, regional information, story challenges (CA).
Some challenge on line of sight (CA). Each NPC has a Beast team, element preference and strategy (CA).

**Flow:**
1. Trigger: player interacts, **or** enters the NPC's line of sight (P: 5-tile cone, blocked by
   collision) if the NPC is `challenges_on_sight`.
2. NPC walks to the player (sight trigger) → dialogue.
3. Battle with Tamer-battle rules: no capture, no flee (P).
4. Result: victory → BC and EXP rewards, quest progress, NPC `defeated` flag; defeat → §8.10.
5. Rematch (P): regional challengers once; ordinary NPCs after 24 h.

## 5.5 Essence Capsules and capture — CA (system) / P (rules)
Capsules are activated during the capture process, not thrown (CA). A captured Beast joins the
collection as `captured` (CA). Probability, capsule requirements and rules: TBD in v1 → proposed here.

- Capsule source (P, D-10): BC consumable sold at shops ("Consumables" is a CA BC use). Price in data.
- When (P): inside a wild battle, as the active Tamer's action on any of the player's Beast turns,
  consuming that Beast's turn (no AP cost).
- Target: one wild Beast on the field. NPC Tamer and player Beasts can never be captured (P).
- Chance (P): `chance% = clamp(species.base_capture% × (200 − hp_percent) / 100, 5, 95)` with
  `hp_percent = 100 × hp / max_hp`; integer math; `capture` RNG stream (TR).
- **Success:** capsule consumed; capture animation; Beast created server-side as `captured` with its
  current level; battle ends as a capture victory (other wild Beasts, if any, flee).
- **Failure:** capsule consumed; failure animation; the wild Beast's turn proceeds; battle continues.
- Collection full → capture action disabled with a message (TR).

**Dependency to resolve — Q-B3:** capture happens in battle, and only `tamed` Beasts can battle.
A player with no tamed Beast therefore cannot capture. With a ₱300 initial Beast this means the
initial purchase is required before capture. Client to confirm that is intended.

## 5.6 Transition into and out of battle — TR / P
- **Into:** overworld input locked → cue → screen transition (P: 0.6 s) → battle scene loads team
  and enemies → battle starts. The server holds the battle; the overworld position is saved.
- **Out:** result screen (EXP, level-ups, BC, captures) → transition back to the saved overworld
  position → P: 2 s of no encounter checks and NPC sight immunity.
- **Disconnect mid-battle:** the server keeps the battle snapshot (§8.11); on reconnect the client
  resumes it. P: wild battles expire after 10 min disconnected (counted as flee).

---

# 6. BEAST PROGRESSION AND HARVESTING

## 6.1 Beast-centered progression — CA
Every Beast has its own level, independent of the Tamer. EXP sources: defeating wild Beasts,
battling NPC Tamers, PvP, selected quests, other approved activities (CA). Leveling improves HP,
attack, defense and other stats and may unlock or enhance cards (CA).

## 6.2 EXP — P (D-09)
- EXP to next level: `exp_to_next(L) = 20 + 6 × L²` (P; balance target set by Design).
- Battle EXP: per defeated enemy `= enemy_level × species.exp_yield / 5` (P). The pool is shared between
  the player's participating Beasts by time on the field (P, D-DES-095, Director "Approve EXP rules"):
  weight `max(25, 100 × rounds_on_field / battle_rounds)`; a Beast that fainted after being on the field at a
  round start always gets at least the floor; a surviving Beast needs 2 rounds on the field and one action.
  Exact rule and worked examples: `documentation/design/exp_sharing_proposal.md`, `combat_rules.md` CR-18.
- Card unlocks at species-defined levels (P: 1, 5, 12, 20).

## 6.3 Harvest eligibility — CA (L10 / L30) / P (interpretation, D-11)
v1: "A Beast may be harvested at Level 10 or Level 30."

| Rule | Value | Status |
|---|---|---|
| Harvest tiers | Level 10 tier and Level 30 tier | CA |
| Eligibility for Level 10 reward | Level 10 to 29 | P |
| Eligibility for Level 30 reward | Level 30 | P |
| Level cap | 30 | P → **Q-B4** (is there progression past 30?) |
| May a Level 30 Beast take the Level 10 reward instead | No — always the highest reached tier | P |
| Must be `tamed` | Yes | TR |
| Can't be harvested while in a battle, a PvP queue or a pending trade | Yes | TR |

## 6.4 Harvest rewards — CA
**Level 10**
| Rarity | PHP Reference Value | BE Reward |
|---|---:|---:|
| Common | ₱300 | 1 BE |
| Rare | ₱600 | 2 BE |
| Epic | ₱1,500 | 5 BE |
| Mythic | ₱4,500 | 15 BE |
| Legendary | ₱15,000 | 50 BE |

**Level 30**
| Rarity | PHP Reference Value | BE Reward |
|---|---:|---:|
| Common | ₱600 | 2 BE |
| Rare | ₱1,200 | 4 BE |
| Epic | ₱3,750 | 12 BE ⚠ **Q-E2** |
| Mythic | ₱13,500 | 45 BE |
| Legendary | ₱45,000 | 150 BE |

PHP values are reference values assigned to BE rewards; they do not independently establish a
guaranteed cash payout (CA). ⚠ In every other row, PHP reference ÷ BE = ₱300. Epic L30 gives
₱3,750 ÷ 12 = ₱312.50. One of the two numbers may be a typo (12.5 BE, or ₱3,600). Kept exactly
as written until the client confirms.

## 6.5 Harvest flow and confirmation — CA (requirements) / P (interaction)
The interface MUST show the Beast, rarity, level, BE reward, the permanence of harvesting, and that
the Beast cannot be recovered (CA). Explicit confirmation required (CA).
P interaction (D-26): Beast detail → "Harvest" → summary screen (adds: next tier reward and levels
remaining, if Level 10–29) → press-and-hold "Harvest permanently" for 1.5 s → server processes.
Server (TR): in one database transaction, verify ownership, state and eligibility; set state
`harvested`; write a harvest record; write a BE ledger credit referencing it. Idempotent per request.
Result screen shows the new BE balance. The Beast is removed from teams and the collection view.

---

# 7. ELEMENTAL SYSTEM

## 7.1 Elements — CA
Pyro (Fire), Aqua (Water), Terra (Earth), Volt (Electric), Aero (Wind), Cryo (Ice), Umbra (Shadow),
Lux (Light), Arcane (Magic), Venom (Toxic), Flora (Nature), Mecha (Metal).

## 7.2 How to read the v1 table — P (D-07)
v1 gives "Strong Against" and "Weak Against" lists. The authoritative form is one attack table:
`attack_mod(attacker_element, defender_element)`.
- "A is strong against B" means **A's attacks deal +25% to B** (CA modifier).
- "B is weak against A" is read as the same relationship seen from B's side.
- The −20% modifier (CA) applies when the **defender is strong against the attacker's element**
  (the attack is resisted). Example: Flora attacks Pyro → Pyro is strong against Flora → −20%.
- If both are strong against each other (Umbra↔Lux, CA), both directions are +25%.
- Otherwise 100%.
This is the only reading under which the Umbra and Lux rows are self-consistent. The combat engine
and all UI text (effectiveness hints, Beast detail, tooltips) read from the same `data/elements/attack_table.json` (TR).

## 7.3 The nine inconsistencies and proposed resolutions — P, each needs client approval
The proposal preserves **every relationship stated in v1** by adding the missing reciprocal entry.
Nothing from v1 is removed and nothing else is rebalanced.

| # | v1 statement | Missing reciprocal | Proposed fix | Alternative (if the statement was the error) |
|---|---|---|---|---|
| E1 | Aero strong vs Flora | Flora weak list lacks Aero | Add Aero to Flora's weak list | Remove Flora from Aero's strong list |
| E2 | Lux strong vs Venom | Venom weak list lacks Lux | Add Lux to Venom's weak list | Remove Venom from Lux's strong list |
| E3 | Arcane strong vs Terra | Terra weak list lacks Arcane | Add Arcane to Terra's weak list | Remove Terra from Arcane's strong list |
| E4 | Venom strong vs Flora | Flora weak list lacks Venom | Add Venom to Flora's weak list | Remove Flora from Venom's strong list |
| E5 | Venom strong vs Aqua | Aqua weak list lacks Venom | Add Venom to Aqua's weak list | Remove Aqua from Venom's strong list |
| E6 | Mecha strong vs Aero | Aero weak list lacks Mecha | Add Mecha to Aero's weak list | Remove Aero from Mecha's strong list |
| E7 | Pyro weak vs Terra | Terra strong list lacks Pyro | Add Pyro to Terra's strong list | Remove Terra from Pyro's weak list |
| E8 | Terra weak vs Aqua | Aqua strong list lacks Terra | Add Terra to Aqua's strong list | Remove Aqua from Terra's weak list |
| E9 | Volt weak vs Mecha | Mecha strong list lacks Volt | Add Volt to Mecha's strong list | Remove Mecha from Volt's weak list |

## 7.4 Authoritative table (with proposed fixes applied) — CA content + P fixes
| Element | Strong Against (+25%) | Weak Against (they deal +25% to it) |
|---|---|---|
| Pyro | Flora, Cryo | Aqua, Terra |
| Aqua | Pyro, Mecha, **Terra** (E8) | Volt, Flora, **Venom** (E5) |
| Terra | Volt, Venom, **Pyro** (E7) | Aqua, Flora, **Arcane** (E3) |
| Volt | Aqua, Aero | Terra, Mecha |
| Aero | Venom, Flora | Volt, Cryo, **Mecha** (E6) |
| Cryo | Aero, Flora | Pyro, Mecha |
| Umbra | Lux, Arcane | Lux |
| Lux | Umbra, Venom | Umbra |
| Arcane | Mecha, Terra | Umbra |
| Venom | Flora, Aqua | Terra, Aero, **Lux** (E2) |
| Flora | Aqua, Terra | Pyro, Cryo, **Aero** (E1), **Venom** (E4) |
| Mecha | Cryo, Aero, **Volt** (E9) | Aqua, Arcane |

Data: `data/elements/attack_table.json`; UI wording, fix alternatives and verification: `documentation/design/elements.md`.

**Bold** = proposed addition. Consequence for the client to be aware of (not changed): Flora becomes
weak against 4 elements, while Umbra, Lux and Arcane are each weak against 1. The v1 note that the
Umbra/Lux relationship should be reviewed during balancing (CA) still stands → **Q-C1**.

## 7.5 Damage modifiers — CA
| Matchup | Modifier | Stored (TR) |
|---|---:|---:|
| Strong elemental advantage | +25% | 125 |
| Weak (resisted) matchup | −20% | 80 |
| Neutral | 0% | 100 |

A card's element is used for matchups (P: card element defaults to the Beast's element; "standard
attack" cards are neutral, element `none`).

---

# 8. TACTICAL TURN-BASED CARD BATTLE SYSTEM

Full rules with worked examples and test vectors: `documentation/design/combat_rules.md` (DES-004).
Where that file adds detail (its §23, N1–N13), the detail is PROPOSED (D-DES-005), not client-approved.

## 8.1 Overview — CA
Formation-based, turn-based, not real-time. Players command Beasts through attack and ability cards.
Emphasis: formation management, target priority, card selection, per-Beast AP, elements, team composition.

## 8.2 Layout — CA
Player Beasts left, enemy Beasts right. Each side has three rows: Front (first target priority),
Mid (second), Back (third).

## 8.3 Team and formation — P (D-09)
| Rule | Proposed value |
|---|---|
| Party (Beasts a Tamer carries into battle) | 6 tamed Beasts |
| Active Beasts per Tamer | 3 |
| Slots per row | 1 (Front, Mid, Back) |
| Must all rows be occupied | No; empty rows are skipped by targeting. At least 1 active Beast |
| Reserve | Remaining party Beasts (up to 3) |
| Wild battles | 1 wild Beast (P: 15% chance of 2, placed Front then Mid) |
| NPC battles | NPC team per data (1–6 Beasts, up to 3 active) |
| Formation setup | Before combat the player chooses the 3 active Beasts and their positions (free, no row roles) and confirms (may cancel or return before confirming; once the server accepts and locks it the battle follows the existing encounter rules); the enemy preview shows only information already available to the player; server validates and saves it (**DIRECTOR-APPROVED VS-1, D-DES-035**; `documentation/design/ux/formation_setup.md`) |
| Formation in combat | **Locked** once combat starts: no repositioning, row swap or rearrangement in VS-1 (**DIRECTOR-APPROVED, D-DES-035**). Surviving Beasts never move; a fainted Beast's position is vacated and refilled only by the existing replacement rule (CR-15); Switch is allowed and the replacement takes the same position (D-DES-036); a fainted player Beast stays visible and dimmed in the party panel |
| Position effect | Target priority only; **no position bonus, stat modifier or restriction** (EXISTING) |

> **Future (DIRECTOR, approved in principle, D-DES-031; NOT in force):** staged ladder, board capacity as a data ceiling: Stage 0 (VS-1, the values above) 3 slots / 3 active / party 6; Stage 1 6 slots (2 per row) / 4 active / party 6; Stage 2 9 slots (3 per row) / 6 active / party 9. Stages 1–2 are proposals needing separate design, balance, technical and playtest validation. Front → Mid → Back priority and reserves-in-party-panel are preserved. See `documentation/design/formation_3x3_evaluation.md`.

## 8.4 Targeting — CA (priority) / P (details)
Default targeting goes to the first occupied enemy row: Front → Mid → Back (CA). Some cards bypass
formation and target specific enemies (CA). P target rules per card: `priority` (default),
`any` (bypass), `row_back` (Back first), `all_enemies`, `self`, `ally`, `all_allies`.
UI MUST highlight valid targets and show bypass conditions (CA).

## 8.5 Attack Points — CA (per-Beast pools) / P (values)
Each Beast has its own AP pool; cards consume AP from the acting Beast (CA).
| Rule | Proposed value |
|---|---|
| Starting AP | 2 |
| Regeneration | +2 at the start of that Beast's own turn |
| Maximum AP | 6 (species may override in data) |
| Reserve Beasts | Keep AP; no regeneration while in reserve |
| Card costs | 0–5 AP |

## 8.6 Cards — CA (each Beast has its own set) / P (selection model)
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** Basic Attack and Defend are removed from "Always available" and replaced by **Wait** (0 AP, keeps AP); a Type (Physical/Skill/Defence/Special) is shown on the card, the CA category list is unchanged in data; cards show no damage numbers; one signature Special per species (4 AP, level 10). See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
Categories (CA list): standard attacks, elemental attacks, defensive, support, formation-bypassing, other.
| Rule | Proposed value |
|---|---|
| Model | Fixed loadout — not drawn, no deck, no randomness in availability |
| Card pool | Each species has a card list with unlock levels |
| Equipped | Up to 4 unlocked cards per Beast, chosen outside battle |
| Always available | Basic Attack (0 AP, neutral, power low) and Defend (0 AP) — prevents a no-action state |
| Cooldowns | Optional per card (turns), in data |
| Card acquisition beyond level unlocks | TBD → **Q-C2** |

Cards (VS-1, 24 + Basic Attack, PROPOSED): `documentation/design/cards.md`, `data/cards/`.

## 8.7 Turn order — P
Each round, every active Beast on both sides acts once, ordered by SPD high → low. Ties: random
on the `combat` stream (TR: deterministic from battle seed). SPD changes take effect next round.

## 8.8 Actions on a Beast's turn — P
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** "Defend" is replaced by **Wait**. See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
One of: use an equipped card · Defend (−50% damage taken until its next turn) · Switch (1 AP: swap
with a reserve Beast into the same row; incoming Beast acts next round) · Reposition (1 AP: swap rows
with an adjacent active ally; **not available in VS-1**, formation is locked in combat, D-DES-035) · Essence Capsule (wild battles, §5.5) · Flee (wild battles only, P: 75%
success, uses the turn).

## 8.9 Status effects — P (VS-1 set)
| Status | Effect | Duration |
|---|---|---|
| Burn | Lose 6% max HP at turn start | 3 turns |
| Poison | Lose 8% max HP at turn start | 3 turns |
| Stun | Skip next turn | 1 turn |
| Guard | −30% damage taken | 2 turns |
| Empower | +20% damage dealt | 2 turns |
| Slow | −30% SPD | 2 turns |
Same status reapplied refreshes duration (no stacking). All values in data. Data: `data/statuses/`.

## 8.10 Damage, victory and defeat — P
`damage = max(1, floor(floor(card.power × ATK / max(1, DEF)) × attack_mod / 100) × variance / 100)`,
variance 90–110 on the `combat` stream. Defend and Guard apply after.
- **Victory:** all enemy Beasts fainted, or a capture succeeded.
- **Defeat:** all of the player's party Beasts fainted. P: Tamer returns to the last Tamer Center
  visited; fainted Beasts stay at 0 HP (CA: no automatic regeneration); no Beasts, BC or BE lost.
- **Flee:** wild battles only; no rewards.
- Fainted Beasts can't act or be switched in until recovered (§9).

## 8.11 Battle persistence — TR
Battles run on the server. The server persists a snapshot after every resolved action, so
disconnects and Android process death don't lose state.

## 8.12 PvP synchronization — P (D-27)
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** On timeout the Beast **Waits** (was Defends). See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
- Same core rules (CA): three rows, per-Beast AP, cards, elements, target priority.
- Server-authoritative. Clients send commands for the Beast whose turn it is; the server validates
  and broadcasts the resulting events to both players.
- Turn timer 30 s; on timeout the Beast Defends. Three consecutive timeouts = forfeit.
- Disconnect: 60 s reconnection window, timer keeps running.
- Commands carry a battle ID and turn sequence number; stale or duplicate commands are rejected (TR).
- Matchmaking, ranking and rewards: TBD (CA "to be finalized") → **Q-M1**.

---

# 9. BEAST RECOVERY — CA
Beasts do not regenerate health after battles. Recovery: bring the Beast to a Tamer Center (takes
time), or use purchased recovery items.

| Item | Price | Effect | Status |
|---|---:|---|---|
| Healing Potion | 500 BC | Restores a small portion of health | CA (P: 30% max HP) |
| Beast Candy | ₱350 | Fully restores health | CA |

Tamer Center recovery duration: TBD (CA) → P (D-28): 2 minutes per fainted Beast, 30 s per
damaged Beast, real time, runs while the player does other things. Beast Candy is processed as a
PHP purchase (§10) and qualifies for referral commissions (CA, §11.5).
Recovery design objective — CA: resource management and an optional convenience purchase.

---

# 10. IN-GAME ECONOMY

Economy values as data (CA values exact, undecided values `null`): `data/economy/`, `data/skus/`, `data/items/`; notes and examples: `documentation/design/economy_config.md`.

## 10.1 Currencies — CA
- **Beast Coins (BC):** regular currency for everyday expenses.
- **Beast Essence (BE):** premium currency.
Each has a separate purpose and ledger. No automatic conversion between them.

## 10.2 BC — CA
Sources: quests, defeating wild Beasts, boss raids, exploring, selling items/materials.
Uses: consumables, crafting, equipment upgrades, Beast training, healing, NPC services.
Rewards, prices and sinks balanced during development (CA). VS-1 implements quest, battle and
exploration rewards and consumable/healing spending (P); crafting, equipment, training and raids are
designed in later milestones (P, not removed).

## 10.3 BE — CA
Sources: Level 10 and Level 30 harvesting; other explicitly approved future sources.
Uses: premium cosmetics, special customization, selected premium services, eligible player-to-player
marketplace transactions, conversion to PHP through the withdrawal system.

## 10.4 Ledgers — CA (separation and record types) / TR (design)
Separate, auditable ledgers:
| Ledger | Unit (TR) | Records |
|---|---|---|
| BC ledger | integer BC | earned, spent, transferred (if permitted), adjusted |
| BE ledger | integer micro-BE (1 BE = 1,000,000) — chosen so any future BE granularity fits without migration | harvest credits, spends, transfers (if permitted), withdrawal holds/debits, reversals, adjustments |
| Referral commission ledger | integer centavos (PHP) — currency TBD, **Q-R2** | pending, available, paid, reversed |
| Purchases (PHP) | integer centavos | purchase, payment status, refunds, reversals |
| Withdrawals | integer micro-BE + centavos | request, fee, net, payout status |

Rules (TR): every credit, debit, reversal and payout is an immutable ledger entry with ID, account,
amount, reason code, source reference and timestamp; balances are derived from entries (with a cached
balance reconciled daily); no entry is ever edited or deleted; corrections are new entries.

## 10.5 BE withdrawal — CA
| Policy | Amount |
|---|---:|
| Withdrawal fee | 10% (deducted from the gross withdrawal amount) |
| Minimum cash-out | ₱1,000 |
| Payout currency | PHP |

| Gross | Fee | Net |
|---:|---:|---:|
| ₱1,000 | ₱100 | ₱900 |
| ₱5,000 | ₱500 | ₱4,500 |
| ₱10,000 | ₱1,000 | ₱9,000 |

Subject to account verification, transaction validation, fraud prevention, payout-provider
requirements and applicable requirements (CA). Per v1, the feature is activated in production when
the client approves; development implements it with a server feature flag `withdrawals_enabled` (TR).

Withdrawal flow (TR; formula TBD): request in BE → validate verified account, available BE,
gross ≥ ₱1,000 → convert BE to gross PHP with `be_to_php()` (**TBD — Q-E1; the developer does not
assume a rate**) → fee = 10% of gross → net = gross − fee → place BE on hold → payout via provider →
success: finalize debit; failure: release hold → status visible to player.

## 10.6 Economic sustainability — CA
Implement: currency issuance limits and monitoring, transaction validation, account verification,
withdrawal controls, fraud detection, financial reconciliation, separate records for gameplay rewards
and commercial transactions. The final issuance and redemption model is supported by the client's
financial modeling (CA). Engineering provides the issuance dashboard data (TR): BE issued per day,
by rarity and tier; BE withdrawn; BE outstanding.

## 10.7 Arithmetic check of the economy — for client confirmation
| ID | Finding | Question |
|---|---|---|
| Q-E1 | No BE→PHP rate is stated. 9 of 10 harvest rows imply ₱300 per BE, but v1 says the formula is undefined | What is `be_to_php()`? Fixed rate, variable, or tiered? |
| Q-E2 | Epic L30: 12 BE vs ₱3,750 (= ₱312.50/BE) | Is it 12.5 BE, or ₱3,600? |
| Q-E3 | "Reference Multiplier" ×2/×2/×2.5/×3/×3 equals L30 PHP reference ÷ taming price in every row (600/300, 1,200/600, 3,750/1,500, 13,500/4,500, 45,000/15,000) | Is that its meaning? Is it used in any formula? |
| Q-E4 | Minimum ₱1,000: the examples show it applied to the gross amount | Confirm minimum applies to gross. Is BE divisible when withdrawing (e.g. 3.34 BE)? |
| Q-E5 | Fee is "deducted from the gross withdrawal amount" | Is the fee taken in PHP from the payout (as examples show) — confirm |
| Q-E6 | BE can be spent on the marketplace and cosmetics | Can BE be bought with PHP directly, or is harvesting the only source? |
| Q-E7 | Ledger lists "currency transferred, where permitted" | Which transfers between players are permitted, for BC and BE? |

---

# 11. MONETIZATION — CA
Hybrid model: direct purchases, in-game transactions, premium services, marketplace activity.

Primary streams (CA): initial Beast acquisition (₱300); Beast taming (₱300–₱15,000 by rarity);
Beast Candy (₱350); premium cosmetics and customization; premium services; marketplace transaction
fees (if trading is introduced); BE withdrawal fees (10%).

Transaction eligibility (CA): the game distinguishes genuine purchases, gameplay rewards, currency
generation and withdrawals. All qualifying purchase types are configured on the server.

Principles (CA): show prices before purchase; record successful transactions; prevent duplicate
processing; handle refunds and reversals; never credit before payment confirmation; keep accurate
purchase histories; keep premium transactions separate from gameplay reward calculations.

---

# 12. HIRAYA NETWORK — PLAYER REFERRAL PROGRAM — CA
Every registered Tamer gets a unique referral code and link. Registering through a link permanently
records the direct sponsor. The network extends through generations; unlimited direct referrals;
commissions limited to six levels.

| Level | Relationship | Rate |
|---|---|---:|
| 1 | Direct referral | 5% |
| 2 | Second generation | 1% |
| 3 | Third generation | 1% |
| 4 | Fourth generation | 1% |
| 5 | Fifth generation | 0.5% |
| 6 | Sixth generation | 0.5% |
| **Total** | | **9%** |

Example (CA): ₱1,000 qualifying purchase → ₱50, ₱10, ₱10, ₱10, ₱5, ₱5 = ₱90. ✔ Arithmetic consistent.

**Qualifying (CA):** initial Beast acquisition, PHP taming, premium recovery items incl. Beast Candy,
premium cosmetics and customization, eligible premium services and other approved direct purchases.
**Not qualifying (CA):** harvesting rewards, gameplay BE generation, BE-to-PHP withdrawals, withdrawal
fees, player-to-player transfers, free rewards and promotional credits.

**Dashboard (CA):** referral code, invitation link, direct referrals, total network members, counts
by level, pending, available and total commissions, referral transaction history.

**Server processing (CA, steps 1–7):** verify eligibility → retrieve buyer ancestry → identify
recipients across six levels → calculate → create one commission ledger entry per recipient →
record status → adjust on refund or reversal. Commission record fields (CA): commission ID,
beneficiary, purchasing player, source transaction ID, level, rate, amount, payment status, created at.
Commissions MAY start as pending until settlement/refund conditions are met (CA). Separate ledger (CA).

**Fraud prevention (CA):** one permanent sponsor per account; no self-referral; no referral loops;
duplicate/fraudulent account detection; suspicious purchase monitoring; reversal for refunded or
fraudulent purchases; account verification; server-side computation; auditable records. Commissions
are tied to qualifying purchases, not to recruitment or registration (CA).

**Implementation (TR):** rates stored as basis points (500, 100, 100, 100, 50, 50); amount per
recipient = floor(basis × bps / 10,000) in centavos; production activation via feature flag
`referral_enabled`.

**Open (CA list from v1 §19.5, still TBD):** Q-R1 commission basis (gross price, or net of
discounts/payment fees); Q-R2 payout currency (PHP, BE or other); Q-R3 commission withdrawal
threshold; Q-R4 settlement schedule (when pending becomes available); Q-R5 refund/reversal policy
after a commission was paid out; Q-R6 referral account eligibility; Q-R7 rounding — the proposed
floor-per-recipient leaves fractional centavos with the operator (P, D-29).

---

# 13. MULTIPLAYER AND SOCIAL — CA
- **Shared world:** players see and meet other Tamers while exploring.
- **PvP arenas:** same tactical principles; competitive rules, matchmaking, ranking, rewards TBD (Q-M1).
- **Boss raids:** a BC source; structure, player count, mechanics and rewards designed later (CA).
- **Marketplace:** potential feature; eligible transactions may use BE; may charge fees; permissions,
  listings, limits and anti-fraud TBD (CA) → Q-M2.
- Chat and social features: TBD (v1 §19.6) → Q-M3.
Architecture for all of these: `TECHNICAL_ARCHITECTURE.md` §12.

---

# 14. ART DIRECTION AND UI

## 14.1 Visual direction — CA
Painted 2D top-down RPG. Original identity: painted environments, distinctive Beast silhouettes,
recognizable regions, consistent proportions, cohesive color and lighting, original UI and VFX.
No pixel art; no copying of existing creature-collection franchises' visual identity.

## 14.2 Perspectives — P (D-17)
Overworld: 3/4 top-down (environments, Tamers, NPC Tamers, POIs). Battle: side view, player Beasts
facing right, enemies facing left (CA layout implies this). Beasts appear only in battle and UI
(consistent with CA habitat encounters), so each Beast needs battle art, a portrait and card art.

## 14.3 Beast art — CA
Identity from element, rarity, habitat, personality and combat role; readable silhouettes.
Production (P, D-18, revised by D-ART-015): static painted battlers with reusable effects (hit flash, shake,
faint sink, status cues); attack and cast are shared effects selected by the card. Rigged cutouts were an
experiment and are not required.

## 14.4 World art — CA
Forests with layered vegetation, caves with mineral formations and crystals, rivers/lakes/coasts,
volcanic terrain and lighting, snow and ice. Environments support encounter cues and POIs.

## 14.5 Battle interface — CA
Player left, enemy right; Front/Mid/Back rows; HP; per-Beast AP; available cards; elemental
advantage and weakness; target selection; battle status and results. Add (P): turn order bar,
status icons with remaining turns, capture chance hint.

## 14.6 Interfaces required — CA
Tamer creation and customization; collection; capture; taming; progression; harvesting; Trainer
Center; quest tracking; BC and BE balances; purchase history; withdrawal management; referral
dashboard; multiplayer and PvP.

---

# 15. TECHNICAL DESIGN
Summary (CA requirements; TR/P details in `documentation/TECHNICAL_ARCHITECTURE.md`):
- Godot client for 2D world, movement, interactions, battle interface, UI, multiplayer presentation (CA).
- Centralized Web2: Godot client, dedicated multiplayer game server, centralized accounts,
  database-backed records, server-managed Beasts, BC and BE, transaction and commission ledgers,
  payment and payout integrations (CA).
- The client never determines: ownership, capture results, EXP/levels, harvest eligibility, BE
  rewards, balances, purchase completion, withdrawal eligibility, referral relationships or
  commission amounts (CA).
- Hosting: Vultr Singapore VPS; target 10–20 concurrent players as a testing target, not a capacity
  guarantee (CA).
- Web3: not required for launch; may be considered later (CA).

---

# 16. PAYMENT AND WITHDRAWAL INFRASTRUCTURE — CA
| Provider | Intended function |
|---|---|
| KantoPay | Customer-side purchases |
| SikatPay | Customer-side purchases |
| QuickPay PH | Customer-side purchases |
| Coins.ph Business | Customer purchases and potential payout disbursement |
No provider is finalized (CA). Selection depends on integration compatibility, fees, settlement,
payout capability, commercial approval and requirements (CA).
TR: one `PaymentProvider` and one `PayoutProvider` interface with an adapter per provider, plus a
`SandboxProvider` used in development and VS-1. Integration starts when the client supplies API
documentation and sandbox credentials for a chosen provider (Q-P1). Note: KantoPay, SikatPay and
QuickPay PH returned no results in a web search on 2026-12-21; the client should confirm names/URLs.

Payment processing requirements (CA): initiation, confirmation, reference storage, fulfillment,
failed payments, refunds and reversals, duplicate prevention, purchase history.
Withdrawal processing requirements (CA): request, minimum validation, available-BE validation,
PHP reference calculation, 10% fee, account verification, payout, status tracking, failed-payout
handling, reconciliation.

---

# 17. CONTENT — CA
Regions: exploration areas, habitat encounters, discovery locations, NPC Tamers, main and side quests,
regional challengers, landmarks, progression objectives. Beast content spec: ID, name, rarity,
element, habitat, visual assets, capture configuration, taming price, base stats, level progression,
ability cards, harvesting rewards. Quests: main story, regional, exploration, discovery, NPC Tamer
challenges, collection objectives, repeatables; rewards BC, items, materials, approved progression.
Data formats: Appendix B (TR).

---

# 18. MILESTONES
v1 milestones (CA) mapped to the build sequence (P, D-04):
| Milestone | Contents | Maps to v1 |
|---|---|---|
| **M0 Foundations** | Repo, CI, data schemas, server skeleton, database migrations, accounts (dev), BC/BE ledgers, sandbox payment adapter, art pipeline proof (1 Beast rigged) | M1 Concept & Technical Validation |
| **M1 Combat** | Combat engine on server + battle scene; balance simulator | M1/M2 |
| **M2 Vertical Slice VS-1** | §2.2 items 1–9 end to end | M2 Initial Playable Prototype + M3 ledgers |
| **M3 Multiplayer foundation** | Shared-world presence, zones, 10–20 CCU test on Vultr | M3 Economy & Multiplayer Validation |
| **M4 Economy completion** | First live payment provider, withdrawals, HIRAYA NETWORK, purchase history, dashboards, admin/reconciliation tools | M3/M5 |
| **M5 Early build & expansion** | Quests and NPC content, recovery validation, PvP arenas, more regions/Beasts, raids, marketplace | M4/M5 |

## 18.1 Budget — CA
| Phase | Amount |
|---|---:|
| Feasibility validation (Claude Code ₱1,700; GameLabStudio art ₱1,700) | ₱3,400 |
| Initial development (Claude Max 5x ₱6,500; art ₱3,300; Vultr VPS ₱1,700) | ₱11,500 |
| Contingency (art) | ₱3,300 |
| **Total** | **₱18,200** |
Art totals ₱8,300 (CA). Art MUST quote cost per Beast in M0 so VS-1 counts can be confirmed (P).

---

# 19. OPEN QUESTIONS FOR THE CLIENT (TBD)
Options, recommendations (PROPOSED) and the interim build for every question:
`documentation/design/client_questions.md`.

| ID | Area | Question |
|---|---|---|
| Q-B1 | Beasts | How does the ₱300 initial Beast relate to normal capture and taming? (proposal D-23) |
| Q-B2 | Beasts | Can captured or tamed Beasts be released? Is there a collection limit? |
| Q-B3 | Capture | Capture needs a battle and battles need a tamed Beast — is the initial purchase required before capture? |
| Q-B4 | Progression | Is Level 30 the cap? |
| Q-B5 | Beasts | Can Beasts have traits or variations (v1 §19.1)? |
| Q-C1 | Elements | Approve E1–E9 fixes (§7.3); review Umbra/Lux |
| Q-C2 | Cards | Can cards be acquired other than by level unlock? |
| Q-E1–E7 | Economy | §10.7 |
| Q-R1–R7 | Referral | §12 |
| Q-W1 | World | Habitats for Volt, Aero, Umbra, Lux, Arcane (§5.2) |
| Q-W2 | World | Initial region count and map dimensions |
| Q-M1 | PvP | Matchmaking, ranking, rewards |
| Q-M2 | Marketplace | Permissions, listing rules, limits |
| Q-M3 | Social | Chat and social features |
| Q-P1 | Payments | Which provider first; API docs and sandbox credentials |
| Q-P2 | Payments | A taming payment is refunded or charged back after the Beast was tamed, used or harvested: what happens to the Beast (and to Beast Candy / cosmetics already used)? No automatic rule until the client decides |
| Q-A1 | Accounts | Account verification method and provider for withdrawals |
| Q-T1 | Platform | Target platforms (proposal D-03) |
| Q-FM3 | Battle formation | Director decided that VS-1 formations are arranged before combat and **locked during combat** (no repositioning). The brief stresses "formation management": does the client expect in-battle formation changes? (CA unaffected: three rows, Front → Mid → Back priority, per-Beast AP) |
| Q-V1 | Capture | Appearance and activation of the Essence Capsule (CA: activated, not thrown; nothing else decided) |

---

# 20. DESIGN PRINCIPLES — CA
Beast-centered progression; meaningful collection decisions; strategic combat; exploration-driven
discovery; controlled, server-managed and auditable economic systems; incremental development;
original game identity.

---

# APPENDIX A — GLOSSARY
| Term | Meaning |
|---|---|
| Tamer | Player character. No levels |
| Beast | Collectible creature with its own level |
| Captured / Tamed / Harvested | Beast states (§4.2) |
| Essence Capsule | Item activated in battle to capture a wild Beast |
| BC / BE | Beast Coins (regular) / Beast Essence (premium) |
| AP | Attack Points, per Beast |
| Tamer Center | Recovery location. v1 name "Trainer Center" (CA, D-16); renamed "Tamer Center" by the director (D-ART-038, D-DES-043); client confirmation pending (KI-ART-005). Identifiers keep `trainer_center` |
| HIRAYA NETWORK | Six-level referral program |
| VS-1 | Vertical Slice 1 (§2.2) |
| Web2 | Centralized servers and accounts, no blockchain. Not "browser game" |

# APPENDIX B — CONTENT DATA FORMAT (TR; ENG owns schemas, DES owns values)
One JSON file per entry under `data/<type>/<id>.json`. IDs: lowercase snake_case with a type prefix,
never renamed: `beast_`, `card_`, `elem_`, `hab_`, `poi_`, `region_`, `npc_`, `quest_`, `item_`,
`status_`, `sku_`. Example:
```json
{
  "id": "beast_example",
  "name": "PH_Example",
  "element": "elem_flora",
  "rarity": "common",
  "habitats": ["hab_dense_forest"],
  "base": { "hp": 40, "atk": 10, "def": 8, "spd": 9 },
  "growth_tenths": { "hp": 30, "atk": 8, "def": 7, "spd": 6 },
  "max_ap": 6,
  "exp_yield": 50,
  "cards": [ { "id": "card_vine_lash", "unlock_level": 1 } ],
  "capture": { "base_percent": 35 },
  "art": { "rig": "beast_example__rig", "portrait": "beast_example__portrait", "card": "beast_example__card" }
}
```
Taming prices, harvest rewards, referral rates, withdrawal fee and minimum are **server economy config**
(`data/economy/*.json`, loaded only by the server), not per-Beast fields, so one client-approved change
updates everything (TR).
