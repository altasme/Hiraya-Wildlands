# Tier 0 forest battle backdrop: TEMPORARY STAND-IN, not a final production asset

| Item | Value |
|---|---|
| File | `battle_bg__hab_forest_v0.png` |
| Dimensions / format | 1920 x 1080 px, PNG 8-bit RGBA (fully opaque alpha), 2.1 MB. RGBA because `validate:assets` requires 8-bit RGBA for every PNG |
| Source | ART concept A (`documentation/art/concepts/battle_bg/battle_bg_concept_a.png`, 1280x720, GameLabStudio generation, direction approved) |
| Processing | 1.5x Lanczos upscale + light unsharp mask by `make_forest_backdrop_v0.py`; no new generation, **0 credits**, no repaint |
| Status | produced (stand-in) yes; imported no; integrated no; visually reviewed no; device-verified no |
| Limits | soft detail from the 1.5x upscale; composition not tuned to the three-row layout (rows, HP bars, UI placement unknown to ART); lower third not checked against real UI; not seamless-tiling art; forest only (no river, cave); **to be replaced** by the final forest backdrop if and when environment production is authorised |
| Credits | none spent, none to be spent improving it (director, 2026-12-22) |
| Preview | `forest_backdrop_v0_with_beasts_nominal.png` (four Batch 1 candidates at nominal Back/Mid/Front heights) |

## For ENG
- Current loader path: `res://assets/environments/battle_default.png` (`battle_screen.gd:30`). That file does **not exist** in the repo, so the screen currently has no backdrop. Two options (ENG chooses): (a) copy this file to the loader path (then `validate:assets` reports a naming error for `battle_default.png`: the rule needs `<owner>__<kind>.png`); (b) copy it as `client/assets/environments/battle_bg__hab_forest_v0.png` and point the constant at it.
- Verified by ART with a temporary copy (reverted): with name `battle_bg__hab_forest_v0.png`, RGBA and the licence row below, `npm run validate:assets` gives **0 errors, 8 warnings** (the existing rig/parts warnings). Without the licence row it errors; RGB version errored on bit depth (fixed in this file).
- Licence row to add to `client/assets/_licenses.md` when the file is added (ART will add it on request or ENG can paste it):
`| `environments/battle_bg__hab_forest_v0.png` | GameLabStudio Pro (battle background concept A, 2026-12), 1.5x Lanczos upscale and light unsharp by ART; TEMPORARY STAND-IN, not final | Pro $20/month | 2026-12-22 | GameLabStudio Pro terms: full commercial rights (`production_plan.md` §2) | Soft at 1.5x; replace with the final forest backdrop |`
- Import settings: lossless, straight alpha, mipmaps per `validate_assets` for `environments/` (Godot writes the `.import`).
- ART did not place anything in `client/`.
