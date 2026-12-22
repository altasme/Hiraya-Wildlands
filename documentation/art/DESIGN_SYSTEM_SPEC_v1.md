# HIRAYA WILDLANDS: Design-System Tokens and Component Specification (v1)

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0133) |
| Status | **PROPOSED. Documentation only.** Nothing here is approved, no decision was recorded, no asset was made, no credit was spent. |
| Purpose | One consolidated, practical reference that DES (flows, wording) and ENG (theme, import) can use later. It organises values that already exist and fills gaps, and it labels which is which. |
| Direction used as reference | **Naturebound Futurism** (D-ART-021, director direction of 2026-12-21; its visuals are PROPOSED and **never formally approved**). See `ui_style_guide.md` v0.2 and `ui_component_spec.md` v0.2. |
| Not in scope | Gameplay or UX decisions (DES owns them), implementation (ENG owns it), final art, new screens. |

**How to read the labels.** `EXISTING` = a value already written in `ui_style_guide.md` / `ui_component_spec.md` (PROPOSED there). `DERIVED` = computed from existing values (contrast, scale). `NEW` = a gap filled by this document, PROPOSED. `DES` = functional or wording matter that ART does not decide. `[VERIFY]` = must be sourced or measured before it becomes final.

---

## 1. Principles (PROPOSED)
1. **Clean modern layer over an organic painted world.** The world is painted and warm; the interface is calm, light and geometric, with a little luminous line. Not medieval (no parchment, wood, filigree, runes), not sci-fi (no neon, holograms, scan lines, dense data grids). EXISTING.
2. **Gold means importance or selection; mystic teal means magic or interaction; red means danger only.** EXISTING.
3. **Every colour cue has a shape twin** (glyph, pattern or text) so colour is never the only signal. EXISTING.
4. **UI colours never tint a Beast and element colours are never reused as UI state colours.** EXISTING.
5. **The interface must not invent mechanics, currencies, wording or prices.** Labels and numbers come from DES/ENG data (D-ART-020 addendum).
6. **Browser first.** No hover-only information, no required drag, targets sized for touch (DES BR-51, BR-52). DES, EXISTING.

## 2. Colour

### 2.1 Core palette (EXISTING, from D-ART-021; the first 11 values are the director's)
| Token | Hex | Semantic role |
|---|---|---|
| `bg_primary` | `#F5F3EA` | page / screen background |
| `surface_primary` | `#FFFFFF` | cards, panels, modals |
| `surface_secondary` | `#E7EDE5` | secondary surfaces, art wells, inactive tabs |
| `surface_dark` (= forest green) | `#183B2E` | headers, navigation, battle dock, emphasis |
| `emerald` | `#28634A` | primary action, ally marker, healthy HP |
| `gold` | `#B88D43` | selection, importance (decoration; **not text on light**) |
| `gold_light` | `#D8C28E` | secondary detail, text on dark green |
| `text_primary` | `#26352E` | main text |
| `text_secondary` | `#69766C` | supporting text, **large text only** |
| `mystic_teal` | `#59B6A0` | glow lines, AP energy, focus/hover ring (**never text on light**) |

### 2.2 Derived tokens (EXISTING; ART added them for contrast and states)
`text_secondary_aa #5B685F` · `gold_text #8A6422` · `teal_text #2F7F6C` · `danger #B3402F` · `danger_bg #F6E3DE` · `border #D3DACF` · `border_strong #A9B8AA` · `text_on_dark #F5F3EA` · `text_on_dark2 #B9CBBE` · `emerald_hi #327555` (hover) · `disabled_bg #DDE3DA` · `disabled_text #8A978D` · `foe #A8482F`.
Logo-derived additions pending approval (D-ART-022, PROPOSED): `glow_teal #44DFD4`, `gold_bright #DCAD55`.

### 2.3 Semantic role map (NEW organisation of the same values)
| Role | Token | Notes |
|---|---|---|
| Screen background | `bg_primary` | |
| Content surface | `surface_primary`; nested well `surface_secondary` | |
| Emphasis surface (header, nav, dock) | `surface_dark` | text `text_on_dark` / `text_on_dark2` |
| Primary action | `emerald` fill, `text_on_dark` label; hover `emerald_hi` | |
| Secondary action | `surface_primary` fill, `border_strong`, `text_primary` label | |
| Destructive or irreversible | `danger` fill, white label | only for destructive actions; never the default focus |
| Selection / current item | `gold` border and underline | |
| Focus / hover ring, active energy | `mystic_teal` | focus ring needs a non-colour twin (2 px offset outline, see §6) |
| Informational text | `text_primary`; small supporting text `text_secondary_aa`; large supporting text `text_secondary` | |
| Success | `emerald` + diamond shape | |
| Warning | gold edge on `#FBF3E1` + triangle shape | |
| Error / danger | `danger` on `danger_bg` + triangle shape | |
| Disabled | `disabled_bg` / `disabled_text` | text never carries needed information (contrast 2.3 by design) |
| Ally / foe markers | `emerald` round marker / `foe` square marker | shape differs, not only colour |

