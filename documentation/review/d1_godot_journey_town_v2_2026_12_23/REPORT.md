# D1 journey in the LIVE world with Town v2 (ENG, 2026-12-23)

**NOT ACCEPTED. For DES and ART review.** Scripted player (the real Godot client against the real local server, Linux, software GL, 1920x1080); not a human playthrough; no Windows or Android.

## Counts (not a completion rate)
7 kept runs: **4 completed with 0 FAIL** (v2_j01, v2h_j01, v2g_j02, v2i_j03), **1 completed with 4 driver-artefact FAILs** (v2_j02b), **2 did not complete** (v2_j02 blocked at step 4, v2g_j03 blocked at step 9). Plus two start-up aborts (harness race) and two Center-close artefact runs whose logs are kept only in ENG scratch. Four clean runs out of seven is not a completion rate for players. Every success and failure log in `runs/` is kept.

## What this proves
`origin/main` at `f0dff69` already carries ART's painted Town v2 in the production `WorldScene` (ART commit `d5d369b`, `TownArt`). ENG ran the same D1 driver against that build:
- **Each starter has at least one run that completed the nine steps with 0 FAIL checks in the Town v2 world (not every run did, see Counts above)**: starter 01 `v2_j01` and `v2h_j01`, starter 02 `v2g_j02`, starter 03 `v2i_j03`. Walking, collision, the Tamer Center door interaction, the Scout's sight, the Warden interaction, the Cave Gate and Glimmer Hollow all worked on the painted world (the driver walks tile by tile through `WorldScene.step` and presses the Interact buttons; it did not stall on any painted prop).
- Time-lapses and screenshots (`runs/<run>/`) show the painted plaza, Tamer Center facade, lamps, paving and trees under the real battle/result/Collection/Tamer Center screens.

