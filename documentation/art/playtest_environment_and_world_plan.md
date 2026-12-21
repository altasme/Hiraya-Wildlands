# VS-1 playtest package: environment, world and battlefield production plan (ART, H-ART-0075)

Status: **PROPOSED plan; nothing here is approved art or spend.** 0 credits used. Inputs: director's playtest target (1 region, 3 habitats, 8 Beasts, 24 combat cards, 3-4 NPC Tamers, 2 discovery locations, 1 Trainer Center), `design/world/vs1_region.md` (DES-009), `design/world/vs1_art_counts.md`, `world_art_bible.md` (§5 regional bible), `environment_art_standards.md`, `environment_asset_pipeline.md`, `battlefield_production_plan.md`, `vs1_formation_art_direction.md`. Companion files: `playtest_beast_and_card_audit.md` (Beasts and 24 cards), `playtest_production_schedule.md` (ENG specs, schedule, budget, placeholders).
Task-size note (CLAUDE.md §3): the request spans seven deliverables, so it is split into these **three** documents.
Hard constraints carried over: painted 2D identity; naturebound futurism for UI; no change to approved Beast proportions/designs/identity; **battlefield scale and spacing are not finalized** (waiting for DES and ENG to reconcile the Redmi 14C numbers); no credit is spent without authorization; every placeholder is listed in the schedule document.

## 1. What exists today (verified in the repo)
| Area | Exists | Does not exist |
|---|---|---|
| Style and standards | style guide v0.1, world art bible with a VS-1 regional section, environment standards, asset pipeline (families F1-F15), battlefield production plan | ENG confirmation of the environment standards (E-1..E-6, R-ART-006) |
| World art | **only** 2 placeholder ground tiles per habitat (`_pipeline/placeholder_kit/world/hab_*`), PLACEHOLDER by definition | no painted ground, trees, rocks, water, cave props, paths, bridge, Trainer Center, POIs, Hub buildings; the ENG world scene is a **17x9 grid of markers** |
| Battle background | 3 concepts (A, B, C), **A approved as visual direction only**, forest | no final layers, no river/lake or cave backdrop, no stage shadow asset |
| Tamer and NPCs | placeholder rig and 1 placeholder Tamer in the kit | no painted body/hair/outfit layers, no walk/idle, no NPC art, no challenger portrait |
| Beasts | 8 enhanced static battlers, portraits, cards (see audit) | rigs (decided static, D-ART-015); overworld Beast sprites (none planned; DES to confirm none needed) |

## 2. Region composition (from DES-009; sizes are DES targets, PROPOSED)
`region_ph_01`: 96x64 tiles of 64 px (6,144x4,096 px). PH_Hub centre-south (spawn, Trainer Center exterior, shop counter); dense forest west/north-west (about 30x40 tiles); river/lake east (about 28x36, footbridge); cave north behind the **Cave Gate** (about 30x24, deep chamber = POI B); roads link everything. NPCs: Scout (forest road), Angler (bridge), Prospector (cave road), Warden (regional challenger at the gate). POIs: PH_Eel Pool (river east shore), PH_Glimmer Hollow (cave deep chamber).
**Cohesion rule (the "one region, not three prototypes" requirement).** Habitats are painted as three *moods of one place*, not three themes:
1. One light direction (upper left, warm key, cool fill), one painterly treatment (style guide §4), one outline/edge softness, one saturation ceiling per habitat, applied to every habitat asset.
2. A **shared palette spine**: the same warm earth, the same moss-teal accent and the same gold highlight appear in all three; each habitat shifts hue/value, never the rendering. Teal "naturebound-futurism" accents (pylons, trail markers, the Cave Gate lock, Trainer Center trim) appear in all three and in the UI, so the world and the interface read as one product.
3. **Shared transitional assets**: `common` roads, bridge, fence, markers, lanterns, signposts, so a player walking between habitats sees one road language.
4. Landmarks per habitat (one each, highest contrast): forest = a great trunk arch, river = the footbridge and Eel Pool, cave = the Cave Gate and the glimmer chamber.
5. Visual QA gate before any habitat is called "done": **one composite screenshot** placing hub, forest, river and cave side by side on a phone-size canvas; any habitat that reads as a different game is redone before the next is started.

