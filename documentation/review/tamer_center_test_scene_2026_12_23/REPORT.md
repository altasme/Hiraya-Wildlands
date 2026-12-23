# Tamer Center test scene running in Godot (ENG, R-ART-063, D-ENG-079, H-ENG-0101)

What this is: ART's approved Tamer Center layers and the approved front-facing lamps, on ART's E1 ground, with the animated Tamer, **running in the Godot Web export** (not a Pillow composite). Screenshots in this folder were taken from the export in Chromium (software GL, 1280x720), `dev_*` = from my build directory; the ZIP build is verified separately below. Open it with `?scene=town_test` (ZIP: `http://127.0.0.1:18080/?scene=town_test`); no account or server is needed. Keys: arrows/WASD walk, C collision overlay, O roof layer on/off, H hide text.

## ART's 7-point acceptance checklist (honest result)
| # | Check | Result |
|---|---|---|
| 1 | Layer stack and Y-sort | **Shown.** Layers drawn in ART's order: ground, flank + side fringe + shadow decals, additive glow, y-sorted {base, fringe, lamps, Tamer}, overhead. Tamer stands in front of the stairs and planters at the door (`dev_a_at_door`), behind the building when north of it (`dev_b_behind_x45`), and the roof band draws over the Tamer on row 41 (`dev_c_row41_over_on` vs `_over_off`). Not captured as video (screenshots only). |
| 2 | Scale (Tamer vs door and planters) | **Shown, for ART to judge.** Draw scale 0.6395 per ART; Tamer sheet is the existing placeholder at 1.0. The Tamer reads about 0.8 of the door height in `dev_a_at_door`. |
| 3 | Collision and entrance alignment | **Partly.** The building body blocks (92 tiles, DES's draft cover, letter C) and its lower edge matches the painted foundation line (`dev_a_collision`). **Entrance offset visible:** the DES entrance (46,50) is green; the painted door centre (blue dot) is about 0.6 tile west of its centre line, the register's AD-19 offset; DES moving it to (45,50) fixes it. Row 41 is walkable on the draft map but the painted roof starts at y 41.3, so the Tamer can stand 0.7 tile inside the roof silhouette (feet hidden); DES decision: block row 41 under the roof or keep it (it reads as walking behind). Collision here is a client-side copy of DES's DRAFT cover (not applied, not on the server). |
| 4 | Paving reaches the foundation, no plinth, thin organic kerbs | **Shown** (apron x37-53, y48-55 from R-ART-064 b). Kerbs are the thinned overlay at 0.45 with a noise edge warp (ported into a shader). The odd paving stubs south of the apron come from DES's draft tile letters (`.`/`=`), not from the ground technique: ART and DES to settle the letters. |
| 5 | Shadows and glow, not clipped | **Shown.** Shadow strip and flank/side fringe are visible at the foundation and flanks; the glow is an additive layer under the base. Whether the strength is right is ART's call. |
| 6 | Lamps are `dt_lamp_graded` derivatives, unmirrored | **Yes.** `town_lamp__on` at tiles (39.0, 52.6) and (52.3, 52.7), 3.0 tiles tall (ART's estimate; tunable constant `LAMP_TILES_TALL`). |
| 7 | Frame time and texture memory | **Software GL only:** 76-102 ms per frame (10-13 fps) at 1280x720 with the scene as a full-window ground shader; Godot reports 83 MB texture memory and 14 draw calls (157 with the collision overlay). A real GPU is unmeasured; the ground shader is the cost to watch on weak devices. The web `index.pck` grew from 24.4 MB to 28.1 MB raw with ART's staged layers plus the ground kit (about +3.7 MB). |

## How it is built (small and reusable for the next buildings)
- `client/src/world/town_test.gd`: the scene; layer offsets and lamp positions are constants taken from `documentation/art/town/phase_a/integration_offsets.json` and the standard; a building = base + decals + fringe + overhead drawn at its sort origin (the next building adds a row to the same table).
- `client/src/world/town_ground.gdshader`: grass A/B blend, paving through ART's 47-case road mask and kerb atlases, organic edge warp; the autotile case per cell is computed in GDScript (port of ART's `case_of`) and tested for all 256 neighbourhoods against the 47-case index.
- Ground kit staged as `client/assets/world/town/ground/town_ground__*.png` (converted to 8-bit RGBA; pixels unchanged; licence row added), data copied to `client/data/town_*` (map and cover are DES DRAFT files, test scene only).
- `world_art.gd` gained three small public methods so the test scene reuses the same animated Tamer. `boot.gd` routes `?scene=town_test` (web) or `-- --town-test` (desktop) to the scene before any login.

## Not done / not claimed
Not the game world: the real map, server collision and encounters are untouched and the hub ZIP baseline is unchanged. Tufts, leaf litter and other scatter decals from ART's Pillow render are not ported. No video capture; no day/night lamp states; sign text unwritten; no trees or props drawn. Real-GPU, Windows and Redmi 14C performance unmeasured. Collision is a DRAFT copy. Painted pieces beyond the Tamer Center are not integrated.

## Tests
GdUnit full run 219 cases, 0 failures (4 new: all 256 autotile neighbourhoods map into the 47-case index, building body blocks and entrance/apron are walkable, apron paved, scene draws and walks). Server suite and the hub browser journey are unchanged (no server or world code touched).
