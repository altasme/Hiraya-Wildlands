# Combat card dock: written layout proposal for the compact resting hand (ART, H-ART-0084)

Status: **WRITTEN PROPOSAL ONLY. PROPOSED, not approved, no visual proof.** The compact resting hand is the director's preferred direction to evaluate, **not** final approval of the interaction or layout. All measurements are **NOMINAL** (specification arithmetic for the Xiaomi Redmi 14C: nominal viewport 2460x1080, 153.7 game px/cm, text floor 29 px, icon floor 58 px, tap target 117 px), **not** physical-device evidence. The revised four-card visual proof is **not started** and waits for ENG's confirmation of the viewport and dock constraints (R-ART-025, ENG-1..5), DES's rulings (R-ART-023, DES-1..6) and Redmi 14C measurements. The Option A sheet `ui/combat_card_layout_a_v1.png` and its four reference cards (Horn Ram, Ground Stomp, Pollen Mend, Shock Coil) are unchanged, including the "Foe" row, until DES explicitly rules (DES-5).

## 1. Design assumptions (director, H-ART-0084)
1. **Compact resting cards use text and glyphs, with no Beast artwork** (DES: card art is not required in the combat dock).
2. The **expanded/detail view keeps full Beast artwork** (the v1 detail card is the baseline).
3. Leaf Dart is cost **2** and power **14** (D-DES-041); applied when its card is produced, not before.
4. The guided-first-fight hint **H3b** ("This Beast is weak to your element. Use your first card.", naming the card; DES `vs1_first_session.md`, `guided_first_battle_spec.md` G8) is an **additional dock interaction requirement**. **No placement is assumed**; section 5 lists requirements and candidate zones only.
5. D-DES-039 rulings preserved: names up to 16 characters, effect text up to 24 characters, five cards with cooldowns, target **glyph** only for non-default targets. DES-5 (whether a text target label stays) is open and not decided here.

## 2. What a resting card must carry (candidate content; DES-6 decides)
Information needed to choose a card without opening it, at DES minimums (text em at least 29 px, icons/glyphs at least 58 px):
| Item | Resting card | Expanded / detail |
|---|---|---|
| Name (up to 16 chars) | yes, 31 px text; about 300 px wide at 16 characters | yes |
| AP cost gem (0-3) | yes | yes |
| Element | frame colour plus medallion (shape cue, not hue alone) | yes |
| Power number or effect value (14, 15%, Stun) with effect glyph | yes | yes, plus full description |
| Target glyph for non-default targets only | yes, only when present | yes |
| Cooldown badge (five cards) | yes, only when present | yes |
| State (selected, not enough AP, cooldown, locked) as **text plus treatment** | yes, short text | yes |
| Beast artwork | **no** | **yes** |
| Textual target label ("Foe", "Ally", "All foes") | **undecided (DES-5)** | shown as in v1 |
| Full description | no, one tap away | yes |

## 3. Nominal geometry of a compact resting card (NOMINAL)
Two variants, so that DES-5 and DES-6 can choose without redrawing the argument. Widths use the nominal 29 px text floor and 58 px glyph floor.
| Variant | Content | Nominal size | Note |
|---|---|---|---|
| **R1 minimal** | corner medallion + corner cost gem overlap the top border; row 1 name (31 px text, about 40 px row); row 2 effect glyph + value, then the target glyph (only if non-default) and cooldown badge on the same row | about **340 x 150-170** | no text target label; fits the current dock band height of about 170 only if nothing else shares it vertically |
| **R2 with target label** | R1 plus a text target row (the v1 "Foe" row) | about **340 x 200-220** | clearer in words, costs about 70 px |
Row 2 at floors: effect glyph 61 + value text about 60 + target glyph 61 + cooldown clock 46 + "CD 2" about 90 = about 320 px, so on cards with **both** a target glyph and a cooldown (Ground Stomp, Iron Guard, Bloom Haze, Rune Boon) the row is full at 340 px; this is the tightest case and decides the minimum width. Not validated by drawing.
Expanded card (nominal): about **340 x 420** with artwork, as in v1; rises about 200-270 px above the resting card.

