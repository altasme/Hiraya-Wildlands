# Phase 2: seven-Beast exaggerated redesign concepts (H-ART-0098): submission for the director

> **Superseded in part by `phase2_concept_selection_v1.md` (H-ART-0099): the director's selections replace ART's picks listed below. Kept as the record.**

**Status: GENERATED CONCEPTS ONLY.** None is production-ready, imported, integrated or device-verified. Approved `beast_ph_0X__*` files and the Scalewall v2 reference are unchanged; each approved reference is shown beside its concepts. VFX not started. B-3 OPEN. Handoff migration untouched.

## Credits (per Beast, running balance)
| Beast | Round 1 variants a/b/c | Expression pass | Credits | Status |
|---|---|---|---|---|
| 01 Sprigdeer (Flora) | 3 | 1 | 4 | concepts |
| 02 Mudhorn (Terra) | 3 | 1 | 4 | concepts |
| 03 Hoodfang (Venom) | 3 | 1 | 4 | concepts |
| 04 Sailback (Aqua) | 3 | 1 | 4 | concepts |
| 05 Sparkeel (Volt) | 3 | 1 | 4 | concepts |
| 07 Glimmerbat (Arcane) | 3 | 1 | 4 | concepts |
| 08 Stinkbloom (Flora, faceless) | 3 | 0 (faceless; no expression pass) | 3 | concepts |
| **Phase 2 total** | 21 | 6 | **27** | |
Scalewall earlier: 5. **Spent 32 of 185; 153 left** (ledger 250 / 97 used). Every job id and prompt is in `concepts/beast_direction/phase2/` (`gen_phase2.py`, `gen_phase2_expression.py`, `beast_ph_0X/job_*.json`). No credits on VFX. The 6-credit expression pass was added after your exaggerated reference sheet arrived mid-turn (`concepts/beast_direction/director_exaggerated_reference_b3_check_v1.png`; per-Beast tiles in `phase2/director_ref/`); it used your tile only as an attitude guide, not for anatomy.

## What was done
Round 1: three exaggeration directions per Beast from the approved battler as the only identity reference (a/b/c, see each sheet). ART picks: variant a for all seven, then, for six, an expression pass on the pick (fanged, fierce, characterful faces) against your reference. Cut-outs: procedural, same edge treatment as Scalewall (no recolouring).

## Files (`readability/`)
- Per Beast (approved vs each concept, silhouette, 64 px colour, greyscale): `phase2_beast_ph_01_concepts_v1.png` ... `_08_`
- Eight-Beast comparison, ART picks + Scalewall: `phase2_eight_beasts_redesign_fullsize_v1.png`, `phase2_eight_beasts_redesign_64px_v1.png` (colour, silhouette, greyscale, dark); baseline for comparison: `phase2_eight_beasts_baseline_*`
- Data: `phase2_metrics_v1.json`; scripts `make_phase2_review.py`, `measure_body_height.py`

## Readability numbers (ART measurements, not a pass; DES: no threshold)
Largest 64 px silhouette overlap with any other Beast, approved vs pick: Sprigdeer 0.508 to 0.444; Hoodfang 0.468 to 0.501; Sailback 0.473 to **0.558 (Scalewall)**; Sparkeel 0.313 to 0.470; Glimmerbat 0.508 to 0.452; Mudhorn 0.515 to 0.525 (Scalewall); Stinkbloom 0.468 to 0.482.
Most similar pairs in the redesigned set: Sailback-Scalewall 0.558, Mudhorn-Scalewall 0.525, Hoodfang-Stinkbloom 0.517 (baseline set: Mudhorn-Scalewall 0.515, Sprigdeer-Glimmerbat 0.508). Mudhorn vs Scalewall is not improved by this phase; B-3 still depends on the reader test.

## Sizing: your rule and a conflict that needs a ruling
You asked that tail and decoration not substitute for body height. ART measured two things (`body_height_measure_v1.json`, proxy = silhouette with thin parts removed by morphological opening; NOT a ruled definition):
- **Actual production practice:** all eight approved battlers have silhouette height = size class (360/420/480, feet to top, including Sprigdeer's leaves, Sparkeel's arch, Hoodfang's hood, Glimmerbat's crystals). Spec 3.0 calls it "body height" but defines it as feet to the top of the silhouette.
- **Body-only:** the proxy gives a body of only 43 % (Sparkeel) to 100 % (Hoodfang, Mudhorn) of the silhouette height across the approved set, so a body-only rule would resize every approved Beast, not just new ones.
Comparison sheets use the actual practice (silhouette = class) and print the body proxy beside each concept. **Correction to my Scalewall presentation:** I said Scalewall's body mass was 0.955 x Mudhorn's at M; that included the tail and stacks. By the body proxy its body is about 0.79 x Mudhorn's at M (about 1.03 x at L 480). If you want body-only sizing, Scalewall should be class L (DES owns the class). Needs your ruling, then DES and ENG.

## Findings and risks
- **Mudhorn:** your reference sheet shows a roaring bear; the approved ruling (D-ART-043/R-ART-028) is horned bison, not a bear. The expression pass kept the short blunt horns but the snarling head reads bear-like. Decide: keep the snarl, or return to the calm bison head (variant a, no expression pass).
- **Sailback** (pick) is now closer to Scalewall at 64 px (0.558). Variant b (river drake) scores 0.472; ART suggests b or a re-roll if that pair matters.
- **Sprigdeer:** the expression pass barely changed the face and left a pink edge halo on the leaves; weakest of the six. Concept a without the pass is the cleaner file.
- **Sparkeel:** violet-tinted spark fringes at the dorsal spikes (aura vs spill), and its zig-zag body is now a very large, low-readability-at-small-size shape; check in the build.
- **Stinkbloom:** faceless kept; art direction adds drooping spore pods. Hoodfang-Stinkbloom silhouettes are similar (0.517, both tall and narrow).
- All cut-outs are procedural concept quality; each production battler still needs a clean edge pass, sizing to its class and anchors (`battler_anchor_spec.md`).
- Element identity: body hues were kept; the element cue stays in the UI (DES ruling).

## Not done
No production battlers, portraits or cards; no import, integration, in-build review or Redmi 14C check; no VFX; no reader test (B-3 open, testers needed); the DES Scalewall brief note and the body-height ruling are pending. Nothing replaces an approved file.
