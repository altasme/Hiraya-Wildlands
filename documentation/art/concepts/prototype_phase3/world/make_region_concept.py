"""Region concept layout (0 credits): schematic map from DES's approved rectangles and terrain rules.
Authoritative layout = DES (prototype_requirements.md section 2, region_art_answers_r_art_035.md); ENG derives collision.
This script only (1) draws the layout for concept review, (2) places ILLUSTRATIVE obstacle clusters (seeded) inside DES's rules
and (3) checks that DES's terrain rules are satisfiable (walkable shares, connectivity). Not data, not painted art."""
import json, random, math
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 96, 64
T = 16  # px per tile in the overview
random.seed(20261222)

def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

# terrain codes
CLIFF, FOREST, RIVERZ, CAVE, HUB, OPEN = "cliff", "forest", "river", "cave", "hub", "open"
kind = np.full((H, W), OPEN, dtype=object)      # zone (for colour and encounter eligibility)
block = np.zeros((H, W), bool)                   # not walkable
what = np.full((H, W), "", dtype=object)         # blocker type: cliff, tree, boulder, water, rock, building
road = np.zeros((H, W), bool)

def rect(x0, y0, x1, y1): return [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
def setk(cells, k):
    for x, y in cells:
        if 0 <= x < W and 0 <= y < H: kind[y, x] = k
def blk(cells, w):
    for x, y in cells:
        if 0 <= x < W and 0 <= y < H: block[y, x] = True; what[y, x] = w

# --- DES zones (data/regions/region_ph_01.json + prototype_requirements.md 2.1) ---
setk(rect(10, 24, 39, 63), FOREST); setk(rect(60, 24, 87, 59), RIVERZ); setk(rect(33, 0, 62, 23), CAVE); setk(rect(40, 46, 55, 58), HUB)
# --- DES outside-habitat blockers (region_art_answers 2) ---
blk(rect(0, 0, 32, 23), "cliff"); blk(rect(63, 0, 95, 23), "cliff"); blk(rect(0, 24, 9, 63), "cliff"); blk(rect(88, 24, 95, 63), "cliff")
blk([(x, 0) for x in range(W)] + [(x, 63) for x in range(W)] + [(0, y) for y in range(H)] + [(W - 1, y) for y in range(H)], "cliff")
blk(rect(33, 24, 44, 24), "rock"); blk(rect(51, 24, 62, 24), "rock")
# cave: everything in the cave rect is rock unless a floor part below
for x, y in rect(33, 0, 62, 23): block[y, x] = True; what[y, x] = "rock"
floors = rect(45, 18, 50, 24) + rect(40, 12, 55, 20) + rect(44, 8, 51, 12) + rect(38, 1, 58, 11) + rect(34, 14, 40, 16) + rect(56, 61, 14, 16)[:0] + rect(56, 14, 61, 16)
for x, y in floors: block[y, x] = False; what[y, x] = ""
cave_floor_cells = set(floors)
GATE = rect(45, 24, 50, 24)

# --- roads: 3 tiles wide around polyline centrelines (DES 2.2) ---
def seg_dist(px, py, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))
def poly_dist(px, py, pts): return min(seg_dist(px, py, pts[i], pts[i + 1]) for i in range(len(pts) - 1))
WEST = [(40, 52), (28, 51), (14, 44)]
EAST = [(55, 50), (65, 45), (73, 45), (84, 40)]
NORTH = [(48, 46), (50, 38), (52, 31), (48, 27), (48, 24)]
ROADS = {"west": WEST, "east": EAST, "north": NORTH}
def on_road(x, y): return any(poly_dist(x + .5, y + .5, p) <= 1.5 for p in ROADS.values())
for y in range(H):
    for x in range(W):
        if on_road(x, y) and not block[y, x] and kind[y, x] != CAVE: road[y, x] = True

# --- river (7 wide) and lake ---
def river_c(y):
    base = np.interp(y, [24, 45, 59], [70, 69, 66])
    bump = 1.6 * math.sin(math.pi * (y - 24) / 21) if 24 <= y <= 45 else 1.2 * math.sin(math.pi * (y - 45) / 14) if 45 < y <= 59 else 0
    return base + bump
water = np.zeros((H, W), bool)
SOUTH_EXT = True   # ART ASSUMPTION flagged to DES: the river continues off the south edge (y 60-62) so the bridge is the only crossing
for y in range(24, 63 if SOUTH_EXT else 60):
    c = river_c(min(y, 59))
    for x in range(60, 88):
        if abs(x - c) <= 3.0: water[y, x] = True
for y in range(28, 36):          # lake, x 76-85
    for x in range(76, 86):
        if ((x - 80.5) / 5.2) ** 2 + ((y - 31.5) / 4.2) ** 2 <= 1.0: water[y, x] = True
BRIDGE = rect(66, 44, 72, 46)
for x, y in BRIDGE: water[y, x] = False
for y in range(H):
    for x in range(W):
        if water[y, x]: block[y, x] = True; what[y, x] = "water"
