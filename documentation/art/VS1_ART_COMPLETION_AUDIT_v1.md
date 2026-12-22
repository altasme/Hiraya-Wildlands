# VS-1 art completion audit and asset completion report, baseline v1 (H-ART-0117)

Directive: "VS-1 playable prototype completion" (director, 2026-12-22, ART D-ART-069). This is the audit (step 1), the first completion report, the resource gap with alternatives, and the parallel-work position. **Credits: 0 spent, 153 untouched. Nothing generated. VS-1 is NOT complete and this document does not declare it so:** final acceptance needs an integrated playable build and real platform validation (Windows, Redmi 14C), none of which exists yet. Inventory evidence: `documentation/art/audit/VS1_ART_INVENTORY_v1.json` and `approved_beasts_validation_v1.json` (scripts alongside). Dependencies: `DEPENDENCY_REGISTER_v1.md`.

## 1. Asset completion report (state of every VS-1 art area)
Status words are kept apart: produced / imported (committed `.import`) / integrated (loaded by the game) / visually validated in the game / device-verified.
| Area | Required for VS-1 | Delivered | Where | Imported | Integrated | Validated in game | Device | Placeholder or missing |
|---|---|---|---|---|---|---|---|---|
| Beast battlers, portraits, cards | 8 x 3 | **24 approved files** (battler 369x376 ... 718x376; portrait 512x512; card 512x720) | `client/assets/beasts/beast_ph_01..08/` | yes (`compress/mode=0`, premult off, mipmaps on) | desktop battle scene (ENG), render under xvfb only | ENG screenshots only, heavy Beast overlap is the layout issue not an art defect | **no** | 8 rig/parts warnings are obsolete (D-ART-015, R-ART-011, ENG file); masks and Stinkbloom masks exist for the approved file only |
| Beast candidates (Batch 1) | not required | 24 candidates, not approved | `client/assets/_candidates/` (review tool only) | yes, excluded from export | no (by design) | - | - | stay separate; no approved asset replaced |
| Combat VFX | per DES mechanics, 12 element sets, cues | 11 neutral textures; recipes only for Sprigdeer and Mudhorn | `client/assets/vfx/textures/` | yes | yes (ENG, partial) | partial | no | element VFX recipes for the other six Beasts and cues not made (frozen by director until now) |
| Combat card visuals | 24 + Basic Attack | **none in client**; four Option A reference cards exist as layout mock-ups only (`documentation/art/ui/`) | - | - | - | - | - | blocked: card interaction and layout (DES-1..6 rulings restated in D-DES-062, ENG-1..5 feasibility, device); card art source undecided (reuse or generate) |
| Battle backgrounds | 3 (forest, river, cave) | 1 stand-in (forest, 1920x1080 RGBA, from concept A) | `documentation/art/production_pilot/env_tier0/` | **no** | **no** (loader path `assets/environments/battle_default.png` does not exist) | - | - | river and cave not started (held); forest is a stand-in |
| World: region, 3 habitats, ground, paths, vegetation, rocks, water, details | full kits | **none final**; 6 placeholder ground tiles and a Tamer rig in the pipeline kit | `client/assets/_pipeline/placeholder_kit/` (not shipped) | - | no | - | - | all to produce |
| Landmarks and discovery props | Tamer Center, Cave Gate (2 states), footbridge, Eel Pool, Glimmer Hollow | construction sketches and dimension sheets only | `documentation/art/concepts/prototype_phase3/` | - | - | - | - | all to produce; placement rules ruled by DES (D-DES-062), ENG confirmation pending |
| NPC Tamers (Scout, Angler, Prospector, Warden), Warden portrait | 4 sprites, 1 portrait | designs accepted as baseline; construction sketches | same | - | - | - | - | all to produce; flattened vs layered undecided |
| Player Tamer layers | 2 bodies, 3 hair, 2 outfits | placeholder `body_ph_a`, hair, outfit only | pipeline kit | - | - | - | - | to produce |
| World objects, signs, interaction indicators | as needed | none | - | - | - | - | - | DES: signposts optional, no art if a sign tile exists; indicators are UI marks |
| UI kit (buttons, bars, icons, frames, ~200 files) | per UI inventory | mock-ups and drawn vectors only | `documentation/art/ui/` | - | - | - | - | to produce (mostly procedural, 0 to 30 credits per inventory); capsule item icon blocked (DES/director) |
| Brand logo | 2 | 2 PNG | `client/assets/brand/` | **no `.import` committed** | menu use unknown | - | - | ask ENG whether the editor generates them |
| Font | 1 | `ui_symbols.ttf` | `client/assets/fonts/` | - | - | - | - | font licence [VERIFY] still open (ui_asset_inventory) |
| Licence records | one row per asset | rows for the pipeline kit, Beasts, candidates, VFX, brand | `client/assets/_licenses.md` | - | - | - | - | rows needed for every new asset |

