# VS-1 playtest plan (DES-013)

Owner: DES. Date: 2026-12-21. Status: **PROPOSED** (needs director approval of recruitment, schedule and budget). Companion: `vs1_survey.md` (survey, observation sheet, consent text).
Nothing here changes a rule. It says what to measure, how, with whom, and which pass/fail result feeds which open decision.

## 1. Purpose
1. **Exit criteria (GDD §2.2, P):** the full loop (create Tamer → explore → encounter → capture → tame → battle → level → harvest) completes on **Windows and Android**; ledgers reconcile; combat has automated tests; **3 outside playtesters complete the loop**.
2. **Calibrate** the TBD and PROPOSED values the sim could not settle (§3): BC amounts, capsule price, pacing, fight length, challenger difficulty, recovery times.
3. **Find UX failures** in the six flows of `documentation/design/ux/` and in the quests.
4. **Fun check:** does the loop feel good before content volume is added? (Ranked risk 2 and 3, CLAUDE.md §5.)

## 2. Preconditions (build readiness; ENG/ART deliverables)
| Needed | Source | Needed for |
|---|---|---|
| Server (dev/test) with real `data/`, accounts, battles, captures, payments in **sandbox** (D-31): no real money moves | ENG-006…010 | everything |
| Overworld with the three habitats, hub and Tamer Center (placeholder art is acceptable) | ENG-011/12, ART | exploration |
| Taming and harvest working end to end; both ledgers reconcile | ENG-007, harvest task | exit criteria |
| Starter pick, capture, quest tracker | UX docs, R-DES-008 | tasks 1–7 |
| Telemetry event log (§6) | ENG (new request R-DES-009) | metrics |
| Windows build and Android APK | ENG | exit criteria |
| A **seeded test account** tool (a staff-only command to set Beast levels, give BC, give capsules) | ENG | session B |
| Feature flags: `payments_enabled` on **sandbox only**; `withdrawals_enabled` off | ENG | safety |
| `item_capsule` and a capsule source (shop price or grant); without it capture cannot be tested past the first catch (desk test DT-04) | DES-008 phase 2, ENG | capture, quests |
Until these exist the plan can run only as a **paper/desk test** (§9), which is useful but does not satisfy the exit criteria.

## 3. What each open item needs from the test
| Open item (KI/Q) | Question for the test | Metric | Proposed pass band | Feeds |
|---|---|---|---|---|
| Pacing B3 (30 battles/h, 1.15 enemies, 80 s + 5 s/round) | Are real battles per hour near the model? | median battles/hour, seconds per battle | 20–40 battles/h; battle 60–150 s | KI-DES-015 (L30 target), economy |
| Time to L10 (KI-DES-015) | How long to the first harvest-eligible Beast? | wall-clock minutes to first L10, battles to it | model: ~49 forest battles for 3 Beasts to L10 (≈ 1.6 h); real within ±40 % | L30 target, EXP yields |
| Fight length (KI-DES-017) | Do fights drag? | rounds per battle by level; players' "too long" answers | median ≤ 12 rounds at L10; ≤ 20 % of fights called "too long" | round-40/length fix |
| Stalemate (KI-DES-012) | Do players hit the round cap or stall? | share of battles reaching round 30+ | < 2 % | round-40 candidate |
| Determinism (KI-DES-016) | Does it feel scripted? | survey Q on "outcomes felt predictable"; formation changes before a retry | ≤ 30 % say "felt scripted" | variance widening |
| Regular NPCs (vs1_region §7) | Are Scout/Angler/Prospector in the 60–80 % band for humans? | first-attempt win rate per NPC | Scout ≥ 70 %, Angler/Prospector 55–80 % | NPC levels |
| Warden (KI-DES-021) | Is the Warden fair for a typical player? | first-attempt win rate; attempts to win; Beast levels at attempt | first attempt 30–60 %; ≤ 3 attempts for ≥ 80 % of testers; no tester stuck > 30 min | Warden level, recommended-level hint, gate rule |
| Party cap 3 (D-DES-016) | Do players understand and accept it? | survey Q; confusion events | ≥ 80 % understand without help | wording |
| BC amounts (KI-DES-018, R ≈ 50 BC) | Is BC income useful but not trivial? | BC earned per hour, items bought, potions used, BC left unspent | after 60 min of play the tester's BC covers 1–3 capsules, and ≥ 70 % answer 4–5 on S16 ("enough BC to buy what I wanted") without hoarding more than 10 R unspent | R, capsule price, potion price check |
| Capsule price (TBD) | Is capture cost felt as fair? | capsules per captured Beast, capture success rate by HP band, captures per hour | 1.5–3 capsules per capture; 2–4 captures/hour | capsule price |
| Healing Potion 30 % (P) and recovery 30 s / 2 min (P) | Do players use Tamer Center or wait? | potion uses per hour; recovery waiting time; "recovery annoying" answers | ~1 potion/hour; ≤ 25 % call recovery annoying | heal %, recovery times |
| Encounter rate (GDD §5.1) | Does it feel too frequent or rare? | steps per encounter | 6–14 (model 9.2); ≤ 20 % call it wrong | habitat base %, pity |
| Cave range 5–12 (KI-DES-019) | Do players capture L10+ wild Beasts and harvest at par? | wild levels captured; any harvest of an un-levelled capture | count only (no pass band) | cave range |
| Q-W1 (Volt/Arcane wild) | Do players enjoy Sparkeel/Glimmerbat? | survey; usage in teams | informational only: this is a client question | Q-W1 evidence |
| Starter balance | Is any starter chosen by > 60 % or losing the early game? | starter pick share, first-5-battle win rate by starter | no starter < 80 % first-5 win rate | starter stats |
| Harvest flow | Do players understand permanence? | survey; hold-to-confirm completion; cancels; mistaken harvests | 0 mistaken harvests; ≥ 90 % can state it is permanent | harvest UX |
| Taming purchase (sandbox) | Do players understand the price and the state? | tasks completed; waiting-state confusion | ≥ 90 % complete without help | taming UX |
| Quests (vs1_quests) | Do players know what to do next? | quest log opens; time idle with no objective; abandoned quests | idle > 3 min with no objective: ≤ 10 % of sessions | quest hints |

