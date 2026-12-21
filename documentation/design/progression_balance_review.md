# Progression and combat balance review (DES-007 validation pass)

Owner: DES. Date: 2026-12-21. Triggered by the director's validation directive.
**No data value, rule or GDD text was changed by this review.** It only measures and recommends.

Evidence labels used for every line below:
**CA** = CLIENT-APPROVED · **P** = PROPOSED · **SIM** = SIMULATION RESULT (DES prototype, not authoritative) ·
**TBD** · **DECISION** = REQUIRES CLIENT/DIRECTOR DECISION.

Method and limits: all SIM figures come from `balance/proto_sim.py` + `balance/review_runs.py` (Python, own AI,
deterministic seeds; commands in §9). Assumptions that are not rules: 30 battles/hour (P), 1.15 enemies per
battle (the 15% two-enemy chance, `wild_two_chance_percent`), one AI profile for both sides, time per battle =
80 s + 5 s per round (TBD). Re-run everything on `tools/balance_sim` when ENG-009 exists (KI-DES-014).
Correction: `progression.md` §4 counted 1 enemy per battle; with the 1.15 factor three Beasts reach L10 in
**~49** forest battles, not 57–71. The figures below supersede it.

**Director response (2026-12-21):** accepted as an analytical baseline. Retained: EXP formula (baseline), Option A, rarity budget, no EXP gap scaling; round-40 stays a candidate;
KI-DES-015/016/017 flagged. Follow-ups: `progression_decision_summary.md`, `economy_progression_impact.md`, `combat_duration_analysis.md`, `bc_rewards_analysis.md`.

## 1. EXP progression (L1–L30)

Fixed facts: harvest at L10 and L30, level cap 30, no Tamer EXP are **CA**. The formula `20 + 6 L²`, the battle-EXP
formula and `exp_yield` 100/180/300 are **P** (GDD §6.2 marks the formula P).

- EXP per level and cumulative EXP for all 30 levels: `balance/out/exp.md` §1a. Milestones: L5 260 · L10 1,890 ·
  L15 6,370 · L20 15,200 · L25 29,880 · L30 51,910 (**SIM**/arithmetic).
- Battles to milestone, fixed-level enemies (3 active Beasts, hours at 30 battles/h):

| Enemy | L10 | L20 | L30 |
|---|---|---|---|
| forest L5 Common | 49 (1.6 h) | 397 (13 h) | 1,354 (45 h) |
| river L8 Rare | 17 (0.6 h) | 138 (4.6 h) | 470 (16 h) |
| cave L12 Rare | 11 (0.4 h) | 92 (3.1 h) | 313 (10 h) |
| cave L12 Epic | 7 (0.2 h) | 55 (1.8 h) | 188 (6.3 h) |

One active Beast needs one third of those battles (forest L5 Common: L10 in 16, L30 in 451). Full tables: `balance/out/exp.md` §1b–1c.

- **On-curve content** (enemy level = Beast level), battles per level-up for 3 active Common-yield enemies: 3.4 at L1,
  8 at L10, 16 at L20, 23 at L29. L1→L30 takes **~351 battles ≈ 12 h** (Common enemies) or **~195 battles ≈ 6 h**
  (Rare enemies) with three active Beasts; 4 h / 2 h with one (**SIM**).

**Findings**
1. The curve is **sustainable but fast on-curve**: battles per level-up grow only linearly with level (EXP to next is
   quadratic, enemy EXP is linear in enemy level). Nothing becomes impossible if enemy level tracks the player.
2. It is **slow only when content lags the player**: with only L5 enemies a 3-Beast team needs >60 battles per
   level-up from L20; with L12 enemies the first level-up that exceeds 60 battles never occurs, but L1→L30 still takes 564 battles.
3. **Economy consequence (important):** L30 is the second harvest point (**CA**), so time-to-L30 is a BE faucet rate. If a
   dedicated player can reach L30 in 6–12 h, harvest volume per player is high. The pace target is a business decision (**DECISION**, KI-DES-015).
