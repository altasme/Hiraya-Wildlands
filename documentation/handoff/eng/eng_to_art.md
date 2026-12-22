# ENG → ART — DRAFT for director review (not committed)

Sender: ENG. ART acknowledges, answers or names a blocker. Specs stay in `documentation/art/`; this file records what the client actually does.

## 1. Viewport and layout facts (verified in code/tests)
- Godot 4.8, `canvas_items` stretch, `expand` aspect, base 1920×1080. A 1640×720 phone window (Redmi 14C, 20:9) becomes a 2460×1080 canvas. `UiScale` converts dp to canvas pixels; touch minimum 48 dp, text 14/12 sp; safe-area insets honoured.
- Emulated only (D-ENG-045): not measured on a device. The 1.2 cm Back-row target is a calculation, not a result.

## 2. Battler integration status
- Integrated: `beast_ph_01` (369×376) and `beast_ph_02` (582×436), loaded from `assets/beasts/<id>/<id>__battler.png`.
- NOT integrated: 03 (321×436), 04 (718×376), 05 (509×436), 06 (668×436), 07 (693×496), 08 (337×496). Files are present but have no Godot import data, and `BATTLER_SPECIES` limits display to 01/02 by director instruction (D-ENG-034). They render as coloured boxes. ENG will not lift this without director approval.
- Open: Mid sprite covers the Back HP bar and row label at 1640×720 and 1920×1080 (R-ENG-015, KI-ENG-049).

## 3. Import and rendering behaviour
- Battlers: mipmaps on per spec; generated `.import` files are NOT committed for new art (ENG runs the import in CI).
- Validator: 0 errors, 8 warnings, because it still requires `rig.tscn` + `parts.png` per Beast (R-ART-011). Correction planned, see reconciliation report.
- VFX: procedural, tintable textures; Terra ring uses `vfx_ringground` (normal blend) per H-ART-0054. Performance limits on a real phone are unknown.

## 4. Needs from ART
- Confirmation of battler size classes and which need final art for 03–08; card/dock direction (R-ART-023/025); `_licenses.md` rows for any new asset; no change to `client/assets` by ENG.
