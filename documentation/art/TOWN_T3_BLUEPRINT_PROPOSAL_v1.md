# HIRAYA town T3 proposal: the reference blueprint recreated on adapted DES coordinates (ART, 2026-12-22, H-ART-0164, D-ART-097)

> **SUPERSEDED (H-ART-0165, D-ART-098):** replaced by `documentation/art/town/TOWN_PACKAGE_v2_INDEX.md` (full reconstruction of the reference, per-element accounting, new budget). Kept as history; do not submit to DES.

**STATUS: PROPOSAL for the director, then DES adaptation. 0 credits, no image generation, no DES-owned file edited.** Continues `REFERENCE_BLUEPRINT_TRANSLATION_v1.md` under the director's decision: the reference is the blueprint, no major feature omitted or re-sited to suit the old map, the left cluster stays, and ART may propose changes to DES constraints. Supersedes the "options C1-C10" framing: this is one complete proposal. Production plan and phased budget: `TOWN_T3_PRODUCTION_PLAN_v1.md`.
Files: `masterplan/town_t3.py` (builds the proposed map), `town_t3_doc.py`, `ref_translation.py`; outputs `masterplan/v3/region_ph_01_tilemap_t3_proposed.txt` (96 x 70, DES legend), `town_t3_objects.csv`, `town_t3_proposal.json`; images `overworld/masterplan_v3/t3_reference_beside_layout.png` (reference left, translated layout right on the same tile grid) and `t3_whole_town_composite.png` (whole town at 48 px per tile); `source/e1_ground_road/town_t3_ground.py`, `town_t3_render.py`.

## 1. The proposal in one paragraph
Anchor and scale unchanged from the translation (30 px per tile from the approved Tamer height; Tamer Center door pinned to the DES entrance (46,50); spawn (48,51), Cave Gate, Cave road corridor y25-32 and the north spine above y40 untouched). Instead of shrinking the blueprint, the **world grows to carry it**: a new town frame **x17-72, y37-68** (56 x 32 tiles, no encounters), the region extended south from 64 to **70 rows** (row y69 is the cliff wall), the forest and river habitats re-cut around it, the Tamer Center mass at its reference size, the west road, the north spine's last stretch, the east road and the bridge re-routed through the reference's own paths, and the river reshaped to the reference's course. Everything in the reference has a coordinate: all 32 objects, the left cluster, terraces and stairs, crystal monument, cave, waterfalls, bridge, huts, dock, south arch and promenade.

