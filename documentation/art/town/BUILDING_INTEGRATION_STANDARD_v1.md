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

## Evidence
`integration/before_17x9.png` and `after_17x9.png` (gameplay view), `before_wide.png` and `after_wide.png`. Same ground, same sprite, same Tamer placeholder and lamps. Pillow composites, not Godot.

## What is not solved (honest limits)
- Flanks: soft shadow plus tufts and litter now grow against the side walls (`__sidefringe`), but there is no painted side-wall base; a hand-painted flank would need credits (not requested). The rear is hidden by the building itself.
- Road kerbs (tuned, zero credit): paving edges are displaced by low-frequency noise and the kerb overlay is thinned to 45 percent, so lanes read as worn roads, not channels. This tuning lives in `town_integration_test.py` (`KERB`, edge warp) and still has to be ported to the Godot tile pipeline by ENG.
- Shadow direction is a fixed upper-left light in a front-facing painting; no day-night variation.
- The "TAMER CENTER" sign text is still unwritten.
