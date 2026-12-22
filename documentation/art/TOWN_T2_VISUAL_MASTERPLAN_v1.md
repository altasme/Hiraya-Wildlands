# HIRAYA town T2 visual masterplan v1 and footprint sheets (ART, 2026-12-22, H-ART-0161 and H-ART-0162, D-ART-094)

> **ON HOLD, SUPERSEDED (H-ART-0163, 2026-12-22): do not submit to DES.** The director ruled that the reference image is the actual town blueprint, not a density hint, and that this rev 2 plan (my own building grid) is not ready for DES. The revised translation is `REFERENCE_BLUEPRINT_TRANSLATION_v1.md`. R-ART-058 is withdrawn. The tooling, validators, footprint format and size model in this file remain reusable.


**Status: PROPOSAL for DES adaptation review and director approval. 0 credits spent, nothing generated.** Visual masterplan only, not production art, not imported, not integrated, not run in Godot. Envelope: D-DES-072 (T2, x40-59, y33-63; fixed anchors frozen; decorative buildings uncapped but costed; NPC and signpost placeholders allowed; no new services). Built on the **real DES tile map** (read only); no DES, data, ENG or GDD file was changed. Revision 2 (H-ART-0162) adds: one whole-town image, the DES verifier run, the DES intake crosswalk, per-asset file sizes and load grouping, and the cave corridor check.
Files: `documentation/art/masterplan/` (`town_t2.py` layout and validators, `town_t2_export.py`, `town_t2_des_map.py`, `town_t2_doc.py`; outputs in `v2/`: `town_t2_masterplan.json`, `town_t2_footprint_sheet.json`, `town_t2_footprint_rows.csv` (DES minimal row format), `town_t2_tiles.csv`, `town_t2_mask.txt`, `town_t2_asset_sizes.json`, `region_ph_01_tilemap_t2_proposed.txt` (DES legend)), images in `documentation/art/overworld/masterplan_v2/`.

## 0. See the whole town in one image
`overworld/masterplan_v2/t2_whole_town_composite_64px.png` (greyscale twin `_grey.png`): the entire envelope (x40-59, y33-63) as one scene at 64 px per tile with the E1 ground and road art, the plaza and medallion, placeholder building massing at the proposed sizes, the props and the NPC and signpost placeholders. Plan drawing with footprints, doors, sorting origins and routes: `t2_masterplan_topdown` (file `town_t2_masterplan_topdown.png`). Three 17 x 9 gameplay-scale views: `t2_view_A_...`, `t2_view_B_...`, `t2_view_C_...`. Buildings are flat boxes (no building art exists), props are earlier unapproved sprites: the images prove scale, spacing and layout, **not the final look**.

## 1. Composition (reference used for arrangement only)
- **One axis, one focal point.** The Tamer Center (fixed) and the N spine (x47-49) form the axis; the paved plaza with the **medallion** (48.5, 53.0) is the focal space directly south of the spawn; the **hero tree** closes the south axis.
- **Connected paths.** The three DES roads are untouched. ART adds one cross street, **Lane L1** (y40-41, 2 wide, crossing the spine), and a **south promenade** (y60-62, 3 wide, paved, not a road).
- **Ring of front-facing buildings.** North quarter: Northwest home, Market hall, Tea kiosk (doors onto a paved strip beside Lane L1). Centre: Craft workshop east of the spine. South: Cafe, Southeast home, Greenhouse (doors onto the promenade). All face south (camera), no mirroring.
- **Environmental storytelling at small scale:** pocket garden west of the spine (bench, notice board, shrub, signpost), rest benches on the plaza and promenade, lamps at the door flanks and plaza corners, planter and shrubs, six ambient NPC slots, three signposts, wall lanterns on buildings.
- **Reference elements NOT in the envelope (future ideas, not added):** river, waterfalls, bridge and pier (the river and bridge are outside x40-59 and unchanged), cave entrance (the DES Cave Gate at y24; the cave road corridor y25-32 is untouched, checked below), cliffs and stairs (N12 forbids stairs-only routes), fenced terraces, large market stalls. **Honest comparison:** the reference shows roughly 12 buildings per screen. At the locked camera (17 x 9 tiles, Tamer 1.9 tiles tall) the same buildings at approved door scale fit 2 to 3 per screen; the envelope is about 1.2 screens wide and 3.4 tall. The reference's density is reached by walking the town, not on one screen; a denser single screen would need a camera or building-scale decision (the director's, not assumed).

