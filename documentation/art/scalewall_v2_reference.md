# Scalewall v2: approved visual reference (mechanical construction and colour direction)

Decision: **D-ART-045**, director, 2026-12-22. Option A: the Scalewall v2 candidate is accepted as the **visual and construction reference only**. It is **not** an approved final production asset, its silhouette is **not** approved as final, and the Mudhorn-separation issue stays open (KI-ART-012). No credits authorised. Gameplay, Beast identity, element rules and all other assets are unchanged. Reference image: `documentation/art/concepts/beast_direction/scalewall_v2/beast_ph_06__battler_v2_candidate.png` (a concept cut-out of the director's study sheet, kept beside the unchanged sheet `scalewall_redesign_study_sheet_v1.png`). Review evidence: `scalewall_v2_candidate_review_v1.md`, `readability/scalewall_v2_review_sheet_v1.png`.

## 1. What is approved (reference scope)
| Area | Approved reference |
|---|---|
| Construction language | Scalewall is a **constructed machine**, not an animal in armour: riveted layered plates, exposed brass gear on the shell, piston cylinders at shoulder and hip, articulated joints with visible collars, an angular mechanical head, a **segmented mechanical tail** built from blocks with glowing joints |
| Beast identity kept | heavy, defensive, low and wide four-legged stance; Mecha element; Tank role; M size class (about 420 px body height); personality "defensive: low braced stance, plates tightened, tail curled in" (DES) |
| Materials | grey steel and dark steel dominant; brass and gold for the gear, trim and claws; light rust and wear on plate edges; no organic skin, fur or scales on the body |
| Colour direction (swatches in the study sheet) | Steel grey `#95969A` (dominant), dark metal `#34373D`, brass `#C7903E`, Mecha orange `#F47317` (accent and energy only), neutral detail `#A29893` |
| Orange rule | restrained: selected mechanical components, joints, energy mechanisms and illumination only. Measured on the candidate: about 41 % low-saturation grey, about 38 % very dark steel, about 10 % brass, about 2 % bright orange (approved Scalewall 0.1 %) |
| Not allowed | a generic humanoid robot; a single glowing visor as the defining feature; orange as the main body colour; baked text |
## 2. What is not approved or not decided
- The candidate as a final battler, portrait or card (no production files exist; planned names `beast_ph_06__battler_v2.png`, `__portrait_v2.png`, `__card_v2.png`, new files only).
- The candidate's **silhouette** (a smooth dome with a looped tail). Pistons and stepped plates do not break the outline, so Mudhorn separation is unchanged (overlap 0.61 / 0.62 / 0.62 against the approved 0.60 / 0.62 / 0.63).
- Any change of the **Mecha element colour** in UI, icons and the element system: it stays grey (D-ART-043). Orange is a Scalewall accent only.
- Replacing the approved `beast_ph_06__*` files (unchanged and in use).
## 3. Things this changes in the documentation (ART-owned only)
| Document | Change |
|---|---|
| `asset_tracker.md` row `beast_ph_06` | pointer: approved assets unchanged; v2 reference accepted (D-ART-045), production files not produced |
| `handoff/art.md` | H-ART-0089, R-ART-028 note, request R-ART-029 (DES brief) |
| `decisions.md`, `known_issues.md` | D-ART-045, KI-ART-012 (open silhouette issue) |
| DES `beast_ph_06.md` | **DES owns it** and must follow D-ART-043 wording; ART also asks DES to note that its inspiration line (pangolin, riveted plates) and body plan ("domed back") are superseded by the construction reference above, subject to DES and the director (R-ART-029) |
## 4. Open issue: silhouette separation from Mudhorn (KI-ART-012) and the options
Measured overlap with approved Mudhorn: candidate 0.610 / 0.620 / 0.624 (64 px / true scale / best shift); the best silhouette variant (C, extended tail) 0.568 / 0.500 / 0.565. The Mudhorn file is not changed in any option.
| Option | What | Credits (min / expected / max) | Notes |
|---|---|---|---|
| 1 | Leave the silhouette; rely on colour and material (dark steel and orange against warm fur) and the element cue | 0 / 0 / 0 | colour and greyscale already differ strongly; the 64 px silhouette stays close to Mudhorn's (about 0.62). Needs DES to rule whether B-3 is met on colour and material (R-ART-027) |
| 2 | Silhouette refinement by generation: three silhouette variants (Variant C as the base: raised tail arch, upright pistons or an exhaust stack on the back, stepped or flat top, forward angular head), then one master | **4 / 7 / 12** | yield unmeasured (assumption); not authorised |
| 3 | Manual paint-over of the candidate by ART (add upright piston and stack shapes and a raised tail from the candidate's own parts) | 0 / 0 / 0 (ART time, not credits) | quality risk (cut-out edges, consistency); changes the reference, so needs the director's approval first |
| 4 | Retarget Mudhorn's silhouette | n/a | **not allowed** (approved, keeps horns and organic rocky anatomy) |
| 5 | Combine 1 and 3 or 2 after measuring on a backdrop in the build | as chosen | measure in-engine (Beasts 03 to 08 not yet shown; D-ENG-034) |
Remaining Scalewall production after the issue is settled: v2 battler, portrait, card built procedurally (0 credits); ENG import and display; review in the build and on the Redmi 14C. Phase 2 (the other seven Beasts) and Phase 3 (VFX) do **not** start until the director separately authorises them.
