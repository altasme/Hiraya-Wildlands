# Scalewall Candidate A, face refinement (H-ART-0096): submission for the director

**Status: CONCEPT REFINEMENT.** Not production-ready, not imported, not integrated, not device-verified. Approved `beast_ph_06__*` and `beast_ph_02__*` files unchanged; `cand_A.png`, `raw_A.png`, `refined_A_p1.png` kept. Handoff migration untouched; B-3 OPEN.

**Credits:** director limit 4; **2 jobs spent** (`jobface_1.json`, `jobface_2.json`; 1 credit each). Scalewall total 5 (3 + 2). **180 left** of the 185 authorised; ledger 250 / 70 used. Stopped at 2: both outputs kept the body, tail, stacks and silhouette; no further spend needed or requested.

Method: `refined_A_p1.png` on a magenta field as the only reference; prompt = keep everything, change only head and face (`gen_scalewall_v3_face.py`); then the same colour and edge treatment as before (`refine_face.py`, identical logic to `refine_A_procedural.py`).

| | Face 1 "bulldog" | Face 2 "scowl visor" |
|---|---|---|
| File | `scalewall_v3/refined_A_face1.png` | `scalewall_v3/refined_A_face2.png` |
| Head | broad steel head, heavy brow, round amber eye with pupil ring, vented snout, two brass tusks, heavy jaw | wide angular head, visor brow with brass crest, glowing amber lens eyes in a scowl, clamping jaw with square brass teeth, piston cheeks |
| Read | memorable and the eye reads at small size, but comic (boar-like snout); less "defensive machine" | fierce and clearly mechanical, stern defensive attitude; eye and brass teeth read well |
| Max 64 px silhouette overlap with any Beast | 0.523 (Mudhorn) | 0.515 (Mudhorn) |
| True-scale overlap with Mudhorn (best shift) | 0.553 | 0.543 |
| Value-pattern diff vs Mudhorn (of 255) | 27.0 | 27.2 |
| Bright orange (script definition) | 0.2 % | 0.3 % |
Candidate A before the face: 0.520 / 0.536 / 27.5 / 4.9 %. Approved Scalewall: 0.599 / 0.632 / 25.7.

**ART recommendation (not a decision): Face 2.** Stronger personality, fits the heavy defensive tank role, and the eye plus teeth carry expression at small size. Face 1 is the safer, friendlier alternative.

## Comparison files (`readability/`)
- Full size, all eight Beasts, size classes S 360 / M 420 / L 480: `scalewall_v3_face1_eight_beasts_fullsize_v1.png`, `scalewall_v3_face2_eight_beasts_fullsize_v1.png`
- 64 px, all eight (colour, silhouette, greyscale, on dark): `scalewall_v3_face1_eight_beasts_64px_v1.png`, `scalewall_v3_face2_eight_beasts_64px_v1.png`
- Scalewall options against Mudhorn, same height, with silhouettes: `scalewall_v3_face_vs_mudhorn_v1.png`
- Metrics: `scalewall_v3_face_metrics_v1.json`; script `make_scalewall_v3_face_review.py`

## Caveats
- Overlap with Mudhorn is still the closest of any pair (about 0.52); it is lower than the approved Scalewall (0.599) but this is information, not a pass. Mudhorn separation still needs the independent reader test (blocked on testers); B-3 stays OPEN.
- "Bright orange" at 0.2-0.3 % is below the approved v2 reference (about 2 %); visible burnt-orange glows remain (about a quarter of the body pixels are orange-hued but dark, any brightness). If you want a stronger accent, it is a procedural dial, 0 credits.
- Size class: the full-size sheet scales by total height (tail included). The production contract measures body height (M 420), so the production battler will be sized separately. Not decided here.
- Cut-out edges are cleaned procedurally; a production battler still needs a final edge check on the target backdrop and sizing to 436 px.
- Nothing here changes any ruling; the seven-Beast phase and VFX are not started, waiting for your review.
