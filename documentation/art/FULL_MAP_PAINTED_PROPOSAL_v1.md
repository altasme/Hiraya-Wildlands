# Full-Map Painted Overworld Proposal v1 (ART, 2026-12-22, H-ART-0145) — PROPOSED, for director review

Director instruction: Pass 2 of the tile/asset correction is **cancelled**. Evaluate instead one cohesive painted environment for the whole VS-1 playable section. No generation, 0 credits, no Stage B, no ENG integration, no change to DES map/collision/footprints, handoff drafts untouched. Stage A is visual reference only.
Evidence figures: `documentation/art/overworld/full_map_proposal/` — `01` current tile-based slice at 1:1 (real WorldArt, 2624x832 px, stitched from two renders; the dark corner patches are a render-window artefact), `02` paint guide derived from the DES map, `03` proposed chunk boundaries on the current slice.

## 0. Honest limit of this proposal
I cannot show the painted look without generating or painting it. Figure 01 is the **baseline**, not a preview. Any claim of "better" below is a design argument and must be proven by a small paid test (§9). Cost numbers are estimates, unmeasured.

## 1. Definitions
- **Slice** = the approved hub-to-river corridor, tiles x34–74, y42–54 (41x13 tiles) of PS-3, from hub paving through forest edge, roads, riverbank and the 7x3 footbridge. Spawn (48,51), Tamer Center x44–47 y47–49, entrance (46,50), river zone x60+ (DES habitat rect), bridge x66–72 y44–46.
- "Full map" in this proposal means the whole slice, not the 96x64 region. The full 96x64 region is discussed only as a cost warning (§7).

## 2. Concept: one master painting, played through chunks
A single, coherent painting of the whole slice is made as one **master** image on one fixed grid (the DES tile grid, 1 tile = a fixed number of pixels). Ground, paths, grass, banks, water, shore planting and the bridge deck are painted together, so transitions are painted, not blended. The master is sliced into chunks; because every chunk is cut from the same image, **continuity is exact by construction**; the risk moves from "seams" to "making one master that is coherent".
Separate from the master (not baked in), wherever play needs it: Tamer, NPCs and Beasts; Tamer Center and other interactables; objects that characters can pass behind or that animate (tree canopies on blocked cells, lantern posts, bridge rails and posts, signs, tall reeds, boulders); VFX and water sparkle.
Rule: anything the player can stand behind, bump, interact with, or that animates is a sprite. Everything the player only stands on is master.

## 3. Layers (draw order)
1. **Ground chunks** (opaque): terrain, paths, water (static painted), banks, bridge deck.
2. **Ground decals** (optional small atlas): flowers, dust, footprints; may be baked instead.
3. **Y-sorted sprites**: Tamer, NPCs, Tamer Center, props with a base sort point (anchors as today).
4. **Occluder overlays** (alpha): tree canopies and bridge rails drawn over the player; derived from the master by masked cut-outs so they line up pixel-exactly.
5. **VFX/ambient**: existing ambient zones (leaves, sparkle, dust).
Water animation: painted static water plus a shader or sparkle overlay driven by a **water mask** exported from the DES `~` cells. No animated tiles in the master.

