# Region art answers (R-ART-035 items 2–5, plus ART gap 6)

Owner: DES. Date: 2026-12-22. Status: **DIRECTOR-APPROVED for concept design (D-DES-058, 2026-12-22)**, except OPEN-2 (bridge encounter behaviour and Scout/wild-check priority: ENG to confirm). Originally PROPOSED in D-DES-057. **Does not change the approved region layout:** the region size (96 × 64), spawn (48, 51), hub rectangle, the three habitat rectangles, the Cave Gate, the walls, the four NPC positions and the two discovery points in `prototype_requirements.md` §2 and `data/regions/region_ph_01.json` are unchanged. This file adds clarifications and terrain constraints inside those boundaries. ART credits are not authorised by any line here. Tiles are 64 px; (x, y) with y growing southward.

## 1. Forest boundary against the hub; the Scout and the west road (item 2)
| Question | Answer |
|---|---|
| Does the forest touch the hub? | **Yes.** The forest rectangle is x 10–39; the hub rectangle starts at x 40. They are adjacent with no gap. The earlier prose "the forest starts 8 tiles from the hub" (`world/vs1_region.md` §1) is superseded by the rectangles, which are the data. First encounter timing (under 3 minutes) is unaffected |
| Which rectangle decides whether a step can trigger an encounter? | **The habitat rectangle.** A step on a walkable tile inside `hab_dense_forest`, `hab_river_lake` or `hab_cave` is encounter-eligible; the hub rectangle (x 40–55, y 46–58) is not eligible and takes precedence over any rectangle |
| Is the west road inside the forest rectangle encounter-eligible? | **Yes.** The road from (39, 51) to (14, 44), and the Scout at (28, 51), lie inside the forest rectangle, so road tiles there are eligible. The roads are visual guidance only (§2.2 of the requirements); the sentence "outside the rects never triggers encounters" means the hub, the corridors and the roads **outside** the rectangles |
| Same rule on the other roads | East road: eligible from x 60 (river rectangle edge) to the bridge; the bridge tiles (66–72, 44–46) are encounter-eligible only if the director wants them to be, **default: not eligible (OPEN-2, PROPOSED, ENG to confirm)**: the Angler stands there and a wild check must not interrupt the NPC encounter; applying it is a small region-data exclusion, not a rule change. North road: no habitat until the cave rectangle (y ≤ 23), so no encounters before the gate |
| Scout vs an encounter check (same step) | Default (P): an NPC sight challenge takes priority; no wild check is rolled on the step that starts it, and a pending wild encounter is not replaced by a challenge. ENG to confirm what ENG-014 does today |
| Visual consequence for ART | The forest edge is a **soft** edge at x 36–39 (tree line thickening, not a wall) so the hub-to-forest transition reads; the hub ground ends at x 40 |