## 4. Dock row budget (NOMINAL; ENG-1 must replace it with measured numbers)
| Item | Nominal | Source |
|---|---|---|
| Viewport | 2460 x 1080 | project stretch arithmetic, unmeasured |
| Side safe margins | about 96 each (ART formula), real insets unknown | `scale_audit_v6.md` §8 |
| Width available | about 2270 | 2460 - 192 |
| Cards: 3 level-gated cards + Basic Attack = up to 4 at 340 | 4 x 340 + 3 gaps of 16 = **about 1410** | cards.md unlock levels |
| Action buttons (Defend, Use Capsule, Flee; Switch is not a combat button in the locked formation except same-position Switch) | 3-4 buttons at least 117 px tall and about 210 px wide for a 29 px label ("Use Capsule") = **about 650-880** | DES/ENG tap rules; button list is ENG's |
| Total | about **2060-2290** vs. about **2270** available | tight; leaves **no room** for the log or the H3b hint in the same row |
**Reading (nominal):** four cards plus all buttons in one row only just fit or do not fit, and nothing is left for the short battle log (today beside the buttons) or the hint. So any viable layout needs **at least one** of: (a) a second tier (cards above, buttons and log below or to the side), (b) buttons stacked in a 2-column block, (c) cards overlapping slightly at rest (DES-4), (d) the log moved or hidden behind a control. **ENG must say which are feasible and how tall the bottom band may be**; the current build has an Actions band of at least 140 canvas px and a 813/1080 battlefield on the emulated phone, which is **not** enough for a 150-220 px resting card plus buttons without the band growing. ART does **not** assume the 140 px band can hold this.

## 5. The H3b hint: requirements and candidate zones (no placement chosen)
Requirements from DES's hint rules (`vs1_first_session.md` §1): at most 2 lines, shown once when the dock first opens in the guided fight, dismissible, never blocks input, not shown during animation, replayable from Help. ART adds, for any placement: text at least 29 px (a 2-line hint of about 52 characters per line is about 1000 px wide at that size), contrast 4.5:1, must **not** cover a card, a button, an HP plate or the target highlight, and it names the first card, so it should visually **point at that card without hiding it** (for example a highlight on the card, not an arrow over it).
Candidate zones to evaluate with ENG and DES (none chosen, none assumed):
| Zone | For | Against |
|---|---|---|
| Strip directly above the resting cards | close to the cards it describes | uses stage-bottom height; may cover plates |
| Over the open centre | free area | open centre must stay empty for effects (about 280 px; the hint is wider) |
| Attached callout on the named card | unambiguous | pushes into the stage when the card is expanded |
| In the log area | already text-oriented | small, easy to miss; competes with the log |
This is a **dependency to carry**, not a layout decision. It is also a reason the dock needs spare vertical or horizontal room for one transient element.

## 6. Interaction states the layout has to support (for DES/ENG to rule on)
1. **Resting:** all cards compact, none selected. All required info (section 2) visible. Tap targets at least 117 px both ways (nominal).
2. **Inspect / expanded:** full card with artwork appears; DES-1 decides the gesture (tap, tap-and-hold or a dedicated info control) and DES-2 its size and anchor, including whether it may cover the stage.
3. **Target selection:** after a card is chosen the enemy Beasts, plates and HP bars must be visible and tappable. ART's default position (PROPOSED, DES-3): the chosen card returns to a lifted **resting-size** state with "Choose a target" text, and valid targets highlight; cancel returns to resting. If DES allows the expanded card to remain, it must not cover any valid target or plate.
4. **Unavailable states:** not enough AP, on cooldown, locked: shown with text plus treatment, information not removed.
5. **Fainted / empty Beast:** no cards; the dock shows the Beast's state, not blank space (DES to confirm wording).
6. **No repositioning affordance** anywhere in the dock (formation locked).

## 7. Preservation checklist for the revised proof (when it is allowed)
Battlefield visibility (stage band not covered at rest; open centre at least 280 px kept clear by the target-selection state), HP bars and plates uncovered, action buttons reachable and at least 117 px, touch usability by ruler on the Redmi 14C, access to full card information in at most one deliberate gesture, H3b accommodated without a fixed placement, "Foe" row per DES-5, same four cards, nominal labels on every dimension until measured.

## 8. Dependencies and gates (nothing is started)
| Needed | From | Question IDs |
|---|---|---|
| Gestures, expanded behaviour, target visibility, overlap, resting content, Foe row | DES | DES-1..6 |
| Viewport, dock budget, band height, layer above stage, animation/atlas cost, card scene, BattleScreen/UiScale constraints | ENG | ENG-1..5 |
| Rendered pixel sizes, density, safe area, viewport on the physical phone | ENG / device | R-ART-017 |
| Approval to build the revised four-card proof | Director | after the above |
Conflicting DES/ENG recommendations will be reported to the director, not resolved by ART. No additional cards, credits or bulk production are authorized.
