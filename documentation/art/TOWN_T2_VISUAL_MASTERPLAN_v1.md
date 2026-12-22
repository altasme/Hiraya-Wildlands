# HIRAYA town T2 visual masterplan v1 and footprint sheets (ART, 2026-12-22, H-ART-0161, D-ART-094)

**Status: PROPOSAL for DES adaptation review and director approval. 0 credits spent, nothing generated.** Visual masterplan only, not production art, not imported, not integrated, not run in Godot. Envelope: D-DES-072 (T2, x40-59, y33-63; fixed anchors frozen; decorative buildings uncapped but costed; NPC and signpost placeholders allowed; no new services). Built on the **real DES tile map** (read only: `design/world/tilemap/region_ph_01_tilemap_v1.txt`); no DES, data, ENG or GDD file was changed. This replaces the abstract 60 x 32 plan I drafted earlier in this session (deleted, never committed).
Files: `documentation/art/masterplan/` (`town_t2.py` layout + validators, `town_t2_export.py`, `v2/` outputs: `town_t2_masterplan.json`, `town_t2_footprint_sheet.json`, `town_t2_tiles.csv`, `town_t2_mask.txt`), images in `documentation/art/overworld/masterplan_v2/`, view script `source/e1_ground_road/town_t2_windows.py`.

## 1. Composition (reference used for arrangement only)
- **One axis, one focal point.** The Tamer Center (fixed, north of the spawn) and the N spine (x47-49) are the town's axis; the paved plaza with the **medallion** (48.5, 53.0) is the focal space directly south of the spawn; the **hero tree** closes the south axis.
- **Connected paths.** The three DES roads are untouched (N spine, west road, east road to the bridge). ART adds one cross street, **Lane L1** (y40-41, 2 wide, crossing the spine), and a **south promenade** (y60-62, 3 wide, paved, not a road).
- **Ring of front-facing buildings.** North quarter: Northwest home, Market hall, Tea kiosk (doors on a paved strip onto Lane L1). Centre: Craft workshop east of the spine, forecourt to the plaza. South: Cafe, Southeast home, Greenhouse (doors onto the promenade). All face south (camera), no mirroring.
- **Smaller richness:** pocket garden west of the spine (bench, notice board, shrub, signpost), rest benches on the plaza and promenade, lamps at door flanks and plaza corners, planter and shrubs, ambient NPC slots, three signposts.
- **Reference elements NOT in the envelope (future ideas, not added):** river, waterfalls, bridge and pier (the river is outside, x60+, DES zone and bridge unchanged), cave entrance (the DES Cave Gate at y24), cliffs and stairs (N12 forbids stairs-only routes; none used), fenced terraces, large market stalls. **Honest comparison:** the reference shows roughly 12 buildings per screen. At the locked camera (17 x 9 tiles, Tamer 1.9 tiles tall) the same buildings at approved door scale (home 6 x 5.5) fit 2 to 3 per screen; the whole envelope is about 1.2 screens wide and 3.4 screens tall. The reference's density is reached by walking the town, not by one screen. A denser look would need a different camera or smaller buildings (a director decision, not assumed).

