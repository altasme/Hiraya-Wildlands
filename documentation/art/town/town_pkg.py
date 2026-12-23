"""TOWN DESIGN PACKAGE v2 core (H-ART-0165): element registry -> tile coordinates, collision, walkable surface, doors, sorting origins, camera visibility, placement manifest (the machine-readable G2 package ENG asked for).
Scale and anchor as in ref_translation (30 px per tile, Tamer Center door base pinned to the DES entrance (46,50)). ART PROPOSAL; reads the DES map read-only; writes only under documentation/art/."""
import os, sys, json, math, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE+"/../masterplan")
from collections import deque
import numpy as np
import ref_registry as RR, ref_translation as R
S = R.S; W, H = 96, 70
FX0, FX1, FY0, FY1 = 17, 72, 37, 68
pm, wm = pickle.load(open(os.path.join(HERE, "data", "water_path_masks.pkl"), "rb"))
def tb(box): a = R.to_tile(box[0], box[1]); c = R.to_tile(box[2], box[3]); return (a[0], a[1], c[0], c[1])
E_ = RR.entries()
for e in E_: e["tile_box"] = [round(v, 2) for v in tb(e["box"])]; e["base_tile_y"] = round(R.to_tile(0, e["base"])[1], 2); e["cx_tile"] = round((e["tile_box"][0]+e["tile_box"][2])/2, 2)
# v2.1 (H-ART-0169): DES finding D2-D4 accepted; ambient NPC tiles as in DES's revised map (documentation/design/world/town_v2). Originals kept in "orig_tile".
NPC_TILES = {"NPC-05": (60, 54), "NPC-06": (33, 60), "NPC-09": (63, 62)}   # blocked tiles (DES numbering in verify_town_v2.py); the other six keep ART tiles
for e in E_:
    if e["id"] in NPC_TILES:
        tx, ty = NPC_TILES[e["id"]]; e["orig_tile"] = [math.floor(e["cx_tile"]), math.floor(e["base_tile_y"]-0.01)]
        cx, by = R.to_px(tx+0.5, ty+1.0); e["box"] = [round(cx-18), round(by-55), round(cx+18), round(by)]; e["base"] = round(by)
        e["tile_box"] = [round(v, 2) for v in tb(e["box"])]; e["base_tile_y"] = round(R.to_tile(0, e["base"])[1], 2); e["cx_tile"] = round((e["tile_box"][0]+e["tile_box"][2])/2, 2)
