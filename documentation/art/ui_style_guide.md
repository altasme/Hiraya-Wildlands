# HIRAYA WILDLANDS — UI Style Guide (v0.1, PROPOSED)

Owner: ART. Status: **PROPOSED, awaiting director review.** Nothing here is approved. Extends `style_guide.md` (ART-001), which is **not modified**: the panel colour `#2B2118`, text `#F3E7CF` and the 12 element accents come from its §4.4 and §5 unchanged. Functional requirements come from DES (`documentation/design/ux/`); ART decides only the visual treatment. Mockups: `documentation/art/ui/*.png` (generators next to them, 0 image credits).

## 1. Direction (PROPOSED)
Premium painted-fantasy adventure UI. Warm dark wood panels, bronze frames with small gold studs, parchment cream for text and card faces, antique gold for highlights and selection, illustrated icons. The painted world and the static Beasts stay the star: UI occupies the top strip and the lower ~25 % in battle and frames the content elsewhere. Reasons to depart from nothing existing: no change to ART-001.
Principles: (1) saturated colour belongs to elements, HP and status only; (2) every colour signal has a shape twin (never colour alone, DES README rule 4); (3) restrained ornament (corner studs, one divider motif, soft inner shadow); (4) painterly softness, no black outlines (thin dark edge only on small icons, per ART-001); (5) nothing from other creature-collection games (no ball or capsule motif, no copied layout or terms); (6) not a web dashboard: no flat grey cards, no thin sans on white, no neon.

## 2. Colour tokens (PROPOSED unless marked)
| Token | Hex | Use |
|---|---|---|
| `panel` | `#2B2118` | main panel (**from ART-001**) |
| `panel_raised` | `#3A2D20` | cards, buttons, raised rows |
| `panel_deep` | `#1C150F` | bars behind content, wells, bottom command area |
| `bronze` | `#8A6B3E` | frames, dividers |
| `gold` / `gold_hi` | `#D6A94A` / `#F0CF7A` | studs, selection, cost gem / headings, focus |
| `text` | `#F3E7CF` | primary text (**from ART-001**) |
| `text2` | `#CBB894` | labels, hints |
| `text_off` | `#7D6F5A` | disabled, placeholder notes |
| `good` / `warn` / `bad` / `info` | `#7FAE4A` / `#E7B94A` / `#D2603F` / `#5FA3B0` | success, caution, danger, neutral info |
| `ally` / `foe` | `#4F8F6A` / `#B5573C` | side markers (always with a shape: round = ally, square = foe) |
Element accents: the 12 in ART-001 §5, unchanged. Contrast measured with the sheet script: `text` on `panel` 12.9:1, `text2` 8.1:1, `gold_hi` 10.4:1, `text_off` 3.2:1 (**disabled only**; never used for needed information), `panel` on `gold` 7.2:1.
Rarity (names CA, GDD §4.4: Common, Rare, Epic, Mythic, Legendary): colour `#A89B86 / #4F9DB8 / #8A5FD0 / #C94A5A / #F0CF7A` (PROPOSED) + gem shape (4-point for Common/Rare, 5-point for Epic+) + 1–5 pips + the written name. Rarity colours are kept away from the element hues by always being drawn as a gem, never as a tint on a Beast.
Currencies (BC vs BE must never share a colour or icon, DES `wallet.md`): **BC = copper round coin `#B8733A`; BE = rose six-sided crystal `#E58FA6`** (PROPOSED). PHP is plain text `₱`, no icon.

## 3. Typography (PROPOSED, [VERIFY])
Mockups use DejaVu as a stand-in. Proposed final family: **Alegreya** (display = Alegreya SC Bold for titles and buttons; body = Alegreya Sans for text and numbers; tabular figures for balances) — one superfamily, warm, painted-book feel, Latin-extended (Filipino text and ₱ must be checked). **[VERIFY]** SIL OFL licence, ₱ (U+20B1) glyph coverage and Godot import before use; fallback is Noto Serif and Noto Sans. Scale at 1080p: title 30–38, panel heading 22–26, button 20–26, body ≥18 (DES: ≥16 sp phone equivalent), secondary ≥14, never below 12 for non-essential captions. Numbers (HP, AP, balances) are bold. BE shows up to 6 decimals with trailing zeros trimmed (DES README); the design leaves width for that.

## 4. Element and status indicators
Elements: 12 distinct silhouettes in a dark round medallion with a bronze ring (flame, droplet, block, bolt, swirl, six-point crystal, crescent, radiant star, star cluster, three bubbles, leaf fan, hex bolt; from ART-001 §5). Always icon + colour + name where there is room. Checked under a simulated deuteranopia and a grayscale strip in `ui_components_v1.png`: shapes stay distinct; Aero (swirl) and Cryo (crystal), and Lux (star) and Arcane (cluster), are the pairs to re-test on a real phone.
Matchup feedback: text + arrow shape (“Resisted −20%”, “Effective +25%”) from the DES wording; never only a colour flash.
Statuses (six, `data/statuses`): Burn flame, Poison three bubbles, Stun starburst, Guard shield, Empower up-arrow, Slow down-arrow; each chip = glyph + turns left + coloured edge. Low HP (≤25 %) adds hatching to the bar.

## 5. Materials and decoration
Wood: dark grain, subtle noise. Parchment: only text plates and (later) card faces; never large cream fields over gameplay. Bronze: frames and dividers. Gold: studs, selection glow, cost gem. One divider motif (line with a centred diamond). Corner studs only on full panels, not on small chips.

## 6. Scaling (PROPOSED; ENG owns behaviour)
Design canvas 1920×1080 (matches R-ART-002). Windows and Android landscape share one layout; safe-area margin 24 px; touch targets ≥ 48 px (DES: 48 dp); all panels are 9-patch; icons authored at 64 px with 32 px mips; no hover-only information (DES: reachable without hover). Android real-device readability is **not tested**.

## 7. Open items
Capsule item appearance **TBD** (DES/director; never invented here, mockups show a labelled blank). Rarity colours, currency icons, fonts and all mockups need director approval. Quest journal visual is **deferred** (D-DES-023). Settings/notification screens have no DES flow yet. Legal/compliance wording is DES-owned (referral screen).
