# Playable overworld slice: production workflow and milestone proposal (v1)

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0141) |
| Status | **PROPOSAL, nothing authorised.** No image generated, no credit spent (144 left), no V2. It **supersedes the M1 section** of `GAME_ASSET_PIPELINE_AND_VALIDATION_PROPOSAL_v1.md` (its workflow sections stay valid). |
| Director direction | The objective is a **playable 2D overworld**, not concept paintings. V1 images are references for atmosphere, architecture, palette and landmarks only. Use the **actual three-quarter top-down camera**. Tamer Center A is the preferred architectural direction, translated to respect **DES footprints and ENG technical requirements**. Propose a workflow for a **small, genuinely playable section**; show how art is separated into reusable assets, imported into Godot, assembled and **validated through actual gameplay**. |
| Ownership | DES: footprints, collision, design constraints. ENG: rendering, integration, sorting, technical constraints. ART: visual assets and their workflow. ART edits no ENG scene or script. |
| Labels | `EXISTING` = already in the repo and working · `NEW` = ART proposal · `[DES]` `[ENG]` = their answer needed · `[VERIFY]` = unmeasured. All numbers are proposals. |

## 1. The playable section (chosen from the approved PS-3 map; no layout change)
**"Hub-to-river corridor": x34-74, y42-54 (41 x 13 tiles, 533 tiles).** It is the smallest area that contains every environment type the director listed, using DES's tile map letters as they are:
| In the section | Map letters (DES) | Tiles (counted from the map) |
|---|---|---|
| Hub ground around the Tamer Center | `.` neutral ground | 198 |
| Roads (hub spokes, the road east to the bridge) | `=` | 97 |
| Forest edge on the west | `f` forest ground, `T` blocking trees/boulders | 42 f, 26 T |
| River-side ground (banks) | `r` | 61 |
| River water (blocked) | `~` | 71 |
| Footbridge, 7 x 3 | `B` | 20 |
| Tamer Center, footprint 4 x 3 at x44-47, y47-49, entrance (46,50) | `C`, `e` | 12 + 1 |
| Spawn (48,51), Scout-side road west, Angler marker (70,45), signs | `S`, `a`, `i` | a few |
It spans about three screens at the 17 x 9 tile window, so a player really walks it: spawn, Tamer Center, forest edge, east road, across the bridge, river bank. **In the DES map all water is blocked and the bridge is the only crossing**, so shallow water is a visual edge only in this slice (any walkable shallows are DES question PW-D4).

**The playable baseline already exists:** ENG integrated the placeholder world (0-credit, same map), so the real game scene, collision and Tamer movement already work in this region. The slice replaces placeholder art in this region **one-for-one** (same ids, sizes, anchors, art-layer data), so the gameplay test harness is the real game.

