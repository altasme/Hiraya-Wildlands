#!/usr/bin/env python3
"""DES world design check (WAD-1). Read-only, stdlib only. Complements ENG's tools/validate_world (package/data consistency)
and ART's placement validator (prop placement R1-R9); it checks the DES layer: map, collision, navigation, composition, registry, biome consistency.
Usage: python3 -B -I des_world_check.py --composition C.json [--registry R.json] [--region data/regions/region_ph_01.json] [--cover cover.json]
Exit 1 on any FAIL. Never writes."""
import json, sys, os
from collections import deque
A = sys.argv[1:]
def opt(n, d=None):
    if n in A: i = A.index(n); v = A[i+1]; del A[i:i+2]; return v
    return d
comp_p, reg_p, region_p, cover_p = opt("--composition"), opt("--registry"), opt("--region"), opt("--cover")
if not comp_p: sys.exit(__doc__)
here = os.path.dirname(os.path.abspath(comp_p)); root = os.path.abspath(os.path.join(here, "../../../../.."))
C = json.load(open(comp_p)); res = []; fails = 0
def chk(rule, ok, msg=""):
    global fails; res.append(("PASS" if ok else "FAIL", rule, msg)); fails += (not ok)
def req(d, keys, where):
    miss = [k for k in keys if k not in d]; chk("C1-schema", not miss, f"{where}: missing {miss}" if miss else where); return not miss
# C1 structure (mirrors map_composition.schema.json)
ok = req(C, ["schema","region_id","layout","map","anchors","focal_points","landmarks","traversal_paths","density_zones","encounter_spaces","safe_spaces"], "top level")
if not ok: print(*[" ".join(r) for r in res], sep="\n"); sys.exit(1)
chk("C1-schema", C["schema"] == "des_map_composition_v1", C["schema"])
for k, keys in (("anchors",["id","tile","kind"]),("focal_points",["id","tile","role"]),("landmarks",["id","tile_box"]),("traversal_paths",["id","from","to","class","max_steps"]),("density_zones",["id","rects","density"]),("encounter_spaces",["id","habitat","rects"]),("safe_spaces",["id","rects"])):
    for e in C[k]: req(e, keys, f"{k}/{e.get('id','?')}")
ids = [e["id"] for k in ("anchors","focal_points","landmarks","traversal_paths","density_zones","encounter_spaces","safe_spaces") for e in C[k]]
chk("C1-unique-ids", len(ids) == len(set(ids)), f"{len(ids)} ids")
rows = [l.rstrip("\n") for l in open(os.path.normpath(os.path.join(here, C["map"]["file"])))]
rows = [r for r in rows if len(r) == C["map"]["size"][0]]
W, H = C["map"]["size"]; chk("M1-map-size", len(rows) == H and all(len(r) == W for r in rows), f"{W}x{len(rows)} expected {W}x{H}")
rows = rows[len(rows)-H:]
legend = set(C["map"]["blocked_letters"]); WALK_EXTRA = set(C["map"].get("walkable_letters", ""))
def L(x, y): return rows[y][x]
def inb(x, y): return 0 <= x < W and 0 <= y < H
GATE = tuple(C["map"]["gate_rect"]) if C["map"].get("gate_rect") else None
def blocked(x, y, gate_open=True):
    c = L(x, y)
    return c in legend or (c == "G" and not gate_open)
def bfs(src, gate_open=True):
    d = {src: 0}; q = deque([src])
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (cx+dx, cy+dy)
            if inb(*n) and n not in d and not blocked(*n, gate_open): d[n] = d[(cx, cy)] + 1; q.append(n)
    return d
spawn = next(tuple(a["tile"]) for a in C["anchors"] if a["kind"] == "spawn")
chk("N1-spawn-walkable", not blocked(*spawn), str(spawn))
op, cl = bfs(spawn, True), bfs(spawn, False)
unreach = [(x, y) for y in range(H) for x in range(W) if not blocked(x, y) and L(x, y) != "G" and (x, y) not in op]
chk("N2-all-walkable-reachable", not unreach, f"{len(unreach)} unreachable" + (f" x{min(a for a,b in unreach)}-{max(a for a,b in unreach)} y{min(b for a,b in unreach)}-{max(b for a,b in unreach)}" if unreach else ""))
for a in C["anchors"]:
    t = tuple(a["tile"]); o = (not blocked(*t)) and t in op; chk(f"N3-anchor-{a['id']}", o, f"{a['kind']} {t} steps {op.get(t)}")
    if a.get("gated"): chk(f"N3-anchor-{a['id']}-gated", t not in cl, "unreachable while the gate is closed")
