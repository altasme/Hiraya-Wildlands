# ART to ENG: Beast integration test package (R-ART-031, supersedes the Scalewall-only R-ART-030 scope; H-ART-0106)

Director, 2026-12-22: ENG tests (A) the **existing approved** Beast assets and, separately, (B) the **Batch 1 candidates** in the real Godot battle scene. ART's side is a file set and specification; ART does not import, and nothing here is imported or integrated until ENG says so. Approved files are never overwritten by this test.

## A. Existing approved assets (no ART work needed)
Paths: `client/assets/beasts/beast_ph_0N/beast_ph_0N__{battler,portrait,card}.png` (`.import` files committed for all eight). Current battler sizes: 01 369x376, 02 582x436, 03 321x436, 04 718x376, 05 509x436, 06 668x436, 07 693x496, 08 337x496; portraits 512x512; cards 512x720. Anchor rules: `documentation/art/battler_anchor_spec.md`. Ask: show all eight in the battle scene (the loader currently lists Sprigdeer and Mudhorn only, D-ENG-034; widening it is ENG's call) and report any display defect.

## B. Batch 1 candidates (separate, non-overwriting)
Source: `documentation/art/production_pilot/batch1/beast_ph_0N/beast_ph_0N__{battler,portrait,card}_v2.png`. Manifest with sizes, bytes and hashes: `batch1/MANIFEST.md` / `MANIFEST.json`. Preview: `batch1_preview_sheet_v1.png`.
Proposed test destination (ENG may choose another): `client/assets/_candidates/beast_ph_0N/` keeping the `_v2` names, so no approved file is touched and `validate:assets` can be told to skip or accept `_candidates` (ENG-owned). ART does not place files in `client/` for this test.
Import settings (asset_spec §1): PNG RGBA straight alpha, `compress/mode=0` (lossless), `process/premult_alpha=false`, `mipmaps/generate=true`. Faces right. Padding 8 px (battler) / 4 px (portrait).
Anchors for the candidates (PROPOSED, fractions of the candidate file; ART computes them from the silhouette so ENG can read them rather than guess):
| Beast | File px | Ground anchor (x, y) | Note |
|---|---|---|---|
| Sprigdeer | 317x376 | (0.68, 0.979) | body centroid (0.55, 0.42) |
| Mudhorn | 539x436 | (0.55, 0.982) | body centroid (0.53, 0.54) |
| Hoodfang | 323x436 | (0.52, 0.982) | body centroid (0.48, 0.51) |
| Sailback | 533x376 | (0.74, 0.979) | body centroid (0.53, 0.50) |
| Sparkeel | 566x436 | (0.04, 0.979) | body centroid (0.51, 0.42); lowest point is the tail tip, not a foot; ART suggests x = body centroid (floating eel), ENG decides |
| Scalewall | 602x436 | (0.52, 0.982) | body centroid (0.52, 0.55) |
| Glimmerbat | 672x496 | (0.47, 0.984) | body centroid (0.50, 0.48); FLYER: bottom-centre rule per R-ENG-007 answer |
| Stinkbloom | 365x496 | (0.46, 0.984) | body centroid (0.49, 0.46) |
(Ground anchor as in `battler_anchor_spec.md`: mean x of the lowest 3 % of opaque rows, bottom of the opaque pixels; body = centroid.)

## Test matrix (ENG; please report each cell as pass / defect / not run)
- Set A (approved) and set B (candidates), each at **Front, Mid and Back** rows, ally and foe where both exist, on: the current placeholder background, and the Tier 0 forest backdrop stand-in `documentation/art/production_pilot/env_tier0/battle_bg__hab_forest_v0.png` (1920x1080, derived from concept A, soft at 1.5x, a stand-in not a final).
- Check: transparency and edges (no halo/box), texture filtering and mipmap softening at the nominal row heights (Front 284 / Mid 231 / Back 184 px), anchor on the ground line, clipping against the screen and HP bar/row label (R-ENG-015 is a known layout issue), hit-flash/status tint on dark sprites (Scalewall, Sparkeel, Hoodfang), Stinkbloom masks with the candidate (masks are made for the approved file; the candidate shape differs: **Stinkbloom candidate cannot be used with the existing masks**, ART will remake them only if the candidate is chosen).
- Portrait and card: Collection / Beast Details placement, 512x512 and 512x720 slots, safe areas (card subject in the top 512x520).
- Device: physical Redmi 14C if available (model, Android version, build/commit, screenshots at real render size, frame-rate notes); otherwise state "no physical device" and leave device verification pending. Emulator is not device verification.

## What ART will do with the results
Fix only defects that stop an asset displaying correctly or meeting the agreed visual direction (director, 2026-12-22); no redesign cycle without a concrete issue. Each defect gets a row: Beast, file, cell, screenshot, severity, owner, proposed fix.
Status of everything here: produced yes; imported no; integrated no; visually reviewed no; device-verified no.


## Anchor method note (H-ART-0108b)
ART's published approved table is reproduced, within 0.01 for the seven walkers, by: **pixel-weighted mean x of the opaque pixels (alpha > 127) in the lowest 3 % of opaque rows**; ground y = bottom of the opaque pixels. DES reports its own alpha measure differing by up to 0.05 (e.g. Sprigdeer 0.65 vs 0.63); the sensitivity columns show the method matters (alpha threshold 1 / lowest 6 % of rows), so ART asks DES for its exact method and does not change the published table. For the **candidates** use this method (column 5); it replaces the earlier candidate table above. Anchors for Sparkeel (eel; the lowest point is the tail tip) and Glimmerbat (flyer) are not foot positions: keep ENG/DES's existing rule for them (Glimmerbat hover per R-ENG-007).
| Beast | Published ground x | Recomputed, approved file | Sensitivity (alpha>0 / lowest 6 %) | **Candidate ground x** | Candidate ground y |
|---|---|---|---|---|---|
| Sprigdeer | 0.63 | 0.63 | 0.63 / 0.62 | **0.68** | 0.979 |
| Mudhorn | 0.52 | 0.53 | 0.52 / 0.51 | **0.58** | 0.982 |
| Hoodfang | 0.57 | 0.58 | 0.57 / 0.55 | **0.51** | 0.982 |
| Sailback | 0.68 | 0.67 | 0.67 / 0.63 | **0.73** | 0.979 |
| Sparkeel | 0.7 | 0.69 | 0.70 / 0.67 | **0.04** | 0.979 |
| Scalewall | 0.66 | 0.65 | 0.65 / 0.59 | **0.53** | 0.982 |
| Glimmerbat | flyer rule | 0.40 | 0.40 / 0.39 | **0.47** | 0.984 |
| Stinkbloom | 0.4 | 0.40 | 0.41 / 0.43 | **0.45** | 0.984 |
