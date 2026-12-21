# UX: Capture with an Essence Capsule

Status: GDD §5.5, `combat_rules.md` CR-16. Capsules are **activated during the capture process, not thrown** (CA). Capture happens inside a wild battle (P). Chance formula, price and capsule count are server/data (P/TBD).

## Flow (P)
1. In a wild battle, on a player Beast's turn the action bar shows **Capsule** next to Cards, Defend and Flee. It uses the Beast's turn, no AP (CR-16).
2. Tap **Capsule** → target picker if two wild Beasts (otherwise skipped) → a chance hint panel.
3. **Confirm** → server rolls (`capture` stream) → result animation.
4. Success: "PH_Hoodfang was captured!" → battle ends as a capture victory; the result screen lists the Beast (level kept) and EXP. Failure: "It broke free!" → the wild Beast's turn continues.
5. Captured Beasts are `captured`: they go to the collection and **cannot battle until tamed** (CA); the result screen shows a tame button (→ `taming_purchase.md`) and a "Later" button.

## Chance hint (P, §14.5 "capture chance hint")
Shows a **band**, not the exact roll: "Low / Fair / Good / Very good" from the server's chance (thresholds 5–24 / 25–49 / 50–74 / 75–95). The hint updates when the wild Beast's HP changes. Also show a HP bar so the player sees that weakening raises the chance. The exact percentage is not shown (avoids rigid min-max; showing exact numbers is TBD, a client taste question).

## Wireframe
```
┌ Battle ───────────────────────────────────────┐
│ [your Beasts]               [wild PH_Hoodfang]│
│                                 HP ▓▓░░░ 28%  │
│ Actions: [Cards] [Capsule x3] [Defend] [Flee] │
└───────────────────────────────────────────────┘
Capsule panel:
 ┌ Use an Essence Capsule? ─────────────────┐
 │ Target: PH_Hoodfang (Venom) L6            │
 │ Chance: Good   ▓▓▓▓▓▓▓░░░                 │
 │ Capsules left: 3     Uses this turn       │
 │        [ Cancel ]   [ Use capsule ]       │
 └───────────────────────────────────────────┘
```

## States and errors
| State | Behaviour |
|---|---|
| No capsules | Capsule button disabled, label "No capsules"; tooltip "Buy capsules at the shop" with the shop location (price TBD, DES-008) |
| Collection full (`collection_full`) | button disabled, "Your collection is full (100 Beasts)" |
| Target is an NPC Tamer's Beast | the button is hidden in Tamer battles (never capturable, CR-16) |
| Request sent | panel locked, a neutral activation cue of constant length; the server result decides (never optimistic). Appearance of the capsule: `vfx_review.md` §5 (Q-V1), nothing is thrown |
| Failure | "It broke free!", capsule count reduced, battle continues; no extra delay > 1.5 s |
| Disconnect during capture | on reconnect the battle snapshot shows the real result (§8.11); the capsule is never refunded or lost twice (idempotent per command seq) |
| Wild battle expired while away | counted as flee (§5.6), no capture |
| Player has no tamed Beast | cannot be in battle at all (Q-B3 interim), so no capture UI |

## Rules to keep
- The result is never decided or predicted on the client. The animation plays only after the response.
- The capture log is TR (chance and roll stored); the player never sees the roll.
- One capsule per action; no auto-repeat.
- A capture success gives EXP as if defeated (N11); say so in the result list ("Captured counts as defeated").

## Test cases
T-UX-CA1 capture success → result shows `captured` Beast at its level and tame button. T-UX-CA2 failure → battle continues. T-UX-CA3 no capsule → disabled. T-UX-CA4 full collection → disabled with text. T-UX-CA5 two wild Beasts → target picker. T-UX-CA6 Tamer battle → no Capsule button.
