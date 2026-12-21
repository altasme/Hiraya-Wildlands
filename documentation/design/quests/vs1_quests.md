# VS-1 quests (DES-011): main chain, side quests and one repeatable

Owner: DES. Date: 2026-12-21. Status: **PROPOSED** unless a line says CA. Names and lines are placeholders (`PH_`). Quest data files wait for an ENG quest schema (request **R-DES-008**, §7); this document is their content in the shape the files will take.
Cultural care (DESIGN.md §4): no quest, NPC or place refers to a real ethnic or indigenous group, a real sacred site or a real ritual; nobody is made an enemy by identity. Story text stays generic ("the Warden", "the hollow").

## 1. What the GDD fixes (CA) and what is open
| Item | Rule | Status |
|---|---|---|
| Quest kinds | main story, regional, exploration, discovery, NPC Tamer challenges, collection, repeatables (GDD §17) | CA |
| Rewards | BC, items, materials, "approved progression" (§17) | CA |
| No Tamer EXP, no character levels; world progression by quests, story, exploration, designated challenges (§3.2) | CA |
| Regions unlock by story, regional quests, exploration, defeating a regional challenger (§3.3) | CA |
| BC sources include quests and exploring (§10.2); VS-1 implements quest, battle and exploration rewards (P) | CA / P |
| BE comes only from harvest (§10.3: "other explicitly approved future sources") | CA: **no quest gives BE** |
| Quest rewards are one-time and never damped (D-DES-014) | CA (director direction) |
| VS-1 counts for quests | none fixed by the GDD → this document proposes **6 main + 6 side + 1 repeatable** | P, TBD |

## 2. Design rules (P)
| # | Rule | Why |
|---|---|---|
| QR1 | **No quest requires paying PHP.** Taming a Beast, buying Beast Candy and the ₱300 starter are never a quest step. The player may own the starter before step 1 (creation flow) but quests never ask for a purchase | the main path must not be pay-to-progress (client: paying is optional convenience) |
| QR2 | **No quest gives BE, and none mentions harvest as a goal or a reward.** Harvest is a permanent player decision (CA §6.5); a quest never pushes it | BE only from harvest (CA) |
| QR3 | Quests give BC, consumables (capsules, Healing Potion) and story unlocks only. No Tamer EXP (CA). No Beast EXP either in VS-1 (progression stays through battle) | keeps EXP pacing intact (D-DES-013) |
| QR4 | Every step is completable by the server from events it already records (battle result, capture, NPC `defeated`, POI visit, region entry). No step depends on client claims | TR: server authority |
| QR5 | A quest never needs a specific Beast species the player may not have (the starter pick is free choice). Steps name habitats, NPCs and counts, not species, except Discovery POIs | free team building (formation and species are the player's) |
| QR6 | Quests can be taken in any order inside their gate; main quests are linear; side quests are optional and never block the main chain | clear structure for a first-time player |
| QR7 | A failed Tamer battle never fails a quest: retry at once (CR-19, no penalty) | no frustration |
| QR8 | One-time rewards are server-recorded and idempotent: a retry or reconnect never pays twice | ledger integrity (BC ledger, append-only) |
| QR9 | A step completed before the quest starts counts only if it is a *state* (own a Beast, gate open), never a past *event* (a win). Event steps start counting when the step opens, except Discovery POIs and the regional challenger, which are `once per account` and remembered (see §5 note) | avoid exploit and confusion |

## 3. Reward units
BC amounts are TBD (bc_rewards_analysis §6): quests are sized in **R** (the unit of one on-level battle's BC; starting ratio **R ≈ 50 BC**, TBD, DES-013 calibrates). The Healing Potion costs 500 BC (CA) = about 10 R (P). Capsule = about 2 R (P, price TBD). All figures below are **units of R**; the data file will carry integer BC once R is calibrated.
| Reward tier | Value (P) |
|---|---|
| S | 2 R |
| M | 5 R |
| L | 10 R |
| XL | 20 R |
Main chain total = 47 R plus items (about 1.5 h of on-level battle income); side quests = 29 R plus items. Quests are a small, one-time boost, not an income stream. The repeatable gives 1 R per completion, once per 24 h.

## 4. Main chain "PH_First Season" (6 quests, linear)
Region `region_ph_01`; the player starts with a tamed starter (creation flow). Giver: to keep the 4-NPC art count, the guide is the **Trainer Center keeper**, a non-battling placeholder NPC that reuses a Tamer body (no extra art, counted as a regular NPC sprite, TBD with ART).
| ID | Name | Giver | Steps (all server-checked) | Reward | Unlocks |
|---|---|---|---|---|---|
| `quest_ph_m01` | First Steps | Trainer Center keeper | 1) talk to the keeper. 2) win the guided first battle (forest edge). 3) return | S + 3 capsules | M02 |
| `quest_ph_m02` | First Catch | keeper | 1) win 3 wild battles in the dense forest. 2) capture any 1 wild Beast. (taming is **not** required, QR1) | M + 1 Healing Potion | M03; side quests S01, S02 |
| `quest_ph_m03` | The Forest Road | keeper | 1) defeat PH_Trail Scout (`npc_ph_01`) | M | M04 |
| `quest_ph_m04` | Across the Water | keeper | 1) cross the footbridge into the river area (`reach_area` river). 2) discover PH_Eel Pool (`poi_ph_01`). | M | M05; side S03, S04 |
| `quest_ph_m05` | The Gate Warden | keeper | 1) speak to PH_Gate Warden (`npc_ph_04`). 2) defeat it (regional challenger, once). The Cave Gate opens | XL + 1 Healing Potion | M06 |
| `quest_ph_m06` | Glimmer Hollow | keeper | 1) enter the cave. 2) discover PH_Glimmer Hollow (`poi_ph_02`). 3) return to the keeper: **region objective complete** (stub for the next region, TBD) | L | none in VS-1 |
Total ≈ 2 + 5 + 5 + 5 + 20 + 10 = **47 R**, items: 3 capsules, 2 Healing Potions.
Capsule gift reasoning: the capture step (M02) must be possible with a player who has no capsule; the 3 capsules from M01 are the only way before the shop price is known (price TBD, DES-008).
Gate rule: M05's Warden battle needs the player level band 7 ± 1 (`vs1_region.md` §7; was 8 ± 1 before D-DES-041). M05 shows a **recommended level** hint ("Beasts around Level 7", P, provisional, KI-DES-021) but does not block.