## 2. Building inventory, footprints, sorting origins (DES footprint-sheet format)
Tile-aligned. **Ground footprint = blocked collision.** **Rear garden = blocked hedge or planting under the painted facade**, so no walkable tile hides behind a building (only a 1-tile parapet or eaves overhang remains over walkable ground, never over a road, lane or door tile). Door tile = the walkable interaction tile directly below the footprint; the tile south of it is walkable. Sorting origin = bottom-edge centre of the footprint (the Tamer is drawn behind a building when its feet y is smaller). **Visual purpose** (all decorative, class 0 except the Tamer Center): Northwest home and Southeast home = residences that make the quarters feel lived in; Market hall = the town's busy shopfront with an awning, shuttered door (no shop function); Tea kiosk and Greenhouse = small charming landmarks that break the roofline; Craft workshop = a working-trade facade east of the spine; Cafe = the social corner with terrace set dressing; Tamer Center = the service hub and the visual anchor. No decorative door invites interaction (shutters, planters, closed-door look; needs the art brief to honour this).
| ID | Name | Class | Painted (tiles / px at 64) | Ground footprint (blocked) | Rear garden (blocked) | Overhang | Door tile = interaction tile | Sorting origin (tiles / px) | Asset |
|---|---|---|---|---|---|---|---|---|---|
| B01 | Tamer Center | 3 service (DES-approved, the only one) | 6 x 6.5 / 384 x 416 | x44-47, y47-49 (4x3 = 12 blocked tiles) | x44-45, y44-46 (6 tiles) | west 2 (eaves, roof level), no east overhang above y47 (taper over the spine x47-49) | (46,50), facing south | (46, 50) = bottom edge of the footprint, centre / (2944, 3200) | E2 hero, 3 candidates + 1 corrective |
| B02 | Northwest home | 0 decorative | 5 x 5.2 / 320 x 333 | x41-45, y37-38 (5x2 = 10 blocked tiles) | x41-45, y34-36 (15 tiles) | north 0.2 (parapet over the first tile behind the rear garden); none sideways | (43,39), facing south | (43.5, 39) = bottom edge of the footprint, centre / (2784, 2496) | E2 home sheet (Option B, narrower) |
| B03 | Market hall | 0 decorative (looks like a shop; closed door, no service) | 6 x 5.5 / 384 x 352 | x51-56, y37-38 (6x2 = 12 blocked tiles) | x51-56, y34-36 (18 tiles) | north 0.5 (parapet over the first tile behind the rear garden); none sideways | (53,39), facing south | (54, 39) = bottom edge of the footprint, centre / (3456, 2496) | E2 shop sheet, awning |
| B04 | Tea kiosk | 0 decorative | 3 x 4 / 192 x 256 | x57-59, y37-38 (3x2 = 6 blocked tiles) | x57-59, y35-36 (6 tiles) | north 0 (parapet over the first tile behind the rear garden); none sideways | (58,39), facing south | (58.5, 39) = bottom edge of the footprint, centre / (3744, 2496) | E2 small-structures sheet |
| B05 | Craft workshop | 0 decorative | 6 x 5 / 384 x 320 | x51-56, y45-46 (6x2 = 12 blocked tiles) | x51-56, y43-44 (12 tiles) | north 1 (parapet over the first tile behind the rear garden); none sideways | (53,47), facing south | (54, 47) = bottom edge of the footprint, centre / (3456, 3008) | E2 shop sheet |
| B06 | Cafe | 0 decorative (terrace seating is set dressing) | 5 x 5.2 / 320 x 333 | x41-45, y58-59 (5x2 = 10 blocked tiles) | x41-45, y55-57 (15 tiles) | north 0.2 (parapet over the first tile behind the rear garden); none sideways | (43,60), facing south | (43.5, 60) = bottom edge of the footprint, centre / (2784, 3840) | E2 shop sheet + terrace furniture (E3) |
| B07 | Southeast home | 0 decorative | 5 x 5 / 320 x 320 | x52-56, y58-59 (5x2 = 10 blocked tiles) | x52-56, y55-57 (15 tiles) | north 0 (parapet over the first tile behind the rear garden); none sideways | (54,60), facing south | (54.5, 60) = bottom edge of the footprint, centre / (3488, 3840) | E2 home sheet |
| B08 | Greenhouse | 0 decorative | 3 x 4 / 192 x 256 | x57-59, y58-59 (3x2 = 6 blocked tiles) | x57-59, y56-57 (6 tiles) | north 0 (parapet over the first tile behind the rear garden); none sideways | (58,60), facing south | (58.5, 60) = bottom edge of the footprint, centre / (3744, 3840) | E2 small-structures sheet |

