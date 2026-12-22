# Direction test part 2 — Beast-referenced ground and full composition (ART, 2026-12-22, H-ART-0155)

Director: ground must follow the same art direction as the approved Beasts and the revised environment assets (no Stage A ground kept just because it exists); use the Beast artwork as a direct image reference; match the Beast palette and light (no excess yellow/olive, oversaturation or weak rim light); keep readability; front-facing for buildings and applicable props, ground and walkable structures in their gameplay perspective; test the complete composition at gameplay scale with a 100% side-by-side. Do not begin P1b/c/d; report credits.
**Credits: this test authorised 3, spent 3 (home 1, 7-object sheet 1, ground 1). Budget fully used. Credits remaining overall about 125 (153 start; V1 9, Stage A 8, P0 5, P1a 3, this test 3). Nothing further is authorised.**
Status: produced, cut, graded, composited for review. Not approved, not imported, not integrated.

## 1. What was done
- **Generation (1 credit):** one 4-material ground sample sheet (grass, flagstone plaza paving, packed-earth path, shallow river water), flat top-down, with the Beast composite as the direct image reference (`beast_style_ref_v2.png`: Sprigdeer, Mudhorn, Scalewall fully visible this time; the first composite had overflowed its canvas). Text asks for the Sprigdeer leaf greens, not olive.
- **Zero-credit processing:** cut 512 px swatches, removed the painted low-frequency light gradient so tiles repeat, cross-fade seamless step (Stage A functions), readability grade (local contrast x0.70 to 0.80, saturation x0.70 to 0.90, luma kept), and a deterministic **colour grade of the earlier sprites** toward the Beast statistics (saturation x0.80, olive hue shifted 5 toward green, slightly cooler shadows). No texture filter on any artwork. No mirroring.
- **Composition:** `dt2_full_composition_1920x1080.png`: front-facing graded home (7.2 tiles wide, 5.6 tall at the door rule), tree, shrub, lamps, bench, planter, notice board, sign, the new grass, paving and earth path, the grey placeholder Tamer, and approved Mudhorn and Sprigdeer battle sprites pasted at 50 to 62% as style references only (not overworld assets, not scale-correct for the overworld).
Other images (`documentation/art/overworld/direction_test_beast_match/`): `dt2_full_composition_ungraded_sprites.png` (before colour grade), `dt2_full_composition_greyscale.png` (hierarchy), `dt2_ground_families_vs_beast.png` (ground families 2x2 repeat above 100% Beast crops), `dt2_ground_metrics.json`. Earlier: `dt_style_comparison_beast_vs_new_100pct.png`.

## 2. Findings (honest)
**Coherence (improved, the main result):** with the new ground, the warm key light, warm edge highlights, layered material texture and rich natural colour read as one family with the pasted Beasts; the Stage A flat look is gone. The paving stones with moss and the earth path especially fit the Beasts' material rendering.
**Defects and risks:**
1. **Visible tile seams** on paving, grass and water (seam ratios 1.49 paving, 1.30 grass, 1.20 water; earth clean 1.13): the cross-fade method leaves cross-shaped discontinuities in stone and blade patterns. The swatches are cut from one sheet, not generated as seamless tiles. Needs ground generated as true seamless tiles (or a different method) before use.
2. **Readability not achieved yet:** the greyscale check shows grass and paving carry strong mid-frequency detail that competes with the characters; the grey placeholder Tamer does not stand out from the paving; the Beasts hold up, the Tamer will depend on the painted character art. Grass clover and flower repetition is noticeable. Needs calmer, lower-contrast ground bands.
3. **Colour:** the grade reduced saturation but grass (57% after) and earth (59%) are still above the Beasts' mean (52%); the grass is a darker, cooler green than the Beasts' leaves but busy; water (not used in the scene) is very bright turquoise, too vivid beside the Beasts.
4. **Rim light** on the environment sprites is still weaker than on the Beasts.
5. **Home** still 7.2 tiles wide (target 6); the tree is still olive-gold after a 5-degree hue shift.
6. **Scale/period:** paving at a 4-tile period gives stones about 1.3 tiles wide; acceptable, but the tile is 64 px per tile (half the 128 px authoring density), so it is soft at 1.76x; not authored at final resolution.
7. Not tested: bridges, stairs, edges and transitions, rocks, water banks, shadows tuned per object, repeatability over several homes, painted characters, battle backdrops, real Godot rendering (this is a composited PNG, not a game render).

## 3. How the rule applies to the whole set (current decision state)
Buildings, lamps, benches, planters, notice boards, signs: front-facing (done in this test). Trees and shrubs: front-facing per the latest correction. Ground, paths, water: flat top-down, painted with the same light. Bridges and stairs: not tested; rule is top surfaces and walkable boundaries visible, proposed in spec v2.

## 4. Recommendation (not a request to spend)
This is promising enough to justify a revised, **short** production plan, but not to start P1b/c/d: the open questions are seamless ground generation, a calmer ground for readability, colour/rim-light correction and the home aspect. A rewritten plan would use the `images=` Beast reference for every environment prompt and include: seamless ground families as individual generations with an explicit seamless request, a calm "gameplay ground" variant, and one corrective retry per asset class. I have not estimated credits for it yet; that needs your go-ahead to write.

## 5. Not done
No P1b/c/d, no DES footprint or map change, no ENG work, no integration, no Godot render, no water/bridge/stairs test. Handoff drafts remain uncommitted. Budget exhausted: no more generations without your authorisation.