### Dialogue lines (placeholders; ENG string keys `quest.<id>.<line>`)
| Quest | Line (P) |
|---|---|
| M01 intro | "Welcome. Every Tamer begins with a first Beast and a first battle. Head to the forest edge." |
| M02 intro | "Weaken a wild Beast, then use a capsule. Be gentle: a tired Beast is easier to catch." |
| M03 intro | "A scout watches the forest road. Show you can handle a real Tamer." |
| M04 intro | "The river holds Beasts you won't see in the trees. Cross the bridge." |
| M05 intro | "Nobody passes the Cave Gate without proving themselves. The Warden is waiting." |
| M05 complete | "The gate is open. Take your time in there: caves are dark." |
| M06 complete | "You've seen the first corner of the world. There is much more." |
Warden dialogue before battle (P): "Show me how you fight." After defeat: "Well fought. The gate is yours." No taunts about people, groups or places.

## 5. Side quests (6) and one repeatable
| ID | Kind | Name | Steps | Reward | Gate |
|---|---|---|---|---|---|
| `quest_ph_s01` | collection | Field Notes | capture 3 different species | M + 1 capsule | after M02 |
| `quest_ph_s02` | exploration | Walk the Forest | reach 4 forest landmarks (`reach_area` ×4, data TBD with tile map) | S | after M02 |
| `quest_ph_s03` | NPC challenge | Anglers and Prospectors | defeat PH_River Angler (`npc_ph_02`) | M | after M04 |
| `quest_ph_s04` | discovery | Hidden Pool | discover PH_Eel Pool (if not done) and capture or defeat the Beast there | S + 1 Healing Potion | after M04 |
| `quest_ph_s05` | NPC challenge | Into the Dark | defeat PH_Cave Prospector (`npc_ph_03`) | M | gate open (after M05) |
| `quest_ph_s06` | collection | Full Notebook | have 6 different species in the collection | L | after M05 |
| `quest_ph_r01` | repeatable (24 h) | Forest Tidy | defeat 5 wild Beasts in any habitat | 1 R (S/2) once per 24 h | after M02 |
Side total = M+M+M+S+S+L = 5+5+5+2+2+10 = 29 R, plus 1 capsule and 1 Healing Potion (R01 excluded).
`reach_area` landmarks: 4 forest points are placed with the tile map (ART/ENG, TBD); until the map exists S02 is blocked and ships last.
Note QR9: event steps count from when the step is open. Discovery POIs and `defeated` flags are remembered per account, so a player who already did one finds the step instantly satisfied (it is a *state*), never required to repeat a once-only event.
No side quest requires the starter, Epic or a specific species; S06 can be met with any 6 of the 8.