### 2.4 Measured contrast (EXISTING measurements, `ui_colour_tokens_v2.png`)
Pass (small text needs 4.5): `text_primary` on white 12.9 and on `bg_primary` 11.6; ivory on forest 11.1; ivory on emerald 6.4; `text_secondary_aa` 5.3 / 4.9; `gold_text` 5.3; `teal_text` 4.8; `danger` on white 5.7; `text_on_dark2` on forest 7.2; `gold_light` on forest 7.1.
Fail, so restricted: `text_secondary` on `bg_primary` 4.3 and on `surface_secondary` 4.0 (large text only); `gold` on white 3.0 (never text); `mystic_teal` on white 2.4 (never text; 5.1 on forest). **Rule: gold and teal are decoration on light surfaces; use `gold_text` / `teal_text` for text.**

### 2.5 Domain colours (EXISTING, all PROPOSED)
Elements: 12 accents from ART-001 §5, unchanged, always icon + colour + name. Rarity: `#A89B86 / #4F9DB8 / #8A5FD0 / #C94A5A / #F0CF7A` with a gem shape, 1-5 pips and the written name. Currencies: **BC copper `#B8733A` coin; BE rose `#E58FA6` six-sided crystal**; BC and BE never share colour or icon (DES); PHP is the text `₱`. Colour-blind pairs to retest on a phone: Aero/Cryo, Lux/Arcane.

## 3. Typography (EXISTING proposal, all `[VERIFY]`)
| Level | Face | Size at 1080p | Use |
|---|---|---|---|
| Screen title | Marcellus | 30-36 | one per screen |
| Panel heading | Marcellus | 22-26 | |
| Button label | Marcellus | 18-26 | |
| Body | Noto Sans, tabular figures | **>= 15** (DES: **>= 16 sp on phone**) | |
| Secondary | Noto Sans | >= 14 | uses `text_secondary_aa` |
| Numerals (HP, AP, amounts) | Noto Sans tabular | >= 15 | right-aligned in lists |
Android landscape (2340 x 1080 at 2.625 px/dp): labels >= 34 px, numerals >= 30 px.
`[VERIFY]` before use: Marcellus and Noto licences (both believed OFL), glyph coverage for `₱` (U+20B1), `▲ ▼`, Filipino diacritics, and the Godot font import (DES BR-55: fonts bundled, no layout depends on system fonts). Fallback: Noto Serif for headings.
Rules (NEW): at most two faces; headings sentence case; no all-caps strings longer than one word; never place text over painted artwork without a surface behind it; currencies always show the label ("1,250 BC", never a bare number).

## 4. Spacing, sizing, borders, radii, shadows, depth

### 4.1 Spacing scale (NEW, DERIVED from existing sizes)
Base unit **8 px at 1920 x 1080** (derived from existing 48/56 button heights, 26 px badges, 76-88 px header). Scale: 4, 8, 12, 16, 24, 32, 48, 64. Card padding 16; panel padding 24; gap between sibling cards 16; screen margin 32 (desktop). Android: scale values x 2.625 / 2 where a value is a touch target (see §8). **All values PROPOSED; ENG will pick the actual units.**

### 4.2 Sizing (EXISTING)
Header 76-88 px; button 48-56 px (126 px on Android landscape); tab 42-46 px (126 px Android); bars 16-18 px; status chip 56 x 22; badge 26 px; element medallion 22 / 34 / 40 / 72 px; rarity gem 28-56 px; unit plate 290 x 84 (Android 230 x 64); action card 210 x 224 (Android 270 x 230); collection card 250 x 330; Beast tile 246 x 328; toast 340 x 56; modal 480-520 wide; list row 720 x 102; floating number 70 px.

### 4.3 Borders and radii
Borders EXISTING: 1 px `border` on cards, `border_strong` on secondary buttons, gold on selection, emerald edge on dark panels. Radii EXISTING: cards 12-18, buttons 10, bars full. NEW (derived tiers): **R-s 6** (chips, small inputs), **R-m 10** (buttons), **R-l 12-18** (cards, modals), **R-full** (bars, pills).

