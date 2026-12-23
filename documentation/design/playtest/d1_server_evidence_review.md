# Independent DES review of the D1 server-level evidence (ENG commit 00ae2b9)

Owner: DES. 2026-12-23. D-DES-086, H-DES-0096. **Proof level reviewed: automated, server (level 2). This is not a Godot run and not a human playtest. No D1 acceptance verdict is issued; D1 acceptance and Warden fairness stay OPEN. Part A of `vs1_loop_observation_sheet.md` stays empty.** Data and rules were not changed by this review. All thresholds are PROPOSED.

## 0. Evidence access (the discrepancy)
`00ae2b9` is an ancestor of `origin/main` (now 056537f). My check at D-DES-084/085 used main at 44c98c9 (04:13 UTC), which is 20 minutes older than ENG's merge (04:33 UTC). Nothing was missing from ENG's side; my check was stale. The evidence is now accessible and I inspected it: `documentation/review/d1_server_evidence_2026_12_23/{REPORT.md, d1_server_run.json, server_test_output.txt}`, `server/tests/d1_full_loop.test.ts`, `demo_taming.ts`.
**Independent rerun by DES** on a clean checkout of main 056537f (Postgres 16): `d1_full_loop`, `demo_taming_switch`, `capsule_consumption`: 3 files, 14 tests passed. The regenerated JSON equals ENG's: totals identical for all three starters (34 / 13 / 29 wild encounters; 42.2 / 25.8 / 56.8 modeled minutes) and the L5 negative case gave 7/12 again. The run is deterministic.