4. Future content support: the curve works only if each region's wild level band rises with the player. VS-1 supports
   L1–L12 (forest L2–7, river L3–8, cave L5–12). Reaching L30 needs regions up to ~L30 (post-VS-1, **TBD**).
5. Formula sensitivity (**SIM**, not applied; `exp_to_next = 20 + k L²`, on-curve, 3 active):

| k | cumulative L10 | cumulative L30 | L1→L10 battles | L1→L30 h (Common / Rare enemies) | 1 active, Common |
|--:|--:|--:|--:|--:|--:|
| 6 (current) | 1,890 | 51,910 | 43 | 12 / 6 | 4 h |
| 10 | 3,030 | 86,130 | 66 | 19 / 11 | 6 h |
| 15 | 4,455 | 128,905 | 95 | 29 / 16 | 10 h |
| 20 | 5,880 | 171,680 | 125 | 38 / 21 | 13 h |

Raising k also slows the first levels (L10 harvest) by the same proportion, which hits the early experience; changing
`exp_yield` shifts everything equally. A pace that is slower late but unchanged early needs a different curve shape,
which is a new proposal, not a tuning. **Recommendation (P): keep `6 L²` for VS-1.** Revisit k only after the
director sets a time-to-L30 target (DECISION) and DES-008 has the BE faucet sheet.

## 2. EXP distribution rule

Rules compared (**SIM**, `balance/out/dist.md`): **A** current CR-18: split among surviving participants ·
**B** split among all participants, fainted included · **C** split among the whole registered party (interpretation of
"all registered battle participants": 6 Beasts, including never-fielded bench; ask the director if another reading was meant).
Campaign: forest enemies at party level −2…+1, 12 seeds, 300 battles. "Solo" = 1 active Beast, 5 on the bench; "team3" = 3 active.

| Strategy / rule | battles to lead L10 | lead L @100 | bench avg @100 | party avg @300 | lead L @300 |
|---|--:|--:|--:|--:|--:|
| solo A | 25 | 20.4 | 7.3 | 13.1 | 30 |
| solo B | 19 | 23.1 | 6.2 | 12.9 | 30 |
| solo C | 78 | 11.0 | 11.0 | 19.0 | 19 |
| team3 A | 40 | 15.4 | 4.8 | 17.6 | 27.2 |
| team3 B | 37 | 15.9 | 4.8 | 17.8 | 28.0 |
| team3 C | 72 | 11.5 | 11.5 | 19.9 | 19.9 |

Carry scenario (lead L25 solo, five L1 Beasts never fielded, 100 battles): bench ends at L1.0 under A and B, **L12.0 under C**.

| | A (current) | B (incl. fainted) | C (whole party) |
|---|---|---|---|
| Levelling speed of the lead | fastest solo (25 battles to L10) | similar to A (19 solo; small gain because wild fights rarely faint anyone) | ~2–3× slower (72–78) |
| Incentive to bench | **strong**: solo is 1.6× faster to L10 than team3 and levels 3× faster per Beast | same as A | **none**: solo is not faster; spare Beasts level for free |
| Incentive to use a full team | weak (only survival variety, rows, elements) | weak, slightly better (fainting no longer costs EXP) | strong for party breadth, none for fielding |
| Exploits | benching; tag-in a weak Beast at the end (needs it active and alive) | tag-in then let it faint still pays | **AFK power-levelling**: a L25 lead raises five L1 Beasts to ~L12 in 100 battles with no risk to them |
| Casual player (~100 battles) | lead L15–20, bench L5–7: shallow roster | same | everything ~L11: even roster, no top end |
| Dedicated (~300 battles) | lead L27–30, bench L8–10: strong lead, weak bench | same | whole party ~L20 |

**Result:** A and B are nearly the same in PvE; B only matters when Beasts faint. C removes the benching incentive but
creates the strongest power-levelling exploit and delays first harvest at L10 by ~2–3× (affects the BE faucet, KI-DES-015).
**No replacement recommended.** Keep A (**P**) and accept benching for VS-1. If breadth of use is wanted, a **TBD** option is
A plus a small participation share for non-fainted benched members that is capped (e.g. bench receives 25% of the
active share); it was not simulated here and needs a new directive. **DECISION** if the director wants the benching incentive removed.

