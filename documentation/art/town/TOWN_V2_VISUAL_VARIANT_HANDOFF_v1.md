# Town v2 visual world-scene variant: ART to ENG handoff v1 (2026-12-23)
Owner ART. Status words kept separate: **implemented and captured by ART in real Godot (software GL)**; ENG review PENDING; integrated in production PENDING; accepted NO (the director: "Do not mark Town v2 complete until the integrated production scene has been reviewed and accepted").

## 1. What it is
A runnable scene, `client/src/art_test/town_world.tscn` (+ `town_world.gd`, ART-owned folder), that composes Town v2 on DES's canonical map. No ENG production file was changed.
Run by hand (WASD walks, H hides text): `godot --path client res://src/art_test/town_world.tscn`. Capture: `tools/art_capture.sh shot res://src/art_test/town_world.tscn OUT.png 20 -- --at=45,53 --tile=112 --nohud`.

## 2. Evidence that it uses the canonical map and real WorldArt
- Map: `res://data/town_test_map.json` (copy of DES `region_ph_01_tilemap_v2.txt`, 96 x 70): letters decide paving (`TownTest.PAVED` plus apron), the building body (`C`), forest floor (`f`) and the west lane (`=` at x13..22, y46; landing x13..16, y43..45).
- WorldArt: `WorldArt.load_default()`; `art.draw(...)` draws the whole world as the base layer (habitats, landmarks such as the cave gate, Tamer); `art.tamer_update/tamer_draw` for the Tamer; `art.ground_index` for water cells; art layer data `world_ph__art_layer_v2.json` for forest props.
- Town constants reused read-only from `TownTest` (building offsets, lamp tiles, edge overlay files, shader and autotile index): `town_ground.gdshader` used unchanged.
- Startup log prints `TOWN_WORLD at=... region=... props=... decals=...`.

## 3. Layer stack (bottom to top)
base WorldArt world / painted ground shader over region (10,26,60,36) / water cells restored / edge overlays (west and east scatter, 0.85 alpha green tint as ENG's R-ART-073) / west-lane forest-floor decals + lamp shadows + building flank, side fringe, shadow / glow (additive) / y-sorted: building, sign, fringe, Tamer, lamps, forest props / overhead band.

## 4. West lane (per `WEST_LANE_FOREST_TRANSITION_SPEC_v1.md`)
Implemented: landing and 1-tile lane painted from the canonical letters; forest floor grass with seeded leaf, twig, moss and stone decals (densities per spec, none within 1 tile of the lane centreline); one front-facing lamp at (18.0, 45.55); tall trees whose crowns would cover the lane or its 1-tile margin are not drawn in this variant (spec item 4; no collision or data touched).
Not implemented: the darker forest-floor tint step over 3 tiles; broken kerb stones.

## 5. Captures (`documentation/art/town/godot_variant/`)
`town_v2_contact_sheet.png` (plaza, west lane, north cave road, east side); singles: `town_v2_plaza_17x9`, `town_v2_west_lane_17x9`, `town_v2_west_lane_overview`, `town_v2_north_cave_road_17x9`, `town_v2_east_side_17x9`, `town_v2_south_exit_17x9`, `town_v2_overview` (about 48 x 27 tiles, whole Tamer Center), and two seam captures `town_v2_north_edge_seam`, `town_v2_east_edge_seam`.

## 6. Review against REMAINING_TOWN_VISUAL_REQUIREMENTS_v1.md section 3 (ART self-review of the variant; NOT the live-world acceptance)
1. Painted Tamer Center, door on (45,50), sorting and overhead band: PASS in this variant (captures); live world: NOT DONE.
2. Softened paving edge and edge overlays: PASS in this variant. Water cells and the region boundary still have hard tile edges (see limitations).
3. Lamps front-facing with shadows at documented tiles: PASS (plus the one west-lane lamp).
4. Camera, scale, light: same camera maths as `WorldScene`; placeholder forest props are the unchanged placeholder sprites. PASS for this variant.
5. Collision, navigation, encounter data: UNCHANGED (nothing read for gameplay; WALK letters in the scene are review-only movement, not collision).
6. Real-GPU frame time: NOT MEASURED (software GL only; no performance claim). ENG.
7. Verdict from the integrated production render: NOT POSSIBLE until ENG integrates.

## 7. Known limitations (honest)
- Region seams: the painted ground stops at the region edge (x10..69, y26..61). North seam at y=26 (painted paving against the placeholder cave-gate apron cobble), east seam at x=70 (placeholder rock and river), west seam at x=10 (placeholder rock wall). Hard cut, no feathering. Fix options for ENG/ART: a feathered edge mask in the shader, or extend painted classes to the habitat transitions.
- Water cells are the placeholder water tiles with square edges (no feathered shoreline, since the overlay atlas is not re-applied there).
- The canonical map's `.` is drawn as paving (as in the approved test scene), so the town reads as one large paved plaza with roads; this is the DES layout, an ART/DES question whether more grass should show.
- Trees, bushes and rocks are the unchanged placeholder props (Phase B not authorised); the region is dense with trees by DES layout.
- 14 unproduced buildings remain placeholders (not in this region's painted set).
- Software GL, about 4 fps in the container, no timings; the Tamer in captures is stationary.

## 8. ENG integration handoff (suggested, ENG decides)
1. Review `town_world.gd`; it is about 300 lines and uses only public WorldArt methods and TownTest constants.
2. Production integration path: in `WorldScene._draw_map`, replace `art.draw` with the same stack: base, painted ground rect, water restore, edge overlays, decals, sorted painted objects with forest props, overhead. The sorted-props filter (not on paving or on the building body) and the west-lane crown filter are the two data rules to port; ART can port them as a patch if ENG prefers.
3. Move constants from `TownTest` to a shared file if `town_test.gd` is retired.
4. Provide a real-GPU frame time measurement (check 6) and 17 x 9 captures of the integrated scene; ART then reviews checks 1 to 5 and 7 against the integrated production render.
5. ART requests no change to collision, encounter or canonical data.
