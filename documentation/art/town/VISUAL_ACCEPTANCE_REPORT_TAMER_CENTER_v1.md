# Visual acceptance report: Tamer Center in Godot (ART, 2026-12-23)

Reviewer: ART (World Art Director). Evidence: ENG's running Godot web export (commit 1ad0f5f, `documentation/review/tamer_center_test_scene_2026_12_23/`: 9 walking stills, door, collision, row-41 shots, `walk_capture_1360x720.webm`) plus ART's frame extraction of the sheet and the capture (`integration/tamer_walk_*.png`). Software GL, 10-13 fps, Linux Chromium only. **Not reviewed:** the real v2 map (not yet rendered), the west lane, a real GPU, Windows, Android, a human playtest by ART. Status words kept apart: produced / imported / integrated (test scene only) / visually validated (this report) / device-verified (none).

## 1. Passed visual checks (seen running in Godot)
1. Layer stack and Y-sort: ground, flank AO, side fringe, shadow, additive glow, Y-sorted base, fringe, lamps, Tamer, overhead band. The Tamer is in front of the stairs and planters at the door and behind the building when north of it.
2. Foundation integration: paving runs to the foundation, no grass plinth, planter feet read as planted, shadow strip and glow visible and not clipped.
3. Terrain contact: thin organic kerbs (ported into a shader) read as a worn road, not channels.
4. Lamps: `dt_lamp_graded` derivatives, unmirrored, 3.0 tiles tall (FINAL); no angled lamp anywhere.
5. Scale: building to Tamer to door reads correctly (door about 1.25 Tamer heights; planters about 0.5).
6. Roof: walking on the lane north of the building, the overhead band hides the Tamer's legs and he reads as passing behind the roof. Acceptable; blocking row 41 is cleaner (R-ART-068, DES's call).

## 2. Failed or unproven visual checks
| # | Check | Result |
|---|---|---|
| F1 | Door alignment with the entrance (45,50) | **NOT PROVEN.** Scene still uses the old (46,50) entrance, 0.6 tile off. Re-check on the canonical v2 map. |
| F2 | Ground richness | **FAIL.** No tufts, litter, flowers, scatter: grass and paving read flat and repetitive. Assets staged (46 decals), ENG to place. |
| F3 | Lamp contact | **FAIL.** Lamps have no ground shadow. `town_lamp__shadow.png` staged. |
| F4 | Tamer Center sign | **OUTSTANDING.** Art delivered (`town_tamer_center__sign.png`) but not yet placed in Godot; tracked as outstanding. |
| F5 | Paving stubs south of the apron | **UNPROVEN.** They come from the old draft letters; re-judge on the canonical map. |
| F6 | West lane to forest transition | **NOT REVIEWED.** The updated layout is not running yet. |
| F7 | Performance feel | **UNPROVEN.** Ground shader 76-102 ms/frame in software GL only. |
| F8 | Walking animation | **FAIL**, see section 4. |

## 3. Corrections assigned
- **ENG (R-ART-067, R-ART-069):** place decals with the scatter rules, lamp shadows and the sign; render on the canonical v2 map and entrance (45,50); measure on a real GPU and a Redmi 14C; walk-clock fixes (section 4).
- **ART:** rebuild the Tamer walk sheet at zero credits (section 4); re-review F1, F5, F6 when ENG posts the real map.
- **DES (R-ART-068):** block or keep row 41 and say which.

