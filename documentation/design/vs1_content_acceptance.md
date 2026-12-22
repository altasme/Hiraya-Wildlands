# VS-1 content acceptance checklist — gate for the first external playtest (D-DES-039)

Owner: DES. Date: 2026-12-22 (readiness stages added). Master: `vs1_content_package.md`. The playtest starts only when every **MUST** row is **PASS** (director, 2026-12-21). Status values: PASS (checked, with who/how) · OPEN (not yet checked or not built) · BLOCKED (named dependency) · N/A. Rows I (DES) ran today say how; no row is PASS on trust.
Severity of a failed MUST: S0 build unusable · S1 loop cannot finish · S2 wrong or confusing · S3 polish.

## A. Content counts and data (automated where marked)
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| C-1 | 8 Beast species, 3 habitats, 24 cards (+ Basic Attack), 6 statuses, 4 NPCs, 2 POIs, 1 region | `npm run validate:data` and file counts | DES| D | **PASS** 2026-12-21: 63 files, 0 errors, 5 intended warnings; counts 8/3/25/6/4/2/1 |
| C-2 | Every card is used by exactly one Beast, every Beast has 3 cards unlocked L1/5/12 | script over `data/` | DES| D | **PASS** (24 unique cards, 0 unused except Basic Attack) |
| C-3 | NPC rosters only use cards unlocked at their level | script over `data/npcs/` | DES| D | **PASS** (all 4 rosters, levels 4–8) |
| C-4 | Taming prices ₱300/₱600/₱1,500 match the CA table; no price in client code | `data/economy/taming.json`; grep client | DES/ENG| D | PASS (data); client grep OPEN |
| C-5 | No placeholder-only value is shown as final: every `PH_` name labelled or hidden per DD-3 | UI review | ENG/DES| D | OPEN (DD-3) |
| C-6 | No `TBD` economy value is guessed: `be_to_php`, referral fields stay `null` | validator warnings = 5 | DES| D | **PASS** |


## Readiness stages (added 2026-12-22; **APPROVED by the director, DR-1, D-DES-044**)
| Stage | Meaning | Evidence |
|---|---|---|
| D = content-defined | rule, data or spec exists in an owned authoritative file and validates | file + validator |
| P = content-produced | the final-form asset (art, text, audio) exists | file; `validate:assets` for art |
| I = integrated | the build loads and uses it end to end; tests or a recording with a commit | test or recording |
| R = playtest-ready | integrated, checked on the Redmi 14C and Windows, hint and telemetry in place, row PASS, director sign-off | checklist row PASS + sign-off |
"Stage reached" is the highest stage the row's subject has reached today, from DES's reading of the evidence; `(r)` means reported by ENG or ART and not re-run by DES; ENG and ART correct their rows. **No row has reached R.** A row is PASS only when the stage its check needs is reached.

## Rows added (2026-12-22; owners and checks from existing specs)
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| G-1 | Guided first fight: fixed L2 wild Beast per starter, capture allowed, state pending/done/skipped, 3 attempts | `guided_first_battle_spec.md` §2 tests 1–7 | ENG | D; server built (D-ENG-062, ENG reported); client not shown | OPEN (verify in the browser build) |
| G-2 | Early band: first 6 resolved wild encounters at level in [max(2, habitat min), 3] | spec §2 tests 3, 5 | ENG | D | OPEN |
| G-3 | Starter kit granted once; capsule in the kit | tests | ENG | D | BLOCKED (DD-1) |
| T-3 | Tamer gate: a player with a free path can meet the first Tamer without paying ₱900 | decision DR-8, then play | DES/ENG | D (study only) | OPEN (KI-DES-044) |
| T-4 | One name for the recovery location in all text: "Tamer Center" (identifiers unchanged) | grep strings in `client/`, `server/`, `data/`, docs | ALL | D | OPEN (DES docs and GDD updated 2026-12-22; ENG strings and ART files pending) |
| S-4 | Playtest-ready sign-off: all MUST rows PASS or N/A, stage R, director signs | review | director | D | OPEN |
| R-1 | Reason-code texts for the approved codes in `reason_codes_r_eng_016.md` (24 of 25; `not_adjacent` held) | strings test | ENG | D | OPEN (DR-3 partly approved, D-DES-045) |
| R-2 | Living regression fixture N2–N9 passes (`vfx_fixture_scenarios.md`); N1 held pending independent review as a fixture scenario (the guided fight itself stays approved, D-DES-041) | fixture run | ENG | D | OPEN (DR-4 partly approved, D-DES-045) |

