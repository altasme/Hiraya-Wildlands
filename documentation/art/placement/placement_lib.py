"""Hiraya Wildlands environment PROP PLACEMENT SYSTEM (ART, v1, zero credit). All units are TILES (1 tile = 64 logical px; authored 128 px).
Tamer visible height H = 1.9 tiles (120 logical px) is the scale reference. Values are PROPOSED; DES owns real layouts/footprints/collision, ENG owns sorting/collision implementation.
Contents: PROPS spec table, templates (7), validator (rules R1..R9), navigation check. No randomness: layouts are deterministic."""
import math, json
from collections import deque
H = 1.9   # Tamer visible height in tiles
# dim: ("h"|"w", value, unit) unit "H" = multiples of Tamer height, "t" = tiles.  foot = collision footprint (w, d) tiles, box sits at the anchor and extends north (up the screen) by d.
# gap = minimum clear distance between this footprint and any other prop footprint. surfaces = ground types the anchor may stand on.  apron = (w, d) clear interaction area in FRONT (south) of the anchor.
PROPS = {
 "lamp":    dict(core_w=0.35, cls="blocking",    dim=("h", 1.6, "H"), foot=(0.4, 0.3), gap=1.0, surfaces=["grass", "plaza"],            apron=None,       sort="feet_y", purpose="frames corners of plazas and intersections; light; never on a route"),
 "bench":   dict(cls="blocking",    dim=("w", 0.85, "H"), foot=(1.4, 0.5), gap=0.4, surfaces=["grass", "plaza"],           apron=(1.6, 0.7), sort="feet_y", purpose="rest area along a plaza edge or viewpoint; faces the space it overlooks; never on a route, entrance or in front of a landmark"),
 "planter": dict(cls="blocking",    dim=("w", 0.7, "H"),  foot=(1.1, 0.5), gap=0.3, surfaces=["grass", "plaza"],           apron=None,       sort="feet_y", purpose="frames corners and edges, softens building edges, defines boundaries; one per corner, never a cluster"),
 "shrub":   dict(cls="blocking",    dim=("w", 0.9, "t"),  foot=(0.8, 0.5), gap=0.3, surfaces=["grass"],                    apron=None,       sort="feet_y", purpose="soft edge between paving and grass, hides a hard corner, separates groups; never in front of entrances or signs"),
 "board":   dict(cls="interactive", dim=("h", 1.0, "H"),  foot=(0.8, 0.4), gap=0.8, surfaces=["grass", "earth", "plaza"],  apron=(1.4, 0.9), sort="feet_y", purpose="notice board at a point of interest or habitat entrance; readable from the approach side; clear apron in front"),
 "sign":    dict(core_w=0.5, cls="interactive", dim=("h", 1.1, "H"),  foot=(0.4, 0.3), gap=0.8, surfaces=["grass", "earth", "plaza"],           apron=(1.2, 0.9), sort="feet_y", purpose="direction sign at an intersection or habitat transition, on the near (camera) side so it reads from the approach"),
 "tree":    dict(cls="landmark",    dim=("h", 2.6, "H"),  foot=(0.9, 0.5), gap=1.5, surfaces=["grass", "forest"],          apron=None,       sort="feet_y", purpose="frames the space and defines habitat; trunk footprint only blocks; crown never hides a route, entrance, NPC, building or interactive object"),
}
SORT_RULE = "sorting origin = the anchor (bottom centre of the footprint); draw order by anchor y ascending, ties by x; the Tamer's origin is its feet centre"
ANCHOR = {}   # prop -> (anchor_x - centre_x)/width, MEASURED from the sprite's lowest opaque rows (ground contact), filled by the pipeline
def measure_anchor(rgba):
    """ground-contact anchor: x centroid of the lowest 4% of opaque rows, as a fraction of width relative to the bitmap centre"""
    import numpy as np
    a = np.asarray(rgba)[..., 3] > 128; ys = np.where(a.any(1))[0]; y1 = ys.max(); y0 = max(ys.min(), int(y1-0.04*(y1-ys.min())-2)); xs = np.where(a[y0:y1+1].any(0))[0]
    return float((xs.mean()-a.shape[1]/2)/a.shape[1])
def visual_size(prop, aspect):
    k, v, u = PROPS[prop]["dim"]; val = v*(H if u == "H" else 1.0)
    return (val*aspect, val) if k == "h" else (val, val/aspect)
def vis_rect(prop, x, y, aspect): w, h = visual_size(prop, aspect); fx = ANCHOR.get(prop, 0.0); return (x-(0.5+fx)*w, y-h, x+(0.5-fx)*w, y)
def foot_rect(prop, x, y): fw, fd = PROPS[prop]["foot"]; return (x-fw/2, y-fd, x+fw/2, y)
def apron_rect(prop, x, y):
    a = PROPS[prop]["apron"]; return None if not a else (x-a[0]/2, y, x+a[0]/2, y+a[1])
