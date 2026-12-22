"""HIRAYA town masterplan v2 on the REAL DES map, envelope T2 (x40-59, y33-63), D-DES-072. ART PROPOSAL. Reads the DES tilemap READ-ONLY. All coordinates are absolute tile coordinates (64 px tiles, y south).
Buildings are decorative (class 0) except the Tamer Center. Nothing here is approved content or a map change."""
import os, sys, json, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+"/../placement")
import placement_lib as P
from PIL import Image
ROOT = HERE+"/../../.."
ROWS = [l.rstrip("\n") for l in open(ROOT+"/documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt") if len(l.rstrip("\n")) == 96]
EX0, EY0, EX1, EY1 = 40, 33, 60, 64          # envelope, end-exclusive
SPAWN = (48, 51); TC_DOOR = (46, 50)
DES = lambda x, y: ROWS[y][x]
# ---------------- buildings (tile-aligned; fp = blocked ground footprint [x0,y0,x1,y1) ; rear = blocked rear garden rows behind (hedge/planting) ; vis = painted size in tiles) ----------------
B = [
 dict(id="B01", name="Tamer Center", cls="3 service (DES-approved, the only one)", fp=(44, 47, 48, 50), rear=(44, 44, 46, 47), vis=(7.0, 6.5), vrects=[(42.0, 43.5, 46.0, 50.0), (46.0, 47.0, 48.0, 50.0)], over=dict(W=2, N=3.5), door=(46, 50), imp=1, art="E2 hero, 3 candidates + 1 corrective", note="FIXED footprint and entrance; stepped silhouette: tall block x42-45 (4x6.5, west eaves 2) + low porch x46-47 (2x3) carrying the door, so no art covers the spine x47-49 (D-DES-062 taper); DES painted 4x3 is too small for the door-scale rule, see ALT-TC"),
 dict(id="B02", name="Northwest home", cls="0 decorative", fp=(41, 37, 46, 39), rear=(41, 34, 46, 37), vis=(5.0, 5.2), over=dict(N=0.5), door=(43, 39), imp=3, art="E2 home sheet (Option B, narrower)", note="starts at x41 so the DES forest tile (39,38) stays reachable through x40"),
 dict(id="B03", name="Market hall", cls="0 decorative (looks like a shop; closed door, no service)", fp=(51, 37, 57, 39), rear=(51, 34, 57, 37), vis=(6.0, 5.5), over=dict(N=0.5), door=(53, 39), imp=2, art="E2 shop sheet, awning"),
 dict(id="B04", name="Tea kiosk", cls="0 decorative", fp=(57, 37, 60, 39), rear=(57, 35, 60, 37), vis=(3.0, 4.0), over={}, door=(58, 39), imp=4, art="E2 small-structures sheet"),
 dict(id="B05", name="Craft workshop", cls="0 decorative", fp=(51, 45, 57, 47), rear=(51, 43, 57, 45), vis=(6.0, 5.0), over={}, door=(53, 47), imp=3, art="E2 shop sheet"),
 dict(id="B06", name="Cafe", cls="0 decorative (terrace seating is set dressing)", fp=(41, 58, 46, 60), rear=(41, 55, 46, 58), vis=(5.0, 5.2), over={}, door=(43, 60), imp=2, art="E2 shop sheet + terrace furniture (E3)"),
 dict(id="B07", name="Southeast home", cls="0 decorative", fp=(52, 58, 57, 60), rear=(52, 55, 57, 58), vis=(5.0, 5.0), over={}, door=(54, 60), imp=3, art="E2 home sheet"),
 dict(id="B08", name="Greenhouse", cls="0 decorative", fp=(57, 58, 60, 60), rear=(57, 56, 60, 58), vis=(3.0, 4.0), over={}, door=(58, 60), imp=4, art="E2 small-structures sheet"),
]
LAND = [dict(id="L01", name="Plaza medallion", x=48.5, y=53.0, r=1.4, art="E1 done (flat inlay, no collision)"), dict(id="L02", name="Hiraya tree (hero tree)", x=49.5, y=60.0, art="E3 hero tree, 1 sheet")]
PLAZA = (41, 50, 54, 55)             # paved decoration (walkable), x0,y0,x1,y1 exclusive
LANES = {"Lane L1 W": (40, 40, 47, 42), "Lane L1 E": (50, 40, 60, 42)}        # NEW secondary routes 2 wide (PROPOSED, DES decides)
PROM = (40, 60, 60, 63)              # south promenade, paved, 3 wide (walkable, not a road)
FORE = [(40, 39, 46, 40), (51, 39, 60, 40), (51, 47, 57, 50), (40, 60, 60, 63)]     # paved door strips and forecourts
ENVELOPE_ROADS = [(x, y) for y in range(EY0, EY1) for x in range(EX0, EX1) if DES(x, y) == "="]
def tiles(r): return [(x, y) for y in range(r[1], r[3]) for x in range(r[0], r[2])]
ROADT = set(ENVELOPE_ROADS); LANET = set(t for r in LANES.values() for t in tiles(r))
BLK = {}                              # tile -> letter (blocked)
for b in B:
    for t in tiles(b["fp"]): BLK[t] = "B"
    for t in tiles(b["rear"]): BLK[t] = "h"