## 2. Validation evidence for what exists (0 credits, read-only)
- Inventory: 107 PNG files under `client/assets` (44 pipeline/placeholder, 26 approved Beast files, 24 candidates, 11 VFX, 2 brand), all 8-bit RGBA outside the pipeline kit. `npm run validate:assets`: 64 files, 0 errors, 8 warnings (obsolete rig/parts, ENG-owned).
- Approved Beasts (26 files: 24 images plus 2 mask files): every portrait is 512 x 512 and every card 512 x 720; each battler and portrait has one connected component (portraits 06 and 08 have two, the cropped body, as designed), no islands under 100 px, transparent border 8 px (battlers) and 4 px (portraits); total 11.0 MB on disk (texture memory on the Redmi 14C unmeasured).
- **New finding (KI-ART-014, minor):** 15 of the 16 battler and portrait files carry 435 edge pixels in total whose RGB is the generation key colour (#FF00FF) at alpha 15 or lower (about 6 % opacity at most); none inside the art. Invisible in normal drawing, but mipmaps with straight alpha can tint very thin fringes. **No file was touched.** A 0-credit clean-up (set RGB of near-zero-alpha pixels to the nearest solid colour) would change approved files and needs the director's approval, with ENG re-import.
- Not validated anywhere: readability at real gameplay sizes (device), contrast on real environments (no environments exist), import cost and frame time on the phone, any combat card, any world asset.

## 3. Resources: required scope versus the 153 credits (no scope reduction)
Basis: `vs1_credit_estimate_v2.md` (P0, written against a larger balance) adjusted to 153, the NPC comparison (flattened N-B at three facings 15 / 19 / 24; layered A1 29 / 36 / 47) and the unapproved card-art line (24 / 36 / 48; the inventory says "not decided: reuse or generate"). All PROPOSED; the only measured rate is 1 credit per generated image, and yield per image is unmeasured because the proof set was deferred.
| Scenario | Credits min / expected / max | Balance against 153 (min / expected / max) |
|---|---|---|
| P0 as written (layered NPCs, no card art) | 140 / 193 / 246 | +13 / gap 40 / gap 93 |
| P0 with flattened NPCs (N-B, 3 facings), no card art | 125 / 173 / 222 | +28 / gap 20 / gap 69 |
| P0 as written plus generated card art | 164 / 229 / 294 | gap 11 / gap 76 / gap 141 |
| P0 flattened NPCs plus generated card art | 149 / 209 / 270 | +4 / gap 56 / gap 117 |
A further 25 % retry stress adds up to about 60 credits to the maximum column. At the inventory's $0.08 per credit, the expected gaps are about $1.60 to $6.10 and the maximum gaps $5.50 to $11.30. The expected case for the full scope **does not fit in 153.**
**Alternatives for the director (none applied; no scope silently cut):**
1. **Top up the credit allowance** by about 40 to 80 credits for the expected case (up to about 140 for the maximum).
2. **Stage the release** within the 153 in this order: forest proof then forest kit, hub and Tamer Center, Cave Gate, NPC pilot, river, cave, backdrops; request the top-up before the stage that would exhaust the balance (the balance is reached around backdrops; step list in `vs1_credit_estimate_v2.md` section 3). Scope stays the same; only the approval is sequenced.
3. **Card art without generation** (design option, needs DES and the director): resting cards need no Beast art (D-DES-062 ruling 6); expanded cards could use the approved portrait crops and element tints, which costs 0 credits and changes what a card shows.
4. **External or purchased assets**: not authorised; style, licence and consistency risk with the approved Beasts; ART does not recommend it.
5. **Flattened NPCs** (N-B) lower the gap by about 20 credits (director's ruling, see the comparison).
Decision needed: which of 1, 2, 3 and 5, and when. Until then ART stops only the generation-dependent packs and continues the rest (section 4).

## 4. Parallel work (approved, 0 credits) and what is stopped
Running now: this audit and the dependency register; validation sweep of the approved Beasts (done); coordination follow-ups to ENG (R-ART-038, R-ART-037) and DES (R-ART-036 answered, D-DES-062); updates to the DES and ENG rows in ART's handoff. Ready to start on request without any credit: procedural UI parts (bars, pips, frames, icons) after ENG confirms UiScale and import conventions; procedural clean-up of near-zero-alpha key colour (needs approval); Tier 0 river backdrop stand-in (held by D-ART-059/060, needs the director's go-ahead). Stopped, waiting for the director: every generation step (forest kit onwards, NPC painting, card art, backdrops). Blocked by another department: bulk cards (DES and ENG rulings, then device), Tamer Center exterior (ENG confirmation of D-DES-062 placement), NPC frame and facings (ENG), ground method (ENG).

## 5. Final acceptance (not claimed)
Required before ART calls any of this done: assets imported and rendered in an integrated playable build, checked in their real gameplay contexts, validated on Windows and on a physical Redmi 14C by ENG with evidence, with no placeholder dependency left. Currently: none of that exists for world, NPC, card or backdrop art, and the Beasts are integrated on desktop render only.
