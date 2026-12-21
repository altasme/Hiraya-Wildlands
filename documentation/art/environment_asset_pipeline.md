# Environment Asset Pipeline (ART-012c)

| Field | Value |
|---|---|
| Owner | ART |
| Status | PROPOSED v0.1. **This document does NOT change `asset_spec.md`.** Everything that would alter or extend it is in §10 as a *proposed addendum* for ENG to review (R-ART-002 pattern). Until ENG confirms, `asset_spec.md` v0.1 stands unchanged |
| Companion | `world_art_bible.md` (look), `environment_art_standards.md` (composition, readability), `style_guide.md`, `asset_spec.md` §1–2, §6–7, `asset_tracker.md` |
| Credit facts (verified from vendor, production_plan §2; one measured test T-001) | Pro $20/month, 250 credits, never expire; API image = **1 credit measured** (no quality option); transparent output available, with an auto background-removal version that left a faint halo in T-001 |
| Budget | ₱8,300 (CA) unchanged. Credit estimates below are **unmeasured planning figures** (P) until ART-013 |

## 1. Principles
1. **Modular first, but not repetitive.** Few families, many variants, hand-placed (standards §8).
2. **Author once at 2× where it will be scaled; at 1× where it is drawn 1:1.** Painted world art follows asset_spec §1 (mipmaps on).
3. **Every asset has a family, a name, a size, a pivot, a layer, a collision hint and a log row** before it is generated.
4. **Generation is a source, not a finish.** Raw outputs become production assets only after edge cleanup, scale test and Godot test (§8).
5. **No lore in file names or labels.** Names describe form, not story (`ruin_footing_a`, not `ancestor_temple`).

## 2. Naming (extends asset_spec §2; proposed)
`<habitat_or_set>__<family>_<name>[_<variant>].png` — lowercase snake_case, **double underscore before the kind** as in asset_spec §2.
| Part | Rule | Examples |
|---|---|---|
| Set id | `hab_forest`, `hab_river`, `hab_cave` (IDs match `data/` habitat IDs when DES sets them `[DES]`; `common` for cross-habitat) | `hab_forest`, `common` |
| Family | from §3 | `tree`, `rock`, `ground`, `decal`, `struct` |
| Variant | letter a, b, c… | `_a`, `_b` |
| Companion files | same stem + `__top`, `__shadow` (if separate), `__mask`, `__anim` | `hab_forest__tree_giant_a__top.png` |
Folder: `client/assets/world/<hab_id>/<family>/` (asset_spec §2 already reserves `world/<hab_id>/`). No new top-level folders.

## 3. Asset families
Dimensions are **final 1× game sizes at 1080p** (Tamer ≈ 112 px = 1.0). "Master" = generated/painted size before downscale (≥ 2× where marked). All PNG RGBA, straight alpha, 4 px padding (asset_spec §1). Pivot = base contact point unless stated.
| # | Family | Typical 1× size | Master | Layer | Variants (min per habitat) | Collision hint | Notes |
|---|---|---|---|---|---:|---|---|
| F1 | Ground textures | 512×512 tileable (8×8 logic tiles) | 1024×1024 | L0 | 2 | none | quiet value; tileability test mandatory |
| F2 | Ground transitions | 128–256 px strips or alpha masks | 2× | L0 | 3 per pair | none | forest↔river, forest↔cave, river↔cave |
| F3 | Path pieces | straight, curve, junction, end, as large tiling bands or decals; width ≥ 128 px | 2× | L0/L1 | 4 | none | lighter, low detail (standards §5) |
| F4 | Flat decals | 32–192 px (leaf litter, pebbles, puddles, flowers) | 2× | L1 | 8 | none | low contrast; flip/rotate safe |
| F5 | Trees | 256–768 px tall (base part) + optional top | 2× | L2 (+L3) | 4 | ellipse at trunk base | origin at base; top as `__top` |
| F6 | Bushes, ferns, undergrowth | 96–256 px | 2× | L2 | 5 | small ellipse/none | cluster in odd numbers |
| F7 | Flowers, mushrooms | 32–96 px | 2× | L1/L2 | 4 | none | glow variants on a separate additive layer |
| F8 | Rocks and formations | 96–512 px | 2× | L2 (+L3 for stalactites) | 5 | polygon around base | cave: stalagmites/crystals, tops as L3 |
| F9 | Water and shoreline | water tiles 512×512, shoreline strips, reeds 96–256 px | 2× | L0/L2 | 2 + 3 | edge polygon (deep blocked) | deep vs shallow value rule (standards §4) |
| F10 | Structures | house ≈ 400–600 px wide, Trainer Center ≈ 700–900 px; split into `base` and `top` | 2× | L2 + L3 | per DES | footprint polygon | **only Trainer Center exterior and 2 POIs committed in VS-1** |
| F11 | Bridges, roads, fences | bridge 128–256 px wide spans, fence segments 64 px | 2× | L1/L2 | 2 | walkable deck, blocked rails | visible edges (standards §5) |
| F12 | Props | 48–192 px (logs, crates, lanterns, markers) | 2× | L2 | 8 | small footprint | unlabelled, no text |
| F13 | Landmarks | 512–1024 px (≤ 1024 on longest side, asset_spec §6) | 2× | L2 (+L3) | 1 per habitat | footprint polygon | one per area, highest contrast |
| F14 | Atmospheric overlays | 256–1024 px soft sprites (light shafts, mist wisps) | 1× | L4 | 3 | none | additive/alpha; low opacity |
| F15 | Animated elements | 4–8 frame loops or shader-driven sway; foliage, water sparkle, crystal pulse | 1× | per element | per need | none | prefer shader/AnimationPlayer over spritesheets for cost `[ENG]` |
Size ceilings: any single texture ≤ 2048×2048 (asset_spec §1). Big landmark masters above 2048 are split.

