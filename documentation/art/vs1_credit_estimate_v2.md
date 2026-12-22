# VS-1 revised credit estimate (ART, H-ART-0086, PROPOSED)

**No credit is spent or committed by this document.** Ledger: 250 total, 65 used, **185 left**. Supersedes the scenario table in `vs1_production_integration_plan.md` §4 (kept as history). Scope is the agreed VS-1 package in full; where a scenario exceeds 185 the **funding gap** is stated and nothing is cut.

## 1. Exact minimum proof set (the first and only spend to ask for)
Purpose: prove that generated environment art matches the approved Beasts, imports at budget on the Redmi 14C, and that the credit yield per asset is real before any bulk generation. One forest chunk, 512 px tiles, built as in `environment_asset_pipeline.md`.
| # | Item | Images | Credits at first attempt |
|---|---|---:|---:|
| 1 | forest ground base tile (seamless) | 1 | 1 |
| 2 | forest path / trail tile | 1 | 1 |
| 3 | tree A (large, transparent) | 1 | 1 |
| 4 | tree B (variant) | 1 | 1 |
| 5 | rock cluster | 1 | 1 |
| 6 | undergrowth / bush | 1 | 1 |
| 7 | fallen log | 1 | 1 |
| | **Minimum proof set** | **7** | **7** |
| | Expected (about 2 rejected images re-rolled) | 9 | 9 |
| | Maximum (about 4 re-rolls) | 11 | 11 |
**Correction:** earlier documents said 6 to 10 credits. The set is 7 items at 1 credit per image (the only measured rate), so the floor is **7**, not 6. The 8-credit forest backdrop (step 8) is **not** in the proof set; it is a separate release.
Ground-tile seam repair, colour-matching and tiling are made procedurally by ART (0 credits).

## 2. What can be validated before bulk generation
At **0 credits** (using existing assets and `_pipeline/placeholder_kit`):
1. Beasts 03 to 08 imported and shown in the battle scene (ENG, D-ENG-034); Beast import status confirmed.
2. Terra ring import committed (ENG) and the ring drawn in a clean checkout.
3. Back/Mid/Front Beast heights and the open centre measured on the Redmi 14C (R-ART-017); texture memory and frame time measured with the placeholder tiles at the target tile size, which gives ENG the budget before any real tile exists.
4. B-3 silhouette (done) and the element-colour criterion (DES, R-ART-027).
5. The region tile layout (N3) and the asset-spec table from ENG (R-ART-022); the scene loading path for tiles, props and backdrops.
6. Card dock rulings and ENG feasibility (DES-1..6, ENG-1..5) before any card art.
At the **proof-set cost** (7 to 11 credits): style cohesion of generated environment art next to the Beasts, readability of a Beast on generated ground, import and y-sort in a real scene, real credit yield per image, and ENG's acceptance of method and budget (Gate 1). **Only after Gate 1 is any further generation asked for.**

## 3. Scenarios for the P0 package (per-step ranges from `playtest_production_schedule.md` §3, proof step corrected)
| Step | Min | Expected | Max |
|---|---:|---:|---:|
| 1 proof set | 7 | 9 | 11 |
| 2 forest set | 14 | 18.5 | 23 |
| 3 hub + Tamer Center | 9 | 12 | 15 |
| 4 river/lake + footbridge + Eel Pool | 22 | 30 | 38 |
| 5 cave + Cave Gate + Glimmer Hollow | 20 | 26.5 | 33 |
| 6 player Tamer layers | 30 | 39 | 48 |
| 7 four NPC Tamers + Warden portrait | 30 | 39 | 48 |
| 8 three backdrops + `stage__shadow` | 8 | 11 | 14 |
| 10 UI kit, icons, formation art | 0 | 3 | 6 |
| 12 element VFX recipes and cues | 0 | 5 | 10 |
| 9 cards (Option A), 11 Beast validation | 0 | 0 | 0 |
| **P0 total** | **140** | **193** | **246** |
| Against 185 left | +45 spare | **gap 8** | **gap 61** |
| Maximum with a further 25 % of retries (stress) | | | 308, **gap 123** |
**Retry allowance:** the ranges already include about one re-roll round; the stress line adds a flat 25 % on the maximum. Retries are only counted in credits; operator and ART time are not in the ledger.
**Cumulative at the expected value, in step order (1, 2, 3, 4, 5, 6, 7, 8, 10, 12):** 9, 27.5, 39.5, 69.5, 96, 135, 174, 185, 188, 193. The balance is reached at the backdrop step; the shortfall of 8 appears in the last two steps. At the maximum the cumulative figures are 11, 34, 49, 87, 120, 168, 216: the balance runs out **in step 7 (NPC Tamers)**. **A funding decision is therefore needed before step 7 at the latest**, and sooner if the proof set shows the yield is worse than the ranges.

## 4. Items outside P0 (not in the totals above, all unapproved)
| Item | Credits | Status |
|---|---:|---|
| Beast redesign if the director approves the direction study | **assumption** 3 to 6 images per Beast, 24 to 48 for all eight; Scalewall alone 3 to 6 | **no measured basis**; the study sheet came from the director. Raises the expected gap to **44** (193 + 36 = 229) and the maximum to **109** (246 + 48 = 294) if all eight; with Scalewall only, +3 to 6 |
| P1 menu art, painted card art | 14 to 36 | director |
| P2 buildings, variants, weather | 10 to 25 | director |
At $0.08 per credit the expected P0 gap (8) is about $0.64, the maximum gap (61) about $4.88, the all-eight redesign maximum (109) about $8.72; the cost is small, the issue is the credit allowance.

## 5. Decisions required from the director
1. Approve the **7-credit minimum proof set** (not the 8-credit backdrop), to be spent only after CP0 (DES and ENG answers, device measurements, Beasts 03 to 08 shown). Not approved yet.
2. Decide the funding line for the gap (8 expected, 61 maximum), by step 7. No scope is cut.
3. Decide whether any part of the Beast direction study is to be produced (outside P0).
## 6. Not done
No generation. Real yield, operator hours and the Redmi 14C numbers are unmeasured, so all ranges stay planning figures.