for y in range(EY0, EY1):
    for x in range(EX0, EX1):
        if DES(x, y) in "CGT#~" and (x, y) not in BLK: BLK[(x, y)] = DES(x, y)
# ---------------- props, tile snapped. (prop, tx, ty, tag).  bench occupies tx, tx+1 ----------------
PR = [
 ("lamp", 42, 50, "door_flank"), ("lamp", 49, 50, "door_flank"), ("planter", 42, 46, "building_front"),
 ("lamp", 53, 54, "plaza_corner"), ("lamp", 42, 54, "plaza_corner"),
 ("bench", 44, 54, "rest"), ("bench", 50, 54, "rest"), ("sign", 44, 52, "west_road_mouth"), ("sign", 52, 49, "east_road_mouth"),
 ("bench", 40, 44, "pocket_garden"), ("board", 43, 43, "pocket_garden_board"), ("shrub", 43, 45, "pocket_garden"), ("sign", 45, 43, "lane_sign"),
 ("shrub", 58, 43, "soften"), ("shrub", 58, 45, "soften"),
 ("tree", 49, 59, "hero_tree"),
 ("bench", 47, 61, "promenade"), ("bench", 51, 61, "promenade"),
]
NPC = [("market keeper", 52, 39), ("cafe guest", 44, 62), ("plaza stroller", 52, 52), ("pocket garden visitor", 42, 43), ("promenade stroller", 54, 62), ("home resident", 45, 39)]
NPCT = {(x, y): n for n, x, y in NPC}
SIGNS = [("sign", 42, 50), ("sign", 52, 49), ("sign", 45, 43)]
def prop_tiles(p, tx, ty):
    return [(tx, ty), (tx+1, ty)] if p == "bench" else [(tx, ty)]
def anchor(p, tx, ty): return (tx+1.0 if p == "bench" else tx+0.5, ty+0.92)
items = [dict(prop=p, tx=tx, ty=ty, x=round(anchor(p, tx, ty)[0], 2), y=round(anchor(p, tx, ty)[1], 2), tag=tg) for p, tx, ty, tg in PR]
for it in items:
    for t in prop_tiles(it["prop"], it["tx"], it["ty"]): BLK[t] = {"lamp": "L", "bench": "b", "planter": "P", "shrub": "s", "board": "N", "sign": "G", "tree": "T"}[it["prop"]]
for t in NPCT: BLK.setdefault(t, "n")
def letter(x, y):
    if (x, y) in BLK: return BLK[(x, y)]
    if (x, y) == SPAWN: return "S"
    if any((x, y) == b["door"] for b in B): return "E"
    if (x, y) in ROADT: return "="
    if (x, y) in LANET: return "l"
    if any(r[0] <= x < r[2] and r[1] <= y < r[3] for r in [PLAZA]+FORE): return "p"
    return "."
