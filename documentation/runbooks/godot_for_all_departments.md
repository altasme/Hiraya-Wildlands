# Running the game, the tests and the journey: one page for ART, DES and ENG (ENG, 2026-12-23)

Status: IMPLEMENTED by ENG (every command below was run by ENG on Linux); not accepted by anyone. Director directive: ART and DES run Godot themselves; ENG is not the bottleneck.

## 0. One-time setup (pinned Godot 4.8-stable, GdUnit4)
```bash
tools/setup_godot.sh             # installs into .tools/ (git-ignored); the last line is the Godot path
export GODOT_BIN=$PWD/.tools/Godot_v4.8-stable_linux.x86_64
npm ci                           # Node version is pinned in package.json "engines"
```
After a fresh clone or a pull that adds assets: import twice, always (the first pass registers new files, the second resolves references).
```bash
cd client && $GODOT_BIN --headless --import && $GODOT_BIN --headless --import
```
If GdUnit or an export complains about missing `.import` files, delete stale ones first: `git clean -fq -- 'client/assets/*.import' 'client/assets/**/*.import'` and import twice again.

## 1. What to run, by need
| I want to | Command | Owner of the tool |
|---|---|---|
| Check data, assets, world and server rules before a commit | `npm run check` (needs Postgres: `TEST_DATABASE_URL=postgres://... REQUIRE_DB=1`) | ENG |
| Run all Godot client tests | `cd client && ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test` (about 3 min; one file: `-a res://test/objective_test.gd`) | ENG |
| Screenshot or video of ANY scene (real engine frame, Xvfb, software GL) | `tools/art_capture.sh shot res://src/art_test/atlas_swatch.tscn out.png` and `... video ... out.mp4` ; `-` as scene = the game itself with scene args | ART (T3) |
| Validate ART assets | `tools/art_capture.sh check` (imports and runs `validate:assets`) | ART |
| DES content gate, acceptance matrix, Warden probe | `tools/des_check/des_check.sh` (see the file header) | DES |
| Play the whole D1 route with the real client against a real local server (a scripted player) | `tools/d1_godot_journey.sh journey beast_ph_01 mylabel` (also `beast_ph_02`, `beast_ph_03`); negatives: `negative l5 3 mylabel`; switch checks: `switch` | ENG |
| Turn the logs into a report | `python3 tools/d1_godot_report.py <evidence dir> REPORT.md <commit>` | ENG |
| Build the runnable demo ZIP | `cd client && $GODOT_BIN --headless --export-release "Web Preview" ../build/web/index.html` then `HIRAYA_DEMO_BUILD=1 sh tools/playtest_package/build.sh build/web build/playtest` (plain `sh ...build.sh` = non-demo package) | ENG |

## 2. The journey driver in one paragraph
`client/src/world/d1_journey.gd` boots the game's own `boot.tscn` and presses the screens' own handlers (StarterScreen, WorldScene steps, pre-battle Fight, BattleScreen commands, ResultPanel, Collection, Tamer Center). The runner starts a throwaway Postgres database, the real API and realtime gateway with `HIRAYA_ENV=demo NODE_ENV=demo DEMO_TAMING=1`, then Godot under Xvfb at 1920x1080. Output: `<label>.jsonl` (every check as `pass`/`FAIL` plus battle and step events), `server_state.txt` (database dump), `godot.log`, `*_frames/`, `*_shots/`, `*_timelapse.mp4`. A run takes 20-60 minutes (real recovery timers); three can run in parallel. Do not run `--import` or an export in the same project folder while a run is active (use a `git worktree` for builds).

## 3. Who may change what (existing rules, restated)
ART: `client/assets/**`, `client/src/art_test/**`, ART-owned visual scenes. DES: `data/**`, `documentation/design/**`, `tools/des_check/**`. ENG: `server/**`, `client/src/net/**`, combat, auth, build/release. Cross-department edits: coordinate through the handoff files, never overwrite another department's active work, core/security/network/DB changes get an ENG review, shared changes are tested before merging. Rules that must never be bypassed: payments and blockchain stay off; the demo-taming switch is server-controlled and refused in production; append-only ledgers and their triggers are never disabled.

## 4. Known limits of these tools
Software GL on Linux proves layout and composition, not device speed. No Windows or Android runs by ENG. The journey driver is a scripted player, not a human playtest.
