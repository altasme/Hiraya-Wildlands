# HIRAYA town: translation of the director's reference blueprint onto the real DES map (ART, 2026-12-22, H-ART-0163, D-ART-096)

> **Update H-ART-0164:** the director ruled the left cluster and all major features must be kept and that the world may adapt. Options C1-C10 below are resolved by `TOWN_T3_BLUEPRINT_PROPOSAL_v1.md` (one complete proposal) and `TOWN_T3_PRODUCTION_PLAN_v1.md`. This file remains the method and the conflict evidence.

**STATUS: for the director's review only. NOT sent to DES. Zero credits, no image generation.** This **supersedes** `TOWN_T2_VISUAL_MASTERPLAN_v1.md` rev 2 (H-ART-0161/0162), which is **on hold and must not be submitted** (R-ART-058 withdrawn). Rev 2 treated the reference as a density hint and invented its own building grid; that was wrong. Per the director's correction the reference is the **actual town blueprint**: its spatial arrangement, relative placement, density, landmarks and circulation control; HIRAYA's Beast-matched painted direction controls the rendering (the reference's pixel style is not used). DES constraints stay binding. **Nothing below was moved to make it fit.**
Files: `masterplan/ref_translation.py` (data, method), `ref_translation_render.py`, `ref_translation_doc.py`, `source/e1_ground_road/ref_translation_views.py`; outputs `masterplan/v3/ref_translation_objects.csv|json`, images in `overworld/masterplan_v3/` (new-system task, several new files).

## 1. Method (reproducible; every number comes from `ref_translation.py`)
- **Scale from the approved Tamer.** Tamer visible height H = 1.9 tiles (D-ART approved). Characters in the reference measure about 56 px, so **30 px = 1 tile** (my reading of the grid, plus or minus 5 px, i.e. 27 to 33 px per tile). Doors measure about 1.1 H, which agrees with the approved door-scale rule, so the buildings are at approved building scale at this value.
- **Consequence: the reference is not one gameplay screen.** One screen is 17 x 9 tiles; the reference frame is **56 x 31 tiles** (about 3.3 screens wide, 3.5 tall). It is a town overview. At approved scale the Tamer Center alone fills a screen's height (9.2 tiles).
- **Anchor.** The reference Tamer Center door base is pinned to the DES entrance: door tile (46,50), x centre 46.5, ground row y50.0. Fixed anchors never move. X = 46.5 + (px-895)/30, Y = 50.0 + (py-395)/30.
- **Classification** of each object's estimated ground footprint (lower 2 rows for buildings, 1 row for props) against the DES tile map: FITS (inside T2, free no-encounter ground), HABITAT (forest or river encounter zone: D-DES-072 keeps habitats unchanged), HARD (overlaps an existing road or fixed anchor), OUTSIDE (beyond the region edge or on cliff), ANCHOR (conflicts with the fixed Tamer Center), ZONE (terrain, water or path compared with DES features).
- Footprints are ART estimates (DES owns footprints). Painted size is read from the reference.

## 2. The central composition lines up (evidence)
`overworld/masterplan_v3/ref_on_des_overlay.png` lays the real DES map (T2 white, hub yellow) over the reference. With the door anchored, **the reference plaza, medallion, six lamps, kiosk, bench island and the two right houses fall inside the DES hub and T2 almost exactly**. So the heart of the blueprint is feasible. The conflicts are at the edges and in the left half, below.

