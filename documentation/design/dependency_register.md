# Shared dependency register (VS-1), started by DES 2026-12-22 (D-DES-063)

Purpose: one place where a blocker is named, owned and dated. **Each department adds and updates only its own rows** (in its own handoff or by a DES-neutral "From X" line); DES never edits ENG or ART files. Format: ID · what is blocked · what is needed · owner of the answer · who is waiting · state. Rule: when a row needs the director, only the affected work stops; unrelated approved work continues.
| ID | Blocked work | Needed | Answer owner | Waiting | State (2026-12-22) |
|---|---|---|---|---|---|
| DEP-01 | all starter data | DD-2a…e | director | DES, ENG | **closed 2026-12-22: all five approved (D-DES-070)** |
| DEP-02 | ART/ENG placement and paths | approve the tile-level layout (PS-3) | director | ART, ENG | **conditionally approved 2026-12-22; ENG confirmation DEP-21** |
| DEP-03 | ART NPC production plan | N-A (layered) or N-B (flattened) NPC sprites, credits | director | ART | open |
| DEP-04 | starter kit active; capture for a new account | go-ahead for `data/economy/starter_kit.json`; trigger amendment | director | ENG | open (R-ENG-019) |
| DEP-05 | ENG reason texts | approve or edit PROPOSED texts (decision_report §5) | director | ENG | open (R-ENG-016) |
| DEP-06 | Tamer Center painted exterior | approve roof taper and footprint ruling | director | ART | open (R-ART-036) |
| DEP-07 | NPC sprites loader | NPC frame 96×128, facings, ground method, zoom | ENG, ART | ART | open (R-ART-037) |
| DEP-08 | bridge/Scout encounter behaviour | OPEN-2 answer | ENG | DES | open |
| DEP-09 | taming wording while payments off | OPEN-5 | ENG, director | DES | open |
| DEP-10 | optional labels | OPEN-6 | ENG | DES | open |
| DEP-11 | capture hint/harvest eligibility of a purchased starter | OPEN-3 | client | DES | open |
| DEP-12 | card dock layout | ENG-1…5 measurements, Redmi 14C | ENG | ART, DES | open |
| DEP-13 | battlefield composition | R-ENG-015 revisit | director | DES, ENG | paused (D-DES-059) |
| DEP-14 | BC economy, NPC and POI BC rewards, capsule price | approve complete figures | director | ENG | HOLD (DD-1) |
| DEP-15 | B-3 reader test | readers, observer, schedule | director | ART | deferred (D-ART-056) |
| DEP-16 | final acceptance | integrated build; Windows run; Redmi 14C run; human playtest | ENG, director | all | not started |
| DEP-17 | Warden fight for a new player | answered as a proposal: sandbox route (see DEP-19) | director | DES | proposal made 2026-12-22 |
| DEP-18 | KI-DES-048 closing | DES confirms `data/onboarding/onboarding_vs1.json` equals spec §3 | DES | ENG | **closed by DES 2026-12-22: identical** |
| DEP-19 | sandbox taming route for the Warden gate | director authorisation (conflicts with X-3), then ENG build | director | ENG, DES | open (`browser_first_rulings.md` §3) |
| DEP-20 | browser build budget, hosting, iOS scope, tap-to-walk, single-thread export | BQ-1…BQ-5 | ENG, director | DES, ART | open |
| DEP-21 | ENG confirmation of the PS-3 layout (collision, OPEN-2, load size) | confirmation list `browser_first_rulings.md` §1 | ENG | DES, ART | open |
| DEP-22 | richer town design | ART complete masterplan with footprint sheets (`art_first_town_assessment.md` §2, §8) incl. asset count, cost, credit estimate, file size | ART | DES | not received; DES review starts on receipt |
| DEP-23 | town scope | Q1–Q6 | director | ART, DES | **answered 2026-12-22 (D-DES-072): envelope T2 approved; revised map still needs approval** |
| DEP-24 | server collision for water, obstacles and Tamer Center | DES writes `blocked` rects into region data after approval; ENG verifies | DES, ENG | ENG | not started (needs director approval of the layout) |
| DEP-25 | server collision for the current approved layout | approved and applied on the DES branch (1971041), **held from main**: 26 server tests fail because ENG test lanes (forest row y=30) cross tree clusters; ENG moves them to a clear lane (y=46) and re-runs the suite (R-ENG-030), then DES cherry-picks to main | ENG | DES, ART | **open: held** |
