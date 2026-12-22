#!/usr/bin/env python3
"""DES: deterministic tile-level layout for region_ph_01 (PROPOSED, D-DES-063). Standard library only.
Writes region_ph_01_tilemap_v1.txt (96x64 ASCII), region_ph_01_tilemap_v1.json (rect lists) and prints the verification.
Run: python3 -B -I gen_tilemap.py <out_dir>   Legend in the .txt header and in ../tilemap_README.md. y grows southward."""
import json, math, random, sys, collections
W, H = 96, 64
g = [["#"] * W for _ in range(H)]
def fill(x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H: g[y][x] = ch
# --- ground by zone (walkable); map edge stays rock
fill(10, 24, 39, 62, "f")                  # forest rect (x10-39, y24-63); y63 is the edge wall
fill(60, 24, 87, 59, "r")                  # river rect
fill(40, 24, 59, 62, ".")                  # central spine: corridor, hub, east strip, south ground
fill(60, 60, 87, 62, ".")                  # open ground south of the river rect (water runs through it)
fill(40, 46, 55, 58, ".")                  # hub (no encounters)
# --- cave floor (rock elsewhere)
fill(45, 18, 50, 23, "c"); fill(40, 12, 55, 20, "c"); fill(44, 8, 51, 12, "c"); fill(38, 1, 58, 11, "c")
fill(34, 14, 40, 16, "c"); fill(56, 14, 61, 16, "c")
# gate row: walls x33-44 and x51-62 rock, gate x45-50
fill(33, 24, 44, 24, "#"); fill(51, 24, 62, 24, "#"); fill(45, 24, 50, 24, "G")   # walls (data/regions blocked) overwrite habitat ground at y24
# --- river: water band 7 wide, centre line (70,24)->(69,45)->(66,59)->(65,62), bend +-1.5
pts = [(24, 70.0), (45, 69.0), (59, 66.0), (62, 65.0)]
def cx(y):
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        if y0 <= y <= y1: base = x0 + (x1 - x0) * (y - y0) / (y1 - y0); break
    bump = 1.5 * math.sin((y - 24) / 38.0 * math.pi * 2) * (1 - abs(y - 45) / 21.0 if abs(y - 45) < 21 else 0)
    return base + bump
water = set()
for y in range(24, 63):
    c = int(round(cx(y))) if y != 45 else 69
    for x in range(c - 3, c + 4): water.add((x, y)); g[y][x] = "~"
for x in range(66, 73):
    for y in (44, 45, 46): g[y][x] = "B"       # footbridge 7x3
# lake 10x8
fill(76, 28, 85, 35, "~")
# --- hub landmark tiles
fill(44, 47, 47, 49, "C")                  # Tamer Center footprint (blocked)
g[50][46] = "e"                            # entrance
g[51][48] = "S"                            # spawn
# --- roads (3 wide, '=' on ground)
def road(poly):
    for (xa, ya), (xb, yb) in zip(poly, poly[1:]):
        n = max(abs(xb - xa), abs(yb - ya)) * 2
        for i in range(n + 1):
            x = round(xa + (xb - xa) * i / n); y = round(ya + (yb - ya) * i / n)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if g[y + dy][x + dx] in ".fr": g[y + dy][x + dx] = "="
road([(40, 52), (28, 51), (14, 44)]); road([(55, 50), (65, 45)]); road([(73, 45), (84, 40)]); road([(48, 46), (48, 25)])
# west-road mouth through the forest edge tree line is open by construction (nothing placed there)
# --- NPCs, POIs, signposts
g[51][28] = "s"; g[45][70] = "a"; g[30][52] = "p"; g[26][47] = "W"; g[40][86] = "E"; g[3][48] = "H"
for (x, y) in ((38, 51), (57, 50), (48, 44)): g[y][x] = "i"
# --- obstacles: seeded clusters, only on forest/river ground, never on roads, never within 1 tile of a road/landmark
rnd = random.Random(20261222)
protect = set()
for y in range(H):
    for x in range(W):
        if g[y][x] in "=sapWEHiSCe": 
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): protect.add((x + dx, y + dy))
for x in range(24, 33):
    for y in range(48, 55): protect.add((x, y))                      # Scout clearing
for (x0, y0) in ((13, 29), (13, 55)):                                # two further 5x5 clearings, west half
    for x in range(x0, x0 + 5):
        for y in range(y0, y0 + 5): protect.add((x, y))
for x in range(36, 40):                                             # soft tree line at the hub edge, gaps at the roads
    for y in range(24, 63):
        if (x, y) not in protect and abs(y - 51) > 2 and not (30 <= y <= 32) and rnd.random() < 0.55: g[y][x] = "T"
def cluster(zone, n, x0, y0, x1, y1, maxshare):
    placed = 0; tries = 0
    while placed < n and tries < 4000:
        tries += 1
        w = rnd.randint(2, 4); h = rnd.randint(2, 4)
        x = rnd.randint(x0, x1 - w); y = rnd.randint(y0, y1 - h)
        cells = [(x + i, y + j) for i in range(w) for j in range(h)]
        if any((c in protect) or g[c[1]][c[0]] != zone for c in cells): continue
        for (a, b) in cells: g[b][a] = "T"
        placed += 1
cluster("f", 28, 10, 24, 39, 62, 0); cluster("r", 9, 60, 24, 87, 59, 0)
# ---------- seal unreachable ground pockets (they become obstacles so every walkable forest/river tile is connected)
def _reach_all(start):
    seen = {start}; q = collections.deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < W and 0 <= b < H and (a, b) not in seen and (g[b][a] in ".frc=SesapWEHiBG" ):
                seen.add((a, b)); q.append((a, b))
    return seen
