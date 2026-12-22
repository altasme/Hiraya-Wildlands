"""BLUEPRINT TRANSLATION (H-ART-0163): the director's reference image (1672x941) translated onto the REAL DES tile map (read only) at the APPROVED character scale.
Method: scale S px per tile from the Tamer height (character in the reference about 56 px = H 1.9 tiles -> S = 30). Anchor: the reference Tamer Center door base (895,395) = DES Tamer Center entrance row, door tile (46,50), x centre 46.5, y 50.0 (fixed anchors never move).
Nothing is moved to make it fit: each object lands where the arithmetic puts it and is classified against the DES map. ART file, zero credits, no DES/data/ENG file touched. PROPOSED analysis only."""
import os, sys, json, csv, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = HERE+"/../../.."
ROWS = [l.rstrip("\n") for l in open(ROOT+"/documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt") if len(l.rstrip("\n")) == 96]
S = 30.0; AX, AY = 895.0, 395.0; TX0, TY0 = 46.5, 50.0
RW, RH = 1672, 941
def to_tile(px, py, s=S): return (TX0+(px-AX)/s, TY0+(py-AY)/s)
def to_px(x, y, s=S): return (AX+(x-TX0)*s, AY+(y-TY0)*s)
EX0, EY0, EX1, EY1 = 40, 33, 60, 63          # T2 envelope, end exclusive (y63 is the cliff row, so walkable y33-62)
HUB = (40, 46, 56, 59)
def des(x, y): return ROWS[y][x] if 0 <= x < 96 and 0 <= y < 64 else " "
# id, name, group, px bbox (x0,y0,x1,y1) painted, base y px (None = y1), proposed class, note
O = [
 ("R01", "Tamer Center (main block and wings)", "landmark", (660, 130, 1070, 405), 395, "3 service (DES fixed)", "dominant upper-centre landmark; the only service building"),
 ("R02", "Plaza medallion", "landmark", (788, 455, 948, 530), None, "0 decorative inlay", "circular medallion directly in front of the Tamer Center; reference draws it a tilted ellipse 5.3 tiles wide"),
 ("R03", "South entrance arch with banners", "landmark", (775, 740, 990, 870), 870, "0 decorative landmark", "prominent southern town entrance, path continues south"),
 ("R04", "Crystal monument in fenced circle", "landmark", (90, 10, 350, 190), 150, "0 decorative landmark", "upper-left; no function; wording avoids religious reading (PH_ name)"),
 ("R05", "Cave entrance", "landmark", (1465, 20, 1565, 120), 120, "0 decorative (DES has the real Cave Gate elsewhere)", "upper-right rock arch with emblem"),
 ("R06", "Waterfall upper", "water", (1500, 190, 1600, 300), 300, "river art", "river feature"),
 ("R07", "Waterfall lower", "water", (1395, 345, 1500, 445), 445, "river art", "river feature"),
 ("R08", "Footbridge", "water", (1340, 500, 1540, 600), 600, "DES bridge (B)", "arched wooden bridge, walkers"),
 ("R09", "Waterside hut upper (blue roof)", "building", (1545, 365, 1645, 470), 470, "0 decorative", "beside waterfall"),
 ("R10", "Waterside hut lower (blue roof) and dock", "building", (1400, 685, 1640, 830), 780, "0 decorative", "dock with fisher, barrel"),
 ("R11", "Upper-left house A (balcony)", "building", (330, 225, 475, 380), 380, "0 decorative", "left cluster"),
 ("R12", "Left house B (tall narrow)", "building", (120, 300, 235, 450), 450, "0 decorative", "left cluster"),
 ("R13", "Left house C (flat roof, door right)", "building", (445, 380, 595, 515), 515, "0 decorative", "left cluster"),
 ("R14", "Left market with awning and produce", "building", (80, 455, 335, 630), 630, "0 decorative (looks like a shop, no service)", "left cluster, hex emblem"),
 ("R15", "Cafe with terrace and tables", "building", (270, 535, 515, 735), 700, "0 decorative (set dressing)", "left cluster, tables and umbrellas"),
 ("R16", "Blue-awning market stall", "building", (578, 600, 705, 705), 705, "0 decorative", "small market stall beside the plaza"),
 ("R17", "Notice-board kiosk", "building", (740, 610, 830, 695), 695, "0 decorative", "amenity, text unapproved"),
 ("R18", "Right house upper (balcony)", "building", (1150, 185, 1315, 350), 350, "0 decorative", "right cluster"),
 ("R19", "Right house middle", "building", (1140, 380, 1280, 515), 515, "0 decorative", "right cluster"),
 ("R20", "Right house lower (with bicycle)", "building", (1100, 560, 1280, 725), 710, "0 decorative", "right cluster"),
 ("R21", "Lamp NW of plaza", "prop", (650, 330, 690, 472), 472, "0 decorative lamp with banner", "six lamps frame the plaza"),
 ("R22", "Lamp NE of plaza", "prop", (1040, 330, 1100, 475), 475, "0 decorative lamp", ""),
 ("R23", "Lamp W of medallion", "prop", (700, 485, 745, 640), 640, "0 decorative lamp", ""),
 ("R24", "Lamp E of medallion", "prop", (1030, 490, 1080, 635), 635, "0 decorative lamp", ""),
 ("R25", "Lamp SW", "prop", (730, 685, 775, 815), 815, "0 decorative lamp", ""),
 ("R26", "Lamp SE", "prop", (990, 685, 1050, 812), 812, "0 decorative lamp", ""),
 ("R27", "Bench in planted island", "prop", (925, 590, 1045, 685), 672, "0 decorative bench", "east of the medallion"),
 ("R28", "Bench north (on the north path)", "prop", (788, 62, 865, 108), 105, "0 decorative bench", ""),
 ("R29", "Stairs and terrace walls, left side (4 flights)", "terrain", (60, 170, 560, 480), None, "elevation (DES has none)", "decorative or ramp; N12 forbids stairs-only routes"),
 ("R30", "Stairs and terrace walls, south-west and south-east (3 flights)", "terrain", (180, 690, 560, 850), None, "elevation (DES has none)", ""),
 ("R31", "Dirt path loop behind the Tamer Center", "path", (380, 95, 1150, 185), None, "path", "north loop between shrine, TC and cave"),
 ("R32", "River channel (right edge)", "water", (1250, 350, 1672, 941), None, "river", "vertical river with bend, lily pads, rocks"),
]
NPCS = [("greeter at TC door", 810, 425), ("plaza walker", 1010, 520), ("hero (player-like) at plaza centre", 870, 610), ("north path walker", 1168, 135), ("bridge walker", 1425, 525), ("cafe guest", 460, 720), ("stall keeper", 640, 668), ("fisher on dock", 1440, 790)]
ZN = {"f": "forest habitat", "T": "forest habitat (tree block)", "r": "river habitat (bank)", "~": "river water", "B": "DES bridge", "=": "DES road", "i": "DES road", "W": "DES NPC Warden", "e": "DES entrance anchor", "S": "DES spawn", "s": "DES Scout", "p": "DES Prospector", "C": "Tamer Center footprint", "G": "Cave Gate", "#": "cliff/rock wall", ".": "free no-encounter ground"}
def rect_tiles(b, depth=None):
    x0, y0 = to_tile(b[0], b[1]); x1, y1 = to_tile(b[2], b[3]); return x0, y0, x1, y1
