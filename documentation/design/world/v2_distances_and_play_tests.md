# Layout v2: travel distances and actual-play checks

Owner: DES. 2026-12-23. D-DES-079, H-DES-0089. Evidence levels: **document** (map arithmetic), **server play** (a scripted Tamer walking the route through the real `WorldService` with the database, collision, NPC occupancy, sight cones and encounter rolls), **Godot** (not run), **human** (not run).

## 1. Distances from spawn (48,51), 4-directional steps
| Target | Steps | Encounter-free route | Server play result |
|---|--:|---|---|
| Tamer Center entrance (45,50) | 4 | yes | arrived, 4 moves |
| First forest tile (33,36) | 32 | yes (ends at the zone edge) | arrived in 32 moves; no encounter before the forest |
| Four steps into the forest | 35 | no | **first wild encounter at (35,35) on the 35th step** (seed 7) |
| First river tile (73,56) | 30 | yes | arrived in 30 moves, no encounter on the way (town and bridge) |
| Into the river zone | 33 | no | first river encounter at (74,54) on step 33 |
| First cave tile (45,23) | 57 | via gate only | not walked (gate closed) |
| Scout approach (28,52) | 25 | yes | **the Scout's sight challenge fires at (29,54) after 22 moves** (facing down works) |
| Angler approach (67,55) | 23 | yes | arrived |
| Prospector approach (51,30) | 54 | yes | arrived |
| Warden approach (47,27) | 53 | yes | arrived |
| Gate row approach (46,25) | 56 (55 via the forest edge) | yes | arrived in 56 moves; gate refuses `gated` until the flag is set |
| Eel Pool (86,40) | 59 | no (east bank is river habitat) | an encounter fired at (75,55) on step 33 |
The earlier figures "forest 8 tiles, river 12 tiles from the hub" are replaced by **forest 32 steps and river 30 steps** (travel time about 8 s at 4 steps/s). Encounters never fire inside the town frame, on the bridge or at the Tamer Center.

## 2. Findings from the walk
1. The shortest raw route to the cave passes the forest edge, so a player who takes it can meet a wild encounter before the gate; an encounter-free road route exists for the Scout, Angler, Prospector, Warden and gate (56 steps to the gate row, equal to the PROPOSED limit).
2. Gameplay NPCs block their own tile (`occupied`); route targets are therefore approach tiles.
3. Ambient NPCs are blocked in the server cover (9 tiles).
4. The first wild encounter appeared four steps into the forest: the quiet period plus the 10 % base chance make this seed-dependent; it is one seed and proves nothing about the rate.

## 3. Not covered
Godot, browser, the websocket gateway, painted art and human pacing. ENG's browser journey and the first playtest must repeat these walks (routes file `tilemap/region_ph_01_v2_routes.json`, generator `gen_routes.py`, script `tilemap/route_walk_check.test.ts.txt`).

## Ruling R-NPC: NPC tiles and interaction adjacency (D-DES-100, 2026-12-23; answers ENG H-ENG-0114)
**DECISION (DES game rule, matches the implemented server behaviour; no approved value changes):**
1. **Gameplay NPC tiles block movement.** The four NPCs (Scout 28,51; Angler 68,55; Prospector 52,30; Warden 47,26) occupy their tile. A step onto it is refused with `occupied`; the Tamer stays where they were, no step is counted and no encounter is rolled. There is no overlap and no pass-through. Ambient NPCs are blocked by the collision cover (9 tiles).
2. **Discovery locations are not obstacles by this rule** (their own tiles stay as the data defines them; interaction works from their tile or a neighbour).
3. **Interaction adjacency:** the Tamer may interact when the Chebyshev distance to the NPC is 1 or less (diagonals count; the server constant `REACH_TILES = 1`, PROPOSED D-ENG-028 now adopted as the rule). From 2 tiles away the server refuses with `too_far`. The same reach applies to the Tamer Center entrance.
4. **Consequence:** route targets for NPCs are **approach tiles** (the tile next to the NPC), as the DES route file already does.
**Server-level evidence:** `tools/des_check/npc_tile_rule.test.ts` (8 tests: every orthogonal neighbour of each NPC refuses the step with `occupied`; interaction works from every walkable tile within 1 including diagonals; refused with `too_far` from 2 tiles) and `world_walk.test.ts`. **Not shown at Godot level:** ENG's journey exercised interaction with the Scout and Warden, but no Godot run walks into an NPC tile; Godot proof of the refusal is open.
**Effect on ENG's validator (KI-ENG-086), measured on a throw-away edit that was reverted:** making `distances()` treat NPC tiles as obstacles fixes `inside_hab_river_lake` (38 becomes 40, as in the DES route file) but also makes `validate:world` report: NPC targets unreachable (they must become approach tiles), `nav_limit spawn_to_cave_gate_approach` **57 steps against the PROPOSED limit of 56**, and `nav_baseline` 55 recorded versus 57 measured. So the honest path to the Warden is 57 steps once the Warden's tile is respected. **APPROVED by the director 2026-12-23 (D-DES-103):** raise the limit `spawn_to_cave_gate_approach` from 56 to 58 (it is a DES validation limit, not a gameplay value), or move the package's target tile; ENG then adds NPC blocking to `distances()`, retargets NPC navigation entries to approach tiles and regenerates the recorded baselines. DES changed no core file.
