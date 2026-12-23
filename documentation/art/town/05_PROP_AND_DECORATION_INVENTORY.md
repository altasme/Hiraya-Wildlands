# 05 Prop and decoration inventory

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

Every visible instance is in `data/reference_registry.csv`; positions, sorting origins and blocked tiles are in `data/town_manifest_v2.json`. Instances versus distinct sprites (a prop appears many times; sprites are reused, not duplicated):

| Kind | Instances | Distinct sprites planned | Asset lines |
|---|---|---|---|
| Trees | 26 | 10 | F1, F2 |
| Shrubs and hedges | 12 | 12 | F3 |
| Flower patches | 12 | 12 | F4 |
| Rocks | 20 | 8 | D3, F5 |
| Lamp posts (APPROVED FRONT-FACING dt_lamp only; p0_lamp_post is REJECTED, DO NOT USE) | 6 | 1 | G1 (3 light states) |
| Banners | 10 | 3 | A2, G1 |
| Benches | 2 | 2 | G2 |
| Fences | 14 | 4 | G2 (kit: post, rail, corner, end; 14 runs) |
| Planters and beds | 14 | 14 | G3 |
| Plaza islands | 4 | 4 | G3 |
| Ambient characters | 9 | 9 | H1 |

## Instances with positions

| Id | Kind | Name | Tile box | Sort origin |
|---|---|---|---|---|
| LMP-01 | lamp posts | Lamp post 1 | (38.3,47.8)-(39.7,52.6) | (39.0,52.6) |
| LMP-02 | lamp posts | Lamp post 2 | (51.3,47.8)-(53.3,52.7) | (52.3,52.7) |
| LMP-03 | lamp posts | Lamp post 3 | (40.0,53.0)-(41.5,58.2) | (40.8,58.2) |
| LMP-04 | lamp posts | Lamp post 4 | (51.0,53.2)-(52.7,58.0) | (51.8,58.0) |
| LMP-05 | lamp posts | Lamp post 5 | (41.0,59.7)-(42.5,64.0) | (41.8,64.0) |
| LMP-06 | lamp posts | Lamp post 6 | (49.7,59.7)-(51.7,63.9) | (50.7,63.9) |
| BAN-01 | banners | Banner 1 | (37.7,48.8)-(38.8,51.2) | (38.2,51.2) |
| BAN-02 | banners | Banner 2 | (52.3,48.7)-(53.3,51.0) | (52.8,51.0) |
| BAN-03 | banners | Banner 3 | (39.7,54.2)-(40.8,56.5) | (40.2,56.5) |
| BAN-04 | banners | Banner 4 | (51.7,54.2)-(52.8,56.5) | (52.2,56.5) |
| BAN-05 | banners | Banner 5 | (40.7,60.2)-(41.8,62.2) | (41.2,62.2) |
| BAN-06 | banners | Banner 6 | (49.5,60.2)-(50.7,62.2) | (50.1,62.2) |
| BAN-07 | banners | Banner 7 | (20.7,38.5)-(21.8,40.8) | (21.2,40.8) |
| BAN-08 | banners | Banner 8 | (26.5,38.7)-(27.8,41.0) | (27.2,41.0) |
| BAN-09 | banners | Banner 9 | (42.5,63.5)-(43.5,65.3) | (43.0,65.3) |
| BAN-10 | banners | Banner 10 | (48.7,63.3)-(49.7,65.3) | (49.2,65.3) |
| BEN-01 | benches | Bench in plaza island | (47.5,56.5)-(51.5,59.2) | (49.5,59.2) |
| BEN-02 | benches | Bench on the north path | (42.9,38.9)-(45.5,40.4) | (44.2,40.3) |
| FEN-01 | wooden fences | Wooden fence 1 | (19.8,40.2)-(22.8,43.2) | (21.3,43.2) |
| FEN-02 | wooden fences | Wooden fence 2 | (25.2,40.2)-(28.3,43.2) | (26.8,43.2) |
| FEN-03 | wooden fences | Wooden fence 3 | (34.8,45.7)-(37.0,48.0) | (35.9,48.0) |
| FEN-04 | wooden fences | Wooden fence 4 | (28.5,50.0)-(31.5,50.8) | (30.0,50.8) |
| FEN-05 | wooden fences | Wooden fence 5 | (52.8,45.3)-(54.3,46.3) | (53.6,46.3) |
| FEN-06 | wooden fences | Wooden fence 6 | (18.3,57.2)-(22.5,59.8) | (20.4,59.8) |
| FEN-07 | wooden fences | Wooden fence 7 | (25.5,60.2)-(32.0,63.2) | (28.8,63.2) |
| FEN-08 | wooden fences | Wooden fence 8 | (34.7,62.3)-(40.8,64.0) | (37.8,64.0) |
| FEN-09 | wooden fences | Wooden fence 9 | (49.5,62.5)-(52.7,63.5) | (51.1,63.5) |
| FEN-10 | wooden fences | Wooden fence 10 | (55.0,61.5)-(60.0,63.2) | (57.5,63.2) |
| FEN-11 | wooden fences | Wooden fence 11 | (70.3,52.8)-(72.4,53.8) | (71.4,53.8) |
| FEN-12 | wooden fences | Wooden fence 12 | (69.8,59.8)-(71.7,64.5) | (70.8,64.5) |
| FEN-13 | wooden fences | Wooden fence 13 | (59.7,58.2)-(60.5,60.3) | (60.1,60.3) |
| FEN-14 | wooden fences | Wooden fence 14 | (52.7,50.8)-(53.5,52.7) | (53.1,52.7) |
| PLT-01 | planters, beds, hedges | Planter, bed or hedge 1 | (43.3,48.3)-(44.5,49.7) | (43.9,49.7) |
| PLT-02 | planters, beds, hedges | Planter, bed or hedge 2 | (46.8,48.3)-(48.0,49.7) | (47.4,49.7) |
| PLT-03 | planters, beds, hedges | Planter, bed or hedge 3 | (39.8,48.2)-(43.3,49.8) | (41.6,49.8) |
| PLT-04 | planters, beds, hedges | Planter, bed or hedge 4 | (48.3,48.2)-(51.5,50.0) | (49.9,50.0) |
| PLT-05 | planters, beds, hedges | Planter, bed or hedge 5 | (19.7,56.7)-(22.3,58.0) | (21.0,58.0) |
| PLT-06 | planters, beds, hedges | Planter, bed or hedge 6 | (28.7,49.7)-(31.5,50.5) | (30.1,50.5) |
| PLT-07 | planters, beds, hedges | Planter, bed or hedge 7 | (31.5,53.0)-(34.3,54.2) | (32.9,54.2) |
| PLT-08 | planters, beds, hedges | Planter, bed or hedge 8 | (55.0,48.0)-(60.3,48.8) | (57.7,48.8) |
| PLT-09 | planters, beds, hedges | Planter, bed or hedge 9 | (56.7,53.2)-(59.3,54.2) | (58.0,54.2) |
| PLT-10 | planters, beds, hedges | Planter, bed or hedge 10 | (53.8,61.5)-(56.7,62.7) | (55.2,62.7) |
| PLT-11 | planters, beds, hedges | Planter, bed or hedge 11 | (42.5,63.0)-(43.7,63.7) | (43.1,63.7) |
| PLT-12 | planters, beds, hedges | Planter, bed or hedge 12 | (48.7,62.8)-(49.8,63.7) | (49.2,63.7) |
| PLT-13 | planters, beds, hedges | Planter, bed or hedge 13 | (29.8,58.8)-(30.8,59.8) | (30.3,59.8) |
| PLT-14 | planters, beds, hedges | Planter, bed or hedge 14 | (53.5,60.2)-(56.3,61.5) | (54.9,61.5) |
| ISL-01 | planted plaza islands | Planted plaza island 1 | (41.2,57.3)-(44.8,60.5) | (43.0,60.5) |
| ISL-02 | planted plaza islands | Planted plaza island 2 | (47.5,56.3)-(51.7,59.8) | (49.6,59.8) |
| ISL-03 | planted plaza islands | Planted plaza island 3 | (35.2,55.3)-(36.8,57.3) | (36.0,57.3) |
| ISL-04 | planted plaza islands | Planted plaza island 4 | (41.8,55.7)-(44.5,57.5) | (43.2,57.5) |
| PRP-01 | set-dressing props | cafe table A with umbrella and 2 chairs | (26.2,57.2)-(28.7,59.8) | (27.4,59.8) |
| PRP-02 | set-dressing props | cafe table B with 2 chairs and drink | (28.8,59.2)-(31.5,61.3) | (30.2,61.3) |
| PRP-03 | set-dressing props | cafe table C with umbrella and 2 chairs | (33.7,58.5)-(36.3,61.3) | (35.0,61.3) |
| PRP-04 | set-dressing props | market produce crate stand | (25.2,55.0)-(27.7,56.7) | (26.4,56.7) |
| PRP-05 | set-dressing props | stall produce counter | (36.3,58.2)-(40.0,60.3) | (38.2,60.3) |
| PRP-06 | set-dressing props | barrel by the hut | (66.7,61.5)-(67.8,62.8) | (67.2,62.8) |
| PRP-07 | set-dressing props | bicycle against house F | (57.5,59.8)-(59.3,61.2) | (58.4,61.2) |
| PRP-08 | set-dressing props | monument torch left | (21.0,38.2)-(21.7,38.8) | (21.3,38.8) |
| PRP-09 | set-dressing props | monument torch right | (26.8,38.3)-(27.5,39.0) | (27.2,39.0) |
| EMB-01 | emblems and signs | Tamer Center hex emblem | (45.5,42.7)-(47.8,45.0) | (46.7,45.0) |
| EMB-02 | emblems and signs | TAMER CENTER sign board | (42.3,46.2)-(48.7,47.6) | (45.5,47.6) |
| EMB-03 | emblems and signs | market hex emblem | (22.2,52.7)-(24.5,54.7) | (23.3,54.7) |
| EMB-04 | emblems and signs | cafe cup sign | (31.2,55.2)-(33.2,56.7) | (32.2,56.7) |
| EMB-05 | emblems and signs | arch hex emblem | (45.0,62.0)-(47.0,63.7) | (46.0,63.7) |
| EMB-06 | emblems and signs | cave emblem | (66.5,37.3)-(68.2,38.7) | (67.3,38.7) |
| STR-01 | stair flights | Stair flight 1 | (31.7,36.8)-(33.8,40.7) | (32.8,40.7) |
| STR-02 | stair flights | Stair flight 2 | (22.8,43.0)-(24.8,46.5) | (23.8,46.5) |
| STR-03 | stair flights | Stair flight 3 | (32.7,43.0)-(34.7,46.0) | (33.7,46.0) |
| STR-04 | stair flights | Stair flight 4 | (23.0,60.2)-(25.0,63.3) | (24.0,63.3) |
| STR-05 | stair flights | Stair flight 5 | (32.3,62.7)-(34.3,65.2) | (33.3,65.2) |
| STR-06 | stair flights | Stair flight 6 | (52.8,62.7)-(54.8,64.7) | (53.8,64.7) |
| STR-07 | stair flights | Stair flight 7 | (26.7,50.7)-(28.3,52.5) | (27.5,52.5) |
| STR-08 | stair flights | Stair flight 8 | (61.8,43.0)-(62.8,44.0) | (62.3,44.0) |
| WAL-01 | retaining walls | Stone retaining wall 1 | (19.3,42.8)-(22.8,45.7) | (21.1,45.7) |
| WAL-02 | retaining walls | Stone retaining wall 2 | (25.0,42.8)-(28.7,45.8) | (26.8,45.8) |
| WAL-03 | retaining walls | Stone retaining wall 3 | (28.8,42.3)-(31.8,44.0) | (30.3,44.0) |
| WAL-04 | retaining walls | Stone retaining wall 4 | (28.2,50.8)-(31.5,52.0) | (29.8,52.0) |
| WAL-05 | retaining walls | Stone retaining wall 5 | (19.8,60.2)-(23.0,62.8) | (21.4,62.8) |
| WAL-06 | retaining walls | Stone retaining wall 6 | (25.0,61.7)-(32.3,65.5) | (28.7,65.5) |
| WAL-07 | retaining walls | Stone retaining wall 7 | (34.3,63.2)-(41.5,64.8) | (37.9,64.8) |
| WAL-08 | retaining walls | Stone retaining wall 8 | (46.7,63.5)-(53.3,65.2) | (50.0,65.2) |
| WAL-09 | retaining walls | Stone retaining wall 9 | (55.0,61.7)-(60.0,63.5) | (57.5,63.5) |
| WAL-10 | retaining walls | Stone retaining wall 10 | (53.7,63.3)-(60.0,65.2) | (56.8,65.2) |
| WAL-11 | retaining walls | Stone retaining wall 11 | (53.3,42.7)-(58.7,44.0) | (56.0,44.0) |
| NPC-01 | ambient characters | greeter at Tamer Center door | (43.1,49.3)-(44.3,51.2) | (43.7,51.2) |
| NPC-02 | ambient characters | plaza walker | (49.7,52.3)-(50.9,54.2) | (50.3,54.2) |
| NPC-03 | ambient characters | hero in plaza centre | (45.1,55.0)-(46.3,56.8) | (45.7,56.8) |
| NPC-04 | ambient characters | north path walker | (55.0,39.5)-(56.2,41.3) | (55.6,41.3) |
| NPC-05 | ambient characters | bridge walker | (59.9,53.2)-(61.1,55.0) | (60.5,55.0) |
| NPC-06 | ambient characters | cafe guest | (32.9,59.2)-(34.1,61.0) | (33.5,61.0) |
| NPC-07 | ambient characters | stall vendor | (37.4,57.3)-(38.6,59.2) | (38.0,59.2) |
| NPC-08 | ambient characters | stall customer | (36.5,58.7)-(37.7,60.5) | (37.1,60.5) |
| NPC-09 | ambient characters | fisher on dock | (62.9,61.2)-(64.1,63.0) | (63.5,63.0) |

Vegetation (26 trees, 12 shrubs, 12 flower patches, 20 rocks) is listed with boxes in the CSV. Every sprite has a stable string id of the form `town_<kind>_<name>_<nn>`; nothing is hardcoded in scenes.
