# Style guide change proposal 03 — Premium enhanced rendering (PROPOSED, UNAPPLIED)

Source: client feedback "enhance existing Beasts to look more premium" and the director's approval of Mudhorn v2 (D-ART-028) and the roster pass (D-ART-029/030). `style_guide.md` is **not changed**; this file proposes the text for the director's approval. It refines proposals 01 and 02 (both still unapplied) and supersedes their wording on rendering detail only.

## 1. What changed in practice (evidence)
All 8 Beasts were regenerated from their approved masters with reference-guided image generation (1536×1152, Mudhorn v2 as the quality target) and rebuilt as battler / portrait / card (H-ART-0064/0066/0068). Compared with the approved storybook rendering: individually rendered fur, scale and plate texture; clearer material separation (fur / earth / stone / horn / scale / leaf / petal); form shading and a warm rim light from the upper left; richer elemental accents; a more detailed eye and brow. Identity, silhouette, pose, element and palette were kept, with the exceptions listed in §4.

## 2. Proposed rule changes to `style_guide.md`
| Section | Current (v0.1) | Proposed |
|---|---|---|
| §1 identity | "simple storybook painting, large simplified shapes, minimal fine detail" | "hand-painted 2D with **premium collectible finish**: readable large forms first, with refined material detail layered on top that disappears gracefully at Back-row size" |
| §2.3 value structure | flat-ish painted light, few value steps | form shading with soft gradients allowed; **a clear value gap of at least ΔL 10 between the Beast and the stage ground at the rim** (see §3) |
| §2.4 edges | soft painterly edges, no hard black outline | unchanged, plus: a **warm rim light** on the upper-left edge is allowed (not a drawn outline) |
| §2.5 detail budget | detail painted *on* parts | unchanged for rigged Beasts; **static battlers** (D-ART-015) have no part budget, but texture detail must pass the readability tests in §6 |
| Prompt conventions (§8) | "no micro texture, minimal fine detail, flat-ish light" | replace with "refined painterly texture, layered materials, soft form shading, warm rim light, clean readable silhouette"; keep the negative list (no pixel art, no 3D render, no photograph, no text, no franchise resemblance); **always pass the approved master as reference 1 and state the identity lock** (silhouette, pose, proportions, colours, distinguishing features) |
| Generation size | 1024×768 | **1536×1152** (verified 1 credit per image) |
| §6 tests | silhouette, squint, row, mobile, family | add **value test** (greyscale of the Beast on its stage ground; rim lightness difference), **detail-retention test** (Back-row crop must still read in the 50 % blur view), and **identity test** (side by side with the approved master: horns, crest, sail, plates etc. unchanged) |
| Chroma key | `#FF00FF` kept | unchanged; the key is removed locally by `enhancement/roster/key.py` (largest connected component, enclosed pockets keyed, despill) |

## 3. Guardrails the richer style needs (from the readability test, `readability/readability_report_v5.md`)
1. **No new identity features without approval.** Mudhorn's moss and vines and fur markings were approved (D-ART-028); any other addition is a change request.
2. **Value separation.** Beasts that sit in the ground's value band (Sprigdeer, Sparkeel, Sailback's body, Stinkbloom's stalk) need either a darker/desaturated stage ground or a runtime 2–3 px dark rim; do not fix by repainting colours (element identity).
3. **Detail at distance.** Accents that carry element identity must stay legible at the Back-row size (Sparkeel's gold/electric lines are too thin there).
4. **Scale/spacing.** Wide Beasts (Sailback 718 px, Glimmerbat 693 px, Scalewall 668 px) overlap neighbours at native scale; spacing is a layout decision for DES/ENG.
5. **Cost.** About 1 credit per enhanced Beast (7 used for the roster plus 1 retry and 2 for Mudhorn). New Beasts should use the enhanced prompt from the start.

## 4. Known deviations from the approved designs (for the director to confirm)
- Sprigdeer: larger, fuller leaves; Sparkeel: more open, thicker arch; Glimmerbat: wider, more tattered wings (silhouette IoU with the approved art 0.59 / 0.64 / 0.69).
- Mudhorn: moss/vines and diamond markings added (approved). Stinkbloom: fuzzier stalk, root-textured legs.
- The approved masters in `documentation/art/masters/` are unchanged and remain the identity reference.

## 5. Open items
Director approval of this proposal; alignment with proposals 01 and 02; Godot/Android checks of the richer rendering; rig experiments (Sprigdeer, Mudhorn) are on old art and are not updated; other habitats' backgrounds need the value check too.
