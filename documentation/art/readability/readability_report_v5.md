# Battlefield readability test v5 — all 8 enhanced Beasts (ART, PROPOSED; H-ART-0069)

**Scope:** art-readiness assessment of the enhanced battlers on background A. **Not** approval of the final battlefield implementation, the mockup UI, the 3×3 layout or any combat rule. **0 credits spent** (65 of 250 used, 185 left). Generator: `make_v5_readability.py` (this folder); numbers in `readability_metrics_v5.json`.
**Method:** each Beast at its designated size class (native battler px: 360 / 420 / 480), scaled by row scale Front 0.8 / Mid 0.64 / Back 0.52 on a 1920×1080 stage (base 300, the mockup scale), background A with the stage shade. Android = 2340×1080 simulation (base 290). Physical size uses an assumed 6.5-inch phone (≈156 px/cm): **an estimate, unverified until a physical-device test.** Old (pre-enhancement) battlers were compared from copies taken before the rebuilds.

**CORRECTIONS (H-ART-0070, see `scale_audit_v6.md`):** the cm figures below used whole-image heights (body heights are about 4 % lower: VS-1 Android Back 0.83–1.10 cm, not 0.87–1.14); the "Back row ≈ 55 px, 0.35 cm" in §3 is the **3×3** configuration and is really 44–60 px (0.28–0.38 cm) on Android; the mockup scale (0.714 × native) differs from the scale DES's 1.5 cm arithmetic uses (1.0 × native). Sprigdeer and Sparkeel were refined locally after this report (§6 of the v6 audit); the verdicts for those two below are the pre-refinement ones.

## 1. Deliverables
| File | What it shows |
|---|---|
| `readability_sheet_v5.png` | per Beast: old Front, new Front / Mid / Back, Back silhouette, Back blurred (distance test) |
| `readability_lineup_v5.png` | all 8 side by side at their size classes (Front) on the ground |
| `readability_vs1_desktop_c1.png` / `_c2.png` / `_c3.png` | VS-1, 3 active per side, three combinations chosen for clashes (warm/brown, cool/dark, wide silhouettes) |
| `readability_vs1_desktop_c1_nativescale.png` | scale test B: native class px × row scale (the arithmetic DES §6 uses) |
| `readability_vs1_android_c1.png` / `_c3.png` | Android landscape simulation (unverified) |
| `readability_greyscale_c1.png` | value-only check of c1 |
| `readability_3x3_desktop_stress.png` / `readability_3x3_android_stress.png` | 3×3 visual stress test only: not an approved configuration |