## B. Beasts
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| B-1 | Each Beast can be met: wild (habitat) or POI | pools in `data/habitats`, `data/pois` | DES| D | **PASS** (01,02,03,08 forest; 04,05 river; 02,06,07 cave; 05, 07 also POI) |
| B-2 | Each Beast has a battler, portrait and card image that pass `validate:assets` | `npm run validate:assets` | ART| P (r) | OPEN (ART reports all 8 built; not re-run) |
| B-3 | Each Beast is distinguishable from every other at 64 px by silhouette plus value (greyscale) contrast and material (DES ruling, **APPROVED by the director 2026-12-22 as the proof requirement**, R-ART-027, D-DES-048; no overlap number; a 3-tester reader test decides pairs above the approved Mudhorn/Scalewall overlap); element is read from the UI element cue, not body hue | ART review | ART (proof and reader test, D-DES-049); DES reviews; director decides | **OPEN** (not accepted): ART's proof within 3 working days, the three-tester Mudhorn-vs-Scalewall 64 px reader test within 2 working days after the proof, then DES review (`b3_review_checklist.md`) and director review; B-3 is not closed before the director reviews |
| B-4 | Capture works on every species (chance 5–95 %, one roll) | server tests T-CAP-1…5 + one run per species | ENG| I (r) | OPEN |
| B-5 | Taming creates a battle-ready Beast; price by rarity; sandbox only | payment tests + manual | ENG| I (r) | OPEN |
| B-6 | Starters L1 can win early fights (S1) | engine measurement after the parity pass | DES| D | **PARTLY MET (simulation only)**: S-1/S-2 applied in `data/` (D-DES-041); engine shows a certain guided first win and 3–4 losses in the first ten for all starters (`starter_parity.md` §10). **Open:** ENG builds the guided fight and early band (`guided_first_battle_spec.md`); human playtest decides |

## C. Cards and combat
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| K-1 | All 24 cards show cost, target, effect and cooldown in the battle UI | UI review per card | ENG| D | OPEN |
| K-2 | Interactions I1–I9 (master §4) pass | engine unit tests, one per interaction | ENG| D | OPEN (many exist; map them to I1–I9) |
| K-3 | Every card plays its clip/VFX; unknown effects never crash | `vfx_followthrough.md` T1–T8 | ENG/ART| I (partial) | PARTIAL (desktop approved conditionally; Android BLOCKED) |
| K-4 | Combat rule vectors N1–N15 and D1–D7 pass | `combat_rules.md` §23/§25 | ENG| I (r) | OPEN (report states done; not re-run) |
| K-5 | Capsule is "activated, not thrown" everywhere (strings, VFX) | grep + video | ENG| I (r) | OPEN (KI-DES-027 fixed in D-ENG-035; confirm) |
| K-6 | Card dock interaction follows DES-1…DES-6 (tap selects, long-press inspects, expanded card never covers HP bar, row label, status chip, default-target marker or action bar, collapses during target choice, no covering of card information, 48 dp tap areas, no text target row on resting cards, resting content list; `art_requests_r_art_027_029_des_1_6.md`) | proof by ART, then device check | ART (proof), ENG (build) | D | **OPEN**: DES-1…6 are APPROVED UI behaviour requirements **for proof work only** (D-DES-048); no proof, build or device check exists; no combat rule is changed |
| L-1 | Battlefield clearance and separation (director 2026-12-22): no Beast-to-Beast overlap, no overlap of artwork with labels/HP bars/status indicators/target markers, no clipping at the screen edge, approved assets and size classes preserved, breathing room; tested with the largest Beasts in all three rows at 1640×720 and 1920×1080 (`battlefield_pitch_proposal_v2.md`) | ENG client run (overlap script incl. silhouette gap, screenshots), ART visual review, then device check | ENG (build, test), ART (visual review), DES (requirements), director | D | **OPEN**: v2 layout PROPOSED (D-DES-052); first proposal not approved and superseded; model only; no client or device result; decisions M-1…M-5 pending |

