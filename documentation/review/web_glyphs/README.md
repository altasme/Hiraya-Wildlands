# KI-ENG-039 — Web ▶ ▼ ▲ glyphs (D-ENG-044)

Same Web VFX-demo export (Godot 4.8 HTML5, Chromium via Playwright, software GL, 1920×1080), taken ~30 s after load.
Container browser render, not a device capture.

- `web_before_tofu.png` — without the fix: `▶` (turn order), `▼ Target` and `▲ Strong hit +25%` render as empty boxes.
- `web_after_fixed.png` — with the fix: all three render (`▶ PH 02 (you)`, `▼ Target`, `▲ Strong hit +25%`).

Cause: browsers give Godot no system-font fallback, so glyphs missing from the built-in UI font show as tofu.
Fix: `client/assets/fonts/ui_symbols.ttf` (13 KB subset of DejaVu Sans: U+25B2 25B3 25B6 25B7 25BC 25BD 2212, licence row in
`client/assets/_licenses.md`) added as a fallback of the default UI font by the `UiFonts` autoload. The approved texts are unchanged.
