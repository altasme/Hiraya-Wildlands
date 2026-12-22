# 01 Reference reconstruction: every element of the reference, accounted for

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

Source: `reference/director_reference_town_v1.png` (1672 x 941 px), read at 2x in six overlapping crops. Annotated images: `images/p1_reference_annotated_full.png` and quadrants `p1_reference_annotated_q1..q4.png` (each box carries its registry id and category colour). Machine-readable registry: `data/reference_registry.csv` (204 rows, pixel box, tile box, ground-contact row).

## 1. Accounting

| Category | What | Count |
|---|---|---|
| BLD | buildings and structures | 15 |
| LMK | landmarks | 4 |
| STR | stair flights | 8 |
| WAL | retaining walls | 11 |
| FEN | wooden fences | 14 |
| LMP | lamp posts | 6 |
| BAN | banners | 10 |
| BEN | benches | 2 |
| PLT | planters, beds, hedges | 14 |
| ISL | planted plaza islands | 4 |
| TRE | tree crowns | 26 |
| SHR | shrub masses | 12 |
| ROK | rocks and boulders | 20 |
| FLW | flower patches | 12 |
| WTR | water features | 6 |
| PTH | dirt path zones | 8 |
| PAV | paving zones | 8 |
| NPC | ambient characters | 9 |
| PRP | set-dressing props | 9 |
| EMB | emblems and signs | 6 |

**204 registered elements.** Dense foliage is itemised as individual tree crowns (26) and shrub masses (12); the dark forest mass around the edges is represented by those crowns plus a placeholder canopy belt (asset F6), not by a flat backdrop.

## 2. Scale and frame

- Characters in the reference are about 56 px tall; with the approved Tamer height of 1.9 tiles that gives **30 px per tile (+-5, an estimate)**. The frame is therefore 55.7 x 31.4 tiles (about 3.3 camera screens wide).
- The Tamer Center door base is pinned to the DES entrance tile (46,50); every other element is placed by the same linear transform. Nothing was moved relative to anything else.

## 3. Major and minor elements (excluding foliage, rocks, flowers, paving and path zones; those are in the CSV)

