# Chunky Tamer proportion test, connected to the game (ART, 2026-12-22, H-ART-0132, 0 credits)

**Label: PROPOSED placeholder test, not approved.** The director asked to connect it to the game after the walk reference showed that large head plus short body reads better. It replaces the game's placeholder Tamer sheet; reverting is one file copy (`tamer_motion_study_sheet_v2.png` is the slim version, same layout).

## What changed (script `make_tamer_walk_v3_chunky.py`, built on the v2 walk)
- Head scaled x1.45 about the neck (head is about a third of the figure), torso 27 px (was 34), hip height 39 (was 44), leg 22.5 side / 26.5 front-back.
- Walk timing, foot-lock rule and arm swing are the v2 ones. Geometric foot drift 0.0 px in all four views. Same sheet layout (96 x 144, idle x6, walk x8, rows down, up, left, right), same speed rule (64 / 32 ground px per cycle), so no game code changed.

## Checked
`validate:assets` 0 errors; engine render probe (stand, step right, step down) inspected after a re-import. (My first probe ran on a stale import cache and still showed the old sheet: after replacing a world PNG, run `godot --headless --import` before judging.)

## Honest limits
- The side view still reads as a deep knee bend because the legs are short against the fixed stride; a longer leg or a shorter stride would fix it but changes the speed rule (needs ENG/DES).
- Still the placeholder mannequin, not a designed Tamer; face, hair and outfit are not final.
- Not done: browser/device test, readability test at 112 px on the Redmi, designed Tamer.
