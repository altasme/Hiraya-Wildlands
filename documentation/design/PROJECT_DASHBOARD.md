# HIRAYA WILDLANDS: consolidated project dashboard (DES coordination)

Owner: DES. Updated 2026-12-23 (D-DES-079, H-DES-0089). Sources: the three handoff files, `decisions.md`, `decision_register.md`, `dependency_register.md`, `ENG_PLAYABLE_DEMO_ROUTE_v1.md`, test runs listed below. **Status words:** approved · in progress · implemented (written, not proven) · tested (named test passed) · blocked. A document or a commit is never "complete" by itself.

## 1. VS-1 content gate (mandatory) and how far each item is proven
| Gate item | Document-level | Automated test | Godot / browser integration | Human playtest |
|---|---|---|---|---|
| 1 playable region | layout v2 specified (`tilemap/region_ph_01_tilemap_v2.txt`) | **tested on the DES branch only**: `validate:data` 0 errors; DES checks 331/331; rules-level `checkStep` 26 548 tile pairs 0 mismatches; habitat membership (town and bridge 0 encounter tiles). **Main still runs the 96x64 layout** (suite green there). ENG suite on the v2 data: **44 failures** (old-layout test lanes, Scout facing, validate_world hub sample) | hub placeholder build works on 96x64 (ENG ZIP journey 13/13); v2 not landed | none |
| 3 habitats | 3 habitat files, zones re-cut | forest 440, river 442, cave 429 reachable encounter tiles (DES check) | forest encounter in browser journey; river and cave by route only | none |
| 8 Beasts | 8 files, validate:data pass | combat tests (ENG), DES prototype sim (supporting evidence only) | battlers shown in Godot (ART/ENG); taming blocked (below) | none |
| 24 combat cards (+ Basic Attack) | 25 files, every card used once | validate:data; K-1 card-UI check open | battle UI works; per-card UI review K-1 OPEN | none |
Overall: **not demo-ready.** No integrated v2 build, no device validation, no human playtest. Balance is not validated by simulation alone.

## 2. Work by department
| Dept | Completed (evidence) | In progress | Pending | Blocked |
|---|---|---|---|---|
| DES | tested: 331-check validator, rules-level collision proof; implemented: layout v2 data on branch, Tamer Center demo spec, art systems (spec, registry, briefs), routes file | merge of v2 data into main (needs ENG test update) | wording for objective line and post-battle panel (done: `text/prototype_strings_v1.json` ui.objective.*, ui.result.*, ui.tc.*, 100 strings, PROPOSED); Warden fairness dossier (done, simulation level); update docs that still quote 96x64 distances | none by itself |
| ENG | tested: world package G1/G2 on the hub, journey 13/13 on 96x64, 483-test suite on main | demo route D1-D6 | D3 Tamer Center interaction (spec now delivered), D4 land v2 data (see below), D5 journey to gate and Hollow | taming path (director), Warden fairness proof (DES+ENG), Tamer relocation rule KI-ENG-072 |
| ART | approved baseline Town Package v2; Tamer Center layers and lamps staged | Tamer Center Godot scene with ENG; paints the west lane | Phase B on hold, no credits | credits for further phases (director) |

## 3. Integration of layout v2 (the item that blocks the demo town)
| Step | Owner | State |
|---|---|---|
| Data applied (size, habitat rects, 155-rect cover, Angler (68,55), Scout facing down, tile map with entrance (45,50)) | DES | **implemented, tested (DES level), on branch `claude/stoic-bohr-s18sby` commit 09f6844, not on main** |
| Update ENG tests that walk the old lanes, Scout facing assertions, validate_world hub package (96x64 sample) and rerun the full suite | ENG | **pending request R-ENG-031** (routes in `tilemap/region_ph_01_v2_routes.json`) |
| Persisted player positions on tiles that are now blocked (KI-ENG-072 relocation rule) | ENG | pending |
| Merge to main | DES after the suite is green | **blocked** on the line above |
| Paint west lane, Tamer door at (45,50) in the manifest | ART | pending |
Failing groups on the v2 data: encounter_persistence 12, onboarding 7, formation 6, world 5, npc 4+2, validate_world 4, encounter_flow_ws 2, encounter 1, vs1_loop 1. Causes: 24 refused steps at lane tile (24,46), Scout facing, size and habitat assertions.