## 2. Building inventory, footprints, sorting origins (footprint sheet, DES format)
All tile-aligned. **Ground footprint = blocked collision.** **Rear garden = blocked hedge or planting under the painted facade**, so no walkable tile is hidden behind a building (only a 1-tile parapet or eaves overhang remains over walkable ground, never over a road or lane). Door tile = walkable interaction tile directly below the footprint; the tile in front is also walkable. Sorting origin = bottom-edge centre of the footprint (the Tamer is drawn behind the building when its feet y is smaller). Decorative buildings have no function: no door texture is an invitation (closed shuttered doors, planters, no enterable look; DES rule "no false affordance" needs the art brief to honour this).
| ID | Name | Class | Painted (tiles / px at 64) | Ground footprint (blocked) | Rear garden (blocked) | Overhang | Door tile / interaction | Sorting origin (tiles / px) | Asset |
|---|---|---|---|---|---|---|---|---|---|
| B01 | Tamer Center | 3 service (DES-approved, the only one) | 6 x 6.5 / 384 x 416 | x44-47, y47-49 (4x3 = 12 blocked tiles) | x44-45, y44-46 (6 tiles) | west 2 (eaves, roof level), no east overhang above y47 (taper over the spine x47-49) | (46,50), facing south | (46, 50) = bottom edge of the footprint, centre / (2944, 3200) | E2 hero, 3 candidates + 1 corrective |
| B02 | Northwest home | 0 decorative | 6 x 5.5 / 384 x 352 | x40-45, y37-38 (6x2 = 12 blocked tiles) | x40-45, y34-36 (18 tiles) | north 0.5 (parapet over the first tile behind the rear garden); none sideways | (42,39), facing south | (43, 39) = bottom edge of the footprint, centre / (2752, 2496) | E2 home sheet (Option B) |
| B03 | Market hall | 0 decorative (looks like a shop; closed door, no service) | 6 x 5.5 / 384 x 352 | x51-56, y37-38 (6x2 = 12 blocked tiles) | x51-56, y34-36 (18 tiles) | north 0.5 (parapet over the first tile behind the rear garden); none sideways | (53,39), facing south | (54, 39) = bottom edge of the footprint, centre / (3456, 2496) | E2 shop sheet, awning |
| B04 | Tea kiosk | 0 decorative | 3 x 4 / 192 x 256 | x57-59, y37-38 (3x2 = 6 blocked tiles) | x57-59, y35-36 (6 tiles) | north 0 (parapet over the first tile behind the rear garden); none sideways | (58,39), facing south | (58.5, 39) = bottom edge of the footprint, centre / (3744, 2496) | E2 small-structures sheet |
| B05 | Craft workshop | 0 decorative | 6 x 5 / 384 x 320 | x51-56, y45-46 (6x2 = 12 blocked tiles) | x51-56, y43-44 (12 tiles) | north 1 (parapet over the first tile behind the rear garden); none sideways | (53,47), facing south | (54, 47) = bottom edge of the footprint, centre / (3456, 3008) | E2 shop sheet |
| B06 | Cafe | 0 decorative (terrace seating is set dressing) | 5 x 5.2 / 320 x 333 | x41-45, y58-59 (5x2 = 10 blocked tiles) | x41-45, y55-57 (15 tiles) | north 0.2 (parapet over the first tile behind the rear garden); none sideways | (43,60), facing south | (43.5, 60) = bottom edge of the footprint, centre / (2784, 3840) | E2 shop sheet + terrace furniture (E3) |
| B07 | Southeast home | 0 decorative | 5 x 5 / 320 x 320 | x52-56, y58-59 (5x2 = 10 blocked tiles) | x52-56, y55-57 (15 tiles) | north 0 (parapet over the first tile behind the rear garden); none sideways | (54,60), facing south | (54.5, 60) = bottom edge of the footprint, centre / (3488, 3840) | E2 home sheet |
| B08 | Greenhouse | 0 decorative | 3 x 4 / 192 x 256 | x57-59, y58-59 (3x2 = 6 blocked tiles) | x57-59, y56-57 (6 tiles) | north 0 (parapet over the first tile behind the rear garden); none sideways | (58,60), facing south | (58.5, 60) = bottom edge of the footprint, centre / (3744, 3840) | E2 small-structures sheet |

**Tamer Center (fixed anchors kept):** footprint x44-47, y47-49, entrance (46,50). DES's painted size 4 x 3 tiles (256 x 192 px) cannot carry a front-facing facade at the approved door-scale rule (door about 1.1 x Tamer height = 2.1 tiles, about 35 percent of facade height, so the facade needs about 6 tiles); a 3-tile-tall building would be almost all door. ART proposal inside the fixed footprint: a **stepped silhouette**, a tall hall block over x42-45 (4 wide, 6.5 tall, west eaves 2 tiles) and a low **porch** over x46-47 (2 x 3) that carries the door; nothing is painted over the spine x47-49 above y46, matching the D-DES-062 taper. Rear garden x44-45, y44-46 blocked. **ALT-TC (justified alternative, NOT applied, DES/director decide):** footprint x40-47, y45-49 (8 x 5) keeping the door at (46,50), for a wider hero building; it would need the west pocket garden removed.

## 3. Per-tile walkability (envelope x40-59, y33-63; 620 tiles, 395 walkable, 225 blocked)
Machine-readable: `v2/town_t2_tiles.csv` (x, y, code, walkable, meaning, sort row) and `v2/town_t2_mask.txt`.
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
34 hhhhhh.===.hhhhhh...
35 hhhhhh.===.hhhhhhhhh
36 hhhhhh.===.hhhhhhhhh
37 BBBBBB.===.BBBBBBBBB
38 BBBBBB.===.BBBBBBBBB
39 ppEpnp.===.pnEppppEp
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
50 .pLpppEpLppppp===.==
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
Ground types: `.` grass, `p` paved (plaza, forecourts, promenade), `=` existing DES road, `l` new lane. Elevation: none. Edges: DES cliff row y63; DES wall and tree tiles outside the envelope unchanged.

