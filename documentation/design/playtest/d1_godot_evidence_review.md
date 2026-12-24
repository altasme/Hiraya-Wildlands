# D1 Godot journey evidence: DES review of the capsule and Warden failures (D-DES-102)

Owner: DES. 2026-12-23. Evidence reviewed: `documentation/review/d1_godot_journey_town_v2_2026_12_23/` (ENG, scripted player in the real Godot client against the real server, main `f0dff69`/`edcc114`). Level: **Godot, scripted player**: not a human playthrough, not Windows or Android. **No balance or value is changed or approved here.** Decisions (none), proposals (marked) and approved values are kept apart.

## 1. Approved values these findings touch (unchanged)
Warden Level 7 roster 03/06/04 (DD-2d); production starter kit 3 capsules + 1 potion; demo-only kit 5 capsules + 1 potion; capture chance CR-16 `floor(base x (200 - hp%) / 100)` clamped 5 to 95 (commons 45, rares 30, epic 15); wild-only 40-round cap approved but not implemented.

## 2. Warden: run `v2g_j03` (starter 03, lost all six formations)
**What the evidence shows.** Team 03 / 08 / 01, all exactly Level 7. The six attempts used formations 08/01/03, 08/03/01, 01/08/03, 03/08/01, 03/01/08, 01/03/08, all lost (jsonl `attempts`). Other Town v2 runs with other teams won on the first attempt. The driver's player policy (`d1_journey.gd` `_pick`, ported from the server bot): play the card with the highest printed power, target the lowest-HP enemy, never defend or switch, cards = first four unlocked.

**Reproduction by simulation (engine, same data, same policy):** `node tools/des_check/warden_policy_probe.ts 03,08,01 7 100`.
| Formation (front/mid/back) | driver policy wins | engine expected-damage AI wins |
|---|---|---|
| 08/03/01 | 77 % | 100 % |
| 08/01/03 | 56 % | 68 % |
| 01/03/08 | 5 % | 18 % |
| 01/08/03 | 2 % | 97 % |
| 03/08/01 | 0 % | 45 % |
| 03/01/08 | 0 % | 0 % |

Probability that the driver policy loses all six formations on this team = 0.44 x 0.23 x 0.98 x 1.0 x 1.0 x 0.95 = **about 9 %**. One loss in seven Town v2 runs (14 %) is therefore **consistent with chance plus the policy**, not evidence that the Warden is unfair. Other teams tried (01/02/08: two formations win 77 % and 100 %; 02/01/03: two win 100 %) lose all six with probability near 0.

**Cause identified (for this run):** (1) formation sensitivity: with this team only two of six orders are winnable by the driver; (2) the driver ignores element matchups and focus, so it wins less than the engine AI in 4 of 6 formations; (3) one unlucky draw of about 9 %. **Not identified:** the exact commands of the six fights (the jsonl records outcomes, not commands). That needs ENG's per-command trace (still requested).

**Reading for the player:** the approved hint "try another order if you lose" is the correct remedy; a human who tries order 08/03/01 first wins about 3 times in 4 even with this simple play. Pacing risk, not a balance defect.

**Recommendation (PROPOSAL, no change):** keep Warden L7 and all card and Beast values. For the next evidence rounds ENG should order the six attempts by a fixed list that puts the starter-independent "strongest front" first only if the director wants fewer blocked runs; otherwise report the blocked-run rate as a finding. Do not call Warden fairness closed: it needs the trace, human play, and the 25 %-capture run for the team-building side.

## 3. Capsules: run `v2_j02` (starter 02, 5 capsules, 1 capture, blocked at step 4)
**Evidence.** 5 capsules thrown, 1 capture (Hoodfang). Across the 7 Town v2 runs: 24 throws, 13 captures (54 %; six runs needed 2 captures each, one ended with 1). The jsonl and godot.log do not record per-throw HP percent, species or the roll, so a per-throw cause cannot be shown from this evidence.

