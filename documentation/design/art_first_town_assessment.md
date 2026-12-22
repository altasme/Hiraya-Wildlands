# ART-first town environment: DES design and dependency assessment (D-DES-071)

Owner: DES. 2026-12-22. **Assessment and advice only. No map, data, rule, gameplay service or scope is changed. Director decisions Q1–Q6 of 2026-12-22 (D-DES-072) authorise the design envelope only; the revised map and its implementation still need director approval.** All proposals are PROPOSED; every unknown is TBD. Director's direction: ART designs a richer, cohesive town first (no restriction to the current hub footprint); DES then adapts map, footprints, navigation and gameplay requirements; the director approves; ART then produces under separately approved credits; ENG integrates. DES agrees with that order. Standing items stay visible: the VS-1 content gate (GDD §2.2), the playable-test requirements, and the rule that final acceptance needs an integrated playable build and real platform validation.

## 0. Summary answers
1. **Yes, the map can grow.** The 96×64 region has an unused town-capable block that touches no habitat zone (§1). The town can roughly triple in area without changing any habitat rectangle.
2. DES needs a **footprint sheet and a tile mask** from ART per building and per area (§2).
3. **Only the Tamer Center has an approved function.** Every other building is decoration until the director approves a function (§3).
4. Navigation constraints are the existing tile, step and encounter rules (§4); ART may break them in a proposal if it labels each break.
5. Revisions would touch the region layout rows, first-session distances, the Tamer Center ruling and, most importantly, **the GDD §2.2 VS-1 content count** (§5).

## 1. Map flexibility (question 1)
Facts (data and DES tile map): region 96×64 tiles of 64 px; spawn (48,51); hub rectangle x40–55, y46–58 (208 tiles, no encounters, one building: Tamer Center footprint x44–47, y47–49, entrance (46,50)); habitat zones: forest x10–39, y24–63; river x60–87, y24–59 (bridge x66–72, y44–46 excluded, D-DES-068); cave x33–62, y0–23; Cave Gate x45–50, y24 with walls y24; N spine road x47–49 to the gate; west road to the Scout (28,51); east road to the bridge; Warden (47,26), Prospector (52,30), Angler (70,45).
**The block x40–59, y25–63 belongs to no habitat zone.** Encounter eligibility is decided only by zone rectangles (R-ART-035 ruling), so every tile there is encounter-free without any data change to zones.
| Option | Town area | What changes | Cost to DES and ENG |
|---|---|---|---|
| T0 current hub | 208 tiles (16×13) | nothing | none |
| **T1 rearrange inside the hub rectangle** | 208 | building positions, roads, plaza; Tamer Center footprint may move (needs DES re-check) | small |
| **T2 extend into the free block** (recommended envelope for ART) | up to about 600 tiles: x40–59, y33–63 (20×31) leaving the cave road to the Prospector and Warden at y25–32 intact | `blocked` rects and NPC/sign positions; region data and tile map regenerate; no zone change | medium: all DES-owned data plus ENG collision and placement layer |
| T3 extend into forest or river (rearranging zones) | any | forest or river zone rectangles shrink; forest must stay ≥ 70 % walkable and the encounter area shrinks; habitat counts and the first-session encounter pace change | large: re-run habitat, pace and acceptance studies |
| T4 change region size | any | spawn, every coordinate, all verifications; ENG schema | largest; not advised |
**Advice to ART:** design the town freely, then state which of T1 to T4 it needs. DES will adapt; T2 costs the least. A larger town lengthens walks; keep the **mandatory paths** (spawn → Tamer Center, spawn → Cave Gate, spawn → bridge) roughly as long as today, within about 50 % (PROPOSED guideline, now: spawn to entrance 3 steps, spawn to gate about 26 steps, walking at up to 4 steps per second) so the first-session pacing stays valid.

