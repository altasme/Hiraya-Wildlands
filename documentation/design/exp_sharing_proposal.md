# EXP sharing by rounds survived — PROPOSAL (DES, 2026-12-28)

Status: **APPROVED by the Director (typed "Approve EXP rules" for commit 5e8cfec with DES's recommendations; relayed by QA, 2026-12-28), D-DES-095. ENG is implementing; DES has not verified the implementation.** The text below is the approved rule.
Origin: QA relayed the Director's typed request: EXP shared between all active and participating Beasts; Beasts that fainted early get less than Beasts that lasted the full battle.
Changes GDD §6.2 (status P, so it may change with approval) and `combat_rules.md` CR-18. Values below are PROPOSED; nothing here is a CLIENT-APPROVED item.

## 1. How EXP works today (read from code and data, not tested by DES for this document)

- **Pool:** `totalExp = Σ floor(enemy_level × species.exp_yield / exp_divisor)` over every defeated enemy, plus the captured one (`engine.ts` `end()`, `formulas.ts` `expPerEnemy`). `exp_divisor = 5` (`data/combat/params.json`). Species `exp_yield` in data: 100 (4 species), 180 (3), 300 (1).
- **Recipients:** player Beasts that were ever on the field (`everActive`) **and are not fainted at the end**. Fainted Beasts get nothing.
- **Split:** `expEach = floor(totalExp / recipients)`, equal; the remainder is lost. Bench Beasts that never entered get nothing.
- **When:** only on `victory` or `captured`, and not in PvP (CR-18 X9). `defeat` and `fled` give no EXP.
- **Level-up:** `awardExp` loops `exp >= 20 + 6 × L²` up to level cap 30 (`exp_to_next`, `level_cap`).
- **Same for wild and NPC** battles (no kind-specific rule; GDD §6.1 lists NPC battles as an EXP source).
- **What the server records:** `Unit.everActive` and `fainted` only. `BattleState.round` exists and a `faint` event is emitted, but neither the faint round nor rounds on the field is stored per Beast.
- Example today: a battle with a pool of 60 where two Beasts entered and one fainted early: the survivor gets 60, the fainted one 0.

## 2. Proposed rule

Pool unchanged (section 1). Only the **split** changes.

**Participant:**
- **Fainted Beast:** any player Beast that was on the field at the start of at least one round and then fainted. It always gets at least the floor, even if it was knocked out in round 1 before it could act.
- **Surviving Beast:** on the field at the start of at least 2 rounds **and** acted at least once (used a card or defended). A survivor that was only swapped in and out, or in for one round, or never acts, is not a participant (anti-abuse, section 5).
- Bench Beasts that never fought get nothing.

**Rounds on field** `r_i`: the number of rounds in which the Beast was on the field at round start, counted until its first faint (a Beast that is switched out and back in keeps counting while on the field). `R` = total rounds of the battle.

**Weight** (integer percent): `w_i = max(F, floor(100 × r_i / R))`, with floor `F = 25`. A Beast on the field the whole battle has `w = 100`.

**Share:** `exp_i = pool × w_i / Σw` using integer math with **largest-remainder rounding** (ties: lower uid) so the shares always add up to exactly the pool. The pool is the same as today; nobody loses EXP to rounding.

**Nobody qualifies** (for example the battle ended in round 1, so no survivor reached 2 rounds, and nobody fainted): the pool is split equally among the surviving player Beasts that entered the battle (weight 100 each; same largest-remainder rule). Confirmed by DES 2026-12-28; this is ENG's fallback in `expShares`, which fills a gap in the first version of this document.

"Early" is not a threshold: it is continuous. Fainting in round 1 of 6 gives weight 25 (the floor); fainting in round 5 of 6 gives 83.

## 3. Cases

| Case | Rule |
|---|---|
| Victory, wild or NPC | Rule above. Same formula for both. |
| Captured | Same as victory; the captured enemy counts in the pool (existing N11). |
| Defeat (all player Beasts fainted) | No EXP, unchanged. |
| Fled | No EXP, unchanged. |
| PvP | No EXP, unchanged (CR-18 X9). |
| Fainted Beast | Participates with its reduced weight, at least the floor (new: today it gets 0). |
| Late switch-in that survives | Weight by rounds on field, so less than a full-battle Beast. |
| Bench never entered | 0. |
| Level cap 30 | Share is computed and discarded for a capped Beast (unchanged). |

## 4. Worked examples (pool 60, battle of R = 6 rounds)

1. **One Beast.** Survives: weight 100, gets 60 (same as today). If it faints the battle is a defeat: 0 (same as today).
2. **Two Beasts.** A on the field all 6 rounds (w 100); B faints in round 2 (r = 2, w = 33). Σw = 133. A = 6000/133 = 45.1, B = 1980/133 = 14.9; floors 45 + 14 = 59; the leftover point goes to the largest remainder (B, .89 against A, .11): **A 45, B 15** (corrected 2026-12-28; the first version wrongly gave the point to A; found by QA and confirmed against ENG's `expShares`). Today: A 60, B 0.
3. **Three Beasts.** A all 6 rounds (100); B faints in round 1 (r = 1, 16 → floor 25); C replaces B in round 3 and survives (r = 4, w 66). Σw = 191. Exact: A 31.41, B 7.85, C 20.73; floors 31 + 7 + 20 = 58, the two leftover points go to the largest remainders B then C: **A 31, B 8, C 21**. Today: A 30, C 30, B 0.
4. **Swap-in only.** D enters in round 6 and survives: only 1 round on the field, so not a participant, 0. (A Beast that enters in round 6 and is knocked out in round 6 is a fainted Beast and gets the floor.)
5. **Knocked out before acting.** B is KO'd in round 1 before it acts: it still gets the floor (as in example 3, B = 8).

## 5. Anti-abuse

- **Switch-in-and-leave / feeding a weak Beast:** a **surviving** Beast needs 2 rounds on the field and at least one action, and is then weighted by rounds on field. A Beast that is swapped in for the last round and survives gets nothing. A Beast that is knocked out always gets the floor (the Director's "fainted early gets less, not nothing"); it cannot be farmed, because it must have been on the field at a round start and lost its HP in the fight.
- **Level gap:** no EXP scaling by the level difference between Beasts (none exists today). A low-level Beast that survives a hard fight still gains fast. Left as is for VS-1 (balance work, not this change).
- **Rematch farming:** unchanged; NPC `rematch` rules already cover it.
- Server-authoritative: shares are computed in `server/packages/core` only; the client shows the result.

## 6. Effect on the level curve

Total EXP given per battle is **the same as today** (pool is unchanged and now fully distributed). It moves from "survivors only, equal" to "everyone who fought, weighted by time on the field". Survivors in a battle where a teammate fainted gain **less** than today (example 2: 60 → 46); Beasts that faint gain more than today (0 → 14). `exp_to_next(L) = 20 + 6L²`: L5 needs 170, L10 needs 620, so a share of 14 is under 10% of a L5 level. The species values and the divisor are not touched.

## 7. Choices for the Director (each with DES recommendation)

1. **Pool vs reduction:** keep the total pool and split it by weight (recommended), or give each Beast a reduced share and let the difference vanish.
2. **Floor F for an early faint:** 25% (recommended), 0% (early faint gets nothing, as today) or 50%.
3. **What "early" means:** continuous, by rounds on field out of rounds in the battle (recommended), or a threshold such as "faints in the first half = half share".
4. **Late survivors:** weight by rounds on field (recommended), or full share if still alive at the end.
5. **Who participates:** any Beast that fainted after being on the field at a round start gets at least the floor; a surviving Beast needs 2 rounds on the field and at least one action (recommended). Alternative: survivors need only 1 action.
6. **Defeat and flee:** no EXP (recommended, unchanged), or a small consolation share for the Beasts that fought.
7. **NPC vs wild:** same rule (recommended), or a different pool for NPCs.
8. **Level-gap scaling:** none in VS-1 (recommended), or scale EXP down when the Beast is far above the enemy.
9. **Bench that never entered:** nothing (recommended), or a small bench share (not recommended: weakens the "participating" idea).

## 8. ENG's answers (relayed by message 2026-12-28, ENG-reported, DES did not verify the numbers)

- **Faint round:** derivable only by replaying the event log (`round_start` then `faint`); `end()` sees state, not the log, and the log is stored separately from the settlement. ENG's recommendation: add small `Unit` fields (`roundEntered`, `roundsOnField` or `faintRound`) kept in `engine.ts` where `everActive` is set and where a faint is applied. Rules stay in core, deterministic, integer.
- **Rewards:** add `shares: Array<{uid, exp}>` next to `expEach` (kept, so old clients and journey checks still work); the result screen reads `shares[uid]` when present. The settlement that credits EXP (collection package, `battle_settlements`) must use the same shares or the screen would lie: this is the bigger part.
- **Size and risk:** core about 40-60 lines + tests (property test: shares sum to `totalExp`, none negative, deterministic); settlement about 20 lines + a test that stored EXP equals shown shares; client about 20 lines. About 1 ENG day. **MEDIUM risk**: touches the EXP ledger path (economy correctness, risk #4). No schema change or migration needed.
- **Needs from the Director:** the formula, the rounding-remainder rule, whether a fainted Beast still gets a share, wild vs NPC, the minimum share (choices 1-9 above).
- Not started; waiting for approval. GDD §6.2 and `combat_rules.md` CR-18 text to be updated by DES after approval.
