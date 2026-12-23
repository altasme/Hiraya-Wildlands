# ART Godot capability and dependency report v1 (2026-12-23)
Responds to the director's directive "Department autonomy and shared Godot development capability". Status words: PROVEN (run by ART in this session), PROPOSED, NOT DONE.

## 1. What ART proved today (PROVEN, 0 credits)
- Installed the pinned Godot 4.8-stable with `tools/setup_godot.sh` (SHA-512 checked, build `4.8.stable.official.6b1d9928d`); `.tools/` and the GdUnit4 addon are git-ignored. No repo change.
- Imported the project headless (`godot --headless --import` in `client/`).
- Ran the REAL Tamer Center test scene (`-- --town-test --view17x9`) under xvfb with software GL and recorded it with Godot Movie Maker (`--write-movie`, 90 frames, 1920x1080, 30 fps). One genuine frame (downscaled to 1280x720): `documentation/art/godot_capability/art_godot_town_test_frame_2026_12_23.png`. It is a real engine render, not a Pillow mock-up. It shows the HUD line `tex 103 MB, draws 18` (matches ENG's R-ART-073 C4 figure).
- Command (from repo root): `xvfb-run -a -s "-screen 0 1360x720x24" .tools/Godot_v4.8-stable_linux.x86_64 --path client --rendering-driver opengl3 --write-movie OUT/town.png --fixed-fps 30 --quit-after 90 -- --town-test --view17x9`

## 2. What ART can already do alone
Import and validate its own assets (`validate_assets`), run existing ENG review scenes (town test, art_review) and capture screenshots and video, edit ART-owned files (`client/assets/**`, `documentation/art/**`), reproduce graded and generated art from scripts.

## 3. What still needs ENG (dependency, exact)
| # | Need | Why ART cannot do it alone | Owner |
|---|---|---|---|
| 1 | Live-world habitat captures (forest, river, Glimmer Hollow, cave gate) | `world.tscn` needs a running server and login; there is no no-server "place the camera at tile X,Y" route. R-ART-074 is waiting on this | ENG |
| 2 | Live Town v2 integration (KI-ENG-077) | ENG-owned world scene and data (`client/src/world`, `client/data`) | ENG |
| 3 | Draw-scale for habitat props and trees | ENG-owned rendering code | ENG |
| 4 | Real-GPU and device measurements | no GPU or phone here | ENG / director |
Note: Movie Maker forced 1920x1080 and ignored `--resolution`; software GL gives about 4 fps, so timing figures are not valid.

## 4. Proposed tooling (PROPOSED, ENG owns the code; ART would write the spec and use it)
- **T1 `world_view` capture scene:** a headless, server-free scene that loads the world data layer and draws the real placeholder/painted world layers at a given tile with a given view (`--world-view --at=x,y --view17x9 --shot=PATH`). It removes dependency 1 for good. Smallest version: ENG reuses the `town_test.gd` camera and `world.tscn` draw layers. Needs no new core system, only a debug entry point.
- **T2 ART visual test-scene folder:** an ART-owned `client/src/art_test/` (or scene folder) for isolated visual scenes (animation, sorting, overlays), with a documented rule: ART edits only there plus `client/assets`. Needs ENG's yes on location and ownership (the director said each department keeps its own isolated test scenes).
- **T3 one wrapper script** `tools/art_capture.sh SCENE OUT` (xvfb, import, movie, frame extraction) so any ART session runs it in one line. ART can write it inside `tools/` only with ENG agreement (tools is not ART-owned).
- **T4 asset-pipeline check:** ART runs `validate_assets` plus an import check before each asset commit (ART can start this now; no ENG change).

## 5. What ART can take ownership of immediately (PROPOSED, awaiting director/ENG yes where marked)
- Visual acceptance captures from real Godot for any scene that already exists (do now).
- Pre-commit import and validate check for ART assets (do now).
- ART-owned test scene folder (T2, needs ENG location agreement).
- Draw-scale, sorting, lighting tweaks: only through data or scene files that ENG confirms are ART-editable; none identified yet. Until then these stay ENG tasks.

## 6. Not done / risks
- ART has not edited any scene, script or data. ART has not run GdUnit4. No live-world capture exists yet. Movie capture is software GL only. ART must not duplicate core systems (rule 9), so T1 must reuse ENG's code.
