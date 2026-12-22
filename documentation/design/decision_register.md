# DES decision register (2026-12-22)

Owner: DES. Baseline: `origin/main` 7535973 (ENG D-ENG-051 merge), CI server, client and handoff all **success** on that commit (checked via the GitHub check-runs API). DES branch `claude/stoic-bohr-s18sby` carries the three handoff-migration drafts (`documentation/handoff/des/`, commit eac1be3) which are **not** on `main`. A completed document is not an approval; every row below stays PROPOSED/HOLD until the director says so.

## A. Awaiting director approval
| ID | Item | Where | DES recommendation | Blocks |
|---|---|---|---|---|
| DR-1 | Readiness stages (defined / produced / integrated / playtest-ready) and the class scale | `vs1_content_acceptance.md`, `calibration_round2_des.md` §2–3 | approve | sign-off S-4 |
| DR-3 | R-ENG-016 wording for 25 codes | `reason_codes_r_eng_016.md` | approve | ENG strings |
| DR-4 | R-ENG-017 scenarios N1–N9 | `vfx_fixture_scenarios.md` | approve | living fixture |
| DR-5 | Beast personalities, "Must not resemble" wording | `art_answers_r_art_005_008_009.md` | approve | brief edits, ART masters |
| DR-6 | Static-battler edits to GDD §14.3, briefs and `art.rig` (schema change by ENG) | `calibration_round2_des.md` §8 | approve | doc consistency, R-ART-011 |
| DR-7 | Source for the blocked-name list | `blocked_name_list_source.md` | option A for the closed test, B/C/D before open release | R-ENG-005 |
| DR-8 | KI-DES-044: L4 / L2 / L5 / reject | `tamer_gate_recommendation.md` | L4 | first Tamer access, S-1 |
| DD-1 | BC economy and **starter kit grant** (3 capsules + 1 potion) | `bc_economy_vs1.md`, `starter_kit_spec.md` | approve kit; BC amounts after human data | capture in the first session, G-3 |
| DD-3…DD-6 | content package decisions (placeholder names, etc.) | `vs1_content_package.md` §9 | answer | C-5, X-5 |
| DR-10 | Handoff migration (merge to main) | `documentation/handoff/des/*`, `calibration_round2_des.md` §11 | approve after ENG updates `check_handoff` | none for the build |
| KI-DES-047 | Prospector difficulty | `starter_parity.md` | decide after human play | |
| KI-DES-043 | build or remove two-Beast wild encounters (`wild_two_chance_percent`) | known_issues | remove for VS-1 | fixture scope |

## B. Waiting on another department
| Item | Waiting on | What exactly | State |
|---|---|---|---|
| Region coordinate convention | **ENG** | confirm in `engineering.md`: y = 0 north, spawn [48, 51] (DES evidence in `des_to_eng.md` D2E-21) | requested, no reply on record |
| Guided first fight and early band | **ENG** | task ID, onboarding schema/file name, build | `guided_fight_build_requirements.md`; ENG not yet started (KI-DES-048) |
| Starter grant implementation contract | **ENG** (after DD-1) | confirm the grant record, unique key, same-transaction contract | `starter_kit_spec.md` §5 |
| Pitch/stagger values (R-ENG-015) | **ENG + ART + physical device** | values that meet `battlefield_scale.md` A3 on a Redmi 14C | no device evidence yet |
| Tamer Center strings | ENG (code), ART (files) | update display text | DES docs done |
| `beast.schema.json` `art.rig` → static battler | ENG (after DR-6) | R-ART-011 | |
| `tools/check_handoff` paths for the new structure | ENG (after DR-10) | | |
| Beast asset status B-2/B-3 | ART | `validate:assets` for 8 Beasts (ART's 3700fb6 reports a readability check) | DES not re-run |
| Closing answered rows (R-ENG-002/004/008/010; R-ART-001/004/013/016/018–021/023) | ENG, ART | their own tables | |

## C. DES can complete independently (no approval needed)
| Item | Notes |
|---|---|
| Keep handoff drafts current | done on this branch |
| N3 tile-level region layout | blocked only by the ENG map format question; DES can draft the paint layout from `data/` coordinates now |
| Re-run balance on any approved change | scripts exist |
| Hint-card texts and first-session text | done; update only when decisions land |
| Telemetry event list (R-DES-009) | exists in `playtest/vs1_playtest_plan.md` |
| Acceptance checklist upkeep | done 2026-12-22 |
**Not done by DES without approval:** brief edits (DR-5/DR-6), loaner data, kit data, any change to Beast, card, economy or progression values.
