### B1 Attrition per wild battle: team 02/03/01 (L = player level) vs 1-2 wild forest Beasts at enemy level L - gap (n = 300 per row)
HP lost counts all three Beasts; potion = 30 % of one Beast's max HP (P); Trainer Center recovery is free but takes time (GDD 9: 30 s per damaged Beast, 2 min per fainted, P).
| Player L | gap | win % | rounds | team HP lost % | potion-equivalents per battle | Beasts fainted per battle | battle time s |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 0 | 100 | 3.9 | 9 | 0.94 | 0.03 | 100 |
| 10 | 5 | 100 | 2.6 | 5 | 0.45 | 0.00 | 93 |
| 20 | 0 | 100 | 5.2 | 11 | 1.07 | 0.03 | 106 |
| 20 | 5 | 100 | 3.8 | 8 | 0.77 | 0.00 | 99 |
| 20 | 10 | 100 | 2.5 | 3 | 0.29 | 0.00 | 93 |
| 20 | 15 | 100 | 1.7 | 1 | 0.05 | 0.00 | 88 |
| 30 | 0 | 100 | 6.0 | 7 | 0.71 | 0.02 | 110 |
| 30 | 5 | 100 | 4.8 | 6 | 0.61 | 0.00 | 104 |
| 30 | 10 | 100 | 3.7 | 5 | 0.51 | 0.00 | 98 |
| 30 | 15 | 100 | 2.6 | 4 | 0.37 | 0.00 | 93 |

### B2 Capsules per capture (GDD 5.5 P: chance = clamp(base x (200 - hp%) / 100, 5, 95); expected capsules = 1 / chance)
| Species base % | rarity | wild at 100 % HP | at 50 % | at 25 % | at 10 % |
|--:|---|--:|--:|--:|--:|
| 45 | Common | 2.2 | 1.5 | 1.3 | 1.2 |
| 30 | Rare | 3.3 | 2.2 | 1.9 | 1.8 |
| 15 | Epic | 6.7 | 4.5 | 3.8 | 3.6 |

### B3 Farming index: BC per hour of an L20 team farming enemies at gap g, relative to on-level (gap 0 = 100). Time = 80 s + 5 s per round (B1).
| gap | enemy L | O1 flat per battle | O2 proportional to enemy level | O3 = O2 x gap damping (free to gap 5, -10 pts per level, floor 25 %) | team HP lost % |
|--:|--:|--:|--:|--:|--:|
| 0 | 20 | 100 | 100 | 100 | 11 |
| 5 | 15 | 107 | 80 | 80 | 8 |
| 10 | 10 | 114 | 57 | 29 | 3 |
| 15 | 5 | 120 | 30 | 8 | 1 |
