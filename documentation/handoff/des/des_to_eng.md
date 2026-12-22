# DES → ENG (PROPOSED structure; draft, not committed)

Sender: DES. Updated 2026-12-22 at main 91eaa98. Receiver: ENG acknowledges each row in `eng/eng_to_des.md` (accepted / question / blocker). Specs are linked, not copied. "Class" = approval (CA, DIR, DIR-VS1, P, TBD); "ENG status" is ENG's to state, shown here only as DES last knows it.

## A. Build now (approved)
| ID | Requirement | Source | Class | Acceptance | ENG status (DES's knowledge) |
|---|---|---|---|---|---|
| D2E-01 | **Guided first fight: D-DES-041 stays APPROVED for the VS-1 build (not withdrawn, scope not expanded; D-DES-046)** (checklist: `design/guided_fight_build_requirements.md`): fixed L2 wild Beast the starter beats (01→02, 02→03, 03→01), capture allowed, up to 3 attempts, counts as encounter 1 | `design/guided_first_battle_spec.md` §1 G1–G9 | DIR-VS1 (D-DES-041) | spec §2 tests 1–7 | not started, no task ID (KI-DES-048) |
| D2E-02 | **Early band**: first 6 resolved wild encounters at level uniform in [max(2, habitat min), 3] | same, G6–G7 | DIR-VS1 | spec §2 test 3, 5 | not started |
| D2E-03 | Data for D2E-01/02 needs an ENG schema (habitat schema forbids extra fields). DES supplies the values (spec §3 JSON sketch) | same §3 | DIR-VS1 | schema file name told to DES; DES adds `data/` file | **needs from ENG: schema + file name** |
| D2E-04 | Sprigdeer 44/10/9/10 and Leaf Dart cost 2 / power 14 are in `data/`; check tests pinning old values; `card_fx.json` regenerated | `data/beasts/beast_ph_01.json`, `data/cards/card_leaf_dart.json` | DIR-VS1, simulation only | server/client tests green on the commit | CI green on 1134f38 (server, handoff, client); fixture `vfx_sequence.json` frozen (D-ENG-048) |
| D2E-05 | VS-1 formation: 3 positions, 3 active, party 6, free formation, lock at confirmation, same-position Switch only, no Reposition, cancel → Pending | `design/ux/formation_setup.md`, GDD §8.3 | DIR-VS1 (D-DES-035…038) | `vs1_content_acceptance.md` F-1…F-6 | server done (D-ENG-039/040), client built, device untested |
| D2E-06 | **Build only Stage 0.** Staged ladder (2 or 3 per row) is approved in principle, **not in force** (D-DES-031); 3×3 is a study. Keep slot counts data-driven only where it costs nothing | `design/formation_3x3_evaluation.md`, `design/battlefield_scale.md` A6 | DIR in principle | no 3×3 code path shipped | — |
| D2E-07 | Species names from data in all player-facing text (not ids): "Beast Ph 04" is a defect | `vs1_content_acceptance.md` F-4 (FAIL), KI-DES-040 | P | F-4 PASS | open (ENG) |

## B. Proposed, waiting for the director (do NOT build yet)
| ID | Item | Source | Waiting on |
|---|---|---|---|
| D2E-10 | **Approved (D-DES-045):** wording for codes 1–3, 5–25 and the unknown-code fallback, plus acceptance criteria. **`not_adjacent` HELD:** please confirm whether it is ever player-visible (needed from ENG); Filipino TBD | `design/reason_codes_r_eng_016.md` | ENG answer on `not_adjacent` |
| D2E-11 | **Approved (D-DES-045): N2–N9** for the living fixture, two-wild retired. **N1 HELD as a fixture scenario only** (reviewed independently; the guided fight itself stays approved, D-DES-041). Frozen fixture unchanged | `design/vfx_fixture_scenarios.md` | director (N1) |
| D2E-12 | Tamer-gate access: **HOLD (D-DES-044)**; **no loaner or scaled-Tamer code** | `design/tamer_gate_recommendation.md` | director |
| D2E-16 | **Starter grant contract C1–C9 (R-ENG-018 item 1): DIRECTOR-APPROVED, scope only (D-DES-044).** Acknowledge (accept / amend with reason / blocker) **before implementing**; the BC economy and DD-1 stay on hold; no item prices | `design/starter_kit_spec.md` §0 | ENG acknowledgment |
| D2E-13 | BC economy: schema (`bc_yield` per Beast; first-defeat/first-visit rewards on NPC and POI; starter kit config), settlement inside the idempotent battle settlement, capsule shop, kit grant | `design/bc_economy_vs1.md`, `bc_rewards_analysis.md` §4 | DD-1 (HOLD) |
| D2E-14 | **Decided (D-DES-043):** display text "Tamer Center"; identifiers stay `trainer_center`. Update your strings (`recovery.ts`, `api_client.gd`, `economy.schema.json` text) | `calibration_round2_des.md` §9 | director: done; ENG to apply |
| D2E-15 | Static battlers: DES documentation edits approved and applied (DR-6 items 1, 3–9). **Schema agreement still needed** (accept `art.battler`, rig optional, validator, R-ART-011) before DES touches `data/beasts/*.json` or GDD Appendix B | `design/director_review_pack_dr3_dr6.md` | ENG schema agreement |

## C. Unresolved questions for ENG / technical decisions
| ID | Question | Why DES needs it |
|---|---|---|
| D2E-20 | Will wild two-Beast encounters be built? `wild_two_chance_percent` 15 exists in `data/combat/params.json` but the server never generates them (KI-DES-043). Default: do not build for the playtest | study and hints assume single wild Beasts |
| D2E-21 | **Resolution proposed, ENG to confirm in `eng_to_des.md`:** y = 0 is the north edge, y grows southward. Evidence: spawn [48, 51], forest rect y24–64, river y24–60, cave rect y0–24, gate y24, Warden [47, 26], Hollow [48, 3]; the sketch's "48, 12" counted from the south edge (64 − 51 = 13). DES fixed `vs1_region.md`; data unchanged | N3 tile layout and ART placement |
| D2E-22 | Map/tile format for the real region (N3) | DES writes the tile-level layout |
| D2E-23 | Telemetry and seeded-account tool (R-DES-009): status? | acceptance L-1, playtest plan |
| D2E-24 | Pitch/stagger numbers for the battlefield: propose values and show they meet A3.1–A3.5 with ART's overlap audit (R-ENG-015); DES verifies | `design/battlefield_scale.md` |
| D2E-25 | `tools/check_handoff` ownership paths for `handoff/{des,eng,art}/` and README rules | migration cannot be committed before this |
| D2E-27 | Blocked-name list: **director chose Option A (D-DES-044)**: no list, staff review, format-only validation | decided |
| D2E-26 | Hint cards H1–H12: build status and "once, never blocking, replay from Help" | acceptance S-2 |

## D. Requests DES considers answered or closed (ENG may close)
R-ENG-002 (samples; all data exists), R-ENG-004 (acked), R-ENG-008 (D-DES-030/031/035), R-ENG-010 (D-DES-032; the remaining-turn tick event and badge size wait on later work/device), R-ENG-014 (applied D-ENG-047), R-ENG-006 data part (starter flags on 01–03; the "one purchased starter" question is the client's, Q-B3).

## E. Not for ENG yet
Quests (held D-DES-023), PvP, audio (DD-6), live payments, withdrawals, HIRAYA NETWORK.

## D2E-R15. R-ENG-015 layout proposal (D-DES-051, 2026-12-22)
Option 1 (wider pitch) chosen by the director; DES proposal in `design/battlefield_pitch_proposal.md` (PROPOSED). Phone aspect fixed pitch 222/671/1059 canvas px, feet lines .97/.90/.83, ground-x anchors; 1920×1080 residual rule awaits the director (L-3). ENG implements and tests (eight rotations plus triples A, B, C), real screenshots and device evidence outstanding.

## D2E-R15b. R-ENG-015 revised (D-DES-052)
v1 layout not approved; v2 (`design/battlefield_pitch_proposal_v2.md`) PROPOSED; feasibility questions sent; ENG reply pending.
