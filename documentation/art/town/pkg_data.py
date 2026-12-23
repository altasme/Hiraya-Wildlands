"""TOWN PACKAGE v2 data: tilemap, manifest (the machine-readable G2 package ENG asked for), collision cover, pacing, zones, asset breakdown and budget. No generation."""
import os, sys, json, csv, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import town_pkg as P, buildings_spec as BS, ref_registry as RR, ref_translation as R
E_ = P.E_; ROWS = P.rows; D = "data/"; BL = set("#T~C")
M = json.load(open(D+"_metrics.json"))
open(D+"region_ph_01_tilemap_town_v2_proposed.txt", "w").write("\n".join("".join(r) for r in ROWS)+"\n")
# --- zone shares
def share(rects):
    tot = w = 0
    for x, y, ww, hh in rects:
        for yy in range(y, y+hh):
            for xx in range(x, x+ww): tot += 1; w += ROWS[yy][xx] not in BL
    return dict(walkable=w, tiles=tot, pct=round(100*w/tot, 1))
ZONES = {"hab_dense_forest": [[10, 24, 30, 13], [10, 37, 7, 32]], "hab_river_lake": [[60, 24, 28, 13], [73, 37, 15, 7], [73, 44, 15, 3], [73, 47, 15, 13]], "hab_cave": [[33, 0, 30, 24]], "town_v2_no_encounter": [[17, 37, 56, 32]]}
ZS = {k: share(v) for k, v in ZONES.items() if k.startswith("hab_d") or k.startswith("hab_r")}
# --- collision cover: greedy vertical merge of row runs over the whole 96x70 map
def cover():
    H = len(ROWS); W = len(ROWS[0]); grid = [[ROWS[y][x] in BL for x in range(W)] for y in range(H)]; used = [[False]*W for _ in range(H)]; rects = []
    for y in range(H):
        x = 0
        while x < W:
            if grid[y][x] and not used[y][x]:
                x2 = x
                while x2+1 < W and grid[y][x2+1] and not used[y][x2+1]: x2 += 1
                y2 = y
                while y2+1 < H and all(grid[y2+1][i] and not used[y2+1][i] for i in range(x, x2+1)): y2 += 1
                for yy in range(y, y2+1):
                    for xx in range(x, x2+1): used[yy][xx] = True
                rects.append([x, y, x2-x+1, y2-y+1]); x = x2+1
            else: x += 1
    return rects
COV = cover(); json.dump(COV, open(D+"collision_cover_town_v2_proposed.json", "w"))
# --- pacing
dist = P.DIST
PAC = [("spawn -> Tamer Center entrance (45,50)", (45, 50), 6), ("spawn -> Cave Gate approach (47,25)", (47, 25), 40), ("spawn -> Scout (28,51)", (28, 51), 30), ("spawn -> bridge west end (61,55)", (61, 55), 35), ("spawn -> bridge east end (68,55)", (68, 55), 47), ("spawn -> east-bank POI (86,40)", (86, 40), None), ("spawn -> south arch passage (46,63)", (46, 63), None), ("spawn -> far south path end (46,68)", (46, 68), None)]
PACING = [dict(route=n, tile=list(t), steps=dist.get(t), des_limit=l, ok=(None if l is None else (dist.get(t) is not None and dist[t] <= l))) for n, t, l in PAC]
# --- manifest
doors = {d["id"]: d for d in M["doors"]}
def ent(e, extra=None):
    o = dict(id=e["id"], category=e["cat"], name=e["name"], ref_px_box=e["box"], tile_box=e["tile_box"], sort_origin_tile=[e["cx_tile"], e["base_tile_y"]], sort_y_px128=round((e["base_tile_y"])*128)); o.update(extra or {}); return o
