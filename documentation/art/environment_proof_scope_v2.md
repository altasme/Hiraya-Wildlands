# Environment proof: exact scope, outputs and acceptance criteria (H-ART-0106, PROPOSED, NO credits spent or committed)

Director, 2026-12-22: hold the 7-credit proof; provide exact scope first. Goal: the **minimum environment art for a playable VS-1** (one representative forest environment, a battle backdrop and the reusable pieces that show the scene). Approval is for the director once the deliverables below are clear; DES and ENG confirm the dependencies in §5.

## 1. Two tiers
**Tier 0, 0 credits, DONE as a stand-in:** `production_pilot/env_tier0/battle_bg__hab_forest_v0.png` (1920x1080 forest battle backdrop made from approved-direction concept A, 1.5x upscaled with light sharpening) plus `forest_backdrop_v0_with_beasts_nominal.png` (Beasts at nominal Back/Mid/Front heights). Lets ENG test the battle scene with a forest backdrop now. Limits: soft detail at 1.5x, concept composition not tuned to the three-row layout, not a final.
**Tier 1, credits (the thing awaiting approval):** the generated forest chunk below.

## 2. Tier 1 outputs
| # | Output | Generated images | Final file(s) | Size (final, PROPOSED) | What it demonstrates |
|---|---|---:|---|---|---|
| 1 | Forest ground base tile, seamless | 1 | `hab_forest__ground_base_a.png` | 512x512 tileable | the world's ground reads under a Tamer and a Beast; tiling has no visible seams over a 6x4 area |
| 2 | Forest path/trail tile | 1 | `hab_forest__path_a.png` | 512x512 (tileable along its axis) | a walkable route is distinguishable from ground at phone size |
| 3 | Tree A (large, transparent) | 1 | `hab_forest__tree_a.png` | up to 768 px tall, base pivot | y-sorted canopy/trunk occlusion, matches Beast style |
| 4 | Tree B (variant) | 1 | `hab_forest__tree_b.png` | up to 768 px tall | variety without repetition from two trees |
| 5 | Rock cluster | 1 | `hab_forest__rock_a.png` | 96-512 px | collision-sized prop with clean edges |
| 6 | Undergrowth/bush | 1 | `hab_forest__bush_a.png` | 96-256 px | filler that hides tile repetition |
| 7 | Fallen log | 1 | `hab_forest__log_a.png` | 96-192 px | encounter/obstacle prop; blocks vs walkable test |
| 8 | Forest battle backdrop, final | 1 to 2 (1 expected, 2 if re-rolled), made for the 3-row layout and 1920x1080, replaces Tier 0 | `battle_bg__hab_forest.png` | 1920x1080 | Beasts on all 3 rows readable, lower third calm for rows and UI |
| (0) | `stage__shadow` contact shadow, tile seam repair, colour matching, composite scene mock | procedural | `stage__shadow.png` etc. | | 0 credits |
Output count: **8 final environment files + 1 shadow + 1 composite review mock (1920x1080 forest clearing with the Tamer placeholder and two Beasts)**, from **8 generated images at first attempt**. (The earlier 7-credit set had no backdrop; this adds item 8.)

## 3. Credit quote (1 credit per generated image is the only measured rate)
| Case | Credits |
|---|---:|
| First attempt, nothing rejected | 8 |
| Expected (about 2 re-rolls) | 10 |
| Maximum (about 4 re-rolls plus a backdrop re-roll) | 13 |
Against 153 left: leaves 140 to 145. ART reports spend per image as it happens and stops if the maximum is reached without passing the gate. Nothing is spent until you approve.

## 4. Acceptance criteria (ART checks, then ENG and director)
Technical (measured by script, same style as the Scalewall pilot checks):
1. Sizes and formats as the table; RGBA straight alpha; props have a 4 px transparent border; one connected component per prop; no stray pixels; no key-colour leak; edges clean on the lightest and darkest ground tile.
2. Ground and path tiles: seam error (mean abs difference across wrapped edges) no larger than interior neighbour-pixel difference; visual seam check on a 6x4 tiling.
3. Backdrop: exactly 1920x1080; lower third (the part under the rows and UI) low in detail (luma std at or below that of Tier 0 concept A, 33), no baked text.
4. Beasts remain readable on it: each of the eight Batch 1 Beasts at Front, Mid and Back nominal heights keeps a visible silhouette edge against the backdrop (checked by sheet, judged by director; no numeric threshold is invented).
5. Light from the upper left on every prop (standards); Beast and environment palettes sit together (director judgement on the composite mock).
Integration (ENG confirms): files import with the §1 settings, y-sort and collision hint work for trees/rocks/log, backdrop loads in the battle scene replacing the placeholder, and a texture-memory and frame-time reading is taken (Redmi 14C if available). Budget numbers come from ENG (none invented here).
Pass = items 1 to 5 pass and ENG reports the proof set imported and displayed. Fail on style mismatch or unusable yield = stop, report credits used, and propose a cheaper alternative.

## 5. Dependencies DES and ENG must confirm (before generation, not after)
| Owner | Confirmation | Why |
|---|---|---|
| ENG | Ground method (TileMap vs tiling polygon), tile size 512 vs other, y-sort and collision-hint convention, prop pivot rule, `_candidates` or `world/hab_forest/` target path | file sizes and pivots |
| ENG | Texture memory and draw-call budget for a forest zone on the Redmi 14C | what "good enough" means for sizes |
| ENG | Battle layout: where the three rows, HP bars and UI sit on 1920x1080, stage height (599 vs 813) | backdrop composition |
| DES | Forest zone layout (N3), what props are interactive, encounter patch look, whether the hub and Tamer Center are in the same first chunk | which pieces matter first |
| DES | Whether the forest backdrop also serves NPC and discovery battles (R-ART-020) | backdrop count |
| Director | Credit use for environment from the 153 balance (the 185 authorisation named Beasts) | permission |

## 6. What ART does meanwhile at 0 credits
Tier 0 backdrop (done), batch manifest and ENG package (done), anchors table, ability cards from the Option A kit once DES/ENG rulings land, composite-mock template, seam and tile test scripts so the proof set can be checked the day it exists.

## 7. Not done
No proof-set generation, no credit spent, no environment asset in `client/`, no Tier 1 approval requested here; this is the scope for your decision.
