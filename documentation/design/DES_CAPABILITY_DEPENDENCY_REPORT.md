# DES capability and dependency report (director directive: department autonomy, 2026-12-23)

Owner: DES. D-DES-090, H-DES-0099 (no new handoff file; this report is the requested deliverable). Proof levels are stated per row.

## 1. What DES can already do independently (done today, with evidence)
| Capability | Evidence (this session) | Level |
|---|---|---|
| Install the pinned Godot 4.8 and gdUnit4 (`tools/setup_godot.sh`, hash-checked), import, run the client suite headless | 245 cases, 0 failures on main | automated client |
| Run the server suite with Postgres | 519 passed (main 3f20d92); ENG D1 tests reproduced (14) | automated server |
| Run the real Godot WorldScene against a real local server, driven through its buttons, with xvfb screenshots (`tools/world_e2e.sh`) | wild, npc, poi scenarios ran; 11 genuine Godot screenshots in the DES scratchpad (not committed) | Godot, software GL, scripted |
| Validate data, world and assets (`validate:data`, `validate:world`, `validate:assets`, `art_systems/check_all.sh`) | 0 errors; 331/331 DES world checks | automated |
| Simulate combat on the real engine (`tools/balance_sim`) and scripted walks of routes through the real world service | F2/F3/F4 analyses; 13 routes | simulation / server |
| Configure content through the data interfaces (Beasts, cards, encounters, NPCs, regions) with the schema validator as the guard | layout v2 data applied on 2026-12-23 | data |

## 2. A real finding from the first DES Godot run (stale fixtures, not a game defect)
On main the Godot end-to-end scenarios gave: wild 1 failure, npc 2 failures, poi 0. Cause, proven from the v2 tile map: the fixtures still use positions from the old layout. The wild scenario starts at (12,30) and paces to x=37, but row 30 now has trees at x18–20 (no row of the forest has a clear run from x12 to x37; the longest is 15 tiles at y=28, x10–24); the npc scenario starts at (34,51), which is now a tree tile, and the Scout now faces down. With these fixture-only changes all three scenarios pass (wild 0, npc 0, poi 0 failures):
```
tools/world_e2e.sh              : wild) X=12; Y=30;; npc) X=34; Y=51;;   ->   wild) X=12; Y=28;; npc) X=30; Y=54;;
client/src/world/world_e2e.gd   : if world.pos.x >= 37:  ->  if world.pos.x >= 22:      elif world.pos.x <= 12:  ->  elif world.pos.x <= 11:
```
These files are ENG's. DES did not commit them (the patch was tested in a working copy and reverted). **Handoff to ENG: review and apply the four-line change (or equivalent), then rerun `tools/world_e2e.sh`.** Level: Godot (scripted, software GL); it shows the flow works on layout v2 once the positions are valid.

## 3. What still needs ENG
| Dependency | Why | Tool or interface that would remove it |
|---|---|---|
| The D1 nine-step journey in Godot | no full-loop driver exists in the client; the server bot is not a Godot run | a scripted Godot journey scene (extend `world_e2e.gd` with a `d1` scenario) and a `HIRAYA_DEMO_TAMING` switch; DES could write the scenario against ENG's documented node interface |
| Playable ZIP | needs export templates, signing, the launcher | `tools/export_builds.sh web` after `setup_godot.sh --templates`; DES can run it once the D1 scenario exists |
| Wild round cap (R-ENG-033), command trace, capture sensitivity run | engine and bot code | none, ENG-owned core |
| Android (Redmi 14C) | device, SDK, signing | ENG owns; separate acceptance |

## 4. What DES takes ownership of now
1. A DES-owned **content verification scenario** list (Part D D1–D10) executed with `world_e2e.sh` and `art_review.sh`-style scenes, evidence kept under `documentation/review/des_*` once a build is ready.
2. Fixture upkeep for any scenario that depends on map coordinates: DES will keep a verified list of start tiles and routes (`world/tilemap/region_ph_01_v2_routes.json` on the DES branch; the same file is what ENG's tests can read) so layout changes stop silently breaking e2e.
3. Data-driven content changes (Beasts, cards, NPCs, regions) with validator and Godot suite as the gate, within approved scope only.

## 5. Reusable tooling DES proposes (small, none built yet)
(a) `tools/` wrapper `des_check.sh` that runs validate:data, validate:world, validate:assets, check_all.sh and the client suite in one command (DES-owned script, ENG review); (b) a `d1` scenario in `world_e2e.gd` driven by the route file; (c) a one-page how-to for non-ENG departments to run Godot (the commands in section 1).

## 6. Not done / limits
No full journey in Godot; no human playtest; no Android; the patch above is not applied; screenshots are in the DES scratchpad, not the repo. Nothing here is acceptance.
