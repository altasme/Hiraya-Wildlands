# Town environment integration: ENG readiness review (D-ENG-074, H-ENG-0096)

Owner: ENG. 2026-12-22. Preparation only. **No map, collision, gameplay data or client/server code was changed**; nothing is built against ART's unapproved town (T2 masterplan, D-DES-072) or DES's pending adaptation (D-DES-073). The current hub stays the working and smoke-test baseline (`tools/web_e2e/journey.mjs` untouched). Facts below were read from the repository on main at `9cac976`; measurements were taken from the current export in this container. "Unverified" means not measured.

## 1. Current environment architecture and integration status

**Three separate representations of the same map exist today, with no automatic link between them.**

| Layer | Where | What it holds | Who owns it | Used by |
|---|---|---|---|---|
| Authoritative world | `data/regions/region_ph_01.json` | size 96x64, spawn, habitat zones, `blocked` rectangles, `gates` (flag), step-rate limit; NPC and POI tiles in `data/npcs`, `data/pois` | DES (data), ENG (schema, rules) | server `checkStep` (bounds, adjacency, blocked rect, gate flag, NPC occupancy), encounter zones |
| DES tile map | `documentation/design/world/tilemap/region_ph_01_tilemap_v1.{txt,json}`, `collision_cover_draft_v1.json`, `verify_layout.py` | per-tile letters (`# T ~ C G` blocked), anchors, a 99-rectangle exact collision cover, reachability and pacing checks | DES | design review only; **not read by the server or client** |
| ART placement | `client/data/world_ph__art_layer_v1.json` (copy of `documentation/art/overworld/placeholder_world/…`) | tile_px 64, ground matrix 96x64 of atlas indices, 749 overlay cells, 897 props (px anchors), 6 landmarks (px top-left, w, h, `sort_y`), characters, ambient zones | ART | `WorldArt` (client) |

**Integration status of collision (most important finding).** `main` holds only the two cave-wall rectangles in `blocked`; the 99-rectangle cover DES produced and the director approved (D-DES-074, DEP-25) is applied on DES's branch only and is **held** because 26 server tests walk a lane (y=30) that crosses tree clusters (R-ENG-030, an ENG item). So today a player can walk the Tamer through trees, water and the Tamer Center on the server, and the painted world shows it. Fixing this does not depend on the new town: it is a data cherry-pick plus moving test lanes to a clear lane (y=46). I have not done it (map data); it is the first item of the checklist.

**Client rendering (`client/src/world/world_art.gd`, `world_scene.gd`).**
- One `Control` fills the window; tile = window height / 11.25 (64 px at 720p), the Tamer's tile is the exact centre; the number of tiles drawn follows the window width (23x15 tiles at 1280x720 and at 1920x1080, because the tile size scales with the height; wider windows draw more columns).
- Per redraw: ground tile and up to 3 overlays per visible cell (separate `draw_texture_rect_region` calls from three atlases with a 2 px extruded gutter), flat decals, then one y-sorted list of props, landmarks, NPCs and the Tamer, sorted by `sort_y` (props: anchor y; landmarks: `sort_y`; characters: feet row). Water animates through 4 ground indices at 5 fps.
- The Tamer slides between tiles (260 ms); everything else is static. Redraw runs every frame only while walking, otherwise every 100 ms.
- Collision, NPC and POI positions come from the server (`world_state`, `move_ok`, `move_reject`); the client never predicts or decides collision.

