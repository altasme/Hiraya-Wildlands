"""HUB composition preview on the REAL DES hub (region_ph_01 tilemap v1, read-only): hub rect x40-55,y46-58. Zero credits, existing E1 ground/road + placement system + earlier graded props.
Everything not yet produced in the approved direction is a labelled PLACEHOLDER. The plaza and all prop footprints are PROPOSED (DES decides). Output is an offline PNG, NOT a Godot render."""
import sys, json, math; sys.path.insert(0, "../../placement")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import label as sclabel, distance_transform_edt as edt
import compose_e1 as C, placement_lib as P, e1_lib as L
ROOT = C.ROOT; OUT = ROOT+"/documentation/art/overworld/hub_composition_preview"; import os; os.makedirs(OUT, exist_ok=True)
rows = [l.rstrip("\n") for l in open(ROOT+"/documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt") if len(l.rstrip("\n")) == 96]
X0, Y0, GW, GH = 38, 44, 20, 16; T = 128; WW, WH = GW*T, GH*T
def let(x, y): return rows[Y0+y][X0+x]
# ---- map classification (read only) ----
road = np.zeros((GH, GW), bool); blocked = np.zeros((GH, GW), bool); tree = np.zeros((GH, GW), bool); water = np.zeros((GH, GW), bool); forest = np.zeros((GH, GW), bool)
for y in range(GH):
    for x in range(GW):
        c = let(x, y); road[y, x] = c == "="; tree[y, x] = c == "T"; water[y, x] = c == "~"; forest[y, x] = c in "fT"; blocked[y, x] = c in "#T~CG"
# PROPOSED plaza (decoration; a paved surface does not change collision): inside the hub rect, south of the Tamer Center, around spawn (48,51) and entrance (46,50)
PL = (42, 50, 54, 56)    # absolute tile rect x0,y0,x1,y1
plaza = np.zeros((GH, GW), bool); plaza[PL[1]-Y0:PL[3]-Y0, PL[0]-X0:PL[2]-X0] = True
grid = road | plaza
TC = (44, 47, 48, 50)    # DES footprint 4x3 (absolute)
MEDC = (48.0, 53.4)      # medallion centre (absolute tile coords), PROPOSED focal landmark
def rel(x, y): return (x-X0, y-Y0)
# ---- ground world ----
W, H = WW, WH; g = C.ground_field(W, H, seed=21)
fw = np.kron(forest.astype(float), np.ones((T, T))); fw = C.gf(fw, 40); Fo = C.tile_at(C.TILES["FOREST"], W, H, 40, 200); g = g*(1-C.sstep(fw, 0.35, 0.8)[..., None]*0.9)+Fo*(C.sstep(fw, 0.35, 0.8)[..., None]*0.9)
idx = json.load(open("cut/road/road_autotile_index.json")); am = np.asarray(Image.open("cut/road/road_mask_atlas.png"), float)/255; ao = np.asarray(Image.open("cut/road/road_kerb_overlay_atlas.png"), float)
M = np.zeros((H, W)); OV = np.zeros((H, W, 4)); pad = np.pad(grid, 1, mode="edge")
for y in range(GH):
    for x in range(GW):
        if grid[y, x]:
            e = idx["index"][str(L.case_of(pad, x+1, y+1))]; M[y*T:(y+1)*T, x*T:(x+1)*T] = am[e["y"]:e["y"]+T, e["x"]:e["x"]+T]; OV[y*T:(y+1)*T, x*T:(x+1)*T] = ao[e["y"]:e["y"]+T, e["x"]:e["x"]+T]
Pv = C.tile_at(C.TILES["PAVER_A"], W, H, 0, 0); pn = C.noise(W, H, 90, 5)[..., None]; pf = C.noise(W, H, 15, 6)[..., None]; Pv = Pv*(1+0.035*pn+0.04*pf)
out0 = g*(1-M[..., None])+Pv*M[..., None]; a = OV[..., 3:4]/255; out0 = out0*(1-a)+OV[..., :3]*a
# ---- props from templates (absolute tile coords) ----
SD = ROOT+"/documentation/art/source/direction_test_beast_match/cut"
SPR = {n: Image.open(f"{SD}/dt_{n}_graded.png").convert("RGBA") for n in ("tree", "shrub", "lamp", "bench", "planter", "board", "sign")}
ASP = {n: im.width/im.height for n, im in SPR.items()}
for n, im in SPR.items(): P.ANCHOR[n] = P.measure_anchor(im)
items = []
for t in (P.plaza_frame(PL, "N"), P.building_front((44, 47, 48, 50), 50.0, 0.75), [("lamp", 42.3, 53.0, "plaza_end"), ("lamp", 53.7, 53.0, "plaza_end")], P.rest_area(51.7, 49.9, 1.05, shrub=False), P.point_of_interest(41.5, 50.6, "sign")):
    items += [dict(prop=p, x=round(x, 2), y=round(y, 2), tag=tg) for p, x, y, tg in t]
