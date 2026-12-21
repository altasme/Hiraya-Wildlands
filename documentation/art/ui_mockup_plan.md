# UI Mockup Plan (v0.1, PROPOSED)

Owner: ART. Approval gate (director addendum): present direction and first mockups; expand only after approval. Mockups are composited from approved static battlers, the SR-01 forest reference and procedurally drawn UI. All values are placeholders.

## Milestone 1 (delivered for review, 0 credits)
| File | Content |
|---|---|
| `ui/ui_moodboard_v1.png` | direction, materials, anchors, “what we are not making” |
| `ui/ui_components_v1.png` | colour tokens + contrast, buttons, tabs, bars, status chips, modal, tooltip, toasts, card, 12 element icons with colour-blind simulation, rarity gems, currency icons, capsule placeholder |
| `ui/ui_battle_mockup_v1.png` | Mudhorn (Front) and Sprigdeer (Mid) vs Sprigdeer (Front) and Hoodfang (Mid); rows, plates, AP, 3 cards (one selected, one locked), actions, log, turn order, reticle, resisted-hit feedback with static VFX textures |
| `ui/ui_collection_mockup_v1.png` | collection grid (Tamed vs Captured), Beast detail with Tame, locked actions, Harvest confirmation preview |
| `ui/ui_wallet_mockup_v1.png` | BC and BE cards, activity, closed withdrawal, purchase history |
| `ui/*.py` | generators (`make_battle_mockup.py`, `make_component_sheets.py`, `make_screen_mockups.py`, `ui_kit.py`) |

## Known weaknesses in v1 (honest list)
Stand-in fonts; card art is a tinted placeholder; the battle VFX are crude composites of the existing textures, not the final effect set; Sailback/Sparkeel portrait crops are weak in the grid; the 3-chips-plus-AP plate layout is tight; nothing tested on an Android phone; Hoodfang “Common ₱300” follows `data/beasts` while DES doc examples show it as Rare; BE/PHP appears nowhere by design.

## Milestone 2 (after approval, not started)
Capture and taming flow; starter pick; Trainer Center; harvest result; referral dashboard; withdrawal open mode (only if DES unblocks); then asset production per `ui_asset_inventory.md`; then ENG handoff. Moodboard images with generation (optional, 4–6 credits) only on request.

## Dependencies
**DES:** capsule source/appearance (KI-DES-026), rarity names are CA but visuals are ours, quest tracker flow (KI-DES-023), settings flow, referral privacy (KI-DES-025), Q-E1/Q-A1/Q-P1 for open withdrawal, Beast cards beyond the three starters. **ENG:** 9-patch/theme import, `ui/` validator rules, font import, battle layout reflow for 16:9 to 20:9 phones, `art.battler` support (R-ART-011).
