# Environment Art Standards (ART-012b)

| Field | Value |
|---|---|
| Owner | ART |
| Status | PROPOSED v0.1. **Every technical convention here (tile sizes, collision, layering, occlusion, rendering) is a proposal until ENG reviews it** (items marked `[ENG]`, tracked as E-1…E-6 in `handoff/art.md`). Visual standards are ART's |
| Scope | Applies equally to forest, river/lake, cave, and any future habitat. Habitat-specific values come only from `style_guide.md` §4 and `world_art_bible.md` §5; nothing below depends on one habitat |
| Base facts | Overworld 3/4 top-down (P, D-17); 64 px logic grid (asset_spec §5, P); base resolution 1920×1080, `canvas_items`, aspect `expand` (ART brief §5, P, R-ART-002); Tamer ≈ 112 px tall (asset_spec §5, P); step-based encounter checks per 64 px tile (GDD §5.1, P) |
| Core principle | **A beautiful environment that makes navigation confusing is a failed environment.** Clarity wins over detail every time |

## 1. The six readability questions (acceptance test for any scene)
At a 5-second look at 1080p **and** at a ~6" phone preview, an unprepared viewer must be able to answer:
1. Where is the Tamer? 2. Where can I walk? 3. Where can't I? 4. Where does the path lead? 5. What is the important object/landmark?
6. What is in front of or behind what? Failing any one is a failed scene, reported as such.

## 2. Camera and projection consistency (P)
| Rule | Value / note |
|---|---|
| View | 3/4 top-down: camera looks down at roughly 45–60° (visual feel; no true perspective grid). All overworld assets use the **same** apparent angle |
| Ground | Painted as seen from above with mild foreshortening; ground textures contain no horizon or vanishing point |
| Upright objects | Trees, props and buildings are drawn showing the **front and top**, base at the bottom of the sprite |
| Scale | One scale rule for everything: Tamer = 1.0 (≈112 px). Doors ≈ 1.2×, small house ≈ 3–4×, large tree 3–8×, bush 0.5–1× |
| Light | Upper left on every asset (style_guide §2) |
| Perspective cheats | Allowed only if consistent: slight vertical stretch of trunks, building front visible. No mixing of side-view props with top-down props |
| Camera zoom | Fixed in VS-1 unless ENG/DES say otherwise `[ENG E-4]` |

## 3. Terrain and ground composition
1. **Ground is a flat-ish painted field** (asset_spec §6 proposes tileable textures 512×512 = 8×8 logic tiles, drawn as large tiling regions `[ENG E-1]`).
2. **Ground value is the quietest on screen.** Mid-value, low contrast, no large high-contrast marks that could be mistaken for objects or paths.
3. **Variation without noise:** 2 base textures per habitat plus a decal layer (stones, leaves, cracks, puddles) placed by hand; decals are low-contrast and
   never use the colour/value of path or obstacle language (§4).
4. **No "false obstacles":** a ground mark must not look like a rock, hole or edge. Test: if a viewer would hesitate to step on it, it's too strong.
5. **Elevation:** changes in height are shown by a painted cliff face/ledge (value and shadow), always paired with an obstacle in the scene (§4). No ambiguous
   slopes in VS-1.
6. **Transitions** between ground types use a painted mask/blend strip ≥ 128 px wide and a few "crossover" decals, never a hard straight seam.

## 4. Walkable vs non-walkable: the visual contract (P; applies to all habitats)
A single visual language, identical in every habitat, so the player learns it once. **ENG implements collision to match; ART tells ENG where the visual boundaries are.**
| Category | Visual language | Examples across habitats |
|---|---|---|
| **Walkable path/ground** | Lighter or warmer value than surroundings, low detail, soft edges, continuous | Earth path (forest), sand/stone bank (river), pale cave floor lane (cave) |
| **Walkable open ground** | Mid value, low contrast, calm | Leaf litter, shore pebbles, gravel |
| **Blocked: solid obstacles** | Darker, higher contrast, **hard value edge** and a visible base shadow; clearly "object-shaped" | Tree trunks, big rocks, crystals, walls, stalagmites |
| **Blocked: deep water/void** | Darker and cooler than walkable ground with a defined edge, foam or rock rim; never a gradient to walkable | Deep river, cave chasm |
| **Blocked: dense growth** | A tight cluster of overlapping large shapes at higher contrast, rim-lit on the upper left | Thick bushes, fern walls |
| **Passable but slow/special** (if DES adds) | TBD; must differ in **shape/pattern**, not just colour | shallow water, mud `[DES]` |
| **Occluding overlay (walk behind)** | Semi-detached foliage tops/canopy/stalactites at the screen top/edges; Tamer remains visible through partial fade `[ENG E-2]` | Canopy, hanging vines |
Rules: (a) no blocked object may look walkable and vice versa; (b) shallow vs deep water must differ by value and a visible edge; (c) boundaries
align to the 64 px grid within ±8 px so collision shapes can be simple `[ENG E-3]`.