## 4. Outstanding approvals (director)
1. ~~Demo taming path~~ **APPROVED Option B 2026-12-23 (D-DES-080)**, with conditions (off by default, server-side only, VS-1 demo environment only, no BC/BE/payment/ledger/commission/reward, impossible in production; permanent taming economy not decided). 2. Sandbox payments: not authorised. 3. DD-1 BC economy and DD-3…DD-6: HOLD. 4. DR-8 loaners: HOLD. 5. ART phase credits: none authorised. 6. Handoff migration: not approved. Nothing in this list is assumed approved.

## 5. Risks and inconsistencies found
| # | Finding | Action |
|---|---|---|
| 1 | Forest is 32 steps and river 30 steps from spawn (earlier documents said 8 and 12 tiles) | **documented and walked through the real world service** (`world/v2_distances_and_play_tests.md` (on the DES branch; lands on main with the v2 data)); human pacing still to be checked |
| 2 | Warden fight: fair in simulation (L7 team: 50 % mean, a winning formation for every tested team) but needs three battle-ready Beasts and a taming path; **not demonstrated in the build** | `warden_fairness_dossier.md`; ENG full-loop test D1 with the acceptance test in dossier §6; DES owns the fix if it fails |
| 3 | ENG documents refer to entrance (46,50) | updated to (45,50) in `tamer_center_demo_spec.md`; ENG to follow |
| 4 | `design/world/vs1_region.md` and tilemap v1 describe 96x64 | superseded notes added; v1 kept as archive |
| 5 | Ambient NPC tiles are blocked on the server cover (9 tiles) while ART's registry says art-layer only | DES decision: blocked, as ART's design lists |
| 6 | Browser first-load budget headroom about 6 MB; whole-town art 44 MB | ART/ENG streaming plan (not DES) |

## 6. Test log (this session, 2026-12-23)
`npm run validate:data` 65 files 0 errors 5 warnings (before and after the data change). `check_all.sh` 331/331 and 70/70. `checkStep` over 26 548 neighbour pairs, 0 mismatches. Full vitest with Postgres 16 on v2 data: failures as in section 3; on main (96x64) last known 483 pass. Human playtest: none. Device validation: none.

## 7. Update 2026-12-23 (D-DES-079)
Objective line, post-battle panel, Tamer Center and signpost wording written (PROPOSED, never approved by the director). Recovery times are marked PROPOSED beside the CLIENT-APPROVED items in `ux/tamer_center_demo_spec.md` §8. ENG has the new routes (`region_ph_01_v2_routes.json`, encounter-free variants). Merge of the v2 data waits for ENG's test update (R-ENG-031); nothing else changed.

## 8. Update 2026-12-23 (D-DES-080)
R-ENG-023 approved (Option B). The Warden fairness item stays **OPEN**: `warden_fairness_dossier.md` §6 is the authoritative acceptance specification, not evidence. Required: ENG full-loop proof D1 (nine steps, encounters and in-game minutes recorded) plus the negative cases; then human playtest, Android validation and first-session pacing, all still open. The Warden L7 data is not to change without director approval; no economy change to force a pass. ENG also owns R-ENG-031 (44 failing tests).

## 9. Update 2026-12-23 (D-DES-081)
Director directive: prove the loop. DES: D1 review table and human observation sheet ready (`playtest/vs1_loop_observation_sheet.md`); row 41 stays walkable. Layout v2 is on main (ENG); DES re-verification of the full suite is still pending. Proof levels: document yes; automated D1 not delivered; Godot walk not reviewed by DES; human none.

