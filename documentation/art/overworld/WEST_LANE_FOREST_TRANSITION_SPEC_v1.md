# West lane to forest transition: visual specification v1 (PROPOSED by ART, ordinary visual correction, zero credits)

Scope: art only. Uses the approved road tiles in `client/assets/world/town/ground/` (`town_ground__paver_a`, `road_kerb`, `road_mask`, `grass_a`, `grass_b`) and the 46 approved decals. No new asset, no gameplay data change.

## Source of truth (DES canonical map `region_ph_01_tilemap_v2.txt`, 96 x 70)
- West lane road tiles `=`: (13..16, 43..45) a 4 x 3 landing and (15..22, 46) the lane; one tile (16,47). Forest biome ground `f` lies west of x=15 and in columns 10 to 16.
- Rows 38 to 53 west of x=10 are blocked (`#`). The lane ends at the forest edge around x=13..15 and the forest is walkable `f` ground.

## Transition (west to east reading, road end to forest)
1. Last 2 road tiles: paver_a, edges use `road_kerb`, kerb broken by 1 to 2 missing kerb stones (worn look).
2. Edge band, 1 tile: road paving fades to dirt-grass: grass_b under the paving mask, 30 to 50 percent soil tint, kerbtuft decals every 1.5 to 2 tiles.
3. Forest floor, from the road end: grass_b with leaf, twig and moss decals at 3 times the plaza density, no flowers; darker tint step (about 12 percent) over 3 tiles so the canopy mood arrives gradually.
4. Canopy: the existing forest placeholder trees are kept until painted forest assets are authorised (Phase B, NOT authorised). Trees must not overlap the road tiles; leave a 1 tile clear margin each side of the lane so the lane reads as an inviting path.
5. Landmark: one approved lamp (front-facing, `town_lamp__on`) at the lane start near x=17 only; none inside the forest.

## Rules
- Lane stays 1 tile wide at (15..22,46); the 4 x 3 landing is the only widening. Do not change walkability: any change needs DES.
- Light: fixed upper-left key light, shadows to the lower right (same as town).
- Navigation readability: road paving stays lighter than the forest floor by at least 25 percent value so the lane is visible at 17 x 9 view size.

## Acceptance (ART will check in Godot)
Lane readable at first sight from the plaza; no hard cut between paving and forest floor; no tree on road tiles; encounter zone boundary (DES data) unchanged. Status: SPEC ONLY, not implemented, not reviewed in Godot. Implementation request: R-ART-071 (ENG).