## 2. What DES needs from ART per building and area (question 2)
One **footprint sheet** (table plus an ASCII or PNG mask on the 64 px tile grid, aligned to the DES legend in `world/tilemap/`):
| Item | Detail |
|---|---|
| Identity | building id, name (placeholder `PH_` if unapproved), intended function class (§3), purpose in the composition |
| Painted size | width and height in px and in tiles |
| Ground footprint | tile rectangle(s) the building occupies; this becomes the **blocked collision area**; must be tile-aligned |
| Visual overhang | roof, eaves, awning, tree canopy extending beyond the blocked area, in tiles, and which sides |
| Entrance | tile coordinates of the door, the facing, and the **interaction tile** (walkable tile directly in front; at least 1 tile of clear space) |
| Sorting origin | the baseline (usually the bottom edge of the footprint) for drawing the Tamer in front of or behind it |
| Walkable ground | per-tile map of ground type (plaza, road, grass, stairs/terrace) and which are walkable |
| Elevation | any stairs, ramps, terraces, steps: each walkable tile must be reachable by plain 4-directional steps; no diagonal-only moves |
| Edges | water, cliff, fence, wall edges as blocked tiles; shoreline or bridge approaches |
| Props | class per the placement standard (decorative, blocking, interactive, landmark), footprint, spacing, anchor (`ENVIRONMENT_COMPOSITION_AND_PLACEMENT_STANDARD_v1.md`) |
| NPC and sign slots | ambient NPC markers and signposts as positions only (§3) |
| Camera assumption | tile size 64 px at gameplay scale and the intended zoom |
DES returns: a validated tile map, a footprint table in `design/world/`, collision rectangles as `blocked` entries for the region data (DES-owned; the current file holds only the two cave walls, so water, obstacles and the Tamer Center are **not yet collidable on the server**; this needs delivery in any case), the navigation report, and the requirement deltas (§5). Nothing goes into `data/` before the director approves.

## 3. Which buildings or points need gameplay functions (question 3)
Rule: a building is **decorative** unless the director approves a function. A visual proposal may show any building; DES does not treat it as a service.
| Class | Meaning | Needs | Status today |
|---|---|---|---|
| 0 Decorative | no interaction, solid footprint | nothing | any building by default |
| 1 Informational | signpost, notice board | text keys (director approves wording) | signposts optional (OPEN-6) |
| 2 Ambient NPC | stands or walks, optional lines, no battle | NPC id, text keys, schedule, art brief; not part of the GDD §2.2 NPC count | **none approved** |
| 3 Service | shop, inn, storage, healer, mission board | rules, prices, economy, UX, ENG screens, director approval; BC economy is on HOLD (DD-1) | **only the Tamer Center** (recovery, Healing Potion 500 BC, Beast Candy ₱350, Client-approved prices) |
| 4 Progression | gate, quest giver, unlock | progression rules, flags | Cave Gate with the Warden only |
| Interior | enterable room | scene, collision, ENG work | **none in VS-1** (Tamer Center is a screen) |
Mapping the reference's typical elements: house, shop, tavern, workshop, stairs, terrace, fence, plaza, market stalls, harbour or fishing pier, fountain or medallion = class 0 unless approved. **A decorative building must not look like an enterable one**: no door facing a walkable tile unless the door interacts; use shuttered or blocked doors, fences or planters, or accept a plain "closed" interaction text (needs approval) (no false affordance). A "Shop" tab in the Tamer Center is already reserved; a separate capsule shop is TBD (GDD §9; DD-1). Fishing, crafting, housing and any new currency are out of scope and not assumed.

