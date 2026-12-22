"""E1 zero-credit composition + validation. World authored at 128 px/tile (17x9 tiles = 2176x1152), shown at gameplay scale 1920 px wide (K=1920/1088).
Layout is a TEST LAYOUT of ART's own (not a DES map). Props/Tamer/Beasts are pasted for scale and readability only."""
import numpy as np, json, glob, os, cv2, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, label
import e1_lib as L
ROOT = "/home/user/Hiraya-Wildlands"; OUT = ROOT + "/documentation/art/overworld/e1_ground_road"; os.makedirs(OUT, exist_ok=True); os.makedirs("cut/decals", exist_ok=True)
T = 128; GW, GH = 17, 9; WW, WH = GW*T, GH*T; K = 1920/1088; f = ImageFont.load_default()
def ld(n): return np.asarray(Image.open(f"cut/tile_{n}_final.png").convert("RGB"), float)
TILES = {k: ld(k) for k in ("GRASS_A", "GRASS_B", "FOREST", "EARTH", "PAVER_A")}
def tile_at(t, W, H, ox=0, oy=0):
    h, w = t.shape[:2]; ys = (np.arange(H)+oy) % h; xs = (np.arange(W)+ox) % w; return t[ys][:, xs]
def noise(W, H, sigma, seed):
    r = np.random.RandomState(seed).randn(H, W); n = gf(r, sigma); return n/ (n.std()+1e-9)
