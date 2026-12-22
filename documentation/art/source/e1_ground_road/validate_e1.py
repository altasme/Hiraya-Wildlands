"""E1 validation (zero credit): previews, module table, seam/periodicity, greyscale readability, Beast comparison. Writes images + e1_metrics.json."""
import numpy as np, json, glob, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf, binary_dilation as dil, binary_erosion as ero
import compose_e1 as C
import e1_lib as L
OUT = C.OUT; f = ImageFont.load_default(); R = {}
def luma(a): return 0.299*a[..., 0]+0.587*a[..., 1]+0.114*a[..., 2]
def sat(a): a = a/255.0; mx = a.max(2); mn = a.min(2); return np.where(mx > 0, (mx-mn)/np.maximum(mx, 1e-6), 0)
def label(im, t, xy=(6, 4)): ImageDraw.Draw(im).text(xy, t, fill=(255, 255, 255), font=f)
# ---- 1. individual previews: tiles with 2x2 repeat ----
names = ["GRASS_A", "GRASS_B", "FOREST", "EARTH", "PAVER_A"]; sheet = Image.new("RGB", (1920, 1000), (40, 44, 40)); x = 8
for k in names:
    t = Image.open(f"cut/tile_{k}_final.png"); w, h = t.size; r = Image.new("RGB", (2*w, 2*h)); [r.paste(t, (i*w, j*h)) for i in (0, 1) for j in (0, 1)]
    r = r.resize((int(2*w*0.205), int(2*h*0.205)), Image.LANCZOS); sheet.paste(r, (x, 24)); label(sheet, f"{k} {w}x{h}px ({w/128:.1f}x{h/128:.1f} tiles) 2x2 repeat", (x, 8)); x += r.width+8
# decal sheets + kerb pieces + medallion
y0 = 330; label(sheet, "decals A (flowers, clover, tufts, weeds) / decals B (stones, leaves, twigs, moss, mushrooms) / kerb stones + arcs + tufts (all keyed, individual files in cut/decals)", (8, y0-14))
xx = 8
for nm, lst, sc in (("A", C.DA, 0.30), ("B", C.DB, 0.30), ("K", C.KB, 0.30)):
    row = 0
    for im in lst:
        s = im.resize((max(2, int(im.width*sc)), max(2, int(im.height*sc))), Image.LANCZOS)
        if xx+s.width > 1910: xx = 8; row += 1
        bg = Image.new("RGBA", s.size, (120, 150, 100, 255)); bg.alpha_composite(s); sheet.paste(bg.convert("RGB"), (xx, y0+row*86+ (0 if nm == "A" else 0))); xx += s.width+4
    xx = 8; y0 += (row+1)*86+24
sheet.save(f"{OUT}/e1_individual_assets.png"); 
M = Image.new("RGB", (1000, 600), (90, 120, 70)); mm = C.MED.resize((380, 391), Image.LANCZOS); M.paste(mm, (20, 20), mm); label(M, "plaza emblem medallion (keyed, 1022x1052 source; shown 2 tiles across in assembly)", (20, 6))
# ---- 2. all 47 modules assembled with paver fill on grass ----
idx = json.load(open("cut/road/road_autotile_index.json")); am = np.asarray(Image.open("cut/road/road_mask_atlas.png"), float)/255; ao = np.asarray(Image.open("cut/road/road_kerb_overlay_atlas.png"), float)
P = C.tile_at(C.TILES["PAVER_A"], 8*140, 6*160, 0, 0); G = C.ground_field(8*140, 6*160)
tbl = Image.new("RGB", (8*140, 6*160), (0, 0, 0)); arr = np.zeros((6*160, 8*140, 3))
for i, m in enumerate(L.CASES):
    r, c = divmod(i, 8); e = idx["index"][str(m)]; mk = am[e["y"]:e["y"]+128, e["x"]:e["x"]+128, None]; ov = ao[e["y"]:e["y"]+128, e["x"]:e["x"]+128]
    y, x = r*160+16, c*140+6; g = G[y:y+128, x:x+128]; p = P[y:y+128, x:x+128]; o = g*(1-mk)+p*mk; a = ov[..., 3:4]/255; arr[y:y+128, x:x+128] = o*(1-a)+ov[..., :3]*a
