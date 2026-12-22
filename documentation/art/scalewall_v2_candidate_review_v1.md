# Scalewall v2: first candidate, comparison evidence and cost (ART, H-ART-0088)

Status: **PHASE 1 CANDIDATE FOR DIRECTOR REVIEW. CONCEPT ONLY: not produced, not imported, not integrated, not device-verified.** Nothing approved was changed or overwritten. **0 credits spent; 185 left.** No credits are authorised by this document; the figures in §6 are proposals.

## 1. What the candidate is (provenance, limits)
- Source: the director's Scalewall redesign study sheet (stored unchanged as `concepts/beast_direction/scalewall_redesign_study_sheet_v1.png`). ART did **not** generate any image for this step.
- Candidate file: `concepts/beast_direction/scalewall_v2/beast_ph_06__battler_v2_candidate.png`, **691 x 418 px RGBA**, a cut-out of the sheet's hero render. Background removed by ART with an automatic GrabCut (OpenCV, installed in this container for the purpose) plus a hand-placed seed for the tail opening: edges and small specks between the legs are not production clean; approved Scalewall is 652 x 420 after trim, so the size is in the right range (size class M). It is a crop, not an original-resolution generation.
- The three silhouette variants are the sheet's three black panels (A low and wide, B raised back, C extended tail), cut out and enlarged 3x: `scalewall_v2/scalewall_v2_variant_*_silhouette.png`. They are shapes only; the hero image is **not** identical to any one of them.
- The folder is `concepts/`, not `client/assets/`; the planned production names are `beast_ph_06__battler_v2.png`, `__portrait_v2.png`, `__card_v2.png` (never over the approved files).
- Measurement: the existing `make_scalewall_mudhorn_comparison.py` run on each image (json in `scalewall_v2/measure/`); review sheet from `make_scalewall_v2_review_sheet.py`: **`readability/scalewall_v2_review_sheet_v1.png`**. The cut-out adds about +/-0.02 of noise.

## 2. Design direction check (ART review of the candidate)
| Direction | Candidate | Evidence |
|---|---|---|
| Looks mechanically constructed, not an animal in armour | **Yes** | riveted steel plates, central brass gear, piston cylinders at the shoulder and hip, visible segmented joints, angular machine head |
| Steampunk | Yes | brass gear, brass trim and claws, rivets, rust-edged steel |
| Grey and steel dominant | Yes | 41 % of body pixels are low-saturation grey and another 38 % very dark steel; brass about 10 % |
| Restrained orange | Yes | bright orange glow about 2 % of body pixels: tail joints, hip and shoulder joints, eyes, a few plate seams (approved Scalewall: 0.1 %) |
| Segmented mechanical tail | Yes | block-segmented scorpion-style tail with glowing joints |
| Heavy, defensive Beast | Yes | low, wide, planted four-legged stance |
| Not a humanoid robot, not defined by a visor | Yes | quadruped; the eyes glow but the identity is the construction |
| Stepped, angular plates | Yes in the colour view; **barely in the silhouette** | the stepping is inside the body, the outline is still a smooth dome |
| More upright, visible pistons | **Not delivered** | pistons are inside the legs and shoulder; no piston breaks the outline |
| Mecha-specific silhouette; clear separation from Mudhorn | **Not delivered** | see §3 |
| 64 px readability | Colour: reads as a dark machine with orange spots. Silhouette: one rounded dome with a looped tail. Greyscale: busy but readable | sheet section 2 |

## 3. Overlap with approved Mudhorn (the existing script; lower = more separate)
| Image | 64 px normalised | True scale, ground-aligned, centred | Best horizontal shift |
|---|---:|---:|---:|
| Approved Scalewall (baseline) | 0.599 | 0.617 | 0.632 |
| **Candidate (hero)** | **0.610** | **0.620** | **0.624** |
| Variant A, low and wide | 0.511 | 0.583 | 0.584 |
| Variant B, raised back | 0.588 | 0.605 | 0.659 |
| Variant C, extended tail | 0.568 | **0.500** | 0.565 |
Candidate against approved Scalewall (how far the shape moved): 0.80 / 0.78 / 0.78, so the candidate is the **same overall silhouette as the approved Scalewall** with a different construction. Only Variant C moves clearly (0.55 from the approved shape and 0.50 from Mudhorn at true scale); none reaches the 0.45 line that ART proposed earlier (not approved; the director has said it is not binding). **Finding:** the redesign solves the identity requirement (a machine) but not the silhouette-separation requirement. The Mudhorn comparison tile in the study sheet shows a horned Mudhorn that is not the approved Mudhorn; ART measured against the approved file.

