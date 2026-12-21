# Battlefield production plan (ART, v0.1, PROPOSED; H-ART-0060)

Status: **background A is approved as the visual direction only** (director). This plan is the pre-production submission: nothing here is final art, the mockups are not final UI, and the 3×3 layout is a proposed formation concept, not a combat rule (active 3, party 6, NPC cap 3 unchanged; formation framework approved in principle, future stages not approved for implementation). **No credits were spent for this submission** (55 of 250 used, 195 left; the 6-credit approval for concepts is closed with 3 used).

> **UPDATE H-ART-0073 (director, VS-1 formation decision):** the approved VS-1 production target is **3 positions per side (Front/Mid/Back), 1 Beast each, 3 active per side; formation chosen before combat and locked once combat starts; no mid-battle repositioning.** The 3x3 layouts and mockups in this plan (P2) are a **future stress test only**; P1 is the primary VS-1 visual reference subject to validation; P3/P4 are diagnostics, not production layouts. Nothing in this plan changes Beast proportions, spacing, scale or dimensions. See `vs1_formation_art_direction.md`.

## 1. Final battlefield composition (slot-count-agnostic)
Reference images: `documentation/art/ui/ui_battlefield_zones_v4.png` (zones), `ui_battle_vs1_v4.png`, `ui_battle_vs1_android_v4.png` (VS-1, 3 active per side), `ui_battle_3x3_desktop_v4.png`, `ui_battle_3x3_android_v4.png` (3×3 ceiling).
| Zone (1080 px canvas) | Height band | Content | Rules for the painted art |
|---|---|---|---|
| HUD | 0-110 px | turn-order strip, round, pause (UI layer) | background behind it stays dark/quiet |
| Background | 110-430 px (to about 40 %) | far forest in mist, framing trunks, 2 pylons per side | lowest contrast and detail; teal accents only on the pylons and in the mist; nothing sharper than the Beasts |
| Stage (ground plane) | 430-910 px (40-84 %) | battlers, plates, effects | open, calm, evenly lit; no props, rocks or bright spots inside the stage; gentle value variation only; **horizon at about 37-40 % of height** (concept A has it near 45 %, which is why 3 lanes are tight) |
| Open centre | middle 280 px of the width | effect travel lane | lightest, emptiest part; a faint worn circle is allowed (concept A has one) |
| Dock | 910-1080 px | cards, actions (UI layer) | not part of the stage; foreground vignette may slip under it |
Depth read: foreground (bottom corner foliage vignette, very dark, out of the stage), middle ground (the stage), background (trees, mist, pylons). Pylons and trunks sit only in the outer 20 % of the width, so neither the VS-1 nor the 3×3 formation covers them.
**Why it works for both layouts:** the stage is a wide band, not a set of drawn cells. VS-1 uses one lane at the bottom of the band with large Beasts; the 3×3 ceiling uses three lanes with smaller Beasts. Cell footprints are drawn by the client (procedural, tintable), never painted into the backdrop.
**Stage scale rule (PROPOSED, presentation only):** row scale stays 0.8 / 0.64 / 0.52 (depth only); a **lane-density factor** multiplies it: 1 lane = 1.0, 3 lanes about 0.33 (front Beast ~100 px at 1080 p in the mockup). This keeps plates and sprites from overlapping.

## 2. Asset breakdown and dimensions
Naming follows the validator (`<owner>__<kind>.png`, RGBA 8-bit, ≤ 2048 px per side, 4 px transparent padding where it applies, `.import` mipmaps off for backgrounds, `_licenses.md` row each). Habitat id for VS-1 forest: `bg_forest`.
| # | Asset | Size | Alpha | Notes |
|---|---|---|---|---|
| 1 | `bg_forest__far.png` sky, far trees, mist | 2048×720 (stretched to the width) | no | low detail; may be a soft upscale |
| 2 | `bg_forest__frame_left.png` trunk, canopy, pylon | 1024×1024 | yes | outer 20 % of the left edge |
| 3 | `bg_forest__frame_right.png` mirror composition (not a flip: different tree/pylon) | 1024×1024 | yes | |
| 4 | `bg_forest__ground.png` ground plane with horizon | 2048×1024 | no | stage band sits on this; tileable at the sides is NOT required, stretch to the width |
| 5 | `bg_forest__fore.png` foreground foliage vignette | 2048×384 | yes | dark, bottom corners only, under the dock |
| 6 | `stage__shadow.png` soft ground shadow | 256×96 | yes | white-ish alpha, tinted by the client; one asset serves all Beasts, fliers use it smaller (anchor spec) |
| 7 | optional `stage__footprint.png` | 256×96 | yes | only if ENG does not draw cells procedurally; default: procedural |
Android uses the same files (no separate set). The layers cover 16:9 and 20:9 (2340×1080): `ground` and `far` stretch to the width; frames are anchored to the left and right safe edges (96 px inset). Total about 5.5 MB PNG; if memory matters ENG may import `far`/`ground` at half size.
Other VS-1 habitats (river/lake, cave per `data/habitats`) are **not** included: each needs its own set, same layer structure, after the forest is approved.
Not produced: no final asset is built before approval of this plan.

