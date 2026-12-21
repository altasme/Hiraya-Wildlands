# VS-1 playtest package: Beast asset audit and combat card visual requirements (ART, H-ART-0075)

Status: audit of what is in the repo today plus PROPOSED requirements. 0 credits. Companions: `playtest_environment_and_world_plan.md`, `playtest_production_schedule.md`. Terms: a Beast **card** (`beast_ph_XX__card.png`, 512x720) is the collection-card illustration; a **combat card** is one of the 24 ability cards in `design/cards.md`. They are different assets.

## 1. Beast audit (8 species: battler, portrait, collection card)
All 8 have `battler`, `portrait` and `card` PNGs in `client/assets/beasts/` (enhanced, D-ART-028..031). `validate_assets` shows 0 errors and 8 warnings (the missing `rig.tscn`/`parts.png`, not needed for static battlers, D-ART-015, pending ENG's acceptance R-ART-011).
| Beast | Battler px | Class | Status | Needs refinement | Needs in-game validation |
|---|---|---|---|---|---|
| 01 Sprigdeer | 369x376 | S | complete; coat/rim refined (H-ART-0066) | none planned | contrast on all 3 backdrops (weakest on A); only 01 and 02 have Godot `.import` files |
| 02 Mudhorn | 582x436 | M | complete; v2 with moss/vines (D-ART-028) | none | cave backdrop (earthy/brown similarity) |
| 03 Hoodfang | 321x436 | M | complete | none | Godot import; hood/face readability at Back size |
| 04 Sailback | 718x376 | S | complete; widest S-class art | none | **overlap risk in layout** (718 px wide at S height); body contrast on a river backdrop (body lost value on A) |
| 05 Sparkeel | 509x436 | M | complete; accents refined | none | accent legibility at Back size; river backdrop (blue-on-blue clash) |
| 06 Scalewall | 668x436 | M | complete | none | width/overlap; cave backdrop (grey on grey) |
| 07 Glimmerbat | 693x496 | L | complete | none | wing width in the layout; cave backdrop (dark); anchor values are visually estimated, not measured |
| 08 Stinkbloom | 337x496 | L | complete; retried (H-ART-0064) | none | **mask shader never tested** (`__mask_core`, `__mask_petals`); stalk contrast on forest |
Gaps common to all 8 (integration work, not art defects):
1. **Godot import** of 03-08 never run (no `.import` files): ENG imports; ART confirms filter/mipmap settings and that no anchor shifts.
2. **Anchors and ground contact:** ENG accepts `battler_anchor_spec.md` in-game; `stage__shadow` does not exist yet.
3. **Redmi 14C readability:** nominal Back-row body 0.84-1.12 cm against DES's 1.2 cm floor. Not validated; no scale change until measurements exist (R-ART-017).
4. **VFX over the enhanced battlers** (hit flash, status tint, faint, capture, element VFX) never viewed.
5. **Colour-vision check** beyond greyscale not done.
6. **Idle / hit / faint** for static art are code-driven (ENG tween/shader); ART supplies rules only. Faint on the battlefield follows the VFX spec (D-DES-036: battlefield fade-out stays consistent with the VFX spec; the fainted Beast stays visible and dimmed in the party panel). This resolves the conflict flagged in H-ART-0073 for the party panel; battlefield fade stays per `combat_vfx_spec.md`.
7. **Names** are all `PH_`; the art has no baked text, so renaming costs nothing.
8. **Still-missing Beast-adjacent assets:** (a) capture-in-progress presentation (Q-V1 capsule appearance TBD, blocked on DES/director); (b) tiny silhouette icons for list rows (optional, derive from portraits, 0 credits, P1); (c) encounter/overworld cues (see world plan). **No new Beast generation is needed.** No Beast proportion, design or identity change is proposed.

## 2. Combat cards: visual requirements (PROPOSED)
Rules, costs and values are DES's (`design/cards.md`, 24 cards plus Basic Attack, PROPOSED). ART changes none of them. Direction (naturebound futurism, readable on a 6.88 in phone):
1. **One card anatomy** for all 24: frame coloured by element **plus a shape cue per element** (corner ticks or gem shape) so identity does not rely on hue alone; hexagonal **cost gem** (states 0-3); **art window**; **name plate**; **effect strip** (target glyph + status glyph + number); **cooldown badge**; and variants: default, selected, disabled (cannot afford), on cooldown, locked (level not reached).
2. **Art window options (credit decision, default A):**
   - **A, 0 credits (recommended for the playtest):** each card shows a cropped, tinted detail of its owner Beast (portrait or battler) combined with an element motif from the existing VFX textures (leaf, spark, ring, shield, slash, dust, burst). Composed locally.
   - **B, about 24 credits (about 1 per card):** a painted spot illustration per card (about 512x384), held to the Beast-card style. More personality; uses 24 of 185 remaining credits and carries consistency risk across 24 generations.
   - **C, about 8 credits:** A for all, plus painted art for the 8 level-1 signature cards if budget remains after the critical set.
3. **Glyph vocabulary** (drawn vector, 0 credits): target glyphs (single enemy, single ally, all allies, all enemies, back row, any); status glyphs (guard, empower, poison, slow, stun, heal), already specified as 7x64 px in `ui_asset_inventory.md` v0.3 but **not built**; cost gem 0-3; cooldown badge; optional strike/cast glyph.
4. **Legibility:** DES's physical-size rules on the Redmi 14C apply (icon at least 3.8 mm, text em at least 1.9 mm, tap target at least 7.6 mm). Name, cost and element must read at a glance in the battle dock; art must survive a 3x downscale.
5. **No baked text** in card art; the UI draws names, numbers and descriptions.
6. **Placeholder:** until A or B exists, the card face is element frame + glyphs + a flat tinted panel (legitimate placeholder; listed in the schedule).
### 2.1 The 24 combat cards plus Basic Attack (from `cards.md`; values untouched)
| # | Card ID | Name | Beast | Element | Cost | Clip | Target glyph | Effect glyph | Cooldown |
|---|---|---|---|---|---:|---|---|---|---|
| 1 | `card_leaf_dart` | PH_Leaf Dart | 01 PH_Sprigdeer | Flora | 1 | `cast` | default-target (single enemy) | none | — |
| 2 | `card_sprout_guard` | PH_Sprout Guard | 01 PH_Sprigdeer | Flora | 2 | `cast` | single ally | guard | — |
| 3 | `card_soft_bloom` | PH_Soft Bloom | 01 PH_Sprigdeer | Flora | 1 | `cast` | single ally | heal | — |
| 4 | `card_horn_ram` | PH_Horn Ram | 02 PH_Mudhorn | Terra | 2 | `attack` | default-target (single enemy) | none | — |
| 5 | `card_mud_guard` | PH_Mud Guard | 02 PH_Mudhorn | Terra | 2 | `cast` | default-target (single enemy) (self) | guard | — |
| 6 | `card_ground_stomp` | PH_Ground Stomp | 02 PH_Mudhorn | Terra | 3 | `cast` | all enemies | none | 1 |
| 7 | `card_venom_spit` | PH_Venom Spit | 03 PH_Hoodfang | Venom | 2 | `cast` | back row | none | — |
| 8 | `card_fang_strike` | PH_Fang Strike | 03 PH_Hoodfang | Venom | 2 | `attack` | default-target (single enemy) | poison | — |
| 9 | `card_rile_up` | PH_Rile Up | 03 PH_Hoodfang | Venom | 2 | `cast` | default-target (single enemy) (self) | empower | — |
| 10 | `card_tail_lash` | PH_Tail Lash | 04 PH_Sailback | Aqua | 1 | `attack` | default-target (single enemy) | none | — |
| 11 | `card_splash_dash` | PH_Splash Dash | 04 PH_Sailback | Aqua | 2 | `attack` | default-target (single enemy) | none | — |
| 12 | `card_murk_spray` | PH_Murk Spray | 04 PH_Sailback | Aqua | 2 | `cast` | default-target (single enemy) | slow | — |
| 13 | `card_static_bite` | PH_Static Bite | 05 PH_Sparkeel | Volt | 1 | `attack` | default-target (single enemy) | none | — |
| 14 | `card_shock_coil` | PH_Shock Coil | 05 PH_Sparkeel | Volt | 3 | `cast` | default-target (single enemy) | stun | 2 |
| 15 | `card_murk_charge` | PH_Murk Charge | 05 PH_Sparkeel | Volt | 2 | `cast` | default-target (single enemy) | slow | — |
| 16 | `card_plate_bash` | PH_Plate Bash | 06 PH_Scalewall | Mecha | 2 | `attack` | default-target (single enemy) | none | — |
| 17 | `card_iron_guard` | PH_Iron Guard | 06 PH_Scalewall | Mecha | 3 | `cast` | all allies | guard | 2 |
| 18 | `card_echo_plate` | PH_Echo Plate | 06 PH_Scalewall | Mecha | 2 | `cast` | default-target (single enemy) (self) | guard | — |
| 19 | `card_star_mote` | PH_Star Mote | 07 PH_Glimmerbat | Arcane | 2 | `cast` | default-target (single enemy) | none | — |
| 20 | `card_veil_pierce` | PH_Veil Pierce | 07 PH_Glimmerbat | Arcane | 2 | `cast` | any target | none | — |
| 21 | `card_rune_boon` | PH_Rune Boon | 07 PH_Glimmerbat | Arcane | 2 | `cast` | all allies | empower | 2 |
| 22 | `card_petal_slap` | PH_Petal Slap | 08 PH_Stinkbloom | Flora | 1 | `attack` | default-target (single enemy) | none | — |
| 23 | `card_pollen_mend` | PH_Pollen Mend | 08 PH_Stinkbloom | Flora | 2 | `cast` | single ally | heal | — |
| 24 | `card_bloom_haze` | PH_Bloom Haze | 08 PH_Stinkbloom | Flora | 3 | `cast` | all allies | heal | 1 |
| + | `card_basic_attack` | Basic Attack | all | none | 0 | `attack` | default-target (single enemy) | none | — |

Observations: costs 0-3 need four gem states; five cards have cooldowns (Ground Stomp 1, Bloom Haze 1, Shock Coil 2, Iron Guard 2, Rune Boon 2, per DES D-DES-039; the first version of this table said four, which was wrong); targets include `all_enemies`, `all_allies`, `row_back` and `any`, which need clear glyphs; "Guard on self" cards (Mud Guard, Echo Plate) show two glyphs; several cards share an effect glyph, so **frame + name + art** carry the identity.

## 2.2 Decision and representative layout (H-ART-0077)
**Director decision: Option A (0 credits) is the VS-1 card art production baseline.** Conditions: preserve the established card identity and quality; use existing artwork and the proposed anatomy and glyph system; no credits on card art; show a representative layout **before** applying it to all 24; keep the 24 cohesive and readable, particularly on the Redmi 14C; do not reduce card information or combat readability to save credits. Bulk production is **not** authorized.
Representative layout (4 cards, 4 states, 1 detail view, legibility key): `documentation/art/ui/combat_card_layout_a_v1.png`, built by `ui/make_card_layout_a.py` from existing Beast portraits, existing VFX textures and drawn glyphs; sheet = the nominal 2460x1080 Redmi 14C viewport (153.7 game px/cm, **not measured**). Cards shown: Horn Ram (Terra, single foe, 14), Ground Stomp (Terra, all foes, cooldown), Pollen Mend (Flora, ally heal 15%), Shock Coil (Volt, stun, cooldown). Anatomy: element frame colour + element medallion (shape cue), hexagonal cost gem, art window (owner Beast portrait + tinted element VFX motif), name, effect row (glyph + value), target row (glyph + text), cooldown footer; states selected / not enough AP / on cooldown / locked (all information stays visible).
**Findings from the layout (PROPOSED fixes need DES/ENG):**
1. **Meeting DES's physical floors forces a bigger card.** Text em 1.9 mm = 29 game px and glyph/icon 3.8 mm = 58 px on the nominal Redmi 14C; with all information shown the card is about **340x420 game px (about 2.2 x 2.7 cm)**. The earlier mock action cards used 13-16 px text (about 1 mm there), which fails the floor.
2. **Conflict with the dock:** the current battlefield zone plan has a dock band of about 170 px (910-1080). A 420 px card does not fit in it. Options for DES/ENG, none applied: (a) taller dock, which takes height from the stage (conflicts with the open readability question), (b) cards overlap the stage's bottom edge like a hand, with only the selected card lifted, (c) a compact resting state (name, cost, element, glyphs) that expands on selection, with full information one tap away. Option (c) must not hide information needed to choose (DES to rule). ART does not choose; this feeds R-ART-023 and the layout proposals.
3. Width is not the constraint: 3 cards + Basic Attack at 340 px plus gaps is about 1,500 px of the nominal 2,460.
4. Single-target cards show "Foe" or "Ally", which assumes DES accepts short target words; Ground Stomp shows "All foes".
5. Colour-independence: element is carried by frame colour, a medallion shape and the frame, not hue alone. Not yet checked in a colour-vision simulation.
Not done: the other 20 cards; the Basic Attack card; Beast-art crop choices for each card; frame variants for all 12 elements; the glyph set as separate files; any Godot scene.

## 2.3 Director review of the representative layout (H-ART-0078) and the compact resting-hand evaluation
**Decision (director):** the Option A layout is **approved as the visual direction and representative card design, NOT approved for rollout to all 24 cards.** Accepted as the design baseline: existing Beast portraits, drawn element glyphs, the card information hierarchy, the four card states and the detail view. Option A (0 credits) stays selected.
**Standing conditions:** (1) keep the current card dimensions and the DES readability minimums; text and icons are **not** shrunk to fit the dock; (2) bulk production is held until DES and ENG resolve R-ART-023 and R-ART-025; (3) the compact resting-hand approach (cards expand when selected) is the **preferred direction to evaluate**, not final until DES and ENG confirm interaction and implementation; (4) one revised representative mockup is prepared **only after** the departments agree the layout, and is sent for review **before** any other card is made; (5) the design must preserve battlefield visibility, HP bars, action buttons, touch usability and access to full card information; (6) all measurements stay **nominal** until physical Redmi 14C testing; (7) no remaining cards generated, no credits spent, no bulk production without approval.
**Retained reference cards (all four stay as representative references):** Horn Ram, Ground Stomp, Pollen Mend, Shock Coil, in `ui/combat_card_layout_a_v1.png`; the script and sheet are not overwritten, a revised mockup would be a new `_v2` file.
### Evaluation of the compact resting hand (nominal; for DES/ENG; nothing built)
Reference numbers: nominal Redmi 14C viewport 2460x1080, 153.7 game px/cm; DES floors text em 29 px, glyph/icon 58 px, tap target 7.6 mm (about 117 px); expanded card 340x420 as in v1; current dock band about 170 px (910-1080); stage band 430-910; open centre 280 px (DES proposal).
| Question | Nominal finding | Status |
|---|---|---|
| Can a compact resting card keep the minimums? | A resting strip needs the name (31 px text) and glyph rows (61 px) at least: **about 130-150 px tall** with name + cost gem + element medallion + one row of effect and target glyphs; that fits the 170 px band at full-size text, without shrinking anything. **But it shows less than the expanded card** (art window and the second text row are hidden) | feasible on paper; DES decides whether this is "enough to choose" |
| Full information always reachable? | yes, if tap on a resting card (or long-press) opens the full card; the detail view of v1 is the fallback | DES: which gesture selects vs. inspects |
| Does the expanded card hide the battlefield? | 420 px tall in a 170 px band means **about 250 px rise into the stage band** (to about y 660 of 1080) and 340 px wide, wider than the 280 px open centre. In the v2 mockups Front-row Beast feet are about y 745 and plates sit around them, so an expanded card can cover a player Beast's plate or legs and, if the player is at the side, the target area | **risk**; interaction must be designed so that target choice is not blocked |
| Target selection | After a card is chosen the player must see and tap **enemy** Beasts and plates. Proposed interaction (PROPOSED, DES decides): tap card = expanded preview; "Choose a target" state **collapses the card back to a lifted resting size** and highlights valid targets; cancel returns | needs DES/ENG confirmation |
| Touch usability | resting card tap target is 340 wide x about 140 tall (about 2.2 x 0.9 cm), above the 7.6 mm floor in both directions; adjacent cards need at least 4 mm gaps | to verify by ruler on the device |
| HP bars / action buttons | the resting strip must not overlap the action buttons (Defend, Use Capsule, Flee) or the party/status strip; they share the same bottom band, so the **total dock row** (cards + buttons) needs a layout budget in ENG's real viewport: 4 cards x 340 + gaps is about 1,500 px of 2,460, leaving about 900 px for buttons | to verify |
| Cooldown / AP states | resting card keeps the cost gem and a cooldown badge visible; disabled treatment unchanged | ok in principle |
| Accessibility | state not by colour alone: the v1 states use text ("Not enough AP", "Ready in 1", "Unlocks Lv 12") | keep in compact form |
**Open questions** (R-ART-023 DES, R-ART-025 ENG): (a) which gesture selects and which inspects; (b) expanded size and anchor; may it overlap the stage; may it exceed the 280 px centre; (c) must the expanded state collapse during target selection; (d) text limits for names and effects; (e) hand overlap of cards at rest (allowed or not); (f) animation budget on the Mali-G52; (g) how the dock coexists with the action buttons in the measured viewport; (h) formation lock is irrelevant to cards.
**Next, in order:** DES rulings and ENG feasibility; Redmi 14C measurements; ART revised representative mockup (compact resting hand + expanded + target-selection states, the same four cards); director review; only then the other 20 cards.

### 2.4 Coordination tracker for R-ART-023 and R-ART-025 (H-ART-0079; sequence DES, then ENG, then device, then revised proof)
Status as of the latest `main`. **Conflicts between departments are flagged here and not resolved by ART.**
| Step | Item | Owner | Status |
|---|---|---|---|
| 1 | Anatomy, text limits, glyph list, card count | DES | **ANSWERED** (`design/vs1_content_package.md` §12, D-DES-039, PROPOSED): name 16 characters, effect text 24 characters ("Heal 15% max HP"), cost 0-3, power number (none on pure buffs/heals), target glyph **only for non-default targets**, effect strip, cooldown badge; five cooldown cards; target glyphs needed: `row_back`, `any`, `ally`, `all_allies`, `all_enemies`; effect glyphs Guard, Heal, Poison, Slow, Stun, Empower; 7 elements plus none for Basic Attack; option A is enough for play (DES view) |
| 1 | Card art visible in the combat dock? | DES | **ANSWERED** (DES note in `handoff/art.md`, D-DES-039 update): **card art is not required in the combat dock**. Supports a compact resting card without the art window; art stays for the detail/collection view. Not yet a ruling on what the resting card must show (DES-6) |
| 1 | Select vs. inspect gesture | DES | **OPEN** |
| 1 | Expanded-card behaviour (size, anchor, may it cover the stage, collapse during target selection) | DES | **OPEN** |
| 1 | Target-selection visibility rule | DES | **OPEN** (existing DES rules: stage open centre at least 280 px, plates and tap areas uncovered, A3) |
| 1 | Overlap rules for cards at rest | DES | **OPEN** |
| 2 | Viewport constraints, dock space, layout feasibility, animation/performance, implementation approach | ENG | **OPEN** for cards. Related facts found in the build (not an answer): the battle screen has an **Actions band** (`HFlowContainer`, minimum height 140 canvas px) beside a short battle log; cards are plain **text buttons** today; on the 1640x720 emulation the battlefield is **813 of 1080** canvas px high (`review/phone_layout`), so the bottom band is about 267 px including the HUD; buttons are asserted at 48 dp or more (117 canvas px at 2.44); inspection is a right-side overlay that does not overlap the action buttons. Emulation, not device |
| 3 | Redmi 14C measurements | ENG / device | **NOT AVAILABLE** (R-ART-017 open; every figure here remains nominal) |
| 4 | Revised representative mockup (same four cards: compact hand, expanded card, target-selection state) | ART | **NOT STARTED** by instruction, until steps 1-3 yield decisions |
**DES-5, the "Foe" row (director: wait for DES to rule):** D-DES-039 confirms that a target **glyph** is required only for non-default targets (`priority` needs none), but it does **not** say whether a textual target **label** ("Foe", "Ally", "All foes") must stay on default-target cards. The approved v1 layout shows the "Foe" row; **it stays unchanged in `combat_card_layout_a_v1.png`**. Open question for DES: for default-target cards, keep the text label (with or without a glyph), or drop the row? Dropping it would free about 70 game px of card height and help the compact hand; keeping it costs space but states the target in words. ART will not decide and will not change the sheet.
**Potential conflicts to watch (flagged, nothing resolved):** (1) DES requires the stage open centre (about 280 px) and uncovered plates, while an expanded 340x420 card needs about 250 px of stage height and 340 px of width; (2) ENG's current bottom band is about 140-267 canvas px and shared with the log and the action buttons, while a card at DES's text floor needs 130-150 px at rest and 420 px expanded; (3) the director prefers the compact hand, which DES and ENG have not yet confirmed; if their recommendations differ (for instance DES wants full info always visible, ENG wants a smaller dock) ART will report both and ask the director.
**Questions sent, numbered for reply** (see the DES and ENG handoffs): DES-1 select/inspect gestures; DES-2 expanded size/anchor and whether it may cover the stage; DES-3 must the card collapse during target choice; DES-4 may resting cards overlap and by how much; DES-5 keep or drop the default-target row; DES-6 what must a resting card show to choose. ENG-1 real viewport and dock budget on the Redmi 14C (measured); ENG-2 can the expanded card be a layer above the stage; ENG-3 animation and texture cost on the Mali-G52; ENG-4 card scene approach (layered, atlas); ENG-5 text-button cards today: who replaces them and when.

## 3. Coordination points (R-ART-024 answered: Option A)
| ID | To | Question |
|---|---|---|
| R-ART-023 | DES | Confirm card anatomy (cost, element, effect strip, cooldown), maximum name/effect text length on the Redmi 14C, which cards need which glyphs, whether art is visible in the combat dock or only in the collection/detail view, and that the level-20 slot stays empty (24 final) |
| R-ART-024 | Director | **ANSWERED (H-ART-0077): Option A, 0 credits** |
| R-ART-025 | ENG | Card scene structure (layered frame, art-window mask, glyph atlas), texture-atlas budget; the presentation `clip` exists only in `cards.md` (R-DES-005) |

## 4. Data changes affecting the card set (H-ART-0083)
D-DES-041 (director-approved for the playtest): `card_leaf_dart` is now **cost 2, power 14** in `data/cards/card_leaf_dart.json` and `design/cards.md`. The table in §2.1 above was copied before this change and still shows Leaf Dart at cost 1; the data wins. Leaf Dart is not one of the four reference cards; its cost gem and power number are applied when the remaining cards are made (not now).

## 5. Card design assumptions updated (H-ART-0084)
Director-accepted: compact resting cards are text-and-glyph only (no Beast art); expanded/detail view keeps full Beast artwork; Leaf Dart will use cost 2 and power 14 when produced; H3b (guided-fight hint) is an extra dock requirement with no placement assumed. Written layout proposal: `card_dock_layout_proposal.md`. DES-1..6 and ENG-1..5 stay tracked; no visual proof until ENG confirms viewport and dock constraints and DES resolves the interaction questions.