### 4.4 Shadows and depth (EXISTING base, NEW tier names)
Base shadow: blur 10, offset y +4, 25 % forest green. Tiers (NEW): **D0** flat (no shadow: list rows, inline badges); **D1** base shadow (cards, panels); **D2** larger shadow (modals, bottom sheets, dropdowns); **D3** dark panel (forest surface with 1 px emerald edge and gold corner ticks, emphasis only). Luminous line: 2 px teal with a soft glow fading to 0 at both ends; **one glow type per component**; pre-baked texture, no runtime blur (performance, `ui_mockup_plan.md`).
Not allowed: neon, holographic gradients, scan lines, glass blur over gameplay, more than one glow type per component, parchment, wood, runes.

## 5. Buttons and interaction states

| Type | Spec (EXISTING unless marked) |
|---|---|
| Primary | emerald fill, ivory label, radius 10, height 48-56 |
| Secondary | white fill, `border_strong`, forest label |
| Danger | `danger` fill, white label; destructive actions only |
| Ghost | on dark panels |
| Hold button | danger button with a progress ring for the 1.5 s Harvest hold (DES `harvest.md`) |
| Icon button (NEW) | 48 x 48 minimum (126 px Android), medallion style, label or tooltip text equivalent |

**State matrix** (EXISTING list, matrix NEW):
| State | Visual | Non-colour cue |
|---|---|---|
| Normal | base fill and border | |
| Hover (desktop only) | lighter fill (`emerald_hi`), teal edge, teal line | never the only way to learn something (DES BR-52) |
| Focus (keyboard, gamepad) | 2 px teal ring, 2 px offset | the ring shape itself |
| Pressed | darker fill, inset shadow | 1-2 px downward shift |
| Selected / current | gold border and gold underline | the underline |
| Disabled | `disabled_bg` / `disabled_text` | shown when the player should know it exists (DES); a reason line when DES supplies one |
| Loading (NEW) | label kept, small spinner replaces the icon, button not re-pressable | spinner |
| Confirm | primary with check glyph | |
| Cancel | secondary | |
Rule: a **dangerous or paid action is never the default focus**; Cancel is the default in paid and destructive modals (EXISTING). Animation accents stay **below 3 Hz** (DES).

## 6. Panels, cards, tabs, navigation, modals

| Component | Spec |
|---|---|
| Surface / card | `surface_primary`, 1 px `border`, radius 12-18, D1. Variants: secondary (`surface_secondary`), dark (`surface_dark`, emerald edge, gold corner ticks), warning (`#FBF3E1`, gold edge), modal (D2, dark header with teal line). EXISTING |
| Header / navigation | forest bar 76-88 px, teal glow line beneath, tabs as text with gold underline on the selected item, balances (BC, BE) on the right. EXISTING |
| Tabs | 42-46 px (126 Android); selected = forest fill, ivory text, gold underline; inactive = `surface_secondary` + `text_secondary_aa`. EXISTING |
| Modal | 480-520 wide on desktop (up to 60 % of width), forest header with title, body, two buttons; phone = **bottom sheet**. EXISTING |
| Card (collection / Beast tile) | art well (placeholder until approved art), element medallion + rarity gem in corners, name, level, state badge. Rarity and element each have a shape twin. EXISTING |
| Unit plate, action card, bars, AP pips | as in `ui_component_spec.md` (battle-specific; their layout rules belong to DES `formation_setup.md` and combat UX). EXISTING |
| Empty state (NEW) | one short line from DES wording plus, where DES defines one, one action; no illustration required in VS-1 |
| Navigation depth (NEW rule) | maximum two levels (tab, then detail); a back control is always visible on phones |

## 7. Icons, badges, tooltips, notifications, status
| Component | Spec |
|---|---|
| Icons | element medallion: forest-green circle with gold-light ring, 12 silhouettes (flame, droplet, block, bolt, swirl, six-point crystal, crescent, radiant star, star cluster, three bubbles, leaf fan, hex bolt). EXISTING. UI glyphs (NEW rule): outline style, 2 px stroke at 24 px, one corner treatment, drawn on a 24 px grid, no gradients, no text inside |
| Badges / pills | glyph + text, 26 px, border in the status colour on a tinted fill. EXISTING |
| Status chips | 56 x 22 white pill, glyph + turns, coloured edge, **max three then "+n"** (Burn flame, Poison three bubbles, Stun starburst, Guard shield, Empower up, Slow down). EXISTING. Low HP (<= 25 %) is hatched. EXISTING |
| Tooltip | 340-460 wide white card, title + 2-3 lines; **long-press on touch, never hover-only**. EXISTING |
| Toast / notification | 340 x 56 white card, left shape (diamond = success, triangle = error) + text; auto-dismiss time and stacking are DES `[DES]` |
| Banners (NEW placeholder) | the "Test build, payments are simulated" and consent texts (DES BR-56) use the warning card variant, wording from DES only |
| Progress | bars 16-18 px with 25/50/75 ticks; HP emerald > 50 %, gold 25-50 %, red <= 25 % **with hatching**; EXP teal |
| Reticle / floating number | red corner brackets plus matchup tag; 70 px white number with forest outline. EXISTING |

