# VS-1 battlefield scale: DES review of the ART scale audit (H-ART-0070) and requirements

Owner: DES. Date: 2026-12-21. Input: `documentation/art/readability/scale_audit_v6.md`, ENG's emulated phone screenshots (`documentation/review/vfx_android/`), `vfx_review.md` §6.
**Scope: VS-1 only (3 slots per side, Front/Mid/Back, 1 per row). No combat rule, card cost or party limit is changed.** Presentation requirements are PROPOSED. Part A = design requirements (DES authority: what the player must be able to read). Part B = implementation recommendations (ENG/ART decide how). No physical device was used: every centimetre figure below is computed from assumed phones (A: 6.5 in 20:9, 156 px/cm; reference: 6.0 in 16:9, 144.6 px/cm) and is **not** a measurement. **The director has since named the Redmi 14C as the primary physical reference device: see "Reference device" below; those older phones are superseded hypotheticals.**

## Reference device (director confirmation, 2026-12-21; D-DES-034)
**Primary physical reference device: Xiaomi Redmi 14C, 8 GB RAM, 6.88 in display, native 1640 × 720.** All Android readability and performance checks use this one device. The earlier reference phones (6.0 in 16:9 at 144.6 px/cm, 6.5 in 20:9 at 156 px/cm, the "165 px/cm" figure) were ART/DES **assumptions**, are **not** Redmi 14C values and are superseded as references; they stay in the audit only as labelled hypotheticals.
Benchmarks: **VS-1 (3 active Beasts, 3 slots per side) is the primary benchmark. The 3×3 layout is a separate future stress test on the same device**, never mixed into VS-1 results (D-DES-031).
**No scale, spacing or Beast proportion change is authorized yet** (director). This document defines requirements only; ENG validates feasibility; ART then proposes layouts.