shallow = np.zeros((H, W), bool)
for y in range(24, 60):
    for x in range(60, 88):
        if not water[y, x] and not block[y, x]:
            if any(0 <= y + dy < H and 0 <= x + dx < W and water[y + dy, x + dx] for dx in range(-2, 3) for dy in range(-2, 3)): shallow[y, x] = True

# --- illustrative obstacle clusters (DES: 2x2..4x4, none near road centreline, clearings kept) ---
def near_centreline(x, y, d=2.6):
    return any(poly_dist(x + .5, y + .5, p) < d for p in ROADS.values())
keep_clear = set(rect(24, 48, 32, 54)) | set(rect(13, 30, 17, 34)) | set(rect(14, 56, 18, 60)) | set(rect(40, 46, 55, 58))
def place_clusters(zone_rect, wtype, target_block_share, sizes, extra_clear=()):
    x0, y0, x1, y1 = zone_rect; area = (x1 - x0 + 1) * (y1 - y0 + 1); tries = 0
    def blocked_share(): return sum(block[y, x] for x, y in rect(*zone_rect)) / area
    while blocked_share() < target_block_share and tries < 6000:
        tries += 1; w, h = random.choice(sizes); x = random.randint(x0 + 1, x1 - w); y = random.randint(y0 + 1, y1 - h)
        cells = rect(x, y, x + w - 1, y + h - 1)
        if any(block[cy, cx] or (cx, cy) in keep_clear or (cx, cy) in extra_clear or near_centreline(cx, cy) or shallow[cy, cx] and wtype == "tree" for cx, cy in cells): continue
        if any(block[cy + dy, cx + dx] and what[cy + dy, cx + dx] in ("tree", "boulder") for cx, cy in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1) if 0 <= cy + dy < H and 0 <= cx + dx < W): continue  # keep a 1-tile gap between clusters
        for cx, cy in cells: block[cy, cx] = True; what[cy, cx] = wtype if random.random() > .25 or wtype != "tree" else "boulder"
place_clusters((10, 24, 39, 62), "tree", 0.24, [(2, 2), (3, 3), (4, 3), (3, 4), (4, 4), (2, 3)])
place_clusters((60, 24, 87, 58), "boulder", 0.38, [(2, 2), (2, 3), (3, 2), (3, 3)], extra_clear=set(rect(84, 39, 87, 41)) | set(BRIDGE) | set(rect(63, 43, 75, 47)))

# --- tamer center footprint (blocked ground) ---
TC = rect(44, 47, 47, 49); blk(TC, "building")

# --- seal tiny unreachable pockets (illustrative art decision: they become rock outcrops) ---
def _reach_all(start):
    seen = {start}; dq = deque([start])
    while dq:
        x, y = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n in seen or not (0 <= n[0] < W and 0 <= n[1] < H) or block[n[1], n[0]]: continue
            seen.add(n); dq.append(n)
    return seen
_r = _reach_all((61, 50)); SEALED = 0
for x, y in rect(60, 24, 87, 59):
    if not block[y, x] and (x, y) not in _r: block[y, x] = True; what[y, x] = "boulder"; SEALED += 1
# --- checks ---
def share(rx0, ry0, rx1, ry1):
    cells = rect(rx0, ry0, rx1, ry1); return round(1 - sum(block[y, x] for x, y in cells) / len(cells), 3)
def reach(start, allowed):
    seen = {start}; dq = deque([start])
    while dq:
        x, y = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n in seen or not (0 <= n[0] < W and 0 <= n[1] < H) or block[n[1], n[0]] or n not in allowed: continue
            seen.add(n); dq.append(n)
    return seen
all_cells = {(x, y) for y in range(H) for x in range(W)}
res = {"forest_walkable_share_rule_ge_0.70": share(10, 24, 39, 63), "river_walkable_share_rule_ge_0.60": share(60, 24, 87, 59), "cave_floor_share_of_rect": round(len(cave_floor_cells) / (30 * 24), 3)}
forest_walk = {(x, y) for x, y in rect(10, 24, 39, 63) if not block[y, x]}
fr = reach((39, 52), all_cells)  # from hub edge, allowed everywhere
res["forest_all_walkable_tiles_connected_to_west_road"] = forest_walk <= fr
res["forest_unreached_tiles"] = len(forest_walk - fr)
res["west_road_unblocked"] = not any(block[y, x] for y in range(H) for x in range(W) if poly_dist(x + .5, y + .5, WEST) <= 1.5 and kind[y, x] == FOREST and what[y, x] in ("tree", "boulder"))
river_walk = {(x, y) for x, y in rect(60, 24, 87, 59) if not block[y, x]}
rr = reach((61, 50), all_cells)
res["river_walkable_tiles_connected_west_bank_bridge_east_bank"] = river_walk <= rr
res["river_unreached_tiles"] = len(river_walk - rr)
res["eel_pool_86_40_reachable_on_foot"] = (86, 40) in rr or (85, 40) in rr or (86, 41) in rr
# true crossing test: removing the bridge disconnects the banks
saved = block.copy()
for x, y in BRIDGE: block[y, x] = True
rr2 = reach((61, 50), all_cells); res["east_bank_unreachable_without_bridge"] = (80, 50) not in rr2
block[:] = saved
cave_walk = set(floors); cr = reach((48, 22), all_cells)
res["cave_floor_connected_gate_to_deep_chamber"] = cave_walk <= cr
res["glimmer_hollow_48_3_reachable_from_gate"] = (48, 3) in cr
res["sealed_pocket_tiles_filled_as_rock"] = SEALED
res["tile_counts"] = {"forest_blocked": int(sum(block[y, x] for x, y in rect(10, 24, 39, 63))), "river_water": int(water.sum())}