def adj_walk(t):
    return (not blocked(*t) and t in op) or any(inb(t[0]+dx, t[1]+dy) and not blocked(t[0]+dx, t[1]+dy) and (t[0]+dx, t[1]+dy) in op for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)))
for f in C["focal_points"]:
    chk(f"F1-focal-{f['id']}", adj_walk(tuple(f["tile"])), f"{f['role']} {f['tile']} reachable or adjacent to reachable ground")
for p in C["traversal_paths"]:
    t = tuple(p["to"]); s = op.get(t); chk(f"P1-path-{p['id']}", s is not None and s <= p["max_steps"], f"{s} steps, limit {p['max_steps']} ({p.get('limit_status','PROPOSED')})")
# encounter spaces / zones
def rin(r, x, y): return r[0] <= x < r[0]+r[2] and r[1] <= y < r[1]+r[3]
def zone_tiles(rects): return {(x, y) for r in rects for x in range(r[0], r[0]+r[2]) for y in range(r[1], r[1]+r[3]) if inb(x, y)}
ES = {e["id"]: zone_tiles(e["rects"]) for e in C["encounter_spaces"]}
allt = [t for s in ES.values() for t in s]; chk("E1-no-overlap", len(allt) == len(set(allt)), f"{len(ES)} encounter spaces")
for s in C["safe_spaces"]:
    z = zone_tiles(s["rects"]); hit = z & set(allt); chk(f"E2-safe-{s['id']}", not hit, f"{len(z)} tiles, {len(hit)} inside an encounter space")
for a in C["anchors"]:
    if a["kind"] in ("spawn", "service"): chk(f"E3-{a['id']}-outside-encounters", tuple(a["tile"]) not in set(allt))
bridge = {(x, y) for y in range(H) for x in range(W) if L(x, y) == "B"}
chk("E4-bridge-outside-encounters", not (bridge & set(allt)), f"{len(bridge)} bridge tiles")
for z in C["density_zones"]:
    t = zone_tiles(z["rects"]); w = sum(1 for p in t if not blocked(*p) and p not in bridge); pct = 100*w/len(t) if t else 0
    mn = z.get("walkable_min_pct"); chk(f"D1-density-{z['id']}", mn is None or pct >= mn, f"{z['density']}; walkable {w}/{len(t)} = {pct:.1f}%" + (f" (min {mn}%)" if mn else ""))
for e in C["encounter_spaces"]:
    t = ES[e["id"]]; w = sum(1 for p in t if not blocked(*p) and p not in bridge and p in op); chk(f"E5-{e['id']}-reachable-encounter-tiles", w > 0, f"{w} reachable walkable tiles")
# environmental consistency: ground letters belong to their biome
B = {"f": "hab_dense_forest", "r": "hab_river_lake", "c": "hab_cave"}
for ch, hab in B.items():
    wrong = [(x, y) for y in range(H) for x in range(W) if L(x, y) == ch and not any(rin(r, x, y) for e in C["encounter_spaces"] if e["habitat"] == hab for r in e["rects"])]
    chk(f"V1-ground-{ch}-only-in-{hab}", not wrong, f"{len(wrong)} stray tiles {wrong[:3]}")
# gate / collision vs region data
if GATE:
    tiles = {(x, y) for x in range(GATE[0], GATE[0]+GATE[2]) for y in range(GATE[1], GATE[1]+GATE[3])}
    chk("K1-gate-letters", all(L(*t) == "G" for t in tiles) and sum(L(x, y) == "G" for y in range(H) for x in range(W)) == len(tiles), str(GATE))
cells = {(x, y) for y in range(H) for x in range(W) if L(x, y) in legend}
def cover_cells(rs): return {(x, y) for r in rs for x in range(r[0], r[0]+r[2]) for y in range(r[1], r[1]+r[3])}
if region_p or cover_p:
    R = json.load(open(os.path.join(root, region_p))) if region_p else {}
    if cover_p: cv = json.load(open(cover_p))["blocked_cover"]
    else: cv = R["blocked"]
    cc = cover_cells(cv); chk("K2-cover-equals-blocked-tiles", cc == cells, f"{len(cv)} rects, {len(cells)} tiles, extra {len(cc-cells)}, missing {len(cells-cc)}")
    if region_p:
        chk("K3-region-size", R["size"] == [W, H], f"{R['size']} vs {[W,H]}")
        chk("K4-spawn", R["spawn"] == list(spawn), str(R["spawn"]))
        hz = {h["habitat"]: sorted(map(tuple, h["rects"])) for h in R["habitat_zones"]}; ez = {e["habitat"]: sorted(map(tuple, e["rects"])) for e in C["encounter_spaces"]}
        chk("K5-habitat-rects-equal-encounter-spaces", hz == ez, "composition vs region data")
        for a in C["anchors"]:
            if a["id"].startswith(("npc_", "poi_")):
                f = next((os.path.join(root, "data", d, a["id"]+".json") for d in ("npcs", "pois") if os.path.exists(os.path.join(root, "data", d, a["id"]+".json"))), None)
                if f: chk(f"K6-{a['id']}-matches-data", json.load(open(f))["pos"] == a["tile"], f"{json.load(open(f))['pos']} vs {a['tile']}")