## 3. Rarity balance

Rule in data (**P**, D-22): rarity lift is applied **at authoring time to the base-stat budget**, before growth, and does not change growth.
- **Exact allocation:** base budget `S = hp/4 + atk + def + spd` = **40** Common, **42** Rare (+5%), **44** Epic (+10%).
  All hp values are multiples of 4, so S is an exact integer; **no rounding exists** in the data or the runtime formula
  (`stat(L) = base + floor(growth_tenths × (L−1) / 10)`; floor only on growth).
- **Rule for future species (P):** `S_target = floor(S_common × (100 + lift) / 100)` with hp a multiple of 4; a species may spend S
  across stats, but the lift is a budget, not a multiplier on each stat.
- **Before or after growth:** before (in the base); growth totals (≈24–25 S) are the same for all rarities, so the lift **shrinks with level**:
  Rare +5.0% at L1 → +3.3% L10 → +2.6% L30; Epic +10.0% → +7.3% → +4.5% (**SIM**/arithmetic).
- **Species performance at equal level**, random distinct 3v3 teams, inclusion win rate (draws 0.5; **SIM**, 2,500 fights per level):

| Beast | rarity | L5 | L10 | L20 | L30 |
|---|---|--:|--:|--:|--:|
| 01 Sprigdeer (support) | Common | 40 | 39 | 42 | 44 |
| 02 Mudhorn (tank) | Common | 50 | 55 | 55 | 53 |
| 03 Hoodfang (striker) | Common | 47 | 49 | 50 | 51 |
| 04 Sailback (striker) | Common | 45 | 44 | 42 | 42 |
| 05 Sparkeel (controller) | Rare | 44 | 44 | 41 | 40 |
| 06 Scalewall (tank) | Rare | 55 | 53 | 53 | 52 |
| 07 Glimmerbat (caster) | Epic | 65 | 59 | 59 | 56 |
| 08 Stinkbloom (healer) | Rare | 53 | 56 | 58 | 61 (35% draws) |

**Findings:** (1) rarity does **not** order performance: Rare 05 sits below Commons 02 and 03 at every level; Common 02 beats Rare 05 and
ties Rare 06. (2) Common Beasts stay useful: 02 and 03 are at or above 50% through L30. (3) The Epic is the top
performer but its edge falls 65→56 as the lift shrinks, which is a healthy trend. (4) 08's rise is partly stall draws (35% at L30), so it
depends on the stalemate rule (§4). (5) The weakest Beasts are the support (01) and controller (05): role value is
not captured by a team win-rate; that is a card/synergy question (§6). **Recommendation (P): keep +0/+5/+10 as a budget at base for VS-1; do not
scale growth by rarity.** Rarity's main role stays collection value and harvest reward (**CA** via GDD §6.4), not combat dominance.
Changing the lift to scale with growth is **TBD** and not recommended until real regions exist.

## 4. Combat stalemates

Reported cause confirmed (**SIM**): a tank + healer on each side cannot out-damage the heal and the guard.
Matchups with ~100% draws at L10: `07/06/08` mirror (99%), `06/08/02` mirror (44%); at L25: `07/06/08` 99%, forest `01/03/08` 93%, `06/08/02` 100%.
Over 400 random 3v3 pairs, draws are 2.2% at L10 and **13.8% at L25**; average fight length rises from 12.6 to 22.6 rounds
(HP grows faster than fixed card power).

| Variant (P experiments) | draws L10 / L25 | fights hitting the trigger L10 / L25 | caster+tank mirror draws L25 | tank-heal mirror draws L25 |
|---|---|---|---|---|
| none (60-round draw) | 2.2 / 13.8 % | – | 99 % | 100 % |
| **T1 round 40, higher HP %** | **0.0 / 0.2 %** | 3.5 / 18.0 % | 14 % | 37 % |
| T2 round 40, higher absolute HP | 0.0 / 0.0 % | 3.5 / 18.0 % | 14 % | 37 % |
| T3 round 30, higher HP % | 0.0 / 0.2 % | 5.5 / 24.2 % | 14 % | 0 % |
| E1 damage +10%/round after r20 | 0.0 / 0.2 % | 10.8 / 36.2 % | **100 %** | 0 % |
| E2 damage +5%/round after r15 | 0.2 / 1.5 % | 22.2 / 51.0 % | **100 %** | 88 % |
| H1 heals ×50% after r20, 0 after r30 | 0.0 / 0.5 % | 10.8 / 36.2 % | 85 % | **100 %** |
| H2 heals ×50% after r15, 0 after r25 | 0.0 / 0.0 % | 22.2 / 51.0 % | 68 % | 88 % |

