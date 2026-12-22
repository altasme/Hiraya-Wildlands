"""E1 zero-credit step 1: raw generated swatches -> seamless 1280x1024 tiles (10x8 tiles at 128 px/tile) by wrap-around min-cut quilting.
No texture filter, no mirroring. Outputs cut/tile_<name>_raw_seamless.png and metrics."""
import numpy as np, glob, json, os
from PIL import Image
from scipy.ndimage import gaussian_filter1d
os.makedirs("cut", exist_ok=True)
W, H, O = 896, 704, 96
def mincut(e):  # e[y,x] -> path x per row (vertical seam through rows)
    h, w = e.shape; c = e.copy(); b = np.zeros((h, w), int)
    for y in range(1, h):
        p = c[y-1]; l = np.r_[np.inf, p[:-1]]; r = np.r_[p[1:], np.inf]
        st = np.stack([l, p, r]); a = st.argmin(0); c[y] += st.min(0); b[y] = np.arange(w) + a - 1
    x = int(c[-1].argmin()); path = np.zeros(h, int)
    for y in range(h-1, -1, -1): path[y] = x; x = b[y, x]
    return path
def stitch_h(S, W, O):  # S: (h, W+O, 3) -> (h, W, 3) with left/right edges continuous
    L = S[:, :O]; R = S[:, W:W+O]; e = ((L-R)**2).sum(2); p = mincut(e)
    xs = np.arange(O)[None, :]; m = (xs < p[:, None]).astype(float)   # use right strip left of the cut
    m = gaussian_filter1d(m, 1.3, axis=1, mode="nearest")[..., None]
    out = S[:, :W].copy(); out[:, :O] = L*(1-m) + R*m; return out
def tileable(a, W, H, O):
    t = stitch_h(a, W, O)
    return stitch_h(t.transpose(1, 0, 2), H, O).transpose(1, 0, 2)
def seam(a):
    g = a.mean(2); return round(float(np.abs(g[:, 0]-g[:, -1]).mean()/np.abs(np.diff(g, axis=1)).mean()), 2), round(float(np.abs(g[0]-g[-1]).mean()/np.abs(np.diff(g, axis=0)).mean()), 2)
M = {}
# per-material: output period (W,H), overlap O, source scale (output px per raw px). Grass family scale 0.7; paver rows 0.25 tile (32 px) => 18 rows per 576 px
CFG = {"GRASS_A": (896, 704, 96, 0.7, 0, 0), "GRASS_B": (832, 640, 96, 0.7, 20, 10), "FOREST": (896, 704, 96, 0.7, 0, 0), "EARTH": (896, 704, 96, 0.7, 0, 0), "PAVER_A": (768, 576, 64, 576/957.7, 40, 37)}
for k, (W, H, O, sc, x0, y0) in CFG.items():
    f = glob.glob(f"raw_E1_{k}_*.png")[0]; a = np.asarray(Image.open(f).convert("RGB"), float)
    hh = int(round((H+O)/sc)); ww = int(round((W+O)/sc)); assert y0+hh <= a.shape[0] and x0+ww <= a.shape[1], (k, y0+hh, x0+ww)
    S = np.asarray(Image.fromarray(a[y0:y0+hh, x0:x0+ww].astype(np.uint8)).resize((W+O, H+O), Image.LANCZOS), float)
    t = tileable(S, W, H, O)
    Image.fromarray(t.clip(0, 255).astype(np.uint8)).save(f"cut/tile_{k}_seamless.png")
    M[k] = {"size": [W, H], "scale": round(sc, 3), "raw_seam_hv": seam(a), "seamless_seam_hv": seam(t)}; print(k, M[k])
json.dump(M, open("cut/tile_seam_metrics.json", "w"), indent=1)
