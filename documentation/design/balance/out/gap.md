### 5 Level-gap farming (SIMULATION RESULT). Time model ASSUMPTION: 80 s overhead + 5 s per round
A single active lead (starter 03 Hoodfang) vs ONE wild forest enemy (mix as §2), 300 fights per row.
| Lead L | enemy L | gap | win % | rounds | lead HP lost % | EXP/battle (x1.15) | battles to next level | battle time s | EXP per hour | EXP/h vs on-level |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 10 | 0 | 60 | 4.3 | 55 | 267 | 2 | 101 | 9496 | 100% |
| 10 | 7 | 3 | 72 | 3.7 | 44 | 185 | 3 | 98 | 6756 | 71% |
| 10 | 4 | 6 | 100 | 2.7 | 38 | 105 | 6 | 93 | 4049 | 43% |
| 20 | 20 | 0 | 60 | 5.9 | 56 | 536 | 5 | 110 | 17618 | 100% |
| 20 | 17 | 3 | 70 | 5.4 | 52 | 457 | 5 | 107 | 15344 | 87% |
| 20 | 14 | 6 | 76 | 4.3 | 34 | 374 | 6 | 102 | 13278 | 75% |
| 20 | 10 | 10 | 100 | 3.9 | 29 | 268 | 9 | 100 | 9675 | 55% |
| 20 | 5 | 15 | 100 | 2.7 | 14 | 135 | 18 | 94 | 5197 | 29% |
| 30 | 30 | 0 | 55 | 7.3 | 54 | 788 | 7 | 116 | 24342 | 100% |
| 30 | 27 | 3 | 75 | 13.8 | 40 | 730 | 7 | 149 | 17674 | 73% |
| 30 | 24 | 6 | 74 | 8.0 | 42 | 637 | 9 | 120 | 19113 | 79% |
| 30 | 20 | 10 | 89 | 4.9 | 33 | 518 | 10 | 105 | 17805 | 73% |
| 30 | 15 | 15 | 100 | 4.2 | 24 | 393 | 14 | 101 | 14032 | 58% |

### 5b PROPOSED gap-scaling (not applied): multiplier m = clamp(100 - 10*(gap-5), 10, 100) %, gap = recipient level - enemy level;
battles for an L20 lead (1 active) to reach L21 vs enemy level E (Common yield 100, 1.15 enemies/battle):
| enemy L | gap | EXP/battle now | battles now | m % | EXP/battle scaled | battles scaled |
|--:|--:|--:|--:|--:|--:|--:|
| 20 | 0 | 460 | 5 | 100 | 460 | 5 |
| 15 | 5 | 345 | 7 | 100 | 345 | 7 |
| 10 | 10 | 230 | 11 | 50 | 115 | 21 |
| 5 | 15 | 115 | 21 | 10 | 11 | 210 |