## 10. Independent verification of main 3f20d92 (2026-12-23, DES, D-DES-082)
| Level | Result | Evidence |
|---|---|---|
| Automated, server | **PASS**: 50 test files, 519 passed, 1 todo, 0 failed (Postgres 16, `REQUIRE_DB=1`, run by DES on a clean checkout of main) | `vitest run` at repo root |
| Data validation | 65 files, 0 errors, 5 warnings | `npm run validate:data` |
| DES world checks | 331/331 against `data/` (v2), 70/70 superseded v1 | `art_systems/check_all.sh` |
| Automated, client (Godot/GdUnit4) | **NOT RUN by DES**: no Godot in this container; relies on ENG's report | open |
| Demo taming switch, D1 full loop | **NOT DELIVERED**: no demo-taming code or D1 evidence on main yet | `git grep` found none; D1 verdict withheld |
| Godot integration (Tamer Center scene, walk) | ENG evidence exists in `review/`; not reviewed by DES in the engine | open |
| Human playtest, Android validation, first-session pacing | none | **open** |
Cleanup: `documentation/handoff/des/` removed from main in 3f20d92 on the director's order (repository cleanup only; the handoff migration is NOT approved; branch copies preserved).

## 11. Proof levels, kept separate (2026-12-23, D-DES-083)
| Item | Document | Automated (server/data) | Godot (engine) | Human |
|---|---|---|---|---|
| Layout v2 world data | done | **verified** (519 tests, 331 checks; not proof of a playable build) | Tamer Center scene ENG-reported, DES not reviewed | none |
| Demo taming switch (R-ENG-023) | approved, D-DES-080 | **not built** | not built | none |
| D1 nine-step loop and 4 negative cases | spec: dossier §6 | **not delivered** | not delivered | none |
| Warden fairness | dossier | simulation only | none | none: **OPEN** |
| Forest 32 / river 30 steps | done | scripted walks passed (scratch) | none | none |
| Client suite | n/a | ENG-reported only; not independently run | n/a | none |
| Android | n/a | none | none | **OUTSTANDING** |
DES acceptance review (Part A of `playtest/vs1_loop_observation_sheet.md`) stays empty until ENG supplies evidence per step. Pacing and bottleneck review will compare ENG's encounters and minutes with the PROPOSED targets (Warden attempt about 60 min; flags in Part A).

## 12. VS-1 content gate check against data (2026-12-23, D-DES-084; DES-05 of the director's directive)
| Gate item | Required | Found in `data/` (document and data level) | Implementation proof |
|---|--:|---|---|
| Playable region | 1 | 1 (`region_ph_01`, layout v2 96x70) | server walks only; Godot journey unreviewed by DES |
| Habitats | 3 | 3 (forest, river, cave), zones in the region file | server |
| Beasts | 8 | 8 | taming path of all 8 not demonstrated |
| Combat cards | 24 | 25 files = 24 + Basic Attack | server |
| NPC Tamers incl. Warden | 3–4 | 4 (Scout, Angler, Prospector, Warden) | Warden fight not demonstrated in the build |
| Discovery locations | 2 | 2 (Eel Pool, Glimmer Hollow) | Hollow not reached in a build |
| Tamer Center | 1 | exterior and entrance in data; screen spec delivered | Godot scene ENG-reported; function not built |
Three separate states per item (D-DES-085): **defined** = present in data; **integrated** = present and functional in the running game; **accepted** = independently verified against requirements.
| Gate item | Defined | Integrated | Accepted |
|---|---|---|---|
| Region, 3 habitats | yes | not confirmed by DES (server walks only; Godot unreviewed) | no |
| 8 Beasts, 24 cards | yes | partly (battle and capture exist; taming of all 8 not demonstrated) | no |
| NPC Tamers incl. Warden | yes | Scout and others encounterable in server; Warden fight not demonstrated | no |
| Discovery locations (2) | yes | not demonstrated in a build | no |
| Tamer Center | exterior, entrance, spec | scene ENG-reported; screen functions not built | no |
Content is present at document and data level. This is not playtest readiness: the gate needs the D1 build, Godot evidence and human validation.