# --- drawing helpers ---
COL = {"cliff": (92, 88, 84), "tree": (30, 84, 48), "boulder": (120, 118, 114), "water": (56, 128, 176), "rock": (70, 66, 64), "building": (176, 80, 60)}
GROUND = {FOREST: (96, 156, 84), RIVERZ: (174, 196, 150), CAVE: (52, 46, 46), HUB: (206, 186, 144), OPEN: (150, 172, 120)}
def draw_map(x0, y0, x1, y1, tp, labels=True, grid=8):
    w, h = (x1 - x0 + 1) * tp, (y1 - y0 + 1) * tp; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            k = kind[y, x]; c = GROUND[k]
            if k == CAVE and not block[y, x]: c = (84, 76, 74)
            if k == CAVE and block[y, x]: c = (40, 36, 36)
            if road[y, x] and not block[y, x]: c = (222, 196, 140)
            if shallow[y, x]: c = (150, 200, 196)
            if block[y, x] and what[y, x] in COL: c = COL[what[y, x]]
            if (x, y) in BRIDGE: c = (150, 108, 64)
            d.rectangle([(x - x0) * tp, (y - y0) * tp, (x - x0 + 1) * tp - 1, (y - y0 + 1) * tp - 1], fill=c)
            if block[y, x] and what[y, x] == "tree": d.ellipse([(x - x0) * tp + 1, (y - y0) * tp + 1, (x - x0 + 1) * tp - 2, (y - y0 + 1) * tp - 2], fill=(24, 110, 52))
    for gx, gy in GATE:
        d.rectangle([(gx - x0) * tp, (gy - y0) * tp, (gx - x0 + 1) * tp - 1, (gy - y0 + 1) * tp - 1], fill=(196, 150, 60))
    for x in range(x0, x1 + 2, grid): d.line([((x - x0) * tp, 0), ((x - x0) * tp, h)], fill=(255, 255, 255, 60), width=1)
    for y in range(y0, y1 + 2, grid): d.line([(0, (y - y0) * tp), (w, (y - y0) * tp)], fill=(255, 255, 255, 60), width=1)
    return im, d
MARK = [("spawn / hub", 48, 51, (255, 255, 255)), ("Tamer Center", 45.5, 48.5, (255, 255, 255)), ("Scout", 28, 51, (255, 220, 40)), ("Angler", 70, 45, (255, 220, 40)),
        ("Prospector", 52, 30, (255, 220, 40)), ("Warden", 47, 26, (255, 120, 40)), ("Eel Pool", 86, 40, (255, 255, 255)), ("Glimmer Hollow", 48, 3, (255, 255, 255)), ("Cave Gate", 47.5, 24.5, (255, 255, 255))]
def annotate(im, d, x0, y0, tp, f):
    for name, x, y, col in MARK:
        px, py = (x - x0 + .5) * tp, (y - y0 + .5) * tp
        if not (0 <= px < im.width and 0 <= py < im.height): continue
        d.ellipse([px - tp * .5, py - tp * .5, px + tp * .5, py + tp * .5], outline=col, width=3); d.text((px + tp * .7, py - tp * .4), name, fill=col, font=f)

if __name__ == "__main__":
    json.dump(res, open("region_concept_checks_v1.json", "w"), indent=1); print(json.dumps(res, indent=1))
    f = font(18)
    im, d = draw_map(0, 0, 95, 63, T); annotate(im, d, 0, 0, T, f)
    for nm, (x, y) in {"PH_Dense Forest": (12, 25), "PH_River and Lake": (61, 25), "PH_Cave": (35, 2), "PH_Hub": (41, 47)}.items(): d.text((x * T, y * T), nm, fill=(255, 255, 255), font=font(20))
    d.text((8, 4), "Region concept layout v1 (96x64 tiles, 16 px/tile). DES layout and rules; ART illustrative obstacle placement; roads 3 tiles; NOT data, NOT painted art.", fill=(255, 255, 255), font=font(18))
    im.save("region_concept_layout_v1.png", optimize=True)
    for nm, box, tp in [("forest", (10, 24, 39, 63), 28), ("river", (60, 24, 87, 59), 28), ("cave", (33, 0, 62, 24), 32), ("hub", (36, 40, 59, 63), 40)]:
        im, d = draw_map(*box, tp, grid=4); annotate(im, d, box[0], box[1], tp, font(16)); im.save(f"habitat_concept_{nm}_v1.png", optimize=True)
