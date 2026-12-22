# E1 composition revision v2 (ART, 2026-12-22, H-ART-0158, D-ART-091)

**Credits: 0 spent; no generation. E1 total stays 9 of cap 15 (6 unspent), about 116 remain overall.** Zero-credit composition and tooling only. Status: composited and rule-validated for review; not imported, not integrated, not a Godot render; final acceptance is the director's.

## Director corrections and result
| # | Correction | Result |
|---|---|---|
| 1 | bench off the medallion | the in-plaza bench is gone; two benches with a shrub form a **rest area on the grass strip south of the plaza**, facing the avenue side, outside the 1.4-tile medallion clear zone |
| 2 | reposition and thin bushes/planters | 14 props became 11; two planters frame the far (east) plaza corners; only two shrubs (one in the rest area, one softening the avenue edge); no clusters (rule R8) |
| 3 | signboard to a meaningful place | **notice board at the mouth of the earth path** (habitat entrance, beside the path not on it) and a **direction sign at the near corner of the crossroads** |
| 4 | medallion remains the focal point | plaza is clear: only the medallion and two corner planters; clear zone enforced (R2, R3) |
| 5 | recheck scale and spacing against the Tamer | the bench was 2.4 tiles wide, now 1.6 (0.85 H); planter 1.3, shrub 0.9, board 1.0 H; the scale lineup beside the Tamer is `e1_v2_scale_lineup.png` |

## What was added beyond the corrections (director asked for a standard)
`ENVIRONMENT_COMPOSITION_AND_PLACEMENT_STANDARD_v1.md`; `documentation/art/placement/placement_lib.py` (prop specs, 9 templates, validator R1 to R9, navigation check) and `prop_specs_v1.json`. Anchors are now **measured from the sprites** (lamp pole 0.21 of width off centre, sign 0.10).

## Validation results (measured)
- Layout rules R1 to R9: **all pass** (after two real violations were caught and fixed during the run: a shrub too close to a lamp, and a tree crown 4.6 tiles wide overlapping a bench and hiding part of the road end).
- Navigation (BFS on a 0.25-tile grid with the proposed footprints): 9 of 9 waypoint pairs reachable (avenue end to end, N-S road end to end, plaza entrance to medallion and far side, notice board and sign aprons, both bench aprons, Tamer spot).
- Sorting test: order by anchor y puts the Tamer behind and in front correctly for lamp, bench, board, sign and tree (`e1_v2_sorting_test.png`). This is a render-order demonstration, **not a Godot test**.
- Templates: all 7 pass on synthetic layouts after two template defects were found and fixed (building-entrance spacing; forest-path trees on the near side hiding the path).
Images in `documentation/art/overworld/e1_ground_road/`: `e1_v2_assembled_17x9_1920x1080.png`, `e1_v2_assembled_greyscale.png`, `e1_v2_nav_overlay.png`, `e1_v2_scale_lineup.png`, `e1_v2_sorting_test.png`, `e1_v2_placement_template_gallery.png`, `e1_v2_placement_validation.json`, `e1_v2_review_checks.json`.

## Defects and not done
1. Footprints, aprons and zones are **PROPOSED**; DES owns collision and footprints; no real collision tested. 2. No Godot sorting, collision or render test (ENG). 3. The greyscale image was regenerated but the numeric readability index was **not re-run** for v2. 4. The NW lamp stands beside the path mouth and its pole crosses the earth path visually (allowed by the 0.6-tile rule; the director may prefer it removed). 5. The E1 tree crowns are large (4.6 tiles) and are cut by the view edge. 6. The test layout is ART's, **not a DES map**; building entrances are validated only on a synthetic layout. 7. Prop art is still earlier non-approved sprites graded for scale; painted Tamer and NPCs absent. 8. E2 and E3 not started; no handoff-draft migration.