## 13. D1 server-level evidence review (2026-12-23, D-DES-086) — `playtest/d1_server_evidence_review.md`
| Level | State |
|---|---|
| Document | review written; dossier negative case corrected (L5 to L4) |
| Automated (server) | ENG evidence 00ae2b9 **reproduced by DES** on main 056537f: 14 tests pass, JSON identical (34/13/29 encounters; 42.2/25.8/56.8 modeled minutes) |
| Godot | **not reviewed**; client suite and Godot journey not independently run |
| Human | none; Android none |
Findings: F1 capsule loop defect (needs director: starter kit 3 to 5, or demo grant, or quest M01); F2 explained (default L5 ordering wins about 50 %, DES expectation was wrong, no change); F3 composition and formation not duplicates (hint text and ENG test change); F4 Pollen Mend vs starter 02 and no wild round cap (needs director). **D1 acceptance: OPEN, no verdict. Warden fairness: OPEN.** Minutes are modeled, not measured; the 60-minute target is at risk.

## 14. Director decisions on D1 findings F1–F4 (2026-12-23, D-DES-087): approved is not implemented
| Item | Approved | Document | Automated (server) | Godot | Human |
|---|---|---|---|---|---|
| F1 kit 5 capsules (staging/demo only; production economy untouched) | yes | `starter_kit_spec.md` §9 | **ENG implemented** `starter_kit_demo.json` behind the demo switch; shipped kit unchanged; in ENG's 18-run matrix (DES has not rerun it) | – | – |
| F2 negative cases L4 and L5 non-default; L5 default = known easier path; Warden L7 unchanged | yes | dossier §6 and observation sheet corrected | ENG rerun (R-ENG-034) not done | – | – |
| F3 hint H10 approved text | yes | strings updated, status APPROVED | not in client yet | – | – |
| F3 six-formation rotation in the bot | yes | requested | **not done** (R-ENG-034) | – | – |
| F4 40-round wild-only cap with draw | yes | `combat/wild_round_cap_spec.md` written | **not implemented** (R-ENG-033), 9 tests listed | – | – |
| Pollen Mend 15 % / L5 | unchanged | recorded | – | – | – |
D1 acceptance and Warden fairness remain OPEN. Open item: the production starter kit must be re-decided before any production launch.

