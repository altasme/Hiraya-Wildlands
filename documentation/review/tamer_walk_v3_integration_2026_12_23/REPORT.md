# Tamer walk: ART v3 sheet integrated (ENG, D-ENG-083, H-ENG-0105)

Sheet in the game: `client/assets/world/placeholder/world_ph__tamer_sheet_v3.png`, SHA-256 `d46508d8cd0563ee24ae7e4161bbe76b9185c39b5ec986d48761d7158ad984dd`, staged by ART in commit `d2e494b` (front/back v5 knees approved; left/right v4 unchanged; right row = mirror of left). Artwork not modified by ENG.

## Playback (world_art.gd)
- Phase is distance-driven per direction: one 8-frame cycle per 40 px of ground for up/down (1.6 cycles a tile), per 64 px for left/right (one cycle a tile). Source: ART `tamer_walk_v5_data.json`.
- Contact poses are walk frames 0 and 4. A walk starts on the start pose (column 15, 60 ms), then frame 0 on. A stop shows the nearest contact frame for 50 ms, the stop pose (column 14) for 80 ms, then idle. Chained steps and turns do not reset the phase.
- At the live cadence (260 ms a tile) up/down advance 12.8 walk frames a tile = about 49 frames a second; the recordings are 60 fps so none are skipped. A display below about 50 fps will skip walk frames in the front/back views (limit noted by ART: 6.4 cycles a second).

## Evidence in this folder (Godot 4.8 engine, OpenGL under a virtual display, software GL, movie capture at 60 fps on a frame-delta clock = normal game speed)
1. `1_closeup_four_directions_60fps.mp4` + `contact_sheet_{down,left,up,right}_20fps.png`: close-up, 2 s walking and 1 s idle per direction.
2. `2_all_directions_normal_speed_60fps.mp4`: all four directions along the plaza, turns while held, stops.
3. `3_idle_walk_stop_idle_60fps.mp4` + `contact_sheet_idle_walk_stop_idle_15fps.png`: idle, walk right, stop, idle, walk down.
What I see in the stills: legs alternate in all four directions; knees bend (front/back show the knee leading in swing, shin trailing, near leg drawn lighter/darker for depth); the stance foot sits flat and stays put while the other swings; the arms swing opposite the legs; direction changes switch rows without a jump in body position; the stop ends on a planted-feet pose and then settles to idle without snapping. Planted-foot numbers are ART's measurements on the sheet (stance-foot drift 1.4 px front, 0.6 px back, 0 px side per half cycle); I did not measure them again in Godot; judge by eye.

## Tests
GdUnit full run: 221 cases, 0 failures (the walk tests were rewritten for the new phase rule: side 1 tile = 1 cycle ending on frame 0; front 1.6 cycles a tile). Server and tools 519 passed + 1 todo; validate_assets 144 files 0 errors. CI result in the handoff entry.

## Not done
Real-GPU capture, Windows, Redmi 14C; human review. **The animation issue (KI-ENG-079) stays OPEN until the director reviews these recordings in the running game.**