## 4. Props, lighting, street furniture (placement standard v1, tile snapped)
All props are tile-aligned: lamp, planter, shrub, board, signpost, tree trunk 1 tile; bench 2 x 1. Standard v1.1 amendment: `sign` may stand on paved ground (junction signs).
| Prop | Tile | Tiles blocked | Anchor / sorting origin (px) | Class | Visual size (tiles) | Purpose tag |
|---|---|---|---|---|---|---|
| lamp | (42,50) | 1 | (2720, 3259) | blocking | 1.1 x 3.0 | door_flank |
| lamp | (48,50) | 1 | (3104, 3259) | blocking | 1.1 x 3.0 | door_flank |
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

Lighting also uses **building wall lanterns** (part of the building art, no footprint), since lamps cannot stand beside lanes (N5) or in front of facades (R3). Planters and benches use the earlier graded sprites only for this proposal; the real set needs regeneration (they were never approved).

## 5. NPC and signpost placeholders (unapproved, no function, dialogue, schedule or interaction)
| Placeholder | Tile | Sorting origin (px) |
|---|---|---|
| ambient NPC: market keeper | (52,39) | (3360, 2560) |
| ambient NPC: cafe guest | (44,62) | (2848, 4032) |
| ambient NPC: plaza stroller | (52,52) | (3360, 3392) |
| ambient NPC: pocket garden visitor | (42,43) | (2720, 2816) |
| ambient NPC: promenade stroller | (54,62) | (3488, 4032) |
| ambient NPC: home resident | (44,39) | (2848, 2560) |
| signpost placeholder | (42,50) | (2720, 3259) |
| signpost placeholder | (52,49) | (3360, 3195) |
| signpost placeholder | (45,43) | (2912, 2811) |

## 6. Walkable areas, entrances and navigation (4-directional steps on the tile grid)
| Route | Steps (4-directional) |
|---|---|
| spawn to Tamer Center entrance (3 today) | 3 |
| spawn to Northwest home door tile | 20 |
| spawn to Market hall door tile | 17 |
| spawn to Tea kiosk door tile | 22 |
| spawn to Craft workshop door tile | 9 |
| spawn to Cafe door tile | 14 |
| spawn to Southeast home door tile | 15 |
| spawn to Greenhouse door tile | 19 |
| spawn to Cave Gate approach (48,33) (spine; unchanged by town) | 20 |
| spawn to west road edge (40,52) | 9 |
| spawn to east road edge (59,48) | 14 |
| spawn to sign 1 (adjacent tile) | 6 |
| spawn to sign 2 (adjacent tile) | 5 |
| spawn to sign 3 (adjacent tile) | 12 |
| spawn to NPC slot "market keeper" (adjacent tile) | 15 |
| spawn to NPC slot "cafe guest" (adjacent tile) | 14 |
| spawn to NPC slot "plaza stroller" (adjacent tile) | 4 |
| spawn to NPC slot "pocket garden visitor" (adjacent tile) | 15 |
| spawn to NPC slot "promenade stroller" (adjacent tile) | 16 |
| spawn to NPC slot "home resident" (adjacent tile) | 17 |

Checks run (all pass): placement rules R1-R9 (9/9); tile rules T1-T8, N3, N4, first-session, navigation (12/12); every walkable envelope tile reachable from spawn; spawn to Tamer Center entrance stays 3 steps; spawn to the gate approach and the bridge are unchanged (the spine and east road are not edited).

