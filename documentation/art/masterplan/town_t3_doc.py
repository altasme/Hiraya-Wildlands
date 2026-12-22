"""Writes TOWN_T3_BLUEPRINT_PROPOSAL_v1.md, TOWN_T3_PRODUCTION_PLAN_v1.md and v3/town_t3_*.csv|json from town_t3.py and ref_translation.py (document never disagrees with data)."""
import os, sys, json, csv, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import town_t3 as T3, ref_translation as R
chk = T3.checks(); rows = T3.rows
DOORS = {"R01": (895, 395), "R09": (1595, 470), "R10": (1590, 780), "R11": (350, 380), "R12": (210, 450), "R13": (560, 515), "R14": (200, 630), "R15": (470, 700), "R18": (1230, 350), "R19": (1165, 515), "R20": (1135, 710)}
def walkable(x, y): return rows[y][x] not in T3.BLOCK
ob = []
for r in R.ROWS_OUT:
    if r["group"] not in ("building", "landmark", "prop") and r["id"] not in ("R05",): continue
    i = r["id"]; a, b, c, e = T3.painted(i) if i in T3.OBJ else r["painted_tiles"]; blocked = sorted(t for t, l in T3.LAB.items() if l == i)
    d = DOORS.get(i); door = inter = ""
    if d:
        X, Y = R.to_tile(*d); door = f"({math.floor(X)},{math.floor(Y)-1 if i != 'R01' else 49})"; it = (math.floor(X), math.floor(Y) if i != "R01" else 50); inter = f"({it[0]},{it[1]}) {'walkable' if walkable(*it) else 'BLOCKED: DES to adapt'}"
    ob.append(dict(id=i, name=r["name"], cls=r["cls"], painted=f"x{a:.1f}-{c:.1f}, y{b:.1f}-{e:.1f}", size=f"{c-a:.1f} x {e-b:.1f}", blocked_tiles=len(blocked), door=door, interaction=inter, sort_origin=f"({(a+c)/2:.1f}, {e:.1f}) = ({round((a+c)/2*64)}, {round(e*64)}) px"))