## 1. The nine steps and four negative cases (what the evidence shows, server level)
| Step | beast_ph_01 | beast_ph_02 | beast_ph_03 | DES reading |
|--:|---|---|---|---|
| 1 starter + kit | pass | pass | pass | evidence supports |
| 2 guided fight | pass | pass | pass | supports |
| 3 first six wild at L2–3 | pass (L2,2,2,3,3,3) | not reached | pass | supports for 01 and 03; see §3 for 02 |
| 4 starter developed, two captured | pass | **blocked** | pass | F1 |
| 5 three tamed, levelled by use | pass, 28 enc | – | pass, 24 enc | supports (demo switch on) |
| 6 team L7 | pass | – | pass | supports |
| 7 Tamer Center recovery | pass | – | pass | supports; one Beast set to 1 HP by the test, other recoveries real (21–24) |
| 8 Scout, Warden challenged | pass | – | pass | supports |
| 9 Warden, gate, Hollow | pass, attempt 1 | – | pass, attempt 1 | supports at server level, first attempt, one seed |
Negative cases: one Beast L10 loses 12/12 (**matches**); switch off: 403 `demo_taming_disabled`, no state change (**matches**); production start refused (exit 1) (**matches**); same team at L5 wins 7/12 (**contradicts the specification's expectation; see F2**). The step table is evidence of a bot with a fixed policy on one seed per starter, not of what a player does.

## 2. Findings
### F1 Capture economy: CONFIRMED DEFECT in the acquisition loop (not in a data file)
- Facts: starter kit 3 capsules (approved scope D-DES-044). No other capsule source exists in server code or data: no BC win reward, no shop, no quest rewards (quest system not built). `item_essence_capsule.shop_price_bc = 100` is PROPOSED and only a data field. Until ENG's F5 fix (0cfd5ec) capsules were never consumed, so every earlier capture simulation and demo was silently infinite.
- Capture chance (CR-16): `floor(base x (200 - hp%) / 100)`, clamped 5–95; commons base 45, rares 30, epic 15. At 40 % HP: common 72 %, rare 48 %. Chance to get two captures from n capsules (both commons, p = 0.70): n = 3 78 %, n = 4 92 %, n = 5 97 %; with a rare target (p about 0.6) 65 % / 82 % / 91 %. So about one new player in three to four cannot finish step 4 with the free kit.
- Intended loop (documents): free kit 3, quest M01 +3 capsules, then BC earned from wins and spent on capsules at 100 BC (`bc_economy_vs1.md`, quests, D-DES-039). The BC economy (DD-1) is on director HOLD, so the long-term source is not buildable now; the quest gift exists only in the design.
- Smallest corrections, in order of size (none applied):
  1. **Data only, director approval needed:** `data/economy/starter_kit.json` capsules 3 to 5. It touches the director-approved starter kit quantity (D-DES-044), so it is a director decision. Effect: P(2 captures) 97 % (commons).
  2. **Demo-only, director approval needed:** while the demo taming switch is on, the server grants 3 extra capsules once when the Warden-prep objective starts (same switch rules: off by default, no ledger beyond a one-time grant record, impossible in production). New small mechanic.
  3. Implement quest M01's +3 capsules (needs the quest system, ENG work, no economy change since M01 is designed).
  4. BC rewards plus shop: blocked by DD-1 HOLD. Not recommended now.
- DES recommendation: option 1 for the demo (one number), or option 3 if the quest system is coming anyway. Neither is applied.

### F2 Warden fairness: DISCREPANCY EXPLAINED; the negative-case expectation was DES's error, not an engine defect
- ENG: three L5 starters (01, 02, 03 in that order, default formation) won 7/12 (58 %). My earlier "about 5 % at L5" was a mean over 13 team sets x 6 formations, with the player AI set to `elemental`.
- Reproduced by DES with the same real engine (`tools/balance_sim`), exactly that team: formation 01-02-03, player AI `aggressive` (the bot's "highest power card" policy), 100 runs: L4 3 %, **L5 52 %**, L6 100 %, L7 100 %. The 95 % interval of ENG's 7/12 is 28–85 %, which includes 52 %. The other five orderings at L5 win 0–8 %. At L7 the same team: 01-02-03 100 %, 02-03-01 100 %, 01-03-02 71 %, 02-01-03 62 %, 03-01-02 0 %, 03-02-01 0 %.
- Causes: (a) averaging over six formations hid that one ordering (Sprigdeer front, Mudhorn mid, Hoodfang back) is strong; (b) the player policy matters: my `elemental` profile scored worse than a plain strongest-card policy; (c) 12 trials is a wide interval.
- Meaning: the real gate is looser than DD-2d intended for a player who happens to use the best ordering: L5 can win about half the time and L6 always. For a random ordering and policy it is hard. Honest statement: the Warden's difficulty depends on formation more than on level; level 7 data stays as approved.
- Corrections: **no gameplay change**. DES corrects its own specification: the negative case "same team at L5 loses" is replaced by "same team at L4 loses (sim 3 %), and at L5 in a non-default formation loses (sim 0–8 %)", and the L5 default result is recorded as a known easy path, not a defect. ENG to rerun the negative case at L4 and at L5 with each of the six orderings (a one-line change in the test, no data change).

### F3 Duplicate-species teams: NOT a duplicate-species rule; composition and formation drive it; guidance gap
- Simulation, Warden L7, team level 7, `aggressive` player, 60 runs: 01-01-01 17 %, 02-02-02 5 %, 03-03-03 32 %, 04-04-04 78 %, 02-02-01 85 %, 03-03-01 92 %, 02-02-03 60 %; non-duplicate teams also fail: 01-02-08 0 %, 02-01-08 13 %. At team level 8 almost every composition wins (58–100 %) and at 9 all win except 01-01-02 (70 %).
- So three same-species L7 teams are weak but not hopeless, and some non-duplicate teams are weak too. The pattern is elemental coverage (the Warden fields venom, earth/armour and aqua Beasts) and order, not species repetition.
- Impact: a player who ends at L7 with a bad composition loses and, since retries are free and nothing is lost (CR-19), can level to L8 where nearly everything wins. The risk is time wasted and confusion, not a dead end.
- Smallest corrections: (1) text only, PROPOSED: extend the Warden hint H10 (`ui.hint.h10`) to "Beasts around Level 7 do best. Mix different Beast types and try another order if you lose." (no data change); (2) ENG: the D1 bot's attempts 2 and 3 should rotate all six formations, otherwise "lost three attempts" may only mean three bad orderings. No balance change is recommended.

### F4 beast_ph_08 sustain: CONFIRMED DESIGN PROBLEM for starter 02 specifically; not a general blocker
- Data: PH_Stinkbloom (flora, rare, HP 64, DEF 11); Pollen Mend unlocks at L5 (cost 2 AP, heal one ally 15 % max HP); wild level range in the forest is 2–7; the server battle has no round cap, so a stalled fight does not end by itself.
- Simulation (one Beast alone vs wild 08, 30 runs, no round-cap draws in these): vs 08 L5 and L7 the solo beast_ph_02 wins 0 % at L4–L10 (42 % only at L10 vs L5); solo 01 and 03 win 100 % vs L5 and 01 wins 7/50/97 % at L4/6/8 vs L7. Mudhorn (ATK 8) cannot out-damage a 15 % heal each round.
- Real run, starter 02: wild 08 L5 defeated it twice (28 and 44 commands); ENG's separate solo L8 run hit 900 commands without a result.
- Judgement: a healer that must be burst down is a legitimate tactical challenge for a three-Beast team (it is a rare, wild, optional fight). It is a problem because (1) one of the three free starters cannot answer it alone (a starter-parity gap, DD-2 scope), (2) there is no draw or round cap so a stall never ends, and (3) the UI gives no reason.
- Smallest corrections (none applied): (a) engine/rule: a round cap with a draw outcome for wild fights, for example 40 rounds (a rule change, ENG implements, **director approval**); (b) data: lower Pollen Mend heal 15 % to 10 % or raise its unlock to L8 (**DES data, director approval** because it touches Beast balance after DD-2); (c) none, and accept: flee works. DES recommendation: (a) first, then re-run the starter-02 journey before touching any card.

## 3. Starter beast_ph_02 blocked at step 4 and the 29–34 encounter counts
- Starter 02 is the weakest early: 5 defeats in 13 encounters (the others: 1 in 34, 1 in 29): two losses to wild Sprigdeer L3 (encounters 2 and 4), then to wild 08 L5 twice and to a wild 02 L6. The capsule shortage (F1) and the sustain problem (F4) came on top of a slow start. This is consistent with DES's earlier parity numbers (Mudhorn slowest to L8, 21 encounters vs 17). It is not new data, but it is now seen with a real run. Before the next ENG rerun: confirm with the three-opening ordering and more seeds that this is a starter-02 effect and not one seed (only one seed per starter exists).
- Starters 01 and 03 reached the Warden after 34 and 29 resolved wild encounters (26 and 24 victories, 5 and 2 flees, 1 defeat each, plus 2 captures). Compared with the earlier DES simulation (one Beast alone reaches L8 in 17–21 encounters; the team needs more because EXP is shared): 24–28 encounters for three L7 Beasts is the same order, not excessive. It is above the 12–14 encounters for one Beast at L7. I do not call it grinding; a human will find it slower (see §4).

## 4. Pacing: modeled versus measured
- The minutes (42.2, 56.8, and 25.8 when blocked) are **ENG's model**, not a measurement: 0.26 s per step, 4 s per command, 6 s per battle intro and outro, recovery from data seconds. They contain no reading, menus, party management, decisions, wrong turns, objective searching or battle-animation waiting. A human run will be longer, plausibly 1.5 to 2 times; that is my estimate, not data.
- Against the PROPOSED target (a Warden attempt at about 60 minutes): modeled 42–57 minutes leave little or no margin. Treat the target as at risk, not as met. A human playtest is the only measurement.
- Hunting lane: the bot hunts at x28–36, y36 at the forest edge, the shortest route; a player may roam more.
- Not measured at all: Godot frame pacing, battle animation time, loading, the Android device.

## 5. Summary for the director
1. **Confirmed defects:** F1 capsule loop (no source after the F5 fix; blocks starter 02 and about one in three players); F4 no round cap or stall feedback plus Pollen Mend versus starter 02. DES specification error: the L5 negative case (F2).
2. **Design decisions required (director):** capsule source for the demo (options 1 to 4 above); wild round cap (F4a); whether to touch Pollen Mend (F4b).
3. **Smallest corrections:** `starter_kit.json` capsules 3 to 5 (or quest M01 gift when the quest system lands); round cap with draw for wild fights; H10 hint text (PROPOSED); ENG test changes (rotate six formations; L4 and L5-ordering negative cases; more seeds).
4. **Needs director approval:** any change to the starter kit quantity, battle rules (round cap), Beast or card data (Pollen Mend). The Warden level 7 stays untouched; text hints and test changes need none.
5. **Still open:** D1 acceptance; Warden fairness; Godot journey and client suite verified by an independent run; human playtest; Android validation; first-session pacing.