BYCAT = {}
for e in E_: BYCAT.setdefault(e["cat"], []).append(e)
rows = [list(r) for r in R.ROWS[:63]] + [list(R.ROWS[62]) for _ in range(6)] + [list("#"*96)]
def ctr_in(tx, ty, r): return r[0] <= tx+0.5 < r[2] and r[1] <= ty+0.5 < r[3]
def pxc(tx, ty): return R.to_px(tx+0.5, ty+0.5)
def in_box(p, b): return b[0] <= p[0] < b[2] and b[1] <= p[1] < b[3]
LAB = {}
def build():
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1): rows[ty][tx] = "T"
    for ty in range(33, 37):
        for tx in range(40, 60): rows[ty][tx] = "T"
    surf = [e["box"] for e in E_ if e["cat"] in ("PAV", "PTH")]
    # a stair flight is a connector between two levels: its walkable run reaches 20 px (0.67 tile) past each end onto the landing paving
    surf += [(e["box"][0], e["box"][1]-20, e["box"][2], e["box"][3]+20) for e in E_ if e["cat"] == "STR"]
    extra = [(1130, 100, 1345, 190), (1400, 765, 1575, 830), (1340, 500, 1540, 600), (1530, 560, 1620, 700), (1470, 690, 1545, 790), (1540, 780, 1672, 835), (1130, 770, 1400, 830), (820, 740, 960, 960), (545, 270, 670, 400), (110, 110, 330, 190)]
    surf += extra
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1):
            if any(in_box(pxc(tx, ty), b) for b in surf): rows[ty][tx] = "."
    for (tx, ty), v in wm.items():
        if FX0 <= tx <= FX1 and FY0 <= ty <= FY1 and v > 0.5 and tx >= 58: rows[ty][tx] = "~"
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1):
            p = pxc(tx, ty)
            if any(in_box(p, b) for b in [(1530, 560, 1620, 700), (1470, 690, 1545, 790), (1540, 780, 1672, 835), (1400, 765, 1575, 830)]): rows[ty][tx] = "."
    for ty in (54, 55, 56):
        for tx in range(62, 67): rows[ty][tx] = "B"
    for ty in range(57, 64):
        for tx in (67, 68): rows[ty][tx] = "."
    stairs = [(e["box"][0], e["box"][1]-20, e["box"][2], e["box"][3]+20) for e in BYCAT["STR"]]
    def block(e, rect=None, ch="T", keep_stairs=True):
        r = rect or tb(e["box"])
        for ty in range(FY0, FY1+1):
            for tx in range(FX0, FX1+1):
                if ctr_in(tx, ty, r) and rows[ty][tx] not in "B":
                    if keep_stairs and any(in_box(pxc(tx, ty), s) for s in stairs): continue
                    rows[ty][tx] = ch; LAB[(tx, ty)] = e["id"]
    def foot(e, depth):
        b = tb(e["box"]); by = R.to_tile(0, e["base"])[1]; return (b[0], max(b[1], by-depth), b[2], by)
    for e in BYCAT["BLD"]:
        if "dock" in e["name"].lower() or "bridge" in e["name"].lower(): continue
        # ground footprint = lower part of the painted mass; roofs and upper storeys overhang walkable ground (overhead layer)
        # the whole painted mass is blocked except a 0.5-tile roof overhang band (drawn in the overhead pass); no walkable tile is left hidden behind a facade
        b = tb(e["box"]); rect = (b[0], b[1]+0.5, b[2], R.to_tile(0, e["base"])[1])
        block(e, rect, ch="C" if "Tamer Center" in e["name"] else "T")
    for e in BYCAT["WAL"] + BYCAT["ISL"] + BYCAT["ROK"]: block(e)
    for e in BYCAT["FEN"] + BYCAT["PLT"] + BYCAT["SHR"]: block(e, foot(e, 1.0))
    for e in BYCAT["PRP"]:
        if "torch" in e["name"]: continue
        block(e)
    for e in BYCAT["LMP"] + BYCAT["BEN"] + BYCAT["NPC"]:
        b = tb(e["box"]); by = R.to_tile(0, e["base"])[1]
        if e["cat"] == "NPC": rect = (b[0]+0.3, by-1, b[2]-0.3, by)
        elif e["cat"] == "LMP": c = (b[0]+b[2])/2; rect = (c-0.5, by-1, c+0.5, by)
        else: rect = (b[0], by-1, b[2], by)
        block(e, rect)
    mon = BYCAT["LMK"][0]; cx, cy = R.to_tile(222, 125)
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1):
            if (tx+0.5-cx)**2+(ty+0.5-cy)**2 < 1.8**2: rows[ty][tx] = "T"; LAB[(tx, ty)] = mon["id"]
    arch = BYCAT["LMK"][1]
    for pxx in ((780, 805), (960, 990)):
        for ty in range(FY0, FY1+1):
            for tx in range(FX0, FX1+1):
                if ctr_in(tx, ty, tb((pxx[0], 820, pxx[1], 862))): rows[ty][tx] = "T"; LAB[(tx, ty)] = arch["id"]
    block(BYCAT["LMK"][2])
    for ty in range(33, 41):
        for tx in (47, 48, 49): rows[ty][tx] = "="
    for ty in (44, 45, 46):
        for tx in range(16, 26):
            if rows[ty][tx] not in "T~C" or tx < 17: rows[ty][tx] = "=" if tx < 17 else "."
    for ty in (55, 56):
        for tx in range(60, 73):
            if rows[ty][tx] not in "B": rows[ty][tx] = "."
    for ty in (55, 56):
        for tx in range(73, 76): rows[ty][tx] = "="
    for ty in range(46, 57):
        for tx in (74, 75): rows[ty][tx] = "="
    for ty in range(37, 44):
        for tx in range(60, 80):
            if rows[ty][tx] == "~" and not (73 <= tx <= 77): rows[ty][tx] = "T" if tx <= 72 else "r"
        for tx in range(73, 78): rows[ty][tx] = "~"
    for ty in range(44, 69):
        if rows[ty][73] == "~": rows[ty][73] = "r"
    for tx in range(17, 23): rows[46][tx] = "="      # v2.1: west lane (DES D1), 6 tiles, ART paints a lane or stair landing here
    for (nx, ny) in [(55, 41), (43, 51), (50, 54), (37, 60), (60, 54), (33, 60), (63, 62)]:
        if rows[ny][nx] == ".": rows[ny][nx] = "T"      # v2.2: ambient NPC tiles blocked in the tile letters, same convention as DES canonical map (D-DES-078)
    rows[51][48] = "S"; rows[50][46] = "."; rows[50][45] = "e"; rows[51][28] = "s"   # v2.2: entrance moved to (45,50), DES layout v2 09f6844 (AD-19)
