# Remaining Town v2 visual requirements (status register, v1, 2026-12-23)

Owner ART. Purpose: keep every outstanding town visual requirement in one place while Phase B is NOT authorised (director, 2026-12-23: integrate and validate what exists before producing more). Nothing here authorises production or credits. Designs: `03_BUILDING_DESIGNS.md`; asset list: `07_PRODUCTION_ASSET_BREAKDOWN.md`; phases: `10_PRODUCTION_BUDGET_AND_PHASES.md`.

## 1. Buildings (separate statuses: concept-selected / produced / imported / integrated in test scene / integrated in live world / visually validated)
| ID | Structure | Painted art | Test scene | Live world | Interim for VS-1 |
|---|---|---|---|---|---|
| BLD-01 | Tamer Center | produced (Phase A) | integrated, ART PASS with corrections | NOT integrated (placeholder still drawn, KI-ENG-077) | priority 1: put the painted layer stack in the live world |
| BLD-02 to BLD-04 | Houses A to C | not produced | no | no | ENG placeholder buildings, same footprints, base line and door tile |
| BLD-05, 06 | Market shop, Cafe | not produced | no | no | placeholder |
| BLD-07, 08 | Stall, Notice kiosk | not produced | no | no | placeholder |
| BLD-09 to BLD-11 | Houses D to F | not produced | no | no | placeholder |
| BLD-12, 13 | Waterside huts | not produced | no | no | placeholder |
| BLD-14, 15 | Dock, arched footbridge | not produced | no | no | placeholder |
Rule for placeholders until Phase B: they keep the DES footprints, entrance tiles and cover rectangles exactly; they follow the shared standard (`../ENVIRONMENT_CAMERA_SCALE_LIGHT_GROUND_STANDARD_v1.md`) for camera, scale, base line and light direction so a painted building can replace them without moving anything. ART will not hand-draw substitute buildings.

## 2. Ground, road, edges and props (zero-credit, existing approved assets)
| Item | Status |
|---|---|
| Ground and road tiles (`town_ground__*`) | produced, imported, in the test scene |
| Paving to grass edge (kerb tufts, scatter) | overlays produced (H-ART-0187, director approved for ENG integration); NOT yet validated against the real painted ground in Godot (the Pillow mock-up is not validation) |
| Edge mask softening in the ground shader | ENG task (R-ART-070), open |
| Lamps (front-facing, three light states, shadow) | produced; placed in the test scene; two lamps only; other lamp positions TBD after the live world is integrated |
| Tamer Center sign | placed in the test scene; wording uses placeholder brand text, brand approval outstanding |
| West lane to forest transition | spec FINAL (`../overworld/WEST_LANE_FOREST_TRANSITION_SPEC_v1.md`); implementation by ENG after live-world integration |
| Planters, fences, stairs on other buildings | belong to each unproduced building (Phase B) |
| Props along roads (benches, crates, signposts) | not produced; listed in `05_PROP_AND_DECORATION_INVENTORY.md`; any new prop is a new asset, NOT authorised |

## 3. Live-world integration checklist (ART acceptance, to be checked in Godot at 17 x 9 view)
1. Painted Tamer Center replaces the placeholder in the live world, door on entrance (45,50), sorting and overhead band correct.
2. Ground uses `town_ground__*` with softened paving edge; edge overlays present; no hard tile-stepped cut.
3. Lamps front-facing only, with shadow, at the documented tiles.
4. Camera, scale, light and base line follow the shared standard; placeholder buildings do not break it.
5. Collision, navigation and encounter data unchanged (DES owns them).
6. Real-GPU frame time measured (ENG), including the added overlay textures (ESTIMATE 20 MB).
7. Visual verdict by ART from ENG's render; human review by the director afterwards.

## 4. Decision gate
After items 1 to 7 pass in the live world, ART will report which buildings are still needed for VS-1 and propose a properly scoped Phase B (cap and credits stated). Until then: no Phase B, no new building, no new decorative asset, no new overlay.
