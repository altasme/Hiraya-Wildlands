# HIRAYA WILDLANDS — UI Style Guide (v0.2, PROPOSED)

Owner: ART. Status: **PROPOSED, awaiting director review.** v0.2 **replaces v0.1 (warm dark wood / parchment)** per the director's directive *NATUREBOUND FUTURISM* (D-ART-021). v0.1 mockups (`ui/*_v1.png`) are kept only as history. Extends `style_guide.md` (ART-001), which is **not modified**: the 12 element accents and the shape-cue rules stay as they are. The old UI colours `#2B2118` (panel) and `#F3E7CF` (text) in ART-001 §4.4 are superseded for the UI by this proposal; the reason is the director's new direction, recorded in D-ART-021, and ART-001 itself is untouched until approval. Mockups: `documentation/art/ui/*_v2.png`. Functional source: DES `documentation/design/ux/`.

## 1. Direction (PROPOSED)
**Fantasy meets modern technology.** The world stays organic and painted; the interface is a clean, contemporary layer with a little luminous geometry. Not medieval (no parchment fields, wood, filigree, runes) and not sci-fi (no neon, holograms, scan lines, dense data grids).
- Light ivory and white surfaces for content; forest-green headers, navigation and the battle dock for emphasis.
- Thin borders, soft restrained shadows, short gold corner ticks (dark panels only), fine teal glow lines that fade at the ends, hexagonal energy pips, faint diagonal facet lines on card art.
- Gold = importance and selection; mystic teal = magic and interaction; red = danger only.
- The logo is decorative; the UI is cleaner and does not repeat its ornate frame.
**Logo (received H-ART-0053):** director-supplied `documentation/art/brand_source/hiraya_logo_v1.webp` (game copy: `client/assets/brand/hiraya__logo_v1.png`, lossless PNG) (1774×887, stored unmodified; provenance and licence of the generated file are the director's, not recorded by ART). Visual language read from it: deep forest green (`#0C2C21`), emerald and jade, cream stone lettering (`#F6EEDB`), antique gold (`#DCAD55`), bright cyan circuit-like glow arcs (`#44DFD4`), foliage, mountain, waterfall, sun burst, floating craft in the sky. Creative test (`ui_brand_test_v2.png`): shared palette and luminous geometry, so it reads as one game; differences are deliberate (logo ornate, glossy, saturated; UI flat, light, calm). Findings: (1) logo teal, gold and green are brighter/deeper than the UI tokens, so PROPOSED additions `glow_teal #44DFD4` (dark panels only) and `gold_bright #DCAD55` (dark panels, large text only); (2) the logo's transparency is a rough soft blob (alpha never above 254, dark halo): it looks right on forest green and on the dark-vignetted painted background, but smudged on ivory, so **a true cutout is needed for light surfaces** (request to the director); (3) the logo has floating craft in the sky, so it leans slightly more sci-fi than the UI; keep the UI free of such motifs; (4) the “H” is partly hidden by the glow stroke, so check legibility at small sizes (the 110 px header version in the test is borderline). A title screen was only styled as a sample: DES defines no login/main-menu flow.

## 2. Colour tokens (PROPOSED; first 11 are the directive's values, unchanged)
| Token | Value | Use |
|---|---|---|
| `bg_primary` | `#F5F3EA` | main light background |
| `surface_primary` | `#FFFFFF` | cards, panels, modals |
| `surface_secondary` | `#E7EDE5` | secondary green-tinted surfaces, art wells, inactive tabs |
| `surface_dark` / `forest_green` | `#183B2E` | headers, navigation, battle dock, emphasis |
| `emerald` | `#28634A` | primary action buttons, ally marker, HP (healthy) |
| `gold` | `#B88D43` | highlights, selection underline and border (decoration, **not text on light**) |
| `gold_light` | `#D8C28E` | secondary details, text on dark green |
| `text_primary` | `#26352E` | main text |
| `text_secondary` | `#69766C` | supporting text, **large text only** (see below) |
| `mystic_teal` | `#59B6A0` | glow lines, AP energy, focus and hover ring (**never text on light**) |
Derived by ART (needed for contrast and states): `text_secondary_aa #5B685F` (small supporting text), `gold_text #8A6422` (gold text on light), `teal_text #2F7F6C` (teal text on light), `danger #B3402F`, `danger_bg #F6E3DE`, `border #D3DACF`, `border_strong #A9B8AA`, `text_on_dark #F5F3EA`, `text_on_dark2 #B9CBBE`, `emerald_hi #327555` (hover), `disabled_bg #DDE3DA`, `disabled_text #8A978D`, `foe #A8482F`.
**Measured contrast** (`ui_colour_tokens_v2.png`): `text_primary`/white 12.9, /bg_primary 11.6; `text_secondary`/white 4.8 but **4.3 on bg_primary and 4.0 on surface_secondary (fail 4.5)**, so small text uses `text_secondary_aa` (5.3 and 4.9); ivory on forest 11.1; ivory on emerald (buttons) 6.4; **gold on white 3.0 (fail for text)**, `gold_text` 5.3; gold_light on forest 7.1; **mystic_teal on white 2.4 (fail)**, on forest 5.1; `teal_text` 4.8; danger on white 5.7; text_on_dark2 on forest 7.2; disabled text 2.3 (intentional, never carries needed information).
Elements: the 12 accents from ART-001 §5 are **unchanged**; icons sit in a forest-green medallion with a gold-light ring so every silhouette reads on light and dark surfaces. Element colours are never reused for UI states and the UI palette never tints a Beast.
Rarity (names CA, GDD §4.4): colours `#A89B86 / #4F9DB8 / #8A5FD0 / #C94A5A / #F0CF7A` (PROPOSED) with a gem shape, 1–5 pips and the written name. Currencies (DES: BC and BE never share colour or icon): **BC copper coin `#B8733A`; BE rose six-sided crystal `#E58FA6`**. PHP is the text `₱`.

## 3. Typography (PROPOSED, [VERIFY])
Mockups use DejaVu as a stand-in. Proposed: titles and button labels **Marcellus** (refined, light fantasy flavour, OFL), body and numbers **Noto Sans** with tabular figures. **[VERIFY]** licence terms, ₱ (U+20B1) coverage, Filipino diacritics and Godot import before use; fallback Noto Serif / Noto Sans. This replaces the v0.1 Alegreya proposal. Scale at 1080p: screen title 30–36, panel heading 22–26, button 18–26, body ≥ 15 (DES: ≥ 16 sp on phone), secondary ≥ 14. Android sizes in §6.

## 4. Elements, statuses, rarity, currencies
Element medallions (12 silhouettes, ART-001): flame, droplet, block, bolt, swirl, six-point crystal, crescent, radiant star, star cluster, three bubbles, leaf fan, hex bolt; always icon + colour + name where space allows. Colour-blind check: see simulated deuteranopia/grayscale strip (v1 components sheet); pairs to re-test on a phone: Aero/Cryo, Lux/Arcane. Statuses (Burn flame, Poison three bubbles, Stun starburst, Guard shield, Empower up, Slow down) = glyph + turns + edge colour; low HP (≤ 25 %) is hatched. Matchup text + arrow shape (“Resisted −20%”) from DES wording.

## 5. Materials and effects
Ivory/white surfaces, 1 px borders, shadows (blur 10, 4 px offset, 25 % forest green). Forest-green panels for emphasis only, with gold corner ticks. Luminous line: 2 px teal with a soft glow, fading to 0 at both ends; used under headers, on selected cards and at hover. AP energy = teal hexagons. Card art wells carry a faint diagonal facet pattern. Not allowed: neon, holographic gradients, scan lines, glass blur over gameplay, more than one glow type per component. “Animated-looking” accents (a teal sweep along the line, a slow pulse on the active plate) are optional later and must stay below 3 Hz (DES).

## 6. Responsive design (PROPOSED; ENG owns behaviour)
Design canvas 1920×1080 (desktop). **Android landscape is designed separately**, not scaled: 2340×1080 at 2.625 px/dp (20:9): safe area 96 px left/right, 36 px bottom; touch targets ≥ 126 px (48 dp); labels ≥ 34 px, numerals ≥ 30 px (about 13 dp / 11 dp); at least 55 % of the screen shows the battlefield; unit plates drop names (tap or focus shows them); extra actions move into “More”; log becomes a button. 16:9 phones: same layout, targets ≥ 96 px at 2.0 px/dp. Modals: ≤ 60 % width on desktop, bottom sheets on phones for purchase/harvest. **Not tested on a real device.**

## 7. Open items
Logo file missing (above). Capsule item appearance **TBD** (DES/director); a labelled blank is used. Quest journal DEFERRED (D-DES-023). Fonts, rarity colours, currency icons, all visuals PROPOSED. 3×3 battle is exploration only. Technical validation needed (§ ui_mockup_plan): contrast on real Android panels, font import, 9-patch scaling, performance of glow lines (pre-baked textures, no runtime blur).