## 4. Tamer walking animation review (existing placeholder sheet `world_ph__tamer_sheet.png`: 14 columns x 4 rows of 96x144; idle cols 0-5, walk cols 6-13)
Measured on the sheet (frames in `integration/tamer_walk_sheet_frames_6_to_13.png`) and seen in the capture (`tamer_walk_ingame_up_capture_frames.png`). The capture itself is software GL at about 12 fps, so cadence cannot be judged from it.
1. **Side views (rows left, right): the 8-frame walk reads as 4 frames played twice.** Columns 10-13 have exactly the same silhouette as 6-9 (0 differing alpha pixels; colour differs by about 0.3 to 2.4 grey levels). The generator swaps near and far limbs in the second half, but both legs share one colour, so the two halves look the same. (CORRECTION: an earlier line said pixel-identical; silhouette-identical is what was measured.) FAIL as seen by the player.
2. **No foot lift in side views.** Frame bottom is 133 px in all 8 walk frames: feet never leave the ground line, legs just cross. FAIL.
3. **Side-view posture.** Hip height 44 px on a 48 px leg plus a 30 degree arm swing with up to 34 degrees of elbow bend: knees stay bent and the arms cross the torso, so the figure reads as crouching and the arm swing is mechanical. (CORRECTION: leg proportions in the generator are the same in all views; the earlier note about half-length side legs was wrong.) FAIL.
4. **Front and back views (rows down, up):** legs alternate by length (foot bottoms 133-142 px) and mirror in the second half, which is the correct idea; arm swing is only a few pixels and nearly in phase with the legs. Weak, not wrong. Foot bottoms go 14 px below the 128 px pivot line on the extended frame (feet sink below the contact line). PARTIAL.
5. **Cadence:** 8 frames at 14 fps = 0.571 s per cycle; one step per tile every 260 ms gives 2.2 tiles per cycle, about 1.1 tile per step against a 1.9-tile-tall figure: a long stride, reads as skating at speed. The walk clock is time-based, not tied to the step events. PARTIAL.
6. **Transitions:** idle to walk and walk to idle are hard cuts (walk clock reset to 0, no start or stop pose; 180 ms linger hides the server gap only). PARTIAL.
7. **Directional consistency:** the four directions turn at once, the facing is correct; but left and right are not mirrors (separate poses with different foot ranges: 20-66/28-72 vs 29-75/23-67). Acceptable if intentional; check when rebuilt.
**Exact frames needing correction (ART):** row left and row right columns 10-13 (replace with opposite-phase poses); columns 7, 9, 11, 13 of left and right (add foot lift, extend the shin, straighten the stance); all four rows, arm swing on columns 6-13 (opposite arm to the forward leg, larger amplitude); rows down and up column 6 and 10 (foot bottom 142, bring back near the pivot). Idle/walk transition frames: one start and one stop pose to add (ENG can instead end on a contact pose). No generation credits needed: the sheet is a procedural placeholder, ART rebuilds it from its own generator.
**ENG (R-ART-069):** tie the walk phase to the step progress (sliding tile fraction) so feet match movement, end the walk on a contact pose, capture on a real GPU at full frame rate.

## 5. Remaining visual blockers for VS-1
1. Real v2 map and the west lane not rendered in Godot yet.
2. Only one building exists in the game; 11 other buildings, trees, props, water, bridge, cave and gate art are not produced or integrated (Phase B and later phases, on hold).
3. Ground scatter, lamp shadows and sign not placed.
4. Walk animation (above).
5. Performance on real devices unmeasured.
6. Sign wording is a PH_ placeholder.


## 6. Rebuild delivered (H-ART-0180, director-approved, 0 credits)
See `tamer/walk_v4/`: relaxed arms (about 13 degrees from the shoulder, 13 to 22 degrees of elbow bend, hands at hip level, far arm darker), far leg and far arm shaded darker so the half cycles read as opposite phases, foot lift 8 px (front and back 4.4 px), straighter stance (hip 45.5 on a 48 px leg), contact poses on walk frames 0 and 4, plus a stop pose (column 14) and a start pose (column 15). Preview GIFs of all four directions at game speed and half speed, idle to walk to stop transitions, and a review sheet are in that folder. Staged as `client/assets/world/placeholder/world_ph__tamer_sheet_v2.png` (not wired). Godot capture pending ENG (R-ART-069).
