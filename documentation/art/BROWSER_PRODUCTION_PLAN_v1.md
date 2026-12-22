# Browser production plan v1 (ART, 2026-12-22, H-ART-0118)

Status: PROPOSED. Nothing in this file is approved art, an approved size or an approved placement. No credits were spent (153 left). Nothing in `client/` was changed.

## 0. Director decision recorded
The first playable prototype is **browser-based** (D-ART-070). Direction: flattened NPCs (N-B) preferred; stay within the existing 153 credits, no top-up; stage the spending, smallest representative proof first, approval before each further stage; investigate zero-credit card art; priority order habitats, region tiles, landmarks, NPCs, Warden, Tamer Center; coordinate Godot Web compatibility with ENG and tilemap/placements with DES; do not touch approved Beast art while the magenta-edge cleanup is proven first; label proposed sizes.

Not changed by this decision: Redmi 14C and Windows validation (ENG), the B-3 reader test, and "no VS-1 completion claim without an integrated playable build". A desktop Chromium run of a Web export is emulation only.

## 1. What already runs in a browser (read from the repo, not measured by ART)
- ENG has a "Web Preview" export preset (`client/export_presets.cfg`, output `build/web/index.html`), `client/web/shell.html`, runbooks `export_builds.md` and `web_preview.md`, and a bundled fallback font (D-ENG-044).
- `client/project.godot`: `textures/vram_compression/import_etc2_astc=true`, `default_texture_filter=1` (linear).
- The approved eight Beasts are integrated on desktop render only (ENG). The world scene is a placeholder box world (ENG). No world, NPC, landmark, card or backdrop art exists in production form.

## 2. Texture budget from the real files
Uncompressed in-memory size = width x height x 4 bytes; +33 % if mipmaps are generated. Compressed VRAM formats (ETC2/ASTC mobile, S3TC/BPTC desktop) are smaller, but whether a given browser/GPU gets compressed textures from a Godot Web export is **[VERIFY, ENG]**. Treat the numbers below as the worst case.

| Asset group (real files) | Files | Disk (PNG) | RAM uncompressed with mips |
|---|---|---|---|
| Approved Beasts, all 26 files (battler, portrait, card, 2 masks) | 26 | 11.0 MB | 38.4 MB (battlers 9.7, portraits 11.2, cards 15.7, masks 1.8) |
| One Beast on screen in battle (battler 4 sizes 337-718 px wide) | 1 | about 0.3 MB | about 1.2 MB |
| VFX textures | 11 | not measured here | 2.5 MB |
| Tier 0 forest backdrop 1920 x 1080 (produced, not placed) | 1 | 2.14 MB PNG | 11.1 MB |
| Same backdrop at 1280 x 720 | 1 | 1.15 MB PNG | 4.9 MB |

Planned sizes (all PROPOSED): 512 x 512 ground tile 1.4 MB; Tamer Center 512 x 384 1.05 MB; Cave Gate 384 x 256 0.52 MB; NPC frame 96 x 128 0.07 MB (one facing).
Reading: the Beast card files (512 x 720, 24 of them are 3 MB each in RAM) are the largest avoidable cost if all are loaded at once; they are used by the Collection and the expanded card, so load them on demand. Backdrops are the next largest item: load one habitat backdrop at a time and free it on exit.

Download size measured on the backdrop (Tier 0 forest, 1920 x 1080): PNG 2.14 MB; WebP lossless 1.62 MB; WebP lossy quality 90 0.13 MB (PSNR 43.6 dB), quality 80 0.07 MB (41.2 dB). The Beast battlers: PNG 2.17 MB, lossless WebP 1.50 MB (all eight). PSNR is a number, not a visual verdict; a lossy backdrop needs a visual check (painted gradients can band). Godot imports lossless/lossy from the file type, so shipping WebP for backdrops is a build-time choice for ENG **[VERIFY, ENG: Godot 4 Web import, PCK size, decode time]**.

