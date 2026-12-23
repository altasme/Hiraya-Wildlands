# Town design adaptation: review protocol and readiness (DES, D-DES-073)

Owner: DES. 2026-12-22. Preparation only, while ART prepares the masterplan and footprint sheets. **No map, data, collision, rule or scope change is made or committed here.** The current hub stays the browser smoke-test and milestone baseline; the fixed anchors (D-DES-071 §4 N4) stay frozen; VS-1 content gate and playtest requirements stand. Envelope (D-DES-072): free block x40–59, y33–63 plus the hub rectangle; region 96×64; habitat boundaries unchanged; Tamer Center footprint x44–47, y47–49 and entrance (46,50) fixed unless ART justifies an alternative; no new services.

## 1. What DES needs from ART (intake checklist; any gap is returned to ART before review)
| # | Item | Needed for |
|--:|---|---|
| 1 | Masterplan image or ASCII on the 64 px tile grid for x40–59, y33–63 and the hub rectangle | tile map |
| 2 | Footprint sheet per building (D-DES-071 §2): id, painted size, ground footprint tiles, overhang and sides, entrance and interaction tile, sorting origin, intended class | collision, entrances |
| 3 | Walkable mask per tile (plaza, road, grass, steps) and any elevation | walkable masks |
| 4 | Props with class (decorative, blocking, interactive, landmark), footprint and anchor | collision, clutter checks |
| 5 | Ambient NPC and signpost placeholder positions | placeholder assessment |
| 6 | Asset count, estimated production cost and credits, file sizes (per asset and total, before and after compression), texture sizes, atlas plan | browser and device load |
| 7 | List of every rule of D-DES-071 §4 the proposal breaks, and any justified Tamer Center alternative | decisions |
A minimal footprint row (any format ART prefers): `building_id, x, y, w, h (tiles, blocked), roof_overhang_tiles{n,s,e,w}, door_tile (x,y), interaction_tile (x,y), sort_y, class, painted_px (w,h)`.

## 2. How each requested deliverable will be produced
| # | Deliverable | Method and pass criteria | Tool |
|--:|---|---|---|
| 1 | Building classifications, decorative = no function | table per building using classes 0–4; all non-Tamer-Center buildings class 0 with no door that interacts; any placeholder NPC or sign class 1–2 labelled unapproved | review table |
| 2 | Revised tile map inside T2 | ASCII in the existing legend (`world/tilemap`), regenerated with the DES generator extended; hub rectangle and anchors identical | `gen_tilemap.py` (extended) |
| 3 | Footprints and blocked rectangles | exact rectangle cover of blocked tiles (`#`, `T`, `~`, building footprints) | `verify_layout.py` |
| 4 | Walkable masks, entrances, interaction tiles, sorting | each door has a walkable interaction tile in front; sorting origin at the footprint's lower edge; roofs and canopies not over road lanes (taper rule) | review plus script checks |
| 5 | Navigation verification | spawn, Tamer Center, Cave Gate, Scout route, bridge ends and every NPC and POI reachable with the gate open; Hollow unreachable closed; all walkable tiles connected; no anchor inside a blocked rectangle | `verify_layout.py` |
| 6 | First-session pacing and mandatory distances | see §3 | `verify_layout.py` |
| 7 | Encounter-zone compatibility | no habitat zone changed; the town block contains no zone tile; bridge tiles outside zones; roads inside zones still roll (172 road tiles today) | `verify_layout.py` |
| 8 | NPC and signpost placeholders | positions off roads' centre lines and outside the Scout's sight corridor; no assumed function, text or schedule; list of text keys that would be needed (none approved) | review |
| 9 | Browser and Redmi 14C implications | see §4 | review with ART and ENG data |
| 10 | Requirement and dependency changes | matrix rows, acceptance rows, dependency register, strings, ENG items | edit proposal |
| 11 | Outstanding decisions | one list for the director | report |

