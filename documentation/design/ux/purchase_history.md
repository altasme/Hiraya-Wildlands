# UX: Purchase history

Status: GDD §11 principles (CA): show prices before purchase, record successful transactions, prevent duplicate processing, handle refunds and reversals, keep accurate purchase histories, keep premium transactions separate from gameplay rewards. History is read-only and comes from the server's purchase records (D-ENG-020, amounts in centavos). It is separate from the Wallet's BC/BE activity (gameplay rewards).

## Flow (P)
1. Wallet → **Purchase history**, or Settings → Account → Purchase history.
2. List, newest first, 20 per page with "Load more". Each row: date and time (device local time with the server time zone label), item name, amount in ₱, status badge, short receipt reference.
3. Tap a row → **Receipt detail**: item (Beast name/species or Beast Candy), what it unlocked ("PH_Hoodfang tamed"), amount, currency PHP, provider name, status history (created → paid → fulfilled), receipt reference (for support), and a **Contact support** link (TBD, channel not defined).
4. Filters: All · Beasts (starter + taming) · Items (Beast Candy) · Problems (failed, refunded, flagged).

## Row types (VS-1) and statuses
| Type | Source SKU | Title (P) |
|---|---|---|
| Starter Beast | `sku_starter_beast` ₱300 | "First Beast: PH_Sprigdeer" |
| Taming | `sku_tame` by rarity | "Taming: PH_Hoodfang (Rare)" |
| Beast Candy | `sku_beast_candy` ₱350 | "Beast Candy ×1" |
| Status | Text (P) | Meaning |
|---|---|---|
| Pending | "Waiting for payment" | purchase created, not paid; Resume payment button |
| Paid | "Paid" | provider confirmed; fulfilment in progress (normally seconds) |
| Fulfilled | "Completed" | Beast tamed / item granted |
| Failed / Expired | "Not completed – you were not charged" | no credit given (§4.5) |
| Refunded | "Refunded" | refund recorded; **the Beast is not changed automatically** (Q-P2 interim) |
| Flagged | "Under review" | amount/currency mismatch or refund review; no action needed from the player |

## Wireframe
```
┌ Purchase history ───────────── [All ▾] ┐
│ 21 Dec 14:05  Taming: PH_Hoodfang  ₱600   Completed  #A7F2 │
│ 21 Dec 13:40  First Beast          ₱300   Completed  #A7E9 │
│ 20 Dec 18:02  Beast Candy ×1       ₱350   Not completed #A6C0│
│ [ Load more ]                                          │
└────────────────────────────────────────────────────────┘
```

## States and errors
| State | Text (P) |
|---|---|
| Loading | skeleton rows |
| Empty | "No purchases yet. Everything you buy will appear here." |
| Offline | cached last page with "Updated 5 min ago"; Retry |
| Load error | "Couldn't load your history. Try again." |
| Pending older than 24 h | shown as Expired (server decides, D-ENG-020) |
| Payment received after expiry | row switches to Completed (server honours it, D-ENG-020) |
| Refunded after tamed (Q-P2) | "Refunded" with the line "Your Beast was not changed. Support may contact you." |
| Payments disabled | history still readable; no Pay buttons |

## Rules to keep
- Amounts come from the server; the list never recomputes totals. No "total spent" line (not required, and it can encourage spending anxiety).
- Gameplay rewards (BC, quests) never appear here; Wallet activity is separate (CA §11).
- Receipts show the provider reference only as a short id; no card or account numbers ever reach the client (TR).
- Referral commissions earned from a friend's purchase are **not** shown here (see `referral_dashboard.md`).

## Test cases
T-UX-PH1 new account → empty state. T-UX-PH2 sandbox purchase → row Pending then Completed. T-UX-PH3 cancelled payment → Not completed. T-UX-PH4 refund webhook → Refunded + note, Beast unchanged. T-UX-PH5 offline → cached. T-UX-PH6 two purchases within seconds → two rows, no duplicate.
