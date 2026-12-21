# Scale audit v6 — reconciling the reported sizes (ART, PROPOSED; H-ART-0070)

Answers the director's request to reconcile the physical Beast sizes before DES/ENG are asked for a scale decision. **Measurements only: the approved Beast proportions, base scale and battlefield spacing were not changed. 0 credits (65/250 used, 185 left).** Generator `make_v6_scale_audit.py`; every per-Beast row is in `scale_audit_tables_v6.md` and `scale_audit_v6.json`; overlap data in `overlap_audit_v6.json`.

> **UPDATE H-ART-0072 (director, 2026-12-21): the primary physical reference device is the Xiaomi Redmi 14C (8 GB RAM, 6.88 in, 1640 x 720 native).** Phone A (156 px/cm), the DES 6-inch phone (144.6 px/cm) and ENG's emulated phone (about 165 px/cm) were **assumptions, not measurements, and are not Redmi 14C values.** Every Redmi 14C figure in this audit (section 8 and `scale_audit_tables_v6.md`) is **NOMINAL, computed from the specification**; ENG must measure the real rendered pixel dimensions and density on the physical device (section 8.3). The same device is to be used for the physical readability and performance tests. VS-1 with three active Beasts per side stays the primary benchmark; 3x3 stays a separate future stress test. No scale, spacing or Beast proportion change is authorized.

## 0. Short answer
- **There was no arithmetic error, but the v5 report mixed configurations and reported rounded numbers.** The 0.87–1.14 cm (VS-1) and the "≈55 px" (3×3) belong to **different configurations**: VS-1 Back row vs 3×3 Back row. They are consistent with each other (see §3).
- **The real conflict is the mockup scale, not the art.** The v4/v5 mockups scale every Beast by **0.714 × native** (base 300 on a 420 base) times the row factor. DES's 1.5 cm check (vfx_review §6: "0.52 × 440 px at 1080p ≈ 1.6 cm") uses **1.0 × native** (base 420). At native scale the Back row is 1.2–1.6 cm on my phone A and 1.3–1.7 cm on DES's device; at the mockup scale it is 0.83–1.10 / 0.89–1.19 cm. So DES's arithmetic and the ART mockups were never using the same scale.
- Earlier cm values used the **whole image height including the 8 px transparent padding**; body (opaque) height is about 4 % smaller. This report uses body height.
- **Nothing here is measured on a device.** The phones are assumptions (§1).

## 1. Assumptions (explicit)
| Item | Value |
|---|---|
| Game viewport (project) | 1920×1080, stretch `canvas_items`, aspect `expand` (`client/project.godot`). On a 1080-px-tall screen the factor is 1080/1080 = 1.0 and the viewport widens, so **1 game px = 1 device px** on both phones below |
| **Redmi 14C (PRIMARY reference, director; nominal, not measured)** | 6.88 in, 1640×720, 20.5:9 → 260.3 ppi → 102.5 device px/cm; Godot stretch factor min(1640/1920, 720/1080) = **0.667**, viewport widens to about **2460×1080**, so **153.7 game px/cm** and a nominal screen of 16.0 × 7.02 cm. Section 8 |
| Phone A (earlier assumption, superseded as reference; **no real model**) | 6.5 in diagonal, 20:9, 2340×1080 px → 396.5 ppi → **156.1 px/cm**, screen 14.99 × 6.92 cm. Used in the v5 report (rounded to 156) |
| DES reference phone (vfx_review §6; earlier assumption, superseded as reference) | 6.0 in diagonal, 16:9, 1920×1080 → 367.2 ppi → **144.6 px/cm**, screen 13.28 × 7.47 cm |
| Conversion | cm = rendered px ÷ px/cm. Body height = opaque pixels; image height = whole battler image (+8 px padding each side) |
| Screenshots | desktop mockups 1920×1080 (= viewport), Android mockups 2340×1080 (= expanded viewport). Desktop cm is not reported: it depends on the monitor |
| Formula check | the per-Beast tables replicate the generators' formulas and were **checked against the actual `place()` calls: 0 mismatches in 6 configurations (84 Beast placements)**; v5 VS-1 scenes use `scaled()` directly |