## 2. Existing systems that can be reused as they are
- Server collision and gates: rectangles in `blocked` already support any shape (building footprints, rear gardens, props, ambient NPC and signpost tiles) and the `occupied` NPC check. No schema or rule change is needed (DES also concluded this, protocol section 5).
- 64 px grid, 4-direction movement, held-key walking (260 ms cadence vs the 4 steps/s limit), centred camera, full-window view, safe-area overlays.
- Y-sorting by `sort_y` with the Tamer sorted by feet; atlas cell extraction with extruded gutters (no seams); `WorldArt` data-driven art layer loading; placeholder fallbacks.
- The generated-client-data pattern with a stale-file test (`tools/export_client_data/*`, used for card FX and display names) for anything the client needs from `data/`.
- `validate_data` (schemas), `validate_assets` (naming, PNG format, licence rows), `world_art_test.gd`, the 13-step browser journey and the held-movement script as regression gates; the playtest ZIP packaging.
- Draw order and sorting already give correct occlusion for a building whose base is the sort line and whose roof does not extend over walkable tiles.

## 3. Missing technical capabilities

| # | Gap | Why it matters | Proposed handling (PROPOSED) |
|---|---|---|---|
| G1 | **No automatic consistency check between the DES tile map, the server `blocked` rectangles and ART's footprints.** | A painted wall that is walkable, or an invisible wall on a road, is only caught by eye. | New `tools/validate_world` + Vitest: (a) `blocked` cover equals the tile map's blocked letters exactly; (b) spawn, NPC, POI and every door/interaction tile are walkable and reachable with the gate open (BFS); (c) ART building footprints are inside blocked and door tiles are outside it; (d) art layer size equals region size. Reuses the logic of DES's `verify_layout.py` in TypeScript so it runs in CI. |
| G2 | **ART's town data is Markdown tables and ASCII, not machine readable.** | The client cannot consume it, and nothing can validate it. | Ask ART/DES for one JSON per town: `buildings[]` (id, file, painted x,y,w,h in px, `sort_y`, footprint rect in tiles, rear garden, overhang n/s/e/w, door tile, interaction tile, class), `props[]` with class and footprint, `placeholders[]` (ambient NPC and signpost tiles, no function), plus the per-tile mask in DES's legend. ENG writes the JSON schema and the validator (G1). |
| G3 | **No foreground (overhead) layer.** Today a landmark is one sprite with one `sort_y`. | A roof, eave or canopy that overhangs a walkable tile must draw over the Tamer while the facade base sorts normally. DES/ART limit overhang to 1 tile over non-road ground. | Support an optional second image per building (`over`): drawn in a pass after all sorted objects, or a per-part `sort_y`. Small change in `WorldArt.draw`. Needs ART to deliver base and roof as separate images (or one image plus a roof rectangle ENG can slice from the same texture). |
| G4 | **Collision is not visible against the painted art.** | Alignment of footprints to the painting is the acceptance test the director cares most about. | Dev-only collision overlay (`?debug=collision`): needs the blocked rectangles on the client. Generate `client/data/region_collision_v1.json` from `data/regions` by an export tool with a stale-file test; no protocol change, no gameplay use. |
| G5 | **`WorldArt` is hard-wired to the placeholder set.** NPC id to file map (`NPC_FILES`), the Gate Warden id, the cave gate landmark ids, three atlas file names and `PLAYER_FILE` are constants in GDScript; art loads all-or-nothing at start. | Violates "data-driven, nothing hardcoded", and cannot stage loading. | Move the mappings into the art layer data (server NPC id to character file, gate landmark ids, atlas list with a `load: first|later` field); load groups separately and draw what is ready. |
| G6 | **No ambient, client-only characters.** The art layer's `characters` and `ambient_zones` are not consumed (only server NPCs draw). | ART's masterplan has 6 standing placeholders and signposts with no function. | Render them from the art layer as non-interactive sprites. Their tiles must be in DES's `blocked` cover because the server knows nothing about them (the mask already marks them blocked). |
| G7 | **No spatial index.** Every redraw scans all props and landmarks (897 today) against the view rectangle. | Fine at 900; grows with a denser town. | Bucket props by 16x16-tile chunk once at load; only chunks in view are tested. Cache the sorted list while the camera tile is unchanged. Only if profiling shows a need. |
| G8 | **No performance or memory instrumentation in the web build.** | BR-31 and the Redmi 14C gate need numbers, not estimates. | Dev-only HUD (`?perf=1`): frame time, draw calls, texture memory from `RenderingServer.get_rendering_info`, JS heap where available; a logged capture mode. |
| G9 | **Camera position is not snapped to whole pixels** when the scale is not 1.0 or while sliding. ART's conventions ask for integer-pixel snapping. | Shimmer on painted detail. | Snap the draw shift and slide offset to integer screen pixels. |
| G10 | **No asset-budget validator.** | Town art can blow the load budget silently. | Extend `validate_assets` (or the packaging script) to print and enforce per-group sizes against a budget table. |
| G11 | **Web texture handling is uncompressed.** The web preset ships PNG data decoded to RGBA (`etc2_astc=false`, VRAM compression off for mobile). | Memory on the Redmi 14C. | Measure first (G8). Options: lossy WebP for painted ground and buildings (needs ART's quality sign-off), ETC2/ASTC for web mobile (compatibility to be tested), 64 px/tile authored art instead of 128. |

## 4. How the revised DES map will be synchronised (proposed pipeline; nothing built yet)
1. DES delivers, in its own files: tile map (`.txt`/`.json`), exact collision cover, walkable mask, anchors. DES applies the cover to `data/regions/region_ph_01.json` (its data, as D-DES-074 did). ENG does not edit the map.
2. ART delivers the placement JSON and atlases (G2). The existing `client/data/…art_layer…json` pattern is kept (the asset validator forbids `.json` under `client/assets`; the export filter already includes `data/*.json`).
3. ENG generates what the client needs from `data/` (collision rectangles for the debug overlay, G4) with a tool and a **stale-file test**, the same pattern as card FX and display names, so the client copy cannot drift.
4. CI gates: `validate_data` (schema), G1 consistency test, `validate_assets` and the budget check (G10), the existing server and GdUnit suites, and the browser journey. The server stays the only authority; client files are presentation.
5. Order of landing: DES data and ART package in one pull request set; ENG integration after both are approved; the baseline hub is kept as `region_ph_01` until the director approves the switch.

## 5. Expected changes once the approved package arrives

| Area | Change | Owner |
|---|---|---|
| `data/regions/region_ph_01.json` | revised `blocked` rectangles (and, if the town block moves anchors, NPC and POI positions in `data/npcs`, `data/pois`); gates unchanged unless DES says so | DES |
| `data/**` tests | server tests and `world_e2e`/journey routes re-checked against the new blocked set; R-ENG-030 lane moved to y=46 | ENG |
| Art layer + atlases | new ground/overlay/prop atlases, building images, placement JSON; placeholder files retired with ids kept where possible | ART |
| `world_art.gd` | per-building draw with overhead pass (G3), data-driven id maps (G5), ambient characters (G6), grouped loading | ENG |
| Tools | `tools/validate_world` (G1), collision export (G4), budget check (G10), perf HUD (G8) | ENG |
| Docs | runbook for building a world package; decision and handoff entries | ENG |
| Baseline | the hub-only journey stays as the smoke baseline; a second journey covers the town route | ENG |

Things that do **not** change: server rules, protocol, step-rate limit, encounter logic, ledgers, flags, the Tamer sheet format, camera scale rule (tile = window height / 11.25).

## 6. Integration risks and proposed validation tests

**Browser performance and memory (measured now):** `index.wasm` 32.0 MB and `index.pck` 24.4 MB raw; gzip level 9 gives 9.5 MB and 23.7 MB, **33.2 MB total**. DES records the first-load budget as 30 MB (BR-31) with about 24 MB used at H-ENG-0077; the pck grew since (all eight Beast battlers, the backdrop, the Tamer sheet), so **we are probably at or over the budget before any town art** (Caddy serves zstd/gzip; brotli and a real network were not measured). ART estimates the town first-load set at 10.5 to 12.4 MB PNG. World textures currently held in memory: about 30 MB RGBA (terrain 4.1, overlays 7.7, props 5.0, Tamer sheet 3.1, others); ART's buildings add 3 to 13 MB depending on 64 or 128 px per tile. Redmi 14C memory and frame time: unverified, the physical device gate is still open and I claim nothing.

| Risk | Likelihood | Mitigation / test |
|---|---|---|
| First-load size over budget | high | measure per group (G10); `_pipeline/` (1.7 MB) and unused world files out of the web export; stream buildings after the world appears; WebP or lower authored resolution (ART sign-off); load groups lazily (G5) |
| Texture memory on a low-end phone | medium | perf HUD capture on the device (G8); keep the first-load set to hub assets |
| Collision does not match the painting | high without tooling | G1 consistency test + collision overlay screenshots at every building and prop; reviewed by DES and ART |
| Overhang hides the Tamer, or sorting pops | medium | G3 overhead pass; GdUnit sort-order tests (Tamer north/south/west/east of each footprint; on each road lane); browser screenshots on the road, under an eave and behind a building |
| Smoke baseline broken by the new map (the journey walks south from spawn, then west on y=55 into the forest) | medium | run the unchanged journey as a gate; if the new blocked set closes that route, report it to the director instead of editing the baseline |
| Server tests break when collision lands (26 known) | certain, known | R-ENG-030 (move lanes), run the full suite before merging data |
| Frame rate with a larger view | medium | G8 numbers at 720p and 1080p; G7 if scanning shows up in profiles |
| Data drift between DES, ART and the server | medium | G1/G4 tests in CI, stale-file test for generated client data |
| Ambient NPC or sign tiles walkable on the server | medium | they must be in DES's blocked cover; G1 checks every placeholder tile is blocked |

**Proposed validation tests** (to write when the package arrives): V1 cover equals tile map; V2 reachability and pacing limits (spawn to Center, gate, Scout, bridge ends) from DES's protocol section 3; V3 every footprint inside blocked and every door/interaction tile walkable; V4 art layer ids and files all resolve; V5 sort order of the Tamer around each building; V6 asset budget per group; V7 browser journey (baseline, unchanged); V8 new town-route journey with screenshots at 1280x720 and 1920x1080; V9 collision overlay screenshots; V10 perf capture on the ENG machine, then the Redmi 14C as the separate physical gate; V11 clean-extraction ZIP test.

## 7. Technical integration checklist (in order)
- [ ] 0. Director/DES go-ahead for R-ENG-030: move server test lanes to y=46, run the full suite, then DES's cherry-pick of the existing 99-rectangle cover lands on main (independent of the new town; fixes walking through trees and water today).
- [ ] 1. Write the world JSON schema (buildings, props, placeholders, mask) and request the machine-readable town package from ART/DES (G2).
- [ ] 2. Build `validate_world` (G1) against the current hub first; it must pass on today's data before it is trusted on the town.
- [ ] 3. Collision export and overlay (G4), perf HUD (G8), budget check (G10): all against the current hub.
- [ ] 4. Make `WorldArt` data-driven and group-loaded (G5, G6) with the placeholder set as the first test.
- [ ] 5. Overhead pass (G3) and pixel snapping (G9), proven on one placeholder building.
- [ ] 6. Measure first-load size and memory with the placeholder set; agree the budget plan with the director.
- [ ] 7. Receive the approved package (DES map and collision, ART assets and placement); run V1 to V6.
- [ ] 8. Integrate, run V7 to V9, review screenshots with DES and ART; fix.
- [ ] 9. Performance capture (V10); then the clean-extraction ZIP (V11) for the director's playtest; Redmi 14C physical test stays a separate gate.

## 8. What I did not do
No code, data, map, collision, service or hosting change; no use of ART's unapproved composition; no measurement on a phone; no brotli or network-throttled load test; no Windows run. Items G1 to G11 are proposals, not commitments, until the director confirms the order.
