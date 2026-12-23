# 07 Production asset breakdown

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

Game-ready assets only: separate sprites, tilesets, modular parts and atlases for a playable, y-sorted, collision-driven town. **No flattened illustration or background painting stands in for any element.** Data: `data/town_v2_assets.csv`, `data/town_v2_production.json`.

## 1. Asset lines

| Id | Phase | Asset | Sprites | Size each (tiles) | Raw RGBA MB @128 | Unique / reusable | Instances | Load group | Kind |
|---|---|---|---|---|---|---|---|---|---|
| A1 | A | Tamer Center (BLD-01), base + overhead split | 2 | 13.66 x 9.16 | 16.4 | unique | 1 | first | building |
| A2 | A | Emblem plaque, sign band, banner cloth set | 6 | 1.5 x 1.5 | 0.88 | reusable | 29 | first | module sheet |
| B1 | B | House A (BLD-02) | 1 | 4.83 x 5.17 | 1.64 | unique | 1 | west | building |
| B2 | B | House B (BLD-03) | 1 | 3.83 x 5.0 | 1.26 | unique | 1 | west | building |
| B3 | B | House C (BLD-04) | 1 | 5.0 x 4.5 | 1.47 | unique | 1 | west | building |
| B4 | B | Market shop (BLD-05) | 1 | 8.5 x 5.83 | 3.25 | unique | 1 | west | building |
| B5 | B | Cafe (BLD-06) | 1 | 4.66 x 5.33 | 1.63 | unique | 1 | west | building |
| B6 | B | Blue-awning stall (BLD-07) | 1 | 4.24 x 3.5 | 0.97 | unique | 1 | hub | building |
| B7 | B | Notice kiosk (BLD-08) | 1 | 3.0 x 2.83 | 0.56 | unique | 1 | hub | building |
| B8 | B | House D (BLD-09) | 1 | 5.5 x 5.5 | 1.98 | unique | 1 | east | building |
| B9 | B | House E (BLD-10) | 1 | 4.66 x 4.5 | 1.37 | unique | 1 | east | building |
| B10 | B | House F (BLD-11) | 1 | 6.0 x 5.5 | 2.16 | unique | 1 | east | building |
| B11 | B | Waterside hut (upper) (BLD-12) | 1 | 3.33 x 3.5 | 0.76 | unique | 1 | east | building |
| B12 | B | Waterside hut (lower, by the dock) (BLD-13) | 1 | 3.17 x 3.16 | 0.66 | unique | 1 | east | building |
| B13 | B | Shared building modules: glass balcony rail, parapet caps, solar roof insets, door and window sets, awnings (2 sheets) | 40 | 1.6 x 1.4 | 5.87 | reusable | 60 | first | module sheet |
| C1 | C | Crystal monument with stone base and basin | 1 | 4.5 x 4.5 | 1.33 | unique | 1 | north | landmark |
| C2 | C | South entrance arch with banner pillars | 1 | 7.17 x 4.33 | 2.03 | unique | 1 | hub | landmark |
| C3 | C | Cave entrance rock face | 1 | 4.34 x 3.83 | 1.09 | unique | 1 | north | landmark |
| C4 | C | Plaza medallion inlay (ground decal) | 1 | 5.34 x 2.5 | 0.87 | unique | 1 | first | ground decal |
| C5 | C | Waterfall upper (painted still + procedural flow frames) | 6 | 3.33 x 4.17 | 5.46 | unique | 1 | east | animated landmark |
| C6 | C | Waterfall lower with splash pool | 6 | 3.67 x 3.5 | 5.05 | unique | 1 | east | animated landmark |
| D1 | D | Water surface tile (painted) + 4 procedural animation frames | 4 | 1 x 1 | 0.26 | reusable | 140 | east | tileset |
| D2 | D | Shoreline kit: grass-to-water and rock-to-water edges (47-case autotile built procedurally from 2 painted edges) | 94 | 1 x 1 | 6.16 | reusable | 200 | east | tileset |
| D3 | D | River rocks sheet (8 variants) | 8 | 1.72 x 1.5 | 1.35 | reusable | 20 | east | prop sheet |
| D4 | D | Lily pads and water props | 6 | 1.3 x 1.0 | 0.51 | reusable | 3 | east | prop sheet |
| D5 | D | Splash, foam, mist sheet | 12 | 1.5 x 1.2 | 1.42 | reusable | 8 | east | vfx sheet |
| D6 | D | Arched footbridge (BLD-15) | 2 | 6.67 x 3.33 | 2.91 | unique | 1 | east | structure |
| D7 | D | Wooden dock (BLD-14) | 1 | 5.84 x 2.17 | 0.83 | unique | 1 | east | structure |
| E1 | E | Cobble paving kit: 3 painted plain variants + 47-case edge set (procedural) | 50 | 1 x 1 | 3.28 | reusable | 900 | first | tileset |
| E2 | E | Dirt path kit (3 variants + 47-case edge set) | 50 | 1 x 1 | 3.28 | reusable | 300 | first | tileset |
| E3 | E | Grass, ground variation and transitions | 16 | 1 x 1 | 1.05 | reusable | 1200 | first | tileset |
| E4 | E | Stone retaining wall kit (face, ends, corners, top cap, mossy variants) | 24 | 1 x 1.5 | 2.36 | reusable | 11 | first | tileset |
| E5 | E | Stair kit (straight flight, side walls, landings) | 10 | 2 x 2.5 | 3.28 | reusable | 8 | first | tileset |
| E6 | E | Terrace and cliff rock face + earth edge kit | 16 | 1 x 1.5 | 1.57 | reusable | 20 | first | tileset |
| F1 | F | Tree sheets: 8 broadleaf variants | 8 | 4.12 x 3.66 | 7.91 | reusable | 26 | first | vegetation |
| F2 | F | Blossom tree variants (pink) | 2 | 4.0 x 3.8 | 1.99 | reusable | 3 | first | vegetation |
| F3 | F | Shrubs and hedge masses: 12 variants | 12 | 2.15 x 1.75 | 2.96 | reusable | 12 | first | vegetation |
| F4 | F | Flowers and ground cover: 12 variants | 12 | 1.62 x 1.32 | 1.68 | reusable | 12 | first | vegetation |
| F5 | F | Rocks and boulders: 8 variants | 8 | 1.72 x 1.5 | 1.35 | reusable | 20 | first | prop sheet |
| F6 | F | Forest edge and dark canopy backdrop strips | 6 | 6 x 3 | 7.08 | reusable | 14 | first | vegetation |
| G1 | G | Lamp post: APPROVED FRONT-FACING dt_lamp, 3 light states by zero-credit recolour (p0_lamp_post REJECTED, DO NOT USE) | 5 | 1.67 x 4.69 | 2.57 | reusable | 6 | first | furniture |
| G2 | G | Benches (2) and wooden fence kit (post, rail, corner, end) | 9 | 2.0 x 1.0 | 1.18 | reusable | 16 | first | furniture |
| G3 | G | Planters, flower boxes, hedge boxes, plaza island curbs | 14 | 2.45 x 1.17 | 2.63 | reusable | 18 | first | furniture |
| G4 | G | Cafe set: tables, chairs, umbrellas, drinks | 8 | 2.2 x 2.4 | 2.77 | reusable | 4 | west | furniture |
| G5 | G | Market and stall props: crates, produce, barrel, bicycle, notice pin-ups | 10 | 1.4 x 1.2 | 1.1 | reusable | 8 | west | furniture |
| G6 | G | Signs and wayfinding boards | 6 | 1.3 x 1.0 | 0.51 | reusable | 6 | first | furniture |
| G7 | G | Small set dressing: pots, monument torches, lanterns | 10 | 0.8 x 1.2 | 0.63 | reusable | 10 | first | furniture |
| H1 | H | Ambient characters (9 placeholders given roles by DES), idle sheets | 36 | 1.52 x 1.9 | 6.81 | unique | 9 | first | character |

