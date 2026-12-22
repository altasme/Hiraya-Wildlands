# KI-DES-051 decision pack: DD-2a to DD-2e, one by one (DES, D-DES-068)

Owner: DES. 2026-12-22. For the director's review. **DIRECTOR DECISION 2026-12-22 (D-DES-070): APPROVE ALL AS RECOMMENDED, for the VS-1 build. DD-2b, DD-2c and DD-2d are approved dependent on DD-2a. The wording quoted under each item as "Exact wording" is the approved text. The sentence below was written before the decision and is kept as history: until the decision, DES changed nothing.** *(Earlier status: NOT YET APPROVED.)* The older records (D-DES-041, D-DES-046) say they were approved and applied; the director's position is that they are not yet approved, so this pack presents them as open and the current build as running on unconfirmed values (flagged). Every number is from DES simulation on the real engine (600 simulated accounts, `starter_parity.md` §5 and §10); **no human playtest**. All values are PROPOSED, none is CLIENT-APPROVED. No decision here touches DD-1, taming, the Warden gate rules, texts or art.

## Overview and dependencies
| Item | Needs | Independent of |
|---|---|---|
| DD-2a Sprigdeer retune | nothing | |
| DD-2b guided first fight | DD-2a (without it Sprigdeer loses the guided fight) | |
| DD-2c early band | DD-2a recommended (without it the band does nothing for Sprigdeer) | |
| DD-2d Warden L7 and hint | DD-2a (the 50 % at L7 holds only after the retune) | |
| DD-2e no wild two-Beast fights | | all others |
Order to decide: a first, then b, c, d, e. Rejecting a changes the answers to b, c and d (shown below).

## DD-2a: Sprigdeer retune
- **Exact wording:** "Change `beast_ph_01` (PH_Sprigdeer) base stats from HP 44, ATK 8, DEF 9, SPD 12 to HP 44, ATK 10, DEF 9, SPD 10, and change `card_leaf_dart` from cost 1, power 9 to cost 2, power 14, for the VS-1 playtest build. Stat budget (hp/4 + atk + def + spd = 40) is unchanged. Other starters unchanged."
- **Where it is now:** values are in `data/` and labelled "director-approved for the VS-1 playtest" (D-DES-041). Not yet confirmed by the director's latest position.
- **Gameplay implications:** Before the retune Sprigdeer loses essentially every early fight (3 % chance of a win in the first three encounters; 9.8 losses in the first ten; median 107 encounters to reach level 3). With the retune alone: 39 % win in the first three, 7.6 losses in ten, level 3 at 9 encounters. Identity kept: Flora, Support cards, three cards at levels 1, 5 and 12, SPD still second of the three starters. Changed: ATK tendency Low to Mid, SPD 12 to 10, and Leaf Dart is no longer the cheap card. Side effects: wild Sprigdeer is tougher for Mudhorn and Hoodfang starters (first-ten losses 4.5 to 6.1–6.2 without the early band) and the Warden is about 14 points easier at the same level (see DD-2d).
- **Dependencies:** none; b, c and d build on it. ART: the Leaf Dart cost gem changes; no art redo.
- **If not approved:** revert to ATK 8, SPD 12, cost 1, power 9 (exact), and DD-2b to DD-2d need re-answering: the guided fight is lost for Sprigdeer (0 % to win it), so a Sprigdeer starter would remain badly behind the others.
- **DES recommendation: approve.** It is the smallest change that makes the first win possible while keeping identity; the alternative that reaches full parity (SPD 6) breaks the identity and is not proposed.

## DD-2b: guided first fight
- **Exact wording:** "While an account's guided fight is pending, owns a tamed starter, and the next wild encounter check in the Dense Forest succeeds, the server creates a fixed encounter instead of a rolled one: level 2, single Beast, capture allowed, the species the starter beats (Sprigdeer meets PH_Mudhorn, Mudhorn meets PH_Hoodfang, Hoodfang meets PH_Sprigdeer). Encounter chance, pity and spacing are unchanged. It is a normal fight with a normal reward, no extra EXP, BC, stat or damage help. A win or capture completes it; a loss, flee or expiry offers the same encounter again at the next successful check, up to 3 attempts, then it is skipped. It counts as wild encounter 1. Nothing marks it as scripted, and no quest is used."
- **Where it is now:** built by ENG (D-ENG-062, `data/onboarding/onboarding_vs1.json`, server only; DES checked the values match the spec).
- **Gameplay implications:** teaches the element cycle in the first fight and makes the first win certain: 100 % win in all three starters at level 1 against the L2 guided Beast (87 % and 43 % at L3 for two of them if the player waits). Alone it does not fix the next ten fights (Sprigdeer 6.3 losses in ten). Risk: the order is fixed, so a player who knows the cycle may find it too easy; the reward is normal so there is no exploit.
- **Dependencies:** DD-2a. ENG data/code exists. Hint H3b wording ("This Beast is weak to your element. Use your first card.") is a text item, not part of this decision.
- **If not approved:** ENG turns the guided fight off through data; first fights are rolled as for any account.
- **DES recommendation: approve** (with DD-2a).

