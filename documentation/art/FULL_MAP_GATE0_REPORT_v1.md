# Full-Map Painted Overworld — Gate 0 Report v1 (ART, 2026-12-22, H-ART-0146)

Status: Gate 0 executed (director authorisation, `FULL_MAP_PAINTED_PROPOSAL_v1.md`). 0 credits, no generation, no production art, nothing changed in `client/`, DES files or Stage A sources. Gate 1 is **not** started. Handoff drafts untouched. Everything below is technical preparation; the stand-in master is **not** a preview of a painted look.
Folder: `documentation/art/overworld/full_map_gate0/` (`scripts/` + `out/`). Companion: `FULL_MAP_PRODUCTION_ROUTES_AND_GATE1_v1.md`.

## 1. Paint guide and rule overlays (tasks 1, 2)
`scripts/build_guide.py` reads the DES tilemap text (collision, walkability, entrance, spawn, footprint) and `data/regions/region_ph_01.json` (encounter rectangles) read-only and writes, at **128 px per tile, 5248x1664 px (41x13 tiles, x34–74, y42–54)**:
- `out/guide_01_blockout_clean_128ppt.png` (painter underlay, flat material colours), `guide_02_..._grid_labelled` (tile grid, coordinates, thick lines every 8 tiles), `guide_03_combined_rules_128ppt.png` (all rules together).
- Overlays (RGBA): `overlay_collision.png` (red = blocked `# T ~ C G`), `overlay_walkable.png` (green, cyan = footbridge), `overlay_encounter_zones.png` (orange dense forest, blue river/lake), `overlay_entrances_footprint_rules.png` (entrance (46,50), spawn (48,51), Angler, signs, Tamer Center 4x3 footprint, eave allowance, the D-DES-062 no-opaque-art road lanes x47–49 y<=46, habitat rectangle outlines).
- Single-channel masks (0/255) for tools and shaders: blocked, walkable, water, bridge, encounter_dense_forest, encounter_river_lake, no_opaque_art_road_lanes.
- `out/slice_rules.json`: per-tile class, blocked flag and habitat for the 533 tiles (109 blocked, 424 walkable).
Authority: the DES map letters. Encounter rectangles come from the **ENG placeholder layout** (D-ENG-027, "DES may replace every rectangle"); if DES replaces them, re-run the script. Observation: the river/lake habitat rectangles leave a gap at x66–72 on the bridge rows (y44–46), so the footbridge itself has no encounters in the current data; I did not change or interpret this, it is a DES/ENG data point to confirm.
Limit: tile-resolution blockout only. Painters round shapes; the check in §2 tests whether the painted result still reads correctly.

## 2. Readability checker (task 3)
`scripts/readability_check.py MASTER.png OUT_PREFIX` compares a painted master against the DES rules at tile level (thresholds PROPOSED, in the script):
- C1 luma bands per material (guide v2 §4.3, **0–100 scale of displayed sRGB, same formula as the Stage A cut script**), C2 walkable/blocked boundary visibility, C3 false obstacle (edge energy on walkable ground), C4 bridge vs water, C5 entrance/spawn legibility, C6 tile looks like the wrong side, C7 class outlier (e.g. water painted like road).
- Outputs a JSON report, a flag map PNG and a PASS/FAIL line.
Runs on 3 inputs (`out/check_*`):
| Input | Result | Meaning |
|---|---|---|
| **Stand-in master** (current tile-renderer slice upscaled 2x, Stage A look) | FAIL: bands failed for open ground (mean 65.8 vs 52–58, 75 of 103 tiles out), shallow water (58.5 vs 42–48), deep water (57.6 vs 18–28), blocked ground (53.3 vs 30–40); 10 boundary pairs too similar; 27 false-obstacle and 27 wrong-side tiles (mostly tree and prop sprites overlapping walkable cells); 5 class outliers | Honest finding: the Stage A scene is inside the proposed bands only for road (63.4) and hub ground (67.8, accepted against the union of path and open bands because the hub class could be paving or grass). Water is the largest miss (placeholder blue, never graded). Bands remain PROPOSED, and the Stage A report earlier only measured ground families. |
| **Sabotaged copy** (4 planted faults) | all 4 planted faults detected as new flags against the stand-in: clutter on 3 hub tiles (C3, edge 18 vs median 1.0), bridge deck painted as water (C4 and C7), a blocked tree tile painted as paving (C6), a water tile painted like road (C7). Several baseline flags remain, so detection was judged by new flags only | Proves the checker catches the fault types, on synthetic faults only. |
| **Blockout guide** itself | flat colours fail bands as expected | Not a painted master; shows the tool does not crash on non-photo input. |
Limits: a technical aid. It cannot judge beauty or style, bands are unvalidated proposals, tile averaging can hide small errors (a walkable gap one tile wide in a dense bush), and it does not model sprites standing in front. Final judgement is the director's, in game.