## 4. Navigation and compatibility constraints for ART (question 4)
| # | Constraint | Source |
|---|---|---|
| N1 | Movement is 4-directional steps on a 64 px grid, validated by the server, up to 4 steps per second; collision is per tile | implemented rules |
| N2 | The painted look must match the collision: no walkable-looking blocked tile and no blocked-looking walkable tile | usability |
| N3 | Every walkable tile reachable from spawn; spawn (48,51) stays walkable and inside a no-encounter area (or the spawn moves by DES decision) | D-DES-058 and tile map checks |
| N4 | Fixed anchors unless the director moves them: Cave Gate (45–50, y24) and walls, N spine to the gate, west road to the Scout, east road and the 7×3 bridge, the Tamer Center near spawn with entrance reachable, NPC and POI tiles (changing them needs DES re-verification) | PS-3 conditional |
| N5 | Roads at least 3 tiles wide on main routes; secondary paths at least 2 (PROPOSED); no blocking prop adjacent to a road tile | tile map rule; D-DES-062 |
| N6 | Roofs, eaves and canopies must not hide the Tamer on a road: no opaque art over road lanes where the Tamer walks; the Tamer Center rule (eaves ≤ 2 tiles west, ≤ 1 east, entrance clear) is the model | D-DES-062 |
| N7 | Encounters follow zone rectangles only. Town tiles outside habitat rectangles never roll encounters; roads inside a zone still roll them. Do not paint "forest" over town tiles that should be safe, nor town over zone tiles that still roll encounters | `habitat_encounter_spec.md` |
| N8 | Forest at least 70 % walkable and river area at least 60 % if their zones change | tile map rules |
| N9 | Scout sight 5 tiles along the west road; ambient NPCs and props must not block sight lines the Scout uses | NPC data |
| N10 | After a defeat the Tamer returns to the Tamer Center entrance; that spot must remain safe and reachable | CR-19 |
| N11 | Browser and Redmi 14C: tile art at gameplay scale must read at 112 px Tamer height; texture and load budget (BR-31, BQ-3) limits the size of a town painting | browser brief |
| N12 | No stairs-only routes, one-way routes, teleports, hidden rooms or interior scenes in VS-1 | scope |
| N13 | Placement follows the director's standard: templates, purpose, scale, anchors, spacing, class, validation at gameplay scale | memory rule, ART standard |

## 5. VS-1 requirements that would change (question 5)
| Area (matrix IDs) | Impact if the town composition changes |
|---|---|
| **VS-1 content count (GDD §2.2, matrix scope audit)** | The GDD lists 1 region, 3 habitats, 2 discovery locations, 3–4 NPC Tamers, **1 Tamer Center**. Extra buildings are decoration inside the region, but any new service or NPC would exceed that count and needs a **director decision**. Cultural check also applies (DESIGN.md §4) |
| REG-01…04 region layout, spawn, hub rectangle, roads, bridge | rewritten for T1–T4; tile map regenerated; verification thresholds re-run |
| REG-03 Tamer Center footprint and roof taper | stays unless the Tamer Center moves (then re-check entrance, spawn distance, return point) |
| `data/regions/region_ph_01.json` | `blocked` list grows (DES-owned data, after approval); zone rectangles only in T3; the file's `size` only in T4 (ENG schema) |
| HAB rows, forest/river areas | unchanged under T1–T2; re-run under T3 |
| NPC-01…04, POI-01…02 | positions kept; ambient NPCs are new content (Class 2) |
| ONB-01 first-session path and hints (H-steps) | walking distances and hint triggers re-check |
| ONB strings, signposts, door texts | new keys and approval (OPEN-6, OPEN-7) |
| TC-01…03 Tamer Center | unchanged; only its surroundings |
| Browser rows (BRW, BR-31) | asset size and load time grow with a richer town |
| ART counts (`vs1_art_counts.md`), credits, ART readiness | new asset list; **no credits authorised**; ART has said production needs separate approval |
| ENG rows (R-ART-057, R-ENG-026) | placement-data layer, collision, y-sort; larger scene to integrate |
| Acceptance rows H-1 (region walkable), N-x (NPCs), T-x (Tamer Center), X-0…X-2 (platform), playtest metrics §8b | H-1 re-verified; platform and playtest gates unchanged and still required |
| **Unchanged** (no approval requested): every combat, encounter, capture, taming, harvest, progression and economy rule; DD-1 hold; Beast, card and NPC Tamer data; DD-2a–e |
**Schedule risk to keep visible:** ART production cost is the first-ranked project risk. The current hub is the build baseline for the browser deployment; the richer town should arrive as a replaceable layer, so no rule or smoke test depends on it. DES recommends that the browser smoke test and the M-B gate continue on the current hub, with the town swapped in only after approval and integration.

