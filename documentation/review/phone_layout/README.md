# Phone layout pass (ENG-022, D-ENG-045)

**Everything here is an EMULATION in a container, not a device capture, and not Android approval.** Real game scenes (real server, real
`WorldScene`, `FormationScreen`, `BattleScreen`, current Beast art) driven by `tools/world_e2e.sh`, software GL under xvfb.
- Desktop: window 1920×1080 (canvas 1920×1080).
- Phone emulation: window **1640×720** (Redmi 14C nominal), project stretch `canvas_items` + `expand` gives a **2460×1080 canvas**.
  `HIRAYA_UI_DEVICE_DENSITY=1.625` (260 ppi ÷ 160, an ASSUMPTION: the real reported density is an R3 item to measure on the device) feeds the real
  `UiScale` formula (canvas_per_dp 2.44). No cut-out/safe-area inset exists in xvfb, so safe-area handling is covered by code + unit test only.
- Placeholders still in these shots: the world grid (T/N/P letters, no terrain), the **purple boxes** (Beasts 03–08 have no approved battler art
  in the build, D-ENG-034; only 01/02 show art), the Opponent card names (`Beast Ph 0x`), the default dark battle background.

| Screen | Before 1640×720 | After 1640×720 | Before 1920×1080 | After 1920×1080 |
|---|---|---|---|---|
| World | `before_1640x720/wild_01_world.png` | `after_1640x720/wild_01_world.png` | `before_1920x1080/wild_01_world.png` | `after_1920x1080/wild_01_world.png` |
| Confirmation | `…/wild_02_confirm_wild.png` | same name | same | same |
| Pending after cancel | `…/wild_03_pending_after_cancel.png` | same | same | same |
| Formation editor | `…/wild_05_formation_editor.png` | same | same | same |
| Battle | `…/wild_06_battle_started.png` | same | same | same |
| Inspection overlay | `…/wild_07_battle_inspect.png` | same | same | same |
| NPC / POI | `after_*/npc_0*.png`, `poi_0*.png` (after only) | | | |

(`before_*` were taken at `2952e88`; `after_*` with this change. In the "before" run the e2e step list was the same.)

## What was wrong and what changed
1. **Battle screen small in the top-left** (KI): script-created root Controls used `set_anchors_preset(FULL_RECT)` which leaves size 0 when hosted by another Control; now `set_anchors_and_offsets_preset`. Verified by a GdUnit4 test (`size == viewport`) and `info: viewport … battle (2460,1080)`.
2. **HUD height** (phone has 1080 canvas px, ~2.4 × bigger text): party + turn order now share one wrapping row; the battle log sits beside the actions instead of under them (3 lines on phones, 6 on desktop). Battlefield height on the phone emulation: **599 → 813 canvas px**.
3. **Inspection panel** (DES B4 / S4): was centred and covered the header and actions; now an opaque overlay at the right below the header that never overlaps the action buttons (test asserts no intersection).
4. **Confirmation / editor**: the Opponent card ran off the right edge at 20:9; position cells now share the width (3.6 tap units min), Reserve wraps (`HFlowContainer`), card 4.5 tap units; every control inside the viewport (test).
5. **World**: tile size follows the viewport (height and width), the caption wraps, the pad stays on screen; both within the safe area (`UiScale.safe_insets`, shared with battle and formation).
6. Touch targets: every action / confirmation / step button is ≥ 48 dp (117 canvas px at 2.44) — asserted for the three screens.

## 1.2 cm Back-row minimum (DES `battlefield_scale.md` A1) — NOT passed, NOT claimed
No scale constant, row factor (0.8/0.64/0.52) or column spacing was changed. With the extra height the existing fit routine now reaches **k = 1.0**
(`art_k 1.000` in `e2e.log`; before it was 0.76 by the same formula: stage 599 px high), which is DES's B1 baseline "native × row factor". Arithmetic only (S class, 360 px
body, 0.667 device px per canvas px, nominal 102.5 px/cm): Back ≈ 1.22 cm, Mid ≈ 1.50 cm, Front ≈ 1.87 cm. That is **CALCULATED from nominal specs**, it is
just above the hard floors by a hair, depends on the real density/cut-out/display-size setting, and counts only when measured with a ruler on the Redmi 14C
(R3 in `battlefield_scale.md`; `android_device_capture.md`). The 1.5 cm Back **target** is out of reach for VS-1 on this layout (DES A4).

## Remaining layout issues (need DES/ART/device)
- A3.3 is violated at both resolutions: the Mid Beast's sprite covers the Back Beast's HP bar and row label (and the Front overlaps Mid). Fix needs a pitch/stagger change (DES B2/B3); ENG did not change spacing without authorisation → **R-ENG-015 (DES, ART)**.
- Beasts 03–08 are purple boxes (no approved battler art in the build), so reading species/element at the Back row cannot be judged for them.
- Phone density, cut-out insets, display-size and font settings are unknown until measured; verify on the device (R3).
- The world scene has no terrain/art; its 17×9 grid is a test host, not a phone design.
- Movement error texts and formation reason texts are unchanged: **R-ENG-014 / KI-ENG-046 remain with DES** (no replacement mappings invented).
- Scrolling: nothing scrolls yet; the Reserve/Unassigned rows wrap, but a party larger than the screen can hold has no scroll container (not reachable in VS-1: party ≤ 6).
