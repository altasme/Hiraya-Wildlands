# UX: HIRAYA NETWORK dashboard (referral)

Status: GDD §12 (CA): unique referral code and link; permanent direct sponsor; unlimited directs; commissions limited to six levels (5 / 1 / 1 / 1 / 0.5 / 0.5 % = 9 %). **Dashboard (CA):** referral code, invitation link, direct referrals, total network members, counts by level, pending, available and total commissions, referral transaction history. Open client questions: basis (Q-R1), payout currency (Q-R2), withdrawal threshold (Q-R3), settlement (Q-R4), refund after payout (Q-R5), account eligibility (Q-R6), rounding (Q-R7). Commissions live in a separate ledger from BC, BE and purchases (CA).
Qualifying: initial Beast, PHP taming, premium recovery items (incl. Beast Candy), premium cosmetics/services. **Not qualifying:** harvest rewards, gameplay BE, BE→PHP withdrawals, fees, player-to-player transfers, free rewards (CA). VS-1 runs the sandbox only; the dashboard shows test data.

## Flow (P)
1. Menu → **HIRAYA NETWORK**.
2. **Overview tab:** code and link with Copy and Share; level counts; commission totals.
3. **Network tab:** counts by level 1–6 and the direct referrals list.
4. **Commissions tab:** transaction history (the commission entries) and totals by status.
5. **How it works** sheet: the CA rates and the CA qualifying/non-qualifying lists in plain language.

## Wireframe: overview
```
┌ HIRAYA NETWORK ─────────────────────────────────┐
│ Your code  HW-4K7Q2     [Copy] [Share link]      │
│ Direct referrals 3    Network members 9          │
│ Level   1   2   3   4   5   6                    │
│ People  3   4   2   0   0   0                    │
│ Commissions   Pending ₱ 45   Available ₱ 0   Total ₱ 45 │
│ [ How it works ]                                 │
└──────────────────────────────────────────────────┘
```
Layout numbers are illustrative. Totals come from the commission ledger only.

## Data shown (all from the server)
| Item | Notes |
|---|---|
| Code, link | unique per Tamer; copy/share uses the system share sheet |
| Direct referrals | Tamer name and join date (P: Tamer name only) |
| Total network members, counts by level 1–6 | counts only below level 1 (P) |
| Pending / Available / Paid / Reversed / Total | statuses of §10.4; "Available" and "Paid" appear when Q-R3/Q-R4 are answered; until then everything stays **Pending** (Q-R4 interim: commissions stay pending) |
| Commission history | date, level (1–6), rate, source type ("Taming purchase", "Beast Candy"…), commission ₱, status. **Buyer identity and the purchase amount of other players are not shown** below level 1 (P, privacy, REQUIRES CLIENT CONFIRMATION) |

## States and errors
| State | Text (P) |
|---|---|
| New account, nobody joined | "Share your code to start your network." counts 0 |
| Invitation link used by a registered account | "Already registered" is shown to the new user; sponsor never changes (permanent, CA) |
| Self-referral or loop | server rejects; no player text beyond "This code can't be used." |
| Commission pending (no settlement rule) | "Pending: will be available when payouts open." |
| Reversed | "Reversed: the purchase was refunded." (Q-R5: no payout recovery recorded) |
| Offline / error | cached overview with "Updated …"; Retry |
| Feature disabled (commission payouts off) | counts and history readable; "Payouts open later." |
| Commission payout currency unset (Q-R2) | amounts shown in ₱ centavos as recorded; label "recorded in PHP" until the client decides |
| Account ineligible (Q-R6) | "Commissions aren't available for this account." (TBD) |

## Compliance and wording rules (P; the client and legal advice decide)
- **No income promises.** Never "earn passive income", "get rich", or income examples that imply expected earnings. The How-it-works sheet may state the CA rates and the CA 9 % total, and the CA ₱1,000 example (₱50/10/10/10/5/5) labelled as a calculation example, not a promise.
- **Commissions come only from real qualifying purchases.** Joining is free; nothing requires a purchase to be in the network or to share a code.
- Do not show a leaderboard of top earners, nor rank members by money.
- Referral rewards are not shown to the person who made the purchase; they never change the buyer's price (CA).
- A **privacy question** is open: whether sponsors may see downline names and join dates; DES proposes direct referrals only, by Tamer name. This needs client confirmation and checks against the Philippine data privacy rules [VERIFY].
- No regulatory review has been done by DES: multi-level commission programs may be regulated in some jurisdictions; the client should obtain legal advice before production (TECH ARCH and GDD §0 say no legal gate is blocking development, CA). This is a flag, not a change.

## Rules to keep
- The client never computes commission amounts or the network (GDD §15).
- Rate table text is generated from `data/economy/referral.json` (500/100/100/100/50/50 bps), not typed in the UI.
- Referral commissions never appear in Purchase history or the Wallet's BC/BE.

## Test cases
T-UX-RF1 new account → code present, zeros. T-UX-RF2 join through a link → sponsor is permanent. T-UX-RF3 sandbox purchase by a level-2 member → commission row for the sponsor, pending. T-UX-RF4 harvest by a member → no commission. T-UX-RF5 refund → reversed row. T-UX-RF6 no buyer name below level 1. T-UX-RF7 text scan: no "earn", "income" or "passive" in the strings.