## 6. Workflow comments and what DES will deliver at each step
1. **ART:** the visual proposal (free of the hub footprint), including the footprint sheets of §2 and the option T1–T4 it assumes. DES does not require ART to cut anything first; every constraint in §4 that the proposal breaks should be flagged by ART, not hidden.
2. **DES review (within the same session as the proposal arrives):** per building, class and function recommendation; adapted tile map and footprints; collision rectangles; navigation report using the existing verifier extended to the new map; requirement deltas; strings list; any decision questions.
3. **Director approval** of the revised design (map, footprints, any new functions or NPCs, scope count).
4. **ART production** under separately approved credit limits.
5. **ENG integration** into Godot, then validation in the browser, Windows and Redmi 14C.
DES adds one process point: freeze the **fixed anchors of §4 N4** until step 3 so ART and ENG do not work against moving coordinates.

## 7. Decisions requested from the director (only those that shape the proposal)
| # | Question | DES default |
|---|---|---|
| Q1 | Is decorative-only (Class 0) building count unlimited, or is a cap needed for credits and load size | no cap in the design; ART gives an asset count |
| Q2 | May the town extend into the free block x40–59, y33–63 (T2) | yes, as the envelope for the proposal |
| Q3 | May the Tamer Center footprint or entrance move if the composition needs it | keep fixed unless ART shows a reason |
| Q4 | May ART include ambient NPCs and signposts as placeholders (Class 1–2), without function or approved text | yes, as unapproved placeholders |
| Q5 | Should any building get a service function (shop, inn, storage, missions) | no; each would be a separate proposal and a scope change |
| Q6 | May the region grow beyond 96×64 or may habitat zones shrink (T3/T4) | no, unless ART shows an essential need |
No decision is assumed. DD-1 stays on hold; nothing in `data/` changes before approval.

## 8. Director decisions on Q1–Q6 (D-DES-072, 2026-12-22): the design envelope
| Q | Decision |
|---|---|
| Q1 | **No fixed cap** on decorative-only buildings. ART proposes the number needed for a cohesive town and reports the complete asset count, production cost, estimated credits, file size and technical implications. **Not an authorisation of unlimited credits.** |
| Q2 | **APPROVED as the design envelope:** T2, the free block x40–59, y33–63. The cave road to the Prospector (52,30) and the Warden (47,26) stays intact. |
| Q3 | The Tamer Center **footprint x44–47, y47–49 and entrance (46,50) stay fixed.** ART may submit a justified alternative if the composition cannot work otherwise; nothing moves yet. |
| Q4 | **APPROVED:** ART may include ambient NPC and signpost placeholders in the visual proposal. They remain unapproved content with no assumed function, dialogue, schedule or interaction. |
| Q5 | **No additional service functions.** The Tamer Center is the only approved service location; every other building is decorative-only unless separately approved. |
| Q6 | Region stays **96×64**; existing habitat boundaries preserved. **T3 and T4 are not authorised.** |
**Standing instructions:** the fixed anchors of §4 N4 are **frozen** until the complete visual proposal is reviewed; the **current hub remains the browser smoke-test and milestone baseline**; no map data, collision rectangles, region data, gameplay rules or scope change yet; the VS-1 content gate and playtest requirements stay in force.
**Next DES step (on receipt of ART's complete masterplan and footprint sheets):** the adaptation review, delivering the revised tile map, collision rectangles, navigation verification (the existing verifier extended), requirement deltas and any outstanding decisions, then presented for director approval. DES does not implement the revised map before that approval.
**Boundaries of the envelope for ART:** buildings, plaza, paths, props, ambient NPC and signpost placeholders inside x40–59, y33–63 only, plus the existing hub rectangle; the cave road corridor x40–59, y25–32 is not town space; no habitat zone rectangle is used for town; the 3-tile main roads and N4 anchors are preserved; the proposal should state per item any rule of §4 it would break.
