# DES decision register (updated 2026-12-22 after the initial approval round, D-DES-044)

Owner: DES. Baseline: `origin/main` 7535973 (ENG D-ENG-051 merge), CI server, client and handoff all **success** on that commit (checked via the GitHub check-runs API). DES branch `claude/stoic-bohr-s18sby` carries the three handoff-migration drafts (`documentation/handoff/des/`, commit eac1be3) which are **not** on `main`. A completed document is not an approval; every row below stays PROPOSED/HOLD until the director says so.

## 0. Decided by the director (2026-12-22, D-DES-044; earlier IDs and records preserved)
| ID | Decision | Result | Next step | Owner |
|---|---|---|---|---|
| DR-1 | Readiness stages | **APPROVED** (four stages, kept distinct) | in use in `vs1_content_acceptance.md` | all |
| DR-7 | Blocked-name source | **APPROVED Option A** (staff review, no list) | ENG keeps format-only validation; playtest plan lists name review as a staff task | ENG/staff |
| D1-F1…F4 | D1 findings | **APPROVED (D-DES-087)**: demo kit 5 capsules staging/demo only; Warden L7 unchanged + corrected negative cases; hint H10 approved text + six-formation rotation; 40-round wild-only cap with draw (spec first); Pollen Mend unchanged | **Approved, NOT implemented or tested**: ENG implemented the 5-capsule kit as `starter_kit_demo.json` behind the demo switch (D-ENG-087); shipped kit unchanged, cap R-ENG-033, bot rotation R-ENG-034, hint string updated (document level) | DES/ENG |
| R-ENG-023 | Demo taming path | **APPROVED Option B** (D-DES-080, director 2026-12-23): Conditions: off by default; server-side enforcement only, no client bypass; VS-1 demo environment only; an eligible captured Beast becomes tamed without a purchase; no BC/BE deduction, payment, ledger entry, commission or reward; impossible to activate in production; does not approve or change the permanent taming economy. | ENG implements (R-ENG-023); permanent taming economy still undecided | ENG |
| Starter grant | 3 capsules + 1 potion, one-time, atomic, unique key, append-only record | **APPROVED, scope only** (not the wider BC economy, prices or DD-1) | **ENG must acknowledge contract C1–C9** (`starter_kit_spec.md` §0) before implementing | ENG |
| DR-8 | KI-DES-044 loaners | **HOLD** | nothing implemented; comparison and recommendation preserved | director |
| DD-1, DD-3…DD-6 | BC economy and content decisions | **HOLD** | none | director |
| DR-10 | Handoff migration | approved in principle; **not merged** | ENG updates and verifies `tools/check_handoff` for the new folders first | ENG, then director |
| R-ART-027, DES-1…6 | B-3 criteria and card-dock interaction | **APPROVED as proof requirements (D-DES-048); NOT completed gates**; B-3 stays OPEN; no combat rule change | ART builds the proof; three-tester Mudhorn-vs-Scalewall reader test; ENG-1…5 and device measurements | ART, ENG, director |
| D-DES-041 / N1 | guided first fight vs fixture scenario | D-DES-041 **approved for VS-1, preserved**; N1 pending only as a living-fixture scenario (D-DES-046) | independent review of N1 setup/assertions/recordings | director |
| R-ENG-015 / R-ENG-020 layout | wider battlefield pitch (Option 1) | v1 proposal **not approved** (L-1, L-3(a)); director asked for no overlap, no clipping, breathing room; DES **v2 PROPOSED** (`battlefield_pitch_proposal_v2.md`); R-ENG-015 open; nothing implemented | M-1 depth ratios (V2-a/V2-b); M-2 desktop stage scale 0.70–1.0; M-3 residual (V2-a); M-4 duplicates; M-5 composition; ENG feasibility, ART visual review | director, ENG, ART |
| DR-3 | reason-code wording | **PARTIALLY APPROVED** (#1–3, #5–25, fallback, acceptance criteria); **#4 `not_adjacent` HELD**; Filipino TBD | ENG confirms whether `not_adjacent` is player-visible; then DES proposes non-blaming wording | ENG, DES |
| DR-4 | living VFX scenarios | **PARTIALLY APPROVED** (N2–N9); **N1 HELD as a living-fixture scenario only** (setup, assertions, recordings and validation reviewed independently); **D-DES-041 guided first fight remains APPROVED for the VS-1 build, not withdrawn, scope not expanded** (D-DES-046) | frozen fixture unchanged | director |
| DR-5 | **DECIDED/partly decided, see section 0** | | | |
| DR-6 | static-battler documentation | **APPROVED items 1, 3–9** (applied); item 2 (Appendix B `battler`) outside approval | schema agreement with ENG | ENG |

## A. Awaiting director approval (decided rows are marked; section 0 is authoritative)
| ID | Item | Where | DES recommendation | Blocks |
|---|---|---|---|---|
| DR-1 | **DECIDED: approved** | | | |
| DR-3 | **DECIDED/partly decided, see section 0** | | | |
| DR-4 | **DECIDED/partly decided, see section 0** | | | |
| DR-5 | Beast personalities, "Must not resemble" wording | `art_answers_r_art_005_008_009.md` | approve | brief edits, ART masters |
| DR-6 | **DECIDED/partly decided, see section 0** | | | |
| DR-7 | **DECIDED: Option A** | `blocked_name_list_source.md` | | |
| DR-8 | **HOLD** (KI-DES-044) | `tamer_gate_recommendation.md` | | first Tamer access, S-1 |
| DD-1 | BC economy: **HOLD**. The starter grant itself is approved (section 0) | `bc_economy_vs1.md` | | shop, BC rewards |
| DD-3…DD-6 | content package decisions (placeholder names, etc.) | `vs1_content_package.md` §9 | answer | C-5, X-5 |
| DR-10 | Handoff migration: **approved in principle, not merged** | `documentation/handoff/des/*` | | ENG `check_handoff` update |
| KI-DES-047 | Prospector difficulty | `starter_parity.md` | decide after human play | |
| KI-DES-043 | build or remove two-Beast wild encounters (`wild_two_chance_percent`) | known_issues | remove for VS-1 | fixture scope |

## B. Waiting on another department
| Item | Waiting on | What exactly | State |
|---|---|---|---|
| Region coordinate convention | **ENG** | confirm in `engineering.md`: y = 0 north, spawn [48, 51] (DES evidence in `des_to_eng.md` D2E-21) | requested, no reply on record |
| Guided first fight and early band | **ENG** | task ID, onboarding schema/file name, build | `guided_fight_build_requirements.md`; ENG not yet started (KI-DES-048) |
| Starter grant implementation | **ENG** | acknowledge contract C1–C9 (accept, amend or block) **before** implementing | request sent 2026-12-22 in `engineering.md` (From DES) |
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

## D. Town layout and delegation (update 2026-12-23, D-DES-078; supersedes the town-related rows above where they conflict)
| Decision | Class | Source | State |
|---|---|---|---|
| Delegation: ART directs world-art adaptation; DES keeps gameplay rules and authoritative data; ENG keeps code and security; no unapproved credits, no gameplay or economy change | **Director** | D-ART-104/107/108 | in force |
| Region baseline 96x70, forest/river re-cut, gate-approach limit 56, west lane (ART paints), Scout facing down, Tamer Center entrance (45,50), three ambient NPC moves | **ART decisions under delegation, ordered applied by the director's message of 2026-12-23** (DES keeps the encounter rules and habitat playability call: forest 440, river 442, cave 429 reachable encounter tiles, rules unchanged) | R-ART-064/065, H-ART-0176 | **data applied on the DES branch (09f6844); held from main: server suite 44 failures, all in tests that encode the old layout** |
| Gate-approach limit 56 and the other path limits | **DES (PROPOSED limits)**, accepted by ART | D-DES-073/075 | recorded, not a director rule |
| Town Package v2 as visual and composition baseline | **Director** | 2026-12-22 | in force |
| Tamer Center demo function spec | **DES (PROPOSED)** | `ux/tamer_center_demo_spec.md` | sent to ENG |
| Demo taming path (R-ENG-023) | **Director** | **APPROVED Option B 2026-12-23 (D-DES-080)**: demo-only server-controlled taming switch. Conditions: off by default; server-side enforcement only, no client bypass; VS-1 demo environment only; an eligible captured Beast becomes tamed without a purchase; no BC/BE deduction, payment, ledger entry, commission or reward; impossible to activate in production; does not approve or change the permanent taming economy. | ENG implements; DES none |
| Taming sandbox payments | **Director** | not authorised | HOLD |
| Rejected or superseded | v1 96x64 layout (superseded by v2, kept as archive); T3 town proposal (superseded by Package v2); the three-quarter lamp (rejected by the director, D-ART-105) | | |
Rule kept: no department's recommendation counts as director approval unless the director delegated that specific decision or ordered it.
