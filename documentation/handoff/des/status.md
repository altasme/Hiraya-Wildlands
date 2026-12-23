# DES status (PROPOSED structure; draft, not committed)

Owner: Game Design. Updated: 2026-12-22 at main 91eaa98. Outgoing handoffs: `des_to_eng.md`, `des_to_art.md`. Incoming: `../eng/eng_to_des.md`, `../art/art_to_des.md`. The old `../design.md` stays as the historical log (IDs H-DES-0001…0049 preserved, not edited).
Rules: approval class (CA / DIR / DIR-VS1 / P / TBD) is **separate** from implementation and verification status. Specifications are linked, never copied. Every implementation claim needs a commit or file as evidence.

## 1. What DES owns
GDD (`documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md`) · `documentation/design/` · `data/` except `data/_schema/` · `data/_sources.md` · this folder. DES does not edit `client/`, `server/`, `tools/`, `data/_schema/`, `client/assets/` or other departments' handoffs. DES is authoritative for gameplay rules.

## 2. Complete (defined and checked by DES; approval class in brackets)
| Area | Authoritative file | Evidence | Class |
|---|---|---|---|
| Data package: 8 Beasts, 25 cards, 6 statuses, 3 habitats, 4 NPCs, 2 POIs, 1 region, economy | `data/` | `npm run validate:data`: 63 files, 0 errors, 5 intended warnings (2026-12-22) | P (values), CA (listed prices) |
| Combat rules CR-01…CR-19 | `design/combat_rules.md` | engine implements; vectors not re-run by DES | P except CA items |
| VS-1 formation and encounter lifecycle | `design/ux/formation_setup.md`, GDD §8.3, §5.1 | D-DES-035…038 | DIR-VS1 |
| NPC rosters, Warden L7 | `design/world/vs1_region.md`, `data/npcs/` | D-DES-016, D-DES-024 | DIR-VS1 |
| Starter retune (Sprigdeer 44/10/9/10, Leaf Dart 2/14) | `data/beasts/beast_ph_01.json`, `data/cards/card_leaf_dart.json` | D-DES-041; commit 01bbb3a | DIR-VS1, simulation-validated only |
| Content package audit and acceptance checklist | `design/vs1_content_package.md`, `vs1_content_acceptance.md` | D-DES-039 | P |
| First-session hints H1–H12 + H3b, reason texts (11 applied) | `design/vs1_first_session.md` | D-ENG-047 applied the 11 | P |
| Guided first fight and early band (specification) | `design/guided_first_battle_spec.md` | D-DES-041 | DIR-VS1 |
| Tamer-gate comparison | `design/tamer_gate_comparison.md` | D-DES-042, commit 7836c5e | **P, not approved** |
| BC economy table | `design/bc_economy_vs1.md` | D-DES-040 | **P, DD-1 on HOLD** |

## 3. Verified (by what means)
| Claim | Verified by | Not verified |
|---|---|---|
| `data/` validates | validator run, 2026-12-22 | |
| Balance numbers | engine simulations (`design/balance/out/final_*.md`) with AI players | **no human play, no device, no server flow** |
| Formation approval screens (desktop) | DES review of ENG's renders (D-DES-038, checklist F-1) | phone |
| Reason-code meanings | greps of `server/` (2026-12-22, `calibration_round2_des.md` §4.1) | running server |
Nothing in DES's area is "playtest-ready"; see readiness taxonomy in `design/calibration_round2_des.md` §3.

## 4. Open (DES-owned work)
| ID | Item | State | Waits on |
|---|---|---|---|
| R-ENG-016 | wording for 25 unmapped reason codes | **submitted, PROPOSED** (`design/reason_codes_r_eng_016.md`) | director DR-3, then ENG |
| R-ENG-017 | living-fixture scenarios N1–N9 | **submitted, PROPOSED** (`design/vfx_fixture_scenarios.md`) | director DR-4 |
| R-ENG-005 | blocked-name list | **decided: Option A, no list (D-DES-044)**; option ids still proposed | ART sprite list |
| R-ENG-015 | pitch/stagger | requirements given (`battlefield_scale.md`); numbers need device data | ENG/ART proposals |
| R-ART-005/008/009 | world answers, brief wording, personalities | **submitted, PROPOSED** (`design/art_answers_r_art_005_008_009.md`) | director DR-5 |
| KI-DES-043 | wild two-Beast encounters | open | ENG decision |
| KI-DES-044 | Tamer gate access | final recommendation `design/tamer_gate_recommendation.md` (L4), PROPOSED |
| DD-1 starter kit | grant specification | `design/starter_kit_spec.md`, on hold | director |
| Decision register | what awaits whom | `design/decision_register.md` | | director DR-8 |
| KI-DES-047 | Prospector difficulty | open | director/human play |
| KI-DES-048 | guided fight/early band not built | open | ENG |
| N3 | tile-level region layout | not done | ENG map format, DES |
| Appendix B `battler` field | outside DR-6; waits for ENG schema agreement | | ENG |
| `not_adjacent` wording and fixture scenario N1 | HELD by the director (D-DES-045/046); the guided first fight itself stays approved (D-DES-041) | | ENG answer / director |

## 5. Requires director approval
DR-1…DR-11 in `design/calibration_round2_des.md` §12, plus DD-1 (hold), DD-3…DD-6 (`design/vs1_content_package.md` §9), KI-DES-044, Q-FM6 (client), Q-FM3 (client), Tamer Center vs Trainer Center (DR-2).

## 6. Blockers
DES is not blocked on ENG or ART for anything in §4 except KI-DES-043 (ENG answer), N3 (ENG map format) and R-ENG-015 (device data).

## 7. Next task (single)
After the director's review: write the approved items into the briefs, GDD §14.3, terminology and acceptance checklist, then commit the migration.
