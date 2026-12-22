# 02 Master town blueprint

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

Replaces the footprint-only T3 proposal (`../TOWN_T3_BLUEPRINT_PROPOSAL_v1.md`, superseded). Images: `images/p2_master_blueprint.png` (tile space, gridded, element outlines), `images/p9_reference_beside_blueprint.png` (reference left, translation right, same pixel frame). Map: `data/region_ph_01_tilemap_town_v2_proposed.txt` (96 x 70, DES legend). Manifest: `data/town_manifest_v2.json`.

## 1. What the blueprint requires of the world

The reference is a 55.7 x 31.4 tile overview. Every part of it is kept at its measured position. The world changes around it:

- **Town frame** x17-72, y37-68 (56 x 32 tiles), no encounters. It is a new zone, `town_v2`.
- **Region** grows from 96 x 64 to **96 x 70**: six southern rows (the arch promenade and the south path), new cliff row y69.
- **Tamer Center**: painted mass (38.7,41.2)-(52.3,50.3) tiles (13.7 x 9.2), blocked as `C` over 92 tiles. The entrance (46,50), spawn (48,51), Cave Gate and the cave road corridor do not move.
- **Spine**: the north spine x47-49 ends at the north loop (y40). The Tamer Center body now occupies y41-49, so the route from the hub to the Cave Gate runs around it (see pacing).
- **West**: the left shop and house cluster occupies x17-39; the forest habitat loses those tiles (re-cut below). Scout (28,51) stays and is inside the left market square.
- **East**: the river takes the reference's course; the bridge moves to x62-66, y54-56; a new east link x73-75 reaches the existing east-bank road.

## 2. Landmark coordinates (tile box; centre; sorting origin)

| Element | Id | Tile box | Sort origin (x,y) |
|---|---|---|---|
| Tamer Center | BLD-01 | (38.7,41.2)-(52.3,50.3) | (45.5,50.0) |
| Plaza medallion | LMK-04 | (42.9,52.0)-(48.3,54.5) | (45.6,54.3) |
| Crystal monument | LMK-01 | (21.8,37.3)-(26.3,41.8) | (24.1,41.8) |
| South arch | LMK-02 | (42.5,61.5)-(49.7,65.8) | (46.1,65.8) |
| Cave entrance (rock face) | LMK-03 | (65.3,37.2)-(69.7,41.0) | (67.5,40.8) |
| Waterfall upper | WTR-01 | (66.7,43.0)-(70.0,47.2) | (68.3,47.0) |
| Waterfall lower | WTR-02 | (63.0,48.3)-(66.7,51.8) | (64.8,51.7) |
| Footbridge | BLD-15 | (61.3,53.5)-(68.0,56.8) | (64.7,56.8) |
| Dock | BLD-14 | (63.3,62.3)-(69.2,64.5) | (66.2,64.5) |
| Hut upper | BLD-12 | (68.2,49.0)-(71.5,52.5) | (69.8,52.5) |
| Hut lower | BLD-13 | (68.0,59.7)-(71.2,62.8) | (69.6,62.8) |
| Market shop | BLD-05 | (19.3,52.0)-(27.8,57.8) | (23.6,57.8) |
| Cafe | BLD-06 | (29.2,54.7)-(33.8,60.0) | (31.5,60.0) |

## 3. Zones (PROPOSED re-cut)

| Zone | Rects (x,y,w,h) | Walkable share | DES rule |
|---|---|---|---|
| hab_dense_forest | [[10, 24, 30, 13], [10, 37, 7, 32]] | 71.7% (440/614) | >= 70% |
| hab_river_lake | [[60, 24, 28, 13], [73, 37, 15, 7], [73, 44, 15, 3], [73, 47, 15, 13]] | 62.3% (442/709) | >= 60% |
| hab_cave | [[33, 0, 30, 24]] | unchanged | unchanged |
| town_v2 (new, no encounters) | [[17, 37, 56, 32]] | - | new |

## 4. DES constraints that must adapt (each is an ART request, not an edit)

| # | Constraint today | Blueprint requires | Evidence |
|---|---|---|---|
| 1 | Region 96 x 64; `verify_layout.py` asserts 64 rows | 96 x 70 | town map file |
| 2 | Tamer Center footprint x44-47, y47-49 (4 x 3) | mass x39-51, y41-49 (13 x 9 painted 13.7 x 9.2); entrance unchanged | 02 section 2 |
| 3 | Dense-forest habitat x10-39, y24-63 | re-cut to [10,24,30,13] + [10,37,7,32]; x17-39 below y37 becomes town | walkable share 71.7% |
| 4 | River-lake habitat rects | re-cut to follow the reference river | walkable share 62.3% |
| 5 | Bridge x66-72, y44-46; npc_ph_02 (70,45) | bridge x62-66, y54-56; npc_ph_02 to about (68,55); new east link x73-75 | bridge ends 17 and 24 steps from spawn |
| 6 | West road diagonal (13,43)-hub | west entry y44-46 and the terrace paths of the left cluster | 02 map |
| 7 | N spine x47-49 from y25 to the Tamer Center | spine ends at the north loop y40; the loop and lanes run around the Tamer Center | pacing below |
| 8 | Gate-approach pacing limit <= 40 steps | faithful layout gives 53 steps: raise the limit (about 55) or add an east lane (ART will not add one on its own) | pacing table |
| 9 | Server `blocked`: 2 cave rectangles on main; DES cover of 99 rectangles | new cover of 161 rectangles for the whole 96 x 70 map (`data/collision_cover_town_v2_proposed.json`), derived from footprints | 06 |
| 10 | Ambient NPCs not on the map | 9 placeholder characters: their tiles are blocked | 06 |
| 11 | Cave: the Cave Gate at (45-50, 24) | reference cave entrance at about tiles (65.5-68.8, 37.5-40.8) is drawn as a sealed rock arch; option for DES: make it the real gate (not proposed) | 01 |
| 12 | POI (86,40), npc_ph_01 etc. | POI still reachable: 57 steps | pacing table |
| 13 | Encounter rules and rates | no change in rules; town_v2 is a no-encounter zone; forest tiles inside x17-39,y37-68 leave the habitat | zones |
| 14 | Tile map legend | no new letters; stairs, terraces, walls remain `.`/`T` at gameplay level (single elevation) | 04 |
| 15 | Camera 17 x 9 tiles | unchanged; the town is 3.3 screens wide | 06 |
| 16 | Browser load budget (BR-31): about 6 MB headroom | town art needs zone streaming (08, 10) | 10 |

## 5. Circulation

Spawn (48,51) on the plaza. Plaza to Tamer Center door: 3 steps. North: plaza lanes, left stair flights up the terraced paths to the monument and north loop; the loop runs east to the cave approach and the spine. East: east lane, cobble apron, footbridge, east bank, new link to the east-bank road. South: promenade to the arch and the south path. West: left market square, the cafe terrace, house terraces and the west entry. Walkable tiles are reachable at gameplay elevation; stairs and terraces are decorative connectors (N12: no route is stairs-only).