## 3. Where the major landmarks land on DES coordinates
| Reference landmark | Translated tile coordinates | DES reality there | Verdict |
|---|---|---|---|
| Tamer Center, dominant upper-centre | painted x38.7-52.3, y41.2-50.3 (13.7 x 9.2); door (46.5, 50) | fixed footprint x44-47, y47-49 (4 x 3), N spine road x47-49 under the tower | **Conflict C1** |
| Central plaza and circular medallion in front | medallion centre **(45.6, 53.2)**, on the door axis; plaza about x38-56, y51-64 | spawn (48,51), hub x40-55, y46-58, free ground | **Fits** (south part beyond y62: C4) |
| Building and shop cluster on the left | x19-40, y44-62 (R11-R16, terraces R29-30) | forest habitat x10-39, the west road (x20-41, y45-53), Scout (28,51) | **Conflict C2** |
| Smaller market and amenity structures around the plaza | stall R16 x36-40, kiosk R17 (41.3-44.3, 57.2-60), bench island R27 | stall in forest habitat; kiosk, bench fit | **Fits except the stall** |
| Right-side houses | R18 x55-60.5, y43-48.5; R19 x54.7-59.3, y49.5-54; R20 x53.3-59.3, y55.5-61 | R19 and R20 free; R18 sits on the DES east road band | **R19, R20 fit; R18 conflict C6** |
| Prominent southern entrance and promenade | arch x42.5-49.7, y61.5-65.8; south lamps y59.7-64 | region ends: row y63 is cliff wall | **Conflict C4** |
| River along the right with waterfalls, bridge, huts, dock | bridge centre (64.7, 55.1); waterfalls x63-70, y43-52; huts and dock x63-71, y49-64 | DES water x67-73; DES bridge x66-72, y44-46 (centre (69.5, 45.5)); river habitat x60-87 | **Conflict C5** (bridge offset +4.8 east, -9.6 north) |
| Crystal shrine, upper left | x19.7-28.3, y37.2-43.2 | forest habitat | **Conflict C3** |
| Cave entrance, upper right | x65.5-68.8, y37.5-40.8 | river bank and water; the real Cave Gate is (45-50, 24), 24.5 tiles away | **Conflict C7** |
| Dense greenery, fences, flower beds, benches, lamps | whole frame | forest habitat west, trees on the river side; T2 itself is free ground | partly ART scope inside T2 |

## 4. Conflicts, exact evidence, and options for your decision
ART does not choose among these. Each option is a real alternative; "faithful subset" means place only what fits, nothing re-sited.
**C1 Tamer Center size and the N spine.** Reference TC painted 13.7 x 9.2 tiles (19 DES spine road tiles lie under its painted area, y41-46 x47-49); DES fixed footprint 4 x 3, painted size 4 x 3 in DES notes. Options: **(a)** keep the fixed footprint with the stepped silhouette (painted about 6 x 6.5, 44 percent of the reference width, nothing over the spine); **(b)** ALT-TC footprint x40-47, y45-49 (8 x 5), painted about 8 x 6.5, door kept at (46,50), needs your approval; **(c)** reference size, which needs the fixed N spine cut or bent around the building (changes a fixed road, not offered unless you authorise it).
**C2 Left cluster (6 buildings, terraces, stairs).** Needs x19-40; T2 starts at x40. It also overlaps the west road and Scout. **No uniform scale can fix it** because the cluster is 815 px west of the door and T2 has only 6.5 tiles west of the door (it would need 125 px per tile, Tamer 0.45 tiles tall). Options: **(a)** faithful subset: omit the cluster; **(b)** T3-west: authorise a town zone about x20-39, y42-62 (needs the forest habitat boundary changed and the west road and Scout (fixed anchors) re-routed; the forest walkable share falls from 71.1 percent to **65.3 percent** (rule 70), or to 68.9 percent if only x27-39 is taken, 70.0 percent for x30-39, y44-62); **(c)** re-site the cluster into the T2 free ground (a redesign, only if you ask for it).
**C3 Crystal monument.** x19.7-28.3, y37.2-43.2 is forest habitat. Options: omit; move into T2 north (a re-siting); include in a T3-west zone. Needs a PH_ name and no function.
**C4 South entrance arch and lower plaza.** The reference needs rows down to y65.8; the region's last walkable row is y62. Options: **(a)** keep the arch at its reference x but as a closed decorative gateway at the region edge (3 tiles north of its reference y), with the cliff beyond; **(b)** omit the arch, keep the promenade; **(c)** extend the region south (the region size 96 x 64 is fixed, not offered).
**C5 River, bridge, waterfalls, huts and dock.** DES water is x67-73 and the DES bridge is 4.8 east and 9.6 north of the reference bridge; the waterside huts and dock lie in the river encounter zone. We do not move the river. Options: **(a)** keep DES features where they are, and show the river only as the view beyond the T2 east edge (nothing waterside inside T2); **(b)** you authorise decorative waterside structures on the river bank x60-66 (an encounter zone: DES decision); **(c)** nothing else (river moves are forbidden).
**C6 East road band.** R18 stands on 12 tiles of the DES east road (x54-64, y44-51). Options: omit R18; or shift it north about 5 tiles to base y43.5 (x55-60, free), a departure from its reference position.
**C7 Cave entrance.** The reference cave is a decorative arch 24.5 tiles from the real Cave Gate. A second cave next to the town would mislead. Options: show only the real Cave Gate at its true position (visible from the spine); or a clearly decorative rock feature without a tunnel.
**C8 Lamps and stall.** Lamp R21 stands on a west-road tile (x38-39): omit or nudge 1.5 tiles east; lamps R25 and R26 stand on the cliff row (y63): omit or nudge north 2 tiles; stall R16 is in the forest habitat: omit or move 4 tiles east.
**C9 Terraces and stairs.** The reference uses seven stair flights and terrace walls on the left. DES has no elevation and N12 forbids stairs-only routes. They belong to C2; elsewhere decorative low walls without elevation.
**C10 Medallion scale.** The reference draws a tilted ellipse 5.3 tiles wide (2.5 tall). In top-down gameplay perspective ART would use a circle; the E1 medallion is round, scalable at zero credits. Proposed diameter 4.0 (reference width 5.3). Your call.

