# Economy impact of EXP progression (director review 2, item 1)

Owner: DES. Date: 2026-12-21. **Analysis only.** The EXP formula, `exp_yield`, harvest rewards and prices are unchanged.
Labels: **CA** CLIENT-APPROVED · **P** PROPOSED · **SIM** simulation or arithmetic from the DES prototype
(`balance/review_runs.py econ`, outputs in `balance/out/econ.md`) · **TBD** · **DECISION** = needs the director.
**No BE→PHP rate is used anywhere.** `be_to_php` is unset (Q-E1); money values below are the **CA PHP reference values**
(GDD §6.4: "reference values; they do not independently establish a guaranteed cash payout") and the **CA taming prices**.

## 1. How the loop is wired (CA unless marked)

```
PHP (taming price) ──► Beast `tamed` ──► EXP from battles (P) ──► Level 10 / Level 30 ──► Harvest (permanent) ──► BE credit (CA)
BC (battles, quests) ──► capsules, potions (P prices)                                                      └─► BE uses / withdrawal (rate TBD, 10 % fee, ₱1,000 min CA)
```
- A **captured** Beast cannot battle until taming is paid; only a **tamed** Beast can level or be harvested (GDD §4.2). So every Beast that is ever harvested has had its taming price paid.
- A Beast is harvested **once**, permanently, at the highest tier reached (L10–29 → tier 10, L30 → tier 30; GDD §6.3 P).
- BE comes **only** from harvesting (and other future approved sources, GDD §10.3). BC is separate and never converts to BE (CA).
- A captured wild Beast keeps its **current level** (GDD §5.5). A wild L10+ Beast (VS-1 cave band is L5–12) can be tamed and harvested at tier 10 without any levelling.

## 2. The harvest tables as a return multiple (CA numbers)

| Rarity | Taming price | Harvest L10 (reference) | L10 ÷ price | Harvest L30 (reference) | L30 ÷ price | Reference gain at L30 |
|---|--:|--:|--:|--:|--:|--:|
| Common | ₱300 | 1 BE, ₱300 | **1.00×** | 2 BE, ₱600 | **2.00×** | ₱300 |
| Rare | ₱600 | 2 BE, ₱600 | **1.00×** | 4 BE, ₱1,200 | **2.00×** | ₱600 |
| Epic | ₱1,500 | 5 BE, ₱1,500 | **1.00×** | 12 BE, ₱3,750 | **2.50×** (Q-E2) | ₱2,250 |
| Mythic | ₱4,500 | 15 BE, ₱4,500 | 1.00× | 45 BE, ₱13,500 | 3.00× | ₱9,000 |
| Legendary | ₱15,000 | 50 BE, ₱15,000 | 1.00× | 150 BE, ₱45,000 | 3.00× | ₱30,000 |

**Finding (SIM/arithmetic):** the tier-10 harvest returns exactly the taming price in reference value (before the 10 % withdrawal fee and with the rate unset);
the **only tier with a reference gain is level 30** (2.0×–3.0×). Levelling from L10 to L30 therefore "buys" the whole gain,
which is why EXP pace is the throttle on the payout rate. The multiples themselves are fixed by the CA tables and do not depend on EXP.

## 3. Time to Level 10 and Level 30 (SIM; 30 battles/h is P, 1.15 enemies per battle)

| Content (enemy level = Beast level) | Active Beasts | Battles / hours to L10 | Battles / hours to L30 |
|---|--:|--:|--:|
| Common-yield enemies (100) | 3 | 43 / 1.4 h | 351 / 11.7 h |
| Common-yield | 1 | 14 / 0.5 h | 117 / 3.9 h |
| Rare-yield (180) | 3 | 24 / 0.8 h | 195 / 6.5 h |
| Rare-yield | 1 | 8 / 0.3 h | 65 / 2.2 h |
| Epic-yield (300) | 3 | 14 / 0.5 h | 117 / 3.9 h |

Fixed-level enemies (forest L5/L7, cave L12): see `progression_balance_review.md` §1 (e.g. forest L5 Common: 49 battles to L10, 1,354 to L30 for three active).

## 4. Harvest frequency: a conservation law under rule A (SIM)

Under Option A the **total EXP income per hour** does not depend on how many Beasts are fielded (the split changes who gets it, not how much exists;
losses are only remainders, fainted shares and capped Beasts, CR-18 X2/X4/X8). So:

`L30 Beasts per hour = EXP per hour ÷ 51,910` and `reference gain per hour = L30 Beasts per hour × (L30 reference − price)`.

| Content | EXP / battle | EXP / hour | Hours per L30 Beast | Common: BE / hour | Common: reference gain / hour |
|---|--:|--:|--:|--:|--:|
| forest L7 Common | 161 | 4,830 | 10.7 | 0.19 | ₱28 |
| river L8 Rare | 331 | 9,936 | 5.2 | 0.38 | ₱57 |
| cave L12 Rare | 497 | 14,904 | 3.5 | 0.57 | ₱86 |
| cave L12 Epic | 828 | 24,840 | 2.1 | 0.96 | ₱144 |
| future L20 Rare | 828 | 24,840 | 2.1 | 0.96 | ₱144 |
| future L30 Rare | 1,242 | 37,260 | 1.4 | 1.44 | ₱215 |

