# ART-012 Review and ART-013 Execution Plan (for director approval)

Status: PROPOSED. ART-013 is **not started** and will not start until the director approves this plan.

## 1. Documents created
| ID | File | Status | Credits |
|---|---|---|---:|
| ART-012 | `world_art_plan.md` | Proposal, approved by director 2026-12-21 | 0 |
| ART-012a | `world_art_bible.md` (incl. VS-1 regional bible, future volcanic/frozen/coastal as concept only) | PROPOSED v0.1, awaiting director review | 0 |
| ART-012b | `environment_art_standards.md` | PROPOSED v0.1; technical items `[ENG]` are proposals only | 0 |
| ART-012c | `environment_asset_pipeline.md` (asset_spec addendum proposed in §10, `asset_spec.md` **untouched**) | PROPOSED v0.1 | 0 |
| ART-012d | `prompts/reference_log.md` + pointer in `prompts/style_refs.md` | PROPOSED v0.1; **no external research performed** | 0 |
No image generated, no asset created, `client/assets/` still does not exist. Credits used in total: 1 (T-001).

## 2. Outstanding dependencies
**DES (none answered; ART used PROPOSED/TBD defaults):** D-1 region identity · D-2 encounter-zone look · D-3 POI identity · D-4 placement of roads, bridges, camps, Trainer Center · D-5 any settlement in VS-1 · D-6 any lore environment traces may reference (ART assumes none) · habitat IDs for asset naming.
**ENG (none answered; every technical convention is a proposal):** E-1 ground method · E-2 y-sort, occlusion and fade of overhead layers · E-3 who authors collision · E-4 camera zoom and minimum device · E-5 lighting/particles on Android · E-6 texture memory budget · pipeline addendum A-1…A-7 · R-ART-002 raw/source storage.
**Director:** approve the four documents; reference-access option (a/b/c); Option A and remaining R-ART-003 items (older, still open).

## 3. Reference and licensing gaps
1. No external reference images or sources obtained; only vendor pages and project docs were actually read. Environment access is the cause.
2. Architecture and material claims are interpretation, unverified. Cultural claims: none made.
3. `data/_sources.md` (DES) states it is unverified; it is not research.
4. Vendor gives full commercial rights but **no non-infringement warranty**; our originality checks are the only protection.
5. T-001 is not saved in the repo (scratchpad only); no `_licenses.md` exists until ART-003 creates `client/assets/`.

## 4. Conflicts with existing ART deliverables
| # | Conflict | Detail | Resolution proposed |
|---|---|---|---|
| C-1 | **Cost model vs `production_plan.md`** | The plan counts region ground (30) + decor (54) + water/cliff edges (10) = **94 ops for 3 habitats (~31 each)**. The pipeline's unmeasured model says ~34–57 per habitat (≈100–170 total). The plan also priced ops at 0.5–1 credit; the API measured **1 credit**. So the world work could sit above the plan | Keep the plan as the budget baseline; ART-013 measures; report a `[CLIENT]` item under KI-ART-003 if measured costs exceed the baseline |
| C-2 | **Proof vs ART-009 allocation** | One forest's share of the plan is ~31 ops. The proof's first pass is 20 ops, with up to 12 retries, so it fits only if the proof assets are **kept and reused** in the final forest. If they are rejected, the credits are sunk and not "inside" the allocation | The proof is built from assets intended for production; anything rejected is logged as proof overhead and counted against the 45 ceiling |
| C-3 | **Priority** | ART-004 (Beast proof) and ART-005 (Tamer proof) are the M0 priorities and remain unrun. ART-013 would spend credits before ART-004 | Sequence below keeps ART-004 first; ART-013 runs only after it unless the director says otherwise |
| C-4 | **Spec change** | Directive said not to change the agreed spec; my earlier plan said "addendum to asset_spec" | Done differently: addendum lives in the pipeline doc §10 (logged in H-ART-0016) |
| C-5 | `asset_spec.md` §6 (tileable 512×512, decor ≤ 1024) | Pipeline F1/F13 follow it; larger landmark masters are split | None |
| C-6 | `style_guide.md` | Untouched; bible extends it | None |
| C-7 | Tool constraint | Tileable "Texture" preset cannot combine with 3/4 top-down projection modes (production_plan §2). Ground is generated flat and checked | Already planned |
No conflict was found with ART-003, ART-005 or the ART-006 vendor brief beyond C-1…C-3.