## 5. What fits today at its reference position (faithful subset, the revised T2 content)
9 objects fit: R02, R17, R19, R20, R22, R23, R24, R27, R28 (medallion, kiosk, middle and lower right houses, lamps NE / W / E of the medallion, the bench island, the north bench). With the Tamer Center under C1 this is the part of the blueprint that exists inside T2 with no decision needed. Everything else in the table is a conflict to decide. Rev 2's north homes, market hall, tea kiosk, craft workshop, cafe, southeast home, greenhouse, lane L1 and promenade were my own invention and are **removed from the plan** (not in the reference).
Ambient characters in the reference translated (placeholders, unapproved, no function):
| Placeholder | Tile | |
|---|---|---|
| greeter at TC door | (43.7, 51.0) | inside T2 |
| plaza walker | (50.3, 54.2) | inside T2 |
| hero (player-like) at plaza centre | (45.7, 57.2) | inside T2 |
| north path walker | (55.6, 41.3) | inside T2 |
| bridge walker | (64.2, 54.3) | outside T2 |
| cafe guest | (32.0, 60.8) | outside T2 |
| stall keeper | (38.0, 59.1) | outside T2 |
| fisher on dock | (64.7, 63.2) | outside T2 |

## 6. Full coordinate table (all 32 objects; csv and json in `masterplan/v3/`)
| ID | Reference object | Painted size (tiles) | Translated coordinates | Class (PROPOSED) | Result | What the footprint lands on |
|---|---|---|---|---|---|---|
| R01 | Tamer Center (main block and wings) | 13.7 x 9.2 | x38.7-52.3, y41.2-50.3 | 3 service (DES fixed) | **ANCHOR** | free no-encounter ground 9; Tamer Center footprint 4; forest habitat 2 |
| R02 | Plaza medallion | 5.3 x 2.5 | x42.9-48.3, y52.0-54.5 | 0 decorative inlay | **FITS** | free no-encounter ground 14 |
| R03 | South entrance arch with banners | 7.2 x 4.3 | x42.5-49.7, y61.5-65.8 | 0 decorative landmark | **OUTSIDE** |   16 |
| R04 | Crystal monument in fenced circle | 8.7 x 6.0 | x19.7-28.3, y37.2-43.2 | 0 decorative landmark | **HABITAT** | forest habitat (tree block) 16; forest habitat 4 |
| R05 | Cave entrance | 3.3 x 3.3 | x65.5-68.8, y37.5-40.8 | 0 decorative (DES has the real Cave Gate elsewhere) | **HABITAT** | river habitat (bank) 4; river water 4 |
| R06 | Waterfall upper | 3.3 x 3.7 | x66.7-70.0, y43.2-46.8 | river art | **ZONE** | DES bridge 8 |
| R07 | Waterfall lower | 3.5 x 3.3 | x63.2-66.7, y48.3-51.7 | river art | **ZONE** | river habitat (bank) 2; river water 6 |
| R08 | Footbridge | 6.7 x 3.3 | x61.3-68.0, y53.5-56.8 | DES bridge (B) | **ZONE** | river habitat (bank) 4; river water 10 |
| R09 | Waterside hut upper (blue roof) | 3.3 x 3.5 | x68.2-71.5, y49.0-52.5 | 0 decorative | **HABITAT** | river habitat (bank) 3; river water 9 |
| R10 | Waterside hut lower (blue roof) and dock | 8.0 x 4.8 | x63.3-71.3, y59.7-64.5 | 0 decorative | **HABITAT** | free no-encounter ground 8; river water 19 |
| R11 | Upper-left house A (balcony) | 4.8 x 5.2 | x27.7-32.5, y44.3-49.5 | 0 decorative | **HARD** | DES road 2; forest habitat 16 |
| R12 | Left house B (tall narrow) | 3.8 x 5.0 | x20.7-24.5, y46.8-51.8 | 0 decorative | **HARD** | DES road 8; forest habitat 7 |
| R13 | Left house C (flat roof, door right) | 5.0 x 4.5 | x31.5-36.5, y49.5-54.0 | 0 decorative | **HARD** | DES road 10; forest habitat 2 |
| R14 | Left market with awning and produce | 8.5 x 5.8 | x19.3-27.8, y52.0-57.8 | 0 decorative (looks like a shop, no service) | **HABITAT** | forest habitat (tree block) 6; forest habitat 21 |
| R15 | Cafe with terrace and tables | 8.2 x 6.7 | x25.7-33.8, y54.7-61.3 | 0 decorative (set dressing) | **HABITAT** | forest habitat (tree block) 4; forest habitat 23 |
| R16 | Blue-awning market stall | 4.2 x 3.5 | x35.9-40.2, y56.8-60.3 | 0 decorative | **HABITAT** | free no-encounter ground 3; forest habitat (tree block) 8; forest habitat 7 |
| R17 | Notice-board kiosk | 3.0 x 2.8 | x41.3-44.3, y57.2-60.0 | 0 decorative | **FITS** | free no-encounter ground 8 |
| R18 | Right house upper (balcony) | 5.5 x 5.5 | x55.0-60.5, y43.0-48.5 | 0 decorative | **HARD** | free no-encounter ground 6; DES road 12 |
| R19 | Right house middle | 4.7 x 4.5 | x54.7-59.3, y49.5-54.0 | 0 decorative | **FITS** | free no-encounter ground 12 |
| R20 | Right house lower (with bicycle) | 6.0 x 5.5 | x53.3-59.3, y55.5-61.0 | 0 decorative | **FITS** | free no-encounter ground 21 |
| R21 | Lamp NW of plaza | 1.3 x 4.7 | x38.3-39.7, y47.8-52.6 | 0 decorative lamp with banner | **HARD** | DES road 1 |
| R22 | Lamp NE of plaza | 2.0 x 4.8 | x51.3-53.3, y47.8-52.7 | 0 decorative lamp | **FITS** | free no-encounter ground 6 |
| R23 | Lamp W of medallion | 1.5 x 5.2 | x40.0-41.5, y53.0-58.2 | 0 decorative lamp | **FITS** | free no-encounter ground 4 |
| R24 | Lamp E of medallion | 1.7 x 4.8 | x51.0-52.7, y53.2-58.0 | 0 decorative lamp | **FITS** | free no-encounter ground 2 |
| R25 | Lamp SW | 1.5 x 4.3 | x41.0-42.5, y59.7-64.0 | 0 decorative lamp | **OUTSIDE** | cliff/rock wall 2 |
| R26 | Lamp SE | 2.0 x 4.2 | x49.7-51.7, y59.7-63.9 | 0 decorative lamp | **OUTSIDE** | cliff/rock wall 3; free no-encounter ground 3 |
| R27 | Bench in planted island | 4.0 x 3.2 | x47.5-51.5, y56.5-59.7 | 0 decorative bench | **FITS** | free no-encounter ground 10 |
| R28 | Bench north (on the north path) | 2.6 x 1.5 | x42.9-45.5, y38.9-40.4 | 0 decorative bench | **FITS** | free no-encounter ground 8 |
| R29 | Stairs and terrace walls, left side (4 flights) | 16.7 x 10.3 | x18.7-35.3, y42.5-52.8 | elevation (DES has none) | **ZONE** | DES road 20; forest habitat (tree block) 6; forest habitat 9; DES Scout 1 |
| R30 | Stairs and terrace walls, south-west and south-east (3 flights) | 12.7 x 5.3 | x22.7-35.3, y59.8-65.2 | elevation (DES has none) | **ZONE** |   28 |
| R31 | Dirt path loop behind the Tamer Center | 25.7 x 3.0 | x29.3-55.0, y40.0-43.0 | path | **ZONE** | free no-encounter ground 12; DES road 3; forest habitat (tree block) 3; forest habitat 8 |
| R32 | River channel (right edge) | 14.1 x 19.7 | x58.3-72.4, y48.5-68.2 | river | **ZONE** |   30 |