## 4. Participants
| Group | Count (P) | Rule |
|---|---|---|
| Exit-criteria testers | **3 outside** (not on the team, not acquaintances of the developers if possible), +2 reserves | GDD §2.2 |
| Calibration testers | 5–8 total including the 3 | enough for the §3 bands as rough evidence, not statistics |
| Mix | at least 2 who play creature-collection or RPG games, at least 1 who does not; at least 1 on Android; at least 1 on Windows | |
| Eligibility | 18 or older; consent signed | no minors in VS-1 |
| Staff observers | DES (observation sheet), ENG on call, ART optional | |
No payment for performing in-game actions beyond the testers' agreed thank-you; **no real money is ever requested or moved** (sandbox only).

## 5. Sessions
| Session | Length | Account | Tasks |
|---|---|---|---|
| **A: first hour** | 75 min (60 play + 15 survey) | new account | create Tamer, pick starter (sandbox payment), explore forest, battle, capture, (tame in sandbox), quests M01–M04, one Tamer fight (Scout) |
| **B: the whole loop** | 60 min + 15 survey, within 7 days of A | seeded: 3 Beasts at L9–10 with 20 capsules and 1,000 BC | reach the Warden (quest M05), capture in the cave, tame (sandbox), battle, **harvest one L10 Beast** (confirm flow), check wallet |
| **C (optional)** | 45 min | seeded at L25–30 | fight length, stall rate, L30 harvest view (no real harvest: staff reset) |
Reasons for B: pacing says 3 Beasts to L10 takes about 1.6 h, so the exit loop cannot finish in A. Testers do **not** receive real BE; harvest credits a test BE ledger that is wiped.
Cross-device check: at least one tester plays A on Windows and B on Android (same account) to test sessions and state.

## 6. Instrumentation (ENG request **R-DES-009**, new)
Server events only; client sends nothing the server cannot verify. Each row: pseudonymous `tester_id`, server time, session id.
| Event | Fields |
|---|---|
| `battle_end` | kind (wild/npc), npc id, outcome, rounds, player levels, party size, formation, enemy composition, capsules used, HP lost %, draw |
| `capture` | species, level, hp %, chance, capsule count, success |
| `encounter` | habitat, steps since last, species, level |
| `purchase` | sku, status transitions, time to paid (sandbox) |
| `harvest` | level, rarity, confirm started/cancelled/completed, hold duration |
| `recovery` | beasts, duration, item used |
| `quest` | id, step, status, time |
| `bc_ledger` | amount, reason, balance after |
| `ui_event` | screen opened/closed, errors shown, time on screen (no raw input text) |
Reports (DES): a one-page summary per tester and a pooled table matching §3. Privacy: tester ids are pseudonyms; names and emails stay with the director; logs are deleted 90 days after the report (P, director to confirm).