**Reasoning with the approved formula.** The driver throws once the wild Beast is at or below 40 % HP. Chance at 40/30/25 % HP: commons 72/76/78 %, rares (Stinkbloom is a forest species) 48/51/52 %, epic 24/25/26 %. Probability that 5 capsules give fewer than 2 captures:
| per-throw success | blocked with 5 capsules | with 6 capsules |
|---|---|---|
| 76 % (commons) | 1.3 % | 0.4 % |
| 54 % (observed) | **14 %** | about 8 % |
| 51 % (rare) | 17.5 % | 10 % |
Observed 1 of 7 blocked equals the 14 % at the observed rate. So the block is **capture variance plus rare forest targets**, not a missing mechanic or a bug (jsonl: 0 FAIL checks; capsule consumption matches the server database).

**Cause not fully identified:** the observed 54 % is below the 72 to 78 % the formula gives for commons; the difference could be rare targets (08), throws taken at higher HP than the threshold implies, or chance. ENG's capture-sensitivity run (25 % vs 40 % throw threshold, per-throw log) is what separates these. **Requested again.**

**Options (PROPOSALS, none approved, all need the director):**
| Option | Effect | Trade-off |
|---|---|---|
| A. Keep 5 (demo only) and report blocked runs as a finding | no change | about 1 in 7 scripted runs blocked at step 4 |
| B. Demo kit of 6 capsules | blocked 8 % | still not zero; changes a staging value |
| C. Lower the driver's throw threshold to 25 % (driver policy only) | raises the per-throw chance a few points | more rounds, risk of knocking the Beast out (a victory ends the capture chance) |
| D. Guide the player to weaken before throwing (hint text exists: "Weaken a wild Beast...") | none in data | human behaviour, not testable by the scripted player |
Production kit stays 3 capsules + 1 potion; nothing here applies to production.

## 4a. Completion with ENG's trace and capture evidence (D-DES-104, 2026-12-24; ENG R-ENG-035, `documentation/review/d1_warden_trace_and_capture_2026_12_23/`)
Level: scripted server bot on real services and data (not Godot, not human).

**Warden, root cause (shown, not assumed).** The trace of the six seed-4000 attempts (team 03/08/01, all L7) shows the bot plays only the first attack card of each Beast (never Pollen Mend, Sprout Guard, Fang Strike or Defend: 0 of 267 Warden commands in the nine runs, while Pollen Mend was legal 74 times), sends no explicit target, and leaves most AP unspent (average 4.4 at the start of each action). In every attempt the Warden's mid Beast (06 Scalewall) survives with 23 to 43 of 61 HP while the team is wiped in 11 to 16 commands. DES reproduction (`warden_policy_probe.ts`, 200 runs per cell, the bot's card rule): wins 76.5 / 53.5 / 6 / 5 / 0 / 0 percent over the six formations, so losing all six has probability about 10 percent; the engine's expected-damage AI on the same team wins 100 / 98 / 64 / 49 / 18 / 0 percent. **Cause: the scripted player's policy plus one unlucky draw; the Warden data is not the cause.** No data or rule supports a balance change.
**Recommendation (PROPOSAL, no change now):** keep Warden L7, Pollen Mend 15 percent and all card values; for future scripted runs ENG may give the bot the engine's expected-damage choice or a simple heal rule, so a blocked run means something; judge Warden fairness from human play. Hint text already tells humans to try another order.

**Capsules, root cause.** 53 logged throws over 18 runs: the server's chance and roll agree on every throw (0 mismatches). At the 40 percent policy 26 throws caught 17 (expected 16.3); at the 25 percent policy 27 throws caught 17 (expected 18.5), so the 25 percent threshold changed nothing measurable (7 of 9 versus 6 of 9 runs complete; the capsule block moved between runs). **About half the throws (13 of 26 and 12 of 27) are at Stinkbloom (beast_ph_08, rare), whose mean chance is 48 to 53 percent against 76 to 82 percent for the three commons.** That is the cause of exhaustion: a bot that throws at whatever it meets spends capsules on the hardest target. Capture mechanics work as specified.
**Recommendation (PROPOSAL, no change now):** keep the five-capsule demo kit, the 40 percent threshold and all capture values. Option for ENG's bot only: do not throw at beast_ph_08 or accept more fights per capture. A human can choose which Beast to weaken. Revisit the kit only if human play shows the same exhaustion.

## 4. What changed in this review
New files only: `tools/des_check/warden_policy_probe.ts` (simulation, read-only). No data, rule, test of ENG's or balance value changed. Warden fairness and the five-capsule question stay **OPEN**; D1 acceptance stays OPEN.