## 6. Step and condition vocabulary (for the ENG schema)
| Step type | Parameters | Server event |
|---|---|---|
| `talk` | npc id | NPC interaction |
| `win_wild` | count, optional habitat id | wild battle victory (capture counts, N11) |
| `capture` | count, optional `distinct_species` | capture success |
| `defeat_npc` | npc id | NPC `defeated` flag set |
| `discover_poi` | poi id | POI visit resolved |
| `reach_area` | area id | region/area enter |
| `own_species` | count (distinct) | state check on collection |
| `region_gate_open` | region/gate id | state: challenger defeated |
Quest fields: `id`, `name`, `kind`, `giver`, `prerequisites` (quest ids), `steps[]`, `rewards` (`bc_r`, `items[{item,qty}]`), `repeat` (`once` | `every_hours`), `hint_level` (optional recommended Beast level). Reward items: `item_capsule` (not yet defined, DES-008 phase 2) and `item_healing_potion` (exists). Everything else is a string key.

## 7. Data readiness and requests
| Item | State |
|---|---|
| Quest data files | not written; no schema; **R-DES-008** (ENG): quest schema with the fields above, reward grant through the BC ledger (one idempotent entry per quest), and quest progress storage per account |
| `item_capsule` | does not exist yet (DES-008 phase 2, R-DES-007) |
| NPC `npc_ph_00` keeper | proposed non-battling placeholder (needs ART sprite reuse decision) |
| Quest tracker UI | needs a UX flow in M2 (GDD §14.6 "quest tracking"): quest log, active marker, step list, reward preview, "claim" automatic on the last step; DES will write it with DES-012 or as a follow-up |
| Open questions for the client | none new; the quest amounts are TBD (R); region-complete stub needs the next region (TBD) |

## 8. Checks the data must pass (when schemas exist)
1. Every referenced id (`npc_`, `poi_`, `item_`, `quest_`, `region_`, habitat) exists.
2. The quest graph has no cycle; M01 is the only quest without prerequisites.
3. No reward grants `BE`, no step names a SKU or a purchase (QR1, QR2).
4. Total one-time BC of the main chain is within 30–60 R (this document's check, P).
5. Every one-time reward has an idempotency key `quest:<account>:<quest_id>`.

## 9. Test cases (T-QUEST)
| ID | Case | Expected |
|---|---|---|
| T-QUEST-1 | complete M01…M06 in order with only the free starter and no purchase | passes |
| T-QUEST-2 | repeat the Scout battle after M03 | no second reward |
| T-QUEST-3 | disconnect after the Warden victory, before the client shows the result | quest still advances once |
| T-QUEST-4 | lose to the Warden, retry | quest not failed; no penalty |
| T-QUEST-5 | capture a Beast but never tame it | M02 completes |
| T-QUEST-6 | do side quest S03 before M04 | blocked until prerequisite |
| T-QUEST-7 | complete R01 twice within 24 h | second gives nothing; the button shows time left |
| T-QUEST-8 | scan all quest data for a BE reward or SKU | none found |
| T-QUEST-9 | claim a quest reward twice (double request) | one ledger entry |

## 10. Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-011: created |
