# VS-1 art production and integration plan, with credit scenarios (ART, H-ART-0085, PROPOSED)

Status: **PROPOSED for director review. No production started, no credit spent or committed, no scope reduced.** Scope is the agreed package: 1 region, 3 habitats, 8 Beasts, 24 combat cards, 3-4 NPC Tamers including the Warden, 2 discovery locations, 1 Tamer Center, battle backdrops, UI and combat assets. Asset-by-asset status (specified, created, imported, integrated, reviewed, device-verified) is in `calibration_round2_reconciliation.md` §2 and is not repeated here; this file adds the sequence, the integration checkpoints and the budget. Real constraints: ENG owns scenes, import and the validator; DES owns content and acceptance; every device figure is nominal until the Redmi 14C is measured.

## 1. Corrections made in this round (ART-owned, evidence)
| Item | Result | Evidence |
|---|---|---|
| Static-battler spec vs D-ART-015 | `asset_spec.md` has a new §3.0 contract and marks the rig/parts/clip contract superseded; the file sizes were re-measured from the PNGs | `asset_spec.md` §3.0 |
| Outdated rig/parts text | tracker and `session_handoff.md` carry reconciliation notes; `ART.md` (the brief, not ART-owned) and `BEAST_FILES` (ENG) still need the director's/ENG's correction | tracker §2, `session_handoff.md`, R-ART-011 |
| Tamer Center | no "Trainer Center" used as a name in ART-owned documents; the only hits are text that discusses the rename (this plan, the report, the draft `art_to_des.md`) and the append-only history in `handoff/art.md`; identifiers kept | case-insensitive grep over `documentation/art`, `client/assets`, `documentation/handoff/art*` |
| Beast import status | `.import` committed for 01 and 02 only (battler, portrait, card); 03-08 none; Godot imports on first open, so this is a **commit gap**, not proof of failure | `find client/assets -name '*.import'` |
| Beast readability B-3 | silhouette PASS (ART review); element-colour half cannot be passed or failed until DES defines the criterion (R-ART-027) | `readability/beast_readability_check_v1.md` |
| Terra ring import | see §2 | |

