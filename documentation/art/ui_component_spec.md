# UI Component Spec (v0.2, PROPOSED)

Owner: ART. Visual spec only; interaction logic is ENG, functional rules are DES. Replaces v0.1. Samples: `ui/ui_components_v2.png`; tokens: `ui_style_guide.md`. Sizes at 1920×1080 desktop; Android values in brackets (2340×1080, 2.625 px/dp).

| Component | Spec (PROPOSED) |
|---|---|
| Surface / card | `surface_primary`, 1 px `border`, radius 12–18, shadow (blur 10, y+4, 25 % forest green). Variants: secondary (`surface_secondary`), dark (`surface_dark`, 1 px emerald edge, gold corner ticks), warning (`#FBF3E1` + gold edge), modal (larger shadow, dark header with teal glow line) |
| Header / nav | 76–88 px forest-green bar, teal glow line under it, tabs as text with a gold underline on the selected item; balances (BC, BE) on the right |
| Button | height 48–56 [126 px], radius 10, label 18–26 [30+]. **Primary** emerald fill, ivory text. **Secondary** white, strong border, forest text. **Danger** red fill, white text (destructive only). **Ghost** on dark panels. States: normal; hover (lighter fill, teal edge, teal glow line); pressed (darker fill, inset shadow); selected (gold border + gold underline); disabled (`disabled_bg`/`disabled_text`, shown when the player should know it exists, per DES); confirm = primary + check; cancel = secondary. Dangerous or paid action is never the default focus |
| Hold button | Danger button plus a progress ring for the 1.5 s Harvest hold (DES `harvest.md`) |
| Tabs | 42–46 px [126]; selected = forest fill, ivory text, gold underline; inactive = `surface_secondary`, `text_secondary_aa` |
| Bars | 16–18 px, radius full, track `#DDE5DA`, ticks at 25/50/75 %. HP emerald >50 %, gold 25–50 %, red ≤ 25 % **with hatching**; EXP teal; dark variant on the battle dock |
| AP pips | teal hexagons (energy), empty = dark well; max 6 (`max_ap`) |
| Status chip | 56×22 white pill, glyph + turns, coloured edge; max three, then “+n” |
| Element medallion | forest-green circle, gold-light ring, 12 silhouettes (22/34/40/72 px) |
| Rarity gem | 28–56 px gem, shape + pips + colour; written name in detail views |
| Currency | BC copper coin, BE rose crystal; always with the label (“1,250 BC”, “3 BE”); never a bare number |
| Unit plate (battle) | 290×84 white card with ally/foe side strip (round vs square marker), medallion, name, level, HP bar, status chips, AP hexes; active = gold border + gold chevron; target = red corner brackets. Android plate 230×64: medallion + HP bar + chips (name on tap) |
| Action card (battle) | 210×224 [270×230]: artwork well (about 52 % of height), medallion top-left, teal AP hexagon top-right, name, 2 effect lines; selected lifts 16 px, gold border, teal line, “Choose a target”; locked greyed with “Unlocks at Lv N” |
| Collection card | 250×330: art well (placeholder), medallion + rarity gem corners, name, level, state badge |
| Beast tile | 246×328: portrait, medallion, rarity gem, name, level, state badge (Tamed = emerald; Captured – can't battle = gold with lock) |
| Badge / pill | glyph + text, 26 px, border in the status colour on a tinted fill |
| Tooltip | 340–460 wide white card, title + 2–3 lines; long-press on touch |
| Toast | 340×56 white card, left shape (diamond success, triangle error) + text |
| Modal | 480–520×236+, forest header with title, body, two buttons; Cancel is default focus for paid/destructive actions; phone = bottom sheet |
| List row | 720×102, title, date, receipt id, amount right, status badge with glyph |
| Reticle | four 5 px red corner brackets around the target + matchup tag |
| Floating number | 70 px, white with forest outline; tag under it with arrow + text |

Accessibility: no flashing above 3 Hz; no hover-only information; ≥ 4.5:1 for small text (use `text_secondary_aa`, `gold_text`, `teal_text`); every colour cue has a shape twin. Not yet checked on a real phone.