## 4. Layering and transparency
| Rule | Detail |
|---|---|
| Layers | L0 ground, L1 flat decor, L2 y-sorted, L3 overhead, L4 atmosphere (standards §6) |
| Splitting tall assets | `base` + `top` as separate PNGs with a shared pivot reference; alignment offset recorded in the pipeline row |
| Alpha | Straight alpha; keep soft edges ≥ 2 px feather; no semi-transparent "fog" baked into trees |
| Contact shadow | Painted inside the sprite at the base, light from upper left. A separate `__shadow` file only if ENG wants runtime control |
| Chroma key | Generate subjects with `transparent_bg=true` and `chroma_key_hex=#FF00FF` as the **master**; do our own key removal and edge cleanup (T-001 showed a halo on the tool's auto removal). If a subject needs magenta, key on `#00FFFF` and record it |
| Edge cleanup | Defringe (erode 1 px + colour-decontaminate), then place on the *darkest and lightest* target ground to check; fail if a light rim shows |
| Premultiplication | Straight alpha in repo (asset_spec §1) |
| Glow | Painted core in the sprite + a separate additive halo sprite when needed (L4) |

## 5. Reuse and variation rules (the anti-repetition system)
1. **Kit of parts:** each family has a core set plus *modifiers* (flip, ±15% scale, ±8% tint, small rotation for decals only). Modifiers don't count as new assets.
2. **Three-variant rule:** no sprite repeats within one screen without ≥ 3 variants mixed (standards §8).
3. **Composite hero pieces:** a few unique "hero" props per area (big tree, strange rock) break repetition; they are budgeted separately.
4. **Cross-habitat reuse:** the `common` set holds items valid in all habitats (ferns, stones, logs, some props). Each habitat tints and re-grades with its own palette overlay rather than re-generating.
5. **Palette variants by grading:** same asset re-graded (hue/saturation shift ≤ 10%) for a different habitat only if it passes the world bible §8 gate; otherwise generate fresh.
6. **No story reuse:** a prop is not reused as a "clue" in two places (it reads as lore).
7. **Reuse accounting:** each reused asset gets its own placement count in the tracker so cost per placed object falls over time.

## 6. Production workflow (per family batch)
1. **Row first:** add rows to `asset_tracker.md` (asset id, family, size, pivot, layer, collision hint, est. ops) before generating.
2. **Prompt:** subject + style block + avoid block (`prompts/style_refs.md`), with approved reference image(s) via `images=` for consistency (no seed available).
3. **Generate** (operator or ART through the API with director's credit approval). Log prompt, size, flags, job id, `credits_debited`.
4. **Intake QA:** brief/style match, palette (±15% hex), light from upper left, no text/symbol/franchise resemblance (style_guide §7).
5. **Cleanup:** key removal, defringe, crop to bounds + 4 px padding, set pivot, split base/top.
6. **Scale test:** place at 1× beside the Tamer placeholder (112 px) at 1080p and a phone preview.
7. **Godot test:** import with asset_spec §1 settings, place in a test scene, run standards §15 checklist.
8. **Accept / retry / reject**, record reason. Retry budget: 2 retries per asset, then escalate to the director (hard credit ceilings apply to every batch).
9. **Provenance:** keep raw output, prompt and licence note (`client/assets/_licenses.md`; raw in `art_source/` once R-ART-002 decides storage).

## 7. Production cost model (P; unmeasured — to be replaced by ART-013 numbers)
Planning only. Credits = ops × 1 credit (API measured at 1). ₱ is not stated: no USD→PHP rate has been given, and none is invented.
| Family | Ops per set (gen + retry allowance) | Notes |
|---|---:|---|
| Ground textures + transitions (per habitat) | 6–10 | tileability failures cost retries |
| Trees + undergrowth | 8–14 | variants share a reference |
| Rocks, formations, water edge | 6–10 | |
| Props + decals | 8–12 | decals can be generated several per sheet |
| Landmark | 3–6 | hero asset |
| Atmosphere overlays | 3–5 | |
| **Per habitat (rough)** | **~34–57** | for the 3 VS-1 habitats ≈ 100–170 credits, **before** the Trainer Center, 2 POIs, battle backgrounds and Beasts, already estimated in `production_plan.md` §4 |
This must reconcile with the production_plan's existing ART-009 estimate; if it doesn't, a `[CLIENT]` item under KI-ART-003 is raised. ART-013 measures reality.

## 8. Acceptance (a world asset is "production-ready" only when…)
1. Listed in the tracker with a licence note; provenance saved. 2. Passes style gates (world bible §8). 3. Edge test passes on light and dark ground.
4. Correct size, pivot, layer and name. 5. Looks right at 1× beside the Tamer at 1080p and phone preview. 6. Imports and renders in Godot with
the agreed settings. 7. Passes `tools/validate_assets` once ENG-012 exists. Anything short of this is labelled "concept" or "raw".

## 9. Animated environmental elements (P)
| Element | Method | Budget |
|---|---|---|
| Foliage sway | Shader or small AnimationPlayer rotation/skew on tops, staggered phase | no extra art |
| Water sparkle | Looping 4–8 frame overlay or shader | 1 asset per habitat |
| Waterfall | Vertical streak loop + spray particles | 1 asset |
| Crystal/glow pulse | Animated modulate on additive halo | no extra art |
| Ambient particles | CPUParticles2D with a 64–128 px texture | 1 texture per habitat |
`[ENG E-5]` confirms what mobile can afford; ART proposes only what costs no extra generation where possible.

## 10. PROPOSED addendum for `asset_spec.md` (not applied; ENG to review)
| # | Proposal | Needs |
|---|---|---|
| A-1 | Add §6.1 world families F1–F15 (names, sizes, pivots, layers) from this document | ENG confirm sizes, layer numbering |
| A-2 | Add `base`/`top` split convention with a shared pivot and y-sort at the base | ENG E-2 |
| A-3 | Add `<set>__<family>_<name>_<variant>` naming under `client/assets/world/<hab_id>/<family>/` | ENG (validator) |
| A-4 | Add collision hints as metadata (not authored collision) | ENG E-3 |
| A-5 | Atmosphere overlays and animated elements: sprite vs shader | ENG E-5 |
| A-6 | Texture memory budget per habitat | ENG E-6 |
| A-7 | Draw ordering/L3 fade convention | ENG E-2 |
Status of every row: **proposal**. ART applies none of these to `asset_spec.md` until ENG answers in `handoff/engineering.md`.

## 11. Open items
| ID | Item | Owner |
|---|---|---|
| P-1 | ENG review of §10 and standards E-1…E-6 | ENG |
| P-2 | Habitat IDs for set naming | DES |
| P-3 | Structure list beyond Trainer Center and POIs | DES |
| P-4 | Raw/source storage (`art_source/` LFS) | ENG (R-ART-002) |
| P-5 | Credit and ₱ costs measured by ART-013 | ART |
| P-6 | Director approval | DIR |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | ART-012c: created v0.1 (asset_spec not modified; addendum proposed in §10) |
