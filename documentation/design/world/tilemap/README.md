# Tile-level layout of `region_ph_01` (PROPOSED, D-DES-063)

Owner: DES. Date: 2026-12-22. **PROPOSED, not approved, not in `data/`** (ENG owns the region schema; DES does not edit data in this task). It refines, and does not change, the approved items of D-DES-058 (habitat rectangles, spawn, gate, walls, NPC and POI tiles, 3-tile roads, 7×3 bridge, river band, 256×192 Tamer Center footprint). ART has said it will not finalise any placement, path or discovery coordinate without DES approval; this file is DES's proposal for that approval, and the director's approval is still needed before ART treats it as final.
Files: `region_ph_01_tilemap_v1.txt` (96 × 64 ASCII, legend in the header; y = 0 is the north row), `region_ph_01_tilemap_v1.json` (water, obstacle and rock rectangles `[x, y, w, h]` for ENG's region data), `gen_tilemap.py` (deterministic, seed 20261222, standard library only: `python3 -B -I gen_tilemap.py <out_dir>` reproduces both files and prints the checks).
## Verified constraints (script output)
| Rule (from `region_art_answers_r_art_035.md`) | Result |
|---|---|
| Forest walkable ≥ 70 % | 72.9 % |
| River-and-lake rectangle walkable ≥ 60 % | 61.8 % |
| Every walkable forest tile connected to the west road | yes (unreachable pockets are sealed as obstacles) |
| Scout, Angler, Prospector, Warden, Eel Pool, Glimmer Hollow reachable with the gate open | all yes |
| Glimmer Hollow reachable with the gate closed | no (correct) |
| East bank (Eel Pool) reachable without the bridge | no: the bridge is the only crossing (water runs to y 62) |
| Bridge | 7 × 3 tiles, x 66–72, y 44–46 (21 tiles), Angler on it at (70, 45) |
| No obstacle adjacent to any road tile | yes |
| Cave floor share of the cave rectangle | 59.6 % (no rule; ART's concept showed 60.4 %) |
| Encounter-eligible walkable tiles (habitat rectangle, not hub, not bridge) | forest 853, river 603, cave 429 |
## How ENG and ART use it
- **ENG:** collision = every tile that is `#`, `T`, `~`, `C` or `G` (until the flag). Encounter eligibility = walkable tile inside a habitat rectangle, not in the hub rectangle (x 40–55, y 46–58), not a bridge tile (OPEN-2 default, ENG to confirm). The existing `region_ph_01.json` rectangles and walls stay valid.
- **ART:** ground type by letter (`f`, `r`, `.`, `c`, `=`); obstacle clusters (`T`) are placement guides: art may redraw them freely if the collision shapes and the walkable shares are kept; the Tamer Center top layer must follow `decision_report_2026_12_22.md` §1 (2).
- Obstacles are positions of seeded clusters (2×2 to 4×4), not art; moving a cluster is allowed if the checks above still pass (re-run the script's checks).
## Not decided here
Tree and rock art, water art, shoreline detail, the Tamer Center painted shape, and whether the optional signposts exist (OPEN-6).
