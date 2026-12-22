# Town Package v2: ENG technical implementation plan (D-ENG-077, H-ENG-0099)

Owner: ENG. 2026-12-22. Reviews ART's Town Design Package v2 (`documentation/art/town/`, index first; docs 01-10 and `data/`) as the approved **visual and composition baseline**. **Nothing is built against it**: no map, region size, collision, encounter zone, gameplay boundary or ownership changed; the current hub stays the baseline until DES validates the layout and the director approves it. Numbers marked "trial" came from a throw-away script on ART's proposed files (not committed, not wired to anything). "Unverified" = not measured.

## 1. What I reviewed and what the package asks of ENG
Reviewed: index, 02 blueprint, 06 navigation overlay, 07 asset breakdown, 08 Godot plan, 10 budget, `data/` (96x70 tile map, 160-rectangle cover, manifest with 15 buildings, 108 props, 50 vegetation, 9 ambient NPCs, 6 water, 16 ground zones, repairs, zones; assets CSV 48 lines / 515 sprites). I did not review the painted style (ART/director) and no painted asset exists yet.
ART asks ENG for: G1/G2 (done for the hub), G3 overhead pass, G4 collision overlay, G5 load groups, G6 ambient characters, G8 perf HUD, G9 snapping, G10 budget check, G11 compression decision, a proof with Phase A (Tamer Center hero) on the real plaza, then P2-P7.

## 2. Existing systems: reuse versus adapt

| System (today) | Verdict for the town |
|---|---|
| Server collision (`checkStep`: bounds from `region.size`, `blocked` rectangles, gates, NPC occupancy) and step-rate limit | **Reuse unchanged.** Any rectangle set works; bounds follow `size`, so 96x70 needs data only. |
| Server persistence of Tamer position | **Adapt later (small, needs approval):** positions are read as saved and never re-validated. After a re-cut, a saved Tamer (for example one saved in the forest at x17-39, y37+, now town or a wall) can stand on a blocked tile; they can still step out unless boxed in. Proposed: on world entry, if the saved tile is blocked or outside the grid, move the Tamer to spawn. Existing playtest databases are exposed. |
| Client full-window camera (tile = height/11.25, centred Tamer, shows about 20x11 tiles plus margin) | **Reuse.** The 55.7x31.4-tile reference is a design overview, not a camera; the gameplay camera sees roughly a third of its width. |
| `WorldArt` data-driven layer, three atlases, y-sort by `sort_y`, extruded-gutter atlas cells | **Adapt (G5):** it is tuned to one 64 px atlas set. Town needs per-sprite textures or sprite atlases at a decided density, id maps from data, and group loading. |
| Ground drawing (per visible cell, 1 ground + up to 3 overlays) | **Adapt:** add 47-case autotile selection (see 5), computed at load from the tile letters. |
| Water animation (4 frames, 5 fps) | **Reuse the mechanism;** frames come from ART (procedural). |
| Tamer centre-sorting by feet | **Reuse.** Sorting origin = bottom edge; ties by x as ART asks. |
| World package schema + validator (G2/G1, hub sample) | **Extend** for the town (section 4). |
| Placeholder NPC sprites and fallbacks | **Reuse** for the 9 ambient placeholders until art exists. |
| Browser journey, held-movement, playtest ZIP, perf scripts | **Reuse as gates.** The journey must keep passing on the hub; the town needs its own journey (section 9). |