## DD-2c: early level band
- **Exact wording:** "While an account has fewer than 6 resolved wild habitat encounters, each wild encounter takes its level uniformly from [max(2, habitat minimum), 3] instead of the habitat's own range (forest 2 or 3, river 3). Species and rarity roll normally. From the 7th encounter the habitat's own range applies. The cave is not affected (habitat minimum above 3). Cancelled and pending encounters do not count; win, capture, loss, flee and expiry do."
- **Where it is now:** built by ENG (same file).
- **Gameplay implications:** takes the level 5–7 wild Beasts out of the first minutes. With a, b and c together, first-ten losses are 3.2 (Sprigdeer), 4.2 (Mudhorn), 3.8 (Hoodfang); longest loss streak 2.4, 3.1, 2.9. Without c: 6.3, 5.3, 5.3 losses and streaks 6.1, 4.2, 4.1. It is a new encounter rule but changes no combat rule, EXP rule or approved item. Cost: the first six wild fights give gentler levels, so early EXP is lower and a slightly slower first hour in raw level terms (median 3 encounters to level 3, 7–8 to level 5).
- **Dependencies:** DD-2a (otherwise Sprigdeer still loses about 9.7 of ten), ENG implementation exists.
- **If not approved:** ENG turns the band off through data; losses rise as listed above.
- **DES recommendation: approve.**

## DD-2d: Warden level and hint
- **Exact wording:** "PH_Gate Warden stays at level 7 (D-DES-024). The recommended-level hint changes from 'Beasts around Level 8' to 'around Level 7'."
- **Where it is now:** Warden data unchanged at level 7; the hint is text, provisional (D-DES-041), not separately approved.
- **Gameplay implications:** after DD-2a the first-attempt win chance by player level is L6 24 %, **L7 50 %**, L8 71 %, L9 91 % (before: 19, 33, 57, 80). The target band is 30–60 % at the recommended level, so 7 is the right hint after the retune. If DD-2a is not approved, the Warden at level 7 is 33 % for a level 7 team and the hint should stay "around Level 8". Note: these assume three equal-level Beasts; real parties will differ. Simulation only.
- **Dependencies:** DD-2a; the Warden's gate rules and the taming route are not part of this decision.
- **If not approved:** the hint text stays "around Level 8" (text only; no data change).
- **DES recommendation: approve with DD-2a.** If DD-2a is declined, approve "around Level 8" instead.

## DD-2e: no wild two-Beast encounters in VS-1
- **Exact wording:** "In VS-1 every wild habitat encounter has exactly one Beast. The parameter `wild_two_chance_percent` (15) remains in `params.json` unused and no server or client logic reads it. A rule for two-Beast wild fights, if wanted, is a later decision."
- **Where it is now:** no code builds two-Beast fights; the GDD has no rule for them (the number appears only in DES parameter text). Preview wording corrected (D-DES-067).
- **Gameplay implications:** wild fights stay solo-friendly (a one-Beast party can fight and capture); the guided fight and band assume one wild Beast. Two-Beast fights would make solo play harder and need new balance work. Not approving it means leaving an unused parameter that could mislead.
- **Dependencies:** none. Removal of the parameter is optional (data change, not requested now).
- **If not approved (i.e. the director wants two-Beast fights):** DES specifies the rule, ENG builds it, DES re-runs the starter and NPC studies; this reopens balance work and is not in the VS-1 build.
- **DES recommendation: approve.**

## Director decision (2026-12-22, D-DES-070)
DD-2a APPROVED · DD-2b APPROVED (dependent on DD-2a) · DD-2c APPROVED (dependent on DD-2a) · DD-2d APPROVED (dependent on DD-2a) · DD-2e APPROVED. Approved for the VS-1 build on simulation evidence only (600 simulated accounts); the real player experience must be evaluated in the first external playtest, and the metrics are kept as playtest validation targets (`playtest/vs1_playtest_plan.md` §8b). Not CLIENT-APPROVED.

## What DES needed back (history)
Yes or no for each of DD-2a, DD-2b, DD-2c, DD-2d, DD-2e. Until then no data, code or record changes; ENG keeps the current build. A single "approve all as recommended" is enough if you prefer.