def foot_rect(o):
    _, _, grp, b, base, *_ = o; x0, y0, x1, y1 = rect_tiles(b); by = to_tile(0, base if base else b[3])[1]
    if grp == "prop": return (x0, by-1, x1, by)
    if grp in ("building",): return (x0, by-2, x1, by)
    return (x0, by-1, x1, by)
def classify(o):
    id_, name, grp, b, base, cls, note = o; fx0, fy0, fx1, fy1 = foot_rect(o)
    cnt = {}; tiles = [(x, y) for y in range(math.floor(fy0), math.ceil(fy1)) for x in range(math.floor(fx0), math.ceil(fx1))]
    for (x, y) in tiles: c = des(x, y); cnt[c] = cnt.get(c, 0) + 1
    out = any(des(x, y) == " " or y >= 63 or x < 0 for (x, y) in tiles) or fy1 > 63
    inenv = all(EX0 <= x < EX1 and EY0 <= y < EY1 for (x, y) in tiles)
    hard = sum(cnt.get(c, 0) for c in "=iWesSpCG"); hab = sum(cnt.get(c, 0) for c in "fTr~B"); cliff = cnt.get("#", 0)
    p = rect_tiles(b); paintedroad = sum(1 for y in range(max(0, math.floor(p[1])), min(64, math.ceil(p[3]))) for x in range(max(0, math.floor(p[0])), min(96, math.ceil(p[2]))) if des(x, y) == "=")
    if id_ == "R01": st = "ANCHOR"
    elif o[2] in ("water", "terrain", "path"): st = "ZONE"
    elif out or cliff: st = "OUTSIDE"
    elif hard: st = "HARD"
    elif hab: st = "HABITAT"
    elif inenv: st = "FITS"
    else: st = "FREE_OUTSIDE_T2"
    return dict(id=id_, name=name, group=grp, cls=cls, painted_tiles=[round(v, 1) for v in p], painted_size=[round(p[2]-p[0], 1), round(p[3]-p[1], 1)], foot_est=[round(v, 1) for v in (fx0, fy0, fx1, fy1)], status=st, under={ZN.get(k, k): v for k, v in sorted(cnt.items())}, painted_over_road_tiles=paintedroad, note=note)
def what_is_under(o):
    r = classify(o); return "; ".join(f"{k} {v}" for k, v in r["under"].items())
ROWS_OUT = [classify(o) for o in O]
def summary(): 
    s = {}
    for r in ROWS_OUT: s.setdefault(r["status"], []).append(r["id"])
    return s
def extent(): 
    xs = [to_tile(0, 0)[0], to_tile(RW, 0)[0]]; ys = [to_tile(0, 0)[1], to_tile(0, RH)[1]]; return xs, ys
if __name__ == "__main__":
    xs, ys = extent(); print("frame tiles x %.1f..%.1f  y %.1f..%.1f  (%.0f x %.0f tiles)" % (xs[0], xs[1], ys[0], ys[1], xs[1]-xs[0], ys[1]-ys[0]))
    for r in ROWS_OUT: print(r["id"], r["status"], r["painted_size"], r["painted_tiles"], "|", r["name"][:34], "|", "; ".join(f"{k} {v}" for k, v in r["under"].items())[:90])
    print(summary())
    for n, px, py in NPCS: print("NPC", n, [round(v, 1) for v in to_tile(px, py)])