## D. World, habitats, NPCs, discovery, Tamer Center
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| H-1 | Region is walkable with 3 habitat zones, hub, bridge, Cave Gate (not the 17×9 placeholder) | play | ENG/ART| D | D: tile layout delivered (`world/tilemap/`, PS-3 conditionally approved 2026-12-22); needs ENG collision data and ART tiles |
| H-2 | Encounter checks use the data: 10 %, +3 % pity, 4 free steps; pools per habitat | server tests + 200-step run | ENG| I (r) | OPEN |
| H-3 | Habitat entry banner and zone cue visible | play | ENG/ART| D | OPEN |
| N-1 | 4 NPCs present, correct rosters/levels/AI profile; sight cone only for the Scout | play + `server/tests/npc.test.ts` | ENG| I (r) | OPEN |
| N-2 | Tamer battles: cap 3, no capture, no flee, defeat has no penalty | play + tests | ENG| I (r) | OPEN |
| N-3 | Warden defeat sets `flag_ph_warden_defeated`; the gate opens once; rematch rules (24 h, Warden once) | play | ENG| I (r) | OPEN |
| N-4 | Warden is beatable: first-attempt win 30–60 % at the recommended level | playtest sessions | DES| D | OPEN (engine: 33 % at L7, 57 % at L8) |
| P-1 | Both POIs once per account, correct Beast and level, capture allowed, Hollow needs the open gate | play + tests | ENG| I (r) | OPEN |
| T-1 | Tamer Center: recovery 30 s damaged / 120 s fainted on the server clock, potion and capsule shop, return point | play | ENG| D | **BLOCKED** (screen not in a scene; shop needs §6 values) |
| T-2 | Potion cannot revive a fainted Beast; the screen says so | play | ENG| D | OPEN |

## E. Capture, economy and rewards
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| E-1 | Essence Capsule exists as an item, is sold for BC and granted in the starter kit | data + play | DES/ENG| D | **BLOCKED** (item data PASS; shop and kit need ENG and DD-1) |
| E-2 | Battle BC, first-defeat, first-visit rewards are paid once, idempotently, to the BC ledger | ledger tests | ENG| D | **BLOCKED** (schema and DD-1) |
| E-3 | BC and BE ledgers stay separate; ledgers reconcile after a session | reconciliation run | ENG| D | OPEN |
| E-4 | Harvest at L10 shows the approved confirmation; BE credited only from harvest | play on a seeded account | ENG| I (r) | OPEN |
| E-5 | Withdrawal, referral and live payments are off by feature flag (client-controlled) | config | ENG| D | OPEN |

## F. Formation and pre-battle (approved D-DES-035…038)
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| F-1 | Formation screen and confirmation use the approved copy and disclosure only | review pack + play | DES| I (desktop) | **PASS on desktop render** (master §7, screenshots read); phone OPEN |
| F-2 | Cancel returns the encounter to Pending, no reroll; expiry only by leaving the zone or after 10 min | server tests 1–10 | ENG| I (r) | **PASS by ENG report and test titles**; not re-run by DES |
| F-3 | Reposition is refused; Switch works from the same position; faint and refill positions fixed | tests + play | ENG| I (r) | OPEN (ENG reports done) |
| F-4 | Species names, not ids, appear on the screens (F1) | play | ENG| I (defect) | **FAIL → OPEN** (raw ids "Beast Ph 04") |
| F-5 | Reason-code texts match `vs1_first_session.md` §5 | strings | ENG| I (11 of 36) | OPEN |
| F-6 | Resolution and reward settlement are idempotent (double Fight, reconnect, retry) | tests | ENG| I (r) | PASS by ENG report (D-ENG-041); not re-run |

