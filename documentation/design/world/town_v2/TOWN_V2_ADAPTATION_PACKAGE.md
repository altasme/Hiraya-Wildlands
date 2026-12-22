# Town Package v2 — DES adaptation package

Owner: DES. 2026-12-22. D-DES-075, H-DES-0085. **PROPOSED. Nothing here is applied.** No change was made to `data/`, the approved tile map, encounter rules or gameplay scope. Everything below awaits the director. Labels: CLIENT-APPROVED (CA), DIRECTOR-APPROVED, PROPOSED (P), TBD.

Inputs: `documentation/art/town/` (index, blueprint 02, overlay 06, manifest, ART tile map and cover). Tool: `verify_town_v2.py` (stdlib, read-only; results in `verify_*.txt`) and `verify_town_v2_checkstep.ts` (runs ENG's `checkStep` on every adjacent tile pair; run with Node 26 from `server/`).

## 1. Verdict

ART's composition can be kept **entirely**, with **one** small DES-side map repair that ART's own check could not see (the forest is cut off from the town, §3) and **three** ambient-NPC placements to move. The Cave Gate limit of 40 is **PROPOSED by DES**, not approved: the recommendation is to **raise it to 56** and keep ART's composition (§4). Five decisions are the director's (§9). The size change 96×64 → 96×70 is **not** covered by D-DES-072 Q6 and needs an explicit decision; no schema change is needed (`size` allows up to 1024).

| Variant | Map file | Cover | Result |
|---|---|---|---|
| ART as proposed | `art/town/data/..._town_v2_proposed.txt` | 153 rects (DES exact cover; ART lists 160) | 6 checks FAIL (§3) |
| **DES revised (recommended)** = ART + west lane (6 tiles) + 3 NPC moves | `region_ph_01_tilemap_town_v2_des_revised.txt` | `collision_cover_town_v2_des_draft.json`, 153 rects | all pass except the PROPOSED gate limit (55 > 40, §4) and the Scout sight item (§8) |
| Option East lane (revised + 6 tiles at x53, y41–46) | `..._option_east_lane.txt` | `..._option_east_lane_draft.json`, 154 rects | gate approach 37 steps (limit met); needs an ART art change (a gap in wall WAL-11) |

Rules-level evidence: ENG's `checkStep` on all 26 548 adjacent tile pairs, both variants: **0 mismatches** against the tile map (every step onto `#` `T` `~` `C` is refused `blocked`; every step onto free ground, road, bridge and the entrance is accepted; the gate refuses `gated` when closed; entrance (46,50) enterable from the south and the footprint not enterable from it). This is a rules-level test, not a live websocket or Godot test.

## 2. Map validation (96×70, 56×32 frame)

| Check | Result |
|---|---|
| Rows × columns | 70 × 96 |
| Fixed anchors | spawn (48,51) `S`, entrance (46,50) `e` unchanged; Scout (28,51), Prospector (52,30), Warden (47,26), Eel Pool (86,40), Glimmer Hollow (48,3) all walkable and reachable with the gate open; Glimmer Hollow not reachable with the gate closed |
| Cave and gate | cave zone [33,0,30,24] and gate [45,24,6,1] unchanged |
| Bridge | 15 tiles x62–66, y54–56; the only crossing (Eel Pool unreachable without it); no bridge tile inside a habitat zone |
| Zones (ART §3 re-cut) | no overlaps; forest 440/614 walkable = 71.7 % (rule ≥ 70 %), river 442/709 = 62.3 % (rule ≥ 60 %), cave unchanged |
| Hub rectangle x40–55, y46–58 | fully inside the no-encounter frame; spawn and Tamer Center entrance inside the frame |
| "town_v2" zone | **not needed as data**: the schema has no no-encounter zone; "no encounters" simply means the tiles lie outside every habitat rect (as the hub does today). Only the forest and river rects are re-cut |
| Reachability (ART as proposed) | **346 walkable tiles unreachable** (x10–64): the west forest strip, ART's 0-unreachable count covered only the frame; see §3 |
| Reachability (DES revised) | every walkable tile reachable (0 unreachable) |
| Encounter-eligible tiles (reachable, walkable) | forest 440 (today 853), river 442 (today 603), cave 429 (unchanged) |
| Road tiles inside habitat zones | 80 (today 172) |

## 3. Defects found in ART's proposal (all repaired in the revised variant, none edited in ART's files)

| # | Defect | Evidence | DES repair (PROPOSED) |
|---|---|---|---|
| D1 | **West forest cut off.** The west road (x13–16, y43–47) ends at a wall, rock and tree crown (x17–22). Only 98 of 440 forest tiles are reachable; the first habitat cannot be entered from the west | BFS from spawn | open 6 tiles (17..22, 46) as road; no footprint of ART's list covers row 46 there (House B starts y47, WAL-01 ends y45.7). ART to paint a lane or a stair landing there |
| D2 | NPC-06 (cafe guest) stands on the only approach tile of the cafe door (32,59); the door is unreachable | BFS: door tile in a 1-tile pocket | move to (33,60) |
| D3 | NPC-05 (bridge walker) blocks deck tile (64,54) | 5-wide deck loses a lane | move to (60,54) (west landing); never on a deck |
| D4 | NPC-09 (fisher) blocks the dock end (63,62)–(63,63) | 2-tile pocket | move to (63,62) |
| D5 | Scout (28,51) faces `right` at a blocked tile (29,51): the on-sight challenge can never fire | `inSight` port: facing right = 0 tiles | decision S1 (§8) |
| D6 | ART's cover has 160 rectangles; DES's exact cover of tiles `# T ~ C` has 153, equal to the tiles | verifier | use DES cover (ART's cover is not used by this package) |

## 4. Cave Gate approach (53 steps, ART) — recommendation

Today 27 steps; ART's layout measures 53 (55 with the three NPC tiles blocked and the DES count to tile (47,25)). Lower bound with trees ignored is 35, so the cost is the 13-wide Tamer Center body plus the terrace trees. The limits in D-DES-073 are DES **proposals**, not director-approved rules.

| Option | Steps | Composition | Cost | DES view |
|---|---|---|---|---|
| **A. Raise the limit to 56 (recommended)** | 55 | unchanged | none | 55 steps at 4 steps/s is under 14 s; the gate is a progression gate (Warden fight), not a pacing sprint; the first-session path never needs the gate before the Warden |
| B. East lane x53, y41–46 | 37 | needs a gap through the wall WAL-11 (y43) and fence FEN-05 (53,45) | ART art change, unknown credits | meets 40; spends composition on a shortcut that the reference does not show |
| C. Shorten by moving the Tamer Center | n/a | breaks the fixed footprint rule (D-DES-072 Q3) | no | rejected |

Other limits (PROPOSED, from D-DES-073) with the revised map: Tamer Center entrance 3 (limit 6), Scout 26 (30), bridge west end (61,55) 17 (35), bridge east end (68,55) 24 (47): all pass. New proposed limits to record: gate approach ≤ 56, Prospector (52,30) 55 steps, Warden (47,26) 54, Eel Pool POI 57.

## 5. The 16 ART adaptation requests (assessment only)

| # | ART request | DES assessment | Needs |
|---|---|---|---|
| 1 | Region 96×70 | **Feasible in data**; conflicts with D-DES-072 Q6 (96×64). `verify_layout.py` asserts 64 rows (DES tool, update on approval) | director decision DQ-1 |
| 2 | Tamer Center mass x39–51, y42–49 (104 tiles blocked in DES tile map), entrance (46,50) fixed | Entrance and spawn unchanged; the old 4×3 footprint grows to 13×8. Inside the former hub rectangle; no service added | director (with DQ-1) |
| 3 | Forest re-cut to [10,24,30,13] + [10,37,7,32] | Rule ≥ 70 % holds (71.7 %); loses 413 encounter tiles; conflicts with "habitat boundaries preserved" (Q6) | DQ-2 |
| 4 | River-lake re-cut (4 rects) | Rule ≥ 60 % holds (62.3 %); loses 161 tiles; the bridge excluded rect [66,44,7,3] is replaced by the bridge at x62–66, y54–56 (inside the no-encounter frame) | DQ-2 |
| 5 | Bridge to x62–66, y54–56; npc_ph_02 (Angler) to about (68,55); east link x73–75 | Bridge 15 tiles, only crossing, outside zones. Angler (68,55) walkable, 24 steps; NPC `challenges_on_sight` false so no cone rule applies. The east link exists (bridge east end connects to east-bank road) | DQ-1 |
| 6 | West road/terrace paths | **Defect D1**: add the 6-tile west lane | revised map |
| 7 | Spine ends at north loop y40; paths run around the TC | Accepted; road lanes x47–49 north of y41 stay clear (cave road to Prospector and Warden intact) | none |
| 8 | Gate approach limit | §4: raise to 56 | DQ-3 |
| 9 | New cover (160 rects) | Replaced by DES exact cover 153 rects; ENG test lanes (y=46) and the 99-rect cover on main need re-verification on the new map | ENG after approval |
| 10 | 9 ambient NPCs block their tiles | Accepted for 9 tiles with 3 moved (D2–D4); 2 stand on already blocked tiles | revised map |
| 11 | Reference cave entrance drawn as a sealed rock arch (65–69, 37–41) | Decorative only; **not** a second gate. Making it a gate is a progression change: not proposed | none (keep sealed) |
| 12 | POI (86,40) reachable 57 steps | Confirmed (57) | none |
| 13 | Encounter rules unchanged | Confirmed: no rule, rate, roll or lifecycle changes; only zone rects change | none |
| 14 | No new legend letters; single elevation | Accepted; the DES tile map treats stairs and terraces as ordinary walkable ground, so no gameplay rule depends on elevation (stair art itself not assessed) | none |
| 15 | Camera 17×9 unchanged | Accepted (client/ENG matter, no design effect) | none |
| 16 | Browser load budget; zone streaming | Out of DES scope; noted: BR-31 headroom ≈ 6 MB, whole-town PNG ≈ 44 MB so streaming is mandatory (ART/ENG); confirmed no DES objection | ENG/ART |

## 6. Building and structure validation (DES revised map)

Footprint = ART `footprint_tiles` (x,y,w,h); "blocked" = tiles of the footprint that are `T`/`C` in the DES map (the tile map blocks the painted rectangle, so counts may exceed ART's). Interaction tile = door tile, walkable, reachable. Sorting origin = ART's (bottom-centre of the footprint base). Doors have **no function**; no building is a service (D-DES-072 Q5).

| Id | Building | Footprint | Blocked | Door = interaction | Steps | Sort origin |
|---|---|---|---|---|---|---|
| BLD-01 | Tamer Center | 39,42,13×8 | 104/104 | (46,50) fixed | 3 | (45.5,50.0) |
| BLD-02 | House A | 28,45,4×4 | 16/16 | (30,49) | 32 | (30.1,49.5) |
| BLD-03 | House B | 21,47,3×5 | 13/15 (door gap) | (22,51) | 32 | (22.6,51.8) |
| BLD-04 | House C | 31,50,5×4 | 20/20 | (33,54) | 18 | (34.0,54.0) |
| BLD-05 | Market shop | 19,52,9×6 | 51/54 (door gap) | (23,57) | 39 | (23.6,57.8) |
| BLD-06 | Cafe | 29,55,5×5 | 23/25 (door gap) | (32,59) | 28 | (31.5,60.0) |
| BLD-07 | Blue-awning stall | 36,57,4×1 | 4/4 | (38,60) | 19 | (38.0,60.3) |
| BLD-08 | Notice kiosk | walkable | 0 | (42,60) | 15 | (42.8,60.0) |
| BLD-09 | House D | 55,43,5×5 | 25/25 | (57,48) | 12 | (57.8,48.5) |
| BLD-10 | House E | 55,50,4×4 | 16/16 | (55,54) | 12 | (57.0,54.0) |
| BLD-11 | House F | 53,56,6×4 | 24/24 | (56,60) | 23 | (56.3,60.5) |
| BLD-12 | Waterside hut upper | 68,49,3×3 | 9/9 | (69,52) | 28 | (69.8,52.5) |
| BLD-13 | Waterside hut lower | 68,60,3×3 | 8/9 (door gap) | (69,62) | 38 | (69.6,62.8) |
| BLD-14 | Wooden dock | walkable | 0 | (67,63) | 35 | (66.2,64.5) |
| BLD-15 | Arched footbridge | walkable (x62–66, y54–56) | 0 | (61,55) | 17 | (64.7,56.8) |

Ambient NPC tiles (collision, art layer only, no function, no dialogue, no challenge): NPC-01 (43,51), 02 (50,54), 03 (45,56, already blocked), 04 (55,41), 05 **(60,54, moved)**, 06 **(33,60, moved)**, 07 (38,59, already blocked), 08 (37,60), 09 **(63,62, moved)**. 7 of 9 add collision.

## 7. Navigation and gameplay compatibility (DES revised)

| Route from spawn (48,51) | Steps |
|---|---|
| Tamer Center entrance (46,50) | 3 |
| Scout (28,51) | 26 |
| Bridge west end (61,55) / east end (68,55) | 17 / 24 |
| Angler (68,55), proposed | 24 |
| Prospector (52,30) / Warden (47,26) | 55 / 54 |
| Cave Gate approach (47,25) | 55 |
| Eel Pool (86,40) | 57 |
| Glimmer Hollow (48,3), gate open | 78 |
| Nearest forest encounter tile / river / cave | 32 / 29 / 57 |

Encounter-zone boundaries: the hub and the whole 56×32 frame are encounter-free; the forest begins 32 steps and the river 29 steps from spawn (see requirement change R1). No habitat tile is on the bridge; no gate or zone rect changes except the two re-cuts. **Not verified:** encounters by simulation on the new zones, live gateway-level steps, Godot, camera, painted assets, device memory, first-session timing with a human.

## 8. Requirement changes this package would cause (PROPOSED)

| # | Today | Becomes | Source |
|---|---|---|---|
| R1 | Forest 8 tiles from the hub, river 12 (`vs1_region.md` habitat list, `vs1_content_package.md`) | forest 32 steps, river 29 steps | size and re-cut; affects first-session pacing H-list and the HE-x acceptance criteria that mention distance; **director to confirm** |
| R2 | Encounter-eligible tiles forest 853 / river 603 | 440 / 442; wild-encounter chance and pity unchanged, so encounter *count per walked distance* is unchanged but fewer tiles and more walking between zones | zone re-cut |
| R3 | Tamer Center footprint 4×3 | 13×8 painted mass, entrance fixed | ART blueprint |
| R4 | Bridge x66–72, y44–46; Angler (70,45) | bridge x62–66, y54–56; Angler about (68,55) | ART blueprint |
| R5 | Gate approach limit (PROPOSED) ≤ 40 | ≤ 56 | §4 |
| R6 | `size` [96,64] | [96,70] | DQ-1 |
| R7 | Scout facing `right` | `down` (S1) | §3 D5 |

## 9. Decisions requested from the director

- **DQ-1 Region size:** approve 96×70? D-DES-072 Q6 said 96×64 stays and T3/T4 were not authorised. This is the single largest change (it moves the bridge, Angler, zone rects and the whole cover). Recommendation: approve, because the blueprint cannot fit otherwise.
- **DQ-2 Habitat boundaries:** approve the forest and river re-cut (R2)? Recommendation: approve (rules ≥ 70 % / ≥ 60 % hold); alternative is to keep old rects and accept encounters inside the town, which contradicts the no-encounter frame.
- **DQ-3 Gate approach:** option A (limit 56, recommended), or B (east lane, needs ART art change).
- **S1 Scout facing:** change `right` → `down` (7 tiles of cone along the approach from the market; the player arrives from the south). Alternative: keep `right` and accept that the Scout never challenges on sight; or relocate the Scout, which breaks the frozen anchor.
- **DQ-4 West lane:** approve the 6-tile lane (17..22, 46) and ask ART to paint it (no extra buildings; zero credits requested by DES).

If approved, DES would change (DES-owned data, a later task): `data/regions/region_ph_01.json` (`size`, forest/river rects, `blocked` cover of 153 rects, nothing else), `data/npcs/npc_ph_02.json` (Angler tile), `data/npcs/npc_ph_01.json` (Scout facing, if S1 approved); DES documents and the DES verifier. ENG would then re-verify the suite (test lanes at y=46 cross the new town; they must be re-checked), `tools/validate_world` and G1. No schema, rule, price, currency or service change.

## 10. Not done

No map, region data, rule or scope change; no director approval; no ART reply to the 16 items; no live or Godot test; no encounter simulation on the new zones; no first-session timing; ART's painted assets not assessed (zero credits spent or requested); `verify_layout.py` not yet extended to 70 rows (the new verifier replaces it for this package).