## Runs that did not complete (kept, not hidden)
- `v2_j02`: blocked at step 4 (five capsules gave one capture). Same finding as KI-ENG-084.
- `v2g_j03`: **the Warden won all six formation attempts** (starter 03 team, Hoodfang front). This is a Warden-fairness data point for DES (server matrix: 2 of 18 runs blocked at step 9; here 1 of 4 Town v2 runs with starter 03 or 02 or 01 counted per run: 1 of 7 total).
- `v2_j02b`: completed, but 4 FAIL lines at step 8 caused by a driver bug (a stale button reference in the Tamer Center visit left the screen open; fixed in `9d2fa0a` and `4a04db9`).
- Not committed (driver artefacts, logs kept in ENG's scratch): two runs aborted at start-up by a harness race when two runs started within a second on a loaded machine (fixed in the driver: it now waits for the starter screen), and two runs that ended with the Center-close artefact above.

## What is NOT shown here
Town polish opinions (ART's call), Android/Redmi performance, Windows behaviour, a human playthrough. Collision rectangles, NPC placement and discovery routes were exercised only along the D1 route (spawn, forest lane, Center door, Scout, Warden, gate, Hollow); DES should validate the rest of the town layout independently.

# Generated results



Driver commit base: `f0dff69`. Proof level: **scripted player in the real Godot client against the real server** (not the server-only bot, not a human playthrough). Linux, software GL. Server timing (movement rate, recovery timers) is real time; battle animations are shortened (speed scale 0.05).

## Nine-step journeys

| Run | Driver commit | Starter | Steps 1-9 | Warden attempts | Wild/NPC battles | Commands | Capsules thrown | Recoveries | Potions | Steps walked | Wall time | FAIL checks | Blocked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2_j01 | `f0dff69` | beast_ph_01 | 123456789 | 1:victory | 37 | 245 | 4 | 21 | 1 | 1695 | 2006 s | 0 | - |
| v2_j02 | `f0dff69` | beast_ph_02 | 12------- | n/a | 16 | 111 | 5 | 14 | 0 | 919 | 1537 s | 0 | no Essence Capsule left after 1 of 2 captures (a thrown capsule is consumed whether or not it holds) |
| v2_j02b | `f0dff69` | beast_ph_02 | 1234567-9 | 1:none, 2:victory | 40 | 187 | 2 | 18 | 1 | 1595 | 2394 s | 4 | - |
| v2g_j02 | `9d2fa0a` | beast_ph_02 | 123456789 | 1:victory | 36 | 193 | 3 | 18 | 1 | 1565 | 1878 s | 0 | - |
| v2g_j03 | `9d2fa0a` | beast_ph_03 | 12345678- | 1:defeat, 2:defeat, 3:defeat, 4:defeat, 5:defeat, 6:defeat | 33 | 214 | 2 | 28 | 1 | 2156 | 3090 s | 0 | the Warden won all 6 attempts |
| v2h_j01 | `4a04db9` | beast_ph_01 | 123456789 | 1:victory | 48 | 327 | 5 | 29 | 1 | 2487 | 2666 s | 0 | - |
| v2i_j03 | `4a04db9` | beast_ph_03 | 123456789 | 1:victory | 38 | 199 | 3 | 25 | 1 | 1969 | 2476 s | 0 | - |

`Steps 1-9` shows the step number when that step passed and `-` when it did not run or failed. Step list: 1 free starter and kit, 2 guided first encounter, 3 first six early encounters, 4 two more Beasts captured, 5 demo taming and party, 6 team Level 7, 7 Tamer Center recovery (Healing Potion, Recover all), 8 Scout battle, 9 Warden win, gate open, Glimmer Hollow reached.

### v2_j01

- Checks passed: 224; FAIL lines: 0
- Step 9: Warden defeated within 1 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: victory (front/mid/back beast_ph_08, beast_ph_02, beast_ph_01)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|1
item_healing_potion|0
== beasts ==
beast_ph_01|tamed|9|starter|55
beast_ph_02|tamed|9|capture_demo|72
beast_ph_08|tamed|8|capture_demo|46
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
- Recording: `v2_j01_timelapse.mp4` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `v2_j01_shots/`.

### v2_j02

- Checks passed: 114; FAIL lines: 0
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|1
== beasts ==
beast_ph_02|tamed|6|starter|66
beast_ph_03|captured|2|capture|37
== world flags ==
== npc state ==
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### v2_j02b

- Checks passed: 221; FAIL lines: 4
  - FAIL `the Scout's sight challenges the Tamer`: 
  - FAIL `step to (45, 52)`: result stalled at (45, 51) status 'At (45, 51).'
  - FAIL `objective line: the Warden`: The Trail Scout watches the road on the west side of town. Show you can handle a real Tamer.
  - FAIL `Fight starts the battle`: 
- Step 9: Warden defeated within 2 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: none (front/mid/back beast_ph_02, beast_ph_01, beast_ph_03)
  - Warden attempt 2: victory (front/mid/back beast_ph_02, beast_ph_03, beast_ph_01)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|3
item_healing_potion|0
== beasts ==
beast_ph_02|tamed|8|starter|55
beast_ph_03|tamed|8|capture_demo|0
beast_ph_01|tamed|9|capture_demo|55
== world flags ==
flag_ph_warden_defeated
== npc state ==
npc_ph_04|1
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### v2g_j02

- Checks passed: 209; FAIL lines: 0
- Step 9: Warden defeated within 1 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: victory (front/mid/back beast_ph_02, beast_ph_01, beast_ph_03)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|2
item_healing_potion|0
== beasts ==
beast_ph_02|tamed|9|starter|58
beast_ph_03|tamed|9|capture_demo|4
beast_ph_01|tamed|9|capture_demo|55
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
- Recording: `v2g_j02_timelapse.mp4` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `v2g_j02_shots/`.

### v2g_j03

- Checks passed: 242; FAIL lines: 0
- Step 9: Warden; objective line at the end: ""
  - Warden attempt 1: defeat (front/mid/back beast_ph_08, beast_ph_01, beast_ph_03)
  - Warden attempt 2: defeat (front/mid/back beast_ph_08, beast_ph_03, beast_ph_01)
  - Warden attempt 3: defeat (front/mid/back beast_ph_01, beast_ph_08, beast_ph_03)
  - Warden attempt 4: defeat (front/mid/back beast_ph_03, beast_ph_08, beast_ph_01)
  - Warden attempt 5: defeat (front/mid/back beast_ph_03, beast_ph_01, beast_ph_08)
  - Warden attempt 6: defeat (front/mid/back beast_ph_01, beast_ph_03, beast_ph_08)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|3
item_healing_potion|0
== beasts ==
beast_ph_03|tamed|7|starter|42
beast_ph_08|tamed|7|capture_demo|77
beast_ph_01|tamed|7|capture_demo|52
== world flags ==
== npc state ==
npc_ph_01|1
== purchases / ledger rows (must be 0 and 0: no payment, no reward) ==
0|0
== payments_enabled flag ==
f
```

### v2h_j01

- Checks passed: 289; FAIL lines: 0
- Step 9: Warden defeated within 1 attempts, gate opened, Glimmer Hollow reached; objective line at the end: "You found Glimmer Hollow. That is the end of this region for now."
  - Warden attempt 1: victory (front/mid/back beast_ph_08, beast_ph_02, beast_ph_01)
- Server state after the run (database, compared with what the client showed):

```
== item grants (the starter kit, one record per item) ==
starter_kit_demo_v1|item_essence_capsule|5
starter_kit_demo_v1|item_healing_potion|1
== inventory at the end ==
item_essence_capsule|0
item_healing_potion|0
== beasts ==
beast_ph_01|tamed|10|starter|40
beast_ph_02|tamed|10|capture_demo|74
beast_ph_08|tamed|9|capture_demo|73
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

### v2i_j03

- Checks passed: 243; FAIL lines: 0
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
beast_ph_03|tamed|9|starter|5
beast_ph_08|tamed|9|capture_demo|61
beast_ph_01|tamed|9|capture_demo|55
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
- Recording: `v2i_j03_timelapse.mp4` (time-lapse of the real viewport, one frame per 3 s of real time, played at 10 fps) and screenshots in `v2i_j03_shots/`.

