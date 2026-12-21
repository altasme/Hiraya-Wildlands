# UX: Trainer Center (recovery, Healing Potion, Beast Candy)

Status: GDD §9 (items and prices CA; recovery time TBD → P D-28). Exterior only in art (R-ART-004); the Center is a screen opened by interacting with the building. Defeat returns the player to the last Trainer Center visited (CR-19).

## Recovery (P)
Beasts do not regenerate after battle (CA). At the Center the player may **Start recovery** for chosen Beasts: free, takes real time, runs while the player plays on (P): **30 s per damaged Beast, 2 min per fainted Beast**; queue is per Beast and runs in parallel (P, TBD). When finished the Beast is at full HP; completion is stored on the server (survives logout).

### Flow
1. Interact with the building → Trainer Center screen listing party and collection Beasts with HP bars and state badges (Healthy / Damaged / Fainted / Recovering mm:ss).
2. Tap **Recover all damaged** (default) or select Beasts → **Start**.
3. The screen can be closed. A small timer chip appears on the party bar; a toast when done.
4. Beasts in recovery can't enter battle (P). Items shorten it: Beast Candy (₱350) restores a Beast fully at once; Healing Potion (500 BC) restores 30 % of max HP to a Beast that is **not fainted** (P, interim: a potion cannot revive a fainted Beast; the GDD is silent, so this is a client question, see KI-DES-026).

## Wireframe
```
┌ Trainer Center ──────────────────────────────── BC 1,250 ┐
│ PH_Sprigdeer L7  HP ▓▓▓░░ 30/46   Damaged     [ Recover ] │
│ PH_Mudhorn  L7  HP ░░░░░ 0/50    Fainted     [ Recover ] │
│ PH_Hoodfang L6  HP ▓▓▓▓▓ full    Healthy                  │
│ PH_Sailback L5  Recovering 00:42                           │
│ [ Recover all (2) ]                                        │
│ Items:  Healing Potion ×2 (heals 30%)   Beast Candy ×0     │
│         [ Buy Potion 500 BC ]     [ Buy Candy ₱350 ]      │
└────────────────────────────────────────────────────────────┘
```

## Items
| Item | Price | Effect | Pay with | Status |
|---|---|---|---|---|
| Healing Potion | 500 BC | heals 30 % of max HP (P) | BC (earned in play) | price CA |
| Beast Candy | ₱350 | full restore | PHP, same payment sheet as `taming_purchase.md`; counts for referral commission (CA) | CA |
Using an item: pick the Beast → "Use Healing Potion? 30 → 46 HP" (the server computes; the client shows the result after). Potions may be used outside battle at the Center and, P, in the party menu in the world. In battle: not in VS-1 (N5, CR-06).

## States and errors
| State | Text (P) |
|---|---|
| All Beasts healthy | "Your Beasts are all healthy." Recover disabled |
| Not enough BC | "Not enough BC (need 500, you have 320)." Buy disabled |
| `payments_disabled` | Candy disabled: "Purchases are not available yet." |
| Item has no effect (Beast already full) | "PH_X is already at full health." no item consumed |
| Potion on a fainted Beast | disabled: "PH_X has fainted. Use the Trainer Center or Beast Candy." (P, KI-DES-026) |
| Potion on a damaged Beast that is recovering | allowed; the recovery timer is recalculated from the new HP (server) |
| Offline | "Can't reach the game. Recovery keeps running." The server clock decides, not the device |
| Defeated in battle | arrive at the last Center with the Beasts fainted; a "Welcome back" banner (no penalty, CR-19) |
| Recovery complete while away | next login shows "All recovered" |

## Rules to keep
- Time is server time. Changing the phone clock changes nothing.
- No premium shortcut other than the CA Beast Candy (no new paid speed-ups; adding one is a client decision).
- A capsule shop may share this building later (DES-008 price TBD): the screen has a **Shop** tab reserved but empty in VS-1 if capsules are sold elsewhere (TBD, GDD §9 only lists recovery items).

## Test cases
T-UX-TR1 two damaged + one fainted → timers 30 s, 30 s, 2 min in parallel. T-UX-TR2 close app → done on reopen. T-UX-TR3 Potion with 320 BC → disabled. T-UX-TR4 Candy purchase → full HP after payment confirmed. T-UX-TR5 defeat → arrive with fainted Beasts, no loss.