## 3. The 96x70 map (assessment only; nothing changed)
Trial on ART's proposed tile map with my loader (blocked letters `# T ~ C`, ambient NPC tiles not applied):
- 96x70 loads; 4 508 blocked tiles, 2 212 walkable. **My cover derivation yields 153 rectangles; ART's file has 160.** The two differ in decomposition or in extra tiles (ART's cover also blocks the 9 ambient NPC tiles and other derived footprints that the letters do not carry). This is exactly the inconsistency the validator exists to find: DES must say which is authoritative, and the letters and rectangles must be made to agree before any of it reaches `data/`.
- **1 870 of 2 212 walkable letter-tiles are reachable from spawn** (gate open); ART reports 0 unreachable inside its 56x32 frame. The 342 others are outside the frame or pockets the letters leave open; DES's convention seals pockets as obstacles. Needs DES.
- Mandatory paths (trial): Tamer Center entrance 3, Scout 26, bridge west end 17, **Cave Gate approach 53 (DES limit 40: fails, as ART says)**, Eel Pool POI 57, Prospector 53, Warden 52, Glimmer Hollow 76. The gate-approach limit is a DES decision (raise to about 55, or add a lane).
- Encounter zones are re-cut (forest loses x17-39, y37+; river re-cut; new `town_v2` zone with no encounters). A `town_v2` zone needs no engine change if it is simply "not in any habitat zone" (today's rule); a named zone would be new data.
- Things I would flag to DES: the Tamer Center footprint grows from 12 to 92 blocked tiles; the bridge, `npc_ph_02` (to about 68,55) and the east link move; Cave Gate and the 12 other constraints are in ART's table (02 section 4). The sealed rock-arch "cave entrance" is decorative unless DES makes it a gate.
- Server data change at landing time: `size` [96,70], new `blocked` set, zone rects, NPC/POI positions. The schema allows all of it; server tests that assume 64 rows or the y=46 lane must be re-run (the lane is on the new map's west road area and must be re-checked, because the forest re-cut touches it).

## 4. Keeping client, server and DES data consistent (no ownership change)
Proposal stays a proposal. Under today's ownership (DES owns `data/regions/*`, NPC/POI data and its tile map; ART owns placement; ENG owns tools) consistency is enforced by **checks, not generation**:
1. Extend `tools/validate_world` (new rules, still read-only): manifest vs the world package vs `data/regions` vs the art layer: building footprints inside blocked and not overlapping; doors and interaction tiles walkable and adjacent; every manifest `blocked` tile in the server cover (and none of the cover without a manifest or letter reason); ambient NPC and signpost tiles blocked; sorting origins inside their sprite; every manifest asset has a file, size and load group; reachability of every door; DES pacing limits.
2. One shared **cover algorithm** (already in core, `deriveCover`) so DES, ART and ENG agree on how rectangles are cut; DES's `verify_layout.py` uses the same rows-then-merge rule, which is why the hub matches exactly.
3. Stale-file tests for anything generated for the client (collision overlay data, G4), like card FX and display names. Generated files are client-only; none replaces a DES file.
4. A world package for the town is authored by DES+ART as sample until the director decides otherwise.
Decision still pending with the director: whether `data/regions` ever becomes generated. Nothing in this plan requires it.

## 5. Rendering and integration approach

| Element | Approach |
|---|---|
| Ground (cobble, dirt, grass, stairs, medallion) | Tile letters give classes; ENG computes the 47-case edge variant per cell from the 8 neighbours at load (deterministic, golden-tested); ART supplies painted plain variants and the edge set; flat decals under characters. |
| Roads/paths | Same autotile with per-class tables; variants chosen by a seeded hash of the tile (stable between sessions). |
| Water and shoreline | Animated water cells (4 frames, one global clock); shoreline from the same autotile; river rocks, lilies and foam as sorted props or decals. Waterfalls: animated landmark (6 frames) sorted at its base. |
| Bridge, dock | Sorted structures; bridge rails and arch top in the overhead pass; walkable deck tiles come from the map letters. |
| Buildings | One sprite each (base) with sorting origin at the bottom edge; roofs and canopies that overhang walkable tiles are separate overhead images (G3). The 0.5-tile overhang band lets the Tamer pass under eaves; it never covers road lanes (ART rule, checked by tests). Shared modules (awnings, balcony rails) are baked into building sprites or placed as sorted props. |
| Trees and vegetation | Trunk and base blocked; large canopies in the overhead pass only when ART marks them (G3). Smaller bushes sorted. 50 vegetation objects. |
| Props (108) and landmarks | Sorted sprites with class and footprint from the manifest (blocking, decorative, interactive: only blocking is collision). |
| Ambient NPC placeholders (9) | Non-interactive sorted sprites standing still (G6); tiles blocked server-side through DES's cover (no new mechanic). |
| Camera | Same rule (tile = height/11.25), integer pixel snapping (G9); texture density decision below. |

**Texel density is the central rendering decision.** ART authors at 128 px/tile; the game draws a tile at 64 px (720p) to 96 px (1080p). Drawing 128 px art at 0.5-0.75 scale without mipmaps shimmers; options: (a) ship at 96 px/tile (scale 1.0 at 1080p, 0.67 at 720p, mipmaps on), (b) ship at 64 px/tile and accept softer 1080p, (c) ship 128 and use mipmaps. Memory (raw RGBA, ART's table): 126.1 MB at 128, 70.9 MB at 96, 31.5 MB at 64. I recommend deciding by a measured proof with Phase A (section 7), not now.

## 6. Collision, sorting and occlusion

- **Single authority:** the server cover. The client never predicts it. The overlay (G4) draws the server rectangles over the art for acceptance.
- **Large building sprites:** the Tamer Center is 13.7x9.2 tiles (1 748x1 172 px at 128; 874x586 at 64). One texture is fine for WebGL2 limits (I will confirm the device max texture size in the perf HUD; 4 096 is safe, mobile minimum). The blocked mass is the footprint rectangles; the painted roof above and beside it is not collision.
- **Sorting:** origin at the bottom edge of the footprint, ties by x. Required tests: Tamer drawn behind the building when north of its origin line, in front when south; never hidden on any road lane or door forecourt (computed for each building from manifest data, not by eye).
- **Roof occlusion:** the overhead image covers the 0.5-tile band; a validator rule rejects any overhead rectangle that intersects a walkable road, lane or door tile (ART's taper rule).
- **Entrances and interaction points:** door tile = interaction tile, walkable, adjacent to the footprint, reachable (validator). Only the Tamer Center entrance interacts today; the other 14 doors stay decorative (no new mechanic).
- **Prop footprints:** blocking props come from the cover; flat decals and non-blocking props never change collision (already the art-layer rule).
- **Consistency checks:** V1-V6 of the readiness review plus rule "every manifest blocked tile is in the cover".

## 7. Performance and loading (measure first; streaming is not assumed)

Known today (measured this session): `index.wasm` 32.0 MB + `index.pck` 24.4 MB raw; gzip 9.5 + 23.7 = 33.2 MB against the 30 MB first-load budget (BR-31) before town art; world textures resident about 30 MB. ART: whole-town PNG about 44 MB (31.7-56.7 range), first group 76.1 MB raw (about 26.6 MB PNG), full set 126.1 MB raw at 128 px/tile.

Why I do not accept "streaming is mandatory" yet: ART's conclusion rests on 6 MB of headroom against download size. The levers that touch neither art quality nor loading architecture are not exhausted: brotli (unmeasured), removing non-runtime assets from the pck (`assets/_pipeline` 1.7 MB and other unused files; today the 8 Beast battlers etc. are also in the first load), deduplicating the old placeholder atlases that the town replaces (about 17 MB raw / several MB PNG), density choice, WebP. Whether the first load must be split is a measurement outcome.

Options to assess (in order of cost and risk):
| Option | What it is | Cost/risk |
|---|---|---|
| A. Everything in the main pck | simplest | size; fails budget unless levers above win |
| B. Pre-compress and serve brotli | host-side setting on the existing static server; ZIP web server too | none for art; needs measurement; no new infra |
| C. Trim the pck | exclude non-runtime and replaced placeholder assets | no art impact |
| D. Texel density 96 or 64 | cuts raw memory and PNG by 44-75 % | softer at high res; ART/director sign-off |
| E. Separate zone packs loaded after the world appears | `load_resource_pack` of per-zone PCKs fetched over HTTP from the same static host; first screen shows the hub (group `first`/`hub`); `west`, `east`, `north` load by proximity | extra export step and loader code, tested failure/offline path; same hosting, no new service |
| F. Lazy per-sprite fetch (HTTPRequest + Image decode) | finer than E | more JS-side decode cost on phones; more code |
Chunking by 16-tile region only makes sense for E/F; a spatial index (G7) for draw lists stays "if profiling justifies".

**Targets (PROPOSED; the director confirms):** first-load download at or under 30 MB gzip/brotli as BR-31 states; time to first interactive frame on the ENG machine unchanged +/- 20 % for the hub; desktop Chromium software renderer 720p: no frame over 100 ms while walking, 95th percentile at or under 50 ms; texture memory at or under 150 MB on desktop and a **phone target set only after the Redmi 14C capture** (unmeasured; Android remains a separate gate); draw calls in view at or under 400; the full town explorable end to end with no load stall over 200 ms after the world appears.

Measurements to take before choosing (all on the existing ENG machine; device capture later): per-group raw/PNG/gzip/brotli (G10); first-load size with C applied; texture and frame cost of the Phase A hero sprite on the real plaza at 128, 96 and 64 (needs ART's Phase A image; until then I can measure a placeholder of the same pixel size); draw-call count in a 20x11 view from the manifest object density (mean 21.6, max 39 sorted objects per ART); decode time of a 1 748x1 172 PNG in the browser.

## 8. Dependencies

| On | Need | Blocks |
|---|---|---|
| **DES** | validated 96x70 map, cover (reconcile 153 vs 160 and the ambient NPC tiles), zones, NPC/POI moves, gate-approach pacing decision, spawn/entrance unchanged, Tamer-position rule agreement | landing data, integration, the town journey |
| **ART** | Phase A hero images (base + overhead), sprite files with sizes and load groups, final manifest schema, density decision input, procedural autotile/water specs | real rendering, budget numbers |
| **Director** | approval of the revised layout; budget and density decisions; world-package ownership | integration |

## 9. Work plan

**Can proceed now (no dependency on the approved map or final art; against the hub and placeholders):**
| # | Task | Files/systems | Acceptance |
|---|---|---|---|
| N1 | G4 collision overlay (generated client collision data + stale test, `?debug=collision`) | `tools/export_client_data/`, `world_art.gd`/`world_scene.gd`, test | overlay rects equal server cover (99 / 3 422 tiles); off by default; no network or gameplay change |
| N2 | G8 perf HUD and capture JSON (`?perf=1`) | `client/src/debug/`, `tools/web_e2e` perf script | frame ms avg/p95/max, draw calls, texture memory, device max texture size; absent unless requested |
| N3 | G10 asset-budget report/check, per group and total, raw/gzip (brotli if available) | `tools/validate_assets` or `tools/check_budget` | reproduces 9.5 + 23.7 MB; fails over a configured budget |
| N4 | Export trim study (C) and brotli measurement (B) | export preset, report | numbers, no art change |
| N5 | G5 data-driven `WorldArt` with load groups, placeholder set as proof | `world_art.gd`, art layer JSON | no hard-coded ids; hub unchanged; journey 13/13 |
| N6 | G3 overhead pass mechanism, proven on a placeholder landmark | `world_art.gd` | Tamer behind/in front on all four sides; GdUnit matrix |
| N7 | G9 pixel snapping | `world_art.gd`, `world_scene.gd` | integer offsets, test |
| N8 | G6 ambient character renderer (placeholder sprites) | `world_art.gd` | non-interactive, sorted; blocked tiles required by validator |
| N9 | 47-case autotile function with golden tests (pure GDScript or TS table shared by test) | client + test | all 47 cases match a golden table; deterministic variants |
| N10 | validator rule set for manifests (schema for `town_manifest_v2.json`, rules in section 4) written and tested on fixtures | `tools/validate_world` | positive + negative fixtures; runs on ART's file in a scratch mode without blessing it |
| N11 | Texture-density proof harness with a same-size placeholder sprite | scratch + perf HUD | numbers for 128/96/64 |

**Must wait:** landing the revised `data/regions` (DES + director); `town_v2` zone data; real autotile, building, water and prop art; the Tamer-position relocation (needs approval); zone-pack loader (E) until measurements say it is needed; Redmi 14C capture (physical); town journey and screenshots; ZIP for the director's town playtest.

**Order I propose (still within the approved G order):** N3 and N2 first (measurements decide everything else), N1, N10, N5, N6, N7, N9, N8, N4, N11; E/F only if the numbers require it; G7 and G11 last. G3-G11 are not started yet: you approved only G2+G1; each N-task needs your go-ahead.

## 10. Test requirements
Unit: autotile goldens, sort-order matrix per building, overhang-vs-road rule, density maths, budget calculator. Validator: positive and negative fixtures for every rule (as the hub). Server: full suite on any data change; Tamer relocation tests. Client: GdUnit for load groups, fallbacks, overhead pass, ambient characters. Browser: hub journey (unchanged) as the standing gate; later a town journey (spawn, Tamer Center entrance, west market, bridge, east bank, cave road, south arch) with screenshots at 1280x720 and 1920x1080, held-movement across a building edge and under an eave. Performance: HUD captures on desktop; Redmi 14C as the separate physical gate (not claimed). Packaging: clean-extraction ZIP test for every director build.

## 11. Not done
No town code, data or collision change; no region resize; no loader for zone packs; N1-N11 unstarted; no device measurement; painted style not assessed; the trial numbers in section 3 are from a scratch run on ART's files and are not DES validation.