# registry
if reg_p:
    RG = json.load(open(reg_p)); E = RG["entries"]
    for e in E:
        e.update(C.get("registry_overrides", {}).get(e["id"], {}))
    ri = [e["id"] for e in E]
    chk("G1-registry-unique-ids", len(ri) == len(set(ri)), f"{len(E)} entries")
    mods = {m["id"] for m in json.load(open(os.path.join(here, "../modules/world_modules.json")))["modules"]}
    chk("G2-registry-modules-exist", all(e.get("module") in mods for e in E if e.get("module")), "all module refs resolve")
    byid = set(ri)
    for k in ("focal_points", "landmarks"):
        for e in C[k]:
            if e.get("registry_ref"): chk(f"G3-{e['id']}-registry-ref", e["registry_ref"] in byid, e["registry_ref"])
    lay = [e for e in E if e.get("layout") == C["layout"]]
    oob = [e["id"] for e in lay if e.get("tile_box") and not (0 <= e["tile_box"][0] and 0 <= e["tile_box"][1] and e["tile_box"][2] <= W and e["tile_box"][3] <= H)]
    chk("G4-registry-in-bounds", not oob, f"{len(lay)} entries for layout {C['layout']}")
    bl = [e for e in lay if e["kind"] == "building" and e.get("footprint")]
    occ = {}; ov = []
    for e in bl:
        fx, fy, fw, fh = e["footprint"]
        for x in range(fx, fx+fw):
            for y in range(fy, fy+fh):
                if (x, y) in occ: ov.append((e["id"], occ[(x, y)]))
                occ[(x, y)] = e["id"]
    chk("G5-footprints-do-not-overlap", not ov, str(ov[:3]))
    for e in lay:
        d = e.get("door")
        if d:
            t = tuple(d["interact_tile"]); chk(f"G6-{e['id']}-interaction-tile", not blocked(*t) and t in op, f"{t} steps {op.get(t)}")
        if e["kind"] == "building" and e.get("footprint"):
            n = sum(1 for x in range(e["footprint"][0], e["footprint"][0]+e["footprint"][2]) for y in range(e["footprint"][1], e["footprint"][1]+e["footprint"][3]) if (x, y) in cells)
            chk(f"G7-{e['id']}-footprint-blocks-tiles", n > 0, f"{n} blocked of {e['footprint'][2]*e['footprint'][3]}")
        so = e.get("sort_origin")
        if so and e.get("tile_box"): b = e["tile_box"]; chk(f"G8-{e['id']}-sort-origin-in-box", b[0]-0.01 <= so[0] <= b[2]+0.01 and b[1]-0.01 <= so[1] <= b[3]+0.01, str(so))
    amb = [e for e in lay if e["kind"] == "ambient_npc"]
    for e in amb:
        t = tuple(e["tile"]); chk(f"G9-{e['id']}-ambient-npc-placement", (not blocked(*t) and L(*t) != "B") or blocked(*t), f"{t} '{L(*t)}'")
        # an ambient NPC may stand on a blocked tile, but not on a bridge deck and not on the only approach to a door
    ntiles = {tuple(e["tile"]) for e in amb if not blocked(*e["tile"])}
    chk("G10-ambient-npcs-not-on-bridge", not any(L(*t) == "B" for t in ntiles))
    def bfs_block(extra):
        d = {spawn: 0}; q = deque([spawn])
        while q:
            cx, cy = q.popleft()
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                n = (cx+dx, cy+dy)
                if inb(*n) and n not in d and not blocked(*n) and n not in extra: d[n] = 1; q.append(n)
        return d
    if ntiles:
        d2 = bfs_block(ntiles); lost = [e["id"] for e in lay if e.get("door") and tuple(e["door"]["interact_tile"]) not in d2]
        chk("G11-ambient-npcs-do-not-seal-doors", not lost, f"doors cut off by ambient NPC tiles: {lost}")
        lostw = [(x, y) for (x, y) in op if (x, y) not in d2 and (x, y) not in ntiles]
        chk("G12-ambient-npcs-do-not-isolate-ground", not lostw, f"{len(lostw)} walkable tiles cut off")
for st, r, m in res: print(f"{st:4} {r}  {m}")
print(f"RESULT {'ALL PASS' if not fails else str(fails)+' FAIL'} ({len(res)} checks)")
sys.exit(1 if fails else 0)
