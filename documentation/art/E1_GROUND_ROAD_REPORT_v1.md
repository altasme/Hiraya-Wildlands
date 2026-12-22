# E1 Ground and Road — production report (ART, 2026-12-22, H-ART-0157, D-ART-090)

Authorised: director, E1 only, **cap 15 credits including contingency**. Status of everything below: **produced, cut, graded, assembled and composited for review. Not approved, not imported, not integrated in Godot, not device-verified.** Final acceptance is the director's.
**Credits: 9 spent (E1 estimate 12 expected, cap 15). 6 of the E1 cap unspent and held for corrective jobs only. Credits remaining overall about 116 (153 start; V1 9, Stage A 8, P0 5, P1a 3, direction test 3, E1 9). Nothing beyond E1 is authorised; E2 and E3 not started.**

## 1. Dependencies (step 1)
- **DES (R-ART-052) and ENG (R-ART-053): no reply is on the repo yet.** I did not change any DES-owned map, footprint or rule. Used only PROPOSED, ART-owned defaults and labelled them TBD for DES/ENG: road 2 tiles wide, plaza 7 x 3 with a 2-tile island, kerb inside the road cell, 8-neighbour 47-case autotile rule (ENG may prefer another rule), cosmetic decal scatter data. The test layout (`ROWS` in `compose_e1.py`) is ART's own, **not a DES map**. D-DES-062 road-lane rule untouched. The medallion is shown as optional pending DES.
- Still needed from DES: real road width and layout, plaza size, kerb/edge map letters, steps/retaining walls. From ENG: autotile rule, ground macro-variation layer, decal scatter layer, atlas scale 0.5 (128 px per tile), clip_uv false and gutters.

## 2. What was generated (9 jobs, 9 credits, every job used `images=beast_style_ref_v2.png` = Sprigdeer, Mudhorn, Scalewall, plus the Beast-derived style text)
| Job | Content |
|---|---|
| GRASS_A, GRASS_B | calm meadow grass, no flowers, clover, stones or soil |
| FOREST | moss, leaf litter, twigs |
| EARTH | packed-earth path with pebbles |
| PAVER_A | small rectangular pavers, running bond |
| KERB | rounded kerb stones, quarter arcs, grass tufts (transparent) |
| DECALS_A | flowers x5, clover x4, tufts x5, weeds x3 (transparent) |
| DECALS_B | stones x8, leaves x6, twigs x4, moss x3, mushrooms x2 (transparent) |
| MEDALLION | plaza emblem medallion (teal and gold leaf) |
All first-pass results were usable; no corrective generation was needed. The raw sheets are in `documentation/art/source/e1_ground_road/`; ledger `ledger.json` (9 jobs, each debited 1). Orientation: ground and road top-down, no pixel-art look.

## 3. Zero-credit production
1. **Seamless tiles** by wrap-around **min-cut quilting** (not cross-fade, which failed before): grass A 896x704 (7 x 5.5 tiles), grass B 832x640 (different period on purpose), forest and earth 896x704, **paver 768x576 with the joint-row phase aligned (18 rows of 0.25 tile)**. Grass family scale 0.7 of raw for one texture scale.
2. **Grade** (wrap-aware): low-frequency light flattened, mid-frequency contrast compressed, saturation set at or below the Beast mean, same recipe for the family. No texture filter, no mirroring.
3. **Ground field**: grass A and B blended by a low-frequency mask at offset periods, plus macro colour variation; earth path and forest floor blended with noisy wide masks; flowers, clover, tufts, stones, leaves, twigs, moss, mushrooms scattered by deterministic rules (min spacing, same variant never within 6 tiles, density patches, kept off roads and other terrain).
4. **Road**: 47 autotile modules (8-neighbour bitmask, diagonals only when both adjacent cardinals are set): road mask alpha + kerb overlay RGBA (rounded convex corners r 26 px, concave r 14 px, 15 px stone kerb with joints every 64 px, warm upper-left highlight, cool lower-right shade, soft outer shadow on the grass and contact shade on the pavers). The pavers are the world-aligned seamless texture clipped by the mask. Files: `cut/road/road_mask_atlas.png`, `road_kerb_overlay_atlas.png`, `road_autotile_index.json` (128 px cells, 2 px extruded gutters).
5. Assembly: straights, L corner, T, cross, ends, plaza with an island, kerb around an island, transitions grass to road, earth, forest.