tbl = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(tbl)
for i, m in enumerate(L.CASES): r, c = divmod(i, 8); d.text((c*140+6, r*160+3), f"case {m}", fill=(255, 255, 255), font=f)
tbl.save(f"{OUT}/e1_road_autotile_47_modules.png")
# ---- 3. seams: tile wrap seam + periodicity (32x20-tile test field) ----
def seam(a):
    g = luma(a); return [round(float(np.abs(g[:, 0]-g[:, -1]).mean()/np.abs(np.diff(g, axis=1)).mean()), 2), round(float(np.abs(g[0]-g[-1]).mean()/np.abs(np.diff(g, axis=0)).mean()), 2)]
R["tile_wrap_seam_ratio_hv"] = {k: seam(C.TILES[k]) for k in names}
def periodic_peak(Lm):
    h = Lm-gf(Lm, 18); h = h-h.mean(); F = np.fft.rfft2(h); ac = np.fft.irfft2(F*np.conj(F), s=h.shape); ac /= ac[0, 0]; H, W = ac.shape
    yy = np.minimum(np.arange(H), H-np.arange(H))[:, None]; xx = np.minimum(np.arange(W), W-np.arange(W))[None, :]; ac2 = ac.copy(); ac2[(yy < 60) & (xx < 60)] = -1
    iy, ix = np.unravel_index(ac2.argmax(), ac2.shape); return round(float(ac2.max()), 3), [int(ix), int(iy)]
Wt, Ht = 32*128, 20*128
plain = C.tile_at(C.TILES["GRASS_A"], Wt, Ht); blend = C.ground_field(Wt, Ht)
R["periodicity_32x20_tiles"] = {"grass_single_tile_repeat": periodic_peak(luma(plain)), "grass_A_B_blended_field": periodic_peak(luma(blend)), "paver_single_tile_repeat_(running bond is periodic by nature; period 6.0 x 4.5 tiles)": periodic_peak(luma(C.tile_at(C.TILES["PAVER_A"], Wt, Ht)))}
Image.fromarray(np.clip(blend[:1280, :2048], 0, 255).astype(np.uint8)).resize((1024, 640), Image.LANCZOS).save(f"{OUT}/e1_grass_32x20_field_crop.png")
# module border continuity (assembled road, no decals)
out, Mk, ew, fw, g0 = C.build_world(); gl = luma(out); inner = np.abs(np.diff(gl, axis=1)).mean(); worst = 0; vals = []
for y in range(C.GH):
    for x in range(1, C.GW):
        if C.grid[y, x] and C.grid[y, x-1]:
            xb = x*128; v = np.abs(gl[y*128+8:(y+1)*128-8, xb]-gl[y*128+8:(y+1)*128-8, xb-1]).mean()/inner; vals.append(v)
for y in range(1, C.GH):
    for x in range(C.GW):
        if C.grid[y, x] and C.grid[y-1, x]:
            yb = y*128; v = np.abs(gl[yb, x*128+8:(x+1)*128-8]-gl[yb-1, x*128+8:(x+1)*128-8]).mean()/np.abs(np.diff(gl, axis=0)).mean(); vals.append(v)
R["road_module_border_discontinuity_ratio"] = {"borders": len(vals), "mean": round(float(np.mean(vals)), 2), "max": round(float(np.max(vals)), 2)}
# ---- 4. greyscale readability ----
full = np.asarray(Image.open(f"{OUT}/e1_assembled_17x9_1920x1080.png").convert("RGB"), float); gro = np.asarray(Image.open(f"{OUT}/e1_ground_road_only_1920x1080.png").convert("RGB"), float)
Lf, Lg = luma(full), luma(gro); info = json.load(open("cut/e1_compose_info.json")); res = {}
for nm, x0, y0, w, h in info["rects"]:
    x0, y0 = max(x0, 0), max(y0, 0); sl = (slice(y0, y0+h), slice(x0, x0+w)); diff = (np.abs(full[sl]-gro[sl]).max(2) > 10)
    if diff.sum() < 500: continue
    band = diff & ~ero(diff, iterations=3); ring = dil(diff, iterations=9) & ~dil(diff, iterations=3)
    c = abs(float(Lf[sl][band].mean()-Lg[sl][ring].mean())); det = float(np.abs(Lg[sl]-gf(Lg[sl], 6))[ring].mean()); res[nm] = {"silhouette_edge_contrast_luma": round(c, 1), "ground_local_detail_in_ring": round(det, 2), "ratio": round(c/max(det, 1e-6), 1)}