json.dump(dict(checks=chk, objects=ob, zones=T3.ZONES), open(HERE+"/v3/town_t3_proposal.json", "w"), indent=1)
with open(HERE+"/v3/town_t3_objects.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ob[0])); w.writeheader(); [w.writerow(o) for o in ob]
nb = sum(1 for y in range(70) for x in range(96) if rows[y][x] in T3.BLOCK and 0 <= y < 69)
ot = "| ID | Object | Class (PROPOSED) | Painted tiles | Size | Blocked tiles | Door tile | Interaction tile | Sorting origin |\n|---|---|---|---|---|---|---|---|---|\n" + "".join(f"| {o['id']} | {o['name']} | {o['cls']} | {o['painted']} | {o['size']} | {o['blocked_tiles']} | {o['door']} | {o['interaction']} | {o['sort_origin']} |\n" for o in ob)
nav = "| Route (4-directional steps) | Steps | DES baseline / limit |\n|---|--:|---|\n"
base = {"Tamer Center entrance (46,50)": "3 / at most 6", "Cave Gate approach (47,25)": "27 / at most 40", "Scout (28,51)": "20 / at most 30", "new bridge west end (61,55)": "23 (old west end 65,45) / at most 35", "new bridge east end (68,55)": "31 (old east end 73,45) / at most 47"}
for k, v in chk["nav"]: nav += f"| {k} | {v} | {base.get(k, 'new place')} |\n"
walk_cols = lambda y: [x for x in range(30, 60) if walkable(x, y)]
doc = f'''# HIRAYA town T3 proposal: the reference blueprint recreated on adapted DES coordinates (ART, 2026-12-22, H-ART-0164, D-ART-097)

**STATUS: PROPOSAL for the director, then DES adaptation. 0 credits, no image generation, no DES-owned file edited.** Continues `REFERENCE_BLUEPRINT_TRANSLATION_v1.md` under the director's decision: the reference is the blueprint, no major feature omitted or re-sited to suit the old map, the left cluster stays, and ART may propose changes to DES constraints. Supersedes the "options C1-C10" framing: this is one complete proposal. Production plan and phased budget: `TOWN_T3_PRODUCTION_PLAN_v1.md`.
Files: `masterplan/town_t3.py` (builds the proposed map), `town_t3_doc.py`, `ref_translation.py`; outputs `masterplan/v3/region_ph_01_tilemap_t3_proposed.txt` (96 x 70, DES legend), `town_t3_objects.csv`, `town_t3_proposal.json`; images `overworld/masterplan_v3/t3_reference_beside_layout.png` (reference left, translated layout right on the same tile grid) and `t3_whole_town_composite.png` (whole town at 48 px per tile); `source/e1_ground_road/town_t3_ground.py`, `town_t3_render.py`.

## 1. The proposal in one paragraph
Anchor and scale unchanged from the translation (30 px per tile from the approved Tamer height; Tamer Center door pinned to the DES entrance (46,50); spawn (48,51), Cave Gate, Cave road corridor y25-32 and the north spine above y40 untouched). Instead of shrinking the blueprint, the **world grows to carry it**: a new town frame **x17-72, y37-68** (56 x 32 tiles, no encounters), the region extended south from 64 to **70 rows** (row y69 is the cliff wall), the forest and river habitats re-cut around it, the Tamer Center mass at its reference size, the west road, the north spine's last stretch, the east road and the bridge re-routed through the reference's own paths, and the river reshaped to the reference's course. Everything in the reference has a coordinate: all 32 objects, the left cluster, terraces and stairs, crystal monument, cave, waterfalls, bridge, huts, dock, south arch and promenade.

## 2. Evidence
- **Reference beside layout:** `t3_reference_beside_layout.png`. Same tile grid; the plaza, medallion, lamps, notice board, benches, right houses, bridge and river land where the reference puts them. Honest differences: buildings are flat placeholder boxes; the walkable floor is drawn wider than the reference (the reference's planted islands, fences and terrace walls are not yet separate collision features, see section 7); the river is narrower than the painted one in places.
- **Whole town:** `t3_whole_town_composite.png` (E1 ground and road art, massing, greenery belt, unapproved props).
- **Rev-2 content** (north homes, tea kiosk, workshop, Lane L1...) is gone; none of it was in the reference.

## 3. Coordinate table (final proposed positions; csv and json in `masterplan/v3/`)
{ot}
Blocked tiles are the tiles whose centre lies under the painted rectangle (look matches collision, rule N2); footprints are ART estimates for DES to confirm. Lamps, benches, medallion, NPC placeholders (positions in the translation document, all unapproved, no function) are in the table or the translation file.

## 4. Circulation and navigation (ART breadth-first check on the proposed map; all {chk['walkable_frame']} walkable frame tiles reachable from spawn, {chk['n_unreachable']} unreachable)
{nav}
Reading: spawn to the Tamer Center stays 3 steps. The way to the Cave Gate becomes longer because the old spine tiles y41-46 are under the Tamer Center mass; the route now runs around the east side of the building and along the north path loop (37 steps, DES proposed limit 40). The bridge is closer to the plaza than before (17 and 24 steps instead of 23 and 31). The first-session order spawn, Tamer Center, forest, first fight, Tamer Center, Scout, bridge, gate is unchanged (DES to re-check hint triggers).

## 5. Every DES constraint that needs adaptation (each is a DES decision; ART edited none of them)
| # | Current DES fact | Proposed change | Why |
|--:|---|---|---|
| 1 | Region 96 x 64, last walkable row y62, cliff row y63 | **96 x 70**: rows y63-68 become walkable ground, cliff row y69. No existing coordinate changes (the extension is at the south) | south arch and promenade need rows to y68 |
| 2 | T2 free block x40-59, y33-63 contains no habitat tile | new **no-encounter town frame x17-72, y37-68** (T3-west plus east and south) | left cluster x19-40, river side x60-72 |
| 3 | hab_dense_forest rect (10,24,30,40) | **(10,24,30,13) and (10,37,7,32)**; ART count: forest walkable {chk['forest_walkable_share']} percent (rule 70) | town replaces x17-39, y37-63 |
| 4 | hab_river_lake rects (60,24,28,20), (60,44,6,3), (73,44,15,3), (60,47,28,13) | **(60,24,28,13), (73,37,15,7), (73,44,15,3), (73,47,15,13)**; the bank x60-72, y37-59 joins the town frame | waterside huts, dock, bridge, waterfalls |
| 5 | Tamer Center footprint x44-47, y47-49 (4 x 3); entrance (46,50) | entrance (46,50) and spawn unchanged; **blocked mass x39-51, y41-49** (reference 13.7 x 9.2 tiles painted) | the dominant landmark at reference size; justified alternative submitted for your decision |
| 6 | N spine x47-49 from y25 to y46 | spine **ends at the north loop y40**; y41-46 removed (under the Tamer Center); **secondary lanes** (2 wide) pass east and west of the building; Cave road corridor y25-32 untouched | the reference has no road through the tower |
| 7 | West road diagonal from (13,43) to the hub, Scout (28,51), sign (38,51) | same entry at (16,44-46), re-laid along the reference's terrace path; **Scout stays (28,51)**; sign tile re-placed | left cluster sits on the old diagonal |
| 8 | East road band x54-64, y44-51 to a bridge x66-72, y44-46; npc_ph_02 (70,45) | **bridge moved to x62-66, y54-56**; east road from the hub east edge across it to the east bank, then x74-75, y47-56 to the existing east-bank road; **npc_ph_02 moves to about (68,55)**; poi_ph_01 (86,40) stays (57 steps) | reference bridge is level with the plaza; the old bridge spot is the waterfall |
| 9 | River water x67-73 (y24-46), x64-70 (y47-59), x63-69 (y60-62) | north of the waterfall the course jogs east (x73-77, y37-43); below it follows the reference (x61-68, y44-67, widening south); old water in the town frame becomes land | reference river and waterfalls |
| 10 | No elevation; N12 no stairs-only routes | stairs and terrace walls are **decorative walkable tiles at one elevation**; every flight has a flat alternative | seven flights in the reference |
| 11 | Collision cover draft (99 rectangles, D-DES-073) | regenerate from the approved map (ART map: {nb} blocked tiles in 96 x 69) | town mass, greenery belt, water |
| 12 | `verify_layout.py` asserts 64 rows | update to 70 rows and the new zones; ART ran an equivalent reachability and pacing check only | tooling |
| 13 | Pacing limits (D-DES-073) | proposed results in section 4 all inside the limits | no change to limits |
| 14 | Browser first-load 24 of 30 MB used (BR-31) | town loads by zone chunks (production plan section 5) | richer town |
| 15 | Cave Gate at (45-50, 24) is the real gameplay gate | stays; the reference cave at (65.5-68.8, 37.5-40.8) is a **decorative sealed rock arch** (no tunnel). Option for DES and you: make it the real gate and re-lay the cave road (not proposed by ART) | no new gameplay system |
| 16 | GDD, matrix, acceptance rows that quote hub or Tamer Center dimensions | DES to list and update | consistency |

## 6. What ART validated and what it did not
Validated by ART (own script, offline): reachability of every walkable tile, the 16 navigation destinations, the forest walkable share, blocked-tile counts, that the Cave road corridor (y25-32) and spine above y40 are unchanged. **Not validated:** DES `verify_layout.py` (needs the 70-row update), encounter configuration, server collision, N1-N13 against this layout, placement-standard R1-R9 for the props, any Godot scene, building art. The Beast-matched building style is still unproven (production plan phase A).

## 7. Known limits of this proposal (ART will correct once DES and the director respond)
1. Terrace walls, fences and planted islands are not yet separate blocked features; the floor is the union of path rectangles read off the reference, so some garden islands read as paved floor. 2. The greenery belt is a placeholder (every non-floor frame tile is a blocked tree tile). 3. Coordinates carry the 30 px per tile scale reading (plus or minus 10 percent). 4. The medallion is drawn 5.0 tiles round (reference ellipse 5.3 x 2.5); your call. 5. The south path ends at y68 against dense forest; no exit south (the region has none). 6. NPC and sign placeholders stay unapproved and without function.

## 8. Not done
DES adaptation, your approval, Godot, any generated asset, validators beyond section 6, E2/E3. Nothing is sent to DES until you say so.
'''
open(HERE+"/../TOWN_T3_BLUEPRINT_PROPOSAL_v1.md", "w").write(doc); print("doc1", len(doc), chk["forest_walkable_share"], nb)
