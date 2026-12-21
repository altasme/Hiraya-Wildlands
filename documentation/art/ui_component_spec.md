# UI Component Spec (v0.1, PROPOSED)

Owner: ART. Visual spec only; interaction logic is ENG, functional rules are DES. Samples: `ui/ui_components_v1.png`. Tokens: `ui_style_guide.md`. All sizes at 1920×1080.

| Component | Spec (PROPOSED) |
|---|---|
| Panel | 9-patch, `panel` gradient to 78 % brightness, 2 px bronze edge, 1 px gold inner line, soft inner shadow, 10 px radius, corner studs (full panels only). Variants: raised, deep, modal (wider shadow, dark scrim 60 %) |
| Button | Height 48–56 (small 36 in dense rows), min width 104; label in display face. States: normal (raised fill, bronze edge); hover (lighter fill, gold edge, glow); pressed (deep fill, inset shadow, label +3 px); selected/focused (gold fill tint, gold_hi edge, glow); disabled (dark, `text_off`, no glow, **never hidden if the player should know it exists**, per DES). Dangerous action (Harvest, Pay, Withdraw) is never the default focus and uses a second step; Cancel always visible |
| Hold button | Same as Button plus a progress ring for the 1.5 s Harvest hold (DES `harvest.md`) |
| Tabs | 46 px high; selected = lighter fill + gold edge + gold text + glow; unselected = deep fill, bronze-dark edge |
| Bars | 16–18 px, rounded, dark well, top highlight, tick at 25/50/75 %. HP green >50 %, amber 25–50 %, red ≤25 % **with hatching**; EXP uses `info`; numbers inside with a dark stroke |
| AP pips | Diamonds, gold = available, dark = empty, max 6 (`max_ap`) |
| Status chip | 56×22, glyph + turns, edge colour per status; max three per plate before an overflow “+n” |
| Element icon | Medallion (24/34/40/72 px), see style guide §4 |
| Rarity gem | 28–56 px, shape + pips + colour; the written rarity appears in detail views |
| Currency | BC copper coin, BE rose crystal, always followed by the label (“1,250 BC”, “3 BE”); never a bare number (DES README rule 3) |
| Unit plate (battle) | 300×84: element icon, name, level, HP bar and number, status chips, AP pips, side marker; the active unit gets a gold glow and a down-chevron; the target gets a red bracket reticle (shape cue) |
| Card (battle tray) | 210×232: name, element medallion top-left, AP cost gem top-right, art window (placeholder: tinted element glyph; real art TBD), effect lines, state line (Selected “Choose a target”, Locked “Unlocks at Lv N”, Cooldown n). Selected card lifts 14 px with glow |
| Card (collection/detail) | ≈250×340, same parts at larger size |
| Beast tile | 246×314: portrait window, element and rarity corners, name, level, state badge (Tamed / Captured – can't battle + lock icon). Captured tiles are slightly desaturated |
| Tooltip | 340 wide, `panel` at 96 % opacity, title + 2–3 lines; tap-and-hold on touch |
| Toast | 340×60, coloured edge + shape (diamond = success, triangle = error, clock, eye) + text |
| Modal | 480×236+, title with divider, body text, two buttons, Cancel default focus when the action is destructive or paid |
| List row | 720×104 raised panel: title, date, receipt id, amount right-aligned, status badge with glyph |
| Status badge | Pill, glyph + text (check, dash, clock, eye); never colour alone |
| Reticle | Four corner brackets in `bad`, 5 px, plus the matchup tag below the unit |
| Floating number | Display face 70 px, gold_hi with a dark 5 px stroke; matchup tag (arrow + text) under it |

Accessibility: no flashing above 3 Hz (DES); all information reachable without hover; contrast ≥ 7:1 for body text; shape twin for every colour cue. Not yet checked on a real Android phone.
