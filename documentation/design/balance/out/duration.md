### D1 Battle duration by level (random distinct 3v3 pairs, no limit rule, 60-round cap = draw; n = 500 per level)
| L | mean rounds | median | p90 | >20 rounds % | >=40 % | draws % | dmg per hit as % of target max HP | hits to KO (1/that) | damaging hits per round | heal restored / damage dealt | 1-damage floor % |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 1 | 6.5 | 6 | 10 | 0 | 0 | 0.0 | 20.2 | 5.0 | 3.87 | 0% | 0.0 |
| 5 | 11.2 | 9 | 17 | 6 | 3 | 3.0 | 16.4 | 6.1 | 3.00 | 22% | 0.0 |
| 10 | 13.2 | 10 | 23 | 12 | 3 | 2.6 | 13.7 | 7.3 | 3.11 | 28% | 0.0 |
| 15 | 19.7 | 13 | 60 | 26 | 15 | 12.4 | 11.7 | 8.5 | 2.98 | 48% | 0.3 |
| 20 | 20.2 | 14 | 57 | 30 | 13 | 9.8 | 10.9 | 9.2 | 3.00 | 47% | 0.4 |
| 25 | 24.3 | 16 | 60 | 39 | 21 | 15.8 | 9.9 | 10.1 | 2.99 | 54% | 0.4 |
| 30 | 25.3 | 18 | 60 | 43 | 21 | 16.6 | 9.5 | 10.5 | 3.01 | 55% | 0.4 |

Mechanism: stats by level, mean over the 8 species (HP, ATK, DEF) and the ATK/DEF ratio that drives card damage (damage = power x ATK / DEF)
| L | mean HP | mean ATK | mean DEF | mean ATK / mean DEF | HP vs L1 | ATK vs L1 |
|--:|--:|--:|--:|--:|--:|--:|
| 1 | 46 | 9.8 | 9.8 | 1.00 | x1.00 | x1.00 |
| 5 | 51 | 12.1 | 12.2 | 0.99 | x1.12 | x1.24 |
| 10 | 58 | 15.5 | 15.8 | 0.98 | x1.27 | x1.59 |
| 15 | 66 | 18.9 | 19.4 | 0.97 | x1.43 | x1.94 |
| 20 | 73 | 22.2 | 22.9 | 0.97 | x1.58 | x2.28 |
| 25 | 80 | 25.6 | 26.5 | 0.97 | x1.74 | x2.63 |
| 30 | 87 | 29.0 | 30.0 | 0.97 | x1.89 | x2.97 |

### D2 Healing relative to incoming damage (per side, same fights as D1 at L10 and L30)
| L | side has healer (01 or 08) | fights | heal restored / damage taken | draws % | mean rounds |
|--:|---|--:|--:|--:|--:|
| 10 | yes | 625 | 39% | 4 | 15.0 |
| 10 | no | 375 | 0% | 1 | 10.2 |
| 30 | yes | 622 | 71% | 25 | 30.3 |
| 30 | no | 378 | 0% | 3 | 17.0 |

### D3 Damage output and fight length by team composition (each team vs the same 60 random opposing teams)
| Team | L | win % | damage dealt per round (% of enemy team max HP) | heal per round (% of own max HP) | mean rounds | draws % |
|---|--:|--:|--:|--:|--:|--:|
| starters 01/02/03 | 10 | 58 | 10.3 | 0.0 | 9.6 | 0 |
| strikers+control 03/04/05 | 10 | 18 | 9.0 | 0.0 | 7.8 | 0 |
| tanks+healer 06/08/02 | 10 | 78 | 7.5 | 3.3 | 21.3 | 8 |
| caster+control+striker 07/05/03 | 10 | 63 | 13.2 | 0.0 | 6.9 | 0 |
| support+striker+caster 01/03/07 | 10 | 92 | 15.5 | 0.0 | 7.2 | 0 |
| mixed 06/04/07 | 10 | 93 | 14.6 | 0.0 | 8.0 | 0 |
| starters 01/02/03 | 30 | 62 | 7.8 | 1.1 | 17.2 | 3 |
| strikers+control 03/04/05 | 30 | 10 | 6.7 | 0.0 | 11.1 | 3 |
| tanks+healer 06/08/02 | 30 | 76 | 5.5 | 2.8 | 39.8 | 45 |
| caster+control+striker 07/05/03 | 30 | 42 | 9.5 | 0.0 | 10.8 | 0 |
| support+striker+caster 01/03/07 | 30 | 88 | 10.5 | 1.5 | 15.8 | 8 |
| mixed 06/04/07 | 30 | 72 | 8.7 | 0.0 | 18.0 | 2 |

### D4 Card and ability interactions (share of all actions; random pairs, L10 and L30)