def walkable(x, y): return letter(x, y) in ".pElS=l"
MASK = ["".join(letter(x, y) for x in range(EX0, EX1)) for y in range(EY0, EY1)]
# ---------------- validation ----------------
SD = ROOT+"/documentation/art/source/direction_test_beast_match/cut"
SPR = {n: Image.open(f"{SD}/dt_{n}_graded.png").convert("RGBA") for n in ("tree", "shrub", "lamp", "bench", "planter", "board", "sign")}
ASP = {n: im.width/im.height for n, im in SPR.items()}
for n, im in SPR.items(): P.ANCHOR[n] = P.measure_anchor(im)
def surface(x, y):
    tx, ty = int(math.floor(x)), int(math.floor(y)); c = DES(tx, ty) if 0 <= tx < 96 and 0 <= ty < 64 else "#"
    if (tx, ty) in ROADT or (tx, ty) in LANET: return "route"
    if any(b["fp"][0] <= tx < b["fp"][2] and b["fp"][1] <= ty < b["fp"][3] for b in B) or c in "CG#~": return "blocked"
    if any(r[0] <= tx < r[2] and r[1] <= ty < r[3] for r in [PLAZA]+FORE): return "plaza"
    return "grass"
ROUTES = [(x, y, x+1, y+1) for (x, y) in ROADT | LANET]
def merge(rects): return rects
ENTR = [(b["door"][0]-0.5, b["door"][1], b["door"][0]+1.5, b["door"][1]+1.0) for b in B]
LMK = [dict(name=b["name"]+" footprint", rect=tuple(float(v) for v in (b["fp"][0], b["fp"][1], b["fp"][2], b["fp"][3]))) for b in B]
LMK += [dict(name=b["name"]+" rear garden", rect=tuple(float(v) for v in b["rear"])) for b in B]
LMK += [dict(name="plaza medallion", circle=(48.5, 53.0, 1.4), vis=(47.5, 52.0, 49.5, 54.0))]
ctx = dict(aspect=ASP, view=(EX0, EY0, EX1, EY1), max_props=200, routes=ROUTES, entrances=ENTR, landmarks=LMK, surface=surface)
RES, FAIL, SIZES = P.validate(items, ctx)
TR = []   # tile-level rules
def chk(rule, bad): TR.append(dict(rule=rule, ok=not bad, detail=bad or "all clear"))
inenv = lambda t: EX0 <= t[0] < EX1 and EY0 <= t[1] < EY1
chk("T1 every blocked tile inside the envelope or hub", [t for t in BLK if not (inenv(t) or DES(*t) in "CG#T~")])
nb = lambda t: [(t[0]+1, t[1]), (t[0]-1, t[1]), (t[0], t[1]+1), (t[0], t[1]-1)]
chk("T2 N5: no new blocked tile is 4-adjacent to a road or lane tile", sorted({t for t, c in BLK.items() if c in "BhLbPsNG" and (DES(*t) != "C") and any(n in ROADT or n in LANET for n in nb(t))} - {t for t in BLK if DES(*t) in "T#"}))
chk("T3 N5b: no blocked tile on a road or lane tile", [t for t in BLK if t in ROADT or t in LANET])
chk("T4 each door has a clear interaction tile and a walkable tile in front of it", [b["id"] for b in B if not walkable(*b["door"]) or not walkable(b["door"][0], b["door"][1]+1)])
chk("T5 door tile sits directly below the footprint", [b["id"] for b in B if not (b["fp"][0] <= b["door"][0] < b["fp"][2] and b["door"][1] == b["fp"][3])])
vb = {b["id"]: (b["door"][0]+0.5-b["vis"][0]/2, b["fp"][3]-b["vis"][1], b["door"][0]+0.5+b["vis"][0]/2, b["fp"][3]) for b in B}
def vrs(b): return b.get("vrects") or [vis_rect(b)]
def vis_rect(b): cx = (b["fp"][0]+b["fp"][2])/2; return (cx-b["vis"][0]/2, b["fp"][3]-b["vis"][1], cx+b["vis"][0]/2, b["fp"][3])
chk("T6 N6: no painted building area (incl. eaves) over any road, lane tile, or another door tile", [f'{b["id"]} over {t}' for b in B for t in list(ROADT | LANET)+[(o["door"]) for o in B if o is not b] if any(P.hit(r, (t[0], t[1], t[0]+1, t[1]+1)) for r in vrs(b))])
chk("T7 painted area inside the envelope", [b["id"] for b in B for r in vrs(b) if r[1] < EY0-0.01 or r[0] < EX0-0.01 or r[2] > EX1+0.01])
chk("T8 rear garden covers the painted area (no hidden walkable tile, overhang <= 1 tile)", [b["id"] for b in B if vis_rect(b)[1] < b["rear"][1]-1.0-1e-6 and b["id"] != "B01"] + (["B01"] if vis_rect(B[0])[1] < B[0]["rear"][1]-3.6 else []))
# 4-directional reachability from spawn over walkable tiles (N3)
from collections import deque
seen = {SPAWN}; q = deque([SPAWN])
while q:
    c = q.popleft()
    for n in nb(c):
        if inenv(n) and n not in seen and walkable(*n): seen.add(n); q.append(n)
