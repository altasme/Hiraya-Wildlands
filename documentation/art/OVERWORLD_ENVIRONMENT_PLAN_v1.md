# VS-1 playable overworld environment: layout, asset breakdown, sample, stages (ART, 2026-12-22, H-ART-0121)

Status: PROPOSED. Director authorisation (D-ART-072): begin the playable VS-1 overworld environment art; begin with layout, asset breakdown and a representative sample; **submit stages and credit estimate before spending**; the 153 credits stay protected until each stage is authorised. This supersedes the production hold of D-ART-071 for environment art only (NPC sprites, card art, magenta cleanup, player layers stay held). **0 credits spent; nothing in `client/` changed.**

## 1. Layout (geographic reference = DES PS-3, read-only)
Source: `documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt` (96 x 64 tiles; conditionally director-approved, D-DES-064). ART changes none of it. The five invariants (96x64, spawn (48,51), hub x40-55 y46-58; forest and river walkable shares and connectivity; 7x3 bridge as the only crossing with water to the south edge; the six NPC/POI reachability rules; 3-tile roads with no obstacle adjacent, Tamer Center x44-47 y47-49, entrance (46,50)) are inputs to the art, not things it edits. Art covers the ground classes and collision letters exactly; painted props sit on `T` positions and may be redrawn only within DES's rule (collision shapes and walkable shares kept).
Sheet: `documentation/art/overworld/overworld_layout_sheet_v1.png` (ground class per tile, habitat boxes, landmarks, NPC/POI markers, grid). Counts read from the map (`overworld_map_counts_v1.json`), not estimated:
| Ground class | Tiles | Note |
|---|---|---|
| forest | 1,068 | includes tiles under tree clusters |
| river-zone ground (bank) | 597 | |
| hub plaza | 728 | no encounters |
| cave floor | 429 | |
| road (3 wide) | 274 | |
| water | 333 | three bodies: river, lake, southern run |
| footbridge deck | 20 | 7x3 less the Angler tile counted on another class |
| rock mass | 2,695 | only 739 lie within 3 tiles of any play tile; the rest is never seen as detail |
Tree/boulder clusters: forest 26 (312 tiles), river 6 (70 tiles), cave 0. Class boundaries to blend (4-neighbour edges): forest|road 76, forest|hub 36, forest|rock 104, hub|road 91, riverground|water 104, riverground|road 52, hub|riverground 51, cave|rock 106, hub|rock 58, riverground|rock 58, plus 8 minor pairs (`overworld_map_counts_v1.json`).

## 2. Asset breakdown (PROPOSED sizes; tile 64 px)
Method decision that saves credits: **ground families are generated once as seamless 512 x 512 tiles (8 x 8 game tiles) and cut into 64 px tiles; boundaries between classes (about 800 edge tiles) are produced programmatically (mask blend with a noise edge, 0 credits)**, not generated. Props are single transparent sprites placed by a script from the map's `T` clusters with a seeded RNG (stable positions).
| Group | Images to generate | Items | Size (PROPOSED) |
|---|---|---|---|
| Forest | 8 | ground A, ground B, tree A, B, C, bush, rock, log/flower decal sheet | ground 512x512; trees about 192x224; props 64-128 px |
| Hub and road | 6 | road tile, plaza tile, Tamer Center exterior, signpost, 2 hub props | Tamer Center up to 512x384 (envelope only; footprint 256x192, roof taper per D-DES-062) |
| Cave Gate and cliff | 3 | gate closed, gate open, rock-mass/cliff tile | gate 384x128 footprint (6 tiles x 2), painted up to 384x256 |
| River | 7 | water, shallow edge, bank ground, reeds, rock, footbridge, Eel Pool | footbridge 448x192 (7x3 tiles) |
| Cave | 6 | floor, wall edge, stalagmite A and B, crystals, Glimmer Hollow | landmark about 256x256 [DES: restrained, no shrines or symbols] |
Total **30 images**. Not included: NPC sprites (held), backdrops for river and cave (later, 1 to 2 images), card art, VFX. Engine-side (ENG): TileMapLayer/Y-sort, collision from the map letters, scene integration.

## 3. Representative sample (0 credits; a technical sample, NOT painted art)
`documentation/art/overworld/`: `ow_sample_ground_atlas_v1.png` (8 families x 4 variants, 64 px, 512 x 256), `ow_sample_tree_forest_a_v1.png` (192 x 224, anchor at the trunk base), `ow_sample_manifest_v1.json` (tile size, atlas index, y-sort anchor, collision footprint), `ow_sample_hub_crop_v1.png` (real map crop x30-55, y40-54 rendered from the atlas, with a placeholder Tamer Center shape).
What it proves: the data path (map letters to ground families to atlas tiles, props y-sorted from cluster positions, 64 px grid) and a **seam test** (wrap-around edge step over interior step: 0.74 to 1.12, seamless is about 1.0; the first version was 3.7 and visibly gridded, which is why the test is in the production gate). What it does not prove: the painted look, scale consistency with the approved Beasts, 112 px Tamer readability, browser performance. Painted production must pass the same seam test; if a generated tile fails, a programmatic offset-and-blend fix is tried first (0 credits) before a regeneration (1 credit).
The first painted sample is stage O1.

