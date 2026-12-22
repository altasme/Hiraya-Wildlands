# Scalewall production-art pilot (H-ART-0101): candidate, export spec, concept comparison

Status: **production CANDIDATE, not approved, not imported, not integrated, not device-verified.** 0 credits spent (32 of 185 used, 153 left). Source: director-selected concept Candidate A + Face 2, class M (D-ART-054). The approved `client/assets/beasts/beast_ph_06/` files and Mudhorn are untouched; nothing was written to `client/`. B-3 stays **OPEN and NOT VERIFIED** (reader test deferred by the director; not on this milestone's path, not removed from the acceptance checklist).

## 1. Candidate file
`documentation/art/production_pilot/scalewall/beast_ph_06__battler_v2.png`
| Item | Value |
|---|---|
| Dimensions | **602 x 436 px** (silhouette 586 x 420 + 8 px transparent padding per side) |
| Format | PNG, 8-bit RGBA, straight (non-premultiplied) alpha, lossless, 411 KB, facing right |
| Size class | **M = 420 px feet-to-top silhouette height** (spec §3.0 rule, unchanged; body-only sizing not used) |
| Approved file for comparison | 582 x 436 (so the candidate is 20 px wider, same height) |
| Proposed anchors (M file, unchanged from concept review, PROPOSED) | ground (0.56, 0.979), body (0.52, 0.55), eye/cast (0.89, 0.49) |
| Reproduce | `make_production_battler.py` (source: `scalewall_v3/refined_A_face2.png`), then `make_pilot_review.py` |

Pipeline (repeatable for the other Beasts): alpha clean (drop specks, contract the soft ring ~1 px at full res) -> edge colour taken from the interior -> premultiplied Lanczos downscale to the class height -> light unsharp (RGB, interior only) -> re-decontaminate edge ring -> alpha floor 8/255 and island removal -> 8 px padding.

## 2. Checks (`scalewall_pilot_checks_v1.json`)
- Size class M: silhouette height 420 = **pass**. Padding: 8 px fully transparent on all sides = **pass** (spec asks 4 px; validator pad rule is 4).
- One connected component; 0 stray islands; minimum non-zero alpha 8; no colour stored under zero alpha; 0 magenta-tinted edge pixels = **pass**. (First export had 1,134 faint alpha-haze islands, found by this check, and was fixed.)
- Edges read clean on light, dark, white, black and magenta mattes and at 4x zoom (`scalewall_pilot_edges_v1.png`). Semi-transparent ring: 7,974 px (~1-2 px wide). Some brass highlights at the rim are bright by design, not halo.
- Colour: bright-orange share 0.3 % (accent restrained; eye, tail lenses and tube glow keep it), steel/dark metal dominant. Mean luma 73.2 (concept 73.1).
- NOT checked: Godot import (no Godot run here), in-engine filtering/mipmaps look, real device.

## 3. Against the approved concept (`scalewall_pilot_vs_concept_v1.png`)
Production is the concept, cleaned and downscaled, **not repainted**. Silhouette overlap 0.997, area ratio 0.999, interior colour difference mean 6.1 / p95 21.3 (of 255), almost all at edge lines. Changes made: (1) specks and ~1 px soft rim removed (the pale under-toe edge noted at concept stage is gone), (2) edge colours decontaminated, (3) 1,440 -> 586 px downscale with light sharpening, (4) 8 px padding. No shape, face, tail, stack, colour or accent changes. Not changed and still open: the source is a generated image, so panel details are not hand-corrected (some gear teeth and rivets are painterly noise); a painter's pass would be a separate, costed step.

## 4. Readability at display size (`scalewall_pilot_display_size_v1.png`, `..._backgrounds_v1.png`)
Display heights are NOMINAL (ENG's device-floor rows Front 284 / Mid 231 / Back 184 px; 153.7 game px per cm on a Redmi 14C, unmeasured; the real battle scale is not set). The file at 420 is 1.5x oversampled for Front.
- Eye glow area: 82 px (file), 37 (Front), 26 (Mid), 17 (Back). Visor, eye and tail segmentation read at Front and Mid; at Back (184) the eye is a small orange dot and the tail rings/gears blur but the silhouette (curled tail, three stacks) stays distinct.
- Backgrounds A/B/C are ART's PROPOSED concepts, not approved game backgrounds. Steel sits clearly against the green clearing and both light and dark mattes; the grey metal is lowest-contrast on mid-grey and on the misty blue-grey of backdrop B (see sheet).
- 64 px overlap vs Mudhorn 0.515 and Sailback A 0.558 are unchanged (concept numbers); readability of that pair is part of deferred B-3.

## 5. Export specification for ENG (PROPOSED until ENG accepts)
- Final name when approved: `client/assets/beasts/beast_ph_06/beast_ph_06__battler.png` (replacing the approved file needs separate director authorisation; not requested now).
- Godot import per asset_spec §1: lossless (`compress/mode=0`), `process/premult_alpha=false`, `mipmaps/generate=true`. Static battler, no rig/parts (D-ART-015); portrait (512x512) and card (512x720) for the redesign are not made.
- Facing right; draw at class height 420 file px; pivot at ground anchor above.
- Validator: expect no errors on dimensions; the existing 8 warnings (rig/parts, R-ART-011) are ENG-owned.

## 6. Effort estimate (PROPOSED, ART's judgement from this pilot, not measured production data)
- Per Beast, cut-out to contract file with the scripted pipeline and review sheets: about 0.5 working session, 0 credits (as done for Scalewall).
- Add per Beast: portrait + card crop/compose about 0.5 session; production painter's cleanup (hand-fix gear/panel noise, face) if the director wants it: not estimated, needs a trial on one Beast and a decision on who paints.
- Seven remaining Beasts procedural pass only: roughly 3.5 sessions plus review; Sparkeel (thin tips, violet fringes) and Sprigdeer/Hoodfang/Stinkbloom need extra edge care (concept stage showed it).
- Credits: none needed for this pipeline; any regeneration or paint-over by AI would be quoted first.

## 7. Open items / decisions needed
1. Director review of this candidate (go/no-go to repeat the pipeline on the seven).
2. Whether a hand painter's pass is wanted before ENG import (cost not known).
3. DES: Scalewall class stays M (director); body-height ruling still pending for any future change.
4. B-3 reader test deferred (testers, familiarisation conflict) and remains OPEN / NOT VERIFIED.
