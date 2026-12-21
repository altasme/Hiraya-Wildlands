# UI Asset Inventory and Production Estimate (v0.2, PROPOSED)

Owner: ART. **Estimates only, no assets produced yet beyond the review mockups.** Approach: build UI chrome as 9-patch textures from a small procedural + painted pipeline; icons as a hand-checked set. Credit use: **0 spent on UI so far** (52 of 250 overall). Generated art would only be used for textures/ornaments/key illustrations, never for text, and only after approval; each credit figure below is a guess to be refined by a test.

| Group | Items | Count (approx) | Method | Credits (est.) | Status |
|---|---|---:|---|---:|---|
| Panel / frame 9-patches | white card, secondary, dark panel + corner ticks, warning, modal with header, tooltip, toast, list row, tile frame | 9 | procedural; shadows pre-baked, glow line as a stretched texture | 0–2 | mockup only |
| Buttons | 5 states × 2 sizes + hold-ring | 11 | procedural | 0 | mockup only |
| Tabs, dividers, studs, scrim | | 8 | procedural | 0 | mockup only |
| Bars and pips | HP (light and dark), EXP, AP teal hexagons, hold ring | 7 | procedural | 0 | mockup only |
| Element icons | 12 × (24/40/72) | 12 base | drawn vector + check | 0–6 if painted | **12 drawn in mockup** |
| Rarity gems | 5 | 5 | drawn | 0 | drawn in mockup |
| Status glyphs | 6 + overflow | 7 | drawn | 0 | drawn in mockup |
| Currency icons | BC, BE (+ small) | 4 | drawn/painted | 0–2 | drawn in mockup |
| Action/system icons | attack, defend, switch, move, flee, menu, back, lock, check, clock, eye, warn, copy, share, settings, etc. | ~40 | drawn | 0–8 | PLAN |
| Capsule item icon | **TBD appearance** | 1 | blocked: DES/director | – | blocked |
| Card frames and cost gem | 5 rarity frames × 2 sizes | 10 | procedural + painted | 0–5 | PLAN |
| Card art | 24 cards (3 per Beast × 8) | 24 | **not decided**: could reuse VFX tinting or generate | 24–48 | not planned; separate approval |
| Beast portrait fixes | Sparkeel head crop needs a re-crop (mock shows a thumb dominated by empty space) | 1 | script re-crop, 0 credits | 0 | to do |
| Menu/login key art | main menu scene, logo lock-up | 2 | generated + comp | 6–12 | PLAN, needs a title decision |
| Tamer creation UI | slot frames, colour swatches | ~10 | procedural | 0 | blocked by ART-005 |
| Map/minimap UI | frame, markers, region icons | ~20 | drawn | 0–6 | blocked by ART-013 |
| Fonts | Marcellus + Noto Sans [VERIFY] (replaces the v0.1 Alegreya proposal) | 1 | licence check + Godot import | 0 | PLAN |
| VFX for UI feedback | reuse `client/assets/vfx/textures` | 10 | already built | 0 | done |

Estimated total (very rough): ~200 UI image files; **0–30 credits** excluding card art; **24–48 more** if card art is generated. Time not measured; previous measured rates (generation seconds only) do not include review. ENG handoff format (PROPOSED): `client/assets/ui/` with `theme.tres`, 9-patch PNGs with margins recorded in `_ui_manifest.md`, `icons/<name>_<size>.png`; names stable and lowercase. **ENG's validator (`tools/validate_assets`) does not yet know the `ui/` folder (dependency).**

v0.2 additions: logo-derived brand assets (logo received: `documentation/art/brand_source/hiraya_logo_v1.webp` (game copy: `client/assets/brand/hiraya__logo_v1.png`, lossless PNG); still needed: a true-alpha cutout for light surfaces, a compact emblem and a small wordmark for headers, from the original art); Android layout variants for each screen (design time, no credits); two-density icon sets (1x and 2x, for 2.625 px/dp phones); luminous-line texture (1) and facet-pattern overlay (1). Production waits for director approval (D-ART-021).

## v0.3 additions (H-ART-0056, PROPOSED)
| Asset | Status | Notes |
|---|---|---|
| `ui/ui_vfx_corrections_v2.png` | mockup done | DES C1-C14 presentation (status strip, Defend/Guard, Use Capsule, faint, party dimming) |
| Status icons (guard, defend, empower, poison, burn, slow, stun) 7 x 64 px | spec only, not built | shapes in the mockup; build after approval |
| Battle background x3 concepts, 1 chosen + final | NOT started | needs credit approval; replaces the SR-01 forest crop as battle backdrop; no final environment batch before approval |
| `concepts/battle_bg/battle_bg_concept_a/b/c.png` | concepts done (3 credits) | A recommended; no final yet |
| `ui/ui_battle_mockup_v3.png`, `ui_battle_android_v3.png`, `ui_battle_bg_compare_v3.png` | mockups done | 3 slots per side |
| `brand/hiraya__logo_cutout_v1.png` | PROPOSED, ragged edges | cutout of the supplied logo |
| `ui/ui_battle_3x3_desktop_v3.png`, `ui_battle_3x3_android_v3.png`, `ui_battle_3x3_bg_compare_v3.png` | mockups done (PROPOSED, pending DES review) | 3x3 per side, 18 positions; not a combat rule |
| `battlefield_production_plan.md` + `ui/ui_battle_*_v4.png`, `ui_battlefield_zones_v4.png` | plan + mockups (PROPOSED) | background A approved as direction; final layers `bg_forest__*` and `stage__shadow` NOT built, awaiting plan + credit approval |