## 4. Review images (`documentation/art/overworld/e1_ground_road/`)
- `e1_assembled_17x9_1920x1080.png` the full 17x9 composition with Tamer placeholder, props and Beasts pasted for scale only; `e1_ground_road_only_1920x1080.png` without props.
- `e1_individual_assets.png` tiles (2x2 repeat), decals, kerb pieces; `e1_road_autotile_47_modules.png` all 47 modules assembled on grass; `e1_grass_32x20_field_crop.png`.
- `e1_assembled_greyscale.png`; `e1_beast_vs_ground_100pct.png`; `e1_metrics.json`.

## 5. Validation results (measured; caveats stated)
**Seam and repetition**
- Tile wrap seam ratio (about 1.0 is clean): grass A 1.12/0.87, B 0.91/1.04, forest 1.19/0.93, earth 1.00/0.97, **paver 2.73 horizontal** (the metric is fooled by the regular joints; visually clean at the cross).
- **Periodicity** (autocorrelation peak outside a 60 px zone, 32 x 20 tile test): single grass tile repeat 0.78; **A/B blended field 0.26** (was 0.38 when both had the same period). Paver 0.89: a running-bond road is periodic by nature (period 6 x 4.5 tiles); tint blotches and macro variation break the colour repetition, not the lattice.
- No visible square tile edge in the 17x9 composition. No flower or clover repeats within 6 tiles by construction (9 flower groups, 5 clover).
- Road module borders: 98 borders, mean discontinuity ratio 0.56, **max 3.1** at 3 borders (inner kerb corner shading step); visible only as a subtle shade change on close inspection.
**Greyscale readability** (silhouette edge contrast against ground detail): Tamer on pavers **6.3** (clear); Mudhorn 1.5 and Sprigdeer 1.7 (acceptable); **Scalewall-like snake on the forest floor 0.4 and lizard on the earth path 0.6 (poor)**. Ground local detail is 0.48 to 0.63 of the Beast mean (grass 0.61, paver 0.59, earth 0.48, forest 0.63), i.e. calmer than the Beasts as required.
**Colour and light vs the 8 approved battlers** (Beast mean: saturation 52.1, luma 39.4): grass sat 43.0 / luma 47.3; paver 37.6 / 66.3; earth 45.1 / 45.7; forest 45.7 / 37.0. Saturation is at or below the Beasts. Warm-highlight bias (R minus B among the brightest 8%): Beasts 84.7, grass 66.4, paver 74.1, earth 78.2, forest 88.5, so the **ground rim light is weaker than the Beasts' on the grass and paver**.

## 6. Defects and risks (honest)
1. **Paver and kerb contrast:** road reads as a brick wall at a glance; pavers are bright (luma 66 vs Beast mean 39), dominant in a large plaza. May need a darker, less uniform variant.
2. **Dark Beasts lose contrast on the forest floor and earth** (0.4, 0.6). Needs a ground shadow in game, a lighter forest floor or a different Beast placement rule.
3. **Rim light** weaker on grass and pavers than on the Beasts.
4. **Grass clump lattice** still faintly regular; the tuft and weed decals read as small spiky rosettes. Grass B period differs on purpose.
5. **Kerb corner arcs** are procedural and a little flat vs painted; one dark wedge joint at arcs; three borders with a visible shade step.
6. **Only one paver variant**; no worn or cracked variant; no road edge to earth or water; no stairs, retaining walls, bridges, water banks, or ford.
7. The kerb sheet's generated arcs and straight stones were used only as colour and grain reference, the kerb is procedural.
8. Pavers are 0.5 x 0.25 tile; the reference pavers are about 0.3 of the Tamer height, ours about 0.28 (matches, but DES/director may want bigger or smaller).
9. Fixed placeholders: grey Tamer, Beasts, props are earlier non-approved sprites graded for scale only.
10. Rendering is a composited PNG, **not a Godot render**; no memory or GPU test; atlas at 128 px per tile drawn at 0.5.

## 7. Not done
E2 and E3; water, bridges, stairs, rocks; worn/variant pavers; DES footprints and map; **ENG integration (autotile rule, decal layer, import, Godot render)**; device test; handoff drafts untouched. The 6 unspent credits are for corrective generations only if the director asks.

## 8. Recommended next step
Director review of the composition at gameplay scale. If the road and ground language is accepted, authorise ENG to confirm the autotile and decal contract (R-ART-053) before E2.
