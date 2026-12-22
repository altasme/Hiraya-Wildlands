# 08 Godot implementation plan

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

ENG owns the implementation; this is ART's requirement set, aligned with `../../ENG_TOWN_ENVIRONMENT_INTEGRATION_READINESS_v1.md` (gaps G1-G11). Nothing here changes server rules.

## 1. Layers (back to front)

1. Ground: tile cells from the manifest map (cobble, dirt, grass, water frames, shoreline) with decals (medallion, cracks, leaves).
2. Flat ground props: stairs, wall tops that are not occluding, paving inlays.
3. Y-sorted pass: buildings, landmarks, trees, props, ambient characters and the Tamer by sorting origin y (ties by x).
4. Overhead pass (G3): roof overhang bands, tree canopies of the largest trees, bridge rails.
5. Ambient effects (later): fireflies, leaves, mist at the waterfalls.
6. UI.

## 2. Collision

The **server stays the only authority**: `data/regions/region_ph_01.json` `blocked` rectangles (DES applies `data/collision_cover_town_v2_proposed.json`). The client collision overlay (G4) draws the same rectangles over the art for acceptance. Nothing is predicted on the client.

## 3. Loading and memory

- First load: group `first` (76.1 MB raw, about 26.6 MB PNG mid). Zone packs `hub`, `west`, `east`, `north` stream when the player is within 20 tiles of the zone edge.
- Full set 126.1 MB raw RGBA at 128 px/tile; at 96 px about 70.9 MB; at 64 px about 31.5 MB. Phone texture memory (Redmi 14C) is **unmeasured**. The shipped texel density (128, 96 or 64) is TBD by ENG measurements (G8) after Phase A; mixing densities inside one scene is not proposed.
- PNG size: low 31.7, mid 44.2, high 56.7 MB for the whole town; headroom under BR-31 is about 6 MB: **streaming is mandatory**; WebP or ETC2/ASTC options need ART sign-off (G11).

## 4. Performance

Sorted objects in a 17 x 9 view: mean 21.5, max 39 (one draw each; atlas batching applies). Ground: 153 cells plus margin, up to 3 overlays. A per-16-tile spatial index (G7) is optional at these counts. Required instrumentation: `?perf=1` HUD (G8).

## 5. ENG work list

| Id | Need | Why for this town |
|---|---|---|
| G1 | validate_world: cover equals the tile map, doors reachable, footprints in blocked | manifest + cover are new inputs |
| G2 | JSON schema for `town_manifest_v2.json` | ART supplies it (proposed schema in the file) |
| G3 | overhead pass | 0.5-tile roof band, canopies, bridge rails |
| G4 | collision overlay | alignment acceptance |
| G5 | data-driven ids and load groups | zone packs |
| G6 | ambient non-interactive characters | 9 placeholders |
| G7 | spatial index | optional |
| G8 | perf HUD | texture memory decision |
| G9 | pixel snapping | painted detail |
| G10 | asset budget validator | zone budgets |
| G11 | texture compression decision | memory |

## 6. Build order and acceptance

P1 proof in Godot with Phase A (one hero building on the real plaza, collision overlay, overhead pass, screenshots at 1280 x 720 and 1920 x 1080). P2 buildings, P3 terrain, P4 water, P5 vegetation, P6 furniture, P7 integration. Each step: ENG validators V1-V11 from the readiness review plus a screenshot comparison against the reference frame (09). Device capture on the Redmi 14C is a separate gate.
