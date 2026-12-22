"""HIRAYA town T3 PROPOSAL (H-ART-0164): the reference blueprint recreated at approved scale on DES coordinates, with the world adapted to carry it (director: faithful, not squeezed).
ART PROPOSAL only: builds a proposed 96x70 tile map in the DES legend from ref_translation.py (reads the DES map read-only), plus the zone, anchor and road changes DES must adapt. Nothing is written to data/ or any DES file."""
import os, sys, json, math, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from collections import deque
import ref_translation as R
W, H = 96, 70
FX0, FX1, FY0, FY1 = 17, 72, 37, 68            # T3 frame, inclusive tile ranges (reference frame x16.7-72.4, y36.8-68.2)
pm, wm = pickle.load(open("/tmp/claude-0/s/831887272466/scratchpad/ref/masks.pkl", "rb"))
rows = [list(r) for r in R.ROWS[:63]] + [list(R.ROWS[62]) for _ in range(6)] + [list("#"*96)]
OBJ = {o[0]: o for o in R.O}
PX_OVR = {"R10": (1540, 685, 1635, 780)}
def painted(id_): return R.rect_tiles(PX_OVR.get(id_, OBJ[id_][3]))
def ctr_in(tx, ty, r): return r[0] <= tx+0.5 < r[2] and r[1] <= ty+0.5 < r[3]
# ---- walkable floor, px rectangles read off the reference (paths, plaza, terraces, stairs, decks) ----
FLOOR = [("plaza", 340, 395, 1130, 830), ("tc_front", 690, 395, 1075, 470), ("left_square", 50, 520, 480, 745), ("nw_path", 230, 300, 385, 525), ("tc_west_lane", 545, 270, 670, 400), ("tc_east_lane", 1060, 290, 1155, 400),
 ("to_bridge", 1130, 505, 1345, 570), ("north_loop_W", 380, 95, 570, 190), ("north_loop_M", 570, 100, 1150, 180), ("north_loop_E", 1085, 100, 1160, 300), ("shrine_path", 240, 100, 420, 190), ("shrine_garden", 110, 110, 330, 190),
 ("stairs_S1", 185, 185, 245, 300), ("left_mid", 190, 290, 250, 450), ("stairs_S6", 295, 415, 350, 475), ("stairs_S0", 450, 0, 510, 110), ("stairs_S2", 480, 185, 540, 270), ("stairs_SW", 190, 695, 250, 800), ("stairs_S4", 470, 770, 530, 850), ("stairs_SE", 1085, 775, 1145, 835),
 ("south_path", 820, 740, 960, 960), ("se_terrace", 1130, 770, 1400, 830), ("promenade", 540, 780, 1100, 880), ("dock", 1400, 765, 1570, 830), ("east_bank_down", 1530, 560, 1620, 700), ("hut_front", 1540, 780, 1672, 835), ("bank_path", 1470, 690, 1545, 790), ("east_bank", 1530, 470, 1672, 570), ("dock_path", 1290, 640, 1400, 830)]
BLOCKOBJ = [i for i in ("R01", "R05", "R09", "R10", "R11", "R12", "R13", "R14", "R15", "R16", "R17", "R18", "R19", "R20")]
PROPS = ["R21", "R22", "R23", "R24", "R25", "R26", "R27"]
USER = {}
def build():
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1): rows[ty][tx] = "T"
    for ty in range(33, 37):
        for tx in range(40, 60): rows[ty][tx] = "T"
    lab = {}
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1):
            p = R.to_px(tx+0.5, ty+0.5)
            if any(a <= p[0] < c and b <= p[1] < e for _, a, b, c, e in FLOOR): rows[ty][tx] = "."
    # water from the reference image, then bridge and dock deck
    for (tx, ty), v in wm.items():
        if FX0 <= tx <= FX1 and FY0 <= ty <= FY1 and v > 0.5 and tx >= 58: rows[ty][tx] = "~"
    for ty in range(FY0, FY1+1):
        for tx in range(58, FX1+1):
            p = R.to_px(tx+0.5, ty+0.5)
            if 1400 <= p[0] < 1570 and 765 <= p[1] < 830: rows[ty][tx] = "."          # dock deck
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1):
            p = R.to_px(tx+0.5, ty+0.5)
            if any(a <= p[0] < c and b <= p[1] < e for n, a, b, c, e in FLOOR if n in ("bank_path", "hut_front", "east_bank_down")): rows[ty][tx] = "."
    br = painted("R08")
    for ty in range(54, 57):
        for tx in range(math.floor(br[0]), math.ceil(br[2])+1):
            if rows[ty][tx] == "~": rows[ty][tx] = "B"
    # objects (painted rect blocks the tiles whose centre it covers)
    for i in BLOCKOBJ:
        r = painted(i)
        for ty in range(FY0, FY1+1):
            for tx in range(FX0, FX1+1):
                if ctr_in(tx, ty, r) and rows[ty][tx] != "B": rows[ty][tx] = "C" if i == "R01" else "T"; lab[(tx, ty)] = i
    for i in PROPS:
        a, b, c, e = painted(i); tx = int((a+c)/2); ty = int(e-0.01); rows[ty][tx] = "T"; lab[(tx, ty)] = i
    # arch pillars (passage stays open)
    a, b, c, e = painted("R03"); ty = int(e-0.01) if e < 69 else 68
    for tx in (math.floor(a)+1, math.ceil(c)-2): rows[min(ty, 68)][tx] = "T"; lab[(tx, min(ty, 68))] = "R03"
    # monument disc
    a, b, c, e = painted("R04"); cx, cy = 24.0, 40.5
    for ty in range(FY0, FY1+1):
        for tx in range(FX0, FX1+1):
            if (tx+0.5-cx)**2+(ty+0.5-cy)**2 < 1.5**2: rows[ty][tx] = "T"; lab[(tx, ty)] = "R04"
    # spine: x47-49 straight from y25 into the north loop (the old y41-46 spine is under the Tamer Center mass)
    for ty in range(33, 41):
        for tx in (47, 48, 49): rows[ty][tx] = "="
    # west road: entry from DES (16,44) to the nw path; east road: from the plaza to the bridge and across to the DES east-bank road
    for ty in (44, 45, 46):
        for tx in range(16, 26): rows[ty][tx] = "=" if tx < 17 else "."
    for ty in (55, 56):
        for tx in range(60, 73): 
            if rows[ty][tx] not in "B": rows[ty][tx] = "."
    for ty in range(57, 64):
        for tx in (67, 68): rows[ty][tx] = "."          # east-bank footpath from the bridge end down to the dock
    for ty in (54, 55, 56):
        for tx in range(62, 67): rows[ty][tx] = "B"
    # anchors
    rows[51][48] = "S"; rows[50][46] = "e"; rows[51][28] = "s"
    return lab