## 4. Production stages and credit estimate (PROPOSED; nothing authorised)
Rates: 1 credit per image measured; yield per image unmeasured, retry factors 1.14 / 1.43 / 1.86 (assumptions). Each stage needs your authorisation before credits are spent; O1 replaces the assumed factors with a measured yield.
| Stage | Contents | Images | Credits (min / expected / max) | Cumulative |
|---|---|---|---|---|
| O1 representative painted sample | forest ground A, road tile, tree A, Tamer Center exterior, Cave Gate closed | 5 | 6 / 8 / 10 | 6 / 8 / 10 |
| O2 forest complete | ground B, tree B, tree C, bush, rock, decal sheet | 6 | 7 / 9 / 12 | 13 / 17 / 22 |
| O3 hub, gate, cliff | plaza tile, 2 props, signpost, gate open, cliff/rock-mass tile | 6 | 7 / 9 / 12 | 20 / 26 / 34 |
| O4 river | water, shallow edge, bank ground, reeds, rock, footbridge, Eel Pool | 7 | 8 / 11 / 14 | 28 / 37 / 48 |
| O5 cave | floor, wall edge, 2 stalagmites, crystals, Glimmer Hollow | 6 | 7 / 9 / 12 | 35 / 46 / 60 |
Full environment kit: **35 / 46 / 60 credits of 153** (about 107 left expected, 93 at the max). This is a minimum kit with one or two variants per family; more variety is an optional later stage. Not in these numbers: NPC sprites, backdrops, card art, player layers.
Order follows your priority (habitats, region tiles, landmarks) and is also the order ENG needs to see the world in the browser: forest and hub first.

## 5. Browser and Godot rules (PROPOSED; ENG to confirm, R-ART-041)
Ground atlas 512 px per family (1.4 MB RAM each with mips, 8 families about 11 MB); props small; one atlas per habitat so only the active habitat's art is resident. First-load world art target under about 3 MB, rest lazy (section 10 of `BROWSER_PRODUCTION_PLAN_v1.md`). Filter and mipmap choice follow ENG's answer; ground and sprites default to no mipmaps. Existing approved assets reused: Beast art, VFX textures, forest backdrop (Tier 0, not yet placed by ENG).
ENG's current `world_scene.gd` draws coloured rectangles with a viewport-derived tile size (fallback 56 px), so the 64 px tile and the TileMap approach need ENG's decision.

## 6. Requests
- **R-ART-041 (ENG):** tile size (64 proposed vs your 56/viewport-derived), TileMapLayer or per-tile draw, atlas/texture formats and import settings (filter, mipmaps, compression), y-sort/z-order for props and the Tamer Center roof (taper rule), collision from map letters, per-habitat loading, and who builds the ground-class to tile mapping (ART can supply a script and a JSON). Staging deployment: say when a build can show an art swap.
- **R-ART-042 (DES):** confirm the Cave Gate footprint (6 tiles x 1 as in the map, art up to 384 x 256), that the cave has no tree/boulder clusters (all rock), signposts optional (OPEN-6), and the Glimmer Hollow restraint rule for the landmark.

## 7. Not done
No painted environment asset exists. No credits spent (153 left). No ENG answer. No browser run. No Beast-consistency or 112 px check (needs painted assets and a device). NPCs, card art, magenta cleanup and player layers remain held. VS-1 is not complete.

## 8. Decision requested
Authorise stage O1 (5 images, expected 8 credits, cap 10, then stop and report yield), or change it.

## 9. Placeholder world delivered (director: "generate the playable world in placeholders", D-ART-073)
0 credits, procedural, all PH_. The whole VS-1 region (96 x 64) is now dressed from DES's tile map: `client/assets/world/placeholder/` (terrain atlas, 161-tile transition overlay atlas, 37-prop atlas with 897 placements, Tamer Center 448 x 384 with the DES roof taper, Cave Gate closed/open, footbridge, Eel Pool, Glimmer Hollow (restrained), four NPCs, Warden, player stand-in), the art layer data `documentation/art/overworld/placeholder_world/world_ph__art_layer_v1.json` (ground and overlay index per cell, props, landmarks, characters, ambient zones) and review renders composed only from those files. Total 1.2 MB on disk, about 11 MB RAM uncompressed with mips, so the whole region fits a browser budget. Water has a 4-frame seamless loop. Collision stays DES's map; the art adds none. Painted assets later replace the images keeping ids, sizes and anchors. Not integrated: ENG decides how the world scene reads the layer (R-ART-043).
