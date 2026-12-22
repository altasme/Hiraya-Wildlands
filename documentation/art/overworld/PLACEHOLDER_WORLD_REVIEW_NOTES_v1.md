# Placeholder world and Tamer: subagent review notes (ART, 2026-12-22, H-ART-0125)

Method (director asked to try Claude-Code-Game-Studios, MIT licence, https://github.com/Donchitos/Claude-Code-Game-Studios): its `art-director` and `technical-artist` role files were used as **role prompts only** for two read-only subagents. Its hooks and settings were not installed; the clone is outside the project. The reports are **advisory model output**, not director decisions; every item below says what ART did with it. No credits, no images, no ENG/DES file touched.

## A. Technical-artist audit (Godot Web)
| Finding | ART action |
|---|---|
| HIGH: atlas cells had no gutter, linear filter plus fractional scale or sub-pixel scroll bleeds neighbours (terrain edge difference mean 18/255, max 58/255) | **Generator supports a 2 px extruded gutter (`ATLAS_GUTTER_PX=2`, JSON carries `cell_pitch_px`, `margin_px`, `tile_origin`) but it is OFF by default**: ENG's reader (`world_art.gd`) already assumes pitch 64 with a 0.5 px inset, and the first gutter push (c1efcf2) briefly misaligned the atlas cells in ENG's build; reverted in H-ART-0126. ENG adopts the gutter by reading the JSON fields, then ART flips the default. |
| HIGH: keep Lossless, no VRAM compression for the overlay atlas (alpha feathering); world PNGs have no `.import` yet | Passed to ENG in R-ART-043 (ENG owns import settings). |
| MEDIUM: snap the camera to integer pixels; mipmaps off at scale 1.0 | In the JSON `conventions.camera`; ENG decides. |
| MEDIUM: one TileMapLayer for ground (6,144 cells, 32 tiles), up to 3 overlay layers (max stack 3), batch the 520 decals, y-sort only the 377 sorted props plus landmarks and NPCs, water as an animated tile | Passed to ENG in R-ART-043 (data supports it). |
| MEDIUM: Beast cards are the largest memory item, load on demand | Already in `BROWSER_PRODUCTION_PLAN_v1.md`. |
| LOW: JSON conventions unclear (overlay key x,y vs ground [row][col]; prop anchor and sort origin; overlay index to cell) | **Done:** `conventions` block and `index_to_cell` added to the layer JSON. |
| Terrain tiles self-wrap diff 3.5 to 7 of 255 per edge | Noted; the earlier seam ratio 1.0 to 1.1 is the interior-vs-edge test. Visual check with ENG's tile lattice stays open [VERIFY]. |
| No magenta in the world atlases | Confirms that the key-colour cleanup concerns only the Beast files. |
Unverified, left as [VERIFY]: browser VRAM format availability, Godot mip generation with straight alpha, Android Chrome memory ceiling, whether `shell.html` threads follow the preset.

## B. Art-director review (placeholder to painted handover)
| Finding | ART action |
|---|---|
| Painted style gap: Beasts are painterly with warm earthy palettes and gold rim light, the placeholder is flat vector; terrain should be soft and low-contrast, props and landmarks carry detail | Recorded as the **painted-stage style rule** (PROPOSED) for stages O1 to O5; no action now. |
| Keep: 64 px tile, 96 x 64 grid, anchors, collision letters, water loop, value structure (cave dark and cool, hub light and warm, forest mid green, river meadow yellow-green) | Stated in the plan's replacement rule. |
| Palette: neon cyan water, strong lime, three crystal colours; hub cream is the brightest area and competes with the Tamer and the hall | Painted-stage palette notes (PROPOSED): teal-blue water, less lime, two crystal colours with gold accents, hub value lowered. |
| Tamer identity contradictory (world crops used the yellow and purple stand-in) | **Fixed:** the world player stand-in now uses the ART placeholder kit colours (grey skin, blue outfit, dark hair). It is still not final design. |
| Tamer: head ratio about 1 : 4.5 may be small for 112 px readability, add a warm focal colour, hair silhouette, 2 to 3 hand-corrected contact key frames per direction, fix foot drift 2.3 px (down) and 1.1 px (up) first | Added to the S1 design brief as **proposals to decide at the design gate** (the placeholder proportions stay the starting point per the director). Foot drift is the first S0 fix, done with ENG's step timing. |
| Cultural and originality: generic European fantasy (oaks, cobbles, benches); hub hall leans toward a franchise "centre" building; make it Philippine-vernacular (steep hipped nipa-style roof, capiz windows, bamboo), limestone karst for the cave, no shrine, altar or religious imagery at Glimmer Hollow | Logged as **painted-stage requirements to confirm with DES** (DESIGN.md section 4; sources marked [VERIFY]). The placeholder hall and props stay placeholders. |

## C. Not done
No painted art, no ENG integration, no browser or device test. Subagent output is not evidence of device behaviour.