# trees on map T clusters (DES collision clusters: art may redraw), greedy 2.4 spacing
lab, n = sclabel(tree); tr = []
for yy, xx in sorted(zip(*np.where(tree))):
    cx, cy = X0+xx+0.1, Y0+yy+1.0
    if all(math.hypot(cx-a, cy-b) > 2.4 for a, b in tr): tr.append((cx, cy))
for cx, cy in tr: items.append(dict(prop="tree", x=round(cx, 2), y=round(cy, 2), tag="map_T_cluster"))
mapfoot = []   # map-blocked rects (absolute) used by validator/nav
for y in range(GH):
    for x in range(GW):
        if blocked[y, x] and not tree[y, x]: mapfoot.append((X0+x, Y0+y, X0+x+1, Y0+y+1))
dirs = []
TCbox = (44, 47, 48, 50); ctx = dict(aspect=ASP, view=(X0, Y0, X0+GW, Y0+GH), max_props=40,
    routes=[(47, 44, 50, 48), (40, 51, 42, 54), (54, 47, 58, 52)], entrances=[(44.8, 50, 47.6, 51.6), (47.5, 51, 49.5, 52.3)],
    landmarks=[dict(name="plaza medallion", circle=(MEDC[0], MEDC[1], 1.4), vis=(MEDC[0]-1, MEDC[1]-1, MEDC[0]+1, MEDC[1]+1)), dict(name="Tamer Center", rect=TCbox)])
def surface(x, y):
    xi, yi = int(x-X0), int(y-Y0)
    if not (0 <= xi < GW and 0 <= yi < GH): return "grass"
    if blocked[yi, xi] and not tree[yi, xi]: return "blocked"
    if PL[0] <= x <= PL[2] and PL[1] <= y <= PL[3]: return "plaza"
    if road[yi, xi]: return "route"
    return "forest" if forest[yi, xi] else "grass"
ctx["surface"] = surface
RES, FAIL, SIZES = P.validate(items, ctx)
WAY = [("spawn to Tamer Center door", (48.5, 51.5), (46.0, 50.6)), ("spawn to medallion", (48.5, 51.5), (48.0, 53.6)), ("spawn to plaza SW corner", (48.5, 51.5), (43.0, 54.7)), ("spawn to plaza SE corner", (48.5, 51.5), (53.0, 54.7)),
       ("north road to spawn", (48.5, 45.0), (48.5, 51.5)), ("west road to plaza", (40.5, 52.5), (44.0, 52.5)), ("east road to plaza", (56.5, 49.5), (52.5, 52.5)), ("spawn to rest area bench apron", (48.5, 51.5), (51.3, 50.4))]
NAV, BLK = P.nav_check(items, ctx, WAY, extra_blocks=mapfoot+[TC])
# nav_check takes view origin from ctx['view'], waypoints are absolute
print("FAIL:", [(r["rule"], r["detail"]) for r in FAIL]); print("NAV:", [(n_["pair"], n_["ok"]) for n_ in NAV])
json.dump(dict(window=[X0, Y0, GW, GH], plaza_proposed=PL, medallion=MEDC, items=items, rules=RES, nav=NAV), open(f"{OUT}/hub_preview_validation.json", "w"), indent=1)
# ---- render world ----
blk = np.zeros((H, W))
for i in items:
    for r in (P.foot_rect(i["prop"], i["x"], i["y"]), P.apron_rect(i["prop"], i["x"], i["y"]) or (0, 0, 0, 0)): blk[max(0, int((r[1]-Y0-0.3)*T)):max(0, int((r[3]-Y0+0.3)*T)), max(0, int((r[0]-X0-0.3)*T)):max(0, int((r[2]-X0+0.3)*T))] = 1
blk[int((MEDC[1]-Y0-1.5)*T):int((MEDC[1]-Y0+1.5)*T), int((MEDC[0]-X0-1.5)*T):int((MEDC[0]-X0+1.5)*T)] = 1; blk[(np.kron(blocked, np.ones((T, T))) > 0)] = 1
ew = np.zeros((H, W)); fwm = C.sstep(fw, 0.35, 0.8)
out, placed = C.scatter_all(out0, M, ew, fwm, block=blk)
cv = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA"); mm = C.MED.resize((2*T, round(2*T*C.MED.height/C.MED.width)), Image.LANCZOS); cv.alpha_composite(mm, (int((MEDC[0]-X0)*T-mm.width/2), int((MEDC[1]-Y0)*T-mm.height/2)))
world = cv.convert("RGB")
def sp(i, ts):
    w, h = P.visual_size(i["prop"], ASP[i["prop"]]); return SPR[i["prop"]].resize((round(w*ts), round(h*ts)), Image.LANCZOS)
