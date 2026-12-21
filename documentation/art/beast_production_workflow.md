# Beast production workflow (simplified) — PROPOSED, tested on PH_Mudhorn

Status: PROPOSED (director direction 2026-12-21, "simplify the Beast animation pipeline"). Not applied to `asset_spec.md`; ENG must review the clip templates
before they become the contract. Priority: eight polished, battle-ready Beasts inside the ₱8,300 budget, not maximum animation complexity.

## Per-Beast stages and gates (each gate is a director approval)
1. Silhouette thumbnails, director picks one (done for all eight).
2. Painted master, director approves it.
3. Portrait and card artwork (cropped or composed from the approved master; no extra generation unless the director approves credits).
4. Animation at the lowest tier that still feels alive and responsive in tactical combat (below), reviewed in engine.
5. ENG hand-off (rig scene, atlas, layout, check output).

## Animation tiers (choose the simplest that works; mixing allowed)
| Tier | Technique | Use when | Cost drivers |
|---|---|---|---|
| A. Cutout, minimal | 5-6 parts (head, ears or crest, torso, legs as 2 parts, tail); template clips from `client/assets/_pipeline/clip_templates.gd` with a small per-Beast config | quadrupeds and compact bodies (Mudhorn, Sprigdeer, Scalewall) | slicing and fills; no per-clip hand work |
| B. Cutout chain | bone-chain body for limbless or long bodies (Hoodfang, Sparkeel); same templates for idle/hit/capture, hand-tuned attack and cast | snakes and eels | chain segmentation |
| C. Hybrid / limited frames | a few painted key poses (e.g. wing up/down) swapped on a timer plus cutout idle | winged or flowing Beasts (Glimmerbat); Stinkbloom: petals and vines as separate cutouts plus VFX | extra painted frames (credits) |

All tiers keep the six clip names and the events `impact` and `release` from `asset_spec.md` §3.2, so ENG needs no special cases. A Beast may reuse the
templates with different amplitudes (`unit`, size class) without sharing a rig. Effects (dust, spores, hit leaves) stay ENG VFX at `fx_hit`, `fx_cast`, `fx_status`.

## Mudhorn production test (measured, see handoff H-ART-0040 for the numbers)
- Parts cut from 8 to 6 (horns painted into the head, hump into the torso): fewer seams; 6 is the asset_spec minimum.
- Clips: the generic template library replaced six hand-authored clips (about 90 lines of per-Beast code became 3 lines of config).
- Result: quality and limitations are listed in the handoff entry.