## 2. Scale chain for each reported measurement
Rendered body height = body native px × scale; scale = (base × row factor ÷ 420) for the v5 class-scaled scenes. Examples (full tables for all 8 Beasts × 3 rows × 10 configurations in `scale_audit_tables_v6.md`):
| Beast (class) | Art px W×H (incl. pad) | Body H | Row | Multiplier (scale) | Rendered image H | Rendered body H | cm, phone A | cm, DES phone |
|---|---|---|---|---|---|---|---|---|
| **VS-1 Android, base 290 (the 0.87–1.14 cm figures)** | | | | | | | | |
| Sprigdeer (S) | 369×376 | 360 | Back 0.52 | 290×0.52/420 = 0.359 | 135 | 129 | 0.83 (image 0.86) | 0.89 |
| Mudhorn (M) | 582×436 | 420 | Back | 0.359 | 157 | 151 | 0.97 | 1.04 |
| Glimmerbat (L) | 693×496 | 480 | Back | 0.359 | 178 | 172 | 1.10 (image 1.14) | 1.19 |
| **3×3 Android stress, class-scaled (the "≈55 px")** | | | | | | | | |
| Sprigdeer (S) | 369×376 | 360 | Back | 0.123 | 46 | 44 | 0.28 | 0.31 |
| Mudhorn (M) | 582×436 | 420 | Back | 0.123 | 54 | 52 | 0.33 | 0.36 |
| Glimmerbat (L) | 693×496 | 480 | Back | 0.123 | 61 | 60 | 0.38 | 0.41 |
| **Same Beasts at native scale (base 420)** | | | | | | | | |
| Sprigdeer (S) | 369×376 | 360 | Back | 0.52 | 196 | 187 | 1.20 | 1.29 |
| Mudhorn (M) | 582×436 | 420 | Back | 0.52 | 227 | 218 | 1.40 | 1.51 |
| Glimmerbat (L) | 693×496 | 480 | Back | 0.52 | 258 | 250 | 1.60 | 1.73 |
Range per configuration (all 8 Beasts; body px / cm on phone A / cm on DES phone):
| Configuration | Front | Mid | Back |
|---|---|---|---|
| M1 VS-1 desktop 1920, v4 **as published** (flat heights, no class scale) | 193–232 px | 184–186 px | 149–151 px |
| M2 VS-1 Android 2340, v4 as published | 222–225 px / 1.42–1.44 cm | 177–179 / 1.13–1.15 | 144–145 / 0.92–0.93 cm |
| M3 3×3 desktop, v4 as published | 97–98 px | 77 px | 62–63 px |
| M4 3×3 Android, v4 as published | 80–81 px / 0.52 cm | 64–65 / 0.41–0.42 | 52 px / 0.33 cm |
| S1 VS-1 desktop v5 class-scaled (base 300) | 206–274 px | 165–219 px | 134–178 px |
| **S2 VS-1 Android v5 class-scaled (base 290)** | 199–265 px / 1.27–1.70 cm | 159–212 / 1.02–1.36 | **129–172 px / 0.83–1.10 cm** (v5 report: 0.87–1.14 = image height) |
| S3 3×3 desktop v5 stress | 83–112 px | 66–89 px | 53–72 px |
| **S4 3×3 Android v5 stress** | 69–93 px / 0.44–0.60 cm | 55–74 / 0.35–0.47 | **44–60 px / 0.28–0.38 cm** |
| L1 VS-1 Android, base 420 (native × row) | 288–384 px / 1.84–2.46 cm | 230–307 / 1.48–1.97 | **187–250 px / 1.20–1.60 cm** (DES phone 1.30–1.73) |
| L2 VS-1 Android, base 525 | 360–480 px | 288–384 px | 234–312 px / **1.50–2.00 cm** (DES phone 1.62–2.16) |
The published v4 mockup images (M1–M4) used the **same image height for every Beast in a row** (e.g. Back 156 px): they do not apply the S/M/L size classes. The v5 readability scenes do (S1–S4). Only M1 has width clamping (Sailback Front is clamped to 384 px wide; the generator's `maxw`).

## 3. Reconciling "55 px" with "0.87–1.14 cm"
They describe **different configurations**:
- **0.87–1.14 cm** = **VS-1** (one slot per row, 3 Beasts per side), Android, base 290, Back row, whole-image heights 135–178 px → body 0.83–1.10 cm.
- **"≈55 px"** = **3×3 stress** (three lanes per side), Android, Back row. Lane pitch shrinks the base to 105 (3×3 Android) from 290, so Back-row bodies are **44–60 px = 0.28–0.38 cm**. "About 55 px" was a rounded eyeball of that range (and of the published flat M4 value, 52 px); it should have been stated as 44–60 px. DES's "100–150 px" (formation_3x3_evaluation §12) refers to the older v3 mockup, which used a different scale.
- The ratio is internally consistent: 3×3 Android Back (≈52 px) ÷ VS-1 Android Back (≈145 px) = 0.36, the lane-density factor (105/290).
- Desktop figures are in pixels of a 1920×1080 canvas; no desktop cm is claimed.

## 4. Side-by-side (same Beasts, same background, 2340×1080 Android viewport, 50 % view)
`scale_compare_v6.png`: P1 VS-1 current mockup scale (base 290) · P2 3×3 stress · P3 VS-1 at native scale (base 420) · P4 VS-1 at base 525 (smallest Back-row body = 1.5 cm on phone A). Spacing is unchanged in P3 and P4, so they show crowding. `scale_backrow_true_size_v6.png`: the Back-row Sprigdeer (S), Mudhorn (M) and Glimmerbat (L) at 1:1 pixels in each configuration beside a 1.5 cm bar (234 px): view at 100 %; the physical size only holds on a screen of the assumed density.
**Base needed for a 1.5 cm Back-row body:** class S (360 px body) 525 on phone A / 486 on the DES phone; class M (420) 450 / 417; class L (480) 394 / 365. A single base cannot give every class 1.5 cm unless the smallest class is accepted below 1.5 cm or size classes are re-scaled (a DES/ART decision: size is identity, row is depth).

## 5. Wide-Beast overlap: artwork width, spacing, or composition?
Opaque native widths: Sailback 702, Glimmerbat 677, Scalewall 652, Mudhorn 566, Sparkeel 493, Sprigdeer 353, Stinkbloom 321, Hoodfang 305 px. Mockup column spacing (centre to centre): **Back–Mid 221 px (desktop) / 269 px (Android), Mid–Front 298 / 363, Front–Front across the centre 499 / 608.**
**Silhouette (alpha) overlap, % of the smaller Beast, desktop 1920, mockup columns and stagger** (`overlap_audit_v6.json`):
| Pair | base 300 (mockup) | base 420 (native) | base 525 |
|---|---|---|---|
| Sparkeel Mid / Scalewall Back (enemy side) | 0.4 | 24.1 | 33.6 |
| Sparkeel Back / Scalewall Mid (player side) | 3.0 | 30.9 | 44.2 |
| Hoodfang Mid / Scalewall Front | 0.0 | 13.4 | 50.1 |
| Glimmerbat Mid / Sailback Front | 3.5 | 11.5 | 16.0 |
| Sprigdeer Mid / Sailback Back | 0.0 | 8.4 | 19.2 |
Any two different Beasts in adjacent columns (56 pairs, bounding-box x overlap, conservative: ignores the vertical stagger): desktop base 300 → 20 pairs (Back–Mid) and 16 (Mid–Front) overlap; base 420 → 50 and 47; base 525 → 56 and 53. Android base 300 → 6 and 0; base 420 → 38 and 29. **Largest base with no pair overlapping at the current spacing: 231 (desktop), 282 (Android)**, i.e. every native-scale layout needs more room.
**Cause, by counterfactual (Sparkeel Mid / Scalewall Back at base 420):** widths 316 + 339 px → needed spacing 327 px; actual Back–Mid pitch 221 px → **106 px overlap**. If the Back–Mid pitch were the Mid–Front pitch (298 px) the overlap would be 30 px (**about 72 % of the overlap comes from the narrow pitch**); at base 300 instead it would be 13 px. So: the **slot spacing** (my mockup choice: Back–Mid pitch 26 % smaller than Mid–Front) dominates for this pair, **artwork width** accounts for the remaining 30 px, and **composition** sets the ceiling: per side, the available width is 800 px desktop (960 − 140 open centre − 20 margin) / 934 px Android (1170 − 140 − 96 safe), while a typical triple (mean widths) needs 712 px at base 300, **997 px at base 420** and 1,246 px at base 525, and the widest triple (Sailback, Glimmerbat, Scalewall) needs 953 / 1,334 / 1,667 px. So **at native scale no spacing fits a typical triple side by side in one horizontal line**: overlap or depth stagger is unavoidable, and the open centre (499 px between the Front columns, 280 px needed) leaves about 110 px per side that the mockup columns do not use.
These are options for DES/ENG, **not applied**: equalise the Back–Mid and Mid–Front pitch, move the Front columns about 100 px toward the centre, stagger rows more in depth, or accept a scale between 300 and 420.

## 6. Local refinements requested for Sprigdeer and Sparkeel (done, 0 credits)
Non-generative colour/value edits inside the existing alpha (silhouette, pixel sizes and proportions unchanged; `enhancement/roster/refine_local.py`; v1 cutouts kept as `enh_01.png`, `enh_05.png`, refined `enh_01_r1.png`, `enh_05_r1.png`; battler/portrait/card rebuilt with the same size classes and portrait boxes).
- **Sprigdeer:** coat value about 30 % darker with a small saturation lift (hue kept), plus a 5 px darker inner rim on leaves, coat and chest. Measured on background A at Back-row scale, four stage positions: rim colour difference (min ΔE) 29.2 → 34.0; share of rim pixels with lightness difference below 10 (worst position) **99 % → 56 %** (positions: 56 / 1 / 3 / 31 %). The ground varies in value across the stage, so the left edge stays the weakest.
- **Sparkeel:** accents thickened about 2–3 px at source resolution (about 1 px at Back size), gold and white-blue lifted but kept thin and restrained, body 8 % darker, soft cool glow inside the silhouette, a 4 px darker rim. At Back-row scale the 97th-percentile luminance rose from 0.86 to 0.97 and the median body luminance fell from 0.33 to 0.31. Viewed at Back size the accents are visibly more continuous; **not verified on a device**, and the grey-blue body still shares the ground's value band at some positions (edge ΔE min unchanged at about 50, lightness-gap share 47 → 49 %): the darker stage ground in the backdrop plan remains the real fix.
- Not touched: proportions, the other six Beasts, masks, the approved masters.

## 7. What I do NOT claim
No physical device was used; phone A and the DES phone are assumptions; desktop physical sizes are not claimed; the 1.5 cm target is DES's "about" figure and its exact reading (full-body height of the smallest Back-row Beast) is itself an assumption to confirm with DES. No scale or spacing recommendation is made here beyond listing options; that is the DES/ENG decision, to be made on these measurements.

## 8. Primary reference device: Xiaomi Redmi 14C (added H-ART-0072)
### 8.1 Nominal conversion (specification only; NOT measured)
| Item | Value | Basis |
|---|---|---|
| Panel | 6.88 in, 1640 × 720 px (20.5:9), 8 GB RAM | director's confirmation |
| Density | 260.3 ppi → 102.5 device px/cm | computed from diagonal and resolution; the real xdpi/ydpi and Android density setting are unknown |
| Godot stretch | project viewport 1920×1080, `canvas_items`, `expand`: factor = min(1640/1920, 720/1080) = **0.667** (height-limited) → game viewport about **2460×1080** | computed; **ENG to confirm on the device** (display-size/density settings, cutout and safe-area insets can change it) |
| Game px per cm | 102.5 ÷ 0.667 = **153.7 game px/cm** (screen height 7.02 cm = 1080 game px) | computed |
| Beast pixels on the device | each game px is 0.667 device px | the Beast textures are drawn at about 2/3 of the game-px sizes in this audit |
Because the physical screen height (7.02 cm) is close to the earlier assumption (6.92 cm), the cm figures hardly move (153.7 vs 156 px/cm), but **device pixel counts are small**: a 720-px-tall screen.
### 8.2 Nominal results on the Redmi 14C (body height; Beast artwork unchanged; ART mockup columns unchanged)
| Configuration | Row | Body, game px | Body, device px | Body, cm |
|---|---|---|---|---|
| **VS-1 current mockup scale (base 290)** | Front | 199–265 | 133–177 | 1.29–1.72 |
| | Mid | 159–212 | 106–141 | 1.03–1.38 |
| | Back | 129–172 | 86–115 | **0.84–1.12** |
| **VS-1 native scale (base 420)** | Front | 288–384 | 192–256 | 1.87–2.50 |
| | Mid | 230–307 | 154–205 | 1.50–2.00 |
| | Back | 187–250 | 125–166 | **1.22–1.62** |
| VS-1 base 525 | Back | 234–312 | 156–208 | **1.52–2.03** |
| 3×3 Android stress (separate, not approved) | Front | 69–93 | 46–62 | 0.45–0.60 |
| | Mid | 55–74 | 37–49 | 0.36–0.48 |
| | Back | 44–60 | **30–40** | 0.29–0.39 |
The 3×3 Back row would be only 30–40 physical pixels tall on this phone. Per-Beast rows (8 Beasts × 3 rows × 10 configurations, with Redmi 14C device px and cm columns) are in `scale_audit_tables_v6.md`.
**Other effects of the device (not yet quantified):** the Android mockups are 2340×1080 but the Redmi 14C viewport would be about 2460×1080, so fraction-based columns would spread about 5 % wider; the real layout width, safe-area insets and the notch position are unknown until measured.
### 8.3 What ENG must measure on the physical Redmi 14C (R-ART-017)
Record on the device, not by emulation: (1) model, Android/HyperOS version, Godot version, debug or release build, renderer; (2) the **Android display settings in force**: display size, font size, any resolution/density override (`adb shell wm size`, `adb shell wm density`), refresh rate; (3) **physical resolution and real density** (xdpi/ydpi from `dumpsys display` and from Godot `DisplayServer`), landscape window size, safe-area/cutout insets; (4) the **Godot viewport**: stretch mode and aspect as configured, the actual stretch factor, `get_visible_rect()` / root viewport size, content scale factor; (5) the **rendered pixel height** of each Beast per row on screen (from `adb exec-out screencap`), compared with the audit's device-px columns; (6) a physical ruler check of the on-screen Beast heights in cm; (7) the performance run (frame time, memory, thermal) **on the same device**, as in `documentation/runbooks/android_device_capture.md`. The earlier 144.6, 156 and 165 px/cm values must not be reused as Redmi 14C numbers.
