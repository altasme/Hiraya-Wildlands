# Tamer-gate access: comparative balance study (KI-DES-044, D-DES-042)

Owner: DES. Date: 2026-12-21. Director response: accessible progression is wanted; the 2026-12-21 loaner proposal is **not approved**; the 94 % Warden result is a concern; compare scaled Tamers, loaners (alternative levels and compositions) and hybrids; do not implement anything or change ownership/taming rules until the final proposal is approved. **This is a study and a recommendation. Nothing is applied, no `data/` file changed, nothing is CLIENT-APPROVED.** Supersedes the recommendation in `tamer_gate_access.md` (kept as the first-round record).
Evidence: `balance/npc/gate_compare.ts` (new), engine = server core, applied data (Sprigdeer 44/10/9/10, Leaf Dart 2/14). Outputs `balance/out/final_gate_compare_16runs.md` (N, S1, L1, L2, L5), `final_gate_compare_L4_16runs.md`, `final_gate_compare_6runs.md` (all 11 variants, screen only). **Simulation only; no human play.**

## 1. Two metrics, because the first study hid the real picture
Every cell is `best / mean` win %:
- **best** = the player picks the best of all formations (a player who has solved the formation puzzle). This is what the 94 % was.
- **mean** = averaged over all formations (a player who does not optimise; also the metric the Warden's 30–60 % target was built on, `vs1_region.md` §7).
Key fact: **today's Warden is already 99 % on the "best" metric for a player with three owned Beasts at its own level** (mean 50 %). The Warden's difficulty is formation knowledge, not raw strength (KI-DES-021). So 94 % for a loaner player is almost the same as 99 % for a fully owned team; the loaner proposal was not much easier than the baseline for a skilled player, **but it also did not make owning Beasts matter** (94 % vs 99 %). The judgement below uses both metrics and the *gap between owned counts*.
Team sets: every starter pick × every partner (owned 2 = starter + one of 5; owned 3 = starter + two of 5); all owned Beasts at the same level P; loaners as stated. Player AI elemental; Warden/NPC AI from `data/npcs`. Runs per formation: 16 (screen 6). Differences under about 5 points are noise.

## 2. The Warden (L7), by approach, owned count and player level
| Approach | owned | P6 (NPC−1) | P7 (NPC level) | P8 | P9 |
|---|--:|--:|--:|--:|--:|
| N. No help (today) | 1 | 0/0 | 0/0 | 0/0 | 0/0 |
| N. No help (today) | 2 | 0/0 | 0/0 | 4/2 | 23/11 |
| N. No help (today) | 3 | 83/26 | 99/50 | 100/71 | 100/90 |
| S1. Scaled Tamer (brings as many Beasts as you own) | 1 | 33/33 | 60/60 | 71/71 | 94/94 |
| S1. Scaled Tamer (brings as many Beasts as you own) | 2 | 24/20 | 74/64 | 86/82 | 98/95 |
| S1. Scaled Tamer (brings as many Beasts as you own) | 3 | 83/26 | 99/50 | 100/71 | 100/90 |
| L1. Loaners to 3, level −1, unpicked starters (2026-12-21 proposal) | 1 | 6/1 | 94/27 | 100/51 | 100/75 |
| L1. Loaners to 3, level −1, unpicked starters (2026-12-21 proposal) | 2 | 34/8 | 95/37 | 100/60 | 100/86 |
| L1. Loaners to 3, level −1, unpicked starters (2026-12-21 proposal) | 3 | 83/26 | 99/50 | 100/71 | 100/90 |
| L2. Loaners to 3, level −2, unpicked starters | 1 | 46/9 | 50/14 | 100/33 | 100/66 |
| L2. Loaners to 3, level −2, unpicked starters | 2 | 39/11 | 75/28 | 96/48 | 100/80 |
| L2. Loaners to 3, level −2, unpicked starters | 3 | 83/26 | 99/50 | 100/71 | 100/90 |
| L4. Loaners to 3, level −2, Commons Sailback/Scalewall | 1 | 0/0 | 44/16 | 100/46 | 100/69 |
| L4. Loaners to 3, level −2, Commons Sailback/Scalewall | 2 | 13/4 | 57/21 | 99/57 | 100/76 |
| L4. Loaners to 3, level −2, Commons Sailback/Scalewall | 3 | 83/26 | 99/50 | 100/71 | 100/90 |
| L5. L2 plus cap: loaner level ≤ NPC level −2 | 1 | 46/9 | 50/14 | 73/20 | 98/37 |
| L5. L2 plus cap: loaner level ≤ NPC level −2 | 2 | 39/11 | 75/28 | 88/42 | 98/63 |
| L5. L2 plus cap: loaner level ≤ NPC level −2 | 3 | 83/26 | 99/50 | 100/71 | 100/90 |
Hybrids, 6-run screen:
| Approach (6-run screen) | owned | P6 | P7 | P8 | P9 |
|---|--:|--:|--:|--:|--:|
| H1. Hybrid lite: loaners to 2 (−1), Tamer brings its first 2 | 1 | 0/0 | 39/22 | 100/86 | 100/100 |
| H1. Hybrid lite: loaners to 2 (−1), Tamer brings its first 2 | 2 | 27/21 | 82/65 | 88/82 | 99/95 |
| H2. Loaners to 3 (−2), Tamer brings owned+1 | 1 | 100/92 | 100/100 | 100/100 | 100/100 |
| H2. Loaners to 3 (−2), Tamer brings owned+1 | 2 | 37/10 | 75/28 | 96/49 | 100/80 |
| H3. Loaners to 3 (−3), Tamer brings owned+1 | 1 | 100/87 | 100/98 | 100/100 | 100/100 |
| H3. Loaners to 3 (−3), Tamer brings owned+1 | 2 | 24/7 | 74/28 | 90/42 | 100/68 |
| H4. Loaners to 2 (−1), full Tamer roster | 1 | 0/0 | 0/0 | 0/0 | 0/0 |
| H4. Loaners to 2 (−1), full Tamer roster | 2 | 0/0 | 0/0 | 3/2 | 18/9 |
Reading:
- **N (today):** 1 or 2 owned Beasts: at most 4 % up to P8 and 23 % (best) / 11 % (mean) at P9 even with two owned: the gate needs three owned.
- **S1 scaled is wrong for the Warden:** two owned Beasts beat it *more easily* than three (64 % vs 50 % mean at P7) and one owned Beast already has 60 % at P7. Owning more Beasts makes the fight **harder**, so collecting is punished and the Warden is trivial for a lone Beast. Rejected.
- **L1 (−1) keeps the 94 % problem:** 94/27 for one owned Beast at P7 (3 owned: 99/50): a skilled player is slowed by nothing, and mean-formation players need only one level more. Owned Beasts add only about 23 points of mean win rate. Too generous.
- **L2 (−2) and L4 (−2, Commons):** one owned Beast at P7 is **50/14 and 44/16**, at P8 100/33 and 100/46, at P9 100/66 and 100/69; two owned 75/28 and 57/21 at P7; three owned 99/50. Win rate rises with every owned Beast (14 → 28 → 50 at P7) **and** with level: a lone-Beast player reaches the Warden at about **P8–9** (two levels above a three-Beast player's P7), roughly 15–25 more encounters. The gate stays a real fight for the lone player (14–16 % at the intended level for non-optimisers) and is still hard for the skilled one at P7 (44–50 %).
- **L5 (cap at NPC level −2):** same as L2 until the player over-levels; then it stops helping (P9: 98/37 vs 100/66). It protects against brute-forcing with one very high Beast but also punishes players who simply grind.
- **H1 (2 v 2)** behaves like S1: a lone player is at 100/86 by P8 and the Warden shrinks to two Beasts. **H2/H3** (3 loaners v 2 enemies) outnumber the Tamer: 100 %. H4 (2 loaners, full roster) is 0 % for one owned. The mixed designs only work if the enemy count equals the player's total count, which is S1 with its inverted incentive. Rejected.

## 3. All NPC Tamers (16 runs; best/mean win % over partner teams)
Recommended candidate L4:
| NPC (level) | owned | at NPC level −1 | at NPC level | NPC +1 | NPC +2 | Sprigdeer | Mudhorn | Hoodfang |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Trail Scout | 1 | 100/65 | 100/84 | 100/100 | 100/100 | 100/100 | 100/97 | 100/54 |
| Trail Scout | 2 | 84/62 | 91/80 | 100/100 | 100/100 | 100/99 | 86/79 | 86/61 |
| Trail Scout | 3 | 93/86 | 100/94 | 100/100 | 100/100 | 100/100 | 99/93 | 99/88 |
| River Angler | 1 | 33/7 | 75/32 | 100/74 | 100/88 | 94/34 | 63/42 | 69/20 |
| River Angler | 2 | 47/13 | 77/41 | 98/72 | 100/91 | 68/35 | 100/66 | 63/21 |
| River Angler | 3 | 87/39 | 97/71 | 100/92 | 100/95 | 96/68 | 100/85 | 95/61 |
| Cave Prospector | 1 | 100/46 | 100/63 | 100/83 | 100/99 | 100/69 | 100/66 | 100/55 |
| Cave Prospector | 2 | 98/56 | 100/73 | 100/90 | 100/99 | 100/80 | 100/73 | 100/66 |
| Cave Prospector | 3 | 100/77 | 100/86 | 100/99 | 100/100 | 100/90 | 100/88 | 100/81 |
| Gate Warden | 1 | 0/0 | 44/16 | 100/46 | 100/69 | 19/5 | 13/2 | 100/40 |
| Gate Warden | 2 | 13/4 | 57/21 | 99/57 | 100/76 | 54/17 | 51/17 | 66/28 |
| Gate Warden | 3 | 83/26 | 99/50 | 100/71 | 100/90 | 98/52 | 99/52 | 98/48 |
Today's rule N, for comparison:
| NPC (level) | owned | at NPC level −1 | at NPC level | NPC +1 | NPC +2 | Sprigdeer | Mudhorn | Hoodfang |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Trail Scout | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| Trail Scout | 2 | 13/7 | 23/13 | 85/71 | 100/90 | 53/32 | 15/8 | 0/0 |
| Trail Scout | 3 | 93/86 | 100/94 | 100/100 | 100/100 | 100/100 | 99/93 | 99/88 |
| River Angler | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| River Angler | 2 | 0/0 | 0/0 | 7/3 | 23/12 | 0/0 | 1/1 | 0/0 |
| River Angler | 3 | 87/39 | 97/71 | 100/92 | 100/95 | 96/68 | 100/85 | 95/61 |
| Cave Prospector | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| Cave Prospector | 2 | 13/6 | 13/7 | 21/11 | 40/27 | 20/10 | 0/0 | 20/10 |
| Cave Prospector | 3 | 100/77 | 100/86 | 100/99 | 100/100 | 100/90 | 100/88 | 100/81 |
| Gate Warden | 1 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| Gate Warden | 2 | 0/0 | 0/0 | 4/2 | 23/11 | 0/0 | 0/0 | 1/1 |
| Gate Warden | 3 | 83/26 | 99/50 | 100/71 | 100/90 | 98/52 | 99/52 | 98/48 |
L2, L1, L5 and S1 full tables: `final_gate_compare_16runs.md`; the other hybrids: `final_gate_compare_6runs.md`.
Notes: the **Scout** is 100 % for every loaner variant at its own level (it is the tutorial Tamer, fine). The **Angler** with one owned Beast at its level: L4 75/32, L2 60/26 (L1 100/53); needs P7 to be comfortable. The **Prospector** was already easy with three owned (86 % mean); loaners make it 51–63 % with one owned Beast at L8: it becomes the gate-test the Warden is not. Per-starter results are the three right-hand columns; **Mudhorn is the weakest pick in the Warden path with loaners (L4 one owned: 13/2 at P7, Sprigdeer 19/5, Hoodfang 100/40)**, so the first-attempt experience differs by starter.

## 4. Rules each approach changes (answering "does it touch progression?")
| Question | S1 scaled | L loaners (any level/composition) | Hybrid |
|---|---|---|---|
| EXP | none: normal EXP for the player's own Beasts; scaled fights give less EXP because the enemy has fewer Beasts (CR-18 EXP per defeated enemy) | loaners earn **none** (not participants for EXP); owned Beasts earn it normally | as L or S |
| Rewards (BC first defeat, items, gate) | unchanged amounts (fixed) | unchanged | unchanged |
| Ownership | none | none: loaners are not instances in the collection; they vanish after the fight; cannot be captured, tamed, harvested, traded or kept | as L |
| Taming / purchases / ledgers | none | none (no ₱ flow, no referral, no BC) | none |
| Collection value | **negative incentive** (more owned = harder) | positive: owned Beasts are chosen, levelled, specialised; loaners are fixed stand-ins; owned raises the win rate (Warden P7: 14 → 28 → 50 % mean) | positive |
| Server work | roster slice by owned count | party builder for NPC battles + "Loaner" flag + settlement ignoring loaners | both |
| Client work | none | "Loaner" tag in pre-battle and battle UI | tag |
| Needs client approval | no | no (no CA rule changes), but monetisation effect should be disclosed to the client | as L |

## 5. Exploits and unintended advantages (with mitigations)
1. **S1 count gaming:** if the count is "Beasts brought" a player could bring fewer to meet fewer enemies; define it as owned battle-ready Beasts (tamed, not harvested), never as brought. Even then S1 punishes collecting (see §2).
2. **Loaner level from the strongest Beast ("pump one Beast"):** a lone Beast carried to L10 yields L8 loaners and trivialises Tamers below its level. This is ordinary over-levelling; L5's cap removes it but also punishes grinding. Recommended: no cap, but the level offset stays −2 and rewards are fixed, so there is no farm beyond the 24 h rematch BC that owned teams also get.
3. **Rematch BC farming** (Scout 100, Angler 210, Prospector 280 per 24 h): easier access means the daily BC trickle is easier to take. It is bounded by the cooldown and by the damping rule; BC is in surplus anyway (DD-1 on hold).
4. **Loaner species as free copies of sellable Beasts:** unpicked starters (L1/L2) show the player free versions of species that cost ₱300 and teach their cards; Commons Sailback/Scalewall (L4) are species the player can also tame later. Both are fixed Commons; L4 avoids copying the two *other starters* the player was shown at the pick screen. Needs the client's view; DES prefers L4.
5. **Element coverage:** three starters cover the whole cycle, so L1/L2 give a lone player a free complete team; L4's two Commons (Aqua, Mecha) do not; this is why L4's Warden numbers are slightly lower at P7 (44/16 vs 50/14) and clearly lower for Mudhorn.
6. **Fainting loaners:** loaners do not revive between fights because they do not exist between fights; no stored state, no persistence bug surface. A battle lost with loaners costs nothing (CR-19).
7. **Account-sharing/ client tamper:** server builds loaners from data; the client only displays them.
8. **Warden recommended level splits in two:** "around Level 7 with three Beasts, about Level 9 with one" must be stated, or lone-Beast players will lose repeatedly at L7 and believe the game is broken. Proposed H10 text variant: "Beasts around Level 7 do best. Fewer Beasts? Aim for Level 9."

## 6. Recommendation (PROPOSED; for the director's decision)
**Option L4: loaners fill empty slots up to 3 (Tamer and challenger battles only), level = highest battle-ready Beast level − 2, species Sailback then Scalewall (never the player's own species), default cards, no EXP, no ownership; the Tamer roster is unchanged; owned Beasts are never replaced.** Reasons: the Warden stays a real fight for a lone Beast (16 % mean at P7, 46–100 % at P8 depending on skill, about 70 % at P9), owned Beasts measurably help (16 → 21 → 50 % at P7), nothing in taming, purchases, ownership or ledgers changes, and the extra levels needed (about two) are a cost in time, not money.
Alternatives, if the director prefers: **L2** (starter loaners, slightly easier for lone players, more element coverage); **L5** (L2 plus a level cap, stricter). **Not recommended:** S1 (inverts the incentive) and the mixed hybrids. **Not recommended before a client answer:** gifted Beasts or vouchers (Q-FM6).
If L4 is approved DES will: update `tamer_gate_access.md` rules L1–L6 to final form, write the loaner definition into a proposed data file for ENG's schema, update H9/H10 and the first-session text, and rerun this study on the final data at 40 runs. ENG builds nothing until approval.
**Limits.** AI players only; formation search is exhaustive for "best", so a human is somewhere between the two metrics; no human playtest, no UI, no device; the 6-run screen rows carry about ±8 points of noise; the Warden's formation sensitivity (KI-DES-021) dominates all results.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-042): comparative study S1, L1, L2, L4, L5, hybrids H1–H4 |
