# VS-1 content acceptance checklist — gate for the first external playtest (D-DES-039)

Owner: DES. Date: 2026-12-21. Master: `vs1_content_package.md`. The playtest starts only when every **MUST** row is **PASS** (director, 2026-12-21). Status values: PASS (checked, with who/how) · OPEN (not yet checked or not built) · BLOCKED (named dependency) · N/A. Rows I (DES) ran today say how; no row is PASS on trust.
Severity of a failed MUST: S0 build unusable · S1 loop cannot finish · S2 wrong or confusing · S3 polish.

## A. Content counts and data (automated where marked)
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| C-1 | 8 Beast species, 3 habitats, 24 cards (+ Basic Attack), 6 statuses, 4 NPCs, 2 POIs, 1 region | `npm run validate:data` and file counts | DES | **PASS** 2026-12-21: 63 files, 0 errors, 5 intended warnings; counts 8/3/25/6/4/2/1 |
| C-2 | Every card is used by exactly one Beast, every Beast has 3 cards unlocked L1/5/12 | script over `data/` | DES | **PASS** (24 unique cards, 0 unused except Basic Attack) |
| C-3 | NPC rosters only use cards unlocked at their level | script over `data/npcs/` | DES | **PASS** (all 4 rosters, levels 4–8) |
| C-4 | Taming prices ₱300/₱600/₱1,500 match the CA table; no price in client code | `data/economy/taming.json`; grep client | DES/ENG | PASS (data); client grep OPEN |
| C-5 | No placeholder-only value is shown as final: every `PH_` name labelled or hidden per DD-3 | UI review | ENG/DES | OPEN (DD-3) |
| C-6 | No `TBD` economy value is guessed: `be_to_php`, referral fields stay `null` | validator warnings = 5 | DES | **PASS** |

## B. Beasts
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| B-1 | Each Beast can be met: wild (habitat) or POI | pools in `data/habitats`, `data/pois` | DES | **PASS** (01,02,03,08 forest; 04,05 river; 02,06,07 cave; 05, 07 also POI) |
| B-2 | Each Beast has a battler, portrait and card image that pass `validate:assets` | `npm run validate:assets` | ART | OPEN (ART reports all 8 built; not re-run) |
| B-3 | Each Beast reads at 64 px (silhouette) and by element colour | ART review | ART | OPEN |
| B-4 | Capture works on every species (chance 5–95 %, one roll) | server tests T-CAP-1…5 + one run per species | ENG | OPEN |
| B-5 | Taming creates a battle-ready Beast; price by rarity; sandbox only | payment tests + manual | ENG | OPEN |
| B-6 | Starters L1 can win early fights (S1) | engine measurement after the parity pass | DES | **PARTLY MET (simulation only)**: S-1/S-2 applied in `data/` (D-DES-041); engine shows a certain guided first win and 3–4 losses in the first ten for all starters (`starter_parity.md` §10). **Open:** ENG builds the guided fight and early band (`guided_first_battle_spec.md`); human playtest decides |

## C. Cards and combat
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| K-1 | All 24 cards show cost, target, effect and cooldown in the battle UI | UI review per card | ENG | OPEN |
| K-2 | Interactions I1–I9 (master §4) pass | engine unit tests, one per interaction | ENG | OPEN (many exist; map them to I1–I9) |
| K-3 | Every card plays its clip/VFX; unknown effects never crash | `vfx_followthrough.md` T1–T8 | ENG/ART | PARTIAL (desktop approved conditionally; Android BLOCKED) |
| K-4 | Combat rule vectors N1–N15 and D1–D7 pass | `combat_rules.md` §23/§25 | ENG | OPEN (report states done; not re-run) |
| K-5 | Capsule is "activated, not thrown" everywhere (strings, VFX) | grep + video | ENG | OPEN (KI-DES-027 fixed in D-ENG-035; confirm) |

## D. World, habitats, NPCs, discovery, Trainer Center
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| H-1 | Region is walkable with 3 habitat zones, hub, bridge, Cave Gate (not the 17×9 placeholder) | play | ENG/ART | **BLOCKED** (real map and tiles; DES tile layout N3) |
| H-2 | Encounter checks use the data: 10 %, +3 % pity, 4 free steps; pools per habitat | server tests + 200-step run | ENG | OPEN |
| H-3 | Habitat entry banner and zone cue visible | play | ENG/ART | OPEN |
| N-1 | 4 NPCs present, correct rosters/levels/AI profile; sight cone only for the Scout | play + `server/tests/npc.test.ts` | ENG | OPEN |
| N-2 | Tamer battles: cap 3, no capture, no flee, defeat has no penalty | play + tests | ENG | OPEN |
| N-3 | Warden defeat sets `flag_ph_warden_defeated`; the gate opens once; rematch rules (24 h, Warden once) | play | ENG | OPEN |
| N-4 | Warden is beatable: first-attempt win 30–60 % at the recommended level | playtest sessions | DES | OPEN (engine: 33 % at L7, 57 % at L8) |
| P-1 | Both POIs once per account, correct Beast and level, capture allowed, Hollow needs the open gate | play + tests | ENG | OPEN |
| T-1 | Trainer Center: recovery 30 s damaged / 120 s fainted on the server clock, potion and capsule shop, return point | play | ENG | **BLOCKED** (screen not in a scene; shop needs §6 values) |
| T-2 | Potion cannot revive a fainted Beast; the screen says so | play | ENG | OPEN |