## 4. Preserving gameplay (all owner rules kept)
- DES map letters remain the only source of collision, walkability, entrances, spawn, encounter rects. The art layer never feeds back into rules. Server stays authoritative.
- ART gets `02_paint_guide_from_DES_map.png`: the map rendered on the same pixel grid, as a mandatory underlay for painters. Painted silhouettes must respect it: blocked areas (T, ~, #, C) must look blocked; the bridge must look walkable exactly on B cells; the entrance tile must read as an entrance.
- **Automated readability check** (zero credit, ART script, proposed): overlay the DES collision mask on the painted chunks; report painted-but-walkable areas that look like obstacles and the reverse; luma bands per style guide §4.3 stay PROPOSED targets. Final judgement is the director's in-game review.
- Tamer Center footprint, D-DES-062 road-lane taper and the 2/1-tile eave limits stay as they are; the building stays a sprite with the same box.
- Any later DES map change inside the slice means **repainting that area**; tile art would just re-run a script. This is a real cost of this approach.

## 5. Resolution, camera scale, memory
Current view: 17x9 tiles (1088x576 logical), upscaled to 1920x1080 (about 1.77x) on desktop. Mobile 2340x1080 stretch policy is ENG's (TBD).
| Option | px per tile | Slice size | Verdict |
|---|---|---|---|
| A | 64 | 2624x832 | Matches today's logic units, but is upscaled 1.77x at 1080p: soft. Fine only as a layout proof. |
| **B (proposed)** | **128** | **5248x1664** (8.7 Mpx) | Sampled at 0.5 in the world; about 113 px/tile on a 1080p screen, near 1:1, sharp on phones too. |
| C | 192 | 7872x2496 | Over-spec for VS-1; cost without visible gain at 6 inch. |
Memory (arithmetic, not measured on device):
- B uncompressed RGBA8: about 35 MB for the whole slice; with GPU compression (ETC2/ASTC on Android, 1 byte per px) about 9 MB; typical use with 3–4 chunks resident, far less.
- Chunk size proposal: 16x13 tiles = 2048x1664 px (above 2048 wide is risky on weak GPUs), so cut at 8x13 tiles = 1024x1664 or 1024x1024 squares; slice needs about 6 to 10 chunks at 128 px/tile. Max texture size on Redmi 14C-class GPUs is at least 4096 (to be device-verified, [VERIFY]); 1024-class chunks keep margin.
- Visible view touches at most 4 chunks at once; load neighbours one chunk ahead; unload behind. 2 px edge gutter or extruded border to avoid filtering lines.
- For reference, the current tile system's three atlases are about 3 MB combined; the painted slice costs more memory and more download, but it is small in absolute terms. The cost explodes only if we paint the full 96x64 region (about 25 Mpx at 64 px/tile and about 100 Mpx at 128 px/tile).
- Web export (ENG's Web Preview preset) may use a different compression; must be tested.

## 6. Godot implementation plan (ENG-owned; not started, not requested)
- New reader beside `WorldArt` (e.g. `WorldArtPainted`) selected by a flag; existing tile path kept as fallback so the build never breaks.
- Art-layer JSON v2: `chunks[]` {file, x_px, y_px, w, h}, `occluders[]` (sprite, anchor, sort_y), `water_mask`, `scale` (px per tile), same `props`/`landmarks` entries as today. Source of truth stays under `documentation/art/overworld/`; ENG owns the copy under `client/data`.
- Chunk draw: simple `draw_texture_rect_region` per visible chunk (no TileMap), integer camera snap to avoid shimmer. y-sort unchanged.
- Requests that would be added to R-ART-049 only after approval: ENG feasibility and cost of the reader; ENG confirmation of draw scale (0.5 world scale) and import settings (VRAM compression, no mipmaps for chunks? mipmaps on).
- Tests: GdUnit loads manifest and draws a view without errors; screenshot test per chunk edge shows no gap (pixel diff 0 inside the sliced master).

## 7. How the master would be produced (cost and risk)
No hand-painter is assumed; the only production tool measured so far is the GameLabStudio image API (1 credit per image, sizes tested up to 1536x1152, **inpaint/outpaint/image-reference support is unknown, [VERIFY]**). A 5248x1664 master cannot be one generation. Practical routes:
1. **Plate route:** generate overlapping 1536x1152 plates guided by the layout prompt, then assemble and paint over them (human or tool) to fix seams, scale and lighting. Estimated plates: 8 to 10 for the ground master plus retries. Risk: the exact problem the director sees now (style drift between plates). Estimated about 25 to 40 credits for the master, **estimate only, retry factor unmeasured** (V1 retry factor was 1.1, Stage A 1.0 but those were single assets).
2. **Hybrid route:** painted master only for hub, bank and bridge surroundings; forest edge as tile family. Cheaper, but reintroduces a visible join.
3. **Human painter route:** outsourced digital painter using the paint guide. Cost and schedule TBD, quotes needed; strongest on cohesion.
Sprites that must be separate (Tamer Center rebuilt at the right angle, trees, rails, lantern posts, signs, Tamer, NPCs) are additional new art regardless of route: **the painted master alone does not fix the Tamer mismatch**.
Painting the full 96x64 region this way is not recommended before VS-1 is proven: about 24x the slice at the same density, and every DES change forces repainting.

## 8. Comparison: current tile-based vs painted master (design argument)
| Aspect | Current tile system (fig. 01) | Painted master (proposed) |
|---|---|---|
| Transitions | Procedural feather of repeated textures; visible edge noise and repeated stones | Painted by hand/tool in context; real shorelines, worn paths, grass breaking into stone |
| Composition | Set by material class per cell; hub = one material, no focal rhythm | Composed as a picture: focal points, leading lines, light pools, rest areas |
| Repetition | Seamless families repeat every 4 to 8 tiles (visible) | No tiling; unique everywhere |
| Lighting/perspective | Per-asset, mixed | One light, one angle painted together |
| Memory / download | Very small (about 3 MB) | About 9 MB compressed for the slice; much larger if scaled up |
| Change cost | Edit map, rebuild in seconds | Repaint the affected area |
| Content scaling | Cheap to whole 96x64 map | Expensive; keep for key hubs |
| Risk | Looks generic and assembled (director's finding) | Master coherence, plate drift, collision readability, cost |
| Player/NPC match | Needs new art | **Still needs new art** |

## 9. Recommended gated path (nothing authorised)
- **Gate 0 (zero credit, can start on approval):** build the paint guide at 128 px/tile with the DES overlay, the readability-check script and a chunk slicer/loader mock, so any master can be tested the day it exists.
- **Gate 1 (paid, small):** one **hub test chunk**: 16x13 tiles (about 2048x1664 at 128 px/tile) containing the plaza, a road, forest edge and the Tamer Center position, produced by route 1 or 3. Estimated 6 to 10 credits for route 1 (estimate). Success criteria: coherent at gameplay scale, Tamer Center and a character look right on top (using a stand-in sprite), collision readable, no repetition visible.
- **Gate 2:** decide go or no-go for the rest of the slice only after you review the test in a runnable view.
- Meanwhile Tamer and Tamer Center sprites are separate priority-one art items under either approach.

## 10. Not done
No generation, no painted proof, no ENG request, no change to `client/assets`, `client/data` or DES files. Figures are baseline and guide only.
