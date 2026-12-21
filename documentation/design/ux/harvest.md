# UX: Harvest summary and confirmation

Status: GDD §6.3–6.5 (requirements CA, interaction P, D-26). Harvest turns a tamed Beast permanently into a BE reward. **The screen MUST show: the Beast, rarity, level, BE reward, that harvesting is permanent, and that the Beast cannot be recovered; explicit confirmation required (CA).** PHP values are reference values, not payouts (CA). All amounts come from the server (`data/economy/harvest.json`, CA table §6.4).

## Flow (P)
1. Beast detail → **Harvest** (visible only when the Beast is `tamed` and level ≥ 10; hidden below L10 but the detail shows "Harvest unlocks at Level 10 / Level 30").
2. **Summary screen** (below).
3. **Press and hold "Harvest permanently" for 1.5 s** (progress ring; release cancels). Keyboard and accessibility alternative: type the Beast's name to enable the button (P).
4. Client sends harvest with an idempotency key. Server: one transaction verifying ownership, state and eligibility, then state `harvested`, a harvest record and a BE ledger credit (TR).
5. **Result screen**: "PH_Hoodfang was harvested", BE received, **new BE balance**. The Beast disappears from teams and the collection.

## Eligibility shown to the player (CA tiers, P interpretation D-11, Q-B4)
| Level | Reward tier shown | Extra line |
|---|---|---|
| 10–29 | Level 10 tier | "At Level 30 this Beast would give X BE. Y levels to go." (X from the server, Y = 30 − level) |
| 30 | Level 30 tier | none |
Always the highest reached tier; no choice (P). Level 30 is the cap in VS-1 (Q-B4 open).

## Wireframe: summary
```
┌ Harvest PH_Hoodfang? ─────────────────────────────────────┐
│ [art]  Rare · Level 12 · Venom                              │
│ You receive:  2 BE        (reference value ₱600 – not a payout)│
│ Next tier at Level 30: 4 BE (18 levels to go)               │
│ ⚠ Harvesting is PERMANENT.                                  │
│ ⚠ This Beast cannot be recovered, traded back or re-tamed.  │
│ [ Cancel ]     [ Hold to harvest permanently  ◔ ]           │
└────────────────────────────────────────────────────────────┘
```
The warning lines use icon + text, never colour alone. The default focus is **Cancel**.

## States and errors
| State | Text (P) | Behaviour |
|---|---|---|
| Beast in a battle / PvP queue / pending trade (TR) | "This Beast is busy right now." | Harvest disabled |
| Not tamed | "Only tamed Beasts can be harvested." | hidden |
| Below L10 | "Harvest unlocks at Level 10." | hidden/disabled with text |
| Hold released early | nothing sent | ring resets |
| Request sent | "Harvesting…" buttons locked | |
| Server rejects (state changed, e.g. already harvested elsewhere) | "This Beast can't be harvested any more." | refresh the collection |
| Offline / timeout | "We couldn't confirm. Your Beast is safe until you see the result." | on Retry the **same** idempotency key is reused, so the server returns the original result; never two credits |
| Success but client dropped | next open shows the BE balance and a "Harvested: PH_X +2 BE" notice from the history | |
| Epic Level 30 | shows the server value (12 BE, **Q-E2** open). The reference value shown is the one in the data (₱3,750) | no client arithmetic |
| `withdrawals_enabled` off | harvest still works; the Wallet says BE can't be cashed out yet | |

## Rules to keep
- No BE→PHP conversion is displayed anywhere (Q-E1). The ₱ shown is the **reference value** exactly as in §6.4, labelled as such.
- Harvest never gives BC or items; no "bonus" wording.
- A harvested Beast stays in the harvest record forever; it is simply not shown in the collection.
- Referral commissions are not triggered by harvest (CA: commissions come from purchases).

## Test cases
T-UX-HV1 L10 Common → summary shows 1 BE, next tier 2 BE, 20 levels. T-UX-HV2 L30 Rare → 4 BE, no next tier. T-UX-HV3 release at 1.0 s → nothing sent. T-UX-HV4 kill app during request → balance correct once, retry returns same result. T-UX-HV5 Beast in battle → disabled. T-UX-HV6 two devices harvest → second rejected.
