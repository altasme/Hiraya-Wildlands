# 06 Gameplay and navigation overlay

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

Images: `images/p6_navigation_overlay.png` (walkable, blocked, doors, interaction tiles, NPCs, sorting origins), `images/p6_camera_visibility_heatmap.png`. DES owns walkability and collision; everything here is a **proposal derived from ART footprints** and must be validated by DES and ENG (`tools/validate_world`, G1).

## 1. Rules used to derive collision

- Buildings: the whole painted mass is blocked except a 0.5-tile roof overhang band (overhead pass). Walls, rocks and planted islands: full painted box. Fences, planters, hedges: the base row (1 tile). Lamps: 1 tile at the base. Benches and ambient characters: base row. Monument: disc of radius 1.8. Arch: the two pillars only (the passage stays open).
- Floor: paving, path and stair zones read from the reference; everything else defaults to blocked (forest, planted ground).
- Doors: each door has a forecourt; where a planter or hedge footprint covered it a 1 x 2 gap is opened (the reference shows a gap at every door).
- Stair flights extend 0.67 tile past each end onto the landing so tile quantisation cannot cut a connector.

## 2. Validation by ART (a geometry check, not DES validation)

- Walkable tiles in the frame: 588; unreachable from spawn: **0**.
- Doors reachable: **15 of 15** (interaction tiles below).
- Repairs applied beyond the reference-read floor (20): door gap ('BLD-02', 30, 49, 2); door gap ('BLD-03', 22, 51, 2); door gap ('BLD-04', 33, 54, 1); door gap ('BLD-05', 23, 57, 1); door gap ('BLD-06', 32, 59, 1); door gap ('BLD-09', 57, 48, 2); door gap ('BLD-11', 56, 60, 2); door gap ('BLD-13', 69, 62, 1); sealed (2, 18, 54); sealed (4, 18, 60); sealed (4, 20, 40); linked (2, 22, 51, 1); linked (2, 30, 49, 1); sealed (3, 50, 65); linked (10, 55, 65, 1); linked (2, 56, 60, 2); linked (2, 57, 48, 2); sealed (1, 60, 62); linked (14, 63, 62, 1); sealed (3, 71, 60)
- Collision cover: 160 rectangles for the whole map.

## 3. Pacing against DES's current limits

| Route (from spawn (48,51)) | Tile | Steps | DES limit | Result |
|---|---|---|---|---|
| spawn -> Tamer Center entrance (46,50) | (46, 50) | 3 | 6 | pass |
| spawn -> Cave Gate approach (47,25) | (47, 25) | 53 | 40 | **fails** |
| spawn -> Scout (28,51) | (28, 51) | 26 | 30 | pass |
| spawn -> bridge west end (61,55) | (61, 55) | 17 | 35 | pass |
| spawn -> bridge east end (68,55) | (68, 55) | 24 | 47 | pass |
| spawn -> east-bank POI (86,40) | (86, 40) | 57 | - | - |
| spawn -> south arch passage (46,63) | (46, 63) | 14 | - | - |
| spawn -> far south path end (46,68) | (46, 68) | 19 | - | - |

The gate-approach limit fails because the faithful layout puts the Tamer Center body (13 tiles wide) across the old spine and the north is reached by the terraced paths. This is a **DES decision**: raise the limit to about 55, or adopt an extra east lane (a design change ART will not add by itself).

## 4. Doors and interaction points

| Id | Building | Door (ref px) | Door tile | Interaction tile | Steps |
|---|---|---|---|---|---|
| BLD-01 | Tamer Center | (895, 395) | (46, 50) | (46, 50) | 3 |
| BLD-02 | House A | (422, 383) | (30, 49) | (30, 49) | 32 |
| BLD-03 | House B | (160, 440) | (22, 51) | (22, 51) | 32 |
| BLD-04 | House C | (490, 515) | (33, 54) | (33, 54) | 18 |
| BLD-05 | Market shop | (205, 605) | (23, 57) | (23, 57) | 39 |
| BLD-06 | Cafe | (468, 690) | (32, 59) | (32, 59) | 28 |
| BLD-07 | Blue-awning stall | (640, 705) | (38, 60) | (38, 60) | 19 |
| BLD-08 | Notice kiosk | (785, 695) | (42, 60) | (42, 60) | 15 |
| BLD-09 | House D | (1235, 345) | (57, 48) | (57, 48) | 12 |
| BLD-10 | House E | (1175, 515) | (55, 54) | (55, 54) | 12 |
| BLD-11 | House F | (1207, 720) | (56, 60) | (56, 60) | 23 |
| BLD-12 | Waterside hut (upper) | (1592, 468) | (69, 52) | (69, 52) | 28 |
| BLD-13 | Waterside hut (lower, by the dock) | (1590, 780) | (69, 62) | (69, 62) | 38 |
| BLD-14 | Wooden dock | (1520, 790) | (67, 63) | (67, 63) | 35 |
| BLD-15 | Arched footbridge | (1340, 550) | (61, 55) | (61, 55) | 17 |

Interaction tile is the walkable tile in front of the door. House doors have no function yet.

## 5. Ambient NPC positions (placeholders, no function)

| Id | Description | Tile | Blocked tile |
|---|---|---|---|
| NPC-01 | greeter at Tamer Center door | (43.67, 51.17) | (43, 51) |
| NPC-02 | plaza walker | (50.33, 54.17) | (50, 54) |
| NPC-03 | hero in plaza centre | (45.67, 56.83) | (45, 56) |
| NPC-04 | north path walker | (55.6, 41.33) | (55, 41) |
| NPC-05 | bridge walker | (64.17, 54.33) | (64, 54) |
| NPC-06 | cafe guest | (32.0, 60.67) | (32, 60) |
| NPC-07 | stall vendor | (38.0, 59.17) | (38, 59) |
| NPC-08 | stall customer | (37.07, 60.5) | (37, 60) |
| NPC-09 | fisher on dock | (64.67, 63.17) | (64, 63) |

## 6. Sorting

Draw order by sorting origin y ascending, ties by x (placement standard R1-R9). Origin = centre of the footprint base. Buildings carry an overhead image for the 0.5-tile band. Players walk behind a tree or building when their feet row is north of the origin. Stairs, paving, water and decals are ground.

## 7. Camera visibility (17 x 9 tiles, centred on every walkable tile)

588 windows: sorted objects in view min 6, mean 21.6, p95 34, **max 39** (trees, props, buildings, NPCs; ground cells excluded). Plus 17 x 9 ground cells with up to 3 overlays each.
