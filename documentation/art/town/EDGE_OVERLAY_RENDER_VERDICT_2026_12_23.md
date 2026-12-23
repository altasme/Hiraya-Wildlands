# ART visual verdict: ENG 17x9 render with the edge overlays (R-ART-072), Tamer Center TEST SCENE

Evidence: `documentation/review/town_edge_overlays_2026_12_23/town_17x9_edge_overlays.png` (1920x1080, Godot, software GL: 13 fps, 33.3 ms, texture memory 103 MB, 18 draws). Proof level: Godot test scene only, one still. NOT the live world, NOT real GPU, NOT human review. Reviewer: ART. The overlay mock-up was not used as validation; this verdict is on the real render against the real painted ground.

## Verdict: ACCEPTED with minor corrections (no new asset needed)
| # | Item | Result |
|---|---|---|
| 1 | Paving-to-grass transition | ACCEPTED. The stair-stepped cut-out is gone: the edge is smooth and organic, the pale kerb rim reads as a worn kerb, and the apron meets the building foundation cleanly. |
| 2 | Kerb-tuft density and placement | ACCEPTED as to placement and density: tufts sit on grass tiles that touch paving, overlap the edge, about 3 to 4 per 5 edge tiles as specified, and there is no seam between the west and east overlay halves. Correction C1 (look, optional) below. |
| 3 | Grass scatter density | ACCEPTED. Open grass has a light scatter that does not hurt navigation readability; no decal on paving or on the apron. |
| 4 | Consistency with the approved ground | ACCEPTED. Paver, grass, lamps, banners and the Tamer share scale and light; overlay tufts match the grass tile scale. |
| 5 | Remaining edge artifacts | Two minor ones, C2 and C3 below. |

## Corrections still required (all ordinary, ENG-side, zero credit, none blocks D1)
- **C1 (optional, look):** kerb tufts use one spiky motif with purple-brown tips and higher contrast than the surrounding grass, so along straight edges (right-hand edge in the render) they read as evenly spaced potted plants rather than grass growing out of the edge. ENG can soften this with no new asset by modulating the overlay alpha to about 0.85 and a slight green tint. If that is not enough, a re-baked overlay with the same decals at lower contrast would be a new overlay; ART will not make it without the director's word.
- **C2 (minor):** lamp ground shadows look detached from the lamp bases (shadow centre about 50 px right and 20 px below the base at this zoom). Tune `LAMP_SHADOW_OFFSET` so the shadow touches the base.
- **C3 (note for DES, not an art fault):** the paving silhouette has several narrow rectangular stubs and a notched inlet. They come from the canonical tilemap (stubs, R-ART-064). They read acceptably as paths to future buildings; any change is a DES layout decision, so none is requested.
- **C4 (ENG, measurement):** texture memory rose from 78 MB to 103 MB (+25 MB, ART had estimated +20 MB). Within ENG's stated budget but keep it in the real-GPU and Redmi 14C measurement.

## Still open for the 7 live-world acceptance checks
Painted Tamer Center in the LIVE world (KI-ENG-077), real-GPU frame time, sorting and walk-around check in the live map, west lane implementation, human review. None of these is claimed.
