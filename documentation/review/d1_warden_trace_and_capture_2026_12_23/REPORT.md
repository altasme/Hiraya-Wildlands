# Warden command trace and 25 % capture-sensitivity run (R-ENG-035, ENG, 2026-12-23)

Level of proof: scripted server-level bot on the real services and real data (`server/tests/d1_full_loop.test.ts`, switches `D1_TRACE`, `D1_CAPTURE_PCT`, `D1_ONLY`). Not a human player, not the Godot client. D1 is NOT accepted.

## (a) Command trace
Files: `warden_trace_starter03_seed4000.md` (readable) and `warden_trace_starter03_seed4000_raw.jsonl` (raw, also holds every other battle of that run). Per-command traces of all 18 runs are under `pct40/` and `pct25/`.

What the trace shows (starter 03, seed 4000, team 03/08/01 at L7, all six formations lost; the 08/03/01 attempt lost in 13 commands, the same count DES reports):
- The bot never plays Defend and never plays Pollen Mend. Over the 267 Warden commands in the nine 40 % runs it played only the first attack card of each Beast (petal_slap 74, venom_spit 72, leaf_dart 68, horn_ram 53). Pollen Mend was legal 74 times, Defend 267 times, neither was chosen once.
- It sends no explicit target (`auto` 267 of 267): the server's default target rule decides.
- AP at the start of each action averaged 4.4 and one cheap card is played per turn, so most AP is unspent.
- In the 08/03/01 attempt the front Beast (01) is at 12 HP after round 1 and keeps attacking; Pollen Mend is on the 08 Beast's list in every one of its turns and is not used.

Conclusion (evidence, not a rule change): the loss is consistent with DES's suspicion that the bot's card/target choice, not data, decides this fight. The bot is a weak player by construction (highest listed power, no healing, no guarding). No data or rule change is proposed on this evidence. A better scripted policy (heal below 50 % HP, defend when the foe outspeeds) is possible but I have not tuned the bot, because that would change what the D1 evidence means; ask DES whether a second, "competent player" policy should be added next to this one.

## (b) 25 % capture-sensitivity run
Same nine journeys (3 starters × 3 seed sets, demo kit 5 capsules), capsules thrown only at 25 % HP or lower (default policy: 40 %). Outcomes (complete = nine steps done, Warden won within the six formations):

| run | capture at ≤ 40 % | capture at ≤ 25 % |
|---|---|---|
| 01 seed 0 | complete (3 capsules) | complete (3) |
| 01 seed 1 | BLOCKED step 4 (5 capsules) | complete (3) |
| 01 seed 2 | complete (2) | complete (4) |
| 02 seed 0 | complete (2) | complete (2) |
| 02 seed 1 | complete (5) | BLOCKED step 4 (5 capsules) |
| 02 seed 2 | complete (2) | complete (2) |
| 03 seed 0 | BLOCKED step 9 (Warden) | BLOCKED step 9 |
| 03 seed 1 | complete (3) | BLOCKED step 9 |
| 03 seed 2 | complete (2) | complete (2) |
| **total** | **7 of 9 complete** (1 capsule block, 1 Warden block) | **6 of 9 complete** (1 capsule block, 2 Warden blocks) |

Reading: at nine runs per policy the difference is noise. A lower threshold does not remove capsule exhaustion (it moved from 01/seed 1 to 02/seed 1) and the encounter counts rise (more fights per capture). It is not a completion rate of the game: it is nine scripted journeys per policy. The Warden blocks do not depend on the capture policy (03 seed 0 fails both ways).

Per-throw log: `capture_throw_log.md` (species, level, HP percent, the server's chance, the roll, result for every throw). Over the nine runs per policy: at <=40 % HP 26 throws, 17 caught (65 %); at <=25 % HP 27 throws, 17 caught (63 %). Throwing at lower HP raises the chance per throw but the bot then needs more fights and more near-KOs, so the capsule count per capture did not improve in this sample. Nine runs are not a rate.

## Not done
Capsule exhaustion is still open (KI-ENG-084): there is no capsule source in the demo, the kit holds 5, and a thrown capsule is consumed whether or not it holds. No policy tuning, no data change. Human playtesting, Android (Redmi 14C) validation and independent DES/ART review remain open gates.
