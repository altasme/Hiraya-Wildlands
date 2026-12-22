# Battle card and dock interaction proof v1 (DES-1..DES-6)

**EVIDENCE CLASS: PROTOTYPE in a browser (headless Chromium).** Not the Godot build. Not the integrated build. Not a physical device.

| Level | Status |
|---|---|
| Mockup (static layout) | `documentation/art/ui/combat_card_layout_a_v1.png` (unchanged, earlier) |
| **Prototype (this folder)** | **Built and run: 42/42 automated checks pass** (`proof_results.json`) |
| Integrated build (ENG, Godot) | NOT built. ENG has no `CardView` scene yet. |
| Physical device (Redmi 14C) | NOT measured. All sizes are NOMINAL. |

No combat rules run. `perform()` only logs and deducts AP for display. No credits spent. Approved assets are only loaded, never changed.

## Open
`index.html#review` shows the review controls (AP 2/3/4, Shock Coil cooldown, guided hint, tap-area and protected-area overlays). Run the checks with `node run_proof.cjs` (needs Playwright). Canvas is 2460x1080 game px, scaled to fit.

## What is implemented (DES rulings, D-DES-046, director-approved)
- DES-1: tap selects; a default-target card asks one confirmation tap; a card needing a target starts target choice (Pollen Mend: allies highlighted); long-press inspects (500 ms is a placeholder, ENG sets the real value); the `i` control reaches the same details.
- DES-2: expanded card 340x420, anchored above the selected card, dismissed by tapping outside, covers no plate (name, row label, HP bar, status chip), no default-target marker, not the action bar or AP box.
- DES-3: on selection the expanded card collapses to a compact chip with a 117 px cancel area; legal targets are highlighted with at least 117 px tap areas.
- DES-4: no overlap between name, cost gem, element cue, value, glyphs, cooldown and state text. No decorative overlap was used.
- DES-5: no text target label on the resting card; target glyph only for non-default targets (Ground Stomp all foes, Pollen Mend ally); the expanded card carries a text target line.
- DES-6: resting card shows name, cost gem, element shape, value with glyph, glyph only when non-default, cooldown badge only when present, state text ("Need 3 AP", "Cooldown: 2", "Selected"). No Beast art, no full description. Guided hint H3b text is exact, the first card is highlighted and the bubble covers neither the card nor any protected area.

## Screenshots (`screenshots/`, 2460 px wide)
01 resting + guided hint · 03 inspect Horn Ram (long-press) · 04 inspect Shock Coil · 05 selected + confirm chip · 06 ally target choice · 07 not enough AP · 08 on cooldown · 09 tap-area overlay · 10 protected-area overlay with expanded Ground Stomp.

## Findings and unresolved issues (honest list)
1. **Row budget.** To keep the expanded card clear of all plates, sprites sit with tops at y 450 and plates end at y 442. The expanded card needs top >= 442 and ends at 872 (card row top). That leaves 430 px for 420 px of card, tight and PROPOSED. ENG's measured stage height (599 px) is not reconciled with ART's 813/1080 figure (open).
2. **Dock height 216 px** (cards 340x200, y 872). ENG's Actions band is a minimum 140 px and may grow; compatibility NOT claimed until ENG-1..5 and device measurements exist.
3. **Info hit area vs glyphs.** The 117x117 `i` hit area overlaps the right end of the value row on Ground Stomp, Pollen Mend and Shock Coil (the passive target glyph and cooldown badge area). A tap there opens inspection instead of selecting. The check confirms it covers no text. DES/ENG to decide: accept, move the badge, or shrink the visible card content.
4. **Foe tap rectangles overlap** their neighbours (Sailback's wide sprite crosses Hoodfang and Glimmerbat rectangles, see 09). Nearest-centre resolution is not defined. Needs a rule from DES/ENG.
5. **Action buttons** are 150x140 with wrapped two-line labels ("Basic Attack", "Capsule x3"). This is an ART proposal, not ENG's layout.
6. **Hint placement** (above Card 1, x 40, y 726) and **hint dismissal on first select** are ART proof assumptions. DES to confirm.
7. **Default-target confirmation** adds a tap per attack. Not playtested. No retargeting is invented.
8. **Fonts**: the prototype uses the browser's fallback font. Real text widths in Godot will differ. All 25 real card names (longest 12 chars) fit the name box here, but this must be rechecked in the engine.
9. Only 4 cards, 6 units and the 8 approved Beast sprites (some shown as proxy art); Beast 03-08 are still boxes in the ENG build (D-ENG-034).
10. Checks are geometric. A person must still judge feel, timing and readability.

Nothing here closes an acceptance row.