R["greyscale_readability"] = res
Image.fromarray(np.clip(np.dstack([Lf]*3), 0, 255).astype(np.uint8)).save(f"{OUT}/e1_assembled_greyscale.png")
# ---- 5. colour + lighting comparison against approved Beasts ----
bm = {}
for i in range(1, 9):
    im = np.asarray(Image.open(f"{C.ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA"), float); m = im[..., 3] > 200; rgb = im[..., :3][m]
    Lv = luma(rgb[None])[0]; hi = Lv > np.percentile(Lv, 92); bm[i] = {"sat": float(sat(rgb[None])[0].mean()*100), "luma": float(Lv.mean()/255*100), "p5": float(np.percentile(Lv, 5)/255*100), "p95": float(np.percentile(Lv, 95)/255*100), "warm_highlight_R_minus_B": float((rgb[hi, 0]-rgb[hi, 2]).mean()), "detail": float(np.abs(luma(im[..., :3])-gf(luma(im[..., :3]), 6))[m].mean())}
avgb = {k: round(float(np.mean([v[k] for v in bm.values()])), 1) for k in bm[1]}; R["beast_mean_8_battlers"] = avgb
def stats(a):
    Lv = luma(a); hi = Lv > np.percentile(Lv, 92); return {"sat": round(float(sat(a).mean()*100), 1), "luma": round(float(Lv.mean()/255*100), 1), "p5": round(float(np.percentile(Lv, 5)/255*100), 1), "p95": round(float(np.percentile(Lv, 95)/255*100), 1), "warm_highlight_R_minus_B": round(float((a[..., 0]-a[..., 2])[hi].mean()), 1), "detail": round(float(np.abs(Lv-gf(Lv, 6)).mean()), 2)}
crops = {"grass": gro[470:640, 1000:1500], "road_pavers": gro[640:790, 100:800], "earth": gro[200:330, 100:500], "forest": gro[830:1030, 40:560]}
R["ground_stats_at_gameplay_scale"] = {k: stats(v) for k, v in crops.items()}; R["ground_detail_vs_beast_detail_ratio"] = {k: round(v["detail"]/avgb["detail"], 2) for k, v in R["ground_stats_at_gameplay_scale"].items()}
cmp_ = Image.new("RGB", (1920, 760), (36, 40, 36)); d = ImageDraw.Draw(cmp_); d.text((10, 6), "100% gameplay scale (1920 px wide, 17 tiles): ground/road crops (top, no scaling) vs approved Beast battlers pasted at the same scene scale (bottom)", fill=(255, 255, 255), font=f)
x = 10
for k in ("grass", "road_pavers", "earth", "forest"):
    c = Image.fromarray(crops[k].astype(np.uint8)); c = c.crop((0, 0, min(c.width, 460), min(c.height, 300))); cmp_.paste(c, (x, 28)); d.text((x, 332), k, fill=(255, 255, 255), font=f); x += c.width+12
x = 10
for i, sc in ((1, 0.62), (2, 0.5), (3, 0.5), (4, 0.5)):
    b = Image.open(f"{C.ROOT}/client/assets/beasts/beast_ph_0{i}/beast_ph_0{i}__battler.png").convert("RGBA"); b = b.resize((round(b.width*sc), round(b.height*sc)), Image.LANCZOS); bg = Image.new("RGBA", b.size, (60, 66, 58, 255)); bg.alpha_composite(b)
    b2 = bg.crop((0, 0, min(bg.width, 440), min(bg.height, 380))); cmp_.paste(b2.convert("RGB"), (x, 350)); x += b2.width+10
cmp_.save(f"{OUT}/e1_beast_vs_ground_100pct.png")
json.dump(R, open(f"{OUT}/e1_metrics.json", "w"), indent=1); print(json.dumps(R, indent=1))