## 2. Terrain obstacles, water, river course, bridge and path widths (item 3)
All values PROPOSED; they stay inside the rectangles above. "Blocked" means not walkable; encounter checks only occur on walkable tiles. ART may shape art freely inside the constraints; ENG derives collision from them.
### Outside the habitats
| Area | Rule |
|---|---|
| Map edge | 1-tile hard wall all round (cliff or dense tree line, ART's choice) |
| North-west block, x 0–32, y 0–23 | blocked (rock/cliff mass, not walkable, not drawn in detail) |
| North-east block, x 63–95, y 0–23 | blocked (same) |
| West strip x 0–9 and east strip x 88–95, y 24–63 | blocked (outer forest wall and outer shore wall) |
| South edge y 59–63 between the forest and the river | hub ground to the edge; blocked at y 63 |
| Corridor x 40–59, y 24–45 (north road) | open ground, the Prospector's place; its sides toward the forest (x 39/40) and the river (x 59/60) are open as soft tree-line and shore; north end meets the Cave Gate |
### Roads and widths
| Item | Width |
|---|---|
| West, east and north roads | **3 tiles (192 px)**, never narrower than ART's 128 px assumption |
| Hub streets and the plaza around the Tamer Center | 3 tiles; plaza at least 3 tiles clear on every side of the Tamer Center footprint |
| Footbridge | **3 tiles wide (y 44–46) and 7 tiles long (x 66–72)**; the Angler stands at (70, 45), leaving at least one walkable row on each side |
| Cave Gate passage | 6 tiles (x 45–50), walls on both sides as in the data |
### Dense forest (x 10–39, y 24–63)
| Rule | Value |
|---|---|
| Walkable share | at least 70 % of the rectangle |
| Obstacles | tree and boulder clusters of 2×2 to 4×4 tiles, none within 1 tile of the road centreline; no obstacle blocks the west road |
| Clearings | an open clearing around the Scout, x 24–32, y 48–54; at least two further open clearings of about 5×5 tiles in the western half so the habitat feels explored |
| Connectivity | every walkable forest tile is connected to the west road by walkable tiles (ENG test) |
### River and lake (x 60–87, y 24–59)
| Rule | Value |
|---|---|
| River course | a north–south river band about **7 tiles wide**, centre line from (70, 24) at the north edge, through (69, 45) at the bridge, to (66, 59) at the south edge, gentle bends allowed within ±2 tiles; water tiles are blocked |
| Banks | west bank x 60–65 and east bank x 73–87 walkable, 2-tile soft shallows next to water (walkable, encounter-eligible, art only) |
| Bridge | the only crossing: x 66–72, y 44–46, aligned with the river at y 45 |
| Lake | a lake of about 10×8 tiles in the north-east, x 76–85, y 28–35, blocked water; the pool (86, 40) lies on the south-east shore, reachable on foot from the east bank; the Eel Pool prop sits at (86, 40) |
| Walkable share | at least 60 % of the rectangle (water takes the rest) |
| Connectivity | west bank, bridge, east bank and the pool form one walkable component |
### Cave (x 33–62, y 0–23), reached only through the gate
| Part | Layout (floor tiles walkable and encounter-eligible; everything else rock, blocked) |
|---|---|
| Gate passage | x 45–50, y 18–24 (6 wide) |
| Cave mouth hall | x 40–55, y 12–20; the mouth (48, 20) lies inside it, 4 tiles north of the gate |
| Deep chamber | x 38–58, y 1–11; Glimmer Hollow prop at (48, 3) |
| Connection hall to chamber | x 44–51, y 8–12 (8 wide) |
| Side alcoves (optional, no reward) | x 34–40, y 14–16 and x 56–61, y 14–16: dead-end tunnels so the cave is not one room |
| Cave Gate placement | the walls on both sides of the gate at y 24 (x 33–44 and x 51–62) are solid rock; the gate itself is two states, closed and open |

## 3. Tamer Center footprint (item 4): RESOLVED as a definition; one point OPEN
**Resolution:** the 256 × 192 px figure (4 × 3 tiles, x 44–47, y 47–49, entrance (46, 50)) is the **blocked ground footprint** in the approved layout. It is not the painted size. ART's 700–900 px figure was a painted-building width. The two numbers measure different things, so there is no contradiction in the data; there is a **production-size question** below.
- **Unchanged:** the footprint, the entrance and the hub rectangle (16 × 13 tiles = 1,024 × 832 px).
- **Allowed without any layout change:** a painted building as a non-blocking top layer (roof, eaves) extending beyond the footprint, entrance at (46, 50) fully visible and unblocked. DES's own fit check: up to about **512 × 384 px** keeps at least 3 free tiles of plaza on each side inside the hub rectangle.
- **OPEN-1 RESOLVED for concepts (D-DES-058): the director accepts the 256×192 px footprint and painted dimensions up to 512×384 px for concept exploration; a larger painted width needs ART's justification and layout implications for separate approval.** Previously:  if ART wants a **700–900 px** painted building, it would crowd the plaza and the three road starts and would need the footprint or hub enlarged. That is a **layout change**, so it needs a separate proposal and approval; DES does not make it and does not reduce ART's scope by decree. ART is asked to say which size it needs and why; DES will then propose the layout consequence for director approval.

## 4. Existing versus still to produce (item 5)
**Correction:** the "existing set piece" wording in the earlier art column was wrong. ART has produced **none** of these. All are **production work, credits not authorised**, and placeholders run today.
| Piece | Status |
|---|---|
| Hub tile set, forest, river, cave terrain kits | to produce |
| Tamer Center exterior (footprint above) | to produce |
| Cave Gate (closed and open states) | to produce |
| Footbridge (7 × 3 tiles) | to produce |
| Eel Pool prop (86, 40) and Glimmer Hollow prop (48, 3) | to produce |
| Four NPC sprites; Warden portrait (1) | to produce (briefs in `npc_tamer_visual_briefs.md`) |
| Habitat entry banners, signposts | UI text and, if a sign tile exists, none; otherwise omit |
| Beast battlers, portraits, cards (8) | existing (approved) |

## 5. Backdrop for NPC and POI battles (ART gap 6)
PROPOSED defaults: Scout and forest wilds use the forest backdrop; Angler, Eel Pool and river wilds use the river backdrop; Prospector, Warden, Glimmer Hollow and cave wilds use the cave backdrop (the Prospector's corridor and the gate belong to the cave road).

## Change log
| Date | Change |
|---|---|
| 2026-12-22 | Created (D-DES-057), PROPOSED, layout unchanged |