Reading: **payout rate rises with the enemy level, not with the formation** (benching changes who levels first, not how many Beasts reach L30 per hour).
EXP per BE: tier 10 pays 1 BE per 1,890 EXP, tier 30 pays 2 BE per 51,910 EXP (25,955 EXP per BE), but only tier 30 has a reference gain.
Rule A keeps this conservation; rule C would also conserve it but needs no fielding (rejected, review §2).

For a 3-Beast team reaching L30 in T hours the reference gain per hour (price netted out) is: Common ₱300×3÷T, Rare ₱600×3÷T, Epic ₱2,250×3÷T:

| T (hours to L30) | Common team | Rare team | Epic team | Beasts harvested per month at 40 h / 100 h of play |
|--:|--:|--:|--:|--:|
| 6 | ₱150/h | ₱300/h | ₱1,125/h | 20 / 50 |
| 12 (current, Common on-curve) | ₱75/h | ₱150/h | ₱562/h | 10 / 25 |
| 25 | ₱36/h | ₱72/h | ₱270/h | 4.8 / 12 |
| 50 | ₱18/h | ₱36/h | ₱135/h | 2.4 / 6 |
| 100 | ₱9/h | ₱18/h | ₱68/h | 1.2 / 3 |

(Beasts per month = 3 × hours ÷ T; each needs its taming price paid first, so the player's spend is 3 × hours ÷ T × price.)

## 5. BC and BE generation

- **BE** is generated only by harvests: BE per Beast is fixed (§2). EXP pace sets only **how fast** it is generated per player. BE total = Σ harvested Beasts × BE tier.
  Funding the payout depends on things outside DES: the BE→PHP rate (Q-E1, unset), the 10 % fee (CA), BE sinks (cosmetics, services, marketplace; CA, undesigned) and
  taming revenue. **DES does not set or imply any of them.**
- **BC** is generated by battles, quests, exploring and raids (CA); the EXP formula does not create it, but battles per hour does. BC per battle is not set (DES-008, `bc_rewards_analysis.md`).
  BC sinks in VS-1: capsules (price P, TBD) and Healing Potions (500 BC, CA). BC and BE are separate ledgers with no conversion (CA).
- Because capture needs capsules (BC) and levelling needs the taming fee (PHP), BC has **no direct effect** on harvest value except through capsule cost per captured Beast.

## 6. Long-term progression (SIM + P)

1. **At the current pace** (L30 in ~4–12 h for 1–3 active on-curve) a dedicated player can cycle many Beasts per month (§4). Retention of a Beast (not harvesting) is then a
   deliberate choice: the Beast keeps its battle value, harvest value is realised only once, permanently (CA).
2. **Beyond L30:** Q-B4 (is there progression past 30?) is open. At the cap the only EXP sink is harvest; a retained L30 Beast has no further growth.
3. **Content supply:** the harvest rate rises with enemy level, so wild level bands (DES-009) are the second throttle. VS-1 bands (L2–12) cap EXP/hour at ~15–25k, i.e. ≥ 2–3.5 h per L30 Beast.
4. **Exploration and collection** are not rewarded by EXP; they should be rewarded by BC/drops/first-time bonuses (`bc_rewards_analysis.md`), so that pace changes do not punish them.

## 7. Options for the Level 30 target (KI-DES-015, **DECISION**) — none adopted

| Option | L30 target (3 active, on-curve) | Lever | Consequence (SIM) |
|---|---|---|---|
| Keep | ~4–12 h | none (current) | fastest cash-out; highest payout rate per active hour; L10 harvest in ~0.5–1.4 h |
| Slower late | ~25–30 h | formula k = 15 (`exp_to_next = 20 + 15 L²`, 29 h) or yields ×0.47 (25 h) | L10 takes ~95 battles (3.2 h) at k = 15; k changes shape, yields change everything equally |
| Much slower | ~50 h | yields ×0.23 (a k near 30 would be similar, extrapolated, not run) | L10 ≈ 6 h; early game likely feels slow; gain/hour ₱18 (Common team) |
Formula sensitivity table: review §1. **Recommendation (P):** keep `20 + 6 L²` and the yields as the baseline for VS-1 testing; collect real play-test pace data (DES-013); decide the L30 target
before any external payout is enabled (payments/withdrawals are feature-flagged, CLAUDE.md §4). **Do not change the formula or harvest rewards without the director.**

## 8. Findings summary

| # | Finding | Status |
|---|---|---|
| 1 | Tier-10 harvest equals the taming price in reference value; only L30 has a reference gain (2.0×–3.0×) | CA numbers, SIM reading |
| 2 | Payout rate = EXP/hour ÷ 51,910 × gain; independent of formation under rule A | SIM |
| 3 | The enemy level band is the pace throttle, more than the Beast's rarity | SIM |
| 4 | A captured L10+ wild Beast can be harvested at tier 10 without levelling (par value) | GDD §5.5 P + CA; **DECISION** whether wild bands should stay below L10 or captures reset level (TBD) |
| 5 | L30 target is a director decision (KI-DES-015) | **DECISION** |
| 6 | BE→PHP rate, BE sinks, Q-E2 decide whether the payout is funded | open, not DES |

## 9. Reproduce
```bash
python3 -I documentation/design/balance/review_runs.py econ > documentation/design/balance/out/econ.md
```