## 2. How the artwork is separated into reusable game assets (asset manifest, NEW)
Sizes follow the existing conventions: 64 px tiles, 2 px atlas gutter, ENG's reader. The Tamer Center keeps the current 448 x 384 sprite box and the DES taper (changing it needs DES/ENG, section 6).
| # | Asset group | Form | Qty in the slice | Made how |
|---|---|---|---|---|
| 1 | Hub paving | seamless 512 px family, cut to 64 px tiles | 1 | generated (image G1) |
| 2 | Road (dirt/stone) | seamless family | 1 | generated (G2) |
| 3 | Forest floor | seamless family | 1 | generated (G3) |
| 4 | River bank / meadow ground | seamless family | 1 | generated (G4) |
| 5 | Deep water | tile loop, 4 frames | 1 | one painted tile (G5) plus procedural ripple |
| 6 | Shallow-water edge, foam rim, bank blends, road-to-grass edges | feathered overlay tiles | about 160 | **procedural, 0 credits** (existing generator) |
| 7 | Tamer Center A | one hero sprite, 2 to 3 layers (body sorted at the footprint's south edge; optional beacon glow; optional door light) | 1 | generated (G6, G7: two variants, pick one), then cut and simplified |
| 8 | Footbridge | one sprite 448 x 192 | 1 | generated (G8) |
| 9 | Trees (3 outlines plus a hero) | transparent sprites, trunk base is the sort point | 4, with 2-3 procedural variants each | kit sheet (G9), cut out |
| 10 | Rocks, boulders, bushes, reeds, river stones | transparent sprites | about 8 | kit sheet (G10) |
| 11 | Lantern post, planter, English signpost, sign plate | transparent sprites | 4 | kit sheet (G11); lettering checked or applied procedurally |
| 12 | Decals (flowers, pebbles, leaves) and ambient motes | decal tiles and data | about 12 | procedural / cut from the kit sheets |
| 13 | Variation | flip, scale about +-10 %, small hue and value jitter inside the palette bands, seeded scatter | n/a | procedural, 0 credits |
**Not generated and not used:** scenic backgrounds, sky, distant mountains, horizon.
**Generated images in the slice: 11** (G1-G11). Everything else is procedural or cut from those.

## 3. Production workflow, step by step (NEW)
1. **Camera and reference lock (0 credits).** A reference grid image at the game camera and the approved palette, light direction and luma bands (guide 4.3) become the prompt block, with the V1 concepts and the Beast portraits as style references.
2. **Generate at 2x, flat to the game camera.** Ground: flat top-down material. Props: kit sheets on a flat key background, several objects per sheet, game-camera three-quarter view, fronts and tops visible. Landmarks: hero images at the game camera. Prompts demand simplified masses and no scenic distance.
3. **Cut and clean (0 credits).** Key out, trim, clean edges (the existing cleanup procedure), name per the validator (`world_ph__`-style rules, `_licenses.md` row each).
4. **Downsample to native** and grade into the shared palette and luma bands; measure luma per class and log it.
5. **Seamless terrain.** Offset-blend each ground family, measure the seam ratio (accept at most 1.15), check no visible repeat at 4 x 4, cut to tiles with the 2 px gutter into the terrain atlas.
6. **Transitions** built procedurally from masks between every pair of classes in the slice (0 credits).
7. **Pack atlases** (terrain, overlay, props, landmarks) and write the **art-layer data** (grid indices, anchors, sort points, per-asset size) in the documented location. Existing ids and sizes are kept so integration needs no code.
8. **Import into Godot.** ART runs `godot --headless --import` and the asset validator (`validate:assets`); the ENG export rule copies the art-layer JSON into `client/data` `[ENG]` (a one-line sync if ENG does not do it automatically).
9. **Assemble and play.** The real world scene draws the slice from the art layer; the Tamer walks it with DES collision (see section 4).
10. **Review and iterate** against the tests, then report. Fixes go through zero-credit passes first (grade, cleanup, procedural) before any regeneration.

## 4. Validation through actual gameplay (NEW, pass or fail set before generation)
| Test | How | Pass criterion (PROPOSED) |
|---|---|---|
| **Scripted playthrough** | the real world scene, driven by an ART scene-runner script (not editing ENG tests): spawn, enter the hub, walk to the Tamer Center entrance (46,50), try to walk into the building and the trees (must be blocked), walk the road east, cross the footbridge, stand on the far bank; screenshots at each checkpoint | collision matches the DES map letters, entrance reachable, no visual path through a blocker, no blocked path that looks open |
| Layering | the Tamer walks north of, beside and south of the Tamer Center and trees | correct occlusion by the y-sort; entrance row y50 clear; no part breaks the DES taper |
| Camera and scale | 17 x 9 window at 1920 x 1080 and 2340 x 1080; 6 inch phone-size crop | the six readability questions answered in 5 s; Tamer (112 px class) readable beside the building, tree and bridge |
| Value structure | measured luma per class | within guide 4.3 bands; path 10+ points above ground; greyscale and deuteranopia checks pass; water not confusable with ground |
| Seams and transitions | 1:1 zoom and a 4 x 4 repeat | seam ratio at most 1.15; transitions look painted; no repeating pattern |
| Consistency | Beast full-body beside the world assets, V1 concepts beside the slice | same light, edge softness and palette family; verdict by the director |
| Technical | atlas sizes and RAM sum; validator 0 errors; import clean | within the proposed budget `[ENG]` |
| Playable by the director | a real in-engine build the director can walk | **ENG provides the run or export** `[ENG]`; ART supplies screenshots and the scripted run if that is unavailable |
Not proven by this milestone: frame rate and memory on a Redmi 14C, touch controls, multiplayer (device and online checks need ENG).

## 5. Budget and gates (PROPOSAL)
| Part | Images | Credits (1.125 / 1.5 / 1.86 factors, rounded up) |
|---|---|---|
| Stage A: hub and forest edge (G1 to G3, G6, G7, G9, G10, G11) | 8 | 9 / 12 / 15 |
| Stage B: river extension (G4, G5, G8, plus river props from G10) | 3 (reeds and river stones come from the G10 sheet, so 3 images) | 4 / 5 / 6 |
| **Slice total** | **11** | **13 / 17 / 21** |
**Proposed authorisation (nothing authorised yet):** expected 17, **hard cap 21**, with a **gate after Stage A**: ART runs the seam, camera, layering and consistency tests and **stops and reports** before generating Stage B unless the tests pass; the director may stop there. Balance after the cap: 123; expected 127.
**Unknowns:** asset-level yield and cost of other resolutions; the cap bounds the downside. If Stage A fails its tests the approach is changed before more credits are spent.

## 6. Dependencies before generation (coordination; implementation stays with owners)
| Item | Owner | Needed for |
|---|---|---|
| PW-D1: 4 x 3 footprint with overhang inside the taper is enough for the Beacon Tower; maximum sprite extent | DES | Tamer Center sprite box; default if unanswered: keep the placeholder's 448 x 384 box and the current taper (no new request) |
| PW-D3: walk-behind canopy wanted? | DES | tree design; default: trunk-sorted trees with small overlap, nothing hiding the path |
| PW-D12: sign wording | DES | signage; default: "Tamer Center" (DES's term), no other text |
| PW-E4, PW-E5: large landmark on the existing y-sort; sprite and atlas size limits | ENG | landmark integration; none needed if the size is unchanged |
| PW-E2: filtering and mipmaps on painted detail | ENG | tile quality |
| Art-layer JSON sync into `client/data`; a runnable build for the director | ENG | step 8 and the director playtest |
| PW-E7: device and memory ceiling | ENG | final acceptance (not this milestone) |
Already filed as R-ART-048 (DES) and R-ART-049 (ENG); the table above adds the JSON sync and the director's runnable build to R-ART-049.

## 7. The decisions the slice lets you make
1. Whether the concept-to-asset pipeline reliably yields game-ready, consistent art (approve, adjust or reject it for the rest of the region).
2. The Tamer Center A game dimensions and layering, with DES and ENG answers in hand.
3. A measured, re-quoted budget for the remaining region (forest, cave, river details, other landmarks).
4. If the slice fails the gate: a different approach (more procedural art, fewer generated images, a different generation method) before spending more.

## 8. Not done
No generation, no production asset, no credits spent (144 left), no V2, no ENG implementation, no DES file changed, no approval implied. The three handoff drafts remain uncommitted.