LAB = build()
def link_east():
    # carve a 2-wide road from the bridge east end (73,55) to the nearest DES east-bank road tile north of it
    tx = 73
    while rows[55][tx] in "~r.": rows[55][tx] = "="; rows[56][tx] = "="; tx += 1; 
    return
for ty in (55, 56):
    for tx in range(73, 76): rows[ty][tx] = "="
for ty in range(46, 57):
    for tx in (74, 75): rows[ty][tx] = "="
# river course north of the waterfall: DES x67-73 (y24-36) jogs east to x73-77 for y37-43 so the cave and trees fit; y44+ comes from the image
for ty in range(37, 44):
    for tx in range(60, 80): 
        if rows[ty][tx] == "~" and not (73 <= tx <= 77): rows[ty][tx] = "T" if tx <= 72 else "r"
    for tx in range(73, 78): rows[ty][tx] = "~"
# new rows y63-68 outside the frame already copy row 62; clear any water east of the frame in y44-68 that the old river drew at x73
for ty in range(44, 69):
    if rows[ty][73] == "~": rows[ty][73] = "r"
# water wall outside frame south rows: the old river at x63-69 in rows 63-68 (copied) is inside the frame and was reset
MAP = ["".join(r) for r in rows]
ZONES = dict(hab_dense_forest=[[10, 24, 30, 13], [10, 37, 7, 32]], hab_river_lake=[[60, 24, 28, 13], [73, 37, 15, 7], [73, 44, 15, 3], [73, 47, 15, 13]], hab_cave=[[33, 0, 30, 24]], town_t3=[[17, 37, 56, 32]])
BLOCK = set("#T~C")
def walk(x, y): return 0 <= x < W and 0 <= y < H and rows[y][x] not in BLOCK
def bfs(src):
    d = {src: 0}; q = deque([src])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x+dx, y+dy)
            if n not in d and walk(*n): d[n] = d[(x, y)]+1; q.append(n)
    return d
def checks():
    d = bfs((48, 51)); out = []
    walkable = [(x, y) for y in range(H) for x in range(W) if walk(x, y) and rows[y][x] in "S.=erspWaB"]
    un = [t for t in walkable if t not in d and 12 <= t[0] <= 90]
    dest = {"Tamer Center entrance (46,50)": (46, 50), "Cave Gate approach (47,25)": (47, 25), "Scout (28,51)": (28, 51), "new bridge west end (61,55)": (61, 55), "new bridge east end (68,55)": (68, 55), "east bank road (75,47)": (75, 47), "DES east POI (86,40)": (86, 40),
            "Warden (47,26)": (47, 26), "Prospector (52,30)": (52, 30), "south arch passage (46,63)": (46, 63), "south path end (46,68)": (46, 68), "crystal garden (21,41)": (21, 41), "west road entry (16,45)": (16, 45), "left market square (30,62)": (30, 62), "cafe terrace (28,62)": (28, 62), "dock deck (65,63)": (65, 63)}
    for k, t in dest.items(): out.append((k, d.get(t)))
    F = [(x, y) for y in range(24, 69) for x in range(10, 40) if (10 <= x <= 39 and 24 <= y <= 36) or (10 <= x <= 16 and 37 <= y <= 68)]
    share = sum(walk(x, y) for x, y in F)/len(F)
    return dict(unreachable=un[:40], n_unreachable=len(un), nav=out, forest_cells=len(F), forest_walkable_share=round(100*share, 1), walkable_frame=sum(1 for y in range(FY0, FY1+1) for x in range(FX0, FX1+1) if walk(x, y)))
if __name__ == "__main__":
    c = checks(); print(json.dumps(c, indent=1)[:2500])
    open(HERE+"/v3/region_ph_01_tilemap_t3_proposed.txt", "w").write("# ART PROPOSAL H-ART-0164: DES legend, 96 x 70 (south extension). T = blocked greenery/building/prop, C = Tamer Center mass, ~ water, B bridge, . free ground, = road. NOT approved, not in data/.\n"+"\n".join(MAP)+"\n")
    for y in range(36, 70): print(f"{y:2d}", MAP[y][12:80])