build()
BLOCK = set("#T~C")
def door_forecourts():
    """Every building door needs a walkable tile in front of it. Where the heuristic footprint of a planter, fence or hedge covers that tile, open a 1 x 2 tile gap (the reference shows gaps at every door). Logged."""
    import math, buildings_spec as BS
    for bid, sp in BS.B.items():
        px, py = sp["door"]; tx, ty = R.to_tile(px, py); tx = math.floor(tx); ty0 = math.floor(ty)
        if bid in ("BLD-14", "BLD-15"): continue
        opened = 0
        for yy in (ty0, ty0+1):
            if rows[yy][tx] == "T": rows[yy][tx] = "."; opened += 1
        DOORS.add((tx, ty0)); DOORS.add((tx, ty0+1))
        if opened: FIXES.append(("door gap", bid, tx, ty0, opened))
FIXES = []; DOORS = set()
door_forecourts()
LINKS = [(1130, 100, 1345, 190)]
def walk(x, y): return 0 <= x < W and 0 <= y < H and rows[y][x] not in BLOCK
def bfs(src):
    d = {src: 0}; q = deque([src])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x+dx, y+dy)
            if n not in d and walk(*n): d[n] = d[(x, y)]+1; q.append(n)
    return d
def clusters(U):
    U = set(U); seen = set(); out = []
    for t in sorted(U):
        if t in seen: continue
        q = [t]; seen.add(t); c = [t]
        while q:
            x, y = q.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x+d[0], y+d[1])
                if n in U and n not in seen: seen.add(n); q.append(n); c.append(n)
        out.append(c)
    return out
# logged so the package states exactly what was sealed or linked beyond the reference-read floor
def repair():
    for _ in range(6):
        dist = bfs((48, 51))
        un = [(x, y) for y in range(FY0, FY1+1) for x in range(FX0, FX1+1) if walk(x, y) and (x, y) not in dist]
        if not un: return
        for c in clusters(un):
            if len(c) < 10 and not (set(c) & DOORS):
                for x, y in c: rows[y][x] = "T"
                FIXES.append(("sealed", len(c), min(a for a, b in c), min(b for a, b in c)))
            else:
                # link: shortest run of blocked non-water tiles to the reachable set (breadth first through blocked tiles)
                cs = set(c); q = deque([(t, [t]) for t in c]); seen = set(c); done = False
                while q and not done:
                    (x, y), path = q.popleft()
                    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        n = (x+d[0], y+d[1])
                        if n in seen or not (FX0 <= n[0] <= FX1 and FY0 <= n[1] <= FY1): continue
                        seen.add(n)
                        if n in dist:
                            for px, py in path[1:]:
                                if rows[py][px] in "T": rows[py][px] = "."
                            FIXES.append(("linked", len(c), min(a for a, b in c), min(b for a, b in c), len(path)-1)); done = True; break
                        if rows[n[1]][n[0]] in "TfrB.=": q.append((n, path+[n]))
repair()
DIST = bfs((48, 51))
UNREACH = [(x, y) for y in range(FY0, FY1+1) for x in range(FX0, FX1+1) if walk(x, y) and (x, y) not in DIST]
if __name__ == "__main__":
    print(len(E_), "elements; walkable frame", sum(1 for y in range(FY0, FY1+1) for x in range(FX0, FX1+1) if walk(x, y)), "unreachable", len(UNREACH))
    for y in range(36, 70): print(f"{y:2d}", "".join(rows[y][12:80]))
