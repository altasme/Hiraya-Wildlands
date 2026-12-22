# 09 Quality and fidelity review

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

**This is a pre-production audit, not a visual verdict.** No painted asset exists yet, so a painted side-by-side cannot honestly be made. What can be checked now is whether the blueprint reproduces the reference's composition, proportions and detail inventory. Image: `images/p9_reference_beside_blueprint.png` (reference left, translated blueprint right, same pixel frame).

## 1. Accounting

- 204 of 204 registered elements are placed in the manifest with a tile box, a sorting origin and, where they block, tiles. Categories: buildings and structures 15, landmarks 4, stair flights 8, retaining walls 11, wooden fences 14, lamp posts 6, banners 10, benches 2, planters, beds, hedges 14, planted plaza islands 4, tree crowns 26, shrub masses 12, rocks and boulders 20, flower patches 12, water features 6, dirt path zones 8, paving zones 8, ambient characters 9, set-dressing props 9, emblems and signs 6.
- Removed, merged or relocated reference elements: **0**. The Tamer Center, plaza and medallion, left cluster, right river with two waterfalls, bridge, dock, huts, monument, cave, arch and promenade are all present at measured positions.

## 2. Placement fidelity

Every element is placed by the same linear transform (30 px per tile, one anchor), so relative placement equals the reference by construction. The sources of error are the scale reading (+-5 px per tile, about +-17%, an ESTIMATE; verified only by the Tamer's height) and tile snapping of collision (up to 0.5 tile). Painted sprites use fractional positions, so only collision is snapped.

## 3. Collision versus painted footprint (buildings)

| Id | Building | Tiles under painted mass (below the overhang band) | Blocked | Coverage |
|---|---|---|---|---|
| BLD-01 | Tamer Center | 104 | 104 | 100% |
| BLD-02 | House A | 16 | 16 | 100% |
| BLD-03 | House B | 15 | 15 | 100% |
| BLD-04 | House C | 20 | 20 | 100% |
| BLD-05 | Market shop | 54 | 53 | 98% |
| BLD-06 | Cafe | 25 | 25 | 100% |
| BLD-07 | Blue-awning stall | 12 | 12 | 100% |
| BLD-08 | Notice kiosk | 6 | 6 | 100% |
| BLD-09 | House D | 25 | 25 | 100% |
| BLD-10 | House E | 16 | 16 | 100% |
| BLD-11 | House F | 24 | 24 | 100% |
| BLD-12 | Waterside hut (upper) | 9 | 9 | 100% |
| BLD-13 | Waterside hut (lower, by the dock) | 9 | 9 | 100% |

This is a self-consistency check that the blocking rule was applied (below 100% = door gaps and tile quantisation). It is not an independent validation: collision accuracy against the paint is judged in the Godot collision overlay (G4) and by DES.

## 4. Where the blueprint knowingly differs from the reference

- The cave entrance is a sealed decorative arch; the real Cave Gate stays (DES option noted).
- Terraces, stairs and walls are gameplay-flat: elevation is painted, not simulated.
- Planters, fences and hedges block only their base row; the reference's thin fence lines become tile-wide barriers.
- The reference's rear and side faces of buildings are not visible: TBD in the design sheets.
- The dark forest margin is a placeholder canopy belt until F6 exists.
- {len(P.FIXES)} repairs (door gaps, sealed pockets, links) listed in 06.

## 5. Review procedure for painted work

At every phase gate, render the same pixel frame (1672 x 941 at 30 px per tile) from the Godot scene and the reference side by side and score the checklist of {len(E_)} elements (present / position / size / silhouette / colour-light / detail). Pass thresholds: all buildings and landmarks present and within 0.5 tile; at least 95% of other elements present; zero unreviewed substitutions; style gate set by you. **Final acceptance is your own review.**

## 6. Fidelity risks (stated, not hidden)

Building calibration to the Beast-matched style is unproven; scale reading +-17%; density of detail (about {len(E_)} elements, {TOT['sprites']} sprites) is expensive; the browser budget forces streaming and may force lower texel density.
