# Tamer Center: functional spec for the playable demo (R-ENG D3, blocker 2)

Owner: DES. 2026-12-23. D-DES-078, H-DES-0088. **PROPOSED** (recovery times are PROPOSED D-28; items and prices are CLIENT-APPROVED). Subset of `trainer_center.md` that the demo needs. No new currency, price, mechanic or service. Server recovery already exists (migration 0011, ENG-017); this spec adds only the world interaction, the demo screen and the defeat return.

## 1. Place and interaction
- Building: exterior only, no interior map. Entrance tile **(45,50)** (director decision via ART AD-19, D-DES-078); building footprint x39–51, y42–49 is blocked; the entrance is enterable from the south (45,51) and the footprint is not enterable from it. Spawn (48,51) is 4 steps away.
- Interact: explicit **Interact** command when the Tamer is within reach (the existing `withinReach`, Chebyshev ≤ `REACH_TILES`) of (45,50). Walking onto the tile does not open anything by itself. Server validates the distance, as for NPCs.
- Interaction is refused during any battle, setup or pending encounter (same reason codes as NPC interaction).

## 2. Demo functions (mandatory)
| # | Function | Rule |
|---|---|---|
| TC-F1 | **Open the Tamer Center screen** | lists every owned Beast: name, level, HP bar, state badge Healthy / Damaged / Fainted / Recovering mm:ss (server state) |
| TC-F2 | **Recover** (one Beast) and **Recover all** | free; real time on the server clock: 30 s per damaged Beast, 2 min per fainted Beast (PROPOSED D-28), Beasts recover in parallel; a recovering Beast cannot enter a battle; timers survive closing the screen and logging out |
| TC-F3 | **Open the Collection and party screen** from the Center | button "Party" (the party screen itself is ENG D2) |
| TC-F4 | **Defeat return** | after a defeat the Tamer reappears on the entrance tile (45,50) (the only Center in VS-1); fainted Beasts stay at 0 HP; no Beast, BC or BE is lost; banner "Welcome back" (PROPOSED text) |
| TC-F5 | **Close** | returns to the world; a timer chip shows remaining recovery |

## 3. Shown but not available in the demo (no new functions)
- Healing Potion (500 BC, CA price): the item may be used from the party screen only if ENG's wallet flow exists; the **purchase** button is hidden. BC economy stays on HOLD (DD-1).
- Beast Candy (PHP 350, CA price): shown disabled with "Purchases are not available yet." (`payments_disabled`).
- Shop tab: not present.

## 4. States and text (PROPOSED wording, English)
| State | Text |
|---|---|
| All healthy | "Your Beasts are all healthy." (Recover disabled) |
| Recovery started | toast "Recovery started: PH_X, 00:30" |
| Recovery done | toast "PH_X has recovered." (also shown on next login as "All recovered") |
| Request refused (in battle) | "Finish your battle first." |
| Offline | "Can't reach the game. Recovery keeps running." |

## 5. Data (proposal; ENG owns the schema)
Anchor to store once ENG adds a field: `{ "id": "trainer_center_01", "region": "region_ph_01", "tile": [45, 50], "kind": "recovery" }`. Until then the tile lives in `documentation/design/world/tilemap/region_ph_01_tilemap_v2.txt` (letter `e`) and in this document. The ids keep `trainer_center` (README §1.5).

## 6. Acceptance tests
| ID | Test | Level |
|---|---|---|
| TC-1 | Interact from (45,51) and from (44,51): opens; from (40,60): refused `out_of_reach` | server |
| TC-2 | Footprint tile (45,49) refuses a step with `blocked`; entrance (45,50) accepts from (45,51) | server (verified rules-level by DES) |
| TC-3 | Two damaged + one fainted: timers 30 s, 30 s, 120 s in parallel | server |
| TC-4 | Logout during recovery; login after the time: Beasts healed | server |
| TC-5 | Recovering Beast refused in a battle | server |
| TC-6 | Defeat: Tamer appears on (45,50), Beasts fainted, nothing lost | server |
| TC-7 | Interact during a battle: refused | server |
| TC-8 | Screen shows the states of §4 and the disabled items of §3 | Godot |
| TC-9 | Walk spawn → entrance → open → recover → close in the browser build | browser journey |

## 7. Not decided here
Capsule shop and taming flow (R-ENG-023, director), Healing Potion purchase and BC economy (DD-1 HOLD), PvP healing, interior art. Painted building art is ART's.

## 8. Approved versus proposed (kept distinct)
| Element | Status |
|---|---|
| Beasts do not regenerate after battle; recovery happens at a Tamer Center and takes time | **CLIENT-APPROVED** (GDD §9) |
| Healing Potion 500 BC; Beast Candy PHP 350 (full restore) | **CLIENT-APPROVED** prices |
| Recovery durations 30 s per damaged Beast and 2 min per fainted Beast, recovery in parallel, recovering Beasts cannot battle | **PROPOSED** (D-28), not approved; tunable server config, the UI must not hard-code them |
| Defeat returns the Tamer to the entrance tile (45,50) | **PROPOSED** (CR-19 says "last Tamer Center visited") |
| Entrance tile (45,50) | **director-ordered** layout change (D-DES-078) |
| All texts in §4 | **PROPOSED** (`ui.tc.*` strings) |