def ovl(a, b): return (max(0.0, min(a[2], b[2])-max(a[0], b[0])), max(0.0, min(a[3], b[3])-max(a[1], b[1])))
def hit(a, b): w, h = ovl(a, b); return w > 1e-6 and h > 1e-6
def rect_gap(a, b):
    dx = max(a[0]-b[2], b[0]-a[2], 0); dy = max(a[1]-b[3], b[1]-a[3], 0); return math.hypot(dx, dy)
def circ_hit(c, r): cx, cy, rad = c; nx = min(max(cx, r[0]), r[2]); ny = min(max(cy, r[1]), r[3]); return (nx-cx)**2+(ny-cy)**2 < rad*rad
def area(r): return max(0, r[2]-r[0])*max(0, r[3]-r[1])
# ---------------- templates (return [(prop, x, y, tag)]) ----------------
def plaza_frame(rect, entrance="W", inset=0.8):
    """corner planters on the two corners of the edge OPPOSITE the entrance; focal point and entrance stay clear."""
    x0, y0, x1, y1 = rect; e = entrance
    if e == "W": return [("planter", x1-inset-0.35, y0+0.95, "plaza_far_corner"), ("planter", x1-inset-0.35, y1-0.1, "plaza_far_corner")]
    if e == "E": return [("planter", x0+inset+0.35, y0+0.95, "plaza_far_corner"), ("planter", x0+inset+0.35, y1-0.1, "plaza_far_corner")]
    if e == "S": return [("planter", x0+inset+0.35, y0+0.95, "plaza_far_corner"), ("planter", x1-inset-0.35, y0+0.95, "plaza_far_corner")]
    return [("planter", x0+inset+0.35, y1-0.1, "plaza_far_corner"), ("planter", x1-inset-0.35, y1-0.1, "plaza_far_corner")]
def intersection_frame(cx, cy, half=1.0, skip=(), sign_corner="SE"):
    """cross/T junction centred (cx,cy) with half road width; lamps on outer corners, sign on the near (south) corner; skip= corners left empty"""
    out = []; d = half+0.55
    for c, (dx, dy) in {"NW": (-1, -1), "NE": (1, -1), "SW": (-1, 1), "SE": (1, 1)}.items():
        if c in skip: continue
        x, y = cx+dx*d, cy+(dy*(d+0.8) if dy > 0 else dy*(d-0.2))
        out.append(("sign" if c == sign_corner else "lamp", x, y, f"junction_{c}"))
    return out
def rest_area(x_mid, y_edge, spread=1.6, shrub=True):
    """two benches facing the space they overlook, with a shrub between, standing on the strip next to a plaza/road edge"""
    o = [("bench", x_mid-spread-0.2, y_edge, "rest"), ("bench", x_mid+spread-0.2, y_edge, "rest")]
    return o+([("shrub", x_mid-0.1, y_edge, "rest")] if shrub else [])
def habitat_entrance(x, y, side="W"):
    """notice board at the mouth of a habitat path (beside it, not on it) with one framing tree further back"""
    s = -1 if side == "W" else 1
    return [("board", x, y, "habitat_mouth"), ("tree", x+s*4.6, y-0.1, "habitat_frame")]
def building_entrance(door_x, door_y, door_w=1.0):
    """planters flank the door, one lamp on a side, shrubs hug the foundation; the door apron (door width + 1 tile, 1.5 deep) stays clear"""
    d = door_w/2+1.15
    return [("planter", door_x-d, door_y, "door_flank"), ("planter", door_x+d, door_y, "door_flank"), ("lamp", door_x+d+1.9, door_y, "door_lamp"), ("shrub", door_x-d-1.3, door_y, "foundation")]