## E. Capture, economy and rewards
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| E-1 | Essence Capsule exists as an item, is sold for BC and granted in the starter kit | data + play | DES/ENG | **BLOCKED** (item data PASS; shop and kit need ENG and DD-1) |
| E-2 | Battle BC, first-defeat, first-visit rewards are paid once, idempotently, to the BC ledger | ledger tests | ENG | **BLOCKED** (schema and DD-1) |
| E-3 | BC and BE ledgers stay separate; ledgers reconcile after a session | reconciliation run | ENG | OPEN |
| E-4 | Harvest at L10 shows the approved confirmation; BE credited only from harvest | play on a seeded account | ENG | OPEN |
| E-5 | Withdrawal, referral and live payments are off by feature flag (client-controlled) | config | ENG | OPEN |

## F. Formation and pre-battle (approved D-DES-035…038)
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| F-1 | Formation screen and confirmation use the approved copy and disclosure only | review pack + play | DES | **PASS on desktop render** (master §7, screenshots read); phone OPEN |
| F-2 | Cancel returns the encounter to Pending, no reroll; expiry only by leaving the zone or after 10 min | server tests 1–10 | ENG | **PASS by ENG report and test titles**; not re-run by DES |
| F-3 | Reposition is refused; Switch works from the same position; faint and refill positions fixed | tests + play | ENG | OPEN (ENG reports done) |
| F-4 | Species names, not ids, appear on the screens (F1) | play | ENG | **FAIL → OPEN** (raw ids "Beast Ph 04") |
| F-5 | Reason-code texts match `vs1_first_session.md` §5 | strings | ENG | OPEN |
| F-6 | Resolution and reward settlement are idempotent (double Fight, reconnect, retry) | tests | ENG | PASS by ENG report (D-ENG-041); not re-run |

## G. First session and safety
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| S-1 | A new tester completes: create, starter, first fight, first capture, Trainer Center, one Tamer, without staff help | 3 dry-run testers | DES | OPEN |
| S-2 | Hints H1–H12 appear once, never block, replay from Help | play | ENG | OPEN |
| S-3 | Starter kit granted exactly once per account | tests | ENG | **BLOCKED** (DD-1) |
| A-7 | "Test build, payments are simulated" banner at login, at the starter purchase and at every taming | play | ENG | OPEN |
| A-8 | Consent text, data retention and account handling approved by the director | document | director | OPEN (KI-DES-024) |
| A-9 | No cultural issue in names, NPC text, places (DESIGN.md §4); `[VERIFY]` sources cleared or flagged for final names | review | DES | PASS for current text (generic only); names are placeholders (KI-DES-007) |

## H. Platform, readability, performance
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| X-1 | Windows build completes the loop | play | ENG | OPEN |
| X-2 | Android build (Redmi 14C) completes the loop; icon ≥ 24 dp, text ≥ 12 sp, tap ≥ 48 dp | device | ENG/ART | **BLOCKED** (no device measurement; T4) |
| X-3 | Performance on the Redmi 14C meets ENG's targets | device run | ENG | **BLOCKED** (T5) |
| X-4 | Colour-vision check done | tester | ART/DES | PARTIAL (simulation only, T3) |
| X-5 | Audio decision recorded (DD-6) | director | DIR | OPEN |

## I. Observation and telemetry
| ID | MUST | Check | Owner | Status |
|---|---|---|---|---|
| L-1 | Telemetry events from `vs1_playtest_plan.md` §6 logged (R-DES-009) and a seeded-account tool for staff | ENG | ENG | OPEN |
| L-2 | Survey and observation sheet ready | `playtest/vs1_survey.md` | DES | PASS (exists; English only) |
| L-3 | Stuck-help rule and stop rule briefed | `playtest/vs1_playtest_plan.md` | DES | PASS (written) |

## Exit rule
The package is **ready for the dry run** when every MUST row is PASS or N/A and there is no open S0/S1. As of 2026-12-21: **not ready**; blockers are H-1, T-1, E-1/E-2/S-3 (DD-1 and ENG schema), B-6 (ENG build of `guided_first_battle_spec.md`, then human play), F-4, X-2/X-3, L-1.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-039); C-1…C-3, C-6, B-1, A-9, L-2/3 checked by DES |
