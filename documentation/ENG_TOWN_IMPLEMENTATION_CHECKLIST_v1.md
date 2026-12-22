# Town environment: ENG implementation checklist (D-ENG-075, H-ENG-0097)

Owner: ENG. 2026-12-22. Follows the director's R-ENG-030 / G1-G11 directive. Background and measurements: `ENG_TOWN_ENVIRONMENT_INTEGRATION_READINESS_v1.md`. Nothing here integrates an unapproved town; the hub and `tools/web_e2e/journey.mjs` stay the regression baseline. "Immediate" = can be built now against the current hub with no ART/DES input.

## 0. R-ENG-030 (done in this commit, independent of the town)
- Server test lane moved from y=30 to y=46 in 5 files (`encounter_persistence`, `onboarding`, `world`, `encounter_flow_ws`, `vs1_loop`; start tile and walk rows). One test (`encounter_persistence` 5) walked west out of the forest zone; with the cliff at x<10 it now walks east to x=40.
- DES's approved 99-rectangle cover (commit 1971041, `data/regions/region_ph_01.json`) applied unchanged by cherry-pick; DES is told in its handoff copy; it need not cherry-pick again (same content, so its branch merges cleanly).
- Evidence: full server suite 483 passed + 1 todo (was 455 + 26 failing with the cover); `npm run check` ok; browser journey **13/13** and held-movement 11/11 against the live stack with the cover on.
- **Journey change, disclosed:** the old route (west along y=55, then a sweep) now hits a tree at x=38 and never reached the forest (the run hung at step 5). The journey now goes west to x=40, north to the y=46 lane, and sweeps along it. Steps, assertions and the 13-step list are unchanged. Not yet verified with the cover: the packaged ZIP build (next ZIP will be extracted and re-run).
- Not verified: DES's websocket-level live step check beyond the journey's own steps; client GdUnit (client untouched).

## 1. Status table

| G | Item | Status | Depends on | Immediate? |
|---|---|---|---|---|
| 1 | G2 World package schema | **DONE, sample phase (D-ENG-076)**: schema, pure loader (`world` namespace in core), hub sample package; NOT a source of truth | DES decision on authority (section 2) still open | real town data waits for ART/DES |
| 2 | G1 Consistency validator | **DONE for the hub (D-ENG-076)**: 19 check groups, `npm run validate:world`, in `npm run check` and Vitest (CI) | G2 | town rules extend it later |
| 3 | G4 Collision overlay | not started | G2 (or generated rects) | yes |
| 4 | G8 Performance HUD | not started | none | yes |
| 5 | G10 Asset-budget validator | not started | none (budget numbers: director) | yes |
| 6 | G5 Data-driven WorldArt, grouped loading | not started | G2; ART load groups for town | refactor yes (placeholder set) |
| 7 | G3 Overhead pass | not started | ART base/roof split or roof rect | mechanism yes (placeholder landmark); real use waits for ART |
| 8 | G9 Pixel snapping | not started | none | yes |
| 9 | G6 Ambient NPCs and signs | not started | G2, ART sprites, DES blocked tiles | renderer yes; content waits |
| 10 | G7 Spatial index | not started | G8 profiling | only if G8 shows a need |
| 11 | G11 Texture compression | not started | G8, G10 numbers, ART sign-off, device test | no |

## 2. One authoritative source (proposal, needs DES + director)
Today: DES tile map (ASCII/JSON), server `blocked` rects, ART art layer. Proposal (PROPOSED): a **world package** directory per region, `data/world/<region_id>/`, with one authored file `world.json` (tile letters or rects, footprints, walkable mask, doors and interaction tiles, props with class and footprint, ambient and sign placeholders, sorting origins, overhang, asset references and load group). Everything else is **generated** from it with stale-file tests: server `blocked` rectangles (exact cover), client collision overlay data, ASCII view for DES, the client art layer's placement section. ART still authors images and the visual placement of art inside the package; DES owns the walkability and footprint fields; ENG owns schema, generators, validators. Open decision for DES/director: the server file `data/regions/region_ph_01.json` becomes generated (DES keeps editing the package, not the output). Until decided, G2/G1 are built against the current files without changing who owns what.

## 3. Per-item plan

