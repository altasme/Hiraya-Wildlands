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
