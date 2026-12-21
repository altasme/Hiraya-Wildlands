### E1 Harvest return multiple (CLIENT-APPROVED numbers; reference value, NOT a payout, no BE->PHP rate implied)
| Rarity | taming price | L10 BE / reference | L10 ref / price | L30 BE / reference | L30 ref / price | reference gain at L30 vs price |
|---|--:|--:|--:|--:|--:|--:|
| common | PHP 300 | 1 BE / PHP 300 | 1.00x | 2 BE / PHP 600 | 2.00x | PHP 300 |
| rare | PHP 600 | 2 BE / PHP 600 | 1.00x | 4 BE / PHP 1,200 | 2.00x | PHP 600 |
| epic | PHP 1,500 | 5 BE / PHP 1,500 | 1.00x | 12 BE / PHP 3,750 | 2.50x | PHP 2,250 |
(Mythic 4.5k -> 13.5k = 3.00x, Legendary 15k -> 45k = 3.00x at L30; L10 is 1.00x everywhere.)

### E2 Time to the harvest tiers for a team of 3 or 1 active Beasts (EXP only; hours at 30 battles/h; 1.15 enemies per battle)
| Content | active | battles to L10 | h | battles to L30 | h | extra hours L10->L30 |
|---|--:|--:|--:|--:|--:|--:|
| on-curve, Common-yield enemies | 3 | 43 | 1.4 | 351 | 11.7 | 10.3 |
| on-curve, Common-yield enemies | 1 | 14 | 0.5 | 117 | 3.9 | 3.4 |
| on-curve, Rare-yield enemies | 3 | 24 | 0.8 | 195 | 6.5 | 5.7 |
| on-curve, Rare-yield enemies | 1 | 8 | 0.3 | 65 | 2.2 | 1.9 |
| on-curve, Epic-yield enemies | 3 | 14 | 0.5 | 117 | 3.9 | 3.4 |
| on-curve, Epic-yield enemies | 1 | 5 | 0.2 | 39 | 1.3 | 1.1 |

### E3 Reference value realised per hour of levelling a 3-Beast team of one rarity, harvesting at L30 (reference PHP, taming cost netted out)
| Pace (on-curve content) | hours to L30 | Common team: gain per hour | Rare team | Epic team |
|---|--:|--:|--:|--:|
| on-curve, Common-yield enemies | 11.7 | PHP 77 | PHP 154 | PHP 577 |
| on-curve, Rare-yield enemies | 6.5 | PHP 139 | PHP 277 | PHP 1,039 |
| on-curve, Epic-yield enemies | 3.9 | PHP 231 | PHP 462 | PHP 1,732 |

### E4 Same, for pacing targets (the director's decision): time to L30 fixed at T hours (3-Beast team, gain per hour netted of price, reference PHP)
| T hours | Common team | Rare team | Epic team | EXP-rate multiplier needed vs current (on-curve Common = x1.00) |
|--:|--:|--:|--:|--:|
| 6 | PHP 150 | PHP 300 | PHP 1,125 | x1.95 |
| 12 | PHP 75 | PHP 150 | PHP 562 | x0.97 |
| 25 | PHP 36 | PHP 72 | PHP 270 | x0.47 |
| 50 | PHP 18 | PHP 36 | PHP 135 | x0.23 |
| 100 | PHP 9 | PHP 18 | PHP 68 | x0.12 |

### E5 Exposure bound: reference value paid out per PHP spent on taming, if every tamed Beast is harvested at the tier shown
| Harvest at | Common | Rare | Epic |
|---|--:|--:|--:|
| L10 | 1.00x | 1.00x | 1.00x |
| L30 | 2.00x | 2.00x | 2.50x |

### E6 Throughput invariant under rule A (EXP is conserved: formation does not change total EXP income, apart from lost remainders and fainted shares)
L30 Beasts per hour = EXP per hour / 51,910; reference gain per hour = that x (reference at L30 - taming price). 30 battles/h, 1.15 enemies per battle.
| Content | EXP per battle | EXP per hour | L30 Beasts per hour | hours per L30 Beast | Common: BE per hour | Common: reference gain per hour | EXP per BE at L10 vs L30 harvest (Common) |
|---|--:|--:|--:|--:|--:|--:|--:|
| forest L7 Common | 161 | 4,830 | 0.09 | 10.7 | 0.19 | PHP 28 | 1890 EXP/BE vs 25,955 EXP/BE |
| river L8 Rare | 331 | 9,936 | 0.19 | 5.2 | 0.38 | PHP 57 | 1890 EXP/BE vs 25,955 EXP/BE |
| cave L12 Rare | 497 | 14,904 | 0.29 | 3.5 | 0.57 | PHP 86 | 1890 EXP/BE vs 25,955 EXP/BE |
| cave L12 Epic | 828 | 24,840 | 0.48 | 2.1 | 0.96 | PHP 144 | 1890 EXP/BE vs 25,955 EXP/BE |
| future L20 Rare | 828 | 24,840 | 0.48 | 2.1 | 0.96 | PHP 144 | 1890 EXP/BE vs 25,955 EXP/BE |
| future L30 Rare | 1242 | 37,260 | 0.72 | 1.4 | 1.44 | PHP 215 | 1890 EXP/BE vs 25,955 EXP/BE |
Tier 10 pays 1 BE per 1,890 EXP but its reference value equals the taming price (no gain); tier 30 pays 2 BE per 51,910 EXP and is the only tier with a reference gain (PHP 300 per Common Beast).

Before the 10% withdrawal fee and with the BE->PHP rate unset (Q-E1); the multiples are a property of the CLIENT-APPROVED tables, independent of EXP pace.
