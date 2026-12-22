# Tamer-gate access without a ₱900 dependency (KI-DES-044, D-DES-041)

Owner: DES. Date: 2026-12-21. Director instruction: investigate an accessible, gameplay-earned way to have three battle-ready Beasts; progression to NPC Tamers must not effectively depend on ₱900 of purchases. Status: **investigation and PROPOSAL; nothing here is applied or approved.** All numbers are engine simulations, not human play.
> **Superseded 2026-12-22 (D-DES-042):** the director did not approve loaner option L1 (loaners at level −1, 94 % Warden). The comparative study and the current recommendation are in `tamer_gate_comparison.md`. This file stays as the first-round record.

## 1. The problem, measured (applied data, `balance/out/final_gate_party.md`)
Mean win % over team sets, best formation per team, AI elemental vs the NPC's own profile, all of the player's Beasts at one level. The NPC rows use the real `data/npcs/*.json` rosters.
| NPC (roster levels) | Beasts | player level → mean win % over teams (best formation each) |
|---|--:|---|
| PH_Trail Scout (08/02 L4) | 1 | L2: 0 · L3: 0 · L4: 0 · L5: 0 · L6: 0 · L8: 0 · L10: 6 |
| PH_Trail Scout (08/02 L4) | 2 | L2: 4 · L3: 13 · L4: 27 · L5: 83 · L6: 100 · L8: 100 · L10: 100 |
| PH_Trail Scout (08/02 L4) | 3 | L2: 77 · L3: 93 · L4: 100 · L5: 100 · L6: 100 · L8: 100 · L10: 100 |
| PH_River Angler (04/03/05 L6) | 1 | L4: 0 · L5: 0 · L6: 0 · L7: 0 · L8: 0 · L10: 0 · L12: 0 |
| PH_River Angler (04/03/05 L6) | 2 | L4: 0 · L5: 0 · L6: 0 · L7: 6 · L8: 17 · L10: 63 · L12: 88 |
| PH_River Angler (04/03/05 L6) | 3 | L4: 35 · L5: 91 · L6: 97 · L7: 100 · L8: 100 · L10: 100 · L12: 100 |
| PH_Cave Prospector (04/02/06 L8) | 1 | L6: 0 · L7: 0 · L8: 0 · L9: 0 · L10: 0 · L12: 0 · L14: 0 |
| PH_Cave Prospector (04/02/06 L8) | 2 | L6: 12 · L7: 13 · L8: 13 · L9: 21 · L10: 36 · L12: 94 · L14: 97 |
| PH_Cave Prospector (04/02/06 L8) | 3 | L6: 99 · L7: 100 · L8: 100 · L9: 100 · L10: 100 · L12: 100 · L14: 100 |
| PH_Gate Warden (03/06/04 L7) | 1 | L5: 0 · L6: 0 · L7: 0 · L8: 0 · L9: 0 · L11: 0 · L13: 0 |
| PH_Gate Warden (03/06/04 L7) | 2 | L5: 0 · L6: 0 · L7: 0 · L8: 3 · L9: 27 · L11: 89 · L13: 96 |
| PH_Gate Warden (03/06/04 L7) | 3 | L5: 22 · L6: 81 · L7: 100 · L8: 100 · L9: 100 · L11: 100 · L13: 100 |
Reading: **with one Beast every Tamer is out of reach at any level** (0 % for the Angler, Prospector and Warden up to L12–14; the Scout 0–6 % up to L10). With two Beasts the Scout falls at L5–6, the Angler needs about L10–12, the Prospector L12, the Warden L11. With three Beasts the same NPCs fall at their own level or one above. Over-levelling alone is therefore not a real path (a player at L11–12 with two Beasts has fought about 60+ encounters), and a second and third battle-ready Beast are required for the intended pace.
A captured Beast cannot battle until tamed (CA, GDD §4.5, ₱300 Common / ₱600 Rare). Starter ₱300 + two Common tamings = **₱900** (the CA prices; DES does not change them). BC cannot pay taming (CA).

## 2. Options (all PROPOSED)
| ID | Option | What it is | Effect on CA | Effort |
|---|---|---|---|---|
| **L** | **Loaner Beasts** (recommended for the playtest) | When a Tamer battle starts, empty party slots (up to 3) are filled by **loaners**: the two starter species the player did not pick, at **the strongest owned Beast's level − 1**, default cards (their L1/L5/L12 unlocks by level), free, not owned, no EXP, not in the collection, cannot be captured, tamed, harvested or kept. A player who owns 3 battle-ready Beasts uses them and sees no loaner | none: taming, prices, ledgers and the "captured Beast needs taming" rule are untouched; loaners are not captured Beasts | ENG: party builder for NPC battles; UI label "Loaner"; no new data beyond one rule |
| S | Scaled Tamer | the Tamer brings only as many Beasts (first N of its roster) as the player does | none | ENG: roster slice. Weakens the point of owning more Beasts (opponents grow with you) |
| G | Reward Beast | the first defeat of the Scout (and later NPCs) gives a ready-to-battle Common Beast (`tamed`, free) | **touches CA** taming flow and PHP ledgers/referral (a tamed Beast with no purchase); Q-B1 (relationship of the initial Beast to normal capture) is still TBD | client decision |
| V | Taming voucher | an earned item pays the ₱300 of one Common taming | **touches CA** (a payment substitute, no PHP, no referral commission) | client decision |
| T | Do nothing | tell testers (info line) | none | none; ₱900 sandbox dependency remains |
**Recommendation:** **L for the playtest and as the VS-1 default**, because it needs no client decision, leaves every payment rule alone, keeps paying for Beasts valuable (a tamed Beast chooses its species and level and is yours; a loaner is a fixed stand-in) and makes the gate reachable by level alone. **S as the fallback** if ENG finds L too heavy. **G and V are client questions** (Q-FM6 below); DES does not recommend them before the client answers, because both bypass taming revenue and the referral ledger.

