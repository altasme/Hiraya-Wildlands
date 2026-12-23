# Asset Direction Specification v2 — one gameplay camera, asset-specific views (ART, 2026-12-22, H-ART-0150)

Status: PROPOSED revision for director review. **0 credits, no generation.** Supersedes the "one convention for every asset" wording of D-ART-082 (D-ART-083). No DES footprint, map rule or ENG implementation is changed or assumed. Everything below is ART's visual direction only.
Director rule: *consistency does not mean every asset faces forward; every asset must look naturally placed in the same world seen through the same gameplay camera.* R2 home is the preferred building direction.

## 1. The camera
One gameplay camera: Stardew-inspired three-quarter top-down, smooth painted 2D, not pixel art, own HIRAYA identity. Light: soft warm sun from the upper left; shadows fall to the lower right; one shared contact-shadow recipe applied by ART. Authoring 128 px per tile (PROPOSED).

## 2. Views by asset class
| Class | View | Must show | Must NOT be |
|---|---|---|---|
| Buildings (homes, shops, Tamer Center) | **Front-facing facade**, straight on | entrance, windows, balcony, a visible roof surface (flat roof band about 20 to 25% of height with parapet), planting at the base, a ground-contact foundation | isometric or corner view, visible side walls, glossy 3D-render finish |
| Trees, shrubs, vegetation | **Three-quarter** | canopy volume seen from above, trunk, natural depth, roots at the ground | flat front-on cut-out, symmetric icon |
| Amenities and props (bench, lamp, planter, notice board, sign, fence, bike, mailbox) | **Three-quarter** | top surfaces (seat, planter rim, board edge thickness), depth, an angled stance (about 25 to 40 degrees of turn for boards, signs and benches) | straight-on front illustration |
| Walkable structures (bridge, stairs, platforms, paths, plaza edges) | **Top surface visible** | deck planks or treads seen from above with depth, clear walkable edge and boundary, low railings that do not hide the deck, edge thickness | front elevation of a bridge, hidden walkable surface |
| Ground and environment (grass, paving, road, water, shore, cliffs) | Painted from the same camera; ground surfaces orthogonal top-down; vertical faces (cliff, retaining wall, waterfall) drawn as front faces below the top edge | tileable surfaces, readable boundary between walkable and blocked, no horizon, no front-facing backdrop scenery | flat front-facing scenery, scenic illustrations |
| Characters and Beasts | the game's existing three-quarter character convention, 4 facings, **96x144 logical frame for the Tamer** | same light and shadow recipe, same camera, size classes decided by DES [TBD] | stylistically unrelated to the world; the grey placeholder is **not** the quality benchmark |

## 3. Per-class prompt rules (shared blocks reused verbatim; no franchise names)
- **Shared:** STYLE (matte hand-painted gouache and watercolour feel, visible soft brush strokes, no gloss, no specular glass, no hard black outlines, not pixel art, not a 3D render) + LIGHT + PALETTE + EXCLUSIONS.
- **Buildings add:** "front-facing facade, no side walls, flat roof surface visible above as a band with a parapet, door about 35% of facade height, planting skirt".
- **Vegetation and props add:** "three-quarter view from about 45 degrees above, top surfaces visible, slightly turned (not straight-on), canopy volume".
- **Walkables add:** "top surface (planks, treads, paving) seen from above at three-quarter, edge thickness visible, clear walkable boundary".
- **Ground adds:** seamless tileable, orthogonal top-down, no cast shadows or large objects, calm contrast; a separate sheet for edges and transitions.
Sheets per class keep the angle and light uniform within each class; the cross-class unity comes from the shared blocks, the shared ART grade, shadows, and the style-lock sample.

## 4. Scale rules
- Door height about 1.05 x Tamer visible height (believable); the **door must be prompted larger** (about 35% of facade height) so a home stays about 5 to 6 tiles wide instead of the 7.9 x 7.7 tiles the current R2 sprite needs. Door-vs-reference ratio and home size remain **decisions for you**; no footprint is assumed.
- Tree about 3 x 4 tiles, hero tree larger; lamp about 2 to 2.4 tiles; bench about 1.5 to 2 tiles wide. A scale pass is needed in P1 (the current tree and props are small next to the R2 home at the door rule).

## 5. Compliance of the existing assets (honest)
| Asset | Verdict |
|---|---|
| `p0_home` (R2) | compliant, **preferred** building direction; still smooth-digital, gloss reduced not eliminated; door small |
| `p0_tree`, shrubs, berry bush | compliant (three-quarter canopy) |
| `p0_bench`, `p0_planter_box` | compliant (top surfaces visible, turned) |
| `p0_lamp_post` | **REJECTED, DO NOT USE** (three-quarter lantern, arm and base). Approved lamp: front-facing `dt_lamp_graded.png`. See `APPROVED_AND_REJECTED_VARIANTS.md`. |
| `p0_notice_board` | **not compliant** (straight-on front); left out of the composition test |
| Stage A tiles, Tamer Center, rocks, signpost | not re-judged; the Stage A tile look was rejected earlier; the fantasy tower Tamer Center is superseded for building style |
| Grey placeholder Tamer | placeholder only |