| G | Files and systems that change | Acceptance (measurable) | Tests |
|---|---|---|---|
| G2 | new `data/_schema/world_package.schema.json`, loader in `server/packages/core` (pure), sample package derived from the current hub, `validate_data` hook | schema validates the hub package; the loader reproduces today's `blocked` cover and NPC/POI tiles exactly; rejects overlapping footprints, door inside footprint, unknown asset ref | Vitest: hub round-trip equals `region_ph_01.json`; negative cases |
| G1 | new `tools/validate_world/` (+ `npm run check`), CI via the existing server job | cover == tile letters; spawn, NPCs, POIs, doors, interaction tiles walkable and reachable (BFS, gate open; Hollow unreachable closed); ambient/sign tiles blocked; art layer size == region size; DES pacing limits (3/27/20/23/31 steps with limits 6/40/30/35/47) | Vitest on hub (must pass today) and on deliberately broken fixtures (each rule fails when violated) |
| G4 | `tools/export_client_data` (collision rects JSON + stale test), `world_art.gd`/`world_scene.gd` debug draw behind `?debug=collision` (off by default, not in ZIP default) | overlay rectangles equal the server cover (count and tile total 3 422 for the hub); toggle changes no gameplay and no network traffic | stale-file Vitest; GdUnit draw-list test; browser screenshots with the overlay at hub features |
| G8 | new `client/src/debug/perf_hud.gd`, `?perf=1`; capture mode writing JSON; `tools/web_e2e` perf script | reports frame ms (avg, p95, max), draw calls, texture and video memory, JS heap when available; capture on desktop-software and (later) Redmi 14C; HUD absent unless requested | GdUnit existence/off-by-default; browser run attaches numbers to the report |
| G10 | extend `tools/validate_assets` or new `tools/check_budget`; budget table in `documentation/` (numbers PROPOSED: from director) | prints per-group raw/gzip sizes for wasm, pck and each asset group; fails above the budget; today's report reproduces wasm 9.5 MB + pck 23.7 MB gzip | Vitest on fixtures; run on the real export |
| G5 | `world_art.gd`, art layer JSON (id maps, atlas list with `load: first|later`), `world_scene.gd` | no scene-specific ids left in GDScript; world appears with `first` group only; `later` group appears when loaded with no hitch above 50 ms | GdUnit with a fake art layer; browser journey unchanged |
| G3 | `world_art.gd` draw order; art layer field `over` | Tamer is drawn behind an overhang and in front of the base on all four sides; never hidden on a road lane (checked per footprint) | GdUnit sort-order matrix; screenshots |
| G9 | `world_art.gd`, `world_scene.gd` | draw shift and slide offset are integers in screen pixels; no sub-pixel shimmer in a captured pan | GdUnit on computed offsets |
| G6 | `world_art.gd`; consumes package placeholders | placeholders drawn, non-interactive, sorted; tiles blocked on the server (G1 checks) | GdUnit + G1 |
| G7 | `world_art.gd` | only if G8 shows scanning above 1 ms per frame at the town's object count; chunk buckets and a cached sort | G8 before/after |
| G11 | export presets, import settings | decided after numbers: size and memory gain vs visual diff; works on target browsers | device and browser matrix, ART sign-off |

## 4. Performance: measure first, then decide
Known now: wasm 32.0 MB + pck 24.4 MB raw; gzip 9.5 + 23.7 = 33.2 MB vs the 30 MB first-load budget (BR-31) before town art; ART estimates +10.5 to 12.4 MB first-load town set; world textures resident about 30 MB RGBA today. Unknown: brotli size, real load time, memory and frame time on the Redmi 14C, frame time at the town's object count.
Plan (no visual quality reduction without alternatives presented to the director): (1) G10 + G8 numbers; (2) levers that do not touch the painting: exclude non-runtime assets from the export (`_pipeline`, unused world files), deduplicate atlases, serve brotli (the dev host and Cloudflare support it), lazy-load `later` groups after the world shows; (3) **alternatives for the director only if still over budget**, each with a visual diff: WebP for painted ground/buildings, 64 px per tile authored art, shorter first-load scene; (4) raise the budget itself is also a director option.
Risks: first-load over budget (high); texture memory on a 4 GB phone (medium); full-window view draws more tiles (medium); per-frame scanning of a denser object list (low until measured).

## 5. Dependencies on ART and DES
- **ART:** one machine-readable package (footprints, props with class/anchor, placeholders, per-asset size and load group), base/roof split for overhangs, atlas plan. The blueprint-based town (`TOWN_T3_*`) is a proposal, not approved; ENG builds nothing on it.
- **DES:** the map, collision cover, doors and interaction tiles, encounter-zone compatibility, and the ownership decision in section 2. Fixed anchors and encounter configuration stay DES's.
- **Director:** budget figure and alternatives (section 4); ownership decision; approval before integration.

## 6. Not done / not claimed
No town integration; the new town is not playable; no phone measurement; Windows and ZIP not re-verified with the cover; G1-G11 all unstarted; section 2 is a proposal.

## 7. Recommended next task
Build G2 + G1 against the hub (schema, loader, validator with negative fixtures): it is independent of ART/DES, makes the cover verifiable in CI, and every later item reads its output.
