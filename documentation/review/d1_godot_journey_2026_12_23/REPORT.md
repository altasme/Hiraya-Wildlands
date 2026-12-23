# D1 Godot journey: evidence report (ENG, 2026-12-23)

**Status: NOT ACCEPTED. This is ENG's evidence for DES's independent review.** Nothing here claims D1 acceptance, Windows or Android compatibility (everything ran on Linux, software GL, headless X server), or human-playtest proof.

## What was exercised
The driver (`client/src/world/d1_journey.gd`, scene `client/scenes/d1_journey.tscn`, runner `tools/d1_godot_journey.sh`) runs the **actual Godot client** (the game's own `boot.tscn` with `StarterScreen`, `WorldScene`, pre-battle confirmation, `BattleScreen`, `ResultPanel`, Collection, Tamer Center, objective line) connected to the **actual server** (real API + realtime gateway + a throwaway PostgreSQL database; no mocks). It plays like a scripted player: it presses the screens' own buttons/handlers, walks tile by tile through `WorldScene.step`, and waits for the server's real recovery timers (damaged 30 s, fainted 120 s). Two things have no UI yet and go through the client's API class: saving a formation order and equipping cards. Server results (database dump `server_state.txt`, API answers) and Godot results (what the screens showed) are separate checks in each `*.jsonl`; every `pass`/`FAIL` line says which.

Demo build settings for the runs: `HIRAYA_ENV=demo NODE_ENV=demo DEMO_TAMING=1` (five-capsule demo kit `starter_kit_demo_v1` + 1 Healing Potion, demo taming on). Production kit file unchanged. Godot 4.8-stable, window 1920x1080, `speed_scale` of the battle screen 0.05 (animations shortened; movement and recovery timers are real time).

## Headline results (read the table below for every run; nothing is hidden)
- **Counts, not a completion rate (director 2026-12-23):** 9 scripted runs on the final driver; **3 completed cleanly** (j01d, j02e, j03f), **1 completed with 4 driver-artefact FAILs** (j03c), **5 did not complete** (blocked at step 4). Three successes in nine attempts with one run per starter-and-attempt is a sample, not a 100 % completion rate and not evidence that a player will finish the demo. Every success and every failure log is kept in this folder.
- **Each of the three starters has at least one run that completed all nine steps with 0 FAIL checks on the final driver (this does NOT mean every run completed)**: j01d (Sprigdeer, Warden attempt 1), j02e (Mudhorn, attempt 1), j03f (Hoodfang, attempt 1). Recordings: `runs/<run>/<run>_timelapse.mp4`, screenshots in `runs/<run>/shots/`.
- **5 of the 9 runs did NOT complete: blocked at step 4 (no Essence Capsule left after only 1 of 2 captures).** j01c, j02c, j02d, j03d, j03e. They are listed, not skipped. The Godot policy (ported from the server bot) throws a capsule once the wild Beast is below 40 % HP; a thrown capsule is consumed whether or not it holds. The server bot matrix (18 runs) blocked 3 times at step 4; the Godot runs blocked 5 of 9 on the demo kit (the other four completed: three clean, one with the driver artefact below). The samples are small and the capture rule is DES-owned; ENG did not tune the policy to hide this. **DES should look at whether five capsules are enough** (this agrees with the earlier server-bot finding, and is stronger here).
- **j03c** completed the nine steps but logged 4 FAIL lines at step 8: a **driver bug** (the Tamer Center screen was left open after the potion visit and locked the world; fixed in `072a327`, a "the Tamer Center screen closes" check was added). Kept as is, because the director asked that failures are not hidden.
- **Real client bugs found by the driver (fixed, with tests, in this milestone):** (1) concurrent requests at access-token expiry (about 15 min) both called `/auth/refresh` with the same refresh token; the server's reuse detection then revoked all sessions and the client signed the player out in the middle of the world (fixed in `client/src/net/api_client.gd`, single-flight refresh, test `test_concurrent_expired_requests_share_one_refresh`); (2) the Tamer Center countdown lost time at low frame rates (fixed twice: overshoot kept, then wall-clock based; tests in `tamer_center_screen_test.gd`).
- **Observations (not defects ENG decided on):** the world's battle screen shows its own Continue and then the post-battle panel shows a second Continue (two presses per fight); after demo taming the Beast is already in the party, so "Add to party" answers "Already in your party." (the server auto-fills the party); starter 02 (Mudhorn) lost 18 of 21 early fights in run j02d once capsules were spent, but completed cleanly in j02e (variance, not a rule).

## Client functionality verified (in the passing runs; each is a `pass` line in the log)
Post-battle panel text equals the server-derived lines and its Next line equals the objective rule on server state; the panel box lies inside the 1920x1080 screen; objective line on every stage; Collection lists exactly the server's Beasts; Tame (demo) and Add to party show the server's answer; Healing Potion raises HP on the server; Recover all finishes at full HP on the server and the screen says so; Tamer Center interaction offered only at the door; capture and demo-taming UI; Cave Gate opens after the Warden; Glimmer Hollow reached with the objective "You found Glimmer Hollow. That is the end of this region for now."

## Four negatives
Godot client with a seeded team (`tools/d1_seed_negative.ts`), results below. Server-side large samples are in `documentation/review/d1_server_evidence_2026_12_23/` (L10 single Beast 0/12; L4 default 1/12; L5 six formations 2/24). Godot results agree: L10 0/3, L4 default 0/3, L5 1 win in 12 fights (default formation 1 of 2, the other five formations 0 of 10). The fourth negative (demo switch disabled + production startup protection) is in the last section: the real API answers `demoTaming: false`, refuses demo taming with 403 `demo_taming_disabled` and grants the shipped 3-capsule kit when the switch is off; the production refusal is a server process exit code.

## Repeat it
```
sh tools/d1_godot_journey.sh journey beast_ph_01 myrun        # also beast_ph_02, beast_ph_03; needs Postgres (see the script header), Node, the pinned Godot in .tools/
sh tools/d1_godot_journey.sh negative l5 3 myneg              # l10 | l4 | l5, formation 0-5
sh tools/d1_godot_journey.sh switch                           # switch off + production refusal
python3 tools/d1_godot_report.py <evidence dir> REPORT.md <commit>   # regenerates the tables from the logs
```
Each journey takes 20-60 minutes of real time. Outputs: `<label>.jsonl`, `godot.log`, `server_state.txt`, `<label>_frames/`, `<label>_shots/`, `<label>_timelapse.mp4`, `run_info.txt`.

## Limits
Scripted, not human; Linux software GL; no Windows or Android; no sound; recordings are time-lapses (one frame per 3 s); the Godot battle animations run at 5 % duration; the run-to-run variance is large (battle RNG is real). The nine-step definition is the director's; "step 3: first six resolved wild encounters at Level 2-3" is checked in the log (`step` n=3).

---

# Generated results



Driver commit base: `072a327`. Proof level: **scripted player in the real Godot client against the real server** (not the server-only bot, not a human playthrough). Linux, software GL. Server timing (movement rate, recovery timers) is real time; battle animations are shortened (speed scale 0.05).

## Nine-step journeys

| Run | Driver commit | Starter | Steps 1-9 | Warden attempts | Wild/NPC battles | Commands | Capsules thrown | Recoveries | Potions | Steps walked | Wall time | FAIL checks | Blocked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j01c | `1b5677a` | beast_ph_01 | 12------- | n/a | 11 | 43 | 5 | 11 | 0 | 701 | 1255 s | 0 | no Essence Capsule left after 1 of 2 captures (a thrown capsule is consumed whether or not it holds) |
| j01d | `072a327` | beast_ph_01 | 123456789 | 1:victory | 47 | 305 | 3 | 28 | 1 | 2365 | 2419 s | 0 | - |
| j02c | `1b5677a` | beast_ph_02 | 12------- | n/a | 14 | 65 | 5 | 13 | 0 | 831 | 1401 s | 0 | no Essence Capsule left after 1 of 2 captures (a thrown capsule is consumed whether or not it holds) |
| j02d | `072a327` | beast_ph_02 | 12------- | n/a | 49 | 146 | 5 | 38 | 0 | 2529 | 4418 s | 0 | no Essence Capsule left after 1 of 2 captures (a thrown capsule is consumed whether or not it holds) |
| j02e | `072a327` | beast_ph_02 | 123456789 | 1:victory | 31 | 203 | 2 | 17 | 1 | 1391 | 1273 s | 0 | - |
| j03c | `1b5677a` | beast_ph_03 | 1234567-9 | 1:none, 2:victory | 31 | 144 | 3 | 19 | 1 | 1553 | 1847 s | 4 | - |
| j03d | `072a327` | beast_ph_03 | 12------- | n/a | 8 | 28 | 5 | 8 | 0 | 497 | 697 s | 0 | no Essence Capsule left after 1 of 2 captures (a thrown capsule is consumed whether or not it holds) |
| j03e | `072a327` | beast_ph_03 | 12------- | n/a | 5 | 19 | 5 | 5 | 0 | 325 | 506 s | 0 | no Essence Capsule left after 1 of 2 captures (a thrown capsule is consumed whether or not it holds) |
| j03f | `072a327` | beast_ph_03 | 123456789 | 1:victory | 63 | 395 | 3 | 35 | 1 | 3115 | 3336 s | 0 | - |

`Steps 1-9` shows the step number when that step passed and `-` when it did not run or failed. Step list: 1 free starter and kit, 2 guided first encounter, 3 first six early encounters, 4 two more Beasts captured, 5 demo taming and party, 6 team Level 7, 7 Tamer Center recovery (Healing Potion, Recover all), 8 Scout battle, 9 Warden win, gate open, Glimmer Hollow reached.

### j01c

- Checks passed: 76; FAIL lines: 0
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|1
== beasts ==
beast_ph_01|tamed|3|starter|46
beast_ph_02|captured|2|capture|58
== world flags ==
== npc state ==
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### j01d

- Checks passed: 282; FAIL lines: 0
- Step 9: Warden defeated within 1 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: victory (front/mid/back beast_ph_08, beast_ph_02, beast_ph_01)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|2
item_healing_potion|0
== beasts ==
beast_ph_01|tamed|10|starter|56
beast_ph_02|tamed|10|capture_demo|74
beast_ph_08|tamed|10|capture_demo|38
== world flags ==
flag_ph_warden_defeated
== npc state ==
npc_ph_01|1
npc_ph_04|1
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```
- Recording: `j01d_timelapse.mp4` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `j01d_shots/`.

### j02c

- Checks passed: 91; FAIL lines: 0
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|1
== beasts ==
beast_ph_02|tamed|5|starter|64
beast_ph_08|captured|2|capture|66
== world flags ==
== npc state ==
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### j02d

- Checks passed: 309; FAIL lines: 0
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|1
== beasts ==
beast_ph_02|tamed|4|starter|62
beast_ph_03|captured|2|capture|37
== world flags ==
== npc state ==
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### j02e

- Checks passed: 190; FAIL lines: 0
- Step 9: Warden defeated within 1 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: victory (front/mid/back beast_ph_08, beast_ph_02, beast_ph_03)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|3
item_healing_potion|0
== beasts ==
beast_ph_02|tamed|9|starter|72
beast_ph_08|tamed|8|capture_demo|79
beast_ph_03|tamed|8|capture_demo|0
== world flags ==
flag_ph_warden_defeated
== npc state ==
npc_ph_01|1
npc_ph_04|1
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```
- Recording: `j02e_timelapse.mp4` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `j02e_shots/`.

### j03c

- Checks passed: 178; FAIL lines: 4
  - FAIL `the Scout's sight challenges the Tamer`: 
  - FAIL `step to (45, 52)`: result stalled at (45, 51) status 'At (45, 51).'
  - FAIL `objective line: the Warden`: The Trail Scout watches the road on the west side of town. Show you can handle a real Tamer.
  - FAIL `Fight starts the battle`: 
- Step 9: Warden defeated within 2 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: none (front/mid/back beast_ph_08, beast_ph_01, beast_ph_03)
  - Warden attempt 2: victory (front/mid/back beast_ph_08, beast_ph_03, beast_ph_01)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|2
item_healing_potion|0
== beasts ==
beast_ph_03|tamed|8|starter|0
beast_ph_01|tamed|8|capture_demo|53
beast_ph_08|tamed|8|capture_demo|79
== world flags ==
flag_ph_warden_defeated
== npc state ==
npc_ph_04|1
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### j03d

- Checks passed: 66; FAIL lines: 0
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|1
== beasts ==
beast_ph_03|tamed|5|starter|40
beast_ph_01|captured|2|capture|45
== world flags ==
== npc state ==
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### j03e

- Checks passed: 45; FAIL lines: 0
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|1
== beasts ==
beast_ph_03|tamed|4|starter|39
beast_ph_08|captured|2|capture|66
== world flags ==
== npc state ==
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### j03f

- Checks passed: 358; FAIL lines: 0
- Step 9: Warden defeated within 1 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: victory (front/mid/back beast_ph_08, beast_ph_01, beast_ph_03)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|2
item_healing_potion|0
== beasts ==
beast_ph_03|tamed|11|starter|25
beast_ph_08|tamed|12|capture_demo|72
beast_ph_01|tamed|12|capture_demo|59
== world flags ==
flag_ph_warden_defeated
== npc state ==
npc_ph_01|1
npc_ph_04|1
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```
- Recording: `j03f_timelapse.mp4` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `j03f_shots/`.

## Negative cases (Godot client, Warden fight with a seeded team)

| Case | Formation order (species order, index) | Wins | Losses |
|---|---|---|---|
| One L10 Beast | - | 0 | 3 |
| Three L4 Beasts, default formation | 0 | 0 | 3 |
| Three L5 Beasts | 0 | 1 | 1 |
| Three L5 Beasts | 1 | 0 | 2 |
| Three L5 Beasts | 2 | 0 | 2 |
| Three L5 Beasts | 3 | 0 | 2 |
| Three L5 Beasts | 4 | 0 | 2 |
| Three L5 Beasts | 5 | 0 | 2 |

The samples are small by design (each Godot fight is a real client run); the large samples are the server matrix in `documentation/review/d1_server_evidence_2026_12_23/`. Formation index = permutation of the three Beasts sorted by species id: 0 = (01,02,03) default, 1 = (01,03,02), 2 = (02,01,03), 3 = (02,03,01), 4 = (03,01,02), 5 = (03,02,01).

## Demo switch off and production protection (real API)

```
GET /beasts demoTaming flag: false
POST /beasts/:id/demo-tame with the switch OFF: {"error":{"code":"demo_taming_disabled","message":"demo taming is not enabled on this server"}} HTTP 403
Starter kit with the switch OFF (shipped kit): item_essence_capsule=3, item_healing_potion=1
API start with HIRAYA_ENV=production NODE_ENV=production DEMO_TAMING=1: exit code 1 (expected 1, refuses to start)
api: DEMO_TAMING=1 is refused when NODE_ENV=production
API start with HIRAYA_ENV=local NODE_ENV=production DEMO_TAMING=1: exit code 1 (expected 1)
api: DEMO_TAMING=1 is refused when NODE_ENV=production
```