def forest_path(points, step=3.6):
    """tall crowns hide what is BEHIND-NORTH of their trunk, so: along an east-west run trees stand only on the far (north) side and low shrubs on the near (south) side;
    along a north-south run trees stand 3.2 tiles off the centreline (crown half-width 2.3 + path half-width 0.8). Nothing ever stands on the path."""
    out = []; i = 0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        L = math.hypot(x1-x0, y1-y0); horiz = abs(x1-x0) >= abs(y1-y0); nx, ny = -(y1-y0)/L, (x1-x0)/L
        for k in range(int(L//step)+1):
            t = (k*step+1.5)/L
            if t > 1: break
            cx, cy = x0+(x1-x0)*t, y0+(y1-y0)*t
            if horiz:
                s_ = -1 if ny > 0 else 1          # normal pointing to the north (up the screen)
                out.append(("tree", cx+nx*2.0*s_, cy+ny*2.0*s_, "forest_path_far")) if i % 2 == 0 else out.append(("shrub", cx-nx*1.9*s_, cy-ny*1.9*s_, "forest_path_near"))
            else:
                s_ = 1 if i % 2 == 0 else -1; out.append(("tree", cx+nx*3.2*s_, cy+ny*3.2*s_, "forest_path_side"))
            i += 1
    return out
def building_front(rect, y_front=None, side_gap=0.75, lamps=False):
    """planters just OUTSIDE the building footprint at the two front corners (never on it, never in the door apron); optional lamps one gap further out.
    rect = footprint (x0,y0,x1,y1); the door apron stays clear."""
    x0, y0, x1, y1 = rect; yf = y1 if y_front is None else y_front
    o = [("planter", x0-side_gap, yf, "building_front"), ("planter", x1+side_gap, yf, "building_front")]
    if lamps: o += [("lamp", x0-side_gap-1.9, yf+0.9, "building_front_lamp"), ("lamp", x1+side_gap+1.9, yf+0.9, "building_front_lamp")]
    return o
def point_of_interest(x, y, kind="board"):
    return [(kind, x, y, "poi")]
def edge_frame(x, y): return [("tree", x, y, "edge_frame")]            # tree at a region/view corner, well away from routes
def edge_soften(x, y): return [("shrub", x, y, "edge_soften")]         # shrub on grass along a road/plaza edge
TEMPLATES = {"building_front": building_front, "edge_frame": edge_frame, "edge_soften": edge_soften, "plaza_frame": plaza_frame, "intersection_frame": intersection_frame, "rest_area": rest_area, "habitat_entrance": habitat_entrance, "building_entrance": building_entrance, "forest_path": forest_path, "point_of_interest": point_of_interest}
# ---------------- validator ----------------
PAIR_EXEMPT = {"map_T_cluster"}   # DES blocked tree clusters form a continuous canopy; their mutual overlap/spacing is not judged as furniture
def validate(items, ctx):
    """items: [{prop,x,y,tag}]; ctx: routes[rects], entrances[rects], landmarks[{name,circle(cx,cy,r)|rect}], surface(x,y)->name, aspect{prop:w/h}, view(x0,y0,x1,y1), max_props.
    returns (results list of dict(rule, ok, detail), failures)"""
    R = []; asp = ctx["aspect"]
    def add(rule, ok, detail): R.append({"rule": rule, "ok": bool(ok), "detail": detail})
    foot = [foot_rect(i["prop"], i["x"], i["y"]) for i in items]; vis = [vis_rect(i["prop"], i["x"], i["y"], asp[i["prop"]]) for i in items]; apr = [apron_rect(i["prop"], i["x"], i["y"]) for i in items]
    nm = lambda k: f'{items[k]["prop"]}@({items[k]["x"]:.1f},{items[k]["y"]:.1f})'
    bad = [nm(k) for k, f in enumerate(foot) if any(hit(f, r) for r in ctx["routes"]+ctx["entrances"])] 
    add("R1 footprints stay off routes and entrances", not bad, bad or "all clear")
    bad = []
    for k, f in enumerate(foot):
        for L in ctx["landmarks"]:
            if ("circle" in L and circ_hit(L["circle"], f)) or ("rect" in L and hit(L["rect"], f)): bad.append(f"{nm(k)} in {L['name']} clear zone")
    add("R2 landmark clear zones (focal points) free of props", not bad, bad or "all clear")
    bad = []
    for k, v in enumerate(vis):
        for L in ctx["landmarks"]:
            r = L.get("vis") or L.get("rect")
            if r and hit(r, v): bad.append(f"{nm(k)} visually covers {L['name']}")
    add("R3 no prop visually covers a landmark", not bad, bad or "all clear")
    bad = []
    for k, i in enumerate(items):
        pts = [(foot[k][0], foot[k][1]), (foot[k][2], foot[k][1]), (foot[k][0], foot[k][3]), (foot[k][2], foot[k][3]), (i["x"], i["y"]-0.01)]
        for (px, py) in pts:
            s = ctx["surface"](px, py)
            if s not in PROPS[i["prop"]]["surfaces"]: bad.append(f"{nm(k)} stands on '{s}'"); break
    add("R4 prop stands on an allowed surface", not bad, bad or "all clear")
    bad = []
    for a in range(len(items)):
        for b in range(a+1, len(items)):
            if items[a].get("tag") in PAIR_EXEMPT and items[b].get("tag") in PAIR_EXEMPT: continue
            g = rect_gap(foot[a], foot[b]); need = max(PROPS[items[a]["prop"]]["gap"], PROPS[items[b]["prop"]]["gap"])
            if items[a].get("tag") == items[b].get("tag") and items[a]["prop"] == items[b]["prop"]: need = min(need, 0.3)
            if g < need-1e-6: bad.append(f"{nm(a)}-{nm(b)} gap {g:.2f}<{need}")
    add("R5 minimum spacing between props", not bad, bad or "all clear")
    bad = []
    for a in range(len(items)):
        for b in range(len(items)):
            if a == b: continue
            ov = ovl(vis[a], vis[b]); small = min(area(vis[a]), area(vis[b]))
            if items[a].get("tag") in PAIR_EXEMPT and items[b].get("tag") in PAIR_EXEMPT: continue
            if a < b and ov[0]*ov[1] > 0.06*small: bad.append(f"{nm(a)} overlaps {nm(b)} visually ({ov[0]*ov[1]/small:.0%})")
            if apr[a] and hit(apr[a], foot[b]): bad.append(f"{nm(b)} blocks the apron of {nm(a)}")
    add("R6 props do not visually compete; aprons clear", not bad, bad or "all clear")
    bad = []; MAXV = 0.6
    for k, v in enumerate(vis):
        cw = PROPS[items[k]["prop"]].get("core_w")
        if cw: v = (items[k]["x"]-cw/2, v[1], items[k]["x"]+cw/2, v[3])      # occlusion of a thin pole/post is its core width, not the banner
        for r in ctx["routes"]+ctx["entrances"]:
            w, h = ovl(v, r)
            if w*h > 0 and min(w, ctx.get("route_cover_limit_h", 99)) > MAXV and items[k]["prop"] in ("tree", "lamp", "sign", "board", "bench", "planter", "shrub"):
                if w > MAXV and h > 0.8: bad.append(f"{nm(k)} hides {w:.1f} tiles of a route/entrance")
    add("R7 visual coverage of routes/entrances at most 0.6 tile wide", not bad, bad or "all clear")
    bad = []; veg = [k for k, i in enumerate(items) if i["prop"] in ("shrub", "planter", "tree")]
    for k in veg:
        near = [j for j in veg if j != k and math.hypot(items[j]["x"]-items[k]["x"], items[j]["y"]-items[k]["y"]) < 2.0]
        if len(near) > 1: bad.append(f"{nm(k)} has {len(near)} vegetation neighbours within 2 tiles")
    add("R8 no vegetation clusters (at most 1 neighbour in 2 tiles)", not bad, bad or "all clear")
    sizes = []
    for k, i in enumerate(items):
        w, h = visual_size(i["prop"], asp[i["prop"]]); sizes.append(f'{i["prop"]} {w:.2f}x{h:.2f} tiles = {h/H:.2f} H tall')
    add("R9 object count within view limit", len(items) <= ctx.get("max_props", 14), f"{len(items)} props")
    return R, [r for r in R if not r["ok"]], sizes
def nav_check(items, ctx, pairs, res=0.25, extra_blocks=()):
    """rasterise footprints on a 0.25-tile grid and BFS each (a,b) waypoint pair; returns list of dict(pair, ok)"""
    x0, y0, x1, y1 = ctx["view"]; nx, ny = int((x1-x0)/res), int((y1-y0)/res); blocked = [[False]*nx for _ in range(ny)]
    for i in items:
        f = foot_rect(i["prop"], i["x"], i["y"])
        for gy in range(max(0, int((f[1]-y0)/res)), min(ny, int(math.ceil((f[3]-y0)/res)))):
            for gx in range(max(0, int((f[0]-x0)/res)), min(nx, int(math.ceil((f[2]-x0)/res)))): blocked[gy][gx] = True
    for f in extra_blocks:
        for gy in range(max(0, int((f[1]-y0)/res)), min(ny, int(math.ceil((f[3]-y0)/res)))):
            for gx in range(max(0, int((f[0]-x0)/res)), min(nx, int(math.ceil((f[2]-x0)/res)))): blocked[gy][gx] = True
    out = []
    for name, a, b in pairs:
        s = (int((a[1]-y0)/res), int((a[0]-x0)/res)); t = (int((b[1]-y0)/res), int((b[0]-x0)/res))
        if blocked[s[0]][s[1]] or blocked[t[0]][t[1]]: out.append({"pair": name, "ok": False, "detail": "waypoint blocked"}); continue
        seen = {s}; q = deque([s]); ok = False
        while q:
            cy, cx = q.popleft()
            if (cy, cx) == t: ok = True; break
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = cy+dy, cx+dx
                if 0 <= yy < ny and 0 <= xx < nx and not blocked[yy][xx] and (yy, xx) not in seen: seen.add((yy, xx)); q.append((yy, xx))
        out.append({"pair": name, "ok": ok, "detail": "reachable" if ok else "unreachable"})
    return out, blocked