## 3. Pacing baseline measured on the current approved layout (`verify_layout.py`, 4-directional steps, gate open)
| Mandatory path | Steps today | Proposed limit (PROPOSED; +50 % rule, with a floor for short paths) |
|---|--:|---|
| spawn (48,51) → Tamer Center entrance (46,50) | 3 | at most 6 |
| spawn → Cave Gate approach (47,25) | 27 | at most 40 |
| spawn → Scout (28,51) | 20 | at most 30 |
| spawn → bridge west end (65,45) | 23 | at most 35 |
| spawn → bridge east end (73,45) | 31 | at most 47 |
Walking speed is up to 4 steps per second, so even the limits are seconds, not minutes; the first-session hints (H1–H10) are triggered by actions, not by distance, so only the order of places matters. DES will re-check that H-steps stay in the order spawn, Tamer Center, forest, first fight, Tamer Center, Scout, bridge, gate.
Other baseline: forest walkable 71.1 % (≥ 70), river rectangle 61.8 % (≥ 60) (the earlier 72.9 % in `tilemap/README.md` counted the forest without the wall row y24; both pass); 99 rectangles exactly cover the 3 422 blocked tiles.

## 4. Browser and device load: what DES will check (ART and ENG own the numbers)
ENG measured the current Web export at wasm 32 MB plus pck 15 MB, about 24 MB compressed (H-ENG-0077); the browser brief budget BR-31 is 30 MB for the first interactive load. **Headroom for a richer town is therefore only about 6 MB compressed unless the town loads after the world appears.** DES asks ART to state, per asset: pixel size, file size, whether it is needed at first load (hub only) or can stream (outer town), and the memory estimate on a phone. DES will recommend which parts must be in the first load, and flags BR-31 and BQ-3 if the plan does not fit. Texture memory on the Redmi 14C is unmeasured (B8/B9); no claim is made.

## 5. Server collision gap (water, obstacles, Tamer Center)
Finding: `data/regions/region_ph_01.json` holds only the two cave walls in `blocked`, so the server lets a player step onto water, tree and rock clusters and the Tamer Center footprint; only the client placeholder box world hides this today. The schema (`blocked`: list of rectangles) and the server check (`checkStep`) already support the fix, so **no ENG code or schema change is needed**; it is a DES data delivery.
**Update (D-DES-074): approved by the director and applied on the DES branch, held from `main` (server suite fails 26 tests that use a lane across tree clusters; R-ENG-030).** Prepared: `world/tilemap/collision_cover_draft_v1.json` is an exact rectangle cover (99 rectangles, 3 422 tiles) of the current approved tile map, verified by `verify_layout.py` (anchors, spawn and entrance outside it; reachability unchanged). Plan: (a) the current hub keeps its collision as drafted and can be applied independently of the town, after the director approves (this is the smallest change that makes the server match the approved layout); (b) for the new town, DES regenerates the cover from the approved revised tile map. Verification after any application: `validate:data`, ENG's server suite, and a live step test onto water, a tree cluster and the Tamer Center footprint (all refused with `blocked`) while roads, the bridge and the entrance step succeed. Decision requested when ready: may DES apply the current-map cover (a) before the town is designed? (DES recommends yes, but does not do it without approval.)

## 6. What DES will not do until ART submits
No revised map, no new footprints, no data or collision writes, no changes to anchors, no scope changes. If ART's proposal needs T3 or T4, a service, or a moved Tamer Center, DES returns it as a decision, not an adaptation.

## 7. Evidence
`verify_layout.py` run on the current approved tile map: all 22 checks pass (spawn, anchors, reachability, mandatory paths, zone compatibility, walkable shares, collision cover); output reproduced by `python3 -B -I documentation/design/world/tilemap/verify_layout.py documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt .`.

## Update 2026-12-23 (D-DES-103): navigation limits under the NPC occupancy rule
The director approved (2026-12-23): the Warden reachability limit rises from the PROPOSED 56 to **58 steps** (**APPROVED**). Canonical NPC positions and route targets are unchanged; layout data is unchanged. With gameplay NPC tiles as obstacles (ruling R-NPC) the measured values on layout v2 are: Tamer Center entrance (45,50) 4; Cave Gate approach (47,25), the tile north of the Warden, **57** (limit 58); Scout approach tile (28,52) 25 (limit 30); bridge west end (62,55) 18 and east end (66,55) 22 (limits 35 and 47). The older package entry that targets the Scout's own tile (28,51) must become the approach tile (28,52). The table in section 3 above is the older measurement on the previous layout and is kept for history.