### R1. Geometry from the nominal specs (CALCULATED, NOT MEASURED)
Arithmetic from the three given numbers; ENG replaces every row with a measured value.
| Item | Calculated | Basis |
|---|---|---|
| Panel density | about 260 ppi (about 102.5 px/cm) | diagonal 1791 px ÷ 6.88 in |
| Panel size | about 16.0 × 7.0 cm | 1640 and 720 px ÷ 102.5 |
| Godot stretch (project: 1920 × 1080, `canvas_items`, aspect `expand`) | factor 720/1080 = 0.667; visible viewport about 2460 × 1080 game px | `client/project.godot`; to be read from the running build |
| Game px per cm | about 153.7 (1 game px = 0.667 device px) | 102.5 ÷ 0.667 |
| 1.5 cm / 1.2 cm | about 231 / 185 game px | |
| Smallest class (S, 360 px body) at native × row factor, k = 1.0 | Back 187 px ≈ 1.22 cm · Mid 230 px ≈ 1.50 cm · Front 288 px ≈ 1.87 cm | M and L: Back 1.42 / 1.62 cm |
| Width available per side (ART formula: half viewport − 140 open centre − 96 safe margin) | about 994 px, against about 997 px for a typical triple at base 420 | depends on the real cut-out and safe area |
Read as: if the nominal specs hold, the Redmi 14C is similar to the old "phone A" for height (the 0.667 stretch and 102.5 px/cm nearly cancel) and wider (2460 vs 2340 game px), so a typical triple at k = 1.0 would just fit. **This is arithmetic, not evidence.** Android display-size and font settings, the reported density, the cut-out and gesture insets can all change it.
### R2. Requirements restated for the Redmi 14C (PROPOSED; thresholds unchanged from A1–A5)
1. The A1 floors (Back 1.2 cm hard / 1.5 cm target; Mid 1.5 / 1.85; Front 1.85 / 2.3) are judged on the **physical Redmi 14C**, by ruler on the screen, never by the calculation above.
2. Status icon at least 3.8 mm, text and turn digit at least 1.9 mm em (12 sp equivalent), inspect tap target at least 7.6 mm, **in physical millimetres on this device**. The dp values only convert correctly when the reported density is known; if the device reports a density other than its physical one, the dp figures and the millimetres disagree and **the millimetres win** (ENG adjusts `UiScale`, not the requirement).
3. Minimum open centre (answer to R-ART-016): at least **280 game px** (ART's figure for damage numbers, the target marker and capture effects), PROPOSED, to be confirmed on the device with the capture and AoE cues running.
4. Row factors **0.8 / 0.64 / 0.52 stay as approved** (depth cue only, no role). No change authorized.
5. The S class may not fall below the hard floor; it may fall short of the 1.5 cm target.
6. Overlap policy and tap-area rules: A3 unchanged.
### R3. Measurement record ENG must fill on the physical Redmi 14C
| Field | Source |
|---|---|
| Model string, Android version, Xiaomi OS version, build date | device settings / `adb shell getprop` |
| Display settings in force: resolution setting, display size, font size, any "full-screen / cut-out" setting, refresh rate | Settings; record all as found, change nothing silently |
| Physical pixels and the real density | `DisplayMetrics` (`widthPixels`, `heightPixels`, `densityDpi`, `xdpi`, `ydpi`), `adb shell wm size`, `wm density` |
| Cut-out and safe-area insets in landscape | Godot `DisplayServer.get_display_safe_area()` and cut-out rects |
| Landscape viewport | `get_viewport().get_visible_rect()`, `content_scale_factor`, stretch mode, aspect, scale mode as running |
| Rendered size of a 1.5 cm reference bar | photo of the screen with a physical ruler; the **only** px/cm that counts |
| Rendered body height of the smallest Back, Mid and Front Beast | same ruler method, screenshots + photo |
| Status icon, text, turn digit and tap target sizes in mm | ruler |
| Reader test (3 people, 50 cm, name species/element/status and turns) | pass/fail per item, tester roles |
| Performance: average and p95 frame time, draw calls, memory, temperature/throttling over 5 min, three cold starts | the runbook `documentation/runbooks/android_device_capture.md`, same device |
Configurations run: **VS-1 (3 active) first and as the benchmark; the 3×3 stress later and reported separately.** One device for both readability and performance.

## 0. Reconciliation (what the audit changed in DES's picture)
- DES's earlier "0.52 × 440 px ≈ 1.6 cm" assumed **native (1.0×) art scale**. ART's v4/v5 mockups used **0.714× native** (base 300/290 on 420), hence 0.83–1.10 cm. The two never used the same scale: the mockup scale, not the art, broke the 1.5 cm figure. DES's "100–150 px" in `formation_3x3_evaluation.md` §12 referred to the older v3 mockup; the 3×3 stress values (44–60 px, 0.28–0.38 cm) are a different configuration (3 lanes), not VS-1.
- ENG's emulated phone screenshots show a second squeeze: with UI at dp sizes the art shrinks to about 0.4–0.6 of desktop. In `EMULATED_phone_03` the Back-row Beast is about 95 px tall, roughly 0.6 cm on phone A: **below any floor below**.
- The audit is honest about its limits (assumed phones, no device); DES accepts its measurements as the working numbers, to be confirmed on a device.

## Part A: design requirements (PROPOSED)
### A1. Minimum Beast size (question 1)
Measured as **opaque body height on the reference phone, landscape**, for the smallest size class (S, 360 px body at native):
| Position | Hard floor (fail below) | Target | Notes |
|---|---|---|---|
| Back (×0.52) | **1.2 cm** (native × row factor, k = 1.0) | **1.5 cm** (k ≈ 1.25) | the 1.5 cm "about" figure of `vfx_review.md` §6 stays the target |
| Mid (×0.64) | 1.5 cm | 1.85 cm | follows the row ratio 0.64/0.52 |
| Front (×0.8) | 1.85 cm | 2.3 cm | follows 0.8/0.52 |
The floor exists so a reader can name the species, read the element cue and see the HP bar at arm's length within about 1 s. **Both numbers are unvalidated assumptions**; a reader test on a real phone (3 testers, species and element named from 50 cm) confirms or moves them. Below the hard floor the VS-1 phone build fails this requirement.
### A2. Same target for every size class? (question 2)
**No equalisation; yes to a common floor.** Size class is identity (S 360 / M 420 / L 480 body px) and must stay (a Stinkbloom is bigger than a Sprigdeer). The floor applies to **every** Beast, so it is set by the smallest class: S at the Back row defines k. Larger classes then exceed it (M 1.4, L 1.6 cm at k = 1.0). The row factor stays a depth cue only and never encodes strength, rarity or role (CA: free formation, no row roles).
### A3. Overlap and depth staggering (question 3)
Staggering (Back higher on screen and drawn behind, Front lower and in front) is **acceptable and recommended** as the depth cue, under these requirements:
1. At most **25 % of the smaller Beast's silhouette** is hidden by another Beast (ART's alpha-overlap metric). Larger only with DES review of that pair.
2. A Beast's **head and its element/identity feature** stay visible.
3. **HP bar, row label and status chip are never covered** by any sprite.
4. Draw order always **Front over Mid over Back**; the stagger shows depth only and must not imply extra slots or a different target order (Front → Mid → Back, CA).
5. Each Beast keeps a **tap area of at least 48 dp** that no nearer Beast covers; if geometry makes that impossible, selection must be possible from a list (party panel or target list).
6. Width counts against requirement 1, not against scale: wide Beasts (Sailback 702 px, Glimmerbat 677, Scalewall 652) may not be shrunk below the floor to avoid overlap.
### A4. Three active Beasts with the enhanced art (question 4)
- **Targeting is mostly not tap-limited in VS-1.** The default target is automatic by row priority (CA); a tap is needed only for bypass (`any`), allies, capture target and inspection. So readability, not tap precision, is the main risk.
- **Desktop 1920:** feasible. Per-side width about 800 px (up to about 900 after using the unused centre gap); a typical triple at native needs 997 px, so about 10–25 % overlap or stagger, inside A3.
- **Phone (2340 wide, 934 px per side):** feasible at **k = 1.0** (typical triple 997 px, about 7 % short, resolved by stagger). **Not feasible at the 1.5 cm target (k ≈ 1.25)**: a typical triple needs about 1,246 px (33 % short), beyond A3, and the widest triple about 1,667 px. So on phones the **target 1.5 cm is out of reach for VS-1 unless the player scene allows more overlap or a larger stage area**; the hard floor 1.2 cm is the achievable line. DES position: accept 1.2–1.5 cm on phones, require the floor, treat 1.5 cm as a goal.
- The enhanced art is not the problem; **UI space and spacing are**. The emulated screens fail the floor today (Back ≈ 0.6 cm).
### A5. Per-Beast information on a phone (design hierarchy)
Always visible: row label, name, HP bar, default-target marker, status chip (count, or the strip for the acting and targeted Beast, A-VFX §9.3). AP numbers: the acting Beast only. Everything else (all statuses with turns, AP, level) in the inspection panel. This is a design choice about what the player needs at a glance; it removes no information.
### A6. Constraints that stay separate for the future 3×3 (question 5)
Stage 1 (2 per row) and Stage 2 (3 per row) are **future proposals (D-DES-031)**. Keep these separate and do not inherit VS-1 numbers:
1. The A1 floors are **VS-1 values**. At 3 lanes ART's stress measurement gives 0.28–0.38 cm Back (0.44–0.60 Front); that cannot meet any floor on a phone, so Stage 2 needs its own scale and layout decision validated on a device (or a larger-screen-only presentation); DES neither accepts nor rejects those sizes now.
2. Overlap limit (A3.1), tap-area rule (A3.5) and the information hierarchy (A5) apply to every stage, but their thresholds are re-derived per stage.
3. Scale must come from **slots per row** as data (a table keyed by slots-per-row), never hard-coded to 1.
4. Targeting inside a row (Q-F2), columns (Q-F3) and everything in `formation_3x3_evaluation.md` stay unresolved. ART's 3×3 mockups remain a study.
5. Row scale 0.8/0.64/0.52 stays depth only at every stage.