## 5. Paths and roads
| Rule | Detail |
|---|---|
| Width | Main path ≥ 2 tiles (128 px) wide; secondary ≥ 1.5 tiles; never narrower than the Tamer + 1 tile |
| Value | Lighter than surrounding ground by ≥ 10–15% in value, but lower detail than surroundings |
| Edge | Soft painted edge plus small edge decals (stones, grass tufts); never a straight ruler line |
| Continuity | A path never dead-ends unless it leads to a POI/landmark; branching paths show the main one clearer (wider, lighter) |
| Surface by habitat | Earth/roots (forest), packed sand and stepping stones (river), pale rock lane with a lantern/crystal guide light (cave) |
| Crossing | Bridges and stepping stones are wider than the path and have visible rails or edge stones; they read "walkable" before "decor" |

## 6. Depth layering (foreground, middle, background)
Z-order (proposed; implementation `[ENG E-2]`):
| Layer | Content | Rules |
|---|---|---|
| L0 Ground | Textures, transitions, flat ground decals | Quiet value |
| L1 Ground decor (flat) | Puddles, flowers, paths decals, shadows | Under the Tamer |
| L2 Y-sorted objects | Trees, rocks, props, NPCs, Tamer | Sorted by base contact point (feet/bottom center) |
| L3 Overhead | Canopy tops, bridges' upper parts, stalactites, hanging vines | Above the Tamer; **must not hide path or Tamer for more than ~30% of their sprite**, or must fade `[ENG]` |
| L4 Atmosphere | Light shafts, mist, dust, vignette | Never hides the path; low opacity |
| L5 UI | ENG | not ART |
Far background (beyond the playable region) is a low-contrast, desaturated, cooler backdrop; it must not hold a detail as strong as the main path.

## 7. Occlusion of trees and buildings
1. Each tall asset is authored in **two logical parts**: *base* (trunk/walls up to ~1.5× Tamer height, y-sorted at the base) and an optional *top* (canopy/roof/eaves, L3).
2. The sprite origin is the **base contact point** (asset_spec §6). Collision footprint is a simple shape around the base only; the top never blocks movement.
3. If the Tamer can walk behind a top, the tops fade to about 40–60% when the Tamer overlaps them `[ENG E-2]`, so the Tamer stays visible. Alternatively, art keeps
   tops out of the walk corridor.
4. Door/entrance of a building has a clear approach tile on the **front** (bottom) face and a lighter value on the doorway.
5. Never overlap a landmark or POI with a top layer.

## 8. Object placement
| Rule | Detail |
|---|---|
| Clearance | Keep ≥ 2 tiles clear around path centrelines; ≥ 3 tiles clear around POIs and NPC posts |
| Clustering | Group objects in odd numbers (3, 5) of varied sizes; avoid straight lines and even spacing |
| Repetition | The same sprite is not repeated within one screen unless ≥ 3 variants are mixed, and never adjacent. Rotate/flip/scale within ±15% and tint by ≤ 8% |
| Density | Detail highest near the path and POIs, lowest in the margin; leave ≥ 30% of each screen calm (world bible §1.7) |
| Edges of the map | Blocked by a natural barrier (dense growth, cliff, water), never an invisible wall |
| Pickups/interactables (if any) | Must differ in silhouette and have a soft rim/sparkle; never look like decor `[DES]` |

## 9. Landmarks and wayfinding
1. Each area has **one primary landmark** (tall tree, rock arch, crystal cluster) whose silhouette differs from every other asset and is visible from ≥ 1 screen away.
2. Landmarks have the largest value contrast and are never occluded by L3.
3. Secondary landmarks help orientation (a leaning tree, a boulder with a distinct shape).
4. Landmarks must not be mistaken for Beasts or interactables.
5. Wayfinding by **light**: warmest, brightest spot ahead marks the intended route (a clearing, a lantern, crystal glow), in every habitat.

