# 04 Environment and terrain

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

## 1. Ground

| Id | Zone | Tile box | Kit |
|---|---|---|---|
| PTH-01 | north loop path | (29.3,40.0)-(55.0,43.0) | dirt path (E2) |
| PTH-02 | path from monument | (24.7,40.2)-(30.7,43.2) | dirt path (E2) |
| PTH-03 | path under stairs 0 | (31.7,40.2)-(34.3,43.2) | dirt path (E2) |
| PTH-04 | cave approach path | (61.0,40.8)-(69.3,43.5) | dirt path (E2) |
| PTH-05 | south-west path | (23.3,63.5)-(28.0,68.2) | dirt path (E2) |
| PTH-06 | south-centre path | (44.0,65.5)-(48.7,68.2) | dirt path (E2) |
| PTH-07 | east-of-bridge path | (67.3,52.5)-(72.4,56.0) | dirt path (E2) |
| PTH-08 | bottom-right path | (55.0,65.5)-(59.7,68.2) | dirt path (E2) |
| PAV-01 | main plaza cobble | (28.0,50.0)-(54.3,64.5) | cobble paving (E1) |
| PAV-02 | Tamer Center entrance apron | (43.3,49.7)-(49.5,51.0) | cobble paving (E1) |
| PAV-03 | left market square paving | (18.3,54.2)-(32.7,61.7) | cobble paving (E1) |
| PAV-04 | NW terrace paving | (24.3,46.8)-(29.5,54.3) | cobble paving (E1) |
| PAV-05 | east terrace paving by house D | (52.8,46.5)-(55.3,50.2) | cobble paving (E1) |
| PAV-06 | arch promenade paving | (34.7,62.8)-(53.3,66.2) | cobble paving (E1) |
| PAV-07 | bridge approach paving | (54.3,53.7)-(61.5,55.8) | cobble paving (E1) |
| PAV-08 | hut and dock packed earth | (66.0,59.8)-(72.4,64.7) | cobble paving (E1) |

Paving: warm cobble, stone block rows, darker kerbs where it meets planted islands; one medallion inlay (C4) at the plaza centre; a stepped apron before the Tamer Center door. Dirt paths: warm ochre with grass margins. Grass: 4 base variants, 8 transitions (E3). All ground is tile-based: painted tiles with a 47-case edge set built procedurally from a few painted source tiles (existing E1 pipeline), never a baked whole-town picture.

## 2. Stairs (8 flights), walls (11 segments), terraces

| Id | Tile box | Role |
|---|---|---|
| STR-01 | (31.7,36.8)-(33.8,40.7) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-02 | (22.8,43.0)-(24.8,46.5) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-03 | (32.7,43.0)-(34.7,46.0) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-04 | (23.0,60.2)-(25.0,63.3) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-05 | (32.3,62.7)-(34.3,65.2) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-06 | (52.8,62.7)-(54.8,64.7) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-07 | (26.7,50.7)-(28.3,52.5) | stair flight: walkable connector, 2-tile wide, side walls |
| STR-08 | (61.8,43.0)-(62.8,44.0) | stair flight: walkable connector, 2-tile wide, side walls |
| WAL-01 | (19.3,42.8)-(22.8,45.7) | stone retaining wall: blocked, mossy top, plants |
| WAL-02 | (25.0,42.8)-(28.7,45.8) | stone retaining wall: blocked, mossy top, plants |
| WAL-03 | (28.8,42.3)-(31.8,44.0) | stone retaining wall: blocked, mossy top, plants |
| WAL-04 | (28.2,50.8)-(31.5,52.0) | stone retaining wall: blocked, mossy top, plants |
| WAL-05 | (19.8,60.2)-(23.0,62.8) | stone retaining wall: blocked, mossy top, plants |
| WAL-06 | (25.0,61.7)-(32.3,65.5) | stone retaining wall: blocked, mossy top, plants |
| WAL-07 | (34.3,63.2)-(41.5,64.8) | stone retaining wall: blocked, mossy top, plants |
| WAL-08 | (46.7,63.5)-(53.3,65.2) | stone retaining wall: blocked, mossy top, plants |
| WAL-09 | (55.0,61.7)-(60.0,63.5) | stone retaining wall: blocked, mossy top, plants |
| WAL-10 | (53.7,63.3)-(60.0,65.2) | stone retaining wall: blocked, mossy top, plants |
| WAL-11 | (53.3,42.7)-(58.7,44.0) | stone retaining wall: blocked, mossy top, plants |

