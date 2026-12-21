# UX: Wallet (BC and BE balances)

Status: GDD §10.1–10.3, §14.6 (CA: BC and BE are separate currencies). This is DES-010 scope only: balances. Purchase history, withdrawal management and referral dashboard are DES-012 (M2). BC is an in-game currency; BE is the earned, withdrawable currency (CA). Balances come from the ledger-backed server values; the client never adds or subtracts.

## Flow (P)
1. A **Wallet** entry in the main menu and a compact balance in the top bar (BC icon + number, BE icon + number).
2. Wallet screen: two cards, **BC** and **BE**. Each shows the balance and a "What is this?" help sheet.
3. Tapping a card shows its **recent activity** (last 20 entries from the server: date, source, amount). Full history and withdrawal appear in M2: until then the buttons are shown as **Coming soon** (disabled, not hidden, so players know they're planned).

## BC (CA §10.2)
Earned in play, spent on consumables like Healing Potion and capsules (price TBD). Integer. Never convertible to BE or PHP (separate ledgers).
## BE (CA §10.3)
Earned only through Harvest. Shown with up to 6 decimals, trailing zeros trimmed. **No PHP or "worth" figure is shown** while `be_to_php` is unset (Q-E1). A static note: "Reference values are not payouts." Withdrawal needs a verified account, ₱1,000 minimum gross and a 10 % fee (CA); the Wallet shows these rules on a help sheet only once `withdrawals_enabled` is on (DES-012), and a "Withdrawals open later" line before.

## Wireframe
```
┌ Wallet ────────────────────────────────────────┐
│ ┌ BC ────────────┐  ┌ BE ──────────────────┐   │
│ │ 1,250 BC       │  │ 3 BE                 │   │
│ │ Earned in play │  │ Earned by harvesting │   │
│ │ [Activity]     │  │ [Activity]           │   │
│ └────────────────┘  │ [Withdraw – soon]    │   │
│                     └──────────────────────┘   │
│ Recent: +40 BC Victory · −500 BC Healing Potion │
│ Reference values are not payouts.               │
└─────────────────────────────────────────────────┘
```

## States and errors
| State | Behaviour |
|---|---|
| Loading | skeleton numbers; top bar shows "—" |
| Zero | "0 BC" / "0 BE" with a one-line hint where it is earned |
| Entries | most recent first; entry types: battle reward, discovery, capture bonus, potion purchase, harvest; each shows the reason (server key), never a raw id |
| Balance updated during play | number ticks to the new value only after the server message (no prediction) |
| Offline | last known balance with "Updated 2 min ago" and a retry; no spending actions while offline |
| Server mismatch or reconcile alert (TR) | no player text; ops handles |
| `withdrawals_enabled` off | Withdraw disabled with "Withdrawals open later" (CA: production activation needs client approval) |
| Number too large | grouped by thousands; BE keeps 6 decimals max |

## Rules to keep
- BC and BE never share a total, a colour or an icon.
- No "total value" line, no PHP equivalent for BE.
- Wording never promises income or returns. BE is described only by how it is earned and the CA withdrawal rules.
- Cultural/safety: no gambling mechanics near balances (no random BE rewards).

## Test cases
T-UX-WL1 new account → 0 BC, 0 BE. T-UX-WL2 harvest +2 BE → balance and activity entry. T-UX-WL3 offline → stale label. T-UX-WL4 BE 0.5 → "0.5 BE". T-UX-WL5 no PHP figure appears in any BE state.
