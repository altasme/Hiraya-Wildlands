# ART payload size reduction — before/after report v1 (H-ART-0205, D-ART-135)

Branch `claude/art-payload-opt` (NOT merged; awaiting director). 0 credits. Free tool: `pyoxipng` (oxipng, zopfli 8 iterations), run locally from a scratch script (no tooling added to the repo).

## What was done
Lossless PNG re-encoding only, on all 191 tracked PNGs under `client/assets/`: oxipng level 6 + zopfli, safe metadata strip. **Disabled**: bit-depth, colour-type, palette and greyscale reduction, alpha optimisation (transparent-pixel RGB kept bit-exact, so no filtering/mipmap change), interlace change, 16-bit scaling. No trimming, no dimension, margin, pivot, anchor, atlas or `.import` change. No asset removed.

## Verification of "no visible change"
- All 191 files: decoded pixel data, mode and size compared with the version in `HEAD`: **191/191 byte-identical pixels, 0 mismatches** (stronger than visual identity).
- Captures plaza (45,53), west lane (18,46), cave gate (47,28), 1920×1080, same command on `origin/main` and on this branch: gate **0 differing pixels**; plaza and lane differ only inside the Tamer's idle sprite box (916,345)–(1004,549), which also differs between two runs of unmodified `main` (idle animation follows wall-clock), so it is not a regression; **0 differing pixels outside that box**.
- Client GdUnit suite 264 cases, 0 failures; `tools/art_capture.sh check` OK (148 files, 0 errors, 8 pre-existing warnings).

## Measurements (same machine, same Godot 4.8 `--export-pack "Web Preview"`, `gzip -9` of the pack)
| | before (`origin/main`) | after | saved |
|---|---|---|---|
| Total ART PNG bytes (191 files) | 35,253,965 | 32,933,220 | 2,320,745 (6.6 %) |
| Exported `world.pck` (Web Preview preset) | 28,486,608 | 26,878,596 | 1,608,012 (5.6 %) |
| `gzip -9` of that pack | 27,420,366 | 26,078,628 | 1,341,738 (4.9 %) |

The `.pck` and gzip numbers are the whole pack for this preset, so the saving is attributable to this work alone (nothing else changed between the two exports). The pack is not the web download: **ENG must verify with the real web export (wasm + pck, brotli/gzip as served)**. Against the 30 MB web budget (KI-ENG-069, 33.2 MB gzip before town art) this change gives about 1.3 MB, which is **not enough on its own**.

## Ten largest assets (bytes)
| asset | before | after | saved |
|---|---|---|---|
| `environments/battle_bg__hab_forest_v0.png` | 2,140,583 | 2,003,218 | 137,365 |
| `brand/hiraya__logo_v1.png` | 1,785,191 | 1,684,391 | 100,800 |
| `world/town/town_tamer_center__base_graded.png` | 1,588,614 | 1,531,636 | 56,978 |
| `brand/hiraya__logo_cutout_v1.png` | 1,568,651 | 1,480,818 | 87,833 |
| `world/town/ground/town_ground__grass_a.png` | 1,203,894 | 1,138,902 | 64,992 |
| `world/placeholder/world_ph__overlay_atlas.png` | 1,127,026 | 1,071,521 | 55,505 |
| `world/town/ground/town_ground__grass_b.png` | 936,873 | 871,237 | 65,636 |
| `beasts/beast_ph_06/beast_ph_06__card.png` | 783,736 | 743,476 | 40,260 |
| `beasts/beast_ph_04/beast_ph_04__card.png` | 779,334 | 739,172 | 40,162 |
| `beasts/beast_ph_03/beast_ph_03__card.png` | 777,350 | 734,482 | 42,868 |

## Reference audit (unused assets)
Static search by file name and stem across tracked `client/` (src, scenes, data, json), `server/`, `tools/`, `data/`, `.github/`, `project.godot`, and ART docs. Of 191 PNGs only 6 have no reference in code or data: `assets/_pipeline/placeholder_kit/world/hab_{forest,cave,river}/*__ground_{a,b}.png` (73,155 bytes in total; mentioned only in docs). **Nothing was deleted**: the saving is negligible and dynamic/runtime references (path built at run time) cannot be ruled out by a static search alone.

## Findings for ENG (not changed, shared config)
1. `client/export_presets.cfg` excludes `assets/_candidates/*` but **not** `assets/_pipeline/*`. `_pipeline` is 136 tracked files (about 1.7 MB on disk, 872 KB of PNG) with no reference in `src/`, `scenes/`, `data/` or `tools/`; it is currently exported. Adding `assets/_pipeline/*` to each preset's `exclude_filter` is an ENG decision; if wanted, I measured nothing for it yet.
2. Remaining big-ticket candidates are not lossless PNG work: the two brand logos (3.3 MB of PNG), `battle_bg__hab_forest_v0.png` (2.0 MB), and the import settings (VRAM/lossless/lossy compression, ENG-owned). Colour-type/palette reduction would shrink more but I did not do it under the "no palette change" condition; I can measure it only on request.

## Not done / limits
- No web build or browser load time measured (ENG). No Android size measured.
- Savings are per-file small (largest 137 kB); ENG-owned import settings are the larger lever.
- Cheap to revert: `git revert` the single commit.
