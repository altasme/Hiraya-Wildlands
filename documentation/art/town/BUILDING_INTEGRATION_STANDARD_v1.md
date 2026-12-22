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

## Evidence
`integration/before_17x9.png` and `after_17x9.png` (gameplay view), `before_wide.png` and `after_wide.png`. Same ground, same sprite, same Tamer placeholder and lamps. Pillow composites, not Godot.

## What is not solved (honest limits)
- Rear and wing flanks still meet the lawn with only a faint AO halo; the sprite is front-facing, so there is no painted side-wall base. A hand-painted flank would need credits (not requested).
- The lane kerbs from the E1 autotile still frame the lawn around the Tamer Center like a maze of channels in the wide view. That is a ground-art tuning of E1 (zero credit, separate task) and a DES lane layout matter.
- Shadow direction is a fixed upper-left light in a front-facing painting; no day-night variation.
- The "TAMER CENTER" sign text is still unwritten.
