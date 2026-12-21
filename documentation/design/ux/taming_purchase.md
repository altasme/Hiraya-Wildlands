# UX: Taming purchase (₱ PHP)

Status: GDD §4.5 (prices CA, flow TR), §10, D-ENG-020. A captured Beast cannot battle until its taming price is paid (CA). The server prices it from the Beast's rarity; **the client never sends a price**. Also used by the starter pick (₱300 initial Beast, `sku_starter_beast`) and by Beast Candy (₱350, `trainer_center.md`).

## Flow (TR/P)
1. Collection → open a `captured` Beast → detail screen shows state **Captured – can't battle yet** and button **Tame – ₱300** (price from the server by rarity: ₱300 / ₱600 / ₱1,500 / ₱4,500 / ₱15,000).
2. Tap → **Confirm sheet** (what you get, price, "Paid in PHP", provider name). Buttons: Cancel, **Pay ₱300**.
3. Client calls "create purchase" with an idempotency key (new key per tap session, reused on retry). Server answers with the purchase and a payment handoff (provider sheet/web view; sandbox provider in development, Q-P1).
4. Player pays in the provider's flow. The app shows **Waiting for payment** (cancel allowed: it leaves the purchase pending; the Beast stays `captured`).
5. Server receives the provider confirmation → Beast becomes `tamed`. Client learns by push or by polling the purchase (every 3 s up to 60 s, then "Still waiting — we'll update you here" and keeps checking when the screen is open).
6. Success screen: "PH_Hoodfang is tamed!" with the Beast, a note "It can now join your party", buttons **Add to party** and **Done**.

## Wireframes
```
Confirm sheet                       Waiting
┌ Tame PH_Hoodfang ───────────┐    ┌ Waiting for payment ───────┐
│ [art]  Rare · L6            │    │ ⏳ We'll update this screen │
│ Price  ₱600                 │    │ as soon as it's confirmed. │
│ Paid in PHP via <provider>  │    │ [ Open payment again ]     │
│ Receipt in Purchase History │    │ [ Close ]                  │
│ [ Cancel ]   [ Pay ₱600 ]   │    └────────────────────────────┘
└─────────────────────────────┘
```

## States and errors
| State | Text (P) | Behaviour |
|---|---|---|
| Beast already `tamed` | button hidden | n/a |
| One live purchase per Beast (D-ENG-020) | "You already have a payment in progress for this Beast." | button becomes **Resume payment** |
| `payments_disabled` | "Purchases are not available yet." | button disabled, price still shown |
| `not_configured` | "Taming isn't available yet." | disabled |
| Price changed on the server between view and tap | confirm sheet always shows the **server's** price from the create response; if it differs from the list, show "The price is now ₱X" and require another tap | |
| Payment cancelled/failed/expired | "Payment didn't go through. You were not charged." Beast stays `captured`; button returns | nothing credited (§4.5 step 5) |
| Provider confirmed but app was closed | on next open, the Beast is `tamed` and a toast "Payment received: PH_Hoodfang is tamed" appears | |
| Payment arrives after the purchase expired | still honoured by the server (D-ENG-020); the client just shows tamed | |
| Amount/currency mismatch flagged | player sees "We're checking your payment. This can take a while." Beast stays `captured`; ops reviews | |
| Refund later (Q-P2) | DES interim: recorded + flagged, no automatic change to the Beast; the player is not told in-game | |
| Double tap | one purchase (idempotency key) | |
| Offline | confirm sheet disabled with "Can't reach the game" | |
| Beast in a pending trade/PvP queue | n/a in VS-1 | |

## Rules to keep
- Never show "tamed" until the server says so. No optimistic update.
- Show the receipt reference (short id) on the success screen for support.
- Referral commission is silent to the buyer (it never changes what they pay, CA §12).
- The same sheet is reused for the ₱300 starter and ₱350 Beast Candy; only the title, art and success text differ.

## Test cases
T-UX-TP1 pay → tamed. T-UX-TP2 cancel at provider → captured, retry works. T-UX-TP3 app killed during payment → state correct on reopen. T-UX-TP4 double tap → one purchase. T-UX-TP5 payments off → disabled text. T-UX-TP6 two devices tapping Tame → second sees Resume.
