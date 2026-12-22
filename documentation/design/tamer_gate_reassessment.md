# KI-DES-044 reassessment: Tamer progression access (scaled Tamers, loaners, hybrids)

Owner: DES. Date: 2026-12-22. Status: **PROPOSED. Nothing is implemented; ownership, taming and ledger rules are unchanged; loaners are not built (director).** Full tables, runs and exploits: `tamer_gate_comparison.md` (D-DES-042, `balance/out/final_gate_compare_*.md`). This page is the decision summary only. Evidence is **engine simulation with AI players, no human play**; "best / mean" = best formation / average over all formations; differences under about 5 points are noise.

## 1. The problem (unchanged)
Today no NPC Tamer can be beaten with fewer than three battle-ready Beasts at about its level (Warden, 1 owned, any level up to P8: 0 %; 2 owned P8: 4/2 %). The free first-session path gives one starter, so the first Tamer is out of reach until the player pays for two more Beasts (₱900+), which the director does not want as the only route.

## 2. Win rates: Warden (L7), by approach and owned Beasts at player level P7 (and P9)
| Approach | 1 owned P7 / P9 | 2 owned P7 / P9 | 3 owned P7 / P9 |
|---|---|---|---|
| N today | 0/0 · 0/0 | 0/0 · 23/11 | 99/50 · 100/90 |
| S1 scaled Tamer (brings as many Beasts as you own) | 60/60 · 94/94 | 74/64 · 98/95 | 99/50 · 100/90 |
| L1 loaners to 3, −1 level, unpicked starters | 94/27 · 100/75 | 95/37 · 100/86 | same |
| L2 loaners to 3, −2, unpicked starters | 50/14 · 100/66 | 75/28 · 100/80 | same |
| **L4 loaners to 3, −2, Sailback then Scalewall (recommended)** | **44/16 · 100/69** | **57/21 · 100/76** | same |
| L5 = L2 plus level cap | 50/14 · 98/37 | 75/28 · 98/63 | same |
| H1 loaners to 2 (−1), Tamer brings 2 | 39/22 · 100/100 | 82/65 · 99/95 | n/a |
| H2/H3 loaners to 3, Tamer brings owned+1 | 100/100 · 100/100 | 75/28 · 100/80 | n/a |
| H4 loaners to 2, full Tamer roster | 0/0 · 0/0 | 0/0 · 18/9 | n/a |
Other Tamers under L4 (1 owned, at NPC level): Scout 100/84, Angler 75/32, Prospector 100/63; today all 0/0 (`tamer_gate_comparison.md` §3).

## 3. Effect on collection, EXP, rewards and progression
| Question | S1 scaled | Loaners (L1/L2/L4/L5) | Hybrids |
|---|---|---|---|
| Collection | **punishes owning more** (3 owned is harder than 2 for the Warden) | rewards owning more (Warden P7 mean 16 → 21 → 50 under L4) | as S1 or loaner |
| EXP | normal for owned Beasts; fewer enemies means less EXP | owned Beasts normal; **loaners earn none** | as the base approach |
| Rewards (BC, items, gate flag) | unchanged | unchanged | unchanged |
| Ownership, taming, ledgers | none | none: loaners never enter the collection, cannot be captured, tamed, harvested or traded | none |
| Progression | lone Beast trivialises the Warden | lone-Beast player needs about two more levels (about P8–P9) than a three-Beast player (P7) | H2/H3 outnumber the Tamer (100 %), H1 behaves like S1, H4 unplayable |
| Work | server roster slice | server party builder plus "Loaner" tag in UI | both |
| Client approval | no | no CA rule changes; disclose the monetisation effect (Q-FM6) | |

## 4. Reassessment result
1. **S1 scaled and the hybrids are rejected** (inverted collection incentive, or the Tamer is outnumbered, or unplayable).
2. **Loaners with a −2 level offset** are the only family that keeps the Warden a real fight for a lone-Beast player (16 % mean at P7, much easier at P8–9) while owned Beasts clearly help. L1 (−1) is too generous (94 %).
3. DES recommendation is unchanged: **L4**. Alternatives: L2 (more element coverage, slightly easier), L5 (adds a cap that also punishes grinding).
4. **New finding of this reassessment:** the Warden's difficulty is formation knowledge (today 99 % best vs 50 % mean with three owned). Any of these approaches leaves the first-attempt win rate target (30–60 %, N-4) unmet for skilled players; do not retune the Warden before human data exists.
5. Not simulated and not recommended without new evidence: scaling NPC **levels** to the player (it would remove the "recommended level" hint and make the Warden meaningless as a gate).

## 5. Required decisions (director)
DR-8: L4 / L2 / L5 / reject (and then which text H9/H10 uses); Q-FM6 (client): gifted Beasts or vouchers; Warden hint variant "around Level 7; fewer Beasts, aim for Level 9". **Do not implement loaners until approved.**