Summary: FITS 9, HABITAT 7, HARD 5, OUTSIDE 3, ANCHOR 1, ZONE (terrain, water, path) 7.

## 7. Evidence images (offline massing, not Godot, not final art)
- `overworld/masterplan_v3/ref_on_des_overlay.png`: the reference with the DES map, T2 and hub laid on it.
- `overworld/masterplan_v3/ref_translation_plan_topdown.png`: coordinate plan, painted rectangles coloured by result.
- Gameplay-scale 17 x 9 views of the translation on E1 ground (flat massing boxes coloured by result, white = T2, yellow = hub): `v1_plaza_medallion_tamer_center_door`, `v2_left_cluster_in_forest_habitat`, `v3_east_road_and_river`, `v4_south_plaza_and_arch`, `v5_north_tower_over_the_spine`.

## 8. Asset and cost implications (no credits spent; estimates to be redone after your decisions)
The full blueprint is 12 decorative buildings plus the Tamer Center, an arch, a monument, stalls and about 6 lamps, versus 8 buildings in rev 2, so the earlier estimate (base 16, expected 26, cap 36 jobs, not authorised) is **superseded and will be recomputed by the same phase method once C1 to C10 are decided**. Counts by option: faithful subset = Tamer Center plus 3 small buildings (R17, R19, R20) plus lamps and benches; with T3-west add 6 left buildings and the monument. First-load size: the T2 subset is smaller than rev 2 (fewer buildings); the full blueprint is larger. The 6 MB first-load headroom (D-DES-073) still applies.

## 9. Not done
1. Your review of this translation; nothing goes to DES until you authorise adaptation review. 2. The scale reading (30 px per tile) is a measurement by eye of the reference, plus or minus 10 percent; if you give the intended scale, every coordinate recomputes with one number. 3. No tile-level validators (placement rules, N1-N13 checks, DES verifier) were run on this layout, because the layout is not final until C1-C10 are decided. 4. No Godot scene, no building art (the Beast-matched building style is still unproven), no E2/E3, no credits.
