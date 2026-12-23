# Warden progression: is the fight fair? (R-ENG question 2, director item DES-2)

Owner: DES. 2026-12-23. D-DES-079, H-DES-0089. Evidence level is stated for every claim. **Simulation evidence is supporting evidence only; fairness is not demonstrated until the full loop is played in the build (ENG D1) and by human testers.** No data was changed for this dossier.

## 1. What "fair" means here
Approved: Warden L7 and the hint "around Level 7" (DD-2d, D-DES-070; hint wording H10 stays PROPOSED); defeating the Warden once opens the gate (quest M05). PROPOSED targets to check in the first playtest (`playtest/vs1_playtest_plan.md` §8b): first attempt wins 30–60 % at the recommended level; at most 3 attempts for at least 80 % of testers; nobody stuck longer than 30 minutes. A loss costs nothing (CR-19: no Beast, BC or BE lost).

## 2. The fight (data, `data/npcs/npc_ph_04.json`)
Three Beasts, all L7: species 03 PH_Hoodfang (front: Venom Spit, Fang Strike), species 06 (mid: Plate Bash, Iron Guard) and species 04 (back: Tail Lash, Splash Dash); rematch mode once; the player brings up to 3 Beasts and chooses the formation.

## 3. Real-engine result on the current data (SIMULATION, `balance/npc/warden_level.ts`, 10 runs per formation, 13 team sets x 6 formations)
| Player level (3 Beasts, same level) | mean win % | sets that have at least one winning formation |
|--:|--:|--:|
| 5 | 5 | 15 % |
| 6 | 24 | 77 % |
| **7** | **50** | **100 %** |
| 8 | 72 | 100 % |
| 9 | 91 | 100 % |
| 10 | 99 | 100 % |
Reading: at the recommended level the average formation wins half the time and **every tested team has a formation that wins**, so the fight rewards choosing the formation (first-attempt band 30–60 % met in simulation). With one or two Beasts the fight is not winnable (0 % with one Beast at every level up to L13; with two Beasts 0 % up to L7, 3 % at L8, 27 % at L9 and 89 % only at L11, `balance/out/final_gate_party.md`): the design **requires three battle-ready Beasts**.

## 4. Can a player be L7 with three Beasts? (SIMULATION, 600 accounts, `balance/out/final_C.md`, `bc_session.md`)
- EXP to reach L7 is 666 cumulative per Beast (formula 20 + 6 L²); EXP is split among surviving participants (CR-18, PROPOSED).
- One Beast alone reaches L5 in a median of 7–8 encounters and L8 in 17–21; after 10 encounters the median level is 6 (4–7) (`bc_session.md`). L7 therefore falls near encounter 12–14 for the Beast that fights every time (interpolation, not a run).
- The two other Beasts must be captured and tamed and then levelled; they start at the wild level (2–7) and level only when fielded. With EXP split between three, the team needs roughly 3 x 666 EXP. This is the slowest part and **depends on a taming path that does not exist in the demo yet** (R-ENG-023, director decision: ENG proposes a demo-only switch).
- Pacing target (PROPOSED): Warden attempt at about 60 minutes.

## 5. Conditions that make it fair (all must hold in the build)
1. A taming path exists for the demo (director). 2. The party screen and add-to-party exist (ENG D2). 3. Beasts recover at the Tamer Center (spec delivered, ENG D3). 4. The objective line tells the player to build three Beasts (strings `ui.objective.party`) and the Warden dialogue states the level (H10). 5. A lost Warden fight loses nothing and can be retried.

## 6. Acceptance test for the demonstration (authoritative per director 2026-12-23; ENG D1 builds it; this is a specification, not evidence)
Director's required progression: (1) new account gets the free starter; (2) guided first encounter completed; (3) first six wild encounters use the early band; (4) starter developed, two more Beasts captured; (5) all three tamed through the approved demo path (R-ENG-023 Option B) and levelled by field use; (6) team level 7 or above; (7) recovery at the Tamer Center; (8) Scout defeated, Warden challenged; (9) Warden defeated within three attempts, gate opened, Glimmer Hollow reached. Record encounters and in-game minutes. Run the negative cases. Do not change Warden L7 data or the economy to force a pass.

Scripted server-level playthrough with the real data, seeded: new account, free starter, guided fight (wins), early band (first six wild encounters L2–3), fight forest encounters until one Beast is L5, capture two wild Beasts and tame them through the demo path, level them by fielding them, reach team level 7 (all three at L7 or above), recover at the Tamer Center, defeat the Scout, then challenge the Warden with the best formation. Pass: Warden defeated within 3 attempts, the gate opens, the Hollow is reachable (route walk). Negative cases: one Beast at L10 cannot win; the same team at L4 loses, and the same team at L5 in a non-default formation loses (director D-DES-087). The default L5 ordering (Sprigdeer front, Mudhorn mid, Hoodfang back) wins about half the time: a **known easier path, not a defect**; Warden L7 data unchanged. Report the encounters and in-game minutes used. Separate human playtest still required.

## 7. If the proof fails
DES owns the fix (candidate levers, none applied): Warden level 6 (50 % at team L6 instead of L7), a level hint of 6, higher EXP yield for the early band, or a third free capsule. Any such change needs the director's approval because DD-2d fixes Warden L7.

## 8. Status
| Item | Level | State |
|---|---|---|
| Win rates by level | simulation, real engine | **tested** (reproduced 2026-12-23) |
| Path to L7 in encounters | simulation (single Beast) plus interpolation | **partly tested** |
| Three-Beast party reachable in the build | needs demo taming switch (**approved**, ENG to build) and party screen | **blocked on ENG** |
| Full-loop playthrough in the build | ENG D1 | **not built** |
| Human first-attempt rate | playtest | **not run** |
