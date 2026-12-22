# Visual Correction Proposal v1 (ART, 2026-12-22, H-ART-0144) — PROPOSED, for director review

Trigger: director rejected the Stage A visual result (cohesion, Tamer Center integration, hub composition, hierarchy, identity, gameplay-scale judgement). I agree with the diagnosis. Technical validation (seams, luma, import) proved the parts were usable, not that the scene was art-directed.
Constraints kept: 0 credits, no generation, no Stage B, Stage A source files untouched, no ENG JSON sync requested, handoff drafts uncommitted.
Evidence: `documentation/art/overworld/correction_demo/before_after_1..4.png` (top = Stage A as delivered, bottom = zero-credit correction demo; both rendered by the real WorldArt at the game's 17x9-tile view, 1088x576 logical, 1:1, not enlarged previews). Demo is built by `CORRECTION_DEMO=1` in `make_placeholder_world.py` (default off); its derived outputs were not committed.

## 1. Diagnosis (my own findings, from the screenshots)
1. **Two visual languages.** World = high-detail painted, rich colour, soft light. Tamer = flat vector placeholder with grey face, no shading. Nothing else in the scene is as simple as the Tamer, so it reads as a UI sticker. This is the most serious problem and cannot be fixed with existing materials.
2. **Detail competes with the player.** The paving has the highest contrast and detail frequency on screen and covers about half the view; the character is the lowest-contrast thing in it.
3. **Tamer Center is pasted.** Lit as an illustration (its own shadow baked out and replaced by a flat blur box), no foundation, no planting, no step or apron, door about 40 px next to a 144 px Tamer frame, and a rectangular shadow edge is visible.
4. **Hub = one material, no rhythm.** DES gave a big `.` hub; I painted every cell with paving. No edge, no clustering, no focal sequence.
5. **Generic.** Cute fantasy cottage, round trees, cobbles: nothing says Hiraya. The only distinctive ideas present are the teal-gold beacon lantern and the golden-fruit hero tree, and they are used once each.

## 2. Asset disposition
| Asset | Decision | Why |
|---|---|---|
| Forest floor (G3) | **Retain** | Best-matched to the Tamer's brightness; cheerful; low contrast structure. |
| Road (G2) | **Revise** (zero credit: reduce speckle contrast, slightly desaturate, narrower feather) | Strong orange dominates; compete with grass and paving. |
| Hub paving (G1) | **Reduce** (zero credit: contrast x0.55 in demo; area cut from ~100% of hub to a plaza ellipse) | It is the biggest-area, highest-contrast asset. Long term: replace with a flatter, larger-stone, 2-tone plaza kit (new art). |
| Trees: round, slender, blossom | **Retain**, but fewer and grouped | Good silhouettes; repetition is the problem, not the art. |
| Hero tree (golden fruit) | **Retain as a landmark**, use sparingly (1 per area, not 1 in 8) | It is our best identity element. |
| Rocks, bushes | **Retain**, use only as clusters (rock+bush+pebble) at edges | Read well; solo placements looked random. |
| Lantern post, planter, signpost | **Retain, revise placement** | Lantern post carries the beacon motif; use as path rhythm (pairs at nodes), not scattered. |
| Tamer Center warm (G7) | **Retain**, revise integration; **replace eventually** with a purpose-built game sprite (see §4) | Charming, but proportions come from an illustration. |
| Tamer Center plain (G6), G10/G11 sheets leftovers | **Retain in source, not used** | Possible kit parts (roof, door, beacon) for a modular rebuild. |
| Tamer sprite (placeholder v3) | **Replace (new art)** | Cannot be harmonised by crops or grading. |
| Placeholder river, bridge, cave, rock classes | **Hold** | No Stage B. They will need the same rules below, they will not match yet. |

## 3. One visual language (the rules)
Proposed "Hiraya game-art rules" (PROPOSED, to become a short addendum to the style guide once approved):
- **Hierarchy of contrast and detail:** Tamer and interactables highest, buildings and landmarks next, props, then ground lowest. Ground texture contrast capped (hub luma spread about half of Stage A); props and characters get the saturation.
- **One camera and light:** three-quarter top-down, light from upper-left, soft contact shadow under everything (same ellipse recipe for props, Beasts, NPCs, Tamer, buildings). Stage A baked no shadows; props got a procedural blob, the building a box. Unify as one shadow recipe.
- **One shape language:** chunky, rounded, readable silhouettes at 64 px per tile; identical outline treatment on characters and props (soft darker-hue edge, not black). Detail frequency: nothing finer than about 6 px at game scale.
- **Scale table (PROPOSED, tile = 64 px):** Tamer about 1 tile wide, 1.75 tall (96x144 frame); door 1.0 tile wide x 1.6 tall; houses 4 to 6 tiles wide; tall tree 3 to 4 tiles; bush 1 to 1.5; lantern post 1.75. Stage A violated this: Tamer Center door was 0.6 tile wide.
- **Palette discipline:** 3 grounds (green, warm path, cool paving), 1 accent family (teal-gold beacon light) used only for things that matter (Tamer Center, beacons, rare Beast habitat markers), flowers as small accent clusters.
- **Characters must be authored in the same painted style** (new art): painted soft shading, same outline, same shadow, same palette. Same applies to NPCs and Beasts in the world.

## 4. Tamer Center integration
Can be done now with existing material (shown in the demo): larger sprite (300 to 352 px, door about 0.9 tile), foundation planting (bushes, planters, pebbles) hiding the base and breaking the straight bottom edge, grass ring that frames the plaza so the building sits at its edge not in a void.
Still weak in the demo: shadow is a blurred rectangle, the sprite's perspective is a slightly higher "illustration" angle than the ground, and no step or path apron leads to the door. **Needs new artwork:** a game-view rebuild (kit pieces: base/plinth, walls, roof, tower, door, beacon) at the correct camera angle with baked consistent light and a proper foundation. Estimated as part of the Tamer Center sprite (my earlier P-estimates: 1 to 2 images plus retries), not authorised.
Also pending DES answer (R-ART-048/PW-D1): whether the footprint may grow, since a larger building width fights the 4x3 footprint and the road-lane rule (D-DES-062).

## 5. Hub composition
Zero-credit, shown in demo: the old hub class draws as paving only inside a plaza ellipse around spawn and the Tamer Center; elsewhere grass with the painted flowers; rock-bush clusters at the plaza edge; calmer paving. Proposed next (still zero credit, after approval): (a) 3 focal beats along the road from spawn: Tamer Center, hero tree landmark, signpost junction; (b) lantern posts in pairs at path nodes only; (c) clustered flower beds and a worn path through the plaza instead of uniform stones; (d) replace the orange road with two tones (path centre + soft edge) so it does not outshout the grass; (e) trim repeated blossom and golden trees to groups of 3 with open breathing space.
Open for DES: props I place on walkable tiles are visual only (like existing lanterns). A decoration-footprint rule (which props block) belongs to DES; I will not invent one.

## 6. Gameplay view
Judged only at 17x9 tiles, 1:1 (1088x576 logical, shown as the screen the player sees). Expected effect of the corrections: the player is the first read, the building the second, ground recedes; the plaza has an edge and a centre; each screen holds at most one landmark and one cluster. I am **not** claiming the demo reaches target: with a placeholder Tamer the scene is still mismatched, and I have not tested 2340x1080 or device screens.

## 7. What each correction needs
| Fix | Existing assets (0 credit) | New artwork needed |
|---|---|---|
| Calmer paving, plaza shape, grass ring | yes (demo) | later: plaza kit |
| Road/paving/grass tonal relationship | yes | no |
| Prop clustering, rhythm, fewer trees | yes | no |
| Tamer Center grounding and planting | partly (demo) | game-view rebuild with proper base, shadow, step |
| Tamer and NPC style match | no | painted Tamer sheet (walk cycle) and NPC set |
| Shared shadow/outline recipe | yes (procedural) for props; characters need new art | |
| Identity beyond "generic fantasy" | partly (beacon lantern, golden tree motif) | needs a motif list approved by you: e.g. beacon lights, living-wood architecture, golden fruit landmarks |

## 8. Recommended next steps (all need your approval; none started)
1. You review this and the 4 before/after images and tell me which rules and dispositions to keep.
2. Zero-credit pass 2 on existing materials (items §5 a to e), screenshot at gameplay scale.
3. Separately decide the first new-art item: painted Tamer (highest priority, fixes the biggest mismatch) before any more environment.
4. ENG sync of the art-layer JSON stays on hold until you accept a direction.

Not done: no change committed to `client/assets` or `client/data`; no 2340x1080 or device capture; no art-direction addendum written into the style guide yet.
