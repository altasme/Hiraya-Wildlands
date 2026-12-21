# UX: Withdrawal management (BE → PHP)

Status: GDD §10.5 (CA policy: 10 % fee, ₱1,000 minimum gross, PHP payout, verification and fraud controls), flow TR. **`conversion.be_to_php` is unset (Q-E1) and `withdrawals_enabled` is off until the client approves production.** Therefore this screen has two modes: **closed** (all of VS-1) and **open** (designed now, built when Q-E1/Q-A1/Q-P1 are answered). No rate, no PHP estimate and no "worth" figure is ever computed or shown by the client; the server returns the quote.

## Mode 1: closed (VS-1)
Wallet → BE card → **Withdraw** opens a status screen, not a form:
```
┌ Withdraw BE ──────────────────────────────┐
│ Withdrawals aren't open yet.               │
│ When they open you'll need a verified      │
│ account. Cash-outs are in PHP, minimum     │
│ ₱1,000 before the 10% fee.                 │
│ Your BE stays safe in your wallet.         │
│                         [ Back to Wallet ] │
└────────────────────────────────────────────┘
```
Shown when `withdrawals_enabled` is off or the server answers `not_configured`. The fee and minimum are CA and may be stated; no example in BE terms (that would imply a rate).

## Mode 2: open (design, P, blocked by Q-E1, Q-A1, Q-P1)
### Flow
1. **Eligibility check** (server): account verified (Q-A1) · BE available (not on hold) · gross ≥ ₱1,000 after conversion. If not verified → **Verify account** screen (provider/method TBD).
2. **Enter amount in BE** (the only input). The client asks the server for a **quote** on every change (debounced 400 ms).
3. **Quote card** (server values only): BE to withdraw · gross ₱ · fee ₱ (10 %) · **net ₱** · "Quote valid for N minutes" (TBD). Below minimum → inline text, button disabled.
4. **Payout details** (provider-defined, TBD): destination account chosen from a saved list or added; no card numbers; verified by the provider.
5. **Review & confirm** (second screen): repeats the quote, destination (masked), the line "BE leaves your wallet now and returns if the payout fails", and a **Confirm withdrawal** button (not the default focus) protected by re-entering the password (P).
6. **Submitted**: server places the BE on hold, creates the withdrawal (idempotency key), shows **Status**: Requested → Processing → Paid / Failed.
7. Success: "₱ net paid to <masked destination>"; failure: "Payout failed. Your BE was returned."

### Wireframe: quote
```
┌ Withdraw BE ───────────────────────────────┐
│ Available: 12.5 BE                         │
│ Amount to withdraw  [ 10 ] BE   [Max]      │
│ ────────────────────────────────────────── │
│ Gross             ₱ x,xxx   (server quote) │
│ Fee (10%)        −₱   xxx                  │
│ You receive       ₱ x,xxx                  │
│ Quote expires in 04:32                     │
│ [ Cancel ]                    [ Continue ] │
└────────────────────────────────────────────┘
```
The placeholders `x,xxx` stand for server values; **no example uses real figures, because any BE-and-₱ pair would imply a rate (Q-E1)**. Desk test DT-02 removed an earlier example that implied ₱300 per BE.

### Status list (Withdrawals tab)
| Status | Text (P) | BE |
|---|---|---|
| Requested | "Request received" | on hold |
| Processing | "Sending your payout" | on hold |
| Paid | "Paid ₱X" | debited |
| Failed | "Payout failed" | released |
| Cancelled by player (only while Requested) | "Cancelled" | released |
| Rejected (verification, fraud check) | "We couldn't process this request." No detail on fraud logic | released |

## States and errors
| State | Text (P) |
|---|---|
| Not verified | "Verify your account to withdraw." → Verify |
| Below minimum | "Minimum withdrawal is ₱1,000 before the fee." |
| More than available | "You have X BE available." |
| BE partly on hold | Available excludes held BE with a "On hold: Y BE" line |
| Quote expired | "The quote expired. Get a new one." |
| Offline during confirm | "We couldn't confirm. Check Status before trying again." Same idempotency key on retry |
| Provider outage | "Payouts are delayed. Your request is safe." |
| Rate not configured | Mode 1 screen |
| Duplicate request | server returns the original; no second hold |
| Account flagged | "This account can't withdraw right now. Contact support." (TBD channel) |

## Rules to keep
- **Never** display or compute a rate, a PHP value of the wallet, or "earnings". The reference values in harvest are labelled non-payouts (CA).
- Fee and minimum are quoted from `data/economy/withdrawal.json` by the server; the text above states only the CA policy.
- Withdrawal activity lives in the BE ledger and the Withdrawals list; commissions use a separate screen and ledger (CA).
- Wording avoids promises ("earn", "income") and does not use countdown or urgency design.
- No dark patterns: the Cancel button is always visible; no pre-filled maximum.

## Test cases
T-UX-WD1 flag off → Mode 1. T-UX-WD2 flag on, `be_to_php` null → Mode 1 with "not configured". T-UX-WD3 (open) below minimum → disabled. T-UX-WD4 quote expiry → re-quote. T-UX-WD5 confirm double tap → one withdrawal. T-UX-WD6 payout failure → BE released. T-UX-WD7 no client-side arithmetic of BE→₱ (code review: grep the client for conversions).