DES minimal row format: `v2/town_t2_footprint_rows.csv`.
**Tamer Center (fixed anchors kept):** footprint x44-47, y47-49, entrance (46,50). DES's painted size 4 x 3 tiles (256 x 192 px) cannot carry a front-facing facade at the approved door-scale rule (door about 1.1 x Tamer height = 2.1 tiles, about 35 percent of facade height, so the facade needs about 6 tiles; a 3-tile building would be almost all door). ART proposal inside the fixed footprint: a **stepped silhouette**, a tall hall block over x42-45 (4 wide, 6.5 tall, west eaves 2 tiles) and a low **porch** over x46-47 (2 x 3) that carries the door; nothing is painted over the spine x47-49 above y46 (D-DES-062 taper). Rear garden x44-45, y44-46 blocked. **ALT-TC (justified alternative, NOT applied, DES and the director decide):** footprint x40-47, y45-49 (8 x 5), door kept at (46,50), for a wider hero building; it would need the west pocket garden removed.

## 3. Per-tile walkability (envelope x40-59, y33-63; 620 tiles, 400 walkable, 220 blocked)
Machine-readable: `v2/town_t2_tiles.csv` and `v2/town_t2_mask.txt`; the same layout in the DES legend: `v2/region_ph_01_tilemap_t2_proposed.txt` (new blocked tiles written as `T`, verification only).
```
# per-tile walkability mask, envelope x40-59 (columns) y33-63 (rows), PROPOSED, ART. Legend:
#   .  walkable open ground (grass)
#   p  walkable paved (plaza, forecourt, promenade)
#   =  walkable road (DES, existing)
#   l  walkable lane (NEW secondary route, 2 wide, PROPOSED)
#   E  walkable door/interaction tile (directly in front of a door)
#   S  walkable spawn (48,51)
#   B  BLOCKED building ground footprint
#   h  BLOCKED rear garden (hedge, planting) under the painted facade
#   T  BLOCKED tree trunk (1 tile)
#   L  BLOCKED lamp (1 tile)
#   b  BLOCKED bench (2x1 tiles)
#   P  BLOCKED planter (1 tile)
#   s  BLOCKED shrub (1 tile)
#   N  BLOCKED notice board (1 tile)
#   G  BLOCKED signpost placeholder (1 tile)
#   n  BLOCKED ambient NPC placeholder (stands still, no function)
#   C  BLOCKED Tamer Center (DES)
#   #  BLOCKED cliff/wall (DES)
# x: 01234567890123456789
33 .......===..........
34 .hhhhh.===.hhhhhh...
35 .hhhhh.===.hhhhhhhhh
36 .hhhhh.===.hhhhhhhhh
37 .BBBBB.===.BBBBBBBBB
38 .BBBBB.===.BBBBBBBBB
39 pppEpn.===.pnEppppEp
40 lllllll===llllllllll
41 lllllll===llllllllll
42 .......===..........
43 ..nN.G.===.hhhhhh.s.
44 bb..hh.=.=.hhhhhh...
45 ...shh.===.BBBBBB.s.
46 ..P.hh.===.BBBBBB..=
47 ....BBBB==.ppEppp===
48 ....BBBB...pppp=====
49 ....BBBB...pGp======
50 .pLpppEppLpppp===.==
51 ==ppppppSppppp====..
52 ==ppGpppppppnp......
53 ==pppppppppppp......
54 .pLpbbppppbbpL......
55 .hhhhh......hhhhh...
56 .hhhhh......hhhhhhhh
57 .hhhhh......hhhhhhhh
58 .BBBBB......BBBBBBBB
59 .BBBBB...T..BBBBBBBB
60 pppEppppppppppEpppEp
61 pppppppbbppbbppppppp
62 ppppnpppppppppnppppp
63 ####################
```
Ground types: `.` grass, `p` paved (plaza, forecourts, promenade), `=` existing DES road, `l` new lane. Elevation: none. The DES cliff row y63 and everything outside the envelope are unchanged.

