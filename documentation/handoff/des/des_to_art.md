# DES → ART (PROPOSED structure; draft, not committed)

Sender: DES. Updated 2026-12-22 at main 91eaa98. Receiver: ART acknowledges each row in `art/art_to_des.md`. Specs are linked, not copied. Presentation never changes a rule: DES is authoritative for gameplay (formation, targeting, costs).

## A. Content and visual facts in force
| ID | Requirement | Source | Class |
|---|---|---|---|
| D2A-01 | 8 VS-1 Beasts, size classes: 01 S, 02 M, 03 M, 04 S, 05 M, 06 M, 07 L, 08 L; ids `beast_ph_01…08`; names are `PH_` placeholders | `data/beasts/`, `design/vs1_roster.md` | P |
| D2A-02 | **No row roles**: formation is free; row scale 0.8/0.64/0.52 is a depth cue only and never encodes strength, rarity or role | `design/battlefield_scale.md` A2 | DIR-VS1 |
| D2A-03 | Fainted player Beast stays visible, dimmed, in its slot; the enemy-style fade to 0 is not used for player Beasts | `design/vfx_review.md` C7 reconciliation (D-DES-036) | DIR-VS1 |
| D2A-04 | Capsule is **activated, not thrown**; capture appearance still TBD (Q-V1) | GDD §5, KI-DES-030 | CA / TBD |
| D2A-05 | Readability floors for the phone build: Beast ≥ 1.2 cm (target 1.5 cm) at the Back row, ≥ 24 dp icons, ≥ 12 sp text, ≥ 48 dp taps; overlap ≤ 25 % of the smaller silhouette; HP bar, row label and status chip never covered; draw order Front over Mid over Back | `design/battlefield_scale.md` A1–A5 | **P, unmeasured; device is Redmi 14C (D-DES-034)** |
| D2A-06 | Battle effects: Guard vs Defend distinct, status icons persistent with turns, `guarded`/`defending` flags | `design/vfx_review.md`, `vfx_followthrough.md`, D-DES-025/032 | DIR-VS1 |
| D2A-07 | Cards: 24 + Basic Attack; costs and cooldowns in `data/cards/`; **Leaf Dart now cost 2 / power 14**; five cards have cooldowns (Ground Stomp 1, Bloom Haze 1, Shock Coil 2, Iron Guard 2, Rune Boon 2) | `data/cards/`, `design/cards.md` | P / DIR-VS1 for Leaf Dart |
| D2A-08 | World: one region, hub with the Tamer Center exterior only (no interior), forest west, river east, cave north behind the Cave Gate, footbridge, 2 discovery places; **no lore**; cultural care rules (no real ethnic or indigenous group as an enemy) | `design/world/vs1_region.md`, `calibration_round2_des.md` §5 | P |
| D2A-09 | Habitat ids for naming: `hab_dense_forest`, `hab_river_lake`, `hab_cave` | `data/habitats/` | P |

## B. Proposed, waiting for the director
| ID | Item | Source | Waiting on |
|---|---|---|---|
| D2A-10 | **Approved (DR-5, D-DES-045):** R-ART-008 sentence and the eight personalities (presentation only; Stinkbloom faceless: petals, haze, vines), now in the briefs. R-ART-005 world answers remain PROPOSED | `design/art_answers_r_art_005_008_009.md`, `design/beast_briefs/` | none |
| D2A-11 | **Approved and applied (DR-6 items 1, 3–9):** briefs no longer carry "preferred row" or rig-clip wording; GDD §14.3 now says static battlers. ART-owned docs (`departments/ART.md`) are yours to update | `design/director_review_pack_dr3_dr6.md` | ART |
| D2A-12 | **Decided (D-DES-043):** display name "Tamer Center" (matches D-ART-038); v1 name "Trainer Center" stays recorded; identifiers stay; client confirmation pending (KI-ART-005) | `calibration_round2_des.md` §9 | director: done |
| D2A-13 | If loaners are approved (not approved today): a "Loaner" tag in the pre-battle and battle UI, Sailback/Scalewall as loaners | `design/tamer_gate_comparison.md` | DR-8 |

## B2. Answered 2026-12-22 (D-DES-047, approved D-DES-048): see `design/art_requests_r_art_027_029_des_1_6.md`
R-ART-028 and R-ART-029 applied to `beast_ph_06.md`. **R-ART-027 (B-3 criteria) and DES-1…DES-6 (card interaction) are APPROVED as proof requirements** (not completed gates; no combat-rule change). ART may build the proof; **B-3 stays OPEN** until the proof exists and the three-tester Mudhorn-versus-Scalewall reader test is completed and reviewed. No credits, redesign or VFX expansion authorized.

## B3. B-3 ownership (D-DES-049)
ART owns the R-ART-027 proof (3 working days) and the three-tester 64 px reader test (2 working days after the proof); protocol and evidence list in `design/b3_review_checklist.md`; readers do not get the two Beasts identified beforehand; deadlines are targets, report blockers with revised dates; DES reviews, the director decides; B-3 OPEN.

## B4. B-3 protocol Option (a) (D-DES-050)
Six-Beast familiarisation only; Mudhorn and Scalewall never named or shown before the test; readers describe the two target Beasts in free text; DES maps blind with a rule fixed beforehand (`design/b3_review_checklist.md`); the director supplies readers, observer and schedule, and ART starts only after that confirmation.

## C. Unresolved / needs from ART
| ID | Item |
|---|---|
| D2A-20 | Tile-level region layout (N3) is not done; placement guidance only. ART must not treat the sketch as final |
| D2A-21 | Closing rows in your tables that DES answered: R-ART-001/004 (H-ART-0009), R-ART-013/016/018/019/020/021/023 (D-DES-025/032/033/035/036/038/039) |
| D2A-22 | Confirm `validate:assets` status for all 8 Beasts after D-ART-029 enhancement (acceptance B-2/B-3 are OPEN) |
| D2A-23 | Which cards need cost-gem/art updates after Leaf Dart 1→2 (ART noted in H-ART-0083: none needed in the dock) |
| D2A-24 | Credits and capacity warnings that affect the 8-Beast scope (KI-ART-003) |

## D. Not for ART now
Quests, audio (DD-6), 3×3 production (stress study only), bulk card art (held by the director).

## B5. R-ENG-015 visual review (D-DES-052)
Spacing, depth ratios and ground anchors for v2 sent to ART for review; reply pending.
