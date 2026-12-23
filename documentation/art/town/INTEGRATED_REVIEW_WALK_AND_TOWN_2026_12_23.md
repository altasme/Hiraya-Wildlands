# ART review of ENG's Godot evidence: Tamer walk v3 sheet and Town v2 final-map scene (2026-12-23)

Reviewer: ART. Evidence reviewed: `documentation/review/tamer_walk_v3_integration_2026_12_23/` (3 MP4s at 60 fps, 5 contact sheets, REPORT.md) and `documentation/review/layout_v2_town_scene_2026_12_23/` (dev and ZIP screenshots). Both captured by ENG in Godot 4.8 under software GL on Linux. Proof level: Godot (engine), NOT human, NOT real GPU, NOT Android.

## A. Tamer walking animation verdict: PASS (provisional)
Access to ENG's recordings is resolved: they are committed on `main` in the folder above (opened, frames extracted and read by ART).

| Check | Result | Defect owner |
|---|---|---|
| 1 Four directions at normal speed | PASS: all four rows play from the approved v3 sheet in the plaza; figure scale matches the town | none |
| 2 Front/back knees and alternating legs | PASS: knee leads in swing, shin trails, near leg lighter and far leg darker, legs swap each half cycle (video frames, close-up) | none |
| 3 Side foot planting and arm swing | PASS on stills: stance foot flat, opposite arm swing, no crossed torso. Not measured: pixel foot drift against background scroll | none |
| 4 Direction changes | PASS: row switches without a body jump; phase carries over (ENG reports and the stills agree) | none |
| 5 Idle, walk, stop, idle | PASS: start pose, walk, contact frame, stop pose, idle all visible in `3_idle_walk_stop_idle` contact sheet | none |
| 6 Continuous movement looks natural | PASS on stills; front/back cadence is fast (6.4 cycles per second at 4 tiles per second, 49 pose changes per second) | playback note below |

No artwork defect and no playback defect demonstrated. Accepted artwork is not reopened.
Caveats (not defects): (a) pose rate in front/back needs about 50 fps or more or frames are skipped (ENG already noted); (b) foot drift not numerically measured; (c) no real-GPU, Windows or Redmi 14C capture; (d) director's own viewing is still needed. KI-ENG-079 stays OPEN until the director confirms.

## B. Town v2 final-map Tamer Center scene (ENG test scene on the canonical v2 map): NEEDS CORRECTION (minor), plus one blocker
PASS: door aligned to entrance (45,50), Tamer stands on the apron in front of the stair; sign "TAMER CENTER" placed and legible; lamps are the approved front-facing lamp with ground shadows; planter and leaf decals along the front; foundation sits on paving, no grass plinth; scale matches the Tamer.

NEEDS CORRECTION (ordinary visual, zero credit):
1. Paving to grass edge: tile-sized stair steps with a light halo read as a cut-out (west flank and east block). Fix, ENG: soften the edge mask and place the existing `town_decal__kerbtuft_00..05` along every paving/grass boundary (spacing about 1.5 to 3 tiles, random flip, never on the apron). ART will check the next render.
2. Grass scatter is sparse on the west flank and away from the building: raise the seeded scatter density (flowers, clover, tuft, stone, leaf, twig, moss) to the standard in `BUILDING_INTEGRATION_STANDARD_v1.md`; no new assets.
3. Frame rate in the scene is 11 to 12 fps in software GL: unproven on a GPU, so not a visual verdict; ENG to measure on a real GPU.

BLOCKER for ART-01: the live playable world still draws the ENG placeholder town (stretched placeholder Tamer Center), the painted town appears only in the test scene (KI-ENG-077, as ENG states). Until the live world uses the painted town, Town v2 is not integrated. Request R-ART-070 to ENG.

## C. Not reviewed / not done
West lane and forest transition on the real map (see `overworld/WEST_LANE_FOREST_TRANSITION_SPEC_v1.md`); human playtest; any building other than the Tamer Center (no approved art exists, see the standard doc).

## D. Edge and scatter correction: concrete parameters (ART, director-authorised 2026-12-23; ENG implements, `town_test.gd` `_scatter_decals`, no new asset)
Measured against ENG's current code: kerb tufts are drawn at 0.26 tile wide on 34 percent of grass tiles that touch paving, flowers and clover 2.5 percent each and tufts 10 percent of tiles at least 3 tiles from paving. At the 17 x 9 view those decals are about 17 px logical, too small to hide the tile-stepped edge, so the edge still reads as a cut-out.
| Parameter | Now | ART target |
|---|---|---|
| kerbtuft width | 0.26 tile fixed | 0.45 to 0.65 tile, random per decal, random horizontal flip |
| kerbtuft chance on grass tiles edge-adjacent (4-neighbour) | 0.34 | 0.70, plus 0.30 on diagonal-only neighbours |
| kerbtuft placement | random inside tile | centre pulled toward the paving edge (offset 0.15 to 0.45 tile toward paving) so tufts overlap the stepped edge |
| second ring | none | tuft class (0.30 tile) at 0.18 on grass tiles 2 tiles from paving |
| open-grass flowers / clover / tuft | 0.025 / 0.025 / 0.10 | 0.04 / 0.04 / 0.14 (still at least 3 tiles from paving) |
| clustering | uniform | 40 percent of flower and clover rolls spawn 2 to 3 neighbours within 0.6 tile (loose patch) |
| hard limits | | never on paving or `C` tiles, never on the Tamer apron, never within 1 tile of a collision-blocking prop where it would hide a collision edge, no decal taller than 0.7 tile so navigation stays readable |
Acceptance: ART re-reviews the next final-map render at 17 x 9 view; edge reads as organic, grass not noisy, door, steps and lamps still the focus. If the density is too busy ART lowers it with one new number, no new asset.
