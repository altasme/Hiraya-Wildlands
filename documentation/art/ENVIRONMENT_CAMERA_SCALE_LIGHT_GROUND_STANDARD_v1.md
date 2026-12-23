# One-page standard: camera, scale, lighting, ground (Town, Dense Forest, River, Glimmer Hollow) v1 (PROPOSED production reference, director-authorised for continued development)

Applies to every environment asset and every Godot environment scene. Companion to `ENVIRONMENT_COMPOSITION_AND_PLACEMENT_STANDARD_v1.md` and `town/BUILDING_INTEGRATION_STANDARD_v1.md`.

| Item | Rule |
|---|---|
| Camera | Fixed orthographic, front-facing painted three-quarter view; no rotation, no zoom except pixel-integer UI steps. View 17 x 9 tiles. |
| Grid and scale | 128 px per tile authored (logical 64). Tamer about 1.9 tiles tall (about 243 authored px). Door about 1.5 tiles, lamp 3.0 tiles, tree crown 3 to 5 tiles, building storey about 2.5 tiles. |
| Sorting | Y-sort on a base line (feet or foundation); overhead band only for roofs or canopy the Tamer passes under. |
| Light | Fixed upper-left key light, shadows fall to the lower right, soft AO at contact; no day-night in VS-1. Window and lamp glow are additive decals only. |
| Palette per habitat | Town warm stone and teal; Dense Forest canopy #1F3D2B, leaf #4C7A3A, sunlit #A6C44A; River and Glimmer Hollow per `PAINTED_WORLD_STYLE_GUIDE_v2.md` (Glimmer Hollow cooler, emissive accents only). |
| Ground | Tiled ground textures with seeded decal scatter (flowers, clover, tuft, stone, leaf, twig, moss); edges between materials use a kerb or tuft decal, never a hard tile cut; paving always meets foundations directly. |
| Materials | Beast-matched painted style, 2 px dark outline weight kept consistent; no photo textures; no franchise or religious symbols. |
| Placeholder rule | Placeholder art must follow the same camera, scale, light and base line so it can be swapped without moving anything. |
| Review gate | A scene passes only when seen running in Godot at 17 x 9 view. Composites and sheets are not proof. |

Status per environment (separate): Town painted and integrated in the test scene only; Dense Forest, River, Glimmer Hollow placeholder only. Painted habitat assets need Phase B (NOT authorised).

## Change control and open items
- Status: PROPOSED production reference. Not final until all four environments have been reviewed running in Godot. Any value marked ESTIMATE (door 1.5 tiles, storey 2.5 tiles, crown 3 to 5 tiles) is to be confirmed against the Tamer in the live scene.
- Open: Dense Forest, River and Glimmer Hollow palettes are from the style guide only; no painted habitat sample exists (Phase B NOT authorised). Day-night, weather and seasonal variation are out of VS-1.
- Changes: ART edits this file with a log entry; DES is consulted for anything touching walkability or encounter zones; ENG for anything touching rendering cost.