## 8. Desktop and mobile (browser first)
- **Design canvas 1920 x 1080.** Reference sizes in DES BR-10: 1920 x 1080 and 1640 x 720, any aspect from 4:3 to 21:9; the canvas stretches (expand), no letterbox wider than DES's limit. `[ENG]` owns behaviour.
- **Android landscape is designed separately, not scaled** (EXISTING): 2340 x 1080 at 2.625 px/dp (20:9); safe area 96 px left/right, 36 px bottom; touch targets >= 126 px (48 dp); labels >= 34 px; numerals >= 30 px; battlefield >= 55 % of the screen; plates drop names (tap shows them); extra actions go to "More"; the log becomes a button. 16:9 phones: targets >= 96 px at 2.0 px/dp.
- **Browser rules from DES to respect** (BR-13, BR-14, BR-50..55): dynamic viewport and safe areas; device pixel ratio capped at 2.0 (ENG sets it); text fields use native input and the keyboard must not hide the active field; two-thumb reach in landscape (pad left, Interact and menu right, **nothing required in the top centre**); no hover-only, no double-click, no drag for required actions; bundled fonts.
- **Modals:** bottom sheets on phones for purchase and harvest. **Tooltips:** long-press.
- **Not tested on a real device.** Every size above is unverified on the Redmi 14C or any Android phone; device validation belongs to ENG's gate.

## 9. Reusable-component rules and consistency
1. One component, one spec: build from tokens, never from literal hex or pixel values in a screen.
2. A component has the states in §5, or states the reason it lacks one.
3. Text is always on a surface that passes 4.5:1 (3:1 for large text); check with the token pairs in §2.4.
4. Icon + colour + word for element, rarity, status; never colour alone.
5. Currencies show label and icon every time; BC and BE never mix.
6. Spacing from the §4.1 scale; radius from the §4.3 tiers; shadow from the §4.4 tiers.
7. One glow type per component; accents below 3 Hz.
8. New components are added to this spec with a screen that needs them (D-ART-020: no invented UI).
9. All visuals are PROPOSED until the director approves; no ENG handoff of final theme values before approval.

## 10. Asset and technical notes (information only, no request)
- Browser texture budget and import notes for UI textures are in `BROWSER_PRODUCTION_PLAN_v1.md` and `ui_mockup_plan.md` (9-patch scaling, glow lines as baked textures). Open `[VERIFY]` items for ENG, listed only so they are not lost: 9-patch import, font import, glow-line performance on a real phone, contrast on real panels.
- `ui_asset_inventory.md` lists the UI assets; none are produced.

## 11. Unresolved questions

### For DES (functional or wording; ART makes no decision)
| ID | Question |
|---|---|
| DS-D1 | Toast and notification behaviour: duration, stacking, which events notify (VS-1 playtest events only?). |
| DS-D2 | Empty-state and disabled-reason wording (ENG applied 24 DES-approved reason-code texts; whether other screens' empty and disabled states have approved wording is not confirmed by ART). |
| DS-D3 | Capsule item appearance (TBD since D-DES-025 / Q-V1); a labelled blank is used. |
| DS-D4 | Quest journal is DEFERRED (D-DES-023): confirm no journal UI is needed in VS-1. |
| DS-D5 | Settings flow, referral privacy and the consent / test-build banner wording (BR-56, KI-DES-024) are director/DES items that components here only host. |
| DS-D6 | Is a lower-contrast "Disabled" acceptable where DES wants the player to know the action exists (disabled text 2.3:1 by design)? |
| DS-D7 | Hold-button duration (1.5 s Harvest) and its touch alternative on phones (BR-52 says no required drag; is a long hold acceptable?). |

### For the director
| ID | Question |
|---|---|
| DS-X1 | Approve, change or replace **Naturebound Futurism** as the UI direction. Until then everything is PROPOSED. |
| DS-X2 | The logo's glow colours (`glow_teal`, `gold_bright`) as UI tokens (D-ART-022 pending). |
| DS-X3 | Fonts: Marcellus + Noto Sans, subject to the `[VERIFY]` checks. |
| DS-X4 | Logo needs a true-alpha cutout to be used on light surfaces; the director-supplied logo is used on dark or painted backgrounds only. |

### For ENG (information; ART requests no new work here)
`[VERIFY]` only: font import and glyph coverage, 9-patch scaling, glow-line cost, real-device contrast and target sizes.

## 12. Not done
No image or asset generated; no mockup updated; no screen designed; no decision recorded; nothing validated on a device. The ART credits (153) are untouched.