## 2. Terra ring (`vfx_ringground.png`): investigation
- **Fact:** the PNG is valid (256x256 RGBA) and has a `_licenses.md` row, but **no `.import` file is committed**; the other 10 textures have one. `git log` shows it was added by ART in `a93a127` without an import file (ART cannot generate it: Godot is not available in this container, and the validator's `fixImport` never creates a file).
- **Runtime effect** (`battle_fx.gd:576-580`, `:496`): `_tex()` returns null when `ResourceLoader.exists(path)` is false, `_image()` then returns null, and `_ground_ring` returns without drawing. So on a checkout where Godot has not yet imported the file, **the Terra ring is silently not drawn** (no fallback to `vfx_ring`). In ENG's own editor runs it works (DES re-review C14 shows the wired ring) because Godot auto-generates the `.import` locally, but that file was never committed (and `client/.godot/` is git-ignored).
- **Fix (ENG-side, one step):** open the project in Godot (or run the import) and commit the generated `vfx_ringground.png.import`; then `npm run validate:assets` checks its settings (lossless, straight alpha). Optional hardening for ENG: fall back to `vfx_ring` when the ground texture is missing. **No ART file change is needed.** Filed under R-ART-012 (supplement).
- **Not verified:** that the ring draws correctly on device.

## 3. Production and integration sequence
Each step ends in an **integration checkpoint** that ENG confirms in the build (an asset only counts as integrated when its scene loads it). DES signs content rows of `vs1_content_acceptance.md`. Durations are unmeasured and not estimated.
| Step | Production | Integration checkpoint (ENG/DES) | Depends on |
|---|---|---|---|
| 0 | none (decisions only) | CP0: DES-1..6 and ENG-1..5 answered; Redmi 14C measured; Beasts 03-08 imported and shown (lift D-ENG-034); validator static-battler change; `vfx_ringground.png.import` committed | DES, ENG, device |
| 1 | environment proof set: 1 forest chunk | CP1: imported, y-sorted and walkable in a real scene on the phone; frame time and memory read | CP0, E-1..E-6 (R-ART-006), director credit approval |
| 2 | forest set | CP2: forest zone replaces the 17x9 grid in the world scene | CP1, DES tile layout N3 |
| 3 | Hub, Tamer Center exterior, common props | CP3: Hub, T marker replaced | CP2 |
| 4 | river/lake set, footbridge, Eel Pool | CP4: bridge walkable; POI A art in place | CP2 |
| 5 | cave set, Cave Gate (2 states), Glimmer Hollow | CP5: gate opens on the Warden flag; POI B in place | CP2 |
| 6 | player Tamer layers | CP6: Tamer creation shows the real Tamer; walk/idle on the map | ENG recolour shader owner |
| 7 | 4 NPC Tamers, Warden portrait, cues | CP7: NPC markers replaced; sight cone cue | step 6 |
| 8 | 3 battle backdrops, `stage__shadow` | CP8: backdrop per habitat loads (`battle_default.png` placeholder replaced); scale and spacing settled | CP0, director credit approval |
| 9 | 24 combat cards (Option A) | CP9: card kit replaces text buttons, resting and expanded states per DES/ENG rulings; revised four-card proof approved by the director first | DES-1..6, ENG-1..5 |
| 10 | UI kit, icons, formation screen art | CP10: UI skin loaded by the real screens | ENG UiScale |
| 11 | Beast validation in build | CP11: all 8 Beasts on all 3 backdrops, Back row measured on the Redmi 14C | steps 8 and CP0 |
| 12 | element VFX recipes and cues | CP12: every card plays its VFX (K-3) on device | VFX expansion approval (D-ENG-034) |
| 13 | final composite and cohesion review | CP13: one phone-size screenshot set (hub, 3 habitats, battle) reviewed together | steps 2-11 |
Checkpoints are the stop points: no step starts until the checkpoint before it is passed or the director waives it.

> **Superseded by `vs1_credit_estimate_v2.md` (H-ART-0086):** the proof set floor is 7 credits (not 6); P0 is minimum 140, expected 193, maximum 246 (gaps 8 and 61); the table below is kept as history.

## 4. Credit requirement (ledger: 65 of 250 used, **185 left**; $0.08 per credit at Pro rates)
Ranges per step come from `playtest_production_schedule.md` §3 (corrected totals in `calibration_round2_reconciliation.md` §7). One credit per generated image is the only **measured** rate; the Beast pipeline needed rerolls for 2 of 8 masters and 1 retry in the 8-Beast enhancement pass. Real yield per environment, Tamer and NPC asset is unmeasured until the proof set.
| Scenario | Credits | Basis | Against 185 left | Funding gap | At $0.08 |
|---|---:|---|---:|---:|---:|
| **Minimum viable** | 139 | every step at its low estimate, no retries beyond what the low estimate holds | +46 spare | none | n/a |
| **Expected** | 192 | midpoint of every range (the ranges already include a first-round retry allowance, `environment_asset_pipeline.md` §7) | -7 | **7** | $0.56 |
| **Maximum** | 245 | every step at its high estimate | -60 | **60** | $4.80 |
| **Stress (maximum + 25 % further retries)** | 306 | 25 % contingency, the figure the pipeline plan uses | -121 | **121** | $9.68 |
Plus, outside P0: P1 (menu art, painted card art if the director chooses it) 14-36 credits; P2 10-25 credits; both outside the P0 gap. **No scope is reduced to fit.** The package fits the credits only in the minimum case; in every realistic case there is a funding gap. Decision needed (R-ART-026): the budget line for 7-121 credits (up to about $10), and whether the 8-credit backdrop and 6-10 credit proof set (both inside the numbers above) are approved after CP0.
**Retry allowance and checkpoints for spending:** release credits by checkpoint, not in bulk: proof set (6-10) after CP0; each habitat set after CP1/CP2; Tamer and NPC after CP6's shader answer; backdrops after the scale is settled. After each set ART reports actual credits against the range, so the gap estimate is replaced by measured numbers early (the proof set and the forest set give the first real yield figures).
**Not counted:** operator or ART time (unmeasured), any paint-over or manual artist (not budgeted), Android re-captures, localisation.

## 5. Dependencies and blockers (with the request ID)
| Blocker | Owner | ID | Blocks |
|---|---|---|---|
| Card interaction rulings | DES | DES-1..6 / R-ART-023 | step 9 |
| Dock, viewport, card feasibility | ENG | ENG-1..5 / R-ART-025 | step 9, layouts |
| Redmi 14C measurements | ENG | R-ART-017 | scale, backdrops, step 11 |
| Region tile layout (N3) | DES | `vs1_content_package.md` §12 | step 2 onward |
| Environment standards and spec table, texture budget | ENG | R-ART-006, R-ART-022 | step 1 |
| Beasts 03-08 in the build; validator static battlers; ring `.import` | ENG | D-ENG-034, R-ART-011, R-ART-012 | CP0, step 11 |
| B-3 element-colour criterion | DES | R-ART-027 | B-3 sign-off |
| Capsule appearance | DES / director | Q-V1 | step 12 |
| VFX expansion approval | Director | D-ENG-034 | step 12 |
| Credits and proof set | Director | R-ART-026 | steps 1-8 |

## 6. Combat dock (unchanged)
The compact resting-hand proposal stays the preferred direction, not final. No revised proof, no additional cards and no credits until DES, ENG and the Redmi 14C requirements are resolved. The four reference cards, the Option A sheet and the "Foe" row are untouched.

## 7. Not done
No production; no measurement; no ENG or DES file touched; handoff migration drafts (`handoff/art/*`) remain uncommitted for review.
