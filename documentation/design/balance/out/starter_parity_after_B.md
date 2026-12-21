## AFTER package B

Data: `/tmp/claude-0/s/773273584351/scratchpad/data_after` · pool 2–7 · runs per cell 30 · player AI elemental, wild AI aggressive · full HP at the start of each fight

### T1. Pool-weighted win rate, one Beast alone (the new account), by the Beast's level
| Starter | L1 | L2 | L3 | L4 | L5 | L6 |
|---|--:|--:|--:|--:|--:|--:|
| Sprigdeer | 14% | 16% | 35% | 51% | 63% | 75% |
| Mudhorn | 25% | 27% | 37% | 48% | 58% | 70% |
| Hoodfang | 25% | 27% | 39% | 50% | 52% | 62% |

### T2. Solo L1 starter against each forest species (mean over the pool levels)
| Starter | Sprigdeer | Mudhorn | Hoodfang | Stinkbloom |
|---|--:|--:|--:|--:|
| Sprigdeer | 9% | 32% | 0% | 18% |
| Mudhorn | 0% | 4% | 83% | 10% |
| Hoodfang | 24% | 0% | 12% | 80% |

### T3. Solo L1 starter against wild level (mean over species by pool weight)
| Starter | L2 | L3 | L4 | L5 | L6 | L7 |
|---|--:|--:|--:|--:|--:|--:|
| Sprigdeer | 61% | 23% | 1% | 2% | 0% | 0% |
| Mudhorn | 45% | 28% | 27% | 27% | 27% | 0% |
| Hoodfang | 64% | 33% | 19% | 20% | 10% | 6% |

### T4. Multi-Beast teams (all Beasts at the same level; mean over formations and over the second/third Beast)
| Starter | 2 Beasts L3 | 2 Beasts L5 | 3 Beasts L3 | 3 Beasts L5 |
|---|--:|--:|--:|--:|
| Sprigdeer | 95% | 99% | 100% | 100% |
| Mudhorn | 90% | 98% | 100% | 100% |
| Hoodfang | 94% | 100% | 100% | 100% |

### T5. One-Beast campaign (every encounter fought once; loss or flee = no EXP; free recovery between fights; 600 simulated accounts)
| Starter | median encounters to L3 | to L5 | to L8 | P(a win in first 3) | losses in first 10 | longest loss streak |
|---|--:|--:|--:|--:|--:|--:|
| Sprigdeer | 6 | 12 | 22 | 100% | 6.3 | 6.1 |
| Mudhorn | 4 | 9 | 22 | 100% | 5.3 | 4.2 |
| Hoodfang | 4 | 8 | 19 | 100% | 5.3 | 4.1 |

### T6. Tamer battles: player win rate by party size (4 Commons 01–04 in all combinations and formations; player at the level in the header)
| NPC (player level) | 1 Beast | 2 Beasts | 3 Beasts |
|---|--:|--:|--:|
| Trail Scout (L4) | 0% | 6% | 83% |
| River Angler (L6) | 0% | 0% | 68% |
| Cave Prospector (L8) | 0% | 0% | 79% |
| Gate Warden (L8) | 0% | 0% | 69% |

### T7. Guided first fight: starter L1 vs its advantage species at wild L2 / L3, and the equal-level identity cycle (L3 vs L3)
| Starter | guided opponent | L1 vs wild L2 | L1 vs wild L3 | vs advantage species, L3 v L3 | vs disadvantage species, L3 v L3 |
|---|---|--:|--:|--:|--:|
| Sprigdeer | Mudhorn | 100% | 87% | 100% | 0% |
| Mudhorn | Hoodfang | 100% | 100% | 100% | 0% |
| Hoodfang | Sprigdeer | 100% | 43% | 100% | 0% |