bld = []
for e in E_:
    if e["cat"] == "BLD":
        s = BS.B[e["id"]]; tiles = [k for k, v in P.LAB.items() if v == e["id"]]
        fx = [x for x, y in tiles]; fy = [y for x, y in tiles]
        bld.append(ent(e, dict(short=s["short"], role=s["role"], painted_px128=[round((e["tile_box"][2]-e["tile_box"][0])*128), round((e["tile_box"][3]-e["tile_box"][1])*128)], footprint_tiles=([min(fx), min(fy), max(fx)-min(fx)+1, max(fy)-min(fy)+1] if tiles else None), blocked_tile_count=len(tiles), overhead_band_tiles=0.5, door=doors[e["id"]], modules=s["modules"])))
props = [ent(e, dict(blocked=[list(k) for k, v in P.LAB.items() if v == e["id"]])) for e in E_ if e["cat"] in ("LMK", "STR", "WAL", "FEN", "LMP", "BAN", "BEN", "PLT", "ISL", "ROK", "PRP", "EMB")]
veg = [ent(e) for e in E_ if e["cat"] in ("TRE", "SHR", "FLW")]
npcs = [ent(e, dict(function="none (ambient placeholder; role TBD by DES)", blocked_tile=[math.floor(e["cx_tile"]), math.floor(e["base_tile_y"]-0.01)])) for e in E_ if e["cat"] == "NPC"]
water = [ent(e) for e in E_ if e["cat"] == "WTR"]; ground = [ent(e) for e in E_ if e["cat"] in ("PTH", "PAV")]
MAN = dict(schema="town_manifest_v2 (PROPOSED; ENG owns the final JSON schema, G2)", reference=dict(file="documentation/art/town/reference/director_reference_town_v1.png", size_px=[1672, 941], px_per_tile=30.0, anchor_ref_px=[895, 395], anchor_tile=[46.5, 50.0]), authored_px_per_tile=128, logical_px_per_tile=64, map=dict(size=[96, 70], frame=[P.FX0, P.FY0, P.FX1-P.FX0+1, P.FY1-P.FY0+1], legend="DES legend: # cliff, T blocked, ~ water, B bridge, f forest ground, r river ground, = road, C Tamer Center, G gate, . free ground, e/S/s anchors", file="data/region_ph_01_tilemap_town_v2_proposed.txt"), buildings=bld, props=props, vegetation=veg, ambient_npcs=npcs, water=water, ground_zones=ground, collision_cover_rects=len(COV), repairs=[list(x) for x in P.FIXES], zones=ZONES)
json.dump(MAN, open(D+"town_manifest_v2.json", "w"), indent=1)
# --- asset breakdown
def td(i):
    e = next(q for q in E_ if q["id"] == i); b = e["tile_box"]; return (b[2]-b[0], b[3]-b[1])
def avg(cat, names=None):
    es = [e for e in E_ if e["cat"] == cat and (names is None or any(n in e["name"] for n in names))]; w = sum(e["tile_box"][2]-e["tile_box"][0] for e in es)/len(es); h = sum(e["tile_box"][3]-e["tile_box"][1] for e in es)/len(es); return w, h, len(es)
A = []   # id, phase, name, n_sprites, (w_tiles,h_tiles) each, reuse, instances, group, kind
def add(i, ph, name, n, wh, reuse, inst, grp, kind, note=""): A.append(dict(id=i, phase=ph, name=name, sprites=n, w_t=round(wh[0], 2), h_t=round(wh[1], 2), reuse=reuse, instances=inst, group=grp, kind=kind, note=note))
add("A1", "A", "Tamer Center (BLD-01), base + overhead split", 2, td("BLD-01"), "unique", 1, "first", "building", "one painted image processed into base and overhead; counts as 2 sprites of the part sizes")
add("A2", "A", "Emblem plaque, sign band, banner cloth set", 6, (1.5, 1.5), "reusable", 29, "first", "module sheet", "hex emblem on Tamer Center, market, arch, cave; banners x10; sign band")
for i, e in enumerate([q for q in E_ if q["id"] in BS.B and q["id"] not in ("BLD-01", "BLD-14", "BLD-15")]):
    add(f"B{i+1}", "B", f'{BS.B[e["id"]]["short"]} ({e["id"]})', 1, td(e["id"]), "unique", 1, {"BLD-05": "west", "BLD-06": "west", "BLD-07": "hub", "BLD-08": "hub", "BLD-02": "west", "BLD-03": "west", "BLD-04": "west", "BLD-09": "east", "BLD-10": "east", "BLD-11": "east", "BLD-12": "east", "BLD-13": "east"}[e["id"]], "building")