## 4. Road, plaza, landmark and environment layout
| Element | Where | Notes |
|---|---|---|
| N spine, west road, east road | DES, unchanged | 3 wide, preserved |
| Lane L1 | x40-46 and x50-59, y40-41 | NEW 2-wide secondary route, PROPOSED, DES decides |
| Plaza (paved decoration) | x41-53, y50-54 | walkable, no collision; roads and spawn unchanged |
| Door strips and forecourts | y39 (x40-45 and x51-59), x51-56 y47-49, promenade | walkable paved |
| South promenade | x40-59, y60-62 | walkable paved |
| Medallion | centre (48.5, 53.0), r 1.4 | flat inlay, no collision, E1 produced |
| Hero tree | trunk tile (49,59) | landmark, 1 blocked tile |
| Pocket garden | x40-43, y42-46 | bench, notice board, shrub, signpost |
| Ground | grass A/B blended, forest floor outside x40, paver for roads, lanes and plaza | E1 produced; decals scattered by rule outside an exclusion mask |

## 5. Ground, vegetation, prop, lighting and signage inventory (placement standard v1.1, tile snapped)
All props are tile-aligned: lamp, planter, shrub, board, signpost, tree trunk 1 tile; bench 2 x 1. Standard v1.1: `sign` may stand on paved ground (junction signs).
| Prop | Tile | Tiles blocked | Sorting origin (px) | Class | Visual size (tiles) | Purpose tag |
|---|---|---|---|---|---|---|
| lamp | (42,50) | 1 | (2720, 3259) | blocking | 1.1 x 3.0 | door_flank |
| lamp | (49,50) | 1 | (3168, 3259) | blocking | 1.1 x 3.0 | door_flank |
| planter | (42,46) | 1 | (2720, 3003) | blocking | 1.3 x 1.2 | building_front |
| lamp | (53,54) | 1 | (3424, 3515) | blocking | 1.1 x 3.0 | plaza_corner |
| lamp | (42,54) | 1 | (2720, 3515) | blocking | 1.1 x 3.0 | plaza_corner |
| bench | (44,54) | 2 | (2880, 3515) | blocking | 1.6 x 1.1 | rest |
| bench | (50,54) | 2 | (3264, 3515) | blocking | 1.6 x 1.1 | rest |
| sign | (44,52) | 1 | (2848, 3387) | interactive | 1.1 x 2.1 | west_road_mouth |
| sign | (52,49) | 1 | (3360, 3195) | interactive | 1.1 x 2.1 | east_road_mouth |
| bench | (40,44) | 2 | (2624, 2875) | blocking | 1.6 x 1.1 | pocket_garden |
| board | (43,43) | 1 | (2784, 2811) | interactive | 1.4 x 1.9 | pocket_garden_board |
| shrub | (43,45) | 1 | (2784, 2939) | blocking | 0.9 x 0.9 | pocket_garden |
| sign | (45,43) | 1 | (2912, 2811) | interactive | 1.1 x 2.1 | lane_sign |
| shrub | (58,43) | 1 | (3744, 2811) | blocking | 0.9 x 0.9 | soften |
| shrub | (58,45) | 1 | (3744, 2939) | blocking | 0.9 x 0.9 | soften |
| tree | (49,59) | 1 | (3168, 3835) | landmark | 4.6 x 4.9 | hero_tree |
| bench | (47,61) | 2 | (3072, 3963) | blocking | 1.6 x 1.1 | promenade |
| bench | (51,61) | 2 | (3328, 3963) | blocking | 1.6 x 1.1 | promenade |

