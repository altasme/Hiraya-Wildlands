# Revised Direction Test — front-facing everything, matched to the approved Beast artwork (ART, 2026-12-22, H-ART-0154)

Director correction (D-ART-087): P1a is **not** the style lock; all tested assets must be front-facing (homes, trees, shrubs, lamps, benches, planters, notice boards, signs); the approved Beast artwork is the visual benchmark (technique, detail, colour, light, edges, materials, personality). Budget: up to 3 credits for this test only. **Spent 2 credits (3 allowed); 1 unused. Credits remaining about 126.** Not P1b/c/d. Stopped for review.
Status: produced, keyed, cut, composited. **Not** approved, imported or integrated. No filter applied to artwork. No mirroring.

## 1. Beast artwork reviewed (the benchmark)
Source: the eight integrated, approved battlers `client/assets/beasts/beast_ph_01..08/*__battler.png` (strip: `documentation/art/overworld/direction_test_beast_match/approved_beasts_strip.png`). Not used as benchmark: the richer enhancement candidates, which are not approved.
Observed characteristics:
- **Technique:** semi-realistic digital painting with material-specific layered texture: individual fur strands and clumps (Mudhorn), plate grain and chips (Scalewall), leaf veins and fine coat hair (Sprigdeer), scale mottling (Sailback). No visible impasto, no paper grain, no gouache flatness, no storybook simplification, so the earlier "gouache / oil / storybook" wording was the wrong target.
- **Light:** warm key from the upper left, a **thin warm gold rim light along lit edges**, cool purple-blue fill in shadow, strong form shading (clear volume).
- **Colour:** rich, warm, saturated earth tones with teal, purple and orange accents; deep shadows.
- **Edges:** soft painted edges with a warm rim, thin dark-hue accent lines on leaves; not hard black outlines, not glossy.
- **Personality:** characterful fantasy-adventure, expressive eyes, detailed but readable silhouettes.
Crude proxies (not decisive): saturation Beasts 52%, P0/P1a environment 44%, **new test 65% (too high)**; shadow depth (5th percentile luma) Beasts 41, previous environment 49, new 37; rim light (edge brighter than body): Beasts -15.9, previous environment -3.9, **new -6.5 (rim present but weaker than the Beasts)**; mid-frequency texture energy Beasts 11.2, previous environment 10.4, new 10.7 (similar, proxy cannot tell fur from stucco).

## 2. Side-by-side (zero credit)
- `style_comparison_beast_vs_environment.png`: Beast crops vs the previous P0/P1a assets at the same pixel density. Visible gap: environment was flatter, cooler, without rim light, with a simplified storybook/impasto look; the Beasts have layered material rendering.
- After the test: `dt_style_comparison_beast_vs_new_100pct.png` (Beast crops vs the new assets).
Metrics: `beast_vs_environment_metrics.json`, `dt_metrics.json`.

## 3. Front-facing rule applied to every tested asset
| Asset | Before | Rule now | Action in this test |
|---|---|---|---|
| Home (R2, P1a V1/V2) | front-facing | front-facing, roof band visible | kept as architecture reference; regenerated with the Beast finish reference |
| Tree | three-quarter | straight-on, symmetrical canopy, trunk and roots seen from the front | regenerated |
| Shrub | three-quarter | straight-on | regenerated |
| Lamp post | nearly front, lantern turned | straight-on, banner flat | regenerated |
| Bench | turned three-quarter | straight-on, seat top a thin sliver | regenerated |
| Planter | three-quarter | front face to the viewer, rim top a sliver | regenerated |
| Notice board | turned about 30 degrees | straight-on, symmetrical | regenerated |
| Sign (new) | none | straight-on, one post | new |
No asset is mirrored, rotated or reused from the earlier three-quarter versions. Ground details remain ground-plane (not in this test); the director's earlier "trees three-quarter" orientation is superseded by this correction.

## 4. Smallest number of generations and what was done
Unchanged-asset reuse was not possible: only the home was already front-facing and the Beast finish had to be applied to it too, so reuse of the earlier crops would have kept the wrong finish. Minimum design: **1 home job + 1 mixed sheet job (7 objects)** with a Beast style reference, **1 reserve** for one retry. Executed:
- **DT_HOME** (1 credit): references = P1a V1 home (architecture) + Beast composite (finish). Front-facing, compact aspect, door about 37% of height.
- **DT_SHEET** (1 credit): reference = Beast composite. Seven objects, all straight-on: tree, shrub, lamp, bench, planter, notice board, sign.
- The reserve credit was not needed to demonstrate the direction. Ledger: `source/direction_test_beast_match/ledger.json` (each job debited 1). Prompts in `gen_direction_test.py`. Style text reuses the project's own Beast enhancement wording ("premium hand-painted 2D... warm key light with a gentle warm rim light and cool fill shadows"), not my own medium interpretation.
**Correction of my earlier statement:** I told you the REST API had no reference-image mechanism and that consistency must come from sheets and post-processing. That was wrong in practice: the project's Beast work already used the `images=` field (two references, verified at 1536x1152 for 1 credit) and `documentation/art/style_guide.md` §152 says so. I missed it. This is the key tool for cohesion and changes the production plan.

## 5. Results (my assessment; your eye decides)
Images (`documentation/art/overworld/direction_test_beast_match/`): `dt_gameplay_scale_1920x1080.png` (17x9-tile view, proportion table applied, placeholder Tamer, Stage A ground as stand-in) and the 100% comparison above.
**Clearly improved:**
- Every object reads front-facing, symmetrical, with a top sliver; no angled furniture, no rotated board; the tree is a frontal symmetrical canopy.
- Finish is far closer to the Beasts: layered material texture (bark, wood grain, stucco, leaves), warm gold rim light, deeper shadows, richer colour; no glossy glass, no impasto blotches.
- The home came out compact: aspect 1.29 (target about 1.09), about **7.2 tiles wide x 5.6 tall** at the door rule (door 1.1 x Tamer visible height); earlier variants were 8.4 to 8.9 wide.
**Still wrong or uncertain:**
1. **Colour:** everything is warmer and more saturated than the Beasts (65% vs 52%); the tree is olive-gold rather than fresh green, walls are cream-orange. A "cooler, less saturated, fresher greens" correction is needed.
2. **Rim light** is present but weaker than on the Beasts.
3. **Width** 7.2 tiles vs the 6-tile Option B target.
4. Reference composite was accidentally cropped (only about one and a half Beasts visible; my layout overflowed the canvas): the result may improve with a proper reference.
5. The Stage A grass and paving beside it now look flat and off-style; the ground needs the same Beast-referenced treatment (P2).
6. Only one home; repeatability untested; tree variety untested; Tamer is still the grey placeholder, so "same game" with characters is not judged.
7. Door-height estimate uses an eye-measured door fraction 0.37.

## 6. Recommendation
Treat this as a promising style-lock candidate pending your review. Before any production: (a) your verdict on the look; (b) one corrective retry (1 credit, available in this budget only if you authorise using it) to fix colour temperature, the rim light and the home aspect with a repaired reference; (c) then an updated production plan using the reference mechanism (home, furniture, trees, ground all anchored to Beast references; estimates revised, likely lower retry factors).

## 7. Not done
No P1b/c/d, no ground, no DES footprint or map change, no ENG work, no integration. Handoff drafts remain uncommitted.