## 2. Results per Beast (desktop base 300; Android cm = estimate)
| Beast | Silhouette at Back size | Face / eye at Back | Element identity | Rim contrast on A (ΔE, lowest of 4 spots) | Value contrast risk | Back-row height on a phone (est.) | Verdict |
|---|---|---|---|---|---|---|---|
| 01 Sprigdeer | recognisable (leaf crest, leaf fan, thin legs) | eye is a few px; head reads by crest | Flora: leaves read | 30 | **high**: tan on mid-green ground, 97 % of rim has lightness difference < 10 | 0.87 cm | **needs refinement** (value separation; small) |
| 02 Mudhorn | strong, heavy | brow and horns read | Terra: moss reads; earth identity shifted to "moss" | 41 | **high** (91 %) but greyscale view still separates body/ground | 1.0 cm | pass with a value note |
| 03 Hoodfang | strong (hood) | eye too small at Back | Venom: purple hood reads | 53 | low (3 %) | 1.0 cm | **pass** |
| 04 Sailback | good (sail, long tail) | small | Aqua: teal sail reads; khaki body is weak on the olive ground | 45 | medium (36 %), greyscale confirms a weak body | 0.87 cm | pass with a note (body value) |
| 05 Sparkeel | good arch; Back row loses the thin gold/electric accents | eye lost at Back | Volt: accents too thin at Back; **grey-blue on a grey-green ground (67 % low value difference)** | 47 | **medium-high** | 1.0 cm | **needs refinement** (stronger accent at small size) |
| 06 Scalewall | excellent | readable | Mecha: copper plates read | 45 | medium (43 %) | 1.0 cm | **pass** |
| 07 Glimmerbat | wide but clean | small, crest reads | Arcane: cyan crystals read | 71 | low (30 %) | 1.14 cm | **pass**; wide wings cause overlaps (§3) |
| 08 Stinkbloom | good (flower head) | no face | Flora: orange flower reads; leaf/stalk (green) is weak on green ground | 34 | high (92 %) but the flower is saturated | 1.14 cm | **pass**; stalk and legs need a darker edge at small size |
**Muddy or over-detailed?** No Beast becomes muddy: fine-detail energy at Back size is higher than the old versions for all 8 (new/old: 01 18.6/13.7, 02 15.0/7.2, 03 14.0/10.8, 04 20.5/14.9, 05 17.8/14.8, 06 15.9/10.5, 07 11.8/8.9, 08 15.7/11.2). The busiest at small size: Sailback (20.5, scale pattern + sail stripes) and Sprigdeer (18.6, fur + leaf veins): both still read in the blurred distance test; Mudhorn's detail doubled (fur and moss) and is the only one where noise could compete with plates at Back. Silhouette overlap with the approved designs (IoU): Scalewall 0.90, Sailback 0.87, Hoodfang 0.85, Stinkbloom 0.85, Mudhorn 0.82, Glimmerbat 0.69, Sparkeel 0.64, Sprigdeer 0.59 (Sprigdeer's leaves are bigger, Sparkeel's arch is more open): the latter three changed silhouette the most and need director awareness.
**Limits of these numbers:** edge ΔE compares the median rim colour with the 4–10 px ring outside it at four positions on the stage; it is a proxy, not a perceptual test, and it was not run on the other stage positions or under the status/target overlays.

## 3. Battlefield placement
- **Scale base matters (finding).** At the mockup base (300) all rows fit without collisions in c1, and c2/c3 have only small contact (Glimmerbat wing against Sailback tail 3.5 % of the smaller silhouette, 65 px bounding-box overlap; Glimmerbat Front vs Mudhorn Mid 33 px box overlap, no silhouette overlap). At **native class px × row scale (base 420, DES §6 arithmetic)** the Beasts are much more readable (Back row 0.52 × 420 = 218 px) but the columns crowd: Hoodfang/Scalewall 13 % silhouette overlap, Sprigdeer/Sailback 8 %, Glimmerbat/Sailback 11.5 % (211 px box overlap), Sparkeel/Scalewall 24 %. **So the columns (0.10 / 0.215 / 0.37 of the width) cannot hold native-size wide Beasts; either the column spacing or the base scale has to change** (decision for DES/ENG, not ART: slot width is presentation only per DES §151).
- Recommendation (PROPOSED): base about 360 with columns spread to 0.08 / 0.24 / 0.42 (player) and mirrored, wide Beasts allowed to overlap the slot margin but not the neighbour's face. Not built or tested.
- Mid/Back depth cue works: the 0.64 / 0.52 steps are visible and Beasts do not lose their identity (sheet columns 3–4).
- **Android phone legibility:** at the mockup base, Back-row full-body heights are 0.87–1.14 cm and Front 1.33–1.76 cm. DES requires about 1.5 cm for the smallest back-row Beast (vfx_review §6, computed there as 0.52 × 440 px ≈ 1.6 cm); **the current mockup scale fails that on paper for every Beast; native scale (base 420) passes for the M and L classes only (S class 1.2–1.3 cm), see the v6 audit.** Estimate only, 6.5-inch assumption, not measured on a device.
- **3×3 stress (separate, not approved):** Beasts shrink to about 60–90 px tall (Back row ≈ 55 px, about 0.35 cm on a phone). Silhouettes of Hoodfang, Scalewall, Mudhorn and Stinkbloom still read at 1920; faces, status icons and fine detail are lost; Android is **not legible** without zoom or tap-to-inspect. A device test is a gate for any 3×3 decision, as DES §12 says.