## G. First session and safety
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| S-1 | A new tester completes: create, starter, first fight, first capture, Tamer Center, one Tamer, without staff help | 3 dry-run testers | DES| D | OPEN |
| S-2 | Hints H1–H12 appear once, never block, replay from Help | play | ENG| D | OPEN |
| S-3 | Starter kit granted exactly once per account | tests | ENG| D | **BLOCKED** (DD-1) |
| A-7 | "Test build, payments are simulated" banner at login, at the starter purchase and at every taming | play | ENG| D | OPEN |
| A-8 | Consent text, data retention and account handling approved by the director | document | director| D | OPEN (KI-DES-024) |
| A-9 | No cultural issue in names, NPC text, places (DESIGN.md §4); `[VERIFY]` sources cleared or flagged for final names | review | DES| D | PASS for current text (generic only); names are placeholders (KI-DES-007) |

## H. Platform, readability, performance
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| X-1 | Windows build completes the loop | play | ENG| D | OPEN |
| X-2 | Android build (Redmi 14C) completes the loop; icon ≥ 24 dp, text ≥ 12 sp, tap ≥ 48 dp | device | ENG/ART| D | **BLOCKED** (no device measurement; T4) |
| X-3 | Performance on the Redmi 14C meets ENG's targets | device run | ENG| D | **BLOCKED** (T5) |
| X-4 | Colour-vision check done | tester | ART/DES| D | PARTIAL (simulation only, T3) |
| X-5 | Audio decision recorded (DD-6) | director | DIR| D | OPEN |

## I. Observation and telemetry
| ID | MUST | Check | Owner | Stage reached | Status |
|---|---|---|---|---|---|
| L-1 | Telemetry events from `vs1_playtest_plan.md` §6 logged (R-DES-009) and a seeded-account tool for staff | ENG | ENG| D | OPEN |
| L-2 | Survey and observation sheet ready | `playtest/vs1_survey.md` | DES| P | PASS (exists; English only) |
| L-3 | Stuck-help rule and stop rule briefed | `playtest/vs1_playtest_plan.md` | DES| P | PASS (written) |

## Exit rule
The package is **ready for the dry run** when every MUST row is PASS or N/A and there is no open S0/S1. As of 2026-12-22: **not ready**; no row has reached stage R (playtest-ready); blockers are H-1, T-1, E-1/E-2/S-3 (DD-1 and ENG schema), B-6 (ENG build of `guided_first_battle_spec.md`, then human play), F-4, X-2/X-3, L-1.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-039); C-1…C-3, C-6, B-1, A-9, L-2/3 checked by DES |
| 2026-12-22 | Added the "Stage reached" column and legend (defined / produced / integrated / playtest-ready, DR-1), rows G-1…G-3, T-3, T-4, S-4, R-1, R-2; "Trainer Center" renamed "Tamer Center" (director) |
| 2026-12-22 | B-3 approved as the proof requirement but kept OPEN (needs ART's proof and the three-tester reader test); row K-6 added for DES-1…DES-6 (approved requirements for proof, gate OPEN); D-DES-048 |
| 2026-12-22 | B-3 owner set to ART for the proof and reader test, with target deadlines; DES review checklist added (`b3_review_checklist.md`); B-3 stays OPEN (D-DES-049) |
| 2026-12-22 | B-3 reader-test protocol clarified (Option (a): six-Beast familiarisation, free-text descriptions mapped by DES; director supplies readers and observer and confirms the schedule); criteria unchanged; B-3 OPEN (D-DES-050) |
| 2026-12-22 | Row L-1 added for the R-ENG-015 layout (D-DES-051); nothing accepted |
| 2026-12-22 | Row L-1 rewritten to the director's six requirements; v1 layout proposal not approved (D-DES-052) |


## Browser milestone (director 2026-12-22, D-DES-064)
The first playable target is a browser build (M-B). Gate rows X-1 (Windows) and X-2 (Android) are unchanged and still required for VS-1 acceptance; a new gate row **X-0 Browser build (Chrome Windows and Chrome Android) completes the loop and meets the BR rules of `browser_ux_requirements.md` §7** is added: owner ENG/ART, stage D, status OPEN (no browser integrated build verified). Rows are read as acceptance first in the browser, then Windows and Android. DES does not mark any row R.
