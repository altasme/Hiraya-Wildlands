# Environment Production Plan v2 — PROPOSED, nothing authorised (ART, 2026-12-22, H-ART-0156)

Replaces the on-hold `P1_PRODUCTION_PLAN_v1.md`. **No generation, no spend, no production started.** Credits remaining about 125; the earlier 3-credit test budget is fully used. Director review of scope and budget comes first. Status vocabulary stays separate: produced / cut / composited are not imported, integrated, visually validated in Godot or device-verified.

## 0. Director corrections and how this plan answers them
| Correction | Answer |
|---|---|
| Grass reads as one continuous environment, no square tiles, no repeating flowers/clover | calm base grass with **no flowers or clover baked in**; flowers, clover and tufts become separate **decals scattered with rules** (min spacing, 3+ variants, density map); two large grass variants blended by a low-frequency mask; macro colour/density variation layer; a periodicity check (§5) |
| Consistent density, colour, light, texture scale, detail distribution | one grass **family** (A, B variants, forest floor, earth) graded together to one value/colour recipe; one texture scale (blade size about 0.12 tile); same upper-left light and thin warm highlights |
| Seamless transitions grass / paths / vegetation / terrain | procedural **transition masks + generated edge decal sheets** (§3), never a tile-to-tile hard cut |
| Ground calmer than Beasts and characters | ground local contrast capped (Tamer/Beast edge contrast at least 1.5x the ground's) and measured in greyscale at gameplay scale |
| Redesign the town road | new **small-unit paver road** (§2), not the oversized flagstones |
| Works as a continuous road: straight, corners, intersections, transitions | procedural autotile masks (straight, corner, T, cross, end, diagonal-free) from one material + generated kerb/edge sheet; assembled and checked at gameplay scale before approval |
| Beast artwork as direct `images=` reference; same visual family | every job uses the Beast composite (`beast_style_ref_v2.png`) as `images=`, same Beast-derived style text, same grade recipe |
| Front-facing buildings/applicable props; ground in gameplay perspective | unchanged (buildings, lamps, benches, planters, boards, signs, trees front-facing; ground, roads, water top-down) |
| Final assessment at gameplay scale and in Godot | acceptance in §5: composition at 1920x1080 and 2340x1080 first, then a Godot render by ENG |

## 1. Grass and terrain family (corrected)
**Design:** base grass is a quiet, even, painted material (leaf greens of the Beasts, no olive, saturation at or below the Beast mean 52%), with soft clump variation but **no flowers, clovers or other recognisable repeats**. Two variants at a large period (12 x 9 tiles = 1536x1152 at 128 px per tile) so repetition is far apart, blended in game by a low-frequency mask. Detail that people notice (flowers, clover patches, tufts, pebbles, fallen leaves) is generated once as **transparent decal sheets** and scattered by ART-authored data with density rules; the same decal never appears twice within 6 tiles.
**Family members:** grass A, grass B, forest floor (leaf litter, roots, darker), packed-earth path (for forest trails), meadow-edge variant (taller grass). All graded together.
**Process:** generate large seamless tile requests with the Beast reference; remove the painted lighting gradient; make seamless with a method suited to organic textures; compare seam ratio and periodicity; reject and regenerate within contingency.

## 2. Town road redesign
**Direction (from your reference image, which I re-read):** a plaza and street of **small rectangular pavers** in a running bond (units about 0.25 to 0.4 tile, so roughly 5 pavers across the Tamer's height), warm pale beige with subtle individual tint variation, a rounded stone kerb outline around planting beds and grass islands, an inlaid emblem medallion at the plaza centre, stone retaining walls and steps. Not oversized irregular flagstones.
**HIRAYA version:** Beast-referenced material painting (layered grain, warm highlight on paver edges, cool fill in joints, thin moss accents), a darker inlaid border, a teal-and-gold emblem medallion.
**Modules (all ART-produced, zero credit for the geometry):** straight (horizontal and vertical), 4 corners, 4 T junctions, cross, 4 end caps, plain plaza fill, plus kerb/edge variants to grass, earth path and water; and the emblem medallion as a decal. Built as a 16-case cardinal autotile with inner/outer corner pieces (47-case optional if ENG prefers; ENG decides the rule).
**How produced:** (1) generated seamless paver material (2 candidates, pick one); (2) generated **kerb and edge decal sheet** (stone edging pieces, grass overlapping the kerb, moss, worn edges) as transparent sprites; (3) ART scripts cut road shapes from the material with the kerb pieces placed procedurally on the mask boundary, so every module joins exactly and the edges are clean.
**Open decision (DES):** road width (2 to 3 tiles proposed), plaza size, and the D-DES-062 lane rule stays untouched (no opaque art over the road lanes x47-49 above y46).

## 3. Transitions (all by mask + edge decals, no hard tile cuts)
| From to | Treatment |
|---|---|
| grass to road/plaza | stone kerb with grass overlapping the kerb in places |
| grass to earth path | ragged soft edge, scattered grass tufts and pebbles |
| grass to forest floor | wide soft mask blend plus leaf-litter and root decals |
| grass to water | bank edge sheet with reeds, wet stones, a darker wet band |
| road to bridge | bridge deck with visible walking surface, kerb ends |
| road to plaza | same material, continuous |

## 4. Asset inventory, phases, generation counts and credits (ESTIMATES, unverified)
Credits assume 1 credit per job (measured: 21 of 21 jobs). Measured retry behaviour: referenced jobs were usable first time 3 of 3 (home, sheet, ground), unreferenced building jobs needed 3 jobs per accepted result. I use 1.3 on referenced jobs. **Contingency is small and fixed per phase (about 20%).** Each phase needs your separate authorisation and ends with stop and report.
| Phase | Content | Jobs (base) | Expected | Contingency | **Cap** |
|---|---|---|---|---|---|
| **E1 Ground and road (priority)** | grass A, grass B, forest floor, earth path (4 seamless); paver road material x2 candidates; kerb/edge decal sheet; ground-detail decal sheets x2 (flowers/clover/tufts; stones/leaves/pebbles); plaza emblem medallion; 1 grass-meadow variant | 11 | 12 | 3 | **15** |
| **E2 Buildings** | home sheets x2 (4 homes, corrected aspect 6 x 5.5, colour and rim light), shop x2, Tamer Center x3 candidates | 7 | 8 | 2 | **10** |
| **E3 Vegetation, props, water, bridge** | tree sheets x2, shrubs/flowers x1, street-furniture sheets x2 (lamp, bench, planter, board, signs, fence, mailbox, bike rack), rocks x1, water seamless x1 and shore/bank sheet x1, bridge x2 candidates | 9 | 10 | 2 | **12** |
| **Total** | | 27 | **30** | 7 | **37** |
At the documented $0.08 per credit: expected about $2.40, cap about $2.96. After the cap about 88 credits remain. Optional, not included: stairs and retaining walls (+2), waterfall (+3), cafe/stalls, crystal monument, gate arch, painted Tamer and NPC characters (separate scope and estimate), walk animations.
**Zero-credit work in every phase:** keying, cut, grade, procedural transition masks and autotile modules, decal scatter data, shadow recipe, atlas packing, checker, gameplay-scale composites.
**Recommended order:** E1 first and alone; E2 and E3 only after you approve the E1 composition (so no building money is spent before the ground/road language is locked).

## 5. Acceptance criteria (director's review at gameplay scale first, then in Godot)
1. **No visible tiling:** at 1920x1080 and 2340x1080 over a 32x20-tile test area no square tile edge or grid is visible; measured seam ratio at most 1.15 and **periodicity check** (autocorrelation peak at the tile period below a set threshold) pass; no flower or clover cluster repeats within 6 tiles.
2. **Consistency:** one grass density, colour (saturation at or below the Beast mean), light direction and texture scale across the whole family; value bands re-based on the approved sample.
3. **Calm ground:** in greyscale at gameplay scale the ground's local contrast is at most about two thirds of the Beast/character edge contrast; the placeholder or painted Tamer and Beasts remain the clearest elements.
4. **Road:** paver unit 0.25 to 0.4 tile; straight, corner, T, cross, end and transitions assembled into a network that reads as one continuous road with clean kerbs; no obvious module repetition; material, warm highlights and shadows consistent with the Beasts.
5. **Beast match:** a 100% side-by-side of Beast crops and the new assets shows the same painted family (texture, palette, rim light); metrics reported with the known caveats.
6. **Orientation:** buildings and applicable props front-facing; ground and road top-down; walkable surfaces visible.
7. **Integration (ENG):** ground, road and transitions render in the real world scene on Windows and the phone aspect without seams; the gameplay camera and DES map letters unchanged; **final assessment inside Godot**; device verification pending until the Redmi test.
8. **Process:** each phase within its cap, actual credits reported with the remaining balance, every report listing what is not done.

## 6. Dependencies (asks only; ownership unchanged)
- **DES (R-ART-052):** road layout and width, plaza size, kerb/edge letters, whether elevation or steps exist, D-DES-062 stays, decoration footprint rule; building and Tamer Center footprints still undecided (the Beast-matched home is about 7.2 x 5.6 tiles at believable door scale).
- **ENG (R-ART-053, confirmation only, nothing requested to implement):** autotile rule for roads (16/47-case), a ground macro-variation layer, an ART-authored decal scatter layer in the art-layer JSON (deterministic, cosmetic, separate from gameplay RNG), atlas scale 0.5 for 128 px per tile, clip_uv false and gutters, transition mask support.
- **Director:** authorise E1 scope and cap; confirm the road reference direction (small pavers); confirm medallion and emblem motif; decide the home width tolerance.

## 7. Risks
True seamless generation is unproven (the last test failed on cut swatches); organic grass may need more than one retry; the road kerb sheet may not match the procedural geometry; a single-pass sheet can drift in colour from the Beast composite (mitigated by the common grade); pixel density (128 per tile) raises memory; painted characters are not in scope, so the Tamer-versus-ground contrast must be rechecked with the real art.

## 8. Not done
No generation, spend, production, DES/ENG change or integration. Handoff drafts remain uncommitted.