| Id | Element | Reference px box | Tile box |
|---|---|---|---|
| BLD-01 | Tamer Center (tower, west wing, east wing, porch) | (660, 130, 1070, 405) | (38.7,41.2)-(52.3,50.3) |
| BLD-02 | House A, two storeys with balcony and left annex | (330, 225, 475, 380) | (27.7,44.3)-(32.5,49.5) |
| BLD-03 | House B, tall narrow with small balcony | (120, 300, 235, 450) | (20.7,46.8)-(24.5,51.8) |
| BLD-04 | House C, flat roof, door at right | (445, 380, 595, 515) | (31.5,49.5)-(36.5,54.0) |
| BLD-05 | Market shop with striped awning, hex emblem and produce stand | (80, 455, 335, 630) | (19.3,52.0)-(27.8,57.8) |
| BLD-06 | Cafe with cup sign, wood awning and terrace | (375, 535, 515, 695) | (29.2,54.7)-(33.8,60.0) |
| BLD-07 | Blue-awning market stall with vendor counter | (578, 600, 705, 705) | (35.9,56.8)-(40.2,60.3) |
| BLD-08 | Notice-board kiosk (wood gabled roof) | (740, 610, 830, 695) | (41.3,57.2)-(44.3,60.0) |
| BLD-09 | House D, two storeys with balcony (right upper) | (1150, 185, 1315, 350) | (55.0,43.0)-(60.5,48.5) |
| BLD-10 | House E, flat roof, door at left (right middle) | (1140, 380, 1280, 515) | (54.7,49.5)-(59.3,54.0) |
| BLD-11 | House F, two storeys wood base with balcony (right lower) | (1100, 560, 1280, 725) | (53.3,55.5)-(59.3,61.0) |
| BLD-12 | Waterside hut upper, blue roof | (1545, 365, 1645, 470) | (68.2,49.0)-(71.5,52.5) |
| BLD-13 | Waterside hut lower, blue roof, with door and windows | (1540, 685, 1635, 780) | (68.0,59.7)-(71.2,62.8) |
| BLD-14 | Wooden dock with posts | (1400, 765, 1575, 830) | (63.3,62.3)-(69.2,64.5) |
| BLD-15 | Arched wooden footbridge with railings | (1340, 500, 1540, 600) | (61.3,53.5)-(68.0,56.8) |
| LMK-01 | Crystal monument, circular stone base and basin | (155, 15, 290, 150) | (21.8,37.3)-(26.3,41.8) |
| LMK-02 | South entrance arch with two banner pillars | (775, 740, 990, 870) | (42.5,61.5)-(49.7,65.8) |
| LMK-03 | Cave entrance in a rock face with emblem | (1460, 10, 1590, 125) | (65.3,37.2)-(69.7,41.0) |
| LMK-04 | Plaza medallion (ellipse inlay) | (788, 455, 948, 530) | (42.9,52.0)-(48.3,54.5) |
| WTR-01 | Waterfall upper | (1500, 185, 1600, 310) | (66.7,43.0)-(70.0,47.2) |
| WTR-02 | Waterfall lower with splash pool | (1390, 345, 1500, 450) | (63.0,48.3)-(66.7,51.8) |
| WTR-03 | River channel, full course (see water mask) | (1250, 350, 1672, 941) | (58.3,48.5)-(72.4,68.2) |
| WTR-04 | Lily pad A | (1425, 665, 1465, 690) | (64.2,59.0)-(65.5,59.8) |
| WTR-05 | Lily pad B | (1305, 865, 1350, 890) | (60.2,65.7)-(61.7,66.5) |
| WTR-06 | Lily pad C | (1345, 895, 1385, 915) | (61.5,66.7)-(62.8,67.3) |
| STR-01 | Stair flight 1 | (450, 0, 515, 115) | (31.7,36.8)-(33.8,40.7) |
| STR-02 | Stair flight 2 | (185, 185, 245, 290) | (22.8,43.0)-(24.8,46.5) |
| STR-03 | Stair flight 3 | (480, 185, 540, 275) | (32.7,43.0)-(34.7,46.0) |
| STR-04 | Stair flight 4 | (190, 700, 250, 795) | (23.0,60.2)-(25.0,63.3) |
| STR-05 | Stair flight 5 | (470, 775, 530, 850) | (32.3,62.7)-(34.3,65.2) |
| STR-06 | Stair flight 6 | (1085, 775, 1145, 835) | (52.8,62.7)-(54.8,64.7) |
| STR-07 | Stair flight 7 | (300, 415, 350, 470) | (26.7,50.7)-(28.3,52.5) |
| STR-08 | Stair flight 8 | (1355, 185, 1385, 215) | (61.8,43.0)-(62.8,44.0) |
| WAL-01 | Stone retaining wall 1 | (80, 180, 185, 265) | (19.3,42.8)-(22.8,45.7) |
| WAL-02 | Stone retaining wall 2 | (250, 180, 360, 270) | (25.0,42.8)-(28.7,45.8) |
| WAL-03 | Stone retaining wall 3 | (365, 165, 455, 215) | (28.8,42.3)-(31.8,44.0) |
| WAL-04 | Stone retaining wall 4 | (345, 420, 445, 455) | (28.2,50.8)-(31.5,52.0) |
| WAL-05 | Stone retaining wall 5 | (95, 700, 190, 780) | (19.8,60.2)-(23.0,62.8) |
| WAL-06 | Stone retaining wall 6 | (250, 745, 470, 860) | (25.0,61.7)-(32.3,65.5) |
| WAL-07 | Stone retaining wall 7 | (530, 790, 745, 840) | (34.3,63.2)-(41.5,64.8) |
| WAL-08 | Stone retaining wall 8 | (900, 800, 1100, 850) | (46.7,63.5)-(53.3,65.2) |
| WAL-09 | Stone retaining wall 9 | (1150, 745, 1300, 800) | (55.0,61.7)-(60.0,63.5) |
| WAL-10 | Stone retaining wall 10 | (1110, 795, 1300, 850) | (53.7,63.3)-(60.0,65.2) |
| WAL-11 | Stone retaining wall 11 | (1100, 175, 1260, 215) | (53.3,42.7)-(58.7,44.0) |
| FEN-01 | Wooden fence 1 | (95, 100, 185, 190) | (19.8,40.2)-(22.8,43.2) |
| FEN-02 | Wooden fence 2 | (255, 100, 350, 190) | (25.2,40.2)-(28.3,43.2) |
| FEN-03 | Wooden fence 3 | (545, 265, 610, 335) | (34.8,45.7)-(37.0,48.0) |
| FEN-04 | Wooden fence 4 | (355, 395, 445, 420) | (28.5,50.0)-(31.5,50.8) |
| FEN-05 | Wooden fence 5 | (1085, 255, 1130, 285) | (52.8,45.3)-(54.3,46.3) |
| FEN-06 | Wooden fence 6 | (50, 610, 175, 690) | (18.3,57.2)-(22.5,59.8) |
| FEN-07 | Wooden fence 7 | (265, 700, 460, 790) | (25.5,60.2)-(32.0,63.2) |
| FEN-08 | Wooden fence 8 | (540, 765, 725, 815) | (34.7,62.3)-(40.8,64.0) |
| FEN-09 | Wooden fence 9 | (985, 770, 1080, 800) | (49.5,62.5)-(52.7,63.5) |
| FEN-10 | Wooden fence 10 | (1150, 740, 1300, 790) | (55.0,61.5)-(60.0,63.2) |
| FEN-11 | Wooden fence 11 | (1610, 480, 1672, 510) | (70.3,52.8)-(72.4,53.8) |
| FEN-12 | Wooden fence 12 | (1595, 690, 1650, 830) | (69.8,59.8)-(71.7,64.5) |
| FEN-13 | Wooden fence 13 | (1290, 640, 1315, 705) | (59.7,58.2)-(60.5,60.3) |
| FEN-14 | Wooden fence 14 | (1080, 420, 1105, 475) | (52.7,50.8)-(53.5,52.7) |
| LMP-01 | Lamp post 1 | (650, 330, 690, 472) | (38.3,47.8)-(39.7,52.6) |
| LMP-02 | Lamp post 2 | (1040, 330, 1100, 475) | (51.3,47.8)-(53.3,52.7) |
| LMP-03 | Lamp post 3 | (700, 485, 745, 640) | (40.0,53.0)-(41.5,58.2) |
| LMP-04 | Lamp post 4 | (1030, 490, 1080, 635) | (51.0,53.2)-(52.7,58.0) |
| LMP-05 | Lamp post 5 | (730, 685, 775, 815) | (41.0,59.7)-(42.5,64.0) |
| LMP-06 | Lamp post 6 | (990, 685, 1050, 812) | (49.7,59.7)-(51.7,63.9) |
| BAN-01 | Banner 1 | (630, 360, 665, 430) | (37.7,48.8)-(38.8,51.2) |
| BAN-02 | Banner 2 | (1070, 355, 1100, 425) | (52.3,48.7)-(53.3,51.0) |
| BAN-03 | Banner 3 | (690, 520, 725, 590) | (39.7,54.2)-(40.8,56.5) |
| BAN-04 | Banner 4 | (1050, 520, 1085, 590) | (51.7,54.2)-(52.8,56.5) |
| BAN-05 | Banner 5 | (720, 700, 755, 760) | (40.7,60.2)-(41.8,62.2) |
| BAN-06 | Banner 6 | (985, 700, 1020, 760) | (49.5,60.2)-(50.7,62.2) |
| BAN-07 | Banner 7 | (120, 50, 155, 120) | (20.7,38.5)-(21.8,40.8) |
| BAN-08 | Banner 8 | (295, 55, 335, 125) | (26.5,38.7)-(27.8,41.0) |
| BAN-09 | Banner 9 | (775, 800, 805, 855) | (42.5,63.5)-(43.5,65.3) |
| BAN-10 | Banner 10 | (960, 795, 990, 855) | (48.7,63.3)-(49.7,65.3) |
| BEN-01 | Bench in plaza island | (925, 590, 1045, 672) | (47.5,56.5)-(51.5,59.2) |
| BEN-02 | Bench on the north path | (788, 62, 865, 108) | (42.9,38.9)-(45.5,40.4) |
| PLT-01 | Planter, bed or hedge 1 | (800, 345, 835, 385) | (43.3,48.3)-(44.5,49.7) |
| PLT-02 | Planter, bed or hedge 2 | (905, 345, 940, 385) | (46.8,48.3)-(48.0,49.7) |
| PLT-03 | Planter, bed or hedge 3 | (695, 340, 800, 390) | (39.8,48.2)-(43.3,49.8) |
| PLT-04 | Planter, bed or hedge 4 | (950, 340, 1045, 395) | (48.3,48.2)-(51.5,50.0) |
| PLT-05 | Planter, bed or hedge 5 | (90, 595, 170, 635) | (19.7,56.7)-(22.3,58.0) |
| PLT-06 | Planter, bed or hedge 6 | (360, 385, 445, 410) | (28.7,49.7)-(31.5,50.5) |
| PLT-07 | Planter, bed or hedge 7 | (445, 485, 530, 520) | (31.5,53.0)-(34.3,54.2) |
| PLT-08 | Planter, bed or hedge 8 | (1150, 335, 1310, 360) | (55.0,48.0)-(60.3,48.8) |
| PLT-09 | Planter, bed or hedge 9 | (1200, 490, 1280, 520) | (56.7,53.2)-(59.3,54.2) |
| PLT-10 | Planter, bed or hedge 10 | (1115, 740, 1200, 775) | (53.8,61.5)-(56.7,62.7) |
| PLT-11 | Planter, bed or hedge 11 | (775, 785, 810, 805) | (42.5,63.0)-(43.7,63.7) |
| PLT-12 | Planter, bed or hedge 12 | (960, 780, 995, 805) | (48.7,62.8)-(49.8,63.7) |
| PLT-13 | Planter, bed or hedge 13 | (395, 660, 425, 690) | (29.8,58.8)-(30.8,59.8) |
| PLT-14 | Planter, bed or hedge 14 | (1105, 700, 1190, 740) | (53.5,60.2)-(56.3,61.5) |
| ISL-01 | Planted plaza island 1 | (735, 615, 845, 710) | (41.2,57.3)-(44.8,60.5) |
| ISL-02 | Planted plaza island 2 | (925, 585, 1050, 690) | (47.5,56.3)-(51.7,59.8) |
| ISL-03 | Planted plaza island 3 | (555, 555, 605, 615) | (35.2,55.3)-(36.8,57.3) |
| ISL-04 | Planted plaza island 4 | (755, 565, 835, 620) | (41.8,55.7)-(44.5,57.5) |
| NPC-01 | greeter at Tamer Center door | (792, 375, 828, 430) | (43.1,49.3)-(44.3,51.2) |
| NPC-02 | plaza walker | (992, 465, 1028, 520) | (49.7,52.3)-(50.9,54.2) |
| NPC-03 | hero in plaza centre | (852, 545, 888, 600) | (45.1,55.0)-(46.3,56.8) |
| NPC-04 | north path walker | (1150, 80, 1186, 135) | (55.0,39.5)-(56.2,41.3) |
| NPC-05 | bridge walker | (1407, 470, 1443, 525) | (63.6,52.5)-(64.8,54.3) |
| NPC-06 | cafe guest | (442, 660, 478, 715) | (31.4,58.8)-(32.6,60.7) |
| NPC-07 | stall vendor | (622, 615, 658, 670) | (37.4,57.3)-(38.6,59.2) |
| NPC-08 | stall customer | (594, 655, 630, 710) | (36.5,58.7)-(37.7,60.5) |
| NPC-09 | fisher on dock | (1422, 735, 1458, 790) | (64.1,61.3)-(65.3,63.2) |
| PRP-01 | cafe table A with umbrella and 2 chairs | (285, 610, 360, 690) | (26.2,57.2)-(28.7,59.8) |
| PRP-02 | cafe table B with 2 chairs and drink | (365, 670, 445, 735) | (28.8,59.2)-(31.5,61.3) |
| PRP-03 | cafe table C with umbrella and 2 chairs | (510, 650, 590, 735) | (33.7,58.5)-(36.3,61.3) |
| PRP-04 | market produce crate stand | (255, 545, 330, 595) | (25.2,55.0)-(27.7,56.7) |
| PRP-05 | stall produce counter | (590, 640, 700, 705) | (36.3,58.2)-(40.0,60.3) |
| PRP-06 | barrel by the hut | (1500, 740, 1535, 780) | (66.7,61.5)-(67.8,62.8) |
| PRP-07 | bicycle against house F | (1225, 690, 1280, 730) | (57.5,59.8)-(59.3,61.2) |
| PRP-08 | monument torch left | (130, 40, 150, 60) | (21.0,38.2)-(21.7,38.8) |
| PRP-09 | monument torch right | (305, 45, 325, 65) | (26.8,38.3)-(27.5,39.0) |
| EMB-01 | Tamer Center hex emblem | (865, 175, 935, 245) | (45.5,42.7)-(47.8,45.0) |
| EMB-02 | TAMER CENTER sign board | (770, 282, 960, 322) | (42.3,46.2)-(48.7,47.6) |
| EMB-03 | market hex emblem | (165, 475, 235, 535) | (22.2,52.7)-(24.5,54.7) |
| EMB-04 | cafe cup sign | (435, 550, 495, 595) | (31.2,55.2)-(33.2,56.7) |
| EMB-05 | arch hex emblem | (850, 755, 910, 805) | (45.0,62.0)-(47.0,63.7) |
| EMB-06 | cave emblem | (1495, 15, 1545, 55) | (66.5,37.3)-(68.2,38.7) |

## 4. Reading notes and ambiguities (so nothing is silently assumed)

- House C's door and the lower floor of its front are cropped in the reference; the door position (490,515) is an ESTIMATE.
- The reference shows only one reachable face of each building; side and rear faces are not visible and are TBD in the design sheets.
- The darkest regions (edges of the frame, below the river) are canopy; they could hide further small objects. The registry lists only what is visible.
- Ambient characters are shown standing; whether they are shop keepers, guards or decoration is DES's decision (no function assigned here).
- The emblem (hexagon with a leaf) appears on the Tamer Center, market shop, arch, cave and banners. It is registered as one reusable element named `PH_emblem_leaf_hex`.
- Painted style, palette, outline and pixel treatment of the reference are deliberately not recorded as requirements.