def shadow(w, h, a=80):
    sh = Image.new("RGBA", (int(w*1.5), int(h*1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w*.15, h*.5, w*1.25, h*1.4], fill=(30, 25, 40, a)); return sh.filter(ImageFilter.GaussianBlur(max(2, w*.035)))
def draw_scene(ts, crop=None, caption="", name="x.png", grey=False, label_pending=True):
    full = world.resize((int(WW*ts/T), int(WH*ts/T)), Image.LANCZOS).convert("RGBA"); d = ImageDraw.Draw(full)
    # water placeholder
    for y in range(GH):
        for x in range(GW):
            if water[y, x]: d.rectangle([x*ts, y*ts, (x+1)*ts, (y+1)*ts], fill=(70, 130, 190, 255))
    # Tamer Center placeholder envelope (visual size TBD): footprint + 3 tiles above, front-facing
    tx0, ty0 = (TC[0]-X0)*ts, (TC[1]-Y0)*ts; tx1, ty1 = (TC[2]-X0)*ts, (TC[3]-Y0)*ts
    d.rectangle([tx0-ts*1.0, ty0-ts*3.2, tx1+ts*1.0, ty1], fill=(120, 110, 120, 255), outline=(255, 255, 255, 255), width=2)
    d.rectangle([tx0, ty0, tx1, ty1], outline=(255, 90, 90, 255), width=2); d.text((tx0-ts*0.9, ty0-ts*3.1), "TAMER CENTER  PLACEHOLDER\n(approved art not produced yet;\nfootprint 4x3 = red box, DES)", fill=(255, 255, 255, 255))
    lst = sorted([dict(i=i, y=i["y"], x=i["x"]) for i in items], key=lambda q: (q["y"], q["x"]))
    for q in lst:
        i = q["i"]; im = sp(i, ts); cx, b = (i["x"]-X0)*ts, (i["y"]-Y0)*ts; fx = P.ANCHOR.get(i["prop"], 0.0)
        full.alpha_composite(shadow(im.width*0.8, max(8, im.height//7)), (int(cx-im.width*.6), int(b-max(8, im.height//7)*1.15))); full.alpha_composite(im, (int(cx-(0.5+fx)*im.width), int(b-im.height)))
    if label_pending:
        for (nx_, ny_, t_) in ((45.5, 53.0, "ambient NPC slot (PROPOSED, DES)"), (51.3, 54.6, "ambient NPC slot (PROPOSED, DES)")):
            x_, y_ = (nx_-X0)*ts, (ny_-Y0)*ts; d.ellipse([x_-8, y_-8, x_+8, y_+8], outline=(255, 255, 0, 255), width=2); d.text((x_+10, y_-6), t_, fill=(255, 255, 0, 255))
    if crop: full = full.crop(crop)
    return full
if __name__ == "__main__":
    ts = 64; ov = draw_scene(ts); dd = ImageDraw.Draw(ov); ov.convert("RGB").save(f"{OUT}/hub_overview_20x16_tiles.png")
    # gameplay-scale 17x9 view around the spawn: tiles x 40..57, y 46..55; scale 112.94 px per tile
    gts = 1920/17; full = draw_scene(gts); cx0, cy0 = int((40-X0)*gts), int((46-Y0)*gts); view = full.crop((cx0, cy0, cx0+1920, cy0+int(9*gts)))
    G = Image.new("RGBA", (1920, 1080), (0, 0, 0, 255)); G.alpha_composite(view, (0, 31)); dg = ImageDraw.Draw(G); dg.rectangle([0, 0, 1920, 28], fill=(0, 0, 0, 255)); dg.text((12, 9), "HUB composition preview, gameplay scale 17x9 (tiles x40-56, y46-54 of the REAL DES hub). Offline PNG, NOT a Godot render. Plaza, props, medallion PROPOSED; Tamer Center art pending.", fill=(255, 255, 255, 255))
    G.convert("RGB").save(f"{OUT}/hub_gameplay_view_17x9_1920x1080.png"); G.convert("L").convert("RGB").save(f"{OUT}/hub_gameplay_view_greyscale.png")