## 3. Evidence for L (applied data; best formation of 6 per team; 6 runs; mean of the three starter picks; `balance/out/final_gate_loaner.md`)
| NPC | player level P / loaner level offset → win % |
|---|---|
| PH_Trail Scout (L4) | P3/loan −0: 100<br>P3/loan −1: 100<br>P3/loan −2: 100<br>P4/loan −0: 100<br>P4/loan −1: 100<br>P4/loan −2: 100<br>P5/loan −0: 100<br>P5/loan −1: 100<br>P5/loan −2: 100<br>P6/loan −0: 100<br>P6/loan −1: 100<br>P6/loan −2: 100 |
| PH_River Angler (L6) | P5/loan −0: 100<br>P5/loan −1: 56<br>P5/loan −2: 22<br>P6/loan −0: 100<br>P6/loan −1: 100<br>P6/loan −2: 61<br>P7/loan −0: 100<br>P7/loan −1: 100<br>P7/loan −2: 100<br>P8/loan −0: 100<br>P8/loan −1: 100<br>P8/loan −2: 100 |
| PH_Cave Prospector (L8) | P7/loan −0: 100<br>P7/loan −1: 100<br>P7/loan −2: 72<br>P8/loan −0: 100<br>P8/loan −1: 100<br>P8/loan −2: 100<br>P9/loan −0: 100<br>P9/loan −1: 100<br>P9/loan −2: 100<br>P10/loan −0: 100<br>P10/loan −1: 100<br>P10/loan −2: 100 |
| PH_Gate Warden (L7) | P6/loan −0: 17<br>P6/loan −1: 11<br>P6/loan −2: 39<br>P7/loan −0: 100<br>P7/loan −1: 94<br>P7/loan −2: 44<br>P8/loan −0: 100<br>P8/loan −1: 100<br>P8/loan −2: 100<br>P9/loan −0: 100<br>P9/loan −1: 100<br>P9/loan −2: 100 |
Read: a player whose single Beast is at the NPC's level and who gets loaners at −1 beats the Scout (100 % at L3+), the Angler from P6 (100 %; 56 % at P5), the Prospector from P7 and the Warden from P7 (94 %; 11 % at P6). Level −2 loaners are too weak (Angler 22–61 %, Warden 44 %), so the rule is **−1**, not −2. The starter trio is the strongest team set, so these are best-case; the mean over *all* 13 team sets for the Warden at L7 is 50 % (`final_warden.md`).
For comparison, option S on the same data (`final_gate_party_scaled.md`, first N roster Beasts vs N player Beasts, mean over teams): Scout 1 Beast at L4: 67 %; Angler 1 Beast at L6: 56 %; Prospector 1 Beast at L8: 100 %; Warden 1 Beast at L7: 56 %, 2 Beasts 76 %.
Before the retune the same loaner table was weaker (Scout P4 −1: 100 %, Warden P7 −1: 67 %, Angler P5 −1: 17 %; `final_gate_loaner_before.md`), so the retune also helps this path.

## 4. Rule proposal for L (to be approved before ENG builds it)
| ID | Rule (P) |
|---|---|
| L1 | Applies to NPC Tamer and regional-challenger battles only (never wild battles, never the PvP of later milestones) |
| L2 | Loaners fill empty slots up to the party cap (3). They never replace an owned battle-ready Beast. Order of fill: the two starter species the player did not pick; if the player's own Beasts include one of them, the next starter species not already in the party |
| L3 | Loaner level = highest level among the player's battle-ready Beasts − 1 (minimum 1). Cards follow the level unlock rule. HP is full at battle start |
| L4 | Loaners gain no EXP, give no capture, cannot be harvested, are not stored, and disappear at the end of the battle. Rewards of the battle are unchanged |
| L5 | The pre-battle confirmation lists loaners with a "Loaner" tag; the Tamer info line says: "Bring up to 3 Beasts. Empty places are filled with loaner Beasts." (replaces the H9 wording "bring 3 of your own" **only if L is approved**) |
| L6 | Server-authoritative: the server builds the loaners from data (species by rule L2); the client cannot choose or alter them |
**Risks and honest limits.** (1) Owning a tamed Beast stays worth it because a tamed team of the player's choice can beat what loaners cannot (not simulated: choice effects), but this is not measured. (2) The monetisation effect is the client's concern; DES lowers the taming incentive for the gate by design, which is what the director asked. (3) Loaners from the starters are strong; if they feel like free Beasts, the −1 offset can be raised to −2 for the Warden only (Warden P7 −2: 44 %). (4) Not tested: human use of formation, the UI, balance of loaner use against the Warden's recommended level 7.

## 5. Questions for the client (Q-FM6, new, nothing assumed)
1. Is it acceptable that the NPC Tamer path (VS-1 and later) is reachable without paying any taming price? (L assumes yes through loaners, with no change to taming.)
2. If a free Beast is acceptable (option G) or a free taming (V): how does it enter the purchase ledger and referral commission rules?

## 6. What did not change
No taming price, no ₱ value, no BE/PHP rate, no BC value. Nothing here is CLIENT-APPROVED.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-041) |