L10: pollen_mend 17.3%, plate_bash 13.7%, horn_ram 12.0%, leaf_dart 9.1%, splash_dash 8.0%, static_bite 4.9%, star_mote 4.8%, basic_attack 4.4%, shock_coil 4.2%, sprout_guard 3.9%, petal_slap 3.5%, venom_spit 3.5%
healing cards 17.3% of actions; guard cards 9.3%; basic attack 4.4%

L30: pollen_mend 17.5%, horn_ram 12.5%, plate_bash 11.6%, soft_bloom 8.5%, splash_dash 5.8%, murk_charge 5.5%, star_mote 5.0%, sprout_guard 3.7%, petal_slap 3.6%, leaf_dart 2.8%, veil_pierce 2.8%, venom_spit 2.6%
healing cards 27.1% of actions; guard cards 9.9%; basic attack 1.0%

Per-species mean damage per hit at L30 against a same-level 'average' target (card power x ATK / DEF, no element), % of target max HP:
  01 PH_Sprigdeer: best card power 9, hit 7 = 8% of an average L30 HP (87)
  02 PH_Mudhorn: best card power 14, hit 12 = 13% of an average L30 HP (87)
  03 PH_Hoodfang: best card power 12, hit 17 = 19% of an average L30 HP (87)
  04 PH_Sailback: best card power 14, hit 14 = 16% of an average L30 HP (87)
  05 PH_Sparkeel: best card power 10, hit 10 = 11% of an average L30 HP (87)
  06 PH_Scalewall: best card power 14, hit 10 = 12% of an average L30 HP (87)
  07 PH_Glimmerbat: best card power 14, hit 18 = 21% of an average L30 HP (87)
  08 PH_Stinkbloom: best card power 9, hit 7 = 8% of an average L30 HP (87)

### D5 Full-team battles: does depth and fielding matter? (random species, L10 and L25, n = 500 each)
| Setup (A vs B) | L | A win % | mean rounds | draws % |
|---|--:|--:|--:|--:|
| A 3 active + 3 bench vs B 3 total | 10 | 96 | 12.5 | 2.4 |
| A 2 active + 4 bench vs B 3 total | 10 | 75 | 21.3 | 7.2 |
| A 1 active + 5 bench vs B 3 total | 10 | 8 | 25.4 | 5.0 |
| A 3 total vs B 3 total (control) | 10 | 45 | 13.1 | 2.8 |
| A 3 active + 3 bench vs B 3 total | 25 | 87 | 24.8 | 17.6 |
| A 2 active + 4 bench vs B 3 total | 25 | 70 | 34.9 | 28.4 |
| A 1 active + 5 bench vs B 3 total | 25 | 14 | 36.9 | 20.6 |
| A 3 total vs B 3 total (control) | 25 | 50 | 22.3 | 11.2 |

### D6 Round-40 resolution (rules: cap 40, higher total HP %) with the same seeds as an unlimited (60-round) run
| L | fights | end before 40 % | reach 40 % | of those: decided by HP % | HP% margin < 5 pts | 5-20 pts | > 20 pts | exact tie (draw) | tie-break winner = true winner if played on to 60 |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 5 | 500 | 98.6 | 1.4 | 7 | 3 | 1 | 3 | 0 | 100% of 1 |
| 10 | 500 | 96.2 | 3.8 | 19 | 3 | 6 | 10 | 0 | 80% of 5 |
| 20 | 500 | 82.0 | 18.0 | 89 | 22 | 18 | 49 | 1 | 100% of 19 |
| 30 | 500 | 75.8 | 24.2 | 120 | 26 | 22 | 72 | 1 | 93% of 29 |

### D7 EXPERIMENT (not a proposal for adoption): damage grows with attacker level, ps % per level above 1 (data unchanged)
| ps | L | mean rounds | p90 | >=40 % | draws % | dmg per hit % of target max HP |
|--:|--:|--:|--:|--:|--:|--:|
| 0 | 10 | 13.2 | 24 | 3 | 2.8 | 14.1 |
| 0 | 20 | 20.8 | 60 | 14 | 10.4 | 10.8 |
| 0 | 30 | 27.3 | 60 | 26 | 21.2 | 9.2 |
| 2 | 10 | 12.0 | 21 | 4 | 3.0 | 15.6 |
| 2 | 20 | 15.3 | 30 | 7 | 5.4 | 14.0 |
| 2 | 30 | 17.4 | 41 | 10 | 7.6 | 13.5 |
| 4 | 10 | 10.7 | 17 | 3 | 3.0 | 18.2 |
| 4 | 20 | 11.6 | 19 | 4 | 3.4 | 18.5 |
| 4 | 30 | 12.7 | 22 | 6 | 5.0 | 18.9 |
