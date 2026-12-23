# Building Integration Standard v1 (ART, PROPOSED standard, director review pending)

Status: **produced and composited offline (Pillow), NOT yet tested in Godot.** Zero credits. Applies to every town building; the Tamer Center is the first proof. Architecture and palette are untouched: only the grounding layers around the approved Phase A base are new.

## Why the building read as pasted
1. The paving stopped short of the foundation and a kerbed grass rectangle sat under the planters (a diorama plinth).
2. No ambient occlusion or cast shadow under the base, no light from the windows on the ground.
3. Stair foot and planter feet ended in flat cut lines.

## Layer stack, back to front (one sort origin per building = base bottom centre)
| # | Layer | File pattern | Sorted | Note |
|---|---|---|---|---|
| 1 | Ground (E1 paving, grass) | tilemap | below everything | Paving runs to the foundation line. **No kerb and no grass pocket under a building apron.** Kerbs only where paving meets a lawn away from the building. |
| 2 | Flank AO | `<b>__flank.png` | ground decal | soft halo on the lawn beside side walls, fades upward |
| 3 | Shadow | `<b>__shadow.png` | ground decal | AO hugging the foundation plus soft cast shadow to the lower right (key light upper left) |
| 4 | Glow | `<b>__glow.png` | ground decal, additive-style warm | window and doorway light pools on the apron |
| 5 | Base | `<b>__base_graded.png` | Y-sort by base bottom | foundation grade (darkened lowest 0.4 tile, cool ground bounce) |
| 6 | Fringe | `<b>__fringe.png` | Y-sort just after base | paving lapping over the stair foot (above the foundation line only, feathered), tufts and leaf litter over planter and fence feet |
| 7 | Characters and props | | Y-sort by feet | props get a blurred contact shadow, padded so it never clips |
| 8 | Overhead | `<b>__over.png` | above characters | top 0.5 tile only (canopy, roof edge) |
Offsets of layers 2 to 6 relative to the base top-left are in `phase_a/integration_offsets.json`. Tool: `source/e1_ground_road/building_integration.py` (`grade_base`, `shadow_decal`, `glow_decal`, `fringe_layer`, `flank_decal`); the per-building input is only its segment list (`steps`, `planter`, `fence`, `wall` spans along x).

## Rules for every building
- Apron paving reaches the foundation; door-facing tiles are paving (the entrance is part of the plaza).
- A building has a base, shadow and fringe set even when it has no planters; `wall` segments get the tuft-and-litter fringe only.
- Tuft spacing is deliberately irregular (gaps and clumps), never a continuous hedge.
- Contact shadows of props must be padded before blur (the first test clipped to a rectangle).
- Costs: 4 extra images per building (about 5 to 8 percent extra texture memory on the building set, ESTIMATE); ENG to measure.

## Godot test scene spec for ENG (R-ART-063; ART cannot build or import in Godot here)
Scene `town_test` on the E1 ground: 1) ground TileMap; 2) three ground decal Sprite2Ds below the Y-sort node (`__flank`, `__sidefringe`, `__shadow`) and one `__glow` with additive or screen blend; 3) Y-sort node holding `__base_graded` (sort origin = bottom centre of the base, (45.5, 50.0) tiles), `__fringe` (sort origin base + 1 px), lamps `town_lamp__on` (never mirrored) at tiles (39.0,52.6) and (52.3,52.7), the player; 4) `__over` above the Y-sort node. Draw scale 0.6395 for 64 logical px per tile. Offsets: `phase_a/integration_offsets.json`. Collision comes from the server cover, not the art.