## 3. Desktop and Android considerations
- Safe area Android: 96 px left/right, 36 px bottom; HUD and dock stay inside; the stage reads edge to edge. Android mockup: stage band at 40-82 %, dock 190 px, controls ≥ 86-110 px tall.
- **Legibility is the main risk (not tested on a device):** a Beast of ~100 px at 1080 p is about 0.9 cm on a 6.5-inch phone, below DES's 1.5 cm minimum for the back row (vfx_review §6). So the 3×3 ceiling on a phone needs zoom, a reduced visible set or tap-to-inspect; VS-1 (Beasts 160-240 px) is fine on paper. ENG/DES must decide after the Android test.
- Turn-order strip (DES §12): desktop 8 chips of 18 with "<" ">" and a "+N" count, the acting unit larger and gold-ringed; Android 5 chips (larger) with the same overflow. Proposed: a tap on the strip opens the full order as a sheet; chips never carry text smaller than 20 px on Android; Slow position must equal the engine's order. Not tested with real users.
- HP plates: 1-row plate under the feet in the grid (element icon, HP bar, up to 2 status icons with the server's turns); larger 2-row plate above the head in VS-1 (name, bar, status icons). Plates never sit under a sprite; the layout reserves the band (feet + 8 px). More than 2 statuses: overflow chip "+n" and the detail panel (not yet drawn).
- Row labels FRONT / MID / BACK are always visible above each column; the default target uses gold corner brackets and a "DEFAULT TARGET" tag on the centre side (never size or HP).
- Performance: backdrop = 4 sprites + 1 alpha overlay; no particles, shaders or lights from ART. Measurements on Windows/Android are ENG's open item (KI-ENG-029).
- Godot: layers as `Sprite2D`/`TextureRect` in a back `CanvasLayer`; effects and plates in front; set mipmaps off, filter linear.

## 4. Production estimate (PROPOSED, unverified)
| Item | Credits (1 per image) | ART effort |
|---|---|---|
| Layers 1-5 generated from concept A (reference image + prompt), 1 per layer | 5 | 1 session |
| Retries/reworks (alpha frames and horizon placement are the likely failures) | 3 | |
| Cleanup (alpha, seams, horizon, value check on stage band), shadow texture (procedural, 0 credits), import checks, licenses | 0 | 1 session |
| **Request** | **8 credits (hard cap)**, leaving 187 | about 2 sessions |
Credit cost per image is the verified 1 (API, 1280×720; larger sizes untested and might cost more or be limited; the first job will verify the maximum size). Credits are NOT approved for this; approval is requested below.

## 5. Dependencies and open items
| # | Dependency | Owner |
|---|---|---|
| 1 | Director approves this plan and the 8-credit cap | director |
| 2 | Q-F1: formation decision for the 3×3 ceiling (position/targeting rules, turn strip for 18 units) | DES, director |
| 3 | ENG confirms layered backdrop import, stage anchors from data, shadow/cell drawing, the 2048 px limit | ENG |
| 4 | Android legibility test of plates, strip and Beast size | ENG, DES |
| 5 | Other habitats (river, cave) after the forest | director |
| 6 | Status-icon PNGs (7 × 64 px) only after the corrected VFX prototype is reviewed | ART, after review |
| 7 | Clean logo cutout needs the original layered/transparent file | director |

## 6. DES feedback on the 3×3 mockups: status
| DES finding | Treatment in v4 | Status |
|---|---|---|
| Plates must carry status icons and turns | one-row plate with up to 2 icons + number (grid); 2-row plate (VS-1) | mockup only; small-icon legibility untested |
| Sprites must not overlap plates | plates sit under the feet in a reserved band; Beasts shrink with lane density | done in mockup |
| Front/Mid/Back labels | pills above every column | done |
| Default target indicator | gold brackets + "DEFAULT TARGET" tag | done |
| Turn-order strip readability and scrolling | window + arrows + "+N" + larger acting chip + tap-for-sheet proposal | proposal; real-use legibility untested |
| Not a rule | every image carries "PROPOSED ... not a rule"; no targeting/movement/AP defined | kept |