Terraces are decorative height: gameplay stays at one elevation. Every stair flight is walkable and every area it connects is also reachable without it except the monument terrace and north loop, which the stairs reach (DES to confirm that is acceptable under N12; ART proposes one extra stairless link if not).

## 3. River, waterfalls, bridge, dock

| Id | Element | Tile box |
|---|---|---|
| WTR-01 | Waterfall upper | (66.7,43.0)-(70.0,47.2) |
| WTR-02 | Waterfall lower with splash pool | (63.0,48.3)-(66.7,51.8) |
| WTR-03 | River channel, full course (see water mask) | (58.3,48.5)-(72.4,68.2) |
| WTR-04 | Lily pad A | (64.2,59.0)-(65.5,59.8) |
| WTR-05 | Lily pad B | (60.2,65.7)-(61.7,66.5) |
| WTR-06 | Lily pad C | (61.5,66.7)-(62.8,67.3) |
| BLD-14 | Wooden dock with posts | (63.3,62.3)-(69.2,64.5) |
| BLD-15 | Arched wooden footbridge with railings | (61.3,53.5)-(68.0,56.8) |

The river is blocked water (`~`) with a bridge deck `B` at x62-66, y54-56. Water is 4 animated frames (about 5 fps). Waterfalls: a painted still with procedural flow, foam and mist; a splash pool at the base of the lower fall. Banks: grass edge and rock edge sets. In-water rocks (8 variants), lily pads (3). The dock deck is walkable; its fisher is an ambient character.

## 4. Gardens, hedges, flower beds, planted islands

| Id | Name | Tile box |
|---|---|---|
| PLT-01 | Planter, bed or hedge 1 | (43.3,48.3)-(44.5,49.7) |
| PLT-02 | Planter, bed or hedge 2 | (46.8,48.3)-(48.0,49.7) |
| PLT-03 | Planter, bed or hedge 3 | (39.8,48.2)-(43.3,49.8) |
| PLT-04 | Planter, bed or hedge 4 | (48.3,48.2)-(51.5,50.0) |
| PLT-05 | Planter, bed or hedge 5 | (19.7,56.7)-(22.3,58.0) |
| PLT-06 | Planter, bed or hedge 6 | (28.7,49.7)-(31.5,50.5) |
| PLT-07 | Planter, bed or hedge 7 | (31.5,53.0)-(34.3,54.2) |
| PLT-08 | Planter, bed or hedge 8 | (55.0,48.0)-(60.3,48.8) |
| PLT-09 | Planter, bed or hedge 9 | (56.7,53.2)-(59.3,54.2) |
| PLT-10 | Planter, bed or hedge 10 | (53.8,61.5)-(56.7,62.7) |
| PLT-11 | Planter, bed or hedge 11 | (42.5,63.0)-(43.7,63.7) |
| PLT-12 | Planter, bed or hedge 12 | (48.7,62.8)-(49.8,63.7) |
| PLT-13 | Planter, bed or hedge 13 | (29.8,58.8)-(30.8,59.8) |
| PLT-14 | Planter, bed or hedge 14 | (53.5,60.2)-(56.3,61.5) |
| ISL-01 | Planted plaza island 1 | (41.2,57.3)-(44.8,60.5) |
| ISL-02 | Planted plaza island 2 | (47.5,56.3)-(51.7,59.8) |
| ISL-03 | Planted plaza island 3 | (35.2,55.3)-(36.8,57.3) |
| ISL-04 | Planted plaza island 4 | (41.8,55.7)-(44.5,57.5) |

## 5. Cliff and forest

The row y69 is cliff (`#`). Forest edge strips and dark canopy (F6) frame the town frame; the forest outside remains the existing hab_dense_forest.