## ENG acceptance checklist (director order 2026-12-23: show it running in Godot, not a composite)
Assets are now in `client/assets/world/town/` (validate_assets: 0 errors); ENG creates the `.import` files and the scene.
Layer files (px; every offset is the layer's top-left relative to the base top-left, in sprite px; draw scale 0.6395 for 64 logical px per tile):
| Layer | File | Size | Offset |
|---|---|---|---|
| flank AO | `town_tamer_center__flank` | 1491x871 | (-60, 0) |
| side fringe | `town_tamer_center__sidefringe` | 1491x871 | (-60, 0) |
| shadow | `town_tamer_center__shadow` | 1551x190 | (-90, 771) |
| glow (additive or screen) | `town_tamer_center__glow` | 1551x140 | (-90, 846) |
| base | `town_tamer_center__base_graded` | 1371x871 | (0, 0), sort origin bottom centre (685.5, 871) = tile (45.5, 50.0) |
| fringe | `town_tamer_center__fringe` | 1371x90 | (0, 816), sorts just after the base |
| overhead | `town_tamer_center__over` | 1371x871 (only the top 50 px band is opaque; ENG may trim) | (0, 0), above characters |
Base top-left tile (38.65, 41.3). Lamps: `town_lamp__on` (215x594, base centre x=61, bottom y=591), drawn about 3.0 tiles tall (ESTIMATE from the preview, ENG may tune against the Tamer), never mirrored, at tiles (39.0, 52.6) and (52.3, 52.7), sort origin at the base; `__off` and `__bright` for day and night states.
The scene passes review when ALL of these are shown in a running Godot build (screenshot at 17x9, plus a short capture of walking behind, in front of and past the building):
1. Layer stack and Y-sort correct: the Tamer walks in front of the planters and stairs, behind the overhead band when north of the door line.
2. Scale: Tamer to door and planters matches the Pillow reference.
3. Collision from the server cover blocks the building body and leaves the apron and stairs approach walkable; the entrance tile aligns with the door (DES AD-19: entrance at (45,50) is pending; if still (46,50) report the 1-tile offset in the screenshot).
4. Paving reaches the foundation, no grass plinth, kerbs thin with organic edges.
5. Shadows and glow visible and not clipped to rectangles.
6. Both lamps are `dt_lamp_graded` derivatives, unmirrored.
7. Frame time and texture memory of the 12 layers noted (about 2.2 MB PNG).
If anything prevents the intended result, ENG returns a proposed alternative that preserves the visual intent; nothing is silently simplified or removed.

## ART review of ENG's running Godot scene (2026-12-23, evidence `documentation/review/tamer_center_test_scene_2026_12_23/`)
Reviewed: 9 walking stills, the door and 17x9 shots, the report. **Verdict: PASS with corrections.** Seen in Godot, not in Pillow: layer stack and Y-sort, additive glow, shadow, flank and side fringe, thin organic kerbs, paving to the foundation, no plinth, the Tamer in front of the stairs and behind the building, approved lamps unmirrored. Lamp height 3.0 tiles is FINAL (approved by ART; the constant stays).
Visual corrections issued (zero credit, ART staged the assets): (1) tufts, leaf litter and flowers are missing, so the ground reads flat: use the 46 `world/town/decals/` sprites with the scatter rules below; (2) lamps have no contact shadow: `town_lamp__shadow.png` (ground decal, offset (-4,-4) from the lamp base centre, drawn under the lamp); (3) the Tamer Center sign: `town_tamer_center__sign.png` (458x68 incl. 4 px pad), top-left at sprite px (443, 541), drawn right after the base; (4) the paving stubs south of the apron come from the old DES draft letters and must be re-checked on the canonical v2 map (`design/world/tilemap/region_ph_01_tilemap_v2.txt`, identical to ART's map) before ART judges them; (5) row 41 under the painted roof: ART asks DES to block it (the Tamer must not stand inside the roof art); (6) the ground shader at 76-102 ms/frame in software GL is unmeasured on a real GPU: measure on a real GPU and a Redmi 14C first; if too slow ART accepts pre-baked ground chunks per zone as an alternative.
Open ART items: entrance now (45,50) in the data DES applied; re-review on the real map.
Scatter rules (T = tile width in px at the draw density; sizes are widths): flowers 0.42T and clover 0.40T in loose patches on open grass (min spacing about 2.5T within a class, never within 1.4T of paving or a prop footprint, never in a walk lane centre); grass tufts 0.30T on open grass; stones 0.19T on earth paths only; leaves 0.30T, twigs 0.42T and moss 0.34T on forest floor only; kerb tufts 0.26T on the grass side of paving edges at irregular spacing. Seeded, data-driven, no decals under building footprints or on plaza paving.

## Evidence
`integration/before_17x9.png` and `after_17x9.png` (gameplay view), `before_wide.png` and `after_wide.png`. Same ground, same sprite, same Tamer placeholder and lamps. Pillow composites, not Godot.

## What is not solved (honest limits)
- Flanks: soft shadow plus tufts and litter now grow against the side walls (`__sidefringe`), but there is no painted side-wall base; a hand-painted flank would need credits (not requested). The rear is hidden by the building itself.
- Road kerbs (tuned, zero credit): paving edges are displaced by low-frequency noise and the kerb overlay is thinned to 45 percent, so lanes read as worn roads, not channels. This tuning lives in `town_integration_test.py` (`KERB`, edge warp) and still has to be ported to the Godot tile pipeline by ENG.
- Shadow direction is a fixed upper-left light in a front-facing painting; no day-night variation.
- The "TAMER CENTER" sign text is still unwritten.
