# Batch 1: eight Beasts, battler + portrait + card production CANDIDATES (H-ART-0105)

Status: **production candidates. Not imported, not integrated, not visually reviewed in game, not device-verified.** 0 credits. Approved production files in `client/assets/beasts/` are untouched; nothing here writes to `client/`.

Closed for this round (H-ART-0106): manifest `MANIFEST.md`/`.json` (size, bytes, hash, approved original, proposed test path, five status flags all NO but produced), ENG test package `../../ENG_INTEGRATION_PACKAGE_BEASTS_v1.md`. Candidates stay candidates; approved assets are not replaced.

## Files (24 PNG, 8 per kind)
`beast_ph_0N/beast_ph_0N__battler_v2.png`, `__portrait_v2.png`, `__card_v2.png` (06's battler is the Scalewall pilot file, copied here for completeness).
| Beast | Battler (px) | Class (silhouette h) | Portrait | Card | Card habitat bg (PLACEHOLDER) |
|---|---|---|---|---|---|
| 01 Sprigdeer (A, no pass) | 317x376 | S 360 | 512x512 | 512x720 | forest |
| 02 Mudhorn (calm bison) | 539x436 | M 420 | same | same | forest |
| 03 Hoodfang | 323x436 | M 420 | | | forest |
| 04 Sailback (A + pass) | 533x376 | S 360 | | | river |
| 05 Sparkeel | 566x436 | M 420 | | | river |
| 06 Scalewall | 602x436 | M 420 | | | cave (procedural) |
| 07 Glimmerbat | 672x496 | L 480 | | | cave (procedural) |
| 08 Stinkbloom | 365x496 | L 480 | | | forest |
Class sizes follow the unchanged silhouette-height rule (spec §3.0). Several widths differ from the approved files (e.g. Sailback 533 vs 718), so anchors must be re-read per file.

## Import specification (PROPOSED until ENG accepts; asset_spec §1)
PNG 8-bit RGBA, straight alpha, lossless (`compress/mode=0`), `process/premult_alpha=false`, `mipmaps/generate=true` (battler, portrait, card); Beast faces right; battler origin at the ground anchor of the file (ART proposes the fractions in the pilot plan; per-Beast anchors to be listed after review). Battler and portrait carry transparent padding (8 px / 4 px); card has no transparency and no baked text or frame, subject in the top 512x520.
Suggested non-overwriting import path: `client/assets/_candidates/<beast_id>/` (ENG's choice); drop the `_v2` suffix only when a candidate is approved to replace the original.

## Checks (`batch1_battler_checks_v1.json`, `batch1_portrait_card_checks_v1.json`)
All 7 new battlers: one component, no stray islands, 8 px transparent border, silhouette height equals class height. Portraits: 512x512, 4 px transparent edge; portrait crops come from the full-resolution cut-out and are **downscaled** (0.52 to 0.77x), not upscaled. Eyeballed edges on light and dark are clean.
The magenta-tint edge counter reports hits for Sparkeel (1,710), Glimmerbat (2,156), Hoodfang (506) and Mudhorn (337); these are legitimate purple, violet and pink colours of the art plus Sparkeel's spark glow, checked by eye on dark and light backgrounds in the preview, not a key-colour leak. Sparkeel's thin spark tips still need an at-size look in game.

## Known limitations and open issues
- Concept-derived, procedural cut-outs: no hand repaint. Fine panel detail (Scalewall) and fur/leaf noise are generator noise.
- Card habitat backgrounds are placeholders (ART's proposed battle_bg concepts; cave is a procedural gradient) until the habitat backdrops exist.
- Portrait crops are my choice of "head and upper body": Sprigdeer's crop still includes the leaf tail; Scalewall's and Mudhorn's portraits cut through the body (soft-faded edge); Sailback's shows the sail and head. Needs your look.
- Mudhorn is class M by the unchanged rule but its body is smaller than the approved file's width (539 vs 582); Scalewall-vs-Mudhorn and Sailback-vs-Scalewall remain B-3 pairs.
- No Godot import was run (no Godot here); `validate:assets` not run on `client/` because nothing is placed there.
- Reproduce: `make_battlers.py`, `make_portraits_cards.py`, then `make_preview_sheet.py`.