_all = _reach_all((48, 51))
for y in range(H):
    for x in range(W):
        if g[y][x] in "fr" and (x, y) not in _all: g[y][x] = "T"
# ---------- verification
def rect_count(x0, y0, x1, y1, pred): return sum(1 for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if pred(g[y][x]))
walk = lambda c: c in ".frc=SesapWEHiB"            # gate G is walkable only when open
def reach(start, open_gate=False, no_bridge=False):
    ok = lambda c: walk(c) or (open_gate and c == "G")
    seen = {start}; q = collections.deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < W and 0 <= b < H and (a, b) not in seen:
                c = g[b][a]
                if no_bridge and c == "B": continue
                if ok(c): seen.add((a, b)); q.append((a, b))
    return seen
sp = (48, 51); R = {}
full = reach(sp, True); nob = reach(sp, True, True); closed = reach(sp, False)
R["forest_walkable_pct"] = round(100 * rect_count(10, 24, 39, 62, walk) / (30 * 39), 1)       # y24-62 (y63 is the edge)
R["river_walkable_pct_rect"] = round(100 * rect_count(60, 24, 87, 59, walk) / (28 * 36), 1)
R["all_forest_walkable_connected"] = all((x, y) in full for y in range(24, 63) for x in range(10, 40) if walk(g[y][x]))
R["npc_poi_reachable"] = {n: (p in full) for n, p in {"scout": (28, 51), "angler": (70, 45), "prospector": (52, 30), "warden": (47, 26), "eel_pool": (86, 40), "hollow": (48, 3)}.items()}
R["east_bank_reachable_without_bridge"] = (86, 40) in nob
R["hollow_reachable_with_gate_closed"] = (48, 3) in closed
R["cave_floor_walkable_pct_of_rect"] = round(100 * rect_count(33, 0, 62, 23, walk) / (30 * 24), 1)
R["water_tiles"] = sum(row.count("~") for row in g)
R["bridge_tiles"] = sum(row.count("B") + row.count("a") for row in g if True) - sum(1 for y in range(H) for x in range(W) if g[y][x]=="a" and not (66<=x<=72 and 44<=y<=46))  # 7x3 = 21
R["no_obstacle_adjacent_to_road"] = not any(g[y+dy][x+dx] == "T" for y in range(1,H-1) for x in range(1,W-1) if g[y][x] == "=" for dx in (-1,0,1) for dy in (-1,0,1))
R["west_road_clear_to_14_44"] = (14, 44) in full
# encounter eligibility counts: walkable tile inside a habitat rect, not hub, not bridge
elig = collections.Counter()
for y in range(H):
    for x in range(W):
        if not walk(g[y][x]) or g[y][x] == "B" or (40 <= x <= 55 and 46 <= y <= 58): continue
        if 10 <= x <= 39 and 24 <= y <= 63: elig["hab_dense_forest"] += 1
        elif 60 <= x <= 87 and 24 <= y <= 59: elig["hab_river_lake"] += 1
        elif 33 <= x <= 62 and 0 <= y <= 23: elig["hab_cave"] += 1
R["encounter_eligible_tiles"] = dict(elig)
out = sys.argv[1] if len(sys.argv) > 1 else "."
legend = "# Legend: # rock/cliff/wall  T tree or boulder cluster (blocked)  ~ water (blocked)  B footbridge  f forest ground  r river-zone ground  . neutral ground (hub, corridor, spine)  c cave floor  = road (3 wide)  G Cave Gate (blocked until flag_ph_warden_defeated)  C Tamer Center footprint (blocked)  e entrance (46,50)  S spawn (48,51)  s Scout (28,51)  a Angler (70,45)  p Prospector (52,30)  W Warden (47,26)  E Eel Pool (86,40)  H Glimmer Hollow (48,3)  i signpost marker (optional)\n# 96 columns x 64 rows; first row is y=0 (north); first column is x=0. PROPOSED (D-DES-063).\n"
open(out + "/region_ph_01_tilemap_v1.txt", "w").write(legend + "\n".join("".join(r) for r in g) + "\n")
def rects(chars):
    rs = []; open_ = {}
    for y in range(H):
        runs = []; x = 0
        while x < W:
            if g[y][x] in chars:
                s = x
                while x < W and g[y][x] in chars: x += 1
                runs.append((s, x - 1))
            else: x += 1
        new = {}
        for (a, b) in runs:
            if (a, b) in open_: new[(a, b)] = open_[(a, b)]
            else: new[(a, b)] = y
        for k, y0 in open_.items():
            if k not in new: rs.append([k[0], y0, k[1] - k[0] + 1, y - y0])
        open_ = new
    for k, y0 in open_.items(): rs.append([k[0], y0, k[1] - k[0] + 1, H - y0])
    return rs
J = {"comment": "PROPOSED tile-level layout, region_ph_01 (D-DES-063). Rect format [x, y, w, h] as in data/regions. Derived from region_ph_01_tilemap_v1.txt by gen_tilemap.py; not in data/ (ENG schema). The existing habitat rects, spawn, gate and walls are unchanged.",
     "size": [W, H], "water_rects": rects("~"), "obstacle_rects": rects("T"), "rock_rects": rects("#"), "bridge_rect": [66, 44, 7, 3], "tamer_center_footprint": [44, 47, 4, 3]}
json.dump(J, open(out + "/region_ph_01_tilemap_v1.json", "w"))
print(json.dumps(R, indent=1)); print({k: len(v) for k, v in J.items() if isinstance(v, list) and v and isinstance(v[0], list)})