## Part B: implementation recommendations (not requirements; ENG and ART decide)
| # | Recommendation | Owner |
|---|---|---|
| B1 | Stop applying the 0.714 mockup downscale: use native × row factor (k = 1.0) as the baseline stage scale; evaluate k up to 1.25 on a device | ENG/ART |
| B2 | Equalise the Back–Mid and Mid–Front pitch (the audit attributes about 72 % of the Sparkeel/Scalewall overlap to the narrow Back–Mid pitch) and move the Front columns about 100 px toward the open centre | ENG |
| B3 | Stagger rows vertically (Back higher) as the depth cue; use ART's overlap audit as a client-side test (max 25 %) | ENG/ART |
| B4 | Phone layout: compact plates (A5), inspection panel as an overlay that does not cover the action bar | ENG |
| B5 | Keep the layout table independent and slot-count-agnostic (it already is, ENG-018) and add k per slots-per-row | ENG |
| B6 | Reader test and physical-device capture feed the final k; do not fix k from mockups | ENG/DES |
| B7 | Class bases S 360 / M 420 / L 480 stay (ART's Sailback and Stinkbloom rebuilds already follow them) | ART |
| B8 | A darker stage ground (backdrop plan) is the real fix for Sparkeel and Sprigdeer edge contrast; not a DES requirement | ART |

## Open items
| ID | Item | Owner | Interim |
|---|---|---|---|
| S1 | Physical-device reader test confirming or moving 1.2 / 1.5 cm | ENG + a person | floors stand as PROPOSED |
| S2 | Final k and spacing | ENG/ART after S1 | k = 1.0 baseline (B1); the B2/B3 pitch and stagger are superseded by the Option 1 proposal in `battlefield_pitch_proposal.md` (D-DES-051, PROPOSED) |
| S3 | Is the 1.5 cm figure measured on full body or on the visible silhouette? DES reading: opaque body height (as ART computed) | DES | confirmed here |
| S4 | Emulated defects (inspection panel overlaps the action bar and a foe label; strip touches the neighbour) | ENG | KI-DES-033, KI-ENG-036 |