## 4b. ART-013 prerequisites
1. Director approves this plan. 2. ART-003 placeholder kit exists (creates `client/assets/` and `_licenses.md`). 3. Style refs SR-01…SR-07 (7 credits, a subset of the existing 20-op set, needs the style_refs go-ahead) so palettes are checked against the tool. 4. ART-004 has been run, or the director explicitly lets ART-013 go first. 5. ENG answers E-1…E-4 (or accepts ART's defaults for the proof only; proof results are not binding).

## 5. ART-013 execution plan (forest proof)
All counts are **planning figures, unmeasured**. One API image = 1 credit (measured once). Background-removal download came without an extra charge in T-001 (to be re-checked: credits_debited only).
| Step | Output | First-pass ops | Notes |
|---|---|---:|---|
| 1. Regional concept | C1 forest region mood; C2 forest→river transition; C3 landmark exploration | 3 | direction only, not assets |
| 2. Ground | 2 base textures (flat, tileable preset), 1 path band | 3 | tile test at 3× spans |
| 3. Transitions | forest→river edge, path edge | 2 | alpha/blend strips |
| 4. Vegetation and props | tree ×2, bush, fern, rock ×2, log, mushroom/flower cluster | 8 | cutouts via chroma key `#FF00FF`; edge cleanup on light and dark ground |
| 5. Landmark | giant ancient tree (invented, no real sacred form) | 1 | highest contrast, base/top split |
| 6. Atmosphere | light shaft, mist wisp, pollen texture | 3 | additive/alpha overlays |
| **First pass total** | | **20** | |
| Retry allowance | up to 2 per asset, but only as needed | ≤ 12 expected | **review stop at 36 credits** |
| **Hard ceiling (director)** | | **45 incl. retries** | stop and report if reached; no top-ups |
Non-generated work (0 credits): top-down composition and `forest_proof.tscn` built in Godot from the pieces (y-sort, a 2-tile path, blocked/walkable read, Tamer placeholder at ≈112 px); edge cleanup; scale and phone-preview tests; cost and hours log.
**Estimate:** 20 credits first pass, ~26–32 expected with retries, 45 hard cap ($1.60 first pass, $3.60 cap at the Pro $0.08/credit). No ₱ figure: no USD→PHP rate given, none invented.
**Success tests (pass/fail, no rounding up):** (1) six readability questions at 1080p and phone preview, (2) Tamer visible at 5 positions, (3) no seams at 3× tile spans, (4) no halo on light and dark ground, (5) reusable assets: at least 3 trees/bushes combos placed without visible repetition, (6) consistent with SR style refs and the bible, (7) imports and renders in Godot, performance measured on whatever device ENG provides, (8) no franchise resemblance or text/symbol.
**Outputs recorded:** per-asset prompt, job id, credits, verdict; measured credits per family; hours; a "what worked / failed / adjust" section; projected cost for 3 habitats vs the plan's 94 ops; any `[CLIENT]` option if over baseline. The proof is documented as a **validation experiment, not a production habitat**.
**Order after approval:** ART-003 kit → style_refs SR-01…07 (with go-ahead) → ART-004 → ART-013 (unless the director reorders).

## 6. Decisions needed from the director
1. Approve the four ART-012 documents (or list changes). 2. Approve the ART-013 plan and the 36-credit review stop inside the 45 ceiling. 3. Order: ART-013 after ART-004 (recommended) or before. 4. Reference-access option (a/b/c). 5. Go-ahead to run SR-01…SR-07.