**Lighting:** 4 lamps (door flanks, plaza corners) plus wall lanterns on every building (part of the building art, no footprint; lamps cannot stand beside lanes or in front of facades). **Signage:** 3 signposts (west road mouth, east road mouth, pocket garden lane) and 1 notice board; text unapproved. **Vegetation:** 1 hero tree, 3 shrubs, planter, rear-garden hedges (8 modules), E1 grass and decals. Props still use the earlier graded sprites for this proposal; the production set needs regeneration (never approved).

## 6. Ambient NPC and signpost placeholders (unapproved, no function, dialogue, schedule or interaction)
Positions are off every road centre line and outside the Scout's west-road sight corridor.
| Placeholder | Tile | Sorting origin (px) |
|---|---|---|
| ambient NPC: market keeper | (52,39) | (3360, 2560) |
| ambient NPC: cafe guest | (44,62) | (2848, 4032) |
| ambient NPC: plaza stroller | (52,52) | (3360, 3392) |
| ambient NPC: pocket garden visitor | (42,43) | (2720, 2816) |
| ambient NPC: promenade stroller | (54,62) | (3488, 4032) |
| ambient NPC: home resident | (45,39) | (2912, 2560) |
| signpost placeholder | (42,50) | (2720, 3259) |
| signpost placeholder | (52,49) | (3360, 3195) |
| signpost placeholder | (45,43) | (2912, 2811) |

## 7. Walkable areas, entrances, navigation and validation
| Route | Steps (4-directional) |
|---|---|
| spawn to Tamer Center entrance (3 today) | 3 |
| spawn to Northwest home door tile | 17 |
| spawn to Market hall door tile | 17 |
| spawn to Tea kiosk door tile | 22 |
| spawn to Craft workshop door tile | 9 |
| spawn to Cafe door tile | 14 |
| spawn to Southeast home door tile | 15 |
| spawn to Greenhouse door tile | 19 |
| spawn to Cave Gate approach (48,33) (spine; unchanged by town) | 18 |
| spawn to west road edge (40,52) | 9 |
| spawn to east road edge (59,48) | 14 |
| spawn to sign 1 (adjacent tile) | 6 |
| spawn to sign 2 (adjacent tile) | 5 |
| spawn to sign 3 (adjacent tile) | 10 |
| spawn to NPC slot "market keeper" (adjacent tile) | 15 |
| spawn to NPC slot "cafe guest" (adjacent tile) | 14 |
| spawn to NPC slot "plaza stroller" (adjacent tile) | 4 |
| spawn to NPC slot "pocket garden visitor" (adjacent tile) | 15 |
| spawn to NPC slot "promenade stroller" (adjacent tile) | 16 |
| spawn to NPC slot "home resident" (adjacent tile) | 14 |

Checks, all pass: placement rules R1-R9 (9/9); tile rules T1-T9, N3, N4, first session, navigation (13/13); every walkable envelope tile reachable from spawn with 4-directional steps; **cave road corridor y25-32 identical to the DES map (T9)**. **DES read-only verifier (`verify_layout.py`, 22 checks) on the proposed map: ALL PASS** (all five mandatory paths identical to the DES baseline: spawn to Tamer Center entrance 3 steps, to the gate approach (47,25) 27, Scout 20, bridge west end 23, bridge east end 31; envelope contains no habitat tile; forest 71.1 and river 61.8 percent unchanged; every walkable tile reachable; collision cover 130 rectangles, was 99). Two real problems were caught and fixed on the way: a forest tile at (39,38) sealed by a building at x40 (the Northwest home now starts at x41), and a door-flank lamp at (48,50) that lengthened the walk to the gate by 2 steps (moved to (49,50)). Before the final fix the verifier caught one real problem (a forest tile at (39,38) sealed by a building at x40); the Northwest home now starts at x41.