## 4. Background A compatibility
- Ground plane luminance: mean 123 (p10–p90 74–174), i.e. mid-value, medium-saturation green/olive. Beasts that sit in the same value band as the ground are the readability risk: **Sprigdeer, Stinkbloom's stalk, Sparkeel, Sailback's body** (§2). None disappears in colour or silhouette (ΔE ≥ 30), but in greyscale the khaki Sailback and grey-blue Sparkeel are the weakest.
- Remedies that do not touch the Beast art (PROPOSED, the final backdrop plan already moves toward them): darken and desaturate the stage ground by about 15 % of luminance behind the Back row; a soft contact shadow under every Beast (already drawn in these tests); an optional thin dark rim (2–3 px) on the battler at runtime if a device test shows loss.
- Warm Beasts (Mudhorn, Scalewall, Sprigdeer) on the olive ground separate by hue and by the dark contact shadow; the c1 "warm clash" combination reads clearly at the mockup scale.

## 5. Technical art checks
| Check | Result |
|---|---|
| Stinkbloom petal mask slivers | **Cleaned** (`make_stinkbloom_masks.py`): opening, largest component, solid-sprite clip, faint-pixel cutoff. Now 1 connected region; 96 % of the orange pixels are inside it, 0 px of overlap with the core mask, 1 px outside the sprite. 1,490 orange px (the outer petal tips/edges) are left outside the mask, which is intentional feathering. Not tested in a shader. |
| Core mask | 3,392 px, 99 % on the cream disc; `CORE_XY` (202,150). |
| Ground anchors | All 8 battlers have 8 px transparent padding on all sides (validated). Anchor spec table **re-measured and updated** (scripted: ground x, ground y, body). Glimmerbat re-estimated visually (body 0.60, 0.62; cast 0.65, 0.28; ground 0.60). Sparkeel ground x = 0.70 (tail tip), so "bottom centre of the image" no longer works. **Needs ENG to read the updated table before integration.** |
| Missing rigs and parts | The static-battler decision (D-ART-015) means no rig or parts for any Beast. The validator reports 8 warnings (rig.tscn and parts.png missing for 8 Beasts); R-ART-011 asks ENG to accept `battler.png` as the final. Sprigdeer and Mudhorn rig experiments live in `client/assets/_pipeline/rig_experiments/` and **no longer match the enhanced battlers** (old art). |
| Godot import | Only `beast_ph_01` has `.import` files; the other seven rebuilt/untouched Beasts have none until Godot opens the project. **Not tested in Godot.** |
| Validator | `node tools/validate_assets/cli.ts`: 0 errors, 8 warnings. |

## 6. Assets that pass / need refinement before ENG integration
- **Pass (art):** 03 Hoodfang, 06 Scalewall, 07 Glimmerbat, 02 Mudhorn, 04 Sailback, 08 Stinkbloom (with the notes above).
- **Needs refinement (optional, small):** 01 Sprigdeer (value separation from the ground, eye at Back size), 05 Sparkeel (accents too thin at Back size, grey on grey ground). Both could be fixed by a local value/rim adjustment without credits (not done) or by the backdrop's darker ground.
- **Before ENG integration (all 8):** (1) ENG reads the updated anchor spec; (2) a decision on the base scale versus column spacing (§3); (3) stage ground darkening in the final backdrop; (4) Godot import and an on-device Android check; (5) rig experiments for 01/02 retired or labelled as old-art.
- **Not covered here:** shader behaviour of the masks, status icons and VFX over the new battlers (VFX prototypes were built on the old art), colour-blind simulation beyond the greyscale check, animation/hover, other habitats' backgrounds, final UI.