## 3. Browser rules ART will follow (PROPOSED; ENG to confirm or correct)
1. RGBA PNG masters stay in the repo. Export format (PNG or WebP) is decided by ENG's import step, not by ART.
2. Backdrop master 1920 x 1080 is kept (validator requires it); ENG may import it downscaled. A 1280 x 720 export is an ENG option, cost 4.9 MB RAM against 11.1 MB.
3. One habitat backdrop resident at a time. Ground tiles are tiny; do not atlas by hand until ENG says how the tilemap reads them.
4. Mipmaps off for pixel-aligned UI and sprites; on only for the backdrop if it is scaled **[VERIFY]**.
5. Transparency: straight alpha with clean edges. The key-colour residue (KI-ART-014) matters most here (section 6).
6. Browser memory ceilings on low-end Android Chrome are **[VERIFY, ENG, device]**. ART has no measurement; no budget number is proposed beyond the table above.
7. Texture size limits: all planned textures are 1920 px or smaller, under common WebGL2 limits **[VERIFY]**.

## 4. Staged generation plan (flattened NPCs, N-B)
Rates: 1 credit per image is the only measured rate; yield per image is unmeasured, so every stage uses the retry factors 1.14 / 1.43 / 1.86 (min / expected / max, assumptions from the forest-proof quote). **Each stage needs your approval before any credit is spent. Nothing below is approved.**

| Stage | Contents | Images | Credits (min / expected / max) | Cumulative |
|---|---|---|---|---|
| G1 smallest proof | forest ground tile, path tile, tree A, Tamer Center exterior, Warden sprite (1 facing) | 5 | 6 / 8 / 10 | 6 / 8 / 10 |
| G2 forest complete | tree B, bush, rock, log, Scout sprite | 5 | 6 / 8 / 10 | 12 / 16 / 20 |
| G3 hub and gate | plaza tile, 2 props, Cave Gate closed and open | 5 | 6 / 8 / 10 | 18 / 24 / 30 |
| G4 river | water, bank/shallows, reeds, rock, footbridge, Eel Pool, Angler sprite | 7 | 8 / 10 / 13 | 26 / 34 / 43 |
| G5 cave | floor, wall edge, stalagmites, crystals, Glimmer Hollow, Prospector sprite | 6 | 7 / 9 / 12 | 33 / 43 / 55 |
| G6 backdrops | river and cave backdrops (forest exists); 0 credits where an existing concept can be used | 1 to 2 | 2 / 3 / 4 | 35 / 46 / 59 |
| G7 Warden portrait | one portrait (approved) | 1 | 2 / 2 / 2 | 37 / 48 / 61 |
| G8 player Tamer layers (optional) | layered player | n/a | 30 / 39 / 48 | 67 / 87 / 109 |

Honest reading: this is a **minimum representative volume**, not the v2 scope. The v2 estimate (140 / 193 / 246) assumed far more decor variety, extra facings, VFX recipes and UI art. The plan above fits 153 with room (expected 48 to 87 used), but one tile family and one or two props per habitat is thin, and the player model is the largest single item. Extra facings (NPC 3 facings costs about 15 / 19 / 24 instead of 6 / 8 / 10 per full NPC set), extra decor and VFX recipes are separate optional stages that you can approve if credits remain. Gaps are not hidden: card art costs 0 here (section 5), UI art is procedural, VFX reuse the 11 existing textures.
Remaining after G1 to G7 (expected): about 105 credits; after G8: about 66.

G1 is the first approval request: **5 images, expected 8 credits, hard cap 10, then stop.** If you approve, I generate only those five and report yield per image (which replaces the assumed retry factors in every later stage).

Dependencies that gate stages: Tamer Center placement and the roof taper (D-DES-062 rules exist; DES approval of the footprint DEP-06), the PS-3 tile layout (director), the ENG tile/NPC frame convention (R-ART-037), and the Beast-consistency and 112 px readability checks, which remain pending device validation.

## 5. Zero-credit card art (proof for DES, 0 credits)
Method: each card window is built from the **approved Beast portrait** (cropped, not redrawn) + an element colour wash (existing element accents) + one or two **existing VFX textures** tinted in the element colour and chosen by card category (slash, shield, glow, streak, burst). The three cards of a Beast use different crops (head, body/mid, flipped mid) so they read as three cards.
Files: `documentation/art/concepts/card_art_zero_credit/` (`make_card_art_proof.py`, `card_art_proof_representative_v1.png`, `card_art_contact_sheet_24_v1.png`, `card_art_proof_metrics_v1.json`). Art window 512 x 288 is a PROPOSED size.
Findings, honestly:
- Works: elemental identity (wash and motif colour), Beast identity (the approved portrait), 24 cards covered at 0 credits.
- Weak: cards of the same Beast share one image, so differences are crop and motif; the flower Stinkbloom (08) has no face to crop, so its three cards differ only by position and flip; Basic Attack has no Beast and reads as a plain motif; some crops of Sparkeel and Scalewall (body parts) are close-ups of ambiguous anatomy, and the pairwise difference between cards of one Beast ranges 33.2 to 90.8 (mean absolute grey difference; no threshold adopted).
- Resting cards show no Beast art (DES ruling), so this affects the expanded card and the Collection only.
- Not done: UI frame, text, glyphs on the card, device legibility check. DES approval of the look is required before producing all 24 as final files (R-ART-040). Alternative if DES declines: generate card art (24 / 36 / 48 credits). G1 to G8 (67 / 87 / 109) plus generated card art gives 91 / 123 / 157, which exceeds 153 only at the maximum.