## 7. DES constraints N1-N13: compliance and every break flagged
| # | Result |
|---|---|
| N1 4-directional 64 px tiles | follows; tile-snapped footprints |
| N2 look matches collision | follows by design (rear gardens under facades; every blocked tile is a building, hedge, prop or NPC); verify at real art stage |
| N3 reachability, spawn safe | pass (all 395 walkable tiles reachable; spawn walkable) |
| N4 fixed anchors | Tamer Center footprint, entrance, spawn, spine, west road, east road, Cave Gate untouched |
| N5 roads 3 / secondary 2, nothing blocking adjacent | pass for all new blocked tiles (checked against roads and the new lane); **break-flag:** the existing DES Tamer Center footprint already touches the road (48,47) |
| N6 no opaque art over road lanes | pass (stepped Tamer Center taper; no painted area over a road, lane or other door tile); **proposal:** east eaves 0 above y47 instead of DES's 1 |
| N7 encounters by zone only | the whole envelope is outside every zone: no encounters; no forest or river painted over town tiles |
| N8 70 / 60 percent | not applicable, T3 not used |
| N9 Scout sight along the west road | no prop or NPC on the west road tiles; first blocked tile is x42 |
| N10 return point | entrance (46,50) clear and reachable |
| N11 browser / Redmi 14C budget | texture estimate below; ENG must verify |
| N12 no stairs-only routes, interiors, teleports | none used |
| N13 placement standard | applied with templates and the automatic validator |
**Proposed map changes for DES to adapt (nothing changed by ART):** new Lane L1 route tiles (2 x 20 minus the spine); paved decoration (plaza, forecourts, promenade; walkable, no collision); building footprints and rear gardens as new blocked rectangles (225 blocked tiles including the existing Tamer Center); prop and NPC tiles as blocked; three signposts (needs OPEN-6/7 wording approval); option T2 only.

## 8. Asset inventory, credits, technical cost (ESTIMATES, unverified, NOT authorised)
**Zero-credit and already produced:** grass A/B, forest floor, earth path, paver, road/lane/plaza autotile (47 cases), decals, medallion (E1, 9 credits spent), plus all keying, masks, shadows, atlas packing, validators, placement data, footprint sheets.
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

Credits assume 1 per job (21/21 and 9/9 measured so far) and 1.3 retries on Beast-referenced jobs; contingency about 20 percent with a minimum of 1 per phase. Each phase would need your separate authorisation and ends with stop and report. At the documented $0.08 per credit: expected about $2.08, cap about $2.88. Credits remaining before any of this: about 116 (E1 cap has 6 unspent, not counted); after the full cap about 80 would remain. **Not included (separate scope and estimates):** the painted Tamer and ambient NPC characters, animations, water and bridge art (outside the envelope), stairs, waterfall, crystal-type monument.
**Building style risk:** every generated asset so far (E1) was ground. The Beast-referenced front-facing building result is untested (the earlier building tests were rejected). Recommended gate: authorise **E2a (Tamer Center hero) alone**, review at gameplay scale, then decide the rest.
**Technical (estimates):** building art at the authored 128 px per tile, RGBA in memory:
| Building | Texture RGBA MB at 128 px/tile (authored) |
|---|---|
| B01 Tamer Center | 2.44 |
| B02 Northwest home | 2.06 |
| B03 Market hall | 2.06 |
| B04 Tea kiosk | 0.75 |
| B05 Craft workshop | 1.88 |
| B06 Cafe | 1.63 |
| B07 Southeast home | 1.56 |
| B08 Greenhouse | 0.75 |
| **Total** | **13.1** |

Props and ground add a few MB (E1 sources are 21 MB on disk including review images; runtime tiles are much smaller). 8 buildings + 18 props + 6 NPC slots = 32 y-sorted objects in the town. Browser and Redmi 14C budgets (BR-31, BQ-3) are ENG's to confirm; ART can deliver 64 px per tile runtime variants (a quarter of the memory).

## 9. Evidence
`overworld/masterplan_v2/town_t2_masterplan_topdown.png` (plan with footprints, sorting origins, doors, routes, legend), three gameplay-scale massing views (17 x 9, 1920 x 1080) with greyscale versions: `t2_view_A_tamer_center_spawn_plaza`, `t2_view_B_north_quarter`, `t2_view_C_south_promenade`. They use E1 ground and road art, earlier unapproved prop sprites and **flat placeholder boxes for buildings**: they show scale, density and spacing, not the final look. Offline PNG, not Godot.

## 10. Not done / open
1. DES adaptation review (R-ART-058) and director approval. 2. No Godot scene, collision, sorting, occlusion or camera test (ENG, R-ART-059). 3. No building art exists; the Beast-matched building style is unproven. 4. Props are not approved art. 5. ALT-TC and the camera/density question are director decisions. 6. Rear-garden hedges, wall lanterns and the stepped Tamer Center add art scope. 7. N11 budgets unverified. 8. E2/E3 not started, no credits spent.
