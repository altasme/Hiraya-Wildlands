# UI Mockup Plan (v0.2, PROPOSED)

Owner: ART. Approval gate: submit, wait for the director, then expand. Everything is labelled PROPOSED. Mockups are composited from approved static battlers, the SR-01 forest reference and procedurally drawn UI (0 credits); values are placeholders. v1 (dark wood) is superseded by NATUREBOUND FUTURISM (D-ART-021) and kept only as history.

## Milestone 2 — delivered for review (revision, 0 credits)
| File | Content |
|---|---|
| `ui/ui_moodboard_v2.png` | direction, painted-world anchors, palette, interface sample, principles, logo-slot note, “what this is not” |
| `ui/ui_colour_tokens_v2.png` | 11 directive tokens, derived tokens, measured contrast table, findings, 12 element medallions |
| `ui/ui_components_v2.png` | buttons (5 states + confirm/cancel/danger/ghost), tabs, nav, bars, AP, statuses, badges, toasts, tooltip, modal, card, elements, rarity, currencies, responsive table |
| `ui/ui_battle_mockup_v2.png` | desktop battle under current DES rules (Mudhorn Front, Sprigdeer Mid vs Sprigdeer Front, Hoodfang Mid) with dock, action cards, actions, log, turn order, target reticle, resisted hit |
| `ui/ui_battle_android_v2.png` | Android landscape battle (2340×1080, safe area, ≥126 px targets, compact plates, “More” actions) |
| `ui/ui_battle_3x3_exploration_v2.png` | 3×3 per side, up to 9 Beasts per side, **exploration only, not a DES rule** |
| `ui/ui_collection_mockup_v2.png` | light collection grid, Tamed vs Captured, detail, Tame, Harvest preview (permanent, hold, Cancel default) |
| `ui/ui_wallet_mockup_v2.png` | BC and BE cards, activity, closed withdrawal, purchase history |
| `ui/ui_brand_test_v2.png` | logo + painted forest + UI side by side (creative test), logo findings |
| `ui/*.py` | `ui2_kit.py` plus `make_v2_*.py` generators |

## Honest weaknesses of v2
Stand-in fonts; the logo's transparency is a rough blob so it only works on dark green or the painted background; card art is a placeholder; battle VFX are crude composites of the existing textures; only the battle has an Android layout so far; the 3×3 view has tiny plates and needs a tap-to-inspect pattern; teal and gold fail text contrast on light and are used only for non-text; nothing is tested on a phone; glow and shadow effects must be pre-baked for mobile performance (not verified).

## Outstanding design decisions (director)
Approve NATUREBOUND FUTURISM; supply the logo; confirm font family; confirm rarity colours and the BC/BE icons; decide whether the battle dock stays dark green or goes ivory; whether to pursue 3×3 (needs DES).

## Technical validation required before ENG implementation
Contrast and legibility on real Android panels (outdoor brightness); touch-target and safe-area test on 20:9 and 16:9 phones; font licence, ₱ glyph, Godot import; 9-patch scaling at 2.625 px/dp; baked glow/shadow textures vs runtime cost; colour-blind simulation of the 12 elements on the final icons; 3×3 readability at phone size.

## Next (after approval, not started)
Capture and taming flow, starter pick, Trainer Center, harvest result, referral dashboard, open-mode withdrawal (only if DES unblocks), login/main menu with the logo, Android layouts for the remaining screens, then the production asset set and ENG handoff (`client/assets/ui/` with theme and manifest).

## Dependencies
**DES:** capsule source and appearance (KI-DES-026); 3×3 / party size / targeting / AP rules; quest tracker (KI-DES-023); settings flow; referral privacy (KI-DES-025); Q-E1/Q-A1/Q-P1; the Hoodfang rarity example (docs say Rare, data says Common; mockups follow data); the full battle action list. **ENG:** theme import, 9-patch, `ui/` validator rules, font import, phone reflow and safe areas, `art.battler` support (R-ART-011). **Director:** a true-alpha logo cutout and emblem/wordmark variants for light surfaces.
