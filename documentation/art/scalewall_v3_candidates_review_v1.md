# Scalewall exaggerated-direction candidates A/B/C (H-ART-0094): review for the director

**Status: GENERATED CONCEPTS ONLY.** Not production-ready, not imported, not integrated, not device-verified. Approved `beast_ph_06__*` files and the v2 reference are unchanged. Authorised by the director (exaggerated Beast art redesign); 3 jobs, **3 credits spent, 182 left** (ledger 250 / 68 used).

Reference given to the generator: the approved v2 reference (D-ART-045) on a magenta field. Prompts and job ids: `concepts/beast_direction/scalewall_v3/gen_scalewall_v3.py`, `job_A/B/C.json`. Individual full-size images: `scalewall_v3/cand_A.png`, `cand_B.png`, `cand_C.png` (chroma-key cut-outs of `raw_*.png`, magenta halo not hand-cleaned).

| | A "siege engine" | B "bulwark" | C "walking cannon" |
|---|---|---|---|
| Idea | forward-heavy body, three exhaust stacks, tail arching high ending in a mallet block | very low wedge behind a giant ram-prow shield, long straight spiked tail | tall piston-legged body, back-mounted cannon and flywheel, spiked ring tail |
| Max 64 px silhouette overlap with any other Beast | 0.520 (Mudhorn) | 0.558 (Sailback) | 0.586 (Mudhorn) |
| True-scale overlap with Mudhorn (best shift) | 0.536 | 0.492 | 0.581 |
| Value-pattern difference vs Mudhorn (0-255) | 27.5 | 22.0 | 22.5 |
| Width/height | 1.36 | 2.70 | 1.35 |
| Bright orange share (this script's definition) | 4.8 % | 4.0 % | 4.5 % |
Approved Scalewall on the same measures: 0.599 (Mudhorn), 0.632, 25.7, 1.55.

## ART assessment (recommendation, not a decision)
- **A is the best fit.** Lowest overlap with everything; the stacks and the raised tail break the outline both at the top and at the rear, the stance stays heavy, low-ish and defensive, M-class footprint. Reads as machinery, not an animal in armour.
- **B** is very distinctive but a 2.7:1 shape is a layout problem for a Mid-row plate and the head is small and hidden (weak face and personality). Not recommended without a size-class ruling.
- **C** has a strong outline but is tall and spindly, which contradicts the "heavy, defensive" role and the tank personality; its overlap with Mudhorn is nearly unchanged (0.586).
- Overlap numbers are information, not a pass (DES: no threshold; B-3 open). The 64 px sheets show A separated by silhouette, value and material; Mudhorn/Scalewall remain a reader-test question.

## Risks and not done
- **Orange is above the approved restraint.** The v2 reference measured about 2 % bright orange; the candidates glow at every joint and read about 4-5 % by this script (a different definition from the earlier measure, so not strictly comparable). A would need orange reduced before acceptance; ART proposes a corrective pass rather than accepting it as is.
- Faces: A's head is small and fairly generic; "more expressive face" is only partly met.
- Cut-outs are concept quality; a production battler needs a clean cut, size-class fit (M, 420 px body), portrait and card.
- No in-engine test; ENG shows only Beasts 01-02 (D-ENG-034). Nothing device-verified.
- Phase 2 (seven Beasts) is NOT started: it waits for your review of the Scalewall direction. Phase 3 (VFX) not started.

Sheets: `readability/scalewall_v3_candidates_vs_mudhorn_v1.png`, `scalewall_v3_{A,B,C}_eight_beasts_64px_v1.png`, `scalewall_v3_baseline_eight_beasts_64px_v1.png`; data `scalewall_v3_metrics_v1.json`; script `make_scalewall_v3_review.py`.
