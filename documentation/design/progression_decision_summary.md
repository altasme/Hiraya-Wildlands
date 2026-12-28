# Decision summary — progression and balance (after the director review of 2026-12-21)

Owner: DES. One page for the director: what is accepted, what stays PROPOSED, what needs approval. Nothing here changes a CLIENT-APPROVED rule.
Evidence: `progression_balance_review.md`, `economy_progression_impact.md`, `combat_duration_analysis.md`, `balance/out/`.

## A. Accepted by the director (kept as the working baseline; still PROPOSED until the client approves)
| # | Item | Decision recorded |
|---|---|---|
| A1 | EXP formula `exp_to_next = 20 + 6 L²`, battle EXP `floor(enemy_level × exp_yield / 5)` | Kept unchanged as the proposed baseline. No change to formula or harvest rewards without a director decision |
| A2 | EXP distribution | **SUPERSEDED 2026-12-28 by D-DES-095** (EXP shared by time on the field, fainted Beasts get at least the floor; see `exp_sharing_proposal.md`). Earlier text: **Option A kept**: EXP is split among surviving participants. B and C are not implemented. Edge cases are now in `combat_rules.md` CR-18 X1–X12, N14–N15, vectors T-EXP-4…9 |
| A3 | Rarity | +0 / +5 / +10 % **base-stat budget** kept for further testing; rarity does not decide combat superiority; species and team-synergy tests continue as the roster grows |
| A4 | Level-gap EXP scaling | **Not implemented.** Risk-free low-level farming is handled through BC and drop rewards (DES-008) |
| A5 | Review findings | Accepted as an analytical baseline (SIM, not engine-verified) |

## B. Still PROPOSED / candidate (not approved rules)
| # | Item | State |
|---|---|---|
| B1 | Round-40 limit with higher-HP-% tie-break | **Candidate** only. Not in `combat_rules.md` as a rule. Evidence: `combat_duration_analysis.md` §7. Open: PvP draws, limit by level, close-margin handling |
| B2 | `exp_yield` 100/180/300, hit/heal/stat data in `data/beasts`, `data/cards`, `data/combat/params.json` | PROPOSED (D-DES-011); unchanged by this review |
| B3 | 30 battles/hour, 1.15 enemies per battle, 80 s + 5 s/round time model | PROPOSED assumptions used for estimates; TBD until play-tests (DES-013) |
| B4 | N14: level-capped survivors count in N | PROPOSED default, alternative noted |

## C. Needs director approval or review (flagged)
| KI | Decision needed | What DES recommends / provides |
|---|---|---|
| **KI-DES-015** | Intended **Level 30 progression target** (hours to L30). It sets the payout rate of the CA harvest tables (L30 returns 2.0–3.0× the taming price in reference value, tier 10 returns 1.0×) | Options table in `economy_progression_impact.md` §7. Keep the baseline for VS-1 testing; decide before any payout is enabled |
| **KI-DES-016** | Challenger/combat outcomes are near-deterministic and depend on formation (0–100 % swings) | Challenger = complete battle configuration (section D); widen variance only if play-tests feel scripted |
| **KI-DES-017** | Why fights lengthen (HP ×1.9, damage per hit flat, % heals) and which root-cause fix, if any | Cause established; fix options listed (level-scaled damage, HP growth, heal model); none adopted |
| KI-DES-012 | Stalemate rule (B1) | Candidate; needs approval before ENG-008 builds the battle loop |
| Q-E2 / Q-E1 | Epic L30 12 BE vs ₱3,750; BE→PHP rate | Client questions, unchanged |

## D. DES-009 challenger definition (requirements, not yet built)
A challenger is a **complete battle configuration**, not a Beast list with a level. Each challenger file (schema to be requested from ENG) must define:
1. **Roster:** species, count, party size (party size is fixed by the rules, because bench depth decides full-team fights: SIM +50 points).
2. **Levels** per Beast (a range per region band is allowed, e.g. L8–L9).
3. **Formation and rows** (Front/Mid/Back) per Beast.
4. **Cards and abilities:** equipped cards per Beast (from the unlocked set at that level; unlock levels are 1/5/12).
5. **Element composition** with the matchup score against the expected player teams, recorded in the file's comment.
6. **AI behaviour and targeting:** a named AI profile (target choice, when to heal/guard, when to use cooldown cards, whether Defend is used); the sim's heuristic is a starting point, not the final profile.
7. **Test matrix before a challenger is accepted:** the challenger must stay inside the target band (starter-team win 40–60 %, P) against **several reasonable player configurations**, not one starter lineup:
   - the six row orders of the three starters (report the spread, not only the mean);
   - starters plus an early capture swap (e.g. 04, 06 or 08 replacing one starter) at the expected player level ±1;
   - a tank-heavy, a striker-heavy and a support-heavy team made from the VS-1 roster;
   - with and without three bench Beasts.
   Acceptance rule (P): median within 40–60 %, no reasonable configuration below 15 % or above 85 %; a tutorial or hint covers formation if the spread is wide.
8. Do not tune only by level: change composition, cards, elements and AI first; level is the last lever.

ENG request (to be sent in the handoff): a challenger/NPC schema carrying the fields above (R-DES-006).

## E. Next work
1. DES-008 analysis of BC and drop rewards (started: `bc_rewards_analysis.md`): reward structure that removes risk-free farming without penalising exploration and collection.
2. DES-009 with the challenger definition above (needs ENG's POI/NPC/region and challenger schema).
3. On approval: write round-40 (if approved) into `combat_rules.md`; apply the KI-DES-017 decision; set the L30 target.

Not changed by this summary: any CLIENT-APPROVED value, the GDD, `data/`, or `combat_rules.md` rules other than the documented CR-18 edge cases.