def sstep(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ground_field(W, H, seed=7):
    """grass family only: A/B blended by a low-frequency mask at non-commensurate offsets + macro colour/density variation"""
    A = tile_at(TILES["GRASS_A"], W, H, 0, 0); B = tile_at(TILES["GRASS_B"], W, H, 313, 171)
    w = sstep(noise(W, H, 110, seed), -0.35, 0.35)[..., None]; g = A*(1-w)+B*w
    n2 = noise(W, H, 190, seed+1)[..., None]; g = g*(1+0.045*n2); g[..., 0] *= (1+0.02*n2[..., 0]); g[..., 2] *= (1-0.02*n2[..., 0])
    return g
# ---------- layout (test) ----------
ROWS = [".......##........", ".......#########.", ".......###..####.", ".......#########.", ".......##........", "###############..", "###############..", ".......##....##..", ".......##....##.."]
ROWS = [r.ljust(GW, ".") for r in ROWS]; grid = np.array([[c == "#" for c in r] for r in ROWS])
def build_world(with_decals=True, seed=11):
    W, H = WW, WH; g = ground_field(W, H)
    # earth path (polyline, noisy edge) and forest floors (soft ellipses) with wide noisy blends
    pm = np.zeros((H, W), np.uint8); pts = np.array([[0, 2.4], [2.5, 2.1], [5.0, 2.6], [7.4, 2.4]])*T
    cv2.polylines(pm, [pts.astype(np.int32)], False, 255, int(1.3*T)); de = edt(pm > 0) - edt(pm == 0)
    nz = noise(W, H, 24, seed+5)*14; earth_w = sstep(de+nz, -10, 14)
    ell = np.zeros((H, W), np.uint8); cv2.ellipse(ell, (int(3*T), int(8.0*T)), (int(3.3*T), int(1.55*T)), 0, 0, 360, 255, -1); cv2.ellipse(ell, (int(15.7*T), int(0.4*T)), (int(2.4*T), int(1.7*T)), 0, 0, 360, 255, -1)
    df = edt(ell > 0) - edt(ell == 0); forest_w = sstep(df+noise(W, H, 40, seed+6)*30, -30, 40)
    E = tile_at(TILES["EARTH"], W, H, 120, 60); Fo = tile_at(TILES["FOREST"], W, H, 40, 200)
    g = g*(1-forest_w[..., None]) + Fo*forest_w[..., None]; g = g*(1-earth_w[..., None]) + E*earth_w[..., None]
    # road assembly from the shipped atlases
    idx = json.load(open("cut/road/road_autotile_index.json")); am = np.asarray(Image.open("cut/road/road_mask_atlas.png"), float)/255; ao = np.asarray(Image.open("cut/road/road_kerb_overlay_atlas.png"), float)
    M = np.zeros((H, W)); OV = np.zeros((H, W, 4)); OV[..., :3] = 0
    pad = np.pad(grid, 1, mode="edge")
    for y in range(GH):
        for x in range(GW):
            if not grid[y, x]: continue
            c = L.case_of(pad, x+1, y+1); e = idx["index"][str(c)]; sy, sx = e["y"], e["x"]
            M[y*T:(y+1)*T, x*T:(x+1)*T] = am[sy:sy+T, sx:sx+T]; OV[y*T:(y+1)*T, x*T:(x+1)*T] = ao[sy:sy+T, sx:sx+T]
    P = tile_at(TILES["PAVER_A"], W, H, 0, 0); pn = noise(W, H, 90, seed+9)[..., None]; pf = noise(W, H, 15, seed+10)[..., None]; P = P*(1+0.035*pn+0.04*pf); P[..., 0] *= (1+0.015*pn[..., 0]); P[..., 2] *= (1-0.015*pn[..., 0])
    out = g*(1-M[..., None]) + P*M[..., None]
    a = OV[..., 3:4]/255; out = out*(1-a) + OV[..., :3]*a
    return out, M, earth_w, forest_w, g
def key(img_path, minarea=3500):
    a = np.asarray(Image.open(img_path).convert("RGB"), float); d = np.abs(a-np.array([255, 0, 255])).sum(2)
    alpha = np.clip((d-80)/120, 0, 1); lab, n = label(gf(alpha, 1.2) > 0.3); spr = []
    # despill magenta edge
    rgb = a.copy(); sp = np.clip(1-d/260, 0, 1)[..., None]; rgb = rgb*(1-0.0*sp)
    for i in range(1, n+1):
        ys, xs = np.where(lab == i)
        if len(ys) < minarea: continue
        y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; m = (lab[y0:y1, x0:x1] == i)
        al = alpha[y0:y1, x0:x1]*m; im = np.dstack([rgb[y0:y1, x0:x1], al*255]); spr.append((x0, y0, Image.fromarray(im.astype(np.uint8), "RGBA")))
    return spr
def satscale(im, s=0.85):
    a = np.asarray(im).astype(float); g = a[..., :3].mean(2, keepdims=True); a[..., :3] = g+(a[..., :3]-g)*s; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
def decals(name):
    sp = key(glob.glob(f"raw_E1_{name}_*.png")[0]); sp.sort(key=lambda t: (round(t[1]/120), t[0])); out = [satscale(s[2]) for s in sp]
    for i, s in enumerate(out): s.save(f"cut/decals/{name}_{i:02d}.png")
    return out
DA, DB, KB = decals("DECALS_A"), decals("DECALS_B"), decals("KERB")
KT = KB[-6:] if len(KB) >= 6 else KB       # grass tufts are the last 6 pieces of the kerb sheet (bottom row)
MED = satscale(key(glob.glob("raw_E1_MEDALLION_*.png")[0], 20000)[0][2], 0.92)
print("decals A", len(DA), "B", len(DB), "kerb pieces", len(KB))
def paste(canvas, im, cx, by, wpx):
    s = wpx/im.width; im2 = im.resize((max(2, round(im.width*s)), max(2, round(im.height*s))), Image.LANCZOS); x, y = int(cx-im2.width/2), int(by-im2.height)
    canvas.alpha_composite(im2, (x, y)); return im2
def poisson(rng, n, minsp, allow, dens=None, same=None, nvar=1, tries=20000):
    pts = []; H, W = allow.shape
    for _ in range(tries):
        if len(pts) >= n: break
        x, y = rng.randrange(80, W-80), rng.randrange(80, H-40)
        if allow[y, x] < 0.5: continue
        if dens is not None and rng.random() > dens[y, x]: continue
        v = rng.randrange(nvar)
        if any((p[0]-x)**2+(p[1]-y)**2 < minsp**2 for p in pts): continue
        if same and any(p[2] == v and (p[0]-x)**2+(p[1]-y)**2 < same**2 for p in pts): continue
        pts.append((x, y, v))
    return pts
def scatter_all(out, M, earth_w, forest_w, seed=3, block=None):
    rng = random.Random(seed); H, W = M.shape; cv = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")
    dist_road = edt(M < 0.5); free = ((M < 0.5) & (earth_w < 0.15) & (forest_w < 0.15) & (dist_road > 36)).astype(float)
    if block is not None: free = free*(1-block)
    dens = np.clip(0.25+0.9*sstep(noise(W, H, 130, seed+30), 0.2, 1.2), 0, 1)            # flowers/clover only in patches
    fl = poisson(rng, 9, 5.0*T*0.5, free, dens, same=6*T, nvar=5); cl = poisson(rng, 5, 2.6*T*0.5, free, dens, same=6*T, nvar=4)
    placed = {"flowers": [], "clover": [], "weeds": []}
    for x, y, v in fl: paste(cv, DA[v], x, y, 0.42*T*(0.9+0.2*rng.random())); placed["flowers"].append((x, y, v))
    for x, y, v in cl: paste(cv, DA[5+v], x, y, 0.40*T*(0.9+0.2*rng.random())); placed["clover"].append((x, y, 5+v))
    tf = poisson(rng, 12, 1.6*T, free, None, same=4*T, nvar=5)
    for x, y, v in tf: paste(cv, DA[9+v], x, y, 0.30*T*(0.9+0.25*rng.random()))
    # stones/pebbles near the earth path, leaf litter + twigs + moss + mushrooms in the forest, pebbles along kerb-free earth edges
    ep = ((earth_w > 0.3) & (M < 0.5)).astype(float); st = poisson(rng, 16, 0.55*T, ep, None, same=2*T, nvar=8)
    for x, y, v in st: paste(cv, DB[v], x, y, 0.19*T*(0.8+0.5*rng.random()))
    fp = ((forest_w > 0.5) & (M < 0.5)).astype(float); lv = poisson(rng, 14, 0.7*T, fp, None, same=2.5*T, nvar=6)
    for x, y, v in lv: paste(cv, DB[8+v], x, y, 0.3*T*(0.8+0.4*rng.random()))
    tw = poisson(rng, 6, 1.0*T, fp, None, same=2.5*T, nvar=4)
    for x, y, v in tw: paste(cv, DB[14+v], x, y, 0.42*T)
    mo = poisson(rng, 8, 0.9*T, fp, None, same=2.5*T, nvar=5)
    for x, y, v in mo: paste(cv, DB[18+v], x, y, 0.34*T*(0.8+0.4*rng.random()))
    # grass tufts hugging the kerb on the grass side (breaks the clean line, "grass overlapping the kerb")
    sdg = edt(M > 0.5) - edt(M <= 0.5); band = ((sdg < -3) & (sdg > -9) & (earth_w < 0.2) & (forest_w < 0.3)).astype(float); kt = poisson(rng, 14, 1.4*T, band, None, same=3*T, nvar=len(KT))
    for x, y, v in kt: paste(cv, KT[v], x, y+6, 0.26*T*(0.85+0.3*rng.random()))
    return np.asarray(cv.convert("RGB"), float), placed

# ================= render + validation =================
if __name__ == "__main__":
    SD = ROOT + "/documentation/art/source/direction_test_beast_match/cut"
    def grade_note(): pass
    spr = {n: Image.open(f"{SD}/dt_{n}_graded.png").convert("RGBA") for n in ("tree", "shrub", "lamp", "bench", "planter", "board", "sign")}
    H0 = 120.0; TG = {"tree": ("h", 2.6*H0), "shrub": ("w", 1.2*64), "lamp": ("h", 1.6*H0), "bench": ("w", 1.3*H0), "planter": ("w", 1.0*H0), "board": ("h", 1.2*H0), "sign": ("h", 1.1*H0)}
    def sized(n): im = spr[n]; k, v = TG[n]; s = (v/im.height if k == "h" else v/im.width)*K; return im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    def shadow(w, h, a=80):
        sh = Image.new("RGBA", (int(w*1.5), int(h*1.6)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([w*.15, h*.5, w*1.25, h*1.4], fill=(30, 25, 40, a)); return sh.filter(ImageFilter.GaussianBlur(max(3, w*.035)))
    def beast(i): return Image.open(f"{ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA")
    tam = Image.open(ROOT+"/client/assets/world/placeholder/world_ph__tamer_sheet.png").convert("RGBA").crop((0, 0, 96, 144)); tam = tam.resize((round(96*K), round(144*K)), Image.LANCZOS)
    out, M, ew, fw, g0 = build_world(); out2, placed = scatter_all(out, M, ew, fw)
    # medallion on the plaza centre (tile 12.0, 2.5), 2 tiles across
    cv = Image.fromarray(np.clip(out2, 0, 255).astype(np.uint8)).convert("RGBA"); mm = MED.resize((2*T, round(2*T*MED.height/MED.width)), Image.LANCZOS); cv.alpha_composite(mm, (int(13.5*T-mm.width/2), int(2.5*T-mm.height/2)))
    world = cv.convert("RGB"); world.save("cut/e1_world_17x9_authored.png")
    TS = 1920/GW    # screen px per tile
    def to_screen(w): return w.resize((1920, round(WH*1920/WW)), Image.LANCZOS)
    def frame(w, caption, props=True, grey=False, name="x.png"):
        s = to_screen(w).convert("RGBA"); full = Image.new("RGBA", (1920, 1080), (0, 0, 0, 255)); oy = 31; full.alpha_composite(s, (0, oy))
        rects = []
        def put(n, tx, ty, sh=True):
            im = sized(n); cx, b = tx*TS, oy+ty*TS
            if sh: full.alpha_composite(shadow(im.width, max(14, im.height//6)), (int(cx-im.width*.75), int(b-max(14, im.height//6)*1.15)))
            full.alpha_composite(im, (int(cx-im.width/2), int(b-im.height)))
        if props:
            put("tree", 15.6, 8.8); put("shrub", 14.3, 4.9); put("shrub", 5.9, 4.7); put("lamp", 9.2, 4.0); put("lamp", 15.4, 4.0); put("lamp", 6.75, 4.6); put("bench", 11.0, 3.25); put("planter", 12.4, 7.9); put("board", 4.2, 3.2); put("sign", 16.1, 6.4)
            full.alpha_composite(shadow(tam.width, 28), (int(8.0*TS-tam.width*.75), int(oy+4.6*TS-24))); tx0, ty0 = int(8.0*TS-tam.width/2), int(oy+4.75*TS-tam.height); full.alpha_composite(tam, (tx0, ty0)); rects.append(("Tamer on pavers", tx0, ty0, tam.width, tam.height))
            for n, cx, cy, sc in ((2, 4.0, 6.7, .50), (1, 11.0, 8.2, .62), (3, 2.3, 8.7, .42), (4, 1.6, 2.65, .46)):
                try: bm = beast(n)
                except Exception: continue
                bm = bm.resize((round(bm.width*sc), round(bm.height*sc)), Image.LANCZOS); bx, by = int(cx*TS-bm.width/2), int(oy+cy*TS-bm.height); full.alpha_composite(shadow(bm.width, 40), (int(cx*TS-bm.width*.75), int(oy+cy*TS-36))); full.alpha_composite(bm, (bx, by)); rects.append((f"Beast {n}", bx, by, bm.width, bm.height))
        d = ImageDraw.Draw(full); d.rectangle([0, 0, 1920, 28], fill=(0, 0, 0, 255)); d.text((12, 9), caption, fill=(255, 255, 255, 255), font=f)
        im = full.convert("RGB"); im = im.convert("L").convert("RGB") if grey else im; im.save(f"{OUT}/{name}", optimize=True); return im, rects, full
    cap = "E1 ground + road: assembled 17x9 gameplay scale (ART test layout, not a DES map). Props/Tamer/Beasts pasted for scale and readability only. 9 of 15 credits used for generation; zero-credit processing."
    im_full, rects, full = frame(world, cap, True, False, "e1_assembled_17x9_1920x1080.png")
    frame(world, "E1 ground and road ONLY (no props), gameplay scale 17x9.", False, False, "e1_ground_road_only_1920x1080.png")
    frame(world, "GREYSCALE hierarchy check of the E1 composition.", True, True, "e1_assembled_greyscale.png")
    json.dump({"rects": rects, "placed": {k: len(v) for k, v in placed.items()}}, open("cut/e1_compose_info.json", "w"))
    print("rects", [(r[0], r[1:]) for r in rects], "placed", {k: len(v) for k, v in placed.items()})
