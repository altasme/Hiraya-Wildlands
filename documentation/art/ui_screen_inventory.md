# UI Screen Inventory (v0.2, PROPOSED)

Owner: ART. Functional source for every row is the DES doc named; ART adds only visual treatment. Status legend: **MOCK** = mockup produced for review; **PLAN** = documented, no mockup yet; **DEFERRED** = the game flow itself is deferred or undefined, so ART does not design it yet. Nothing is implemented or approved. ENG implemented some screens with the default Godot theme (ENG-006b, 011, 016, 017); this is the visual layer to apply later.

| # | Screen | DES source | Status | Notes / open dependencies |
|---|---|---|---|---|
| 1 | Login / register | `tamer_creation.md` §flow 1 (ENG-006a) | PLAN | Main menu and login art direction; no DES wireframe |
| 2 | Tamer creation (appearance, name) | `tamer_creation.md` | PLAN | Needs ART-005 Tamer paper-doll art; counts PROPOSED (2 bodies, 6 skin, 3 hair, 6 hair colours, 2 outfits) |
| 3 | Starter Beast pick + ₱300 confirm | `tamer_creation.md`, `taming_purchase.md` | PLAN | Uses Beast cards 01/02/03, ▲/▼ element hints with names |
| 4 | Battle interface | `combat_rules.md` CR-05/06, `capture.md` | **MOCK** `ui_battle_mockup_v2.png` (+ `ui_battle_android_v2.png`, `ui_battle_3x3_exploration_v2.png`) | Static battlers + VFX only. Capsule button shown as disabled, art TBD. 3×3 / 9-per-side layout is exploration only (DES must resolve party size, targeting and AP first) |
| 5 | Capture (capsule panel, chance band, result) | `capture.md` | PLAN | **Capsule appearance and source unresolved (KI-DES-026): placeholder only.** Chance shown as a band, not a number |
| 6 | Taming purchase (confirm, waiting, success, errors) | `taming_purchase.md` | PLAN | Server price; one sheet reused for starter and Beast Candy |
| 7 | Beast collection + Beast detail (Tamed vs Captured) | `taming_purchase.md`, `harvest.md` | **MOCK** `ui_collection_mockup_v2.png` | Captured = “can't battle yet”; Harvest unlocks at L10 |
| 8 | Harvest confirmation (permanent, hold to confirm, result) | `harvest.md` | PARTIAL in the collection mock; PLAN for result screen | Must show Beast, rarity, level, BE, permanence, not recoverable; BE reward from server; ₱ reference value labelled “not a payout” |
| 9 | Trainer Center (recovery, Healing Potion, Beast Candy) | `trainer_center.md` | PLAN | Shop tab reserved and empty; potion on fainted Beast unresolved (KI-DES-026) |
| 10 | Wallet (BC and BE) | `wallet.md` | **MOCK** `ui_wallet_mockup_v2.png` | Separate icons and colours; no PHP figure for BE (Q-E1) |
| 11 | Purchase history + receipt detail | `purchase_history.md` | **MOCK** (list in wallet mock); receipt detail PLAN | Statuses with glyphs; no “total spent”; refund wording Q-P2 |
| 12 | Withdrawal | `withdrawal.md` | **MOCK** closed mode; open mode PLAN (blocked) | Open mode blocked by Q-E1, Q-A1, Q-P1; **no rate or example amount anywhere** |
| 13 | HIRAYA NETWORK (referral) | `referral_dashboard.md` | PLAN | Wording rules (no income promises, no leaderboard); privacy open (KI-DES-025); legal review flagged by DES |
| 14 | Quest journal and progression | `handoff/design.md` R-DES-008 | **DEFERRED** | Quest system deferred (D-DES-023); no tracker flow (KI-DES-023). Tamer progression has no stats or levels (CA) |
| 15 | Card collection and card details | `cards.md`, collection mock | PLAN | Per-Beast equipped cards, no deck (CR-07). Card art not produced |
| 16 | Inventory and items | `trainer_center.md` | PLAN | VS-1 items only: Healing Potion, Beast Candy, capsule (TBD) |
| 17 | World map and minimap | `world/vs1_region.md` | PLAN | ENG region layout is a placeholder (KI-ENG-021); needs ART-013 forest proof first |
| 18 | NPC interaction and dialogue | R-ART-004 | PLAN | NPC portraits per DES counts; dialogue text DES |
| 19 | Settings, system notifications, offline/error | `ux/README.md` shared rules | PLAN | Toast spec exists; Settings has no DES flow |

Every screen must provide the DES states: loading, empty, normal, busy, error, offline, success (README rule 2). Feature flags `payments_enabled`, `withdrawals_enabled` show the disabled states, not errors.

v0.2 note (D-ART-021): all MOCK rows now use the NATUREBOUND FUTURISM light theme; the v1 dark-wood mockups are superseded. Android landscape has its own battle layout (`ui_battle_android_v2.png`); the other screens still need deliberate Android layouts (PLAN).