## 8. DES constraints N1-N13 and every break flagged
| # | Result |
|---|---|
| N1 4-directional 64 px tiles | follows; tile-snapped footprints |
| N2 look matches collision | by design (rear gardens under facades; every blocked tile is a building, hedge, prop or NPC); verify at the real-art stage |
| N3 reachability, spawn safe | pass |
| N4 fixed anchors | Tamer Center footprint, entrance, spawn, spine, roads, Cave Gate untouched |
| N5 roads 3 / secondary 2, no blocking prop adjacent | pass for all new blocked tiles including the new lane; the existing DES Tamer Center footprint already touches the road at (48,47) |
| N6 no opaque art over road lanes | pass (stepped taper); **proposal:** east eaves 0 above y47 instead of DES's 1 |
| N7 encounters by zone only | the envelope contains no habitat tile (verifier); no forest or river painted over town tiles |
| N8 forest 70 / river 60 percent | not applicable, T3 not used; verifier shows 71.1 / 61.8 unchanged |
| N9 Scout sight along the west road | no prop or NPC on the west road tiles; first blocked tile at x42 |
| N10 return point | entrance (46,50) clear and reachable |
| N11 browser / Redmi 14C | **does not fit the 6 MB compressed headroom without mitigation, see section 10** |
| N12 no stairs-only routes, interiors, teleports | none used |
| N13 placement standard | applied with templates and the automatic validator |
**Proposed map changes for DES to adapt (nothing changed by ART):** new Lane L1 route tiles; 8 building footprints and rear gardens as blocked rectangles; prop and NPC tiles blocked; paved decoration walkable; three signposts (OPEN-6/7 wording approval); T2 only; Tamer Center stepped silhouette (and ALT-TC for decision).

## 9. Production inventory, credits and image-generation estimate (ESTIMATES, NOT authorised)
**Zero-credit and already produced:** grass A/B, forest floor, earth path, paver, road/lane/plaza autotile (47 cases), decals, medallion (E1, 9 credits spent), plus keying, masks, shadows, atlas packing, validators, placement data, footprint sheets, the proposed DES tile map.
| Phase | Content | Jobs base | Expected (x1.3) | Contingency | Cap |
|---|---|---|---|---|---|
| E2a Tamer Center hero | Tamer Center stepped hero facade 3 candidates + 1 corrective | 4 | 6 | 2 | 8 |
| E2b Homes | home sheets (2 designs x colour variants) | 2 | 3 | 1 | 4 |
| E2c Shops | market hall, workshop, cafe (2 sheets, awnings, shutters) | 2 | 3 | 1 | 4 |
| E2d Small structures | tea kiosk, greenhouse (1 sheet) | 1 | 2 | 1 | 3 |
| E3a Trees | hero tree + tree sheet incl. blossom variant | 2 | 3 | 1 | 4 |
| E3b Shrubs and flowers | shrubs, flower planters, hedge | 1 | 2 | 1 | 3 |
| E3c Street furniture | lamp, bench, planter, notice board, signpost, wall lanterns (2 sheets, Beast-matched redo of the unapproved P1 sprites) | 2 | 3 | 1 | 4 |
| E3d Set dressing | cafe tables/umbrellas, crates, barrels, bike rack, stall goods (1 sheet) | 1 | 2 | 1 | 3 |
| E3e Garden walls and hedges | rear-garden modules and fence pieces (1 sheet) | 1 | 2 | 1 | 3 |
| **Total** | | **16** | **26** | | **36** |

Credits assume 1 per job (30 of 30 jobs so far) and 1.3 retries on Beast-referenced jobs; contingency about 20 percent, minimum 1 per phase. Each phase needs your separate authorisation and ends with stop and report. At the documented $0.08 per credit: expected about $2.08, cap about $2.88. Credits remaining before any of this: about 116; after the full cap about 80. **Not included (separate scope and estimates):** painted Tamer and ambient NPC characters, animations, water and bridge art (outside the envelope), stairs, waterfall, crystal-type monument.
**Building style risk:** every generated asset so far (E1) was ground; the Beast-referenced front-facing building result is untested (the earlier building tests were rejected). Recommended gate: authorise **E2a (Tamer Center hero) alone**, review at gameplay scale, then decide the rest.

