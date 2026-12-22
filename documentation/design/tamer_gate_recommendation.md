# KI-DES-044: final recommendation (concise)

Owner: DES. Date: 2026-12-22. Status: **PROPOSED; director decision HOLD (2026-12-22, D-DES-044). L4, L2 and L5 are proposals, not approved mechanics; no loaner mechanic is to be implemented and no progression data created.** Nothing is implemented, no progression data or ownership/taming rule is changed, and ENG/ART are not asked to build or draw anything. Evidence: `tamer_gate_comparison.md`, `tamer_gate_reassessment.md` (engine simulation, AI players, **no human play**; "best / mean" = best formation / average over all formations; under about 5 points is noise).

## Recommendation
**L4:** in Tamer and challenger battles only, empty player slots up to 3 are filled with loaners at (highest battle-ready owned Beast level − 2); species PH_Sailback then PH_Scalewall (never the player's own species); default cards; no EXP, no ownership; the Tamer's roster is unchanged; owned Beasts are never replaced.

## 1. Why L4 over L2 and L5
| | L2 (starter loaners, −2) | **L4 (Commons, −2)** | L5 (L2 + cap at NPC level −2) |
|---|---|---|---|
| Warden P7, 1 owned (best / mean) | 50 / 14 | **44 / 16** | 50 / 14 |
| Warden P9, 1 owned | 100 / 66 | **100 / 69** | 98 / 37 |
| Hands the player free copies of species it was just offered at the pick screen | **yes** (two unpicked starters) | no | yes |
| Covers the full element cycle for a lone player | yes | no (Aqua, Mecha) | yes |
| Stops helping a player who grinds | no | no | **yes** (punishes grinding) |
Reasons: L4 does not undercut the starter choice or the ₱300 starter product (L2/L5 give away the two starters the player declined), it asks the player to pick elements instead of receiving a free complete cycle, and it does not penalise levelling (L5). Win rates are within noise of L2 at P7, so nothing is lost on difficulty.

## 2. Warden difficulty (L7), win % best / mean, by owned Beasts under L4
| Player level | 1 owned | 2 owned | 3 owned (no loaners) |
|---|---|---|---|
| P6 | 0 / 0 | 13 / 4 | 83 / 26 |
| P7 | 44 / 16 | 57 / 21 | 99 / 50 |
| P8 | 100 / 46 | 99 / 57 | 100 / 71 |
| P9 | 100 / 69 | 100 / 76 | 100 / 90 |
Today (no loaners) one or two owned Beasts reach at most 4 % up to P8. The Warden stays a real fight for a lone Beast (16 % mean at P7) and the mean win rate rises with each owned Beast (16 → 21 → 50 at P7). The gate costs a lone-Beast player about two extra levels (P8–P9 versus P7). The Warden's target (30–60 % first attempt, N-4) is unproven for skilled players: it is already 99 % best-formation for three owned at P7; **no Warden retune before human data**.
Other Tamers under L4 (1 owned, at NPC level): Scout 100/84, Angler 75/32, Prospector 100/63 (today 0 for all).

## 3. Effects
| Area | Effect |
|---|---|
| Collection | owned Beasts stay the strongest option and raise win rates; loaners are fixed stand-ins; no negative incentive to collect |
| Taming expenditure | first Tamer reachable with no spend beyond the ₱300 starter; the ₱600 for two more Commons becomes an optional strength purchase, not a gate. **Revenue effect (client to be told):** fewer players are forced to buy two more Beasts early; Q-FM6 |
| EXP | owned Beasts earn EXP normally; **loaners earn none** and are not participants |
| Rewards (BC first-defeat, items, gate flag) | unchanged and paid to the player; rematch BC bounded by the 24 h cooldown and damping |
| Ownership, taming, ledgers | none: loaners never enter the collection, cannot be captured, tamed, harvested or traded; no ₱, BC or referral flow |

## 4. Exploits and value of owning
1. **Pumping one Beast** (L10 yields L8 loaners): ordinary over-levelling; level offset −2 and fixed rewards leave nothing to farm beyond the normal rematch cooldown.
2. **Rematch BC farming:** easier access makes the daily top-up easier; bounded by cooldown, damping and BC surplus (DD-1 on hold).
3. **Free copies of tamable species:** Sailback and Scalewall are Commons the player can also tame; they are a visible loaner tag, level-locked to the strongest owned Beast, with no EXP, so owning a real Sailback stays better (it earns EXP and can be levelled and specialised).
4. **Fainting or losing with loaners costs nothing** (CR-19); loaners do not exist between fights, so there is no persistence surface or duplication bug surface.
5. **Client tamper:** the server builds loaners from data; the client only shows the tag.
6. **Hint risk:** a lone-Beast player must be told "around Level 7; fewer Beasts, aim for Level 9" or will think the game is broken.

## 5. If the director approves L4 (not before)
DES writes the loaner definition as a proposed data file for ENG's schema, updates H9/H10 and the first-session text, and re-runs the study on final data at 40 runs. ENG builds nothing until then. Needs from the director: DR-8 (L4 / L2 / L5 / reject) and the client's view on Q-FM6.
