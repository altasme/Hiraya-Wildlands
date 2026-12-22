# From concept to game-ready art: workflow and next validation milestone (proposal v1)

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0140) |
| Status | **PROPOSAL. Nothing authorised.** No image generated, no credit spent (144 left), V2 not started. Replaces the "V2" stage in `PREMIUM_PRODUCTION_ESTIMATE_v1.md` with a game-camera milestone (M1, section 5). |
| Director direction | V1 is closed. We are building a **2D playable MMORPG**, not scenic illustrations. Prove that concepts become **functional, modular, performant game assets** before more concepts or production. Selected concept direction: **Tamer Center A (Beacon Tower) with restrained warmth and living-wood elements from B**. That is a **concept direction only**: not final dimensions, production design or implementation. |
| Ownership (director) | DES: gameplay footprints, collision, design constraints. ENG: rendering implementation, integration, sorting, technical constraints. ART: visual assets and their production workflow. |
| Labels | `EXISTING` = how the game already works (ENG handoff, code, DES map) · `NEW` = ART proposal · `[DES]` / `[ENG]` = needs that department's answer · `[VERIFY]` = unmeasured. All numbers are proposals until measured. |

## 1. What V1 proved, and what it did not
| Proved | Not proved |
|---|---|
| a recognisable original identity (pale carved stone, living wood, teal-gold light) | that the look survives the **game camera** (V1 is a scenic high-angle view) |
| the Tamer Center, hub, forest, river, cave and gate can share one language | that anything can be cut into **modular tiles and sprites** |
| in-image English signage can be spelled correctly | that seamless terrain, transitions and props can be generated or derived |
| yield at concept level (8 of 9 kept) | asset-level yield (seams, transparency, layering) |
**Zero-credit scale study (done from existing V1 files, no generation):** `concepts/v1_premium/v1_scale_study_zero_credit.jpg` places the Concept A building at the current 448 px sprite width beside the Tamer (112 px class) and at about half that for a phone. Findings (ART's reading):
- The V1 building is a **wide** building: two long wings beside the tower. Scaled to a size that fits the world, the sign and window detail become unreadable, and the wings are far wider than the DES 4 x 3 footprint (256 x 192 px). A game version must be **compact**: a slender tower with short wings.
- The slender central tower with its beacon survives downscaling best; the surface detail (vines, shingles, fine inlays) does not. The beacon and the tower silhouette are the readable part.
- This confirms the V1 conclusion: production must be designed at game scale, not reduced from a painting.

## 2. Workflow: from concept to game asset (NEW, PROPOSED)
### 2.1 Classify every element first
| Element | Becomes | How it is made |
|---|---|---|
| Ground (hub paving, road, forest floor, riverbank, cave floor) | **seamless tile families**, 512 x 512 px (8 x 8 game tiles), cut to 64 px tiles with a 2 px gutter (`EXISTING` atlas conventions) | generated once per family as a flat top-down material, made seamless and checked with the seam ratio (`EXISTING` test), then cut |
| Transitions between ground classes | **feathered overlay tiles** | **procedural, 0 credits** (`EXISTING` generator: mask blend with a noise edge) |
| Trees, rocks, bushes, lanterns, planters, signposts | **separate transparent sprites** in the props atlas, each with an anchor and sort point | generated as **kit sheets** (several objects per image) on a flat key background, cut out, cleaned |
| Variation | **procedural** | flip, scale about +-10 %, small hue and value jitter inside the palette bands, hand-picked from 2-3 painted variants per family; scatter by seeded hash (`EXISTING`) |
| Water | tile loop | painted tile plus procedural 4-frame ripple (`EXISTING` convention) |
| Tamer Center (and gate, footbridge) | **large landmark sprites** with 2-3 layers (below) | generated at the game camera as hero images, then cut and simplified |
| Light shafts, glow, motes | **baked or ambient data**, not full-screen filters | painted in the sprite, or small additive layers; ambient is data in the art layer (`EXISTING`) |
| Sky, distant mountains, scenic background | **not used** | V1 scenery is reference only; the game world is the tile map |

### 2.2 Camera lock and simplification (the V1 gap)
- Prompts and references lock the **game camera**: three-quarter top-down, fronts and tops visible, one angle for everything, light from the upper left, no horizon, no scenic distance. A reference grid image is attached as a camera guide `[VERIFY]` (not yet tested).
- **Generate at about 2x the target resolution and downsample** to native 64 px per tile, to get clean masses (V1 was far too detailed). Rules from the approved guide: three values per material, one focal detail area, no detail unreadable at 64 px.
- Signage: generated text worked in V1; each sign is verified for spelling; if it fails, the lettering is applied **procedurally** (0 credits) onto a blank plate.

### 2.3 Seamless terrain and transitions (EXISTING method, applied to painted material)
1. Generate the material flat and top-down at 1024 and downsample to 512.
2. Make it tile (offset blend), then measure the seam ratio (wrap-around step over interior step; accept at most 1.15; the placeholder measured 0.74-1.12).
3. Check the walkable path band is at least 10 points lighter than adjacent open ground (guide 4.3) and that the tile does not read as a repeating pattern at 4 x 4 repeats.
4. Cut into the terrain atlas; build all transitions procedurally; ENG's reader uses the art-layer JSON (`EXISTING`).

### 2.4 Large structures: layering and occlusion
`EXISTING` in ENG's world drawing: ground tiles, overlays, then props, landmarks and the player **y-sorted** by their sort point (a base line); a sprite whose base is lower on the screen is drawn in front. The ENG draw order is not changed by this proposal.
- **Tamer Center A, proposed layer split (NEW):** (1) **body layer**, sorted at the south edge of the DES footprint (row y49, entrance row y50 clear); a player north of the building is hidden by the body, a player south of it is in front; (2) **beacon glow layer**, a small additive sprite above the body (optional, may be a baked glow); (3) **door light**, optional baked warm light at the entrance. The roof taper (D-DES-062) already means the upper part is opaque only at x <= 46 in rows y44-46 `[DES]` and the tower must keep to it.
- **Trees:** trunk base is the sort point; the canopy overhang may hide the player behind it; whether walking behind canopies is wanted is **DES PW-D3**. Until answered, the milestone shows trunk-sorted trees with modest canopy overlap and nothing placed so it hides the path.
- **Collision is never drawn:** blockers come only from DES map letters (`EXISTING`); art draws to match within +-8 px.

### 2.5 Import and assembly in Godot (EXISTING pipeline, ART-owned files)
Production images -> ART scripts in `client/assets/_pipeline/` (cut, clean, grade, pack) -> `client/assets/world/...` atlases and `documentation/art/overworld/.../world_ph__art_layer_v1.json`-style art-layer data (copied by ENG's export rule) -> ART runs `npm run validate:assets`, `godot --headless --import` and an ART render probe. **If sizes, ids and anchors stay as the placeholder's, ENG writes no code** (replacement is one-for-one). Where the Tamer Center sprite is a new size or a new layer, ENG confirms the draw path (section 6) before integration. ART edits no ENG scene or script.

### 2.6 Consistency across the region (NEW, PROPOSED)
- A **style lock**: the eight V1 concepts plus the approved Beast portraits as the reference set, a fixed prompt block (light, edge softness, palette, camera), and one **grade pass** (a script) that pulls every asset into the shared palette and the luma bands (guide 4.3); luma per class is **measured** on each asset and logged.
- A **kit board** (one contact sheet per habitat in the engine camera) reviewed against the six readability questions before any set is called validated.
- Hero assets (Tamer Center, gate, bridge) share the grown-and-carved vocabulary; the river bridge is redesigned into it.
- Every asset records source job id, size, anchor, sort point and status (concept-selected, produced, imported, integrated, visually validated, device-verified: kept separate).

## 3. Selected Tamer Center direction (recorded as a concept direction, D-ART-077)
Beacon Tower with restrained warmth and living wood from B. For the game camera ART proposes, **as options only** `[DES]`: a slender central tower with the luminous beacon, low compact wings that keep within the DES footprint and the roof taper (no wide wings as in V1), living wood framing the entrance, a few hanging lanterns, no canopy roof. **No dimension is proposed as final here.** The current placeholder sprite is 448 x 384 px; any size change (and whether the DES footprint grows, PW-D1) is for DES and ENG to confirm.

## 4. Dependencies to resolve before production (coordination; ART requests no implementation yet)
| Id | Owner | Question | Blocks |
|---|---|---|---|
| PW-D1 | DES | Tamer Center: is a 4 x 3 footprint with overhang inside the taper enough for A? Maximum sprite extent? | M1 landmark size |
| PW-D3 | DES | Walk-behind canopy: wanted in VS-1? | tree design and layering test |
| PW-D12 | DES | English sign wording ("Tamer Center" already DES's term) and any other signs | signage |
| PW-E4 | ENG | Confirm the existing y-sort handles one large landmark with a base sort point and an optional additive layer | M1 integration |
| PW-E5 | ENG | Largest sprite and atlas sizes accepted; loading approach | landmark sprites |
| PW-E2 | ENG | Filtering and mipmaps on painted detail; gutter reader unchanged | tile quality |
| PW-E7 | ENG | Device and memory ceiling (Redmi 14C) and first-load budget | acceptance of M1 numbers |
These go on ART's handoff rows R-ART-048 (DES) and R-ART-049 (ENG). ART does not decide any of them, and asks ENG for no new code before M1 is authorised.

## 5. Proposed next milestone: M1 "Hub Game-Camera Slice" (replaces V2) (PROPOSAL, NOT AUTHORISED)
### 5.1 Deliverable
A real, small patch of the VS-1 map in **painted, game-ready assets, at the game camera, assembled in the actual art layer**: the hub x40-55, y46-58 plus the forest edge x34-39 (22 x 15 tiles; all coordinates from the approved PS-3 map). Contents:
- **Ground:** hub paving, road, forest floor (3 seamless families) with procedural transitions and decals.
- **Tamer Center A**, game-scale sprite with the layer split of 2.4.
- **Reusable props:** 4 trees (3 outlines plus a hero), 2 rocks, 2 bushes, lantern post, planter, English signpost.
- Assembled by an ART render probe (and by ENG's existing world scene using the art layer where sizes are unchanged), with the existing chunky Tamer for scale.

### 5.2 Generation plan (images and credits)
| Group | Images | Notes |
|---|---|---|
| Tamer Center A at the game camera, two variants (one plain A, one with the B warmth) | 2 | hero asset; choose one |
| Hub paving + road, and forest floor (seamless materials) | 3 | hub paving, road, forest floor |
| Prop kit sheets: trees (4 per sheet), rocks and bushes, lantern / planter / signpost | 3 | cut from sheets |
| **Total** | **8** | |
**Credits:** 8 images at 1 credit each, factors 1.125 (V1 observed), 1.5, 1.86: **9 / 12 / 15**. Proposed authorisation: **expected 12, hard cap 15, then stop and report**. Balance after: 129 at the cap (144 less 15), 135 expected. **Unknowns:** asset-level yield (seams and transparency are harder than scenes) and the cost of any other resolution; the cap makes the downside bounded, and the report replaces the assumptions.
**Zero-credit work in M1** (not credit-gated, ART-owned): cutting and cleanup, seamless processing, the grade pass, the procedural transitions, variants, the art-layer data, the render probe, `validate:assets`.

### 5.3 How it is tested in Godot (pass or fail set before generation)
| Test | Pass criterion (PROPOSED) |
|---|---|
| Game camera | assets drawn at the real 64 px grid in the 17 x 9 tile window; rendered at 1920 x 1080 and at an Android landscape size of 2340 x 1080 |
| Readability at gameplay zoom | the six readability questions answered in 5 s on both renders and on a 6 inch crop |
| Walkable vs blocked | luma bands of the painted classes within guide 4.3, measured and logged; path 10 or more points lighter than ground; greyscale and simulated deuteranopia pass |
| Seams | seam ratio at most 1.15 on every ground family, no visible repeat at 4 x 4 |
| Transitions | procedural transitions look painted (no hard edge, no repeat) at 1:1 |
| Scale | the Tamer at 112 px beside the Tamer Center and a tree; the Beast portrait (full-body) beside a prop for finish consistency |
| Landmark layering | the Tamer walks behind and in front of the Tamer Center in the probe; the entrance row stays clear; no part of the roof taper rules is broken |
| Consistency | the eight V1 concepts and the kit side by side; one palette, one light direction, one edge style |
| Technical | atlas sizes and RAM against the proposed budget; `validate:assets` 0 errors; import settings per ENG; **not** a device frame-rate test (unmeasured until a device run) |
| Director review | a real in-engine screenshot, not a mock-up (guide test 7) |

### 5.4 The decision M1 lets you make
1. **Approve, adjust or reject the concept-to-asset pipeline** (camera lock, 2x downsample, kit sheets, procedural transitions) for P1-P4.
2. **Fix the Tamer Center A game dimensions and layering** with DES and ENG answers in hand.
3. **Re-quote P1-P4** with measured asset-level yield and cost per image, replacing assumptions.
4. If M1 fails the gate: change the approach (for example more procedural art, fewer generated images, or a different generation method) before spending further credits.

## 6. Risks and honest limits
- Generated images may not hold a consistent game camera or seamless material; M1 exists to find out cheaply.
- A painted landmark that fits 4 x 3 tiles loses much of V1's richness; the premium feel must come from silhouette, light and colour (as the guide says), not detail.
- Mobile performance is **not** proven by M1: only desktop probe and memory arithmetic; a Redmi 14C run needs a build and ENG.
- The 144 credits cover M1 plus most of P1-P4 at expected rates; the whole VS-1 art set at the maximum factor still does not fit with certainty (see the estimate).

## 7. Not done
No generation, no production asset, no credit spent, no V2, no ENG implementation, no change to DES-owned data, no change to the approved Beast files. The concept selection is not final dimensions. The three handoff drafts remain uncommitted.
