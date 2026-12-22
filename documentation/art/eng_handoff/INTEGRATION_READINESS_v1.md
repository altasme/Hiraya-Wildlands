# ART integration-readiness report for ENG's first playable battle (H-ART-0107)

Status vocabulary kept separate: produced / imported / integrated / visually reviewed / device-verified. Nothing below is imported, integrated or device-verified. 0 credits spent; 153 left; none requested. Holds from the director (2026-12-22): no forest proof, no river/cave production, no more Beast redesign or VFX, no replacement of approved assets, handoff drafts uncommitted.

## 1. What ENG can integrate immediately
| Item | Where | Notes |
|---|---|---|
| **Eight approved Beasts** (battler, portrait, card; Stinkbloom masks) | `client/assets/beasts/beast_ph_0N/` | already in the repo with committed `.import`; manifest `eng_handoff/APPROVED_BEAST_MANIFEST.md` (sizes, hashes, import keys all match spec); `validate:assets` = 0 errors, 8 warnings. The loader lists only 01 and 02 (`BATTLER_SPECIES`, D-ENG-034): widening it is ENG's decision |
| Anchors for the approved battlers | `documentation/art/battler_anchor_spec.md` | fractions per Beast |
| **Tier 0 forest backdrop (stand-in)** | `production_pilot/env_tier0/battle_bg__hab_forest_v0.png` + README | 1920x1080 RGBA; ENG chooses the copy path (see README; the current loader path `battle_default.png` is missing from the repo and fails the naming rule if added as is) |
| Existing VFX textures, ring ground, brand and fonts | `client/assets/vfx`, `brand`, `fonts` | VFX prototype covers Sprigdeer and Mudhorn only |
| **Batch 1 candidates** for side-by-side tests | `production_pilot/batch1/` + `MANIFEST.md`, `ENG_INTEGRATION_PACKAGE_BEASTS_v1.md` | kept separate from approved files; nothing replaces anything |

## 2. What is missing for the first playable battle
| Gap | Needed? | Owner | Can stay placeholder? |
|---|---|---|---|
| A backdrop file at the loader path | yes, otherwise no backdrop | ENG places Tier 0; ART licence row on request | Tier 0 stand-in is enough for the first prototype |
| Final forest / river / cave backdrops | not for first battle | ART, held | yes (Tier 0 or flat colour); river/cave battles can reuse forest stand-in |
| Ability card art (Option A kit, 25 cards) | no, text buttons work | ART with DES/ENG rulings | yes, text buttons |
| Element icons, status icons, UI skin, `ui/` folder | helpful, not blocking | ART (held to later batches) | yes, ENG placeholder glyphs and the placeholder kit |
| HP bars, row labels, layout spacing (R-ENG-015) | yes | DES/ENG | not ART |
| Per-Beast VFX beyond Sprigdeer/Mudhorn | no | held by the director | yes, neutral hit/cast cues |
| Tamer and NPC art | not for a battle scene | ART, held | yes |
| Stinkbloom masks if the candidate battler is chosen | only then | ART | n/a for the approved file |
| Per-Beast anchor confirmation on the real screen | yes | ENG tests, ART adjusts anchors | no |

## 3. What ART must fix, from actual ENG findings
**No ENG findings have been received yet** (nothing integrated, so nothing to fix). Defects ART has found itself and already fixed: the backdrop was RGB (validator demands RGBA) and now is RGBA. Predicted, not confirmed (will be fixed only if ENG reports them as display or direction defects): edge look of dark sprites at real row heights; Sparkeel candidate anchor (tail tip is lowest point); Stinkbloom candidate vs existing masks; Tier 0 backdrop softness on device.
Process: ENG reports per cell (Beast, row, file, screenshot, severity); ART fixes only defects that stop correct display or the agreed direction; no new redesign cycle without a concrete issue.

## 4. What can safely stay placeholder for the first prototype
Backdrop = Tier 0 stand-in for every habitat; ability cards = text buttons; UI icons and skin = ENG placeholders; battle VFX for the six Beasts without VFX = neutral cues; card backgrounds on Beast cards (Batch 1 candidates) = placeholders; portraits can use approved files; Tamer and NPC figures = placeholder kit; Hub, Tamer Center, region tiles = placeholder kit (not part of a battle-only milestone).

## 5. Open points that need ENG or DES (not blockers for a first battle)
Stage height (599 vs 813/1080), Mid sprite covering the Back HP bar (R-ENG-015), battle scale per row, whether the loader widens to all eight, physical Redmi 14C availability.