## 6. Zero-credit composition test (existing assets only)
`documentation/art/overworld/p0_style_lock/direction_test_A_door_rule.png` and `direction_test_B_reference_ratio.png` (1920x1080 = 17x9-tile view). Front-facing R2 home; tree, shrubs, bench, planter and lamps in their generated three-quarter views; Stage A grass and paving as stand-ins; placeholder Tamer for scale; no mirroring (it would flip the light). Script: `source/p0_style_lock/compose_direction_test.py`.
What the test shows: the front-facing building with three-quarter nature and props reads as one world at gameplay scale; A shows the door-rule scale (home about 8 tiles wide), B the reference ratio (door about 0.7 x Tamer); the stand-in ground is clover-heavy and the old paving is not the target; faint soft-shadow patches are composition artefacts.
What it does not show: new ground, bridge, stairs, plaza edge, Tamer Center, shop, painted characters, repeatability of the building style.

## 7. Checks before P1 (for the director's gate)
Greyscale hierarchy (Tamer and Tamer Center top), same light on every asset, each class in its allowed view, door/Tamer ratio, roof depth about 20 to 25%, no side walls, no gloss, repetition at 1920x1080, silhouette of walkable edges. The Gate 0 checker is retargeted only after style approval.

## 8. Not done
No generation, no P1/P2/P3, no footprint or map change, no ENG request, no DES change. The handoff drafts remain uncommitted.

---
# Revision v2.1 (H-ART-0151, D-ART-084) — orientation by function (supersedes the class table in §2 and the compliance table in §5 where they differ)
Director: orientation follows an object's function and how players should see it; do not make everything front-facing.
| Orientation | Assets |
|---|---|
| **Front-facing** (functional or decorative front toward the camera, top surface still slightly visible) | buildings (homes, shops, Tamer Center), lamp posts, benches, flower boxes and planters, notice boards, signs and similar street furniture |
| **Three-quarter perspective** | trees, large vegetation, rocks and natural objects, bridges, stairs, terrain structures where depth matters |
| **Ground-plane perspective** | grass, flowers, paths, roads and other ground details (decals and tiles, not standing sprites) |
| Characters and Beasts | game-camera perspective and scale, unchanged |
Keep: 2D painted finish, consistent gameplay scale, shared light (upper left) and shadow recipe.
**Compliance of the existing P0 assets under v2.1 (honest):** R2 home, lamp post and notice board are compliant; tree, shrubs and berry bush are compliant (large vegetation, three-quarter); **bench and wooden planter were generated three-quarter and are now NOT compliant**: they would need regeneration front-facing (not requested; at most about 2 credits, only after your authorisation); the small wildflower and grass clumps are standing sprites, whereas flowers and grass details should be ground-plane decals, so they are left out of the test.
**Revised zero-credit composition (existing assets only):** `documentation/art/overworld/p0_style_lock/direction_test_C_function_based.png` (door-rule scale) and `direction_test_C2_reference_ratio.png` (reference ratio). Front-facing home, lamp posts and notice board; three-quarter tree and shrubs; bench and planter omitted; Stage A ground and the grey placeholder Tamer are stand-ins. Tests A and B are marked SUPERSEDED (kept on disk). I could not make the bench and planter front-facing without regeneration, so the front-facing street-furniture set is only half shown (lamps, board).
**Prompt rules update:** street furniture: "front-facing, functional front toward the viewer, straight on, top surface slightly visible, not turned"; natural objects, bridges and stairs: "three-quarter view, top surfaces visible"; ground flowers and details: "flat ground-plane decal, top-down". Buildings unchanged.
**Not done:** no generation or spend (P0 is 5 of 5), no P1/P2/P3, no DES/ENG changes.


---
# Revision v2.2 (H-ART-0154, D-ART-087) — SUPERSEDES the orientation tables above for trees, vegetation and all amenities
All tested assets are **front-facing** (buildings, trees, shrubs, lamp posts, benches, planters, notice boards, signs): straight-on, symmetrical, top surface at most a sliver, nothing rotated, no mirroring. Ground details stay ground-plane. The **approved Beast artwork is the finish benchmark** (see `DIRECTION_TEST_BEAST_MATCH_REPORT_v1.md` §1); finish wording comes from the Beast prompts, not from gouache/oil/storybook. Use the `images=` reference mechanism with a Beast composite for every environment generation.