## 3. Habitat production plan (three visually distinct habitats)
Distinctness is carried by **three independent cues**: palette family, ground silhouette language, and light/atmosphere. Details live in the bible §5.1-5.3; this is the production list. Counts are **playtest minimums** (PROPOSED); polish variants are in the schedule (P1/P2).
| Habitat | Palette / light | Ground and silhouette language | Playtest-critical asset list (minimum) | Landmark |
|---|---|---|---|---|
| **Dense forest** (Beasts 01, 02, 03, 08) | deep green and warm brown, dappled warm light, soft mist | organic, tall verticals, canopy overhead (L3), leaf litter | ground x2 (tileable, exist as placeholders), forest path set (straight/curve/junction/end), 4 tree types + 1 tree top overlay, 5 bush/fern, 4 flower/mushroom, 8 decals, 3 rock, 2 log/stump, transition masks to hub road and to river, 1 light-shaft overlay | the trunk arch on the Scout road |
| **River / lake** (Beasts 04, 05) | cooler blue-green, bright sky reflections, gold sand | horizontal, open, reeds, wet sand, stepping stones | ground x2 (sand/bank + grass), water tile deep + shallow + shoreline strips (4 pieces), foot-bridge (walkable deck, blocked rails), 4 reed/lily, 3 rock, 2 stepping-stone sets, 6 decals, Eel Pool basin, mist/sparkle overlay | the footbridge |
| **Cave** (Beasts 02, 06, 07) | cool violet-grey, low key, teal/amber crystal glow as the only saturation | angular, heavy, ceilings and stalactites overhead (L3), stalagmites | ground x2 (stone floor + packed dirt), 4 stalagmite/rock, 3 crystal cluster (glow halo on additive layer), 3 stalactite overlay, cave mouth entrance, **Cave Gate** (blocked and open states), cave wall edge set, 6 decals, deep chamber floor + Glimmer Hollow centrepiece, dust-mote overlay | the Cave Gate |
| **Shared (`common`)** | | | road pieces (4), signposts (2), fence (2), lantern/marker props (4), shop awning, generic crate/barrel set (4), Hub ground | the Hub |
Method for every family (existing pipeline §6): generate the master (1 credit, chroma-key #FF00FF, local key and edge clean-up), compose and tile **locally** (0 credits), run the tile/readability tests, and place on both the lightest and darkest ground. Ground tileability, path readability, "no false obstacles" and mobile readability gates come from the standards §3-§5 and §8 of the bible.
**Needs ENG (R-ART-006, still open):** E-1 ground method (tile atlas vs. painted chunks), E-2 y-sort/occlusion, E-3 collision authoring, E-4 camera and min device, E-5, E-6. Environment assets must not be mass-produced before E-1..E-3 are confirmed; a **proof set** (one forest chunk) is the first spend and the proof gates the rest.

## 4. NPC Tamers, discovery locations and the Trainer Center
### 4.1 Player Tamer and NPC Tamers (PROPOSED)
| Item | Plan | Source of values |
|---|---|---|
| Player Tamer creation art | body types 2, skin tones 6 (palette map, no repaint), hair styles 3, hair colours 6 (recolor), outfits 2, accessories 0 | DES `vs1_art_counts.md` §1 (PROPOSED) |
| Overworld rig | 4 directions (`right` mirrored unless asymmetric), `idle` and `walk`, layered body/outfit/hair, about 112 px tall, origin at feet | `asset_spec.md` §5 |
| NPC Tamers (4) | reuse the Tamer body layers; each NPC gets its own outfit and hair layers, a distinct **silhouette-level** cue (hat, pack, tool) readable at phone size, and one teal accent so they read as part of the naturebound-futurism world: Scout (forest ranger, light pack), Angler (river, rod and wide hat), Prospector (cave, lamp and pick), Warden (regional challenger, the most distinctive outfit, gate-keeper trim) | DES `vs1_region.md` §5; names are PH_ |
| NPC encounter cue | exclamation/sight cone art for `challenges_on_sight`, interact prompt icon | DES (Scout is sight-triggered, 5-tile cone) |
| Dialogue portraits | **1** (the Warden); other NPCs use the overworld sprite and a name box (DES decision) | `vs1_art_counts.md` §3 |
Cultural rule (DESIGN.md §4): outfits are fantasy field gear defined by function and material; **no named-group motif, textile pattern or ritual dress**. Any culturally derived element needs a DES/director source and a `[VERIFY]` pass first.
### 4.2 Discovery locations (2, natural features, no sacred-site wording)
| ID | Visual plan | Assets |
|---|---|---|
| `poi_ph_01` PH_Eel Pool (river east shore) | a still pool with a faint electric shimmer, ringed with stones; reads as "something is here" from 6+ tiles | pool basin + ring (base/top), shimmer overlay (reuse Volt spark VFX), 2 marker decals, first-visit sparkle cue |
| `poi_ph_02` PH_Glimmer Hollow (cave deep chamber, behind the gate) | a chamber with a ring of glimmering crystals and a ceiling opening of cold light | chamber floor, crystal ring (additive glow), ceiling light shaft, entry threshold, first-visit sparkle cue |
Both carry a "visited / unavailable" state (DES: once per account) so the art needs a **dormant** variant (dimmer, no shimmer) as well as the active one.
### 4.3 Trainer Center and Hub
Exterior only (DES). Footprint about 700-900 px wide, split into `base` and `top` for occlusion; recognisable at distance; teal-trimmed roof, a healing-glow motif that reuses the UI recovery colour, a doorway with an interaction anchor, a shop-counter prop beside it, a recovery-in-progress glow state (optional, P1). Hub also needs 2-3 simple background buildings **or** none if DES keeps the Hub to the Center plus props (decision requested, R-ART-021). Architecture follows the bible §3 (function-led, stilt/thatch/bamboo as materials only).

## 5. Battle backgrounds: revisit and composition (coordination, no scale change)
**Where we are.** Concept A (Mossy Sanctum Clearing, forest) is approved as **visual direction only**. B and C remain concepts. The production plan lists forest layers (far, frames, ground, fore, `stage__shadow`) and says river/lake and cave need their own sets with the same structure.
**Proposed composition rules** (slot-count-agnostic, so they survive any layout DES/ENG settle on):
1. The background must **not decide the Beast scale**; it carries a quiet stage band and no props inside it. Final scale/spacing is decided later and the background is then cropped or re-composited to fit.
2. One backdrop per habitat (forest, river/lake, cave): same layer structure, same horizon band (about 37-40 %), same HUD/dock dark margins, **different palette, ground and landmark silhouette** in the far and frame layers only. Battle backdrop palettes derive from the overworld habitat palettes so the transition overworld to battle feels continuous.
3. Value separation first: each backdrop is tested with all 8 Beasts at the 3 row positions (the existing `readability` tooling), because the refined Sprigdeer and Sparkeel lost contrast on background A. A backdrop is rejected if any Beast fails.
4. Reserve for UI: HP/status/turn indicators and target highlight need clean ground around each Beast (vs1_formation_art_direction.md §3, row 4); the stage band stays free of bright spots.
5. Open centre of at least 280 game px (DES proposal) stays the emptiest region, since effects and damage numbers use it.
6. Android: the same files; layers cover 16:9 and about 2460x1080 (Redmi 14C nominal viewport); frames anchor to safe edges.
**Credit position (needs your authorization, nothing spent):** the earlier request of **8 credits** covers the backdrop concept and final pass for the two missing habitats; forest final layers are separate. Recommended order: (a) wait for DES/ENG to reconcile scale, (b) then spend for river and cave concepts (2-4 credits) in the same Mossy Sanctum style, (c) pick one per habitat, (d) generate layers (about 1 credit per layer that needs painting; ground, far and frames are painted, the fore vignette and shadow can be local).
**Questions for DES/ENG (R-ART-020):** DES: how many distinct battle backdrops are required for the playtest (3 by habitat, or 1 shared)? Do the NPC/POI/Warden battles use the habitat backdrop of their location? ENG: can the layers be separate `Sprite2D`/`ParallaxBackground`-free nodes with stretch to width as in the production plan; any texture budget for a 1024-2048 px layer set per habitat on the Redmi 14C (R-ART-022).

## 6. Not done
No environment asset, painted tile, NPC art, POI, Trainer Center, backdrop or stage asset has been produced; no ENG answer on the environment standards; no DES decision on Hub extras and backdrop count; no credit spent or approved.