**Totals: 48 lines, 515 sprites, 126.1 MB raw RGBA at 128 px/tile.** A1 is counted at twice the Tamer Center's size (base and overhead split), which overstates it. Tilesets are counted per tile, atlas gutters excluded.

## 2. What is generated and what is procedural

- **Generated (1 credit per job):** whole buildings, landmarks, kit source sheets (props, vegetation, furniture), terrain source tiles, water tile, bridge, dock. A sheet job yields several sprites that are cut.
- **Procedural (no credit):** 47-case autotile edges, water frames, waterfall flow and foam frames, lamp glow states, baked shadows, base and overhead split, atlas packing with a 2 px extruded gutter, and the manifest. All deterministic scripts in `source/`.
- **Animations:** water 4 frames at 5 fps; waterfalls 6 flow frames each; lamp glow; banner sway (2-frame cloth offset, optional). Ambient characters idle sheets only (H1, optional).

## 3. Formats

PNG RGBA, authored at 128 px/tile (approved), atlases 2048 or 4096, stable ids `town_<kind>_<name>_<nn>`, naming and licence rows per `validate_assets`. Atlas groups: `first` (always loaded), `hub`, `west`, `east`, `north` (zone packs). Per-zone raw MB: first 76.1, west 13.1, hub 3.6, east 30.9, north 2.4.

## 4. Acceptance per asset (QC gate)

Silhouette readable at 1080p gameplay scale; palette and light match the style guide and the Beasts; no franchise resemblance; no text artefacts except the TAMER CENTER sign (drawn procedurally, not generated); alpha clean; tile edges seamless; sorted-origin and footprint match the manifest. A building fails if its door, footprint or overhang does not match the blueprint.