## 10. Player and NPC visibility
1. The Tamer (≈112 px) has a **value separation** from the ground ≥ 20% at their position; the Tamer's outfit art follows the same value rule (ART-005).
2. Never place high-contrast detail directly behind the Tamer's walk lane.
3. A soft contact shadow under the Tamer/NPCs is added by ENG or in the rig `[ENG]`.
4. NPC Tamers on the path must be visible from ≥ 1 screen away; NPCs on a path have a clear lane, not hidden by L3.
5. Test: place the Tamer placeholder at 5 positions (open, beside a tree, under canopy, at water edge, at cave wall); it is readable in all.

## 11. Landscape transitions between habitats
| Rule | Detail |
|---|---|
| Blend zone | A 3–6 tile wide band using both ground sets and crossover props (world bible §5.0) |
| Palette | The blend band uses colours from both palettes; the shared warm thread keeps it coherent |
| Gate cues | Each transition has a visible cue (change in light, a rock arch, root archway) so the player *knows* they changed habitat; this also supports encounter logic `[DES]` |
| No seams | No visible straight cut between ground textures; no sudden palette jump |
| Encounter zone boundary | Appearance TBD `[DES D-2]`; until then, no visual marker is assumed |

## 12. Collision and navigation notes for ENG `[ENG E-3]`
ART provides **visual intent only**; collision/navigation implementation is ENG's.
| Item | Proposal |
|---|---|
| Collision footprint per prop | Documented as a simple polygon or ellipse in the asset's pipeline row (pivot-relative); ART will include it as a hint only |
| Grid | Blocked/walkable edges snap to the 64 px grid (±8 px) |
| Navigation | Paths ≥ 2 tiles; no one-tile corridors in VS-1 unless intentional; chokepoints are visually marked |
| Tops | Never collide |
| Water | Deep water blocked; shallow walkable unless DES sets slow movement `[DES]` |
| Authoring | Open question: does ENG author collision from art, or does ART supply polygons/`Marker2D` hints in scenes? |
| Interaction points | `Marker2D` per POI/building entrance (asset_spec §6) |

## 13. Mobile-screen readability (P; device targets `[ENG E-4]`)
| Rule | Detail |
|---|---|
| Test device | ≈ 6" phone, landscape, 1080p stretched; also a 5.5" low-end preview |
| Min feature size | Important shapes ≥ 12 px at 1080p; path width ≥ 128 px; no important detail < 4 px at 50% scale |
| Contrast | Path/obstacle/landmark separation must hold at 50% brightness and in a greyscale view (value, not colour, carries meaning) |
| Touch/UI | ENG; keep the bottom 200 px and corners clear of key info (asset_spec §4 safe-area logic) |
| Effects | Particles and overlays sparse; no effect may reduce the six readability questions |
| Memory | Texture and atlas budget per habitat TBD `[ENG E-6]`; ART tracks sizes per scene |

## 14. Habitat applicability check (this standard works across habitats)
| Standard | Forest | River/lake | Cave |
|---|---|---|---|
| Path (§5) | earth path | sand/stones, bridge | pale rock lane + crystal light |
| Blocked solid (§4) | trunks, rocks | boulders, deep water | stalagmites, walls |
| Overhead (§6) | canopy, vines | overhanging branches | stalactites |
| Landmark (§9) | giant tree | rock island, falls | crystal cluster, pillar |
| Wayfinding light (§9) | sun clearing | bright water/sky | torch/crystal glow |
| Atmosphere (§6 L4) | light shafts, pollen | sparkle, mist | motes, drips |
Any new habitat must be mappable to every row before art starts. If it can't, the standard is revised, not worked around.

## 15. QA checklist (ART runs it on every scene)
1. The six readability questions, at 1080p and phone preview.
2. Greyscale test: path/obstacle/landmark still readable.
3. Tamer visibility at 5 positions.
4. Tile repetition check at 3× tile spans.
5. Edge test: cutouts have no halo on the target ground.
6. Layer check: tops don't hide the path/Tamer/landmark.
7. Style gates (world bible §8).
8. Performance check on target device `[ENG]`.
Result for each scene is logged as pass/fail with notes.

## 16. Dependencies and open items
| ID | Item | Owner |
|---|---|---|
| E-1 | Ground: TileMap vs large tiling regions | ENG |
| E-2 | Y-sort, occlusion and fade convention for tops | ENG |
| E-3 | Collision/navigation authoring responsibility | ENG |
| E-4 | Camera zoom, min device and aspect | ENG |
| E-5 | Lighting/overlay/particle approach on Android | ENG |
| E-6 | Texture memory budget per habitat | ENG |
| D-2 | Encounter-zone appearance | DES |
| D-4 | Roads/bridges/camps placement | DES |
| S-6 | Director approval of this standard | DIR |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | ART-012b: created v0.1 |
