# UX: Tamer creation and starter Beast

Status: GDD §3.2 (CA options list; P counts), §4.6 (₱300 CA, flow P/Q-B1). Built by ENG-006b (default theme, placeholder ids). Counts from `world/vs1_art_counts.md`: 2 bodies · 6 skin tones · 3 hair styles · 6 hair colours · 2 outfits · name. No accessories in VS-1. Appearance is cosmetic only; Tamers have no stats or levels (CA).

## Flow (P)
1. Register / log in (ENG-006a). A new account has no Tamer → **Tamer creation**.
2. **Appearance** (one screen, preview on the left, options on the right): body type, skin tone, hair style, hair colour, outfit. Every option is a stable id; defaults are preselected so "Next" is always possible.
3. **Name**: text field, live hints, "Check" is not needed (server answers on Create).
4. **Create** → server creates the Tamer at `region_ph_01` (spawn in PH_Hub).
5. **Starter Beast** (P, D-23, Q-B1): "Choose your first Beast" with the 3 starters (Flora/Terra/Venom: 01 Sprigdeer, 02 Mudhorn, 03 Hoodfang). Tap a card to inspect (element, role text, 3 card names); **Choose** → confirm "Buy PH_Sprigdeer for ₱300?" → payment (see `taming_purchase.md` §payment sheet) → the Beast is created `tamed`, L1.
6. The guided first battle is the first step of quest `quest_ph_m01` (a wild forest Beast, tutorial prompts); creation ends by starting M01, so the battle is defined once, in `quests/vs1_quests.md`.
7. Land in the hub with the Beast in the party.

Skip rule (P): the starter pick is **required** before leaving the hub (Q-B3 interim: capture needs a battle-ready Beast; encounter checks are off with none, CR-01). If payments are disabled the player may enter the world without a Beast and sees the persistent notice "Buy your first Beast when purchases open" (no encounters happen).

## Text wireframe: appearance
```
┌ Create your Tamer ───────────────────────────────────────────┐
│  [ preview, turn L/R ]     Body       ( ) A   ( ) B           │
│                            Skin tone  ○ ○ ○ ○ ○ ○             │
│                            Hair       ( ) 1 ( ) 2 ( ) 3       │
│                            Hair colour ○ ○ ○ ○ ○ ○            │
│                            Outfit     ( ) 1   ( ) 2           │
│  Name  [______________]  3–16 letters, numbers, _             │
│  [ Randomise ]                          [ Back ]  [ Create ]  │
└───────────────────────────────────────────────────────────────┘
```
## Wireframe: starter pick
```
┌ Choose your first Beast ─────────────────  ₱300 ┐
│ [01 art] Flora   [02 art] Terra   [03 art] Venom │
│  PH_Sprigdeer     PH_Mudhorn       PH_Hoodfang   │
│  ▲ Terra  ▼ Venom ▲ Venom ▼ Flora  ▲ Flora ▼ Terra│
│  Cards: Leaf Dart…  Horn Ram…      Venom Spit…    │
│            [ Choose this Beast ]                  │
│  Price ₱300 · you can't change the choice later   │
└───────────────────────────────────────────────────┘
```
Element hints use ▲/▼ plus the element name (`elements.md` §5). "Can't change later" because the initial Beast is one per account (P, Q-B1). Further Beasts come from capture.

## States and errors
| State | Behaviour |
|---|---|
| Create busy | button disabled, spinner, fields locked |
| `invalid_name` | "Name must be 3 to 16 characters, letters, numbers and _ only." (field stays focused) |
| name blocked by filter (TR) | "That name isn't allowed. Try another." — the reason is **not** revealed (no list leak) |
| `name_taken` | "That name is taken. Try another." |
| `invalid_appearance` | "Pick one option in every row." (should not happen with defaults) |
| Offline | keep selections locally, "Can't reach the game", Retry |
| Session expired | back to Login; selections are lost (P: acceptable) |
| App closed after Create but before starter | next login resumes at starter pick (server knows Tamer exists, no starter yet) |
| Payment pending / failed / cancelled | see `taming_purchase.md` states; the player stays on the pick screen with their choice kept |
| Payments disabled | "Purchases are not available yet." Continue-without-Beast path above |
| Starter list empty (`not_configured`) | "Starter Beasts are not available yet." |
Name rules and the blocked-term list are ENG/DES content (R-ENG-005): DES will supply the list in `data/` when ENG defines the file.

## Test cases (for ENG-006b / QA)
T-UX-TC1 default appearance + valid name → Tamer created. T-UX-TC2 name "ab" → hint before send. T-UX-TC3 duplicate name different case → `name_taken`. T-UX-TC4 kill app after Create → resumes at starter pick. T-UX-TC5 payment cancelled → can pick again. T-UX-TC6 double tap Choose → one purchase.