## 10. File sizes and technical implications (ESTIMATES; ENG measures)
| Asset | Pixels at 128 px/tile (authored) | Pixels at 64 px/tile | Raw RGBA MB (128 / 64) | PNG MB est. at 128 (range) | Load |
|---|---|---|---|---|---|
| B01 Tamer Center | 768 x 832 | 384 x 416 | 2.44 / 0.61 | 0.85 (0.61-1.1) | first load (hub) |
| B02 Northwest home | 640 x 666 | 320 x 333 | 1.63 / 0.41 | 0.57 (0.41-0.73) | stream after the world appears |
| B03 Market hall | 768 x 704 | 384 x 352 | 2.06 / 0.52 | 0.72 (0.52-0.93) | stream after the world appears |
| B04 Tea kiosk | 384 x 512 | 192 x 256 | 0.75 / 0.19 | 0.26 (0.19-0.34) | stream after the world appears |
| B05 Craft workshop | 768 x 640 | 384 x 320 | 1.88 / 0.47 | 0.66 (0.47-0.84) | first load (hub) |
| B06 Cafe | 640 x 666 | 320 x 333 | 1.63 / 0.41 | 0.57 (0.41-0.73) | first load (hub) |
| B07 Southeast home | 640 x 640 | 320 x 320 | 1.56 / 0.39 | 0.55 (0.39-0.7) | first load (hub) |
| B08 Greenhouse | 384 x 512 | 192 x 256 | 0.75 / 0.19 | 0.26 (0.19-0.34) | stream after the world appears |

Assumption: PNG size = raw RGBA x 0.35 (measured 0.24-0.45 on the 7 existing graded sprites; no building art exists yet). Existing E1 ground on disk: tiles 4.6 MB, decals 3.59 MB, road atlases 0.09 MB, medallion 1.79 MB (raw sheet). Current prop sprites 1.53 MB.
- **Town total (buildings + ground + props), PNG on disk:** about 12.4 MB for the first-load set at 128 px per tile (buildings 2.63 + ground 8.28 + props 1.53), about 10.5 MB if the buildings were 64 px per tile; streamed later: buildings about 1.81 MB. **DES says the browser first-load headroom is only about 6 MB compressed (24 of 30 MB used).** So the first-load town does **not** fit as is. Mitigations ART can deliver at zero credit: ground tiles and decals re-packed into trimmed atlases, lossy WebP for ground (large savings, ENG to confirm quality), fewer decal variants at first load, buildings streamed after the world appears, a 96 px per tile runtime variant. The 128 px per tile authoring keeps 1920-wide quality (112.9 px per tile on screen); 64 px per tile would upscale 1.8x and soften.
- **Memory on the phone:** RGBA buildings 12.7 MB at 128 px per tile (3.2 MB at 64) plus ground textures; ENG to measure on the Redmi 14C (BQ-3).
- **Sorting and draw:** 8 buildings + 18 props + 6 NPC placeholders = 32 y-sorted objects; 620 envelope tiles in the mask; no animation.
- **ENG:** per-tile mask and rear-garden blocked tiles, placement-data layer, y-sort by sorting origin, stepped Tamer Center silhouette occlusion.

## 11. DES intake checklist (town_adaptation_review_protocol.md section 1) crosswalk
| # | DES item | Where |
|--:|---|---|
| 1 | masterplan image or ASCII on the 64 px grid | `t2_whole_town_composite_64px.png`, top-down plan, `v2/town_t2_mask.txt`, `v2/region_ph_01_tilemap_t2_proposed.txt`; hub rectangle included (x40-55, y46-58 lies inside the mask) |
| 2 | footprint sheet per building | section 2, `v2/town_t2_footprint_sheet.json`, `v2/town_t2_footprint_rows.csv` |
| 3 | walkable mask per tile, elevation | section 3, `v2/town_t2_tiles.csv`; no elevation |
| 4 | props with class, footprint, anchor | section 5 |
| 5 | NPC and signpost placeholders | section 6 |
| 6 | asset counts, cost, credits, file sizes, textures, load group, atlas plan | sections 9 and 10 (atlas plan: one building atlas per phase, one ground atlas, one props atlas; ENG to confirm) |
| 7 | rules broken and the Tamer Center alternative | section 8 and section 2 |

## 12. Not done / open
1. DES adaptation (R-ART-058) and director approval. 2. No Godot scene, collision, sorting, occlusion or camera test (ENG, R-ART-059). 3. No building art exists; the Beast-matched building style is unproven. 4. Props are not approved art. 5. ALT-TC and the camera/density question are director decisions. 6. First-load size does not fit the browser headroom without the listed mitigations. 7. Rear-garden hedges, wall lanterns and the stepped Tamer Center add art scope. 8. E2/E3 not started, no credits spent.
