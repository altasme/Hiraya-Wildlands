# Tamer walk v2, rebuilt from the SpriteCast pose reference (ART, 2026-12-22, H-ART-0129, 0 credits)

Source of the reference: the free mannequin walk in `SPRITECAST_MANNEQUIN_TEST_v1.md` (our own render output only; no third-party code or model in the repo). Script: `make_tamer_walk_v2.py` (outputs `tamer_motion_study_sheet_v2.png`, `tamer_motion_study_v2.json`, four `tamer_walk_preview_*_v2.gif`). v1 is kept for comparison.

## What was measured in the reference, and what changed
| Measured in the reference walk | v1 | v2 |
|---|---|---|
| Stance about 5 of 8 frames per foot (about 60 %), double support twice per cycle | 50 % stance, no double support | duty factor 0.60 (BETA); foot travel in stance = 0.6 x ground px per cycle, so the planted foot is locked to the ground by construction |
| Foot lift peaks mid swing, planted foot at constant speed | similar | kept (lift 7 px) |
| Body bob about 2.8 % of height peak to peak, lowest at contact | 4.8 px | 3.5 px |
| Pelvis side shift about 1.3 px on a 118 px figure | 2.2 | 1.4 |
| Hand swing opposite the same-side foot | kept | kept |
| Front/back views: the forward foot also drops on screen, which clamped the leg and lifted the planted foot (caused v1 foot drift 2.3 px down, 1.1 px up) | leg length 48 | 57 in down/up views |

## Result (geometric metric from the script: stance foot position in ground space, per view)
down 0.0, up 0.0, left 0.0, right 0.0 px. (v1: 2.27, 1.11, 0.0, 0.0.) This metric is exact by construction for the model; it does not prove how it looks.

## Checked in the engine
`world_ph__tamer_sheet.png` is now v2 (same layout: 96 x 144, idle x6, walk x8, rows down, up, left, right; same speed rule 64/32 ground px per cycle, so the wiring in `world_art.gd` is unchanged). A Godot render probe (stand, step right, step down) ran and the frames were inspected: side walk shows wider stride and a visible double-support moment, the ground scrolls under the planted foot.

## Honest limits
- **Fixed after director feedback (knees bent and crossed in the front views):** in the down and up views the legs are now straight lines from hip to foot with the knee on that line (no sideways IK bend, which was what crossed them). The forward foot reads as lower on screen, the back foot higher. Arms and torso in these views stay stiff. It is still the placeholder mannequin, not a designed Tamer.
- Only the side view's timing was checked against the reference in detail; the front/back views use the same timing with foreshortening, not extracted poses.
- No foot roll (heel strike, toe off), no cloth or hair data from the reference.
- Not done: tests in a browser or on a device, feel at the real step cadence, designed Tamer, painted frames.
