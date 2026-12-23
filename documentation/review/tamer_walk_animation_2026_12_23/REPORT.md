# Tamer walk animation: investigation and correction (ENG, D-ENG-082, H-ENG-0104)

Status: **ENG playback corrected; the artwork is still defective in the side views and the issue stays OPEN** until ART's corrected frames are in and the director reviews a new recording (R-ENG-031).

## 1. Frames inspected (`client/assets/world/placeholder/world_ph__tamer_sheet.png`, 14 columns x 4 rows, 96x144; idle x6, walk x8)
`sheet_walk_frames_2x.png` shows all 32 walk frames. Measured (alpha > 127):
- **Front and back rows:** the legs do alternate (one leg lengthens while the other shortens, feet 121 to 142 px), the arms swing opposite, but there is no body bob (head top 17 to 20 px in all frames) and no foot lift: a stride is a leg stretching. Readable, flat.
- **Side rows (left, right): DEFECTIVE.** (a) Walk frames 4 to 7 are almost the same pictures as frames 0 to 3 (178 / 753 / 1094 / 947 differing pixels out of about 4,000 in the leg area), so **there is no real alternation: the second step repeats the first.** (b) Both feet sit on the ground line in all eight frames (lowest pixel 130 to 132), so there is no foot lift and no readable plant. (c) The legs are drawn crouched and splayed in every frame, idle included, so the figure reads as sitting and shuffling. (d) The near arm stays against the torso and only shifts a few pixels: no readable opposite arm swing. The right row is the mirror of the left row.
This is artwork, not playback. I did not hide it with playback settings.

## 2. ENG defects found and fixed (`world_art.gd`)
- **Free-running clock (14 fps) instead of distance.** The walk frame came from elapsed time, so the feet were never tied to the slide, a stop landed on a random mid-stride frame, and each new walk started on frame 0. Now the frame comes from **distance walked**: 4 frames a tile, so two tiles are exactly one 8-frame cycle, and a walk starts on a contact pose (frame 3). **Every whole tile ends on a contact pose** (frame 7 then 3).
- **Walk to idle snapped** from any frame to idle. Now a stop holds the contact pose for 90 ms (SETTLE_MS) and then shows idle.
- **Playback speed vs movement speed:** the slide is one tile in 260 ms (the held-key cadence), so at 4 frames a tile the walk frame rate is 15.4 fps and follows the real speed; it cannot drift.
- **Direction changes:** the Tamer turns on the key press (also against a wall); the distance counter continues across chained steps, so a turn while held does not restart the cycle (checked on the recording).
- Review modes added to the test scene: `?scene=town_test&anim=inplace|dirs|idle` (web) or `-- --town-test --anim=<name>` (desktop), with a pose read-out. Scripts run on a frame-delta clock, so movie capture runs at game speed.
- Tests: 2 new GdUnit cases (distance lock and contact poses; in-place preview).

## 3. Foot sliding, honestly
Front and back views can never plant a foot while the body moves one tile per step along the view axis (the foot only moves 20 px in the sprite, the tile is 64): some slide there is inherent to this camera and is acceptable only with a bob and a readable lift. In the side views the stride spread (up to 45 px of 64) is close to a tile per step, so planting is feasible once the frames alternate properly. I did not measure a foot-slide number on the recording; judge it by eye.

## 4. Evidence (this folder; captured in the Godot 4.8 engine with the OpenGL renderer under a virtual display, software GL, 30 fps movie)
`1_closeup_walk_in_place.mp4` (down, left, up, right; 2 s walking and 1 s idle each); `2_all_directions.mp4` (right, down, left, up, then direction changes while held, with stops); `3_idle_walk_stop_idle.mp4`; contact sheets at 10 fps for down and left.

## 5. Not done
Corrected frames (ART, R-ENG-031; no credits spent, none requested); real-GPU capture; Windows and Redmi 14C. Not accepted until the director reviews the new recordings.