Mirror fairness (side A win %, L10/L25) stays within 40–60% for every variant; starters mirror is unchanged (52–59%).

- **Escalation and heal limits do not reliably end the worst stalls** (the damage floor of 1 and guard/defence mean two tanks
  still cannot hurt each other), and they change the feel of long but ordinary fights (22–51% of L25 fights reach their trigger).
- **A round limit with a HP tie-break ends essentially all stalemates** and is inert in fights that finish first.
  HP% and absolute HP gave identical outcomes in this test; HP% is the safer choice because it does not favour teams with a larger HP total.
- Residual draws are exact HP% ties (symmetric mirrors with both sides full).

**Recommendation (P, not written into `combat_rules.md`):** at the end of round **40**, the side with the higher total remaining HP % wins; an exact tie is a
draw (PvE: no EXP/BC reward, retry; PvP draw handling = **DECISION**, also for ranked results). **DECISION** for the director: approve a round limit.
Caveat: at L25 the limit decides ~18% of random fights, which means fights are too long at high levels. Follow-up (**TBD**): scale damage or lower
HP growth so that ≥ 95% of fights end by round 25 before level-20+ content is built.

## 5. Level-gap farming

**SIM** (starter 03 alone vs one wild forest enemy, 300 fights per row, time model 80 s + 5 s/round; full table `balance/out/gap.md`):

| Lead | Enemy | gap | win % | rounds | lead HP lost % | EXP/battle | EXP per hour vs on-level |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 20 | 20 | 0 | 60 | 5.9 | 56 | 536 | 100 % |
| 20 | 14 | 6 | 76 | 4.3 | 34 | 374 | 75 % |
| 20 | 10 | 10 | 100 | 3.9 | 29 | 268 | 55 % |
| 20 | 5 | 15 | 100 | 2.7 | 14 | 135 | 29 % |
| 30 | 15 | 15 | 100 | 4.2 | 24 | 393 | 58 % |

(Win % counts draws as non-wins; on-level solo losses reflect a single Beast against a full wild Beast, not a balance target.)

**Result:** EXP per hour **falls** as the gap grows (29–58% at gap 15), because enemy EXP depends on enemy level (CR-18). So the formula is
**self-limiting: low-level farming is never the best EXP source** and no level-gap scaling is needed for EXP (**P**: do not add it).
What *is* exploitable is risk: at gap ≥ 10 wins are ~100% with 14–33% HP lost, so a bot or AFK loop is safe. That is a **reward** problem, not an EXP problem:
BC, drops and capture chances per battle must not be flat (DES-008, **TBD**), and an anti-bot/fatigue rule is a **DECISION**.

If the director still wants EXP scaling, the PROPOSED formula (not applied) is: `m = clamp(100 − 10 × (gap − 5), 10, 100) %`
with `gap = recipient level − enemy level`, applied per recipient. Impact for an L20 lead (1 active): vs L15 enemies none (gap 5); vs L10 enemies 11 → 21 battles per level;
vs L5 enemies 21 → 210 battles per level (effectively closing the farm). It would also slow benched/low Beasts that fight much weaker enemies, so it must be
tested with the distribution rule (§2).

## 6. Challenger balance

Target (**P**): starters vs regional challenger 40–60%. **SIM** findings (`balance/out/challenger.md`, `challenger2.md`):
> **Correction 2026-12-21:** there are no row roles; every formation is legal. Where this section says "recommended" or "reasonable" order, read "one of the six formations"; the DES-009 evaluation (`world/vs1_region.md`) tests all formations of each team set.