add("B13", "B", "Shared building modules: glass balcony rail, parapet caps, solar roof insets, door and window sets, awnings (2 sheets)", 40, (1.6, 1.4), "reusable", 60, "first", "module sheet")
lm = {i: td(i) for i in ("LMK-01", "LMK-02", "LMK-03", "LMK-04")}
add("C1", "C", "Crystal monument with stone base and basin", 1, td("LMK-01"), "unique", 1, "north", "landmark"); add("C2", "C", "South entrance arch with banner pillars", 1, td("LMK-02"), "unique", 1, "hub", "landmark"); add("C3", "C", "Cave entrance rock face", 1, td("LMK-03"), "unique", 1, "north", "landmark"); add("C4", "C", "Plaza medallion inlay (ground decal)", 1, td("LMK-04"), "unique", 1, "first", "ground decal")
add("C5", "C", "Waterfall upper (painted still + procedural flow frames)", 6, td("WTR-01"), "unique", 1, "east", "animated landmark", "1 painted still, 6 procedural flow/foam frames (not 6 generations)"); add("C6", "C", "Waterfall lower with splash pool", 6, td("WTR-02"), "unique", 1, "east", "animated landmark")
add("D1", "D", "Water surface tile (painted) + 4 procedural animation frames", 4, (1, 1), "reusable", 140, "east", "tileset"); add("D2", "D", "Shoreline kit: grass-to-water and rock-to-water edges (47-case autotile built procedurally from 2 painted edges)", 94, (1, 1), "reusable", 200, "east", "tileset")
add("D3", "D", "River rocks sheet (8 variants)", 8, avg("ROK"), "reusable", 20, "east", "prop sheet"); add("D4", "D", "Lily pads and water props", 6, (1.3, 1.0), "reusable", 3, "east", "prop sheet"); add("D5", "D", "Splash, foam, mist sheet", 12, (1.5, 1.2), "reusable", 8, "east", "vfx sheet")
add("D6", "D", "Arched footbridge (BLD-15)", 2, td("BLD-15"), "unique", 1, "east", "structure", "base + rail overhead"); add("D7", "D", "Wooden dock (BLD-14)", 1, td("BLD-14"), "unique", 1, "east", "structure")
add("E1", "E", "Cobble paving kit: 3 painted plain variants + 47-case edge set (procedural)", 50, (1, 1), "reusable", 900, "first", "tileset"); add("E2", "E", "Dirt path kit (3 variants + 47-case edge set)", 50, (1, 1), "reusable", 300, "first", "tileset")
add("E3", "E", "Grass, ground variation and transitions", 16, (1, 1), "reusable", 1200, "first", "tileset"); add("E4", "E", "Stone retaining wall kit (face, ends, corners, top cap, mossy variants)", 24, (1, 1.5), "reusable", 11, "first", "tileset"); add("E5", "E", "Stair kit (straight flight, side walls, landings)", 10, (2, 2.5), "reusable", 8, "first", "tileset"); add("E6", "E", "Terrace and cliff rock face + earth edge kit", 16, (1, 1.5), "reusable", 20, "first", "tileset")
add("F1", "F", "Tree sheets: 8 broadleaf variants", 8, avg("TRE"), "reusable", 26, "first", "vegetation"); add("F2", "F", "Blossom tree variants (pink)", 2, (4.0, 3.8), "reusable", 3, "first", "vegetation")
add("F3", "F", "Shrubs and hedge masses: 12 variants", 12, avg("SHR"), "reusable", 12, "first", "vegetation"); add("F4", "F", "Flowers and ground cover: 12 variants", 12, avg("FLW"), "reusable", 12, "first", "vegetation"); add("F5", "F", "Rocks and boulders: 8 variants", 8, avg("ROK"), "reusable", 20, "first", "prop sheet"); add("F6", "F", "Forest edge and dark canopy backdrop strips", 6, (6, 3), "reusable", 14, "first", "vegetation")
add("G1", "G", "Lamp post: APPROVED FRONT-FACING dt_lamp, 3 light states by zero-credit recolour (p0_lamp_post REJECTED, DO NOT USE)", 5, avg("LMP"), "reusable", 6, "first", "furniture"); add("G2", "G", "Benches (2) and wooden fence kit (post, rail, corner, end)", 9, (2.0, 1.0), "reusable", 16, "first", "furniture"); add("G3", "G", "Planters, flower boxes, hedge boxes, plaza island curbs", 14, avg("PLT"), "reusable", 18, "first", "furniture")
add("G4", "G", "Cafe set: tables, chairs, umbrellas, drinks", 8, (2.2, 2.4), "reusable", 4, "west", "furniture"); add("G5", "G", "Market and stall props: crates, produce, barrel, bicycle, notice pin-ups", 10, (1.4, 1.2), "reusable", 8, "west", "furniture"); add("G6", "G", "Signs and wayfinding boards", 6, (1.3, 1.0), "reusable", 6, "first", "furniture"); add("G7", "G", "Small set dressing: pots, monument torches, lanterns", 10, (0.8, 1.2), "reusable", 10, "first", "furniture")
add("H1", "H", "Ambient characters (9 placeholders given roles by DES), idle sheets", 9*4, (1.9*0.8, 1.9), "unique", 9, "first", "character", "OPTIONAL: depends on DES giving the 9 placeholders a role and on a director decision for the NPC sprite approach")
for a in A: a["raw_mb"] = round(a["sprites"]*a["w_t"]*128*a["h_t"]*128*4/1e6, 2)
BASE = dict(A=5, B=14, C=6, D=9, E=8, F=8, G=8, H=9)
PH = {"A": "Tamer Center hero (style gate)", "B": "Buildings and shared building modules", "C": "Landmarks, medallion, waterfalls", "D": "Water, shoreline, bridge, dock", "E": "Terrain kits", "F": "Vegetation, rocks, flowers", "G": "Street furniture and set dressing", "H": "Ambient characters (optional)"}
rows_b = []
for k, b in BASE.items():
    ex = math.ceil(b*1.3); co = max(1, math.ceil(0.2*b)); raw = round(sum(a["raw_mb"] for a in A if a["phase"] == k), 1)
    rows_b.append(dict(phase=k, name=PH[k], base=b, expected=ex, contingency=co, hard_cap=ex+co, assets=len([a for a in A if a["phase"] == k]), sprites=sum(a["sprites"] for a in A if a["phase"] == k), raw_mb=raw, png_low=round(raw*.25, 1), png_mid=round(raw*.35, 1), png_high=round(raw*.45, 1)))
TOT = {k: sum(r[k] for r in rows_b) for k in ("base", "expected", "contingency", "hard_cap", "assets", "sprites", "raw_mb", "png_low", "png_mid", "png_high")}
for k in ("raw_mb", "png_low", "png_mid", "png_high"): TOT[k] = round(TOT[k], 1)
GRP = {}
for a in A: GRP[a["group"]] = GRP.get(a["group"], 0)+a["raw_mb"]
GRP = {k: dict(raw_mb=round(v, 1), png_mid=round(v*.35, 1)) for k, v in GRP.items()}
json.dump(dict(assets=A, phases=rows_b, total=TOT, groups=GRP, zone_shares=ZS, pacing=PACING, cover_rects=len(COV)), open(D+"town_v2_production.json", "w"), indent=1)
with open(D+"town_v2_assets.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(list(A[0].keys())); [w.writerow(list(a.values())) for a in A]
if __name__ == "__main__":
    print(ZS, len(COV)); print(json.dumps(PACING)); print(TOT); print(GRP)
    for r in rows_b: print(r)