## 4. Recommendation (PROPOSED)
1. Take the **construction, materials, gear, joints and tail** of this candidate as the Scalewall reference (it meets every identity requirement).
2. It needs a **silhouette pass** before it becomes Scalewall v2: break the dome outline with upright pistons or an exhaust stack on the back, a stepped or flat top, a longer raised tail arch (Variant C is the best of the three) and an angular head that projects forward. Mudhorn stays furred and rounded with horns, so keep Scalewall low-slung and angular.
3. Decide between: **(a)** accept the candidate as the Scalewall v2 reference as it is (0 credits, silhouette separation unresolved at about 0.62), or **(b)** approve a silhouette refinement (credits, §6).
4. Mudhorn remains unchanged.

## 5. Status of the assets
| Item | Proposed | Approved | Produced | Imported | Integrated | Device |
|---|---|---|---|---|---|---|
| Scalewall v2 candidate (cut-out from the study) | yes | **no** | concept cut-out only | no | no | no |
| Scalewall v2 battler, portrait, card (production files) | yes | no | **no** | no | no | no |
| Scalewall approved (`beast_ph_06__*`) | n/a | yes | yes | no `.import` | no (gated by D-ENG-034) | no |

## 6. Credits for the selected design and the remaining work (all unauthorised; proposals)
Ledger: 250 total, 65 used, **185 left**, 0 spent this step. The only measured rate is 1 credit per generated image; yield per redesign image is unmeasured, so expected and maximum figures are assumptions.
| Work | Min | Expected | Max | Note |
|---|---:|---:|---:|---|
| Scalewall v2 (a): accept the candidate as the reference | 0 | 0 | 0 | the v2 files are then built from the cut-out procedurally (a cleaner cut-out is an ART task, not credits) |
| Scalewall v2 (b): silhouette refinement, three variants then one master | 4 | 7 | 12 | as `scalewall_redesign_proof_requirements.md` |
| Scalewall v2 build (v2 battler, portrait, card), ENG import | 0 | 0 | 0 | procedural |
| Phase 2: seven Beasts, assumed like (b) per Beast | 28 | 49 | 84 | unmeasured; lower if the director supplies study images that are accepted |
| Phase 3: combat VFX redesign | not estimated | | | scope is not defined; much of the VFX is procedural; the P0 allowance of 0 to 10 does not cover an exaggerated redesign |
**Position against 185, with P0 (`vs1_credit_estimate_v2.md`: 140 / 193 / 246), Phases 1 (b) and 2, VFX not included:**
| | Min | Expected | Max |
|---|---:|---:|---:|
| P0 + Scalewall (b) + seven Beasts | 172 | 249 | 342 |
| Against 185 | +13 spare | **gap 64** | **gap 157** |
| With Scalewall (a) instead | 168 | 242 (gap 57) | 330 (gap 145) |
No scope or quality is reduced to fit. The funding line is a director decision; Phase 3 adds an unknown amount.

## 7. Decisions needed from the director
1. Scalewall: accept the candidate as the v2 reference (a), or approve a silhouette refinement (b) and its 4 / 7 / 12 credits.
2. If (a): is the silhouette separation of about 0.62 acceptable, or should the silhouette be handled in a later pass?
3. Approve ART to build the v2 production files from the accepted design (new files, no overwrite), and, only after that, Phase 2.
## 8. Not done
No production files; no import or in-engine view; no DES sign-off (DES has not yet edited its Scalewall brief, R-ART-028); no credits; the other seven Beasts and the VFX redesign wait for your approval.