## 6. Stray magenta edge pixels: cleanup proof (no approved file modified)
Files: `documentation/art/audit/cleanup_proof/` (script, two metric files, two sheets). Cleaned copies are not written to the repo.
- Rule A (alpha 24 or lower and near #FF00FF -> colour of the nearest solid pixel, alpha untouched): 2,467 pixels rewritten over 16 files (the 435 earlier count was the strict key-colour test; this rule also takes near-key pixels), no alpha changed, max visible change at full size 9.8 of 255 on white, dark, forest and sand mattes, max change after mip simulation 41.5 of 255 on single pixels at mip 1.
- Rule B (all partial-alpha pixels within 2 px of transparent take the nearest solid colour): 77,087 pixels, max full-size change 104 of 255. This is a visible edge change and is **not recommended**.
- Reading: the edge fringe is a faint magenta halo at the silhouette (sheets show it on a dark matte). Rule A is invisible at 1x, and removes it at the pixels that matter after mip generation. The mip model is a straight-alpha box filter, an assumption ENG must confirm for Godot Web.
- Recommendation (PROPOSED, needs director approval): apply Rule A only if ENG confirms mipmaps or scaling are used on Beast textures; otherwise leave the files alone. Either way a change would be a new version of 16 approved files, which is your call; the proof modifies nothing.

## 7. Coordination requests
- R-ART-039 (ENG): Godot Web compatibility of the asset set: texture sizes, compressed VRAM in browsers, mipmaps and premultiplied alpha, transparency, loading strategy (per-habitat), memory, backdrop format (PNG or WebP), NPC frame convention, validator rules, and the open R-ART-037/038.
- R-ART-040 (DES): approve or reject the card-art look (section 5); adopt or amend the tile layout PS-3 and the landmark placements (Tamer Center footprint and roof taper) that the stage plan depends on; confirm who authors the obstacle map.

## 8. Not done
No generation; no production asset; no change to approved Beast files; no world, NPC, card or backdrop integrated; no browser run; no device validation; VS-1 not complete. Credits: 0 spent, 153 left.

## 9. Decision requested
Approve or change G1 (5 images, expected 8 credits, cap 10). Decide the cleanup (Rule A conditional on ENG's answer). DES answers R-ART-040 before card art is produced.

## 10. Addendum after merging DES D-DES-064 and ENG D-ENG-063 (same day)
- DES: PS-3 layout is now DIRECTOR-APPROVED, conditional (not implementation-final until ENG confirms collision, eligibility, tap-to-walk paths, region data size). The five invariants in `browser_first_rulings.md` section 1 bind the habitat art. Tamer Center roof stays off lanes x47-49.
- DES BR-31 (ENG to confirm): first interactive load under 30 MB transferred; heavier assets (eight Beast battlers, VFX) may load after the world appears but before the first battle. ENG measured the current export at wasm 32 MB + pck 15 MB (about 24 MB gzip) before any world art. Reading: **the 30 MB figure is already close to spent by the engine alone**, so the world art in section 4 must stay small and lazy: ART proposes first-load world art under about 3 MB (PNG, lossy WebP for backdrops where ENG allows) and everything else loaded per habitat. This is a PROPOSED ART limit, not ENG's number; ENG answers R-ENG-027 / R-ART-039.
- ENG R-ENG-027 asks ART for browser limits: answered by sections 2, 3 and this addendum; ENG's compressed-VRAM and mipmap answers decide the cleanup (section 6).
- Not changed: stage plan, credits, card-art proof, cleanup proof. Still no generation.