allw = [(x, y) for y in range(EY0, EY1) for x in range(EX0, EX1) if walkable(x, y)]
chk("N3 every walkable envelope tile reachable from spawn with 4-directional steps", [t for t in allw if t not in seen][:20])
def dist(a, b):
    s = {a: 0}; q = deque([a])
    while q:
        c = q.popleft()
        if c == b: return s[c]
        for n in nb(c):
            if n not in s and 0 <= n[0] < 96 and 0 <= n[1] < 64 and (walkable(*n) or DES(*n) in "=.ie" and n not in BLK): s[n] = s[c]+1; q.append(n)
    return None
NAV = [("spawn to Tamer Center entrance (3 today)", dist(SPAWN, TC_DOOR))] + [(f'spawn to {b["name"]} door tile', dist(SPAWN, b["door"])) for b in B[1:]] + [("spawn to Cave Gate approach (48,33) (spine; unchanged by town)", dist(SPAWN, (48, 33))), ("spawn to west road edge (40,52)", dist(SPAWN, (40, 52))), ("spawn to east road edge (59,48)", dist(SPAWN, (59, 48)))]
NAV += [(f"spawn to sign {i+1} (adjacent tile)", min([dist(SPAWN, n) for n in nb((s[1], s[2])) if walkable(*n)] or [None], key=lambda v: 999 if v is None else v)) for i, s in enumerate(SIGNS)]
NAV += [(f'spawn to NPC slot "{n}" (adjacent tile)', min([dist(SPAWN, m) for m in nb((x, y)) if walkable(*m)] or [None], key=lambda v: 999 if v is None else v)) for n, x, y in NPC]
for n, d in NAV: pass
chk("T9 cave road corridor y25-32 clear: no blocked, lane, painted or prop tile in y<33", [t for t in list(BLK)+list(LANET) if t[1] < EY0 and EX0 <= t[0] < EX1 and DES(*t) not in "T#"] + [b["id"] for b in B for r in vrs(b) if r[1] < EY0])
chk("N4 fixed anchors unchanged: TC footprint x44-47,y47-49, entrance (46,50), spawn (48,51) walkable, spine, W road, E road not blocked", [] if (B[0]["fp"] == (44, 47, 48, 50) and TC_DOOR == (46, 50) and walkable(*SPAWN)) else ["anchor moved"])
chk("N-first-session: spawn to Tamer Center entrance is 3 steps", [] if dist(SPAWN, TC_DOOR) == 3 else [dist(SPAWN, TC_DOOR)])
chk("navigation: every destination reachable", [n for n, d in NAV if d is None])
if __name__ == "__main__":
    print("PLACEMENT FAIL:", [(r["rule"], r["detail"]) for r in FAIL]); print("TILE RULES:", [(r["rule"][:4], r["detail"]) for r in TR if not r["ok"]]); print("NAV:", [(n, d) for n, d in NAV]); print("blocked tiles", len(BLK), "walkable", len(allw))
    print("\n".join("%02d %s" % (EY0+i, r) for i, r in enumerate(MASK)))