## 7. Method
1. **Before:** consent (see survey file), short background questionnaire (3 min), no tutorial from staff.
2. **During:** think-aloud encouraged; the DES observer notes time-stamped issues using the observation sheet; staff **only help when a tester is stuck > 5 minutes** and log it as a failure of the game, not the tester.
3. **After:** survey (10 questions, mixed), five-minute interview ("what felt unfair, what felt slow, what would you change").
4. **Severity scale:** S0 blocks the loop · S1 loses progress/money or misleads · S2 slows or confuses · S3 polish. S0/S1 end a session and go straight to ENG.
5. **Safety:** testers are told sandbox purchases are fake; the test build shows a "TEST BUILD – no real payments" banner; the payment adapter is sandbox only.

## 8. Decision rules (what DES does with results)
| Result | Action |
|---|---|
| A §3 metric outside its band for ≥ 3 of 5 testers | open or update a KI; propose a PROPOSED value change; **no** CA value changes; the director approves |
| S0 or S1 issue | ENG fix before the next session; re-test that step |
| Warden first-attempt win rate < 30 % or > 70 % | change the recommended level hint or gate; consider a level-scaled challenger (KI-DES-021) |
| A tester completes the loop | counts toward the exit criterion (3 outside testers) |
| Evidence that touches a client question (Q-W1, Q-B3, Q-E1…) | write it into `client_questions.md` as evidence; the client decides |
| Cultural concern raised by a tester | flag to the director, `[VERIFY]` the source, change text if needed |
Exit criteria are met when: 3 outside testers complete the loop (one on each platform at least once), reconciliation runs clean after each session, the combat automated tests pass, and no S0/S1 remains open.

## 8b. DD-2 validation targets (D-DES-070)
DD-2a to DD-2e are director-approved for VS-1 on **simulation evidence only** (600 simulated accounts, DES engine runs). The numbers below are **targets to check in the first external playtest, not proof of balance.** A metric outside its band for 3 of 5 testers follows the §8 rules (open or update a KI, propose a value change, the director approves).
| Target (simulation value) | Playtest band | Source |
|---|---|---|
| First guided fight won by the player (100 % in all three starter paths) | at least 4 of 5 testers win it within the 3 attempts | `starter_parity.md` §5 |
| Losses in the first ten wild fights: Sprigdeer 3.2, Mudhorn 4.2, Hoodfang 3.8 | each starter's average between 2 and 6; no starter more than 2 above another | §5 |
| Longest loss streak in the first ten: 2.4 / 3.1 / 2.9 | at most 4 for 4 of 5 testers | §5 |
| Median wild encounters to level 3: 3; to level 5: 7–8 | to level 3 within 2–6; to level 5 within 5–12 | §5 |
| Warden first-attempt win at the recommended level 7: about 50 % (L6 24 %, L8 72 %, L9 91 %) | pooled 30–60 % at level 7 (rule in §8: below 30 % or above 70 % changes the hint or gate) | §10.3 |
| Every wild habitat encounter shows exactly one Beast (DD-2e) | 100 % of observed encounters | `habitat_encounter_spec.md` §4 |
| Tester perception: first hour felt fair for the chosen starter (survey) | no starter rated clearly worse than the others | `vs1_survey.md` |

## 9. Desk test (can run now, before a playable build)
**Status 2026-12-21:** partly run by DES alone: see `desk_test_report.md` (ID, value, wording and pacing checks done; the two-person checks are still open).
Using `tools/balance_sim` and `documentation/design/ux/`: (1) walk the six flows with a non-team reader against the wireframes; (2) read the quest chain aloud; (3) have two people play a paper battle with the cards table to check readability; (4) check the BC/potion/capsule arithmetic with real R ratios. Output: S2/S3 issues only; no exit-criteria credit.

## 10. Roles and schedule (P)
| Role | Owner |
|---|---|
| Recruit, consent, scheduling | director (or delegate) |
| Observation and survey | DES |
| Build, accounts, seeded accounts, telemetry, fixes | ENG |
| Art blockers | ART |
Suggested timing: desk test now; **dry run** with staff once the build has the full loop; sessions A/B within one to two weeks; report within 3 working days of the last session. Dates TBD with the director.

## 11. Risks
| Risk | Mitigation |
|---|---|
| Build not ready for the harvest step | seeded account for session B; flag as exit-criteria risk |
| Small sample | treat §3 bands as rough; repeat after changes |
| Testers pressured to finish | tell them they may stop; stuck-help rule |
| Telemetry missing | manual observation sheet is the fallback |
| Testers share the test account | accounts are per person; test BE is wiped |
| Real-money confusion | sandbox banner; consent states it |

## 12. Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-013: created |