## 15. DES completion update for the director (2026-12-23, D-DES-088)
**Completed and verified by DES (document and data level; server reruns where stated):** layout v2 data live on main with 331/331 world checks; server suite 519/519 on main 3f20d92 (DES rerun); D1 evidence 00ae2b9 reproduced; director decisions F1–F4 recorded; wild round-cap draw spec written (`combat/wild_round_cap_spec.md`) so ENG is unblocked; wording for objective line, result panel, Tamer Center, signposts (PROPOSED) and the approved Warden hint; observation sheet for the human playtest.
**Reviewed in this update (ENG's refreshed D1 evidence, dce5ec6, server level, 18 runs; DES has NOT rerun the new matrix):** 13 of 18 runs finish all nine steps (12 within three Warden attempts); 3 blocked at step 4 (capsules: 1 of 9 with the 5-capsule kit, 2 of 9 with 3); 2 blocked at step 9 (starter 03 seed 4000, team 03/08/01 at L7 lost all six formations). Negatives: L10 single 0/12 wins, L4 1/12, L5 all six formations 2/24 (default ordering 2/4), switch off and production refusal pass. Modeled minutes 32–67, not measured.
**DES reading of the two step-9 blocks:** my engine simulation gives that same team 53 % in the 03/08/01 order and 100 % in 08/03/01 (aggressive policy, 60 runs), but ENG's bot lost 08/03/01 in 13 commands. Player policy (target choice, support cards, Defend) therefore dominates. The bot is a pessimistic player, so its win rate is a lower bound; a human may do better or worse. Not called a defect. Requested: the bot's command trace for that run (R-ENG-035) and a capture sensitivity run at 25 % HP.
| Remaining DES task | State | Blocker |
|---|---|---|
| Independent review of the Godot journey and ZIP | ready, waiting | ENG delivery (Godot journey, ZIP) |
| Fill Part A of the observation sheet | empty by rule | ENG evidence for the full journey in Godot |
| Cherry-pick any held data | none held now (kit handled by ENG) | – |
| Verify town layout, NPC points, discovery routes in the live game | document and server level done (13 routes walked); live Godot walk not reviewed | ENG live Town v2 build |
| Content integrated vs accepted (8 Beasts, 24 cards, 4 Tamers, 2 POIs, Tamer Center) | defined yes; integrated and accepted not confirmed | ENG Godot journey |
| Wild round cap | spec done | ENG R-ENG-033 (implementation) |
| Human playtest, Android | outstanding | build, testers, device |
Open director items: production starter kit; Pollen Mend reassess after cap and reruns; Warden/NPC round cap (not approved); DD-1, DD-3…6, DR-8, ART credits (none), handoff migration, sandbox payments.

## 16. Client suite independently run by DES (2026-12-23, D-DES-089)
Godot 4.8-stable (pinned build from `tools/setup_godot.sh`, hash-verified) + gdUnit4 on main `13dc166`..`db3f5f3` checkout: `cd client && godot --headless --import` then `GODOT_BIN=... ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test`: **245 test cases, 0 errors, 0 failures, 0 flaky, 0 skipped, 0 orphans** (output kept in the DES scratchpad, not committed). This is automated client level (unit and scene tests in headless mode): it is **not** a Godot journey, not human play and not Android. ENG's client-suite report is now independently reproduced; the full-journey Godot evidence is still outstanding.
Director's boundaries recorded (D-DES-089): production starter kit stays 3 + 1 and the 5-capsule kit is demo-only; no change to Pollen Mend, Beast stats, Warden level or card values without new evidence and explicit approval; the 40-round cap is wild-only (not Warden, NPC, POI-guard or PvP); no handoff files created or migrated; Warden investigation closes only after ENG's command trace and the 25 % capture sensitivity run (not yet delivered; no recommendation before that).

## 17. Godot e2e run by DES (2026-12-23, D-DES-090)
`tools/world_e2e.sh` on main (real server + real WorldScene, xvfb, software GL): wild 1 failure, npc 2, poi 0. Cause: fixtures from the old layout, not the game (see `DES_CAPABILITY_DEPENDENCY_REPORT.md` §2); with a tested four-line fixture change all three pass. Level: Godot, scripted, software GL. Not the D1 journey, not human, not Android. ENG to apply the fixture change.

## 18. DES one-command check (2026-12-23, D-DES-092)
`tools/des_check/des_check.sh [--server] [--client]` on main: data 66 files 0 errors; world 19 groups; assets 0 errors (8 warnings, rigs absent by design); DES world checks 331 + 70 pass; **VS-1 content gate 99/99 at data level (defined)**; server suite pass; client suite 245 cases 0 failures. Content is **defined** and automated checks pass; **integrated** and **accepted** remain unconfirmed until the Godot journey and human playtest.

## 19. DES world acceptance walks (2026-12-23, D-DES-093)
`tools/des_check/des_check.sh --walk`: 20 checks through the real WorldService on layout v2 (13 routes, Tamer Center, row 41, gate, NPC occupancy, edge and water, no town encounters) all PASS. Level: automated server. The Godot-level equivalents stay in Part D of the observation sheet and are not filled.

## 20. DES automation status (2026-12-23, D-DES-095)
`tools/des_check/des_check.sh --walk`: validators, DES world checks (331 + 70), content gate 120 checks (data), world walks 20 and encounter regression 4 (server). Acceptance matrix: Godot column **not evidenced for all of D1–D10**. Warden: simulation shows the blocked team winning 100 % in one formation under every engine profile; the bot failure is most likely play, pending ENG's trace. No value changed; lock active.