## 2. Evidence
- **Reference beside layout:** `t3_reference_beside_layout.png`. Same tile grid; the plaza, medallion, lamps, notice board, benches, right houses, bridge and river land where the reference puts them. Honest differences: buildings are flat placeholder boxes; the walkable floor is drawn wider than the reference (the reference's planted islands, fences and terrace walls are not yet separate collision features, see section 7); the river is narrower than the painted one in places.
- **Whole town:** `t3_whole_town_composite.png` (E1 ground and road art, massing, greenery belt, unapproved props).
- **Rev-2 content** (north homes, tea kiosk, workshop, Lane L1...) is gone; none of it was in the reference.

## 3. Coordinate table (final proposed positions; csv and json in `masterplan/v3/`)
| ID | Object | Class (PROPOSED) | Painted tiles | Size | Blocked tiles | Door tile | Interaction tile | Sorting origin |
|---|---|---|---|---|---|---|---|---|
| R01 | Tamer Center (main block and wings) | 3 service (DES fixed) | x38.7-52.3, y41.2-50.3 | 13.7 x 9.2 | 117 | (46,49) | (46,50) walkable | (45.5, 50.3) = (2912, 3221) px |
| R02 | Plaza medallion | 0 decorative inlay | x42.9-48.3, y52.0-54.5 | 5.3 x 2.5 | 0 |  |  | (45.6, 54.5) = (2918, 3488) px |
| R03 | South entrance arch with banners | 0 decorative landmark | x42.5-49.7, y61.5-65.8 | 7.2 x 4.3 | 2 |  |  | (46.1, 65.8) = (2949, 4213) px |
| R04 | Crystal monument in fenced circle | 0 decorative landmark | x19.7-28.3, y37.2-43.2 | 8.7 x 6.0 | 6 |  |  | (24.0, 43.2) = (1536, 2763) px |
| R05 | Cave entrance | 0 decorative (DES has the real Cave Gate elsewhere) | x65.5-68.8, y37.5-40.8 | 3.3 x 3.3 | 16 |  |  | (67.2, 40.8) = (4299, 2613) px |
| R09 | Waterside hut upper (blue roof) | 0 decorative | x68.2-71.5, y49.0-52.5 | 3.3 x 3.5 | 9 | (69,51) | (69,52) walkable | (69.8, 52.5) = (4469, 3360) px |
| R10 | Waterside hut lower (blue roof) and dock | 0 decorative | x68.0-71.2, y59.7-62.8 | 3.2 x 3.2 | 9 | (69,61) | (69,62) BLOCKED: DES to adapt | (69.6, 62.8) = (4453, 4021) px |
| R11 | Upper-left house A (balcony) | 0 decorative | x27.7-32.5, y44.3-49.5 | 4.8 x 5.2 | 20 | (28,48) | (28,49) walkable | (30.1, 49.5) = (1925, 3168) px |
| R12 | Left house B (tall narrow) | 0 decorative | x20.7-24.5, y46.8-51.8 | 3.8 x 5.0 | 15 | (23,50) | (23,51) BLOCKED: DES to adapt | (22.6, 51.8) = (1445, 3317) px |
| R13 | Left house C (flat roof, door right) | 0 decorative | x31.5-36.5, y49.5-54.0 | 5.0 x 4.5 | 25 | (35,53) | (35,54) walkable | (34.0, 54.0) = (2176, 3456) px |
| R14 | Left market with awning and produce | 0 decorative (looks like a shop, no service) | x19.3-27.8, y52.0-57.8 | 8.5 x 5.8 | 48 | (23,56) | (23,57) BLOCKED: DES to adapt | (23.6, 57.8) = (1509, 3701) px |
| R15 | Cafe with terrace and tables | 0 decorative (set dressing) | x25.7-33.8, y54.7-61.3 | 8.2 x 6.7 | 48 | (32,59) | (32,60) BLOCKED: DES to adapt | (29.8, 61.3) = (1904, 3925) px |
| R16 | Blue-awning market stall | 0 decorative | x35.9-40.2, y56.8-60.3 | 4.2 x 3.5 | 12 |  |  | (38.0, 60.3) = (2435, 3861) px |
| R17 | Notice-board kiosk | 0 decorative | x41.3-44.3, y57.2-60.0 | 3.0 x 2.8 | 9 |  |  | (42.8, 60.0) = (2741, 3840) px |
| R18 | Right house upper (balcony) | 0 decorative | x55.0-60.5, y43.0-48.5 | 5.5 x 5.5 | 25 | (57,47) | (57,48) BLOCKED: DES to adapt | (57.8, 48.5) = (3696, 3104) px |
| R19 | Right house middle | 0 decorative | x54.7-59.3, y49.5-54.0 | 4.7 x 4.5 | 20 | (55,53) | (55,54) walkable | (57.0, 54.0) = (3648, 3456) px |
| R20 | Right house lower (with bicycle) | 0 decorative | x53.3-59.3, y55.5-61.0 | 6.0 x 5.5 | 36 | (54,59) | (54,60) BLOCKED: DES to adapt | (56.3, 61.0) = (3605, 3904) px |
| R21 | Lamp NW of plaza | 0 decorative lamp with banner | x38.3-39.7, y47.8-52.6 | 1.3 x 4.7 | 1 |  |  | (39.0, 52.6) = (2496, 3364) px |
| R22 | Lamp NE of plaza | 0 decorative lamp | x51.3-53.3, y47.8-52.7 | 2.0 x 4.8 | 1 |  |  | (52.3, 52.7) = (3349, 3371) px |
| R23 | Lamp W of medallion | 0 decorative lamp | x40.0-41.5, y53.0-58.2 | 1.5 x 5.2 | 1 |  |  | (40.8, 58.2) = (2608, 3723) px |
| R24 | Lamp E of medallion | 0 decorative lamp | x51.0-52.7, y53.2-58.0 | 1.7 x 4.8 | 1 |  |  | (51.8, 58.0) = (3317, 3712) px |
| R25 | Lamp SW | 0 decorative lamp | x41.0-42.5, y59.7-64.0 | 1.5 x 4.3 | 1 |  |  | (41.8, 64.0) = (2672, 4096) px |
| R26 | Lamp SE | 0 decorative lamp | x49.7-51.7, y59.7-63.9 | 2.0 x 4.2 | 1 |  |  | (50.7, 63.9) = (3243, 4090) px |
| R27 | Bench in planted island | 0 decorative bench | x47.5-51.5, y56.5-59.7 | 4.0 x 3.2 | 1 |  |  | (49.5, 59.7) = (3168, 3819) px |
| R28 | Bench north (on the north path) | 0 decorative bench | x42.9-45.5, y38.9-40.4 | 2.6 x 1.5 | 0 |  |  | (44.2, 40.4) = (2830, 2588) px |

Blocked tiles are the tiles whose centre lies under the painted rectangle (look matches collision, rule N2); footprints are ART estimates for DES to confirm. Lamps, benches, medallion, NPC placeholders (positions in the translation document, all unapproved, no function) are in the table or the translation file.

## 4. Circulation and navigation (ART breadth-first check on the proposed map; all 655 walkable frame tiles reachable from spawn, 0 unreachable)
| Route (4-directional steps) | Steps | DES baseline / limit |
|---|--:|---|
| Tamer Center entrance (46,50) | 3 | 3 / at most 6 |
| Cave Gate approach (47,25) | 37 | 27 / at most 40 |
| Scout (28,51) | 26 | 20 / at most 30 |
| new bridge west end (61,55) | 17 | 23 (old west end 65,45) / at most 35 |
| new bridge east end (68,55) | 24 | 31 (old east end 73,45) / at most 47 |
| east bank road (75,47) | 39 | new place |
| DES east POI (86,40) | 57 | new place |
| Warden (47,26) | 36 | new place |
| Prospector (52,30) | 33 | new place |
| south arch passage (46,63) | 14 | new place |
| south path end (46,68) | 19 | new place |
| crystal garden (21,41) | 43 | new place |
| west road entry (16,45) | 44 | new place |
| left market square (30,62) | 29 | new place |
| cafe terrace (28,62) | 31 | new place |
| dock deck (65,63) | 33 | new place |

Reading: spawn to the Tamer Center stays 3 steps. The way to the Cave Gate becomes longer because the old spine tiles y41-46 are under the Tamer Center mass; the route now runs around the east side of the building and along the north path loop (37 steps, DES proposed limit 40). The bridge is closer to the plaza than before (17 and 24 steps instead of 23 and 31). The first-session order spawn, Tamer Center, forest, first fight, Tamer Center, Scout, bridge, gate is unchanged (DES to re-check hint triggers).

## 5. Every DES constraint that needs adaptation (each is a DES decision; ART edited none of them)
| # | Current DES fact | Proposed change | Why |
|--:|---|---|---|
| 1 | Region 96 x 64, last walkable row y62, cliff row y63 | **96 x 70**: rows y63-68 become walkable ground, cliff row y69. No existing coordinate changes (the extension is at the south) | south arch and promenade need rows to y68 |
| 2 | T2 free block x40-59, y33-63 contains no habitat tile | new **no-encounter town frame x17-72, y37-68** (T3-west plus east and south) | left cluster x19-40, river side x60-72 |
| 3 | hab_dense_forest rect (10,24,30,40) | **(10,24,30,13) and (10,37,7,32)**; ART count: forest walkable 71.7 percent (rule 70) | town replaces x17-39, y37-63 |
| 4 | hab_river_lake rects (60,24,28,20), (60,44,6,3), (73,44,15,3), (60,47,28,13) | **(60,24,28,13), (73,37,15,7), (73,44,15,3), (73,47,15,13)**; the bank x60-72, y37-59 joins the town frame | waterside huts, dock, bridge, waterfalls |
| 5 | Tamer Center footprint x44-47, y47-49 (4 x 3); entrance (46,50) | entrance (46,50) and spawn unchanged; **blocked mass x39-51, y41-49** (reference 13.7 x 9.2 tiles painted) | the dominant landmark at reference size; justified alternative submitted for your decision |
| 6 | N spine x47-49 from y25 to y46 | spine **ends at the north loop y40**; y41-46 removed (under the Tamer Center); **secondary lanes** (2 wide) pass east and west of the building; Cave road corridor y25-32 untouched | the reference has no road through the tower |
| 7 | West road diagonal from (13,43) to the hub, Scout (28,51), sign (38,51) | same entry at (16,44-46), re-laid along the reference's terrace path; **Scout stays (28,51)**; sign tile re-placed | left cluster sits on the old diagonal |
| 8 | East road band x54-64, y44-51 to a bridge x66-72, y44-46; npc_ph_02 (70,45) | **bridge moved to x62-66, y54-56**; east road from the hub east edge across it to the east bank, then x74-75, y47-56 to the existing east-bank road; **npc_ph_02 moves to about (68,55)**; poi_ph_01 (86,40) stays (57 steps) | reference bridge is level with the plaza; the old bridge spot is the waterfall |
| 9 | River water x67-73 (y24-46), x64-70 (y47-59), x63-69 (y60-62) | north of the waterfall the course jogs east (x73-77, y37-43); below it follows the reference (x61-68, y44-67, widening south); old water in the town frame becomes land | reference river and waterfalls |
| 10 | No elevation; N12 no stairs-only routes | stairs and terrace walls are **decorative walkable tiles at one elevation**; every flight has a flat alternative | seven flights in the reference |
| 11 | Collision cover draft (99 rectangles, D-DES-073) | regenerate from the approved map (ART map: 4345 blocked tiles in 96 x 69) | town mass, greenery belt, water |
| 12 | `verify_layout.py` asserts 64 rows | update to 70 rows and the new zones; ART ran an equivalent reachability and pacing check only | tooling |
| 13 | Pacing limits (D-DES-073) | proposed results in section 4 all inside the limits | no change to limits |
| 14 | Browser first-load 24 of 30 MB used (BR-31) | town loads by zone chunks (production plan section 5) | richer town |
| 15 | Cave Gate at (45-50, 24) is the real gameplay gate | stays; the reference cave at (65.5-68.8, 37.5-40.8) is a **decorative sealed rock arch** (no tunnel). Option for DES and you: make it the real gate and re-lay the cave road (not proposed by ART) | no new gameplay system |
| 16 | GDD, matrix, acceptance rows that quote hub or Tamer Center dimensions | DES to list and update | consistency |

## 6. What ART validated and what it did not
Validated by ART (own script, offline): reachability of every walkable tile, the 16 navigation destinations, the forest walkable share, blocked-tile counts, that the Cave road corridor (y25-32) and spine above y40 are unchanged. **Not validated:** DES `verify_layout.py` (needs the 70-row update), encounter configuration, server collision, N1-N13 against this layout, placement-standard R1-R9 for the props, any Godot scene, building art. The Beast-matched building style is still unproven (production plan phase A).

## 7. Known limits of this proposal (ART will correct once DES and the director respond)
1. Terrace walls, fences and planted islands are not yet separate blocked features; the floor is the union of path rectangles read off the reference, so some garden islands read as paved floor. 2. The greenery belt is a placeholder (every non-floor frame tile is a blocked tree tile). 3. Coordinates carry the 30 px per tile scale reading (plus or minus 10 percent). 4. The medallion is drawn 5.0 tiles round (reference ellipse 5.3 x 2.5); your call. 5. The south path ends at y68 against dense forest; no exit south (the region has none). 6. NPC and sign placeholders stay unapproved and without function.

## 8. Not done
DES adaptation, your approval, Godot, any generated asset, validators beyond section 6, E2/E3. Nothing is sent to DES until you say so.