## 3. Chunk slicer, loader mock and continuity demonstration (tasks 4, 5)
- `scripts/chunker.py slice` cuts ONE master into chunks of 8x8 tiles (1024 px; a trailing remainder under 4 tiles is merged): 41x13 tiles → **10 chunks (5 columns x 2 rows)**, sizes 1024x1024, 1152x1024, 1024x640, 1152x640. Each chunk PNG carries a **4 px gutter of real neighbour pixels**; `out/draft_chunk_manifest.json` is a DRAFT of the art-layer JSON v2 chunk block (not sent to ENG).
- `chunker.py verify` is a pure-Python reference loader: draws a 17x9-tile view (2176x1152 px) only from chunks that touch it, with an LRU cache and prefetch ring. **112 views across the whole slice, 0 not pixel-identical to a direct crop of the master**; every view spans several chunks (a gameplay view touches up to 6 of the 10).
- Cache policy simulation along the real route (spawn → east road → bridge), 24 steps: cap 6 without prefetch = 10 loads; cap 6 with a prefetch ring = 236 loads (thrash); cap 8 + ring = 85; **cap 10 + ring = 10 loads, 26.7 MB (uncompressed) loaded**. Lesson: a prefetch ring needs a cache larger than view-touching plus ring. For this slice, keeping all 10 chunks resident is simplest (35.5 MB RGB8 uncompressed).
- **Godot mock** (`scripts/chunk_loader_mock.gd`, run in a scratch project, not in `client/`): draws the same camera three ways at the real fractional scale 0.882 (1920/(17x128)): one big texture, chunks with gutter, chunks without gutter. Results (`out/godot_chunk_render_diff.json`): **gutter + `clip_uv=false`: max difference 1/255 in all 7 cameras, 0 pixels above 2**; **no gutter (Godot default clip_uv): max difference up to 33, up to 786 px above 2, 178 above 8** — visible seam lines (`out/seam_diff_no_gutter_x8.png`, amplified x8). Finding for ENG: chunk drawing in Godot needs gutters **and** `clip_uv=false` (draw_texture_rect_region default clamps UV and creates seams).
- **GPU compression measured** by importing the chunks in a scratch Godot 4.8 project (VRAM Compressed, no mipmaps): the 10 chunks come to about **4.3 MB total for ETC2 (Android) and the same for S3TC (desktop/web)**, 0.53 MB per 1024x1024 chunk (RGB, opaque). With mipmaps about +33%. Visual quality of compressed painted gradients was **not** assessed; to verify on device.
- Not measured: real device texture limits, frame time, web export behaviour. Redmi 14C class GPUs are expected to support at least 4096 px textures [VERIFY]; 1024-class chunks keep a wide margin. Web: Godot Web exports use S3TC/ETC2 imports depending on browser support; to be tested by ENG.
Heavy artefacts (stand-in master, chunk PNGs) are regenerable and intentionally not committed.

## 4. Technical requirements for a painted master (to be agreed before any production)
1. Master 5248x1664 px (128 px/tile), sRGB, opaque, produced as **one coherent image on the DES grid**; delivered as layered source (ground / transitions / details / occluder candidates) plus flattened PNG.
2. Light from upper left, one camera pitch, scale table from the correction proposal, luma bands per style guide §4.3 (still PROPOSED), no baked characters, no baked shadows of sprites.
3. Painted silhouettes respect the guide overlays; the checker passes with zero C2–C7 flags (bands may be re-calibrated by the director).
4. Occluders (canopies, bridge rails, posts) delivered as separate transparent sprites registered to the master pixel grid.
5. Water: static painted plus `mask_water` for animation; Tamer Center, Tamer, NPCs, Beasts stay sprites.
6. Import: chunks 8x8 tiles, 4 px gutter, VRAM compressed, no filter bleed; tile renderer stays selectable as fallback.

## 5. Risks and limitations (Gate 0 scope)
- The checker and the loader are validated on a **stand-in**, not on painted art; thresholds may need recalibration.
- Pixel-identity was shown at integer pixel cameras in Python and at fractional scale in Godot (max diff 1). Camera smoothing and device scaling are untested.
- 128 px/tile at 1080p shows about 113 px per tile on screen (about 0.88 scale); 2340x1080 phone stretch policy is ENG's decision and is not yet defined.
- Encounter data comes from an ENG placeholder layout that DES may replace.
- Repainting is required when DES changes the slice map.

## 6. Not done
No Gate 1, no painted proof, no generation, no ENG request, no change to `client/`, DES files or Stage A sources. No device or web build test.