1. **Formation decides the result.** With variance only 90–110%, fights are close to deterministic: the same challenger gives the starters 0% to 100% depending on the
   starter row order (`03` Hoodfang in front scored 0% against all three of the best candidates). A single "win %" is meaningless unless the **player formation** is defined.
2. **No same-level composition holds 35–65% at all of L5, L8 and L10** with the recommended order 02/03/01 (0 of 60). Starter win rate vs the best candidates moves
   from 12–32% at L5 to 60–86% at L10. The cause is not only levels: cards unlock at L1/5/12, the starters' tank/striker power outgrows Common/Rare challengers, and 05/07 depend on a second card.
3. **Species effect** (mean starter win % with the species on the challenger team, all orders): L5: 04 24, 05 28, 06 19, 07 **7**, 08 23; L10: 04 48, 05 51, 06 40, 07 **38**, 08 41.
   Glimmerbat (07, bypass, Empower ally) and Scalewall (06, guard) make the hardest teams; Sailback/Sparkeel the easiest.
4. **Elements:** none of the 5 non-starter species counters the starter trio (best element score 0, most −45/−90 in the starters' favour). The roster has no real counter to Flora/Terra/Venom
   (consistent with KI-DES-006), so a challenger cannot win on elements. A **mirror rival** that uses starter species is balanced by symmetry (starter mirror 49–52%) and is a P option.
5. **Synergy:** the near-balanced candidates combine a controller or caster (05, 07) with a front Aqua/Mecha body; teams that put 07 at the back and 05 in front are the least formation-sensitive
   (e.g. `05/07/04`: starters 33–49% for orders with 02 or 01 in front; 0% only when 03 is in front).

**Recommendation (P):** do not set a single challenger level yet. For DES-009, define the challenger as a **team + level + the starters' recommended formation**,
choose from `05/07/04`, `07/05/04`, `04/05/07` (starters 33–46% at L8 with 02/03/01) or the mirror rival, and set its level to the expected player level +0 or +1.
Re-run on ENG-009; then add a tutorial hint about formation, because 0% vs 49% is decided by row order. **TBD:** real challenger, NPC card loadouts, and whether an Epic (07) may appear on an NPC team (Q-W1).

## 7. Recommendation summary

| # | Item | Status | Recommendation |
|---|---|---|---|
| 1 | EXP formula `20+6L²`, yields 100/180/300 | P + SIM | Keep for VS-1; document k sensitivity; choose k only after a time-to-L30 target |
| 2 | Time-to-L30 target | **DECISION** | Director sets hours; BE faucet link (KI-DES-015) |
| 3 | EXP split rule | P (current A) | Keep A; B ≈ A; C rejected as default (power-levelling, slow L10) |
| 4 | Bench incentive | **DECISION** | Optional capped bench share (TBD, unsimulated) |
| 5 | Rarity +0/+5/+10 | P + SIM | Keep as base budget; no growth scaling; rarity ≠ dominance |
| 6 | Round limit 40 + HP % tie-break | P + SIM | Recommend; needs director approval, then CR rule + test vectors |
| 7 | Fight length at L25+ | TBD | Scale damage or HP growth before level-20+ content |
| 8 | Level-gap EXP scaling | P (not applied) | Not needed for EXP; handle farming in DES-008 rewards |
| 9 | Challenger | TBD / P | Team + level + formation; use 05/07/04-style teams or mirror rival |
| 10 | Variance 90–110% | P | Consider widening only if outcomes feel too deterministic (see §6.1) |

## 8. Not done / limits
- Not re-run on the real engine; one AI profile; no capture, items, flee, Defend, Switch (KI-DES-014).
- Rule C interpretation, bench-share option and gap scaling are described, not adopted.
- Fight length at L25–30 and PvP draw handling are open. No GDD text changed; no CLIENT-APPROVED value touched.

## 9. Reproduce
```bash
for m in exp dist rarity stall gap challenger challenger2; do
  python3 -I documentation/design/balance/review_runs.py $m > documentation/design/balance/out/$m.md
done
```
(`challenger2` uses `--pairs 400`; defaults give the numbers above. Runs take about 5–10 minutes in total.)
