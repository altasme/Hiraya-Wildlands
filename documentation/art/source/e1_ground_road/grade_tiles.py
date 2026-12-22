"""E1 zero-credit step 2: calm/flatten/grade the seamless tiles (wrap-aware, deterministic). Grass family matched to one recipe.
Beast benchmark (measured earlier): mean saturation ~52%, mid-frequency texture std 8.7-14.8. Ground target: saturation <= Beast mean, texture ~65-75% of Beast so the ground stays calmer."""
import numpy as np, json
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
def load(k): return np.asarray(Image.open(f"cut/tile_{k}_seamless.png").convert("RGB"), float)/255
def luma(a): return 0.299*a[..., 0]+0.587*a[..., 1]+0.114*a[..., 2]
def sat(a): mx = a.max(2); mn = a.min(2); return np.where(mx > 0, (mx-mn)/np.maximum(mx, 1e-6), 0)
def grade(a, tgt_luma, tgt_sat, c_mid, lf_keep=0.35, hue_g=0.0, fine=0.85):
    L = luma(a); lf = gf(L, 45, mode="wrap")                       # painted low-frequency light gradient
    mf = gf(L, 6, mode="wrap")                                      # mid-frequency base
    L2 = (lf.mean() + (lf-lf.mean())*lf_keep) + (mf-lf)*c_mid + (L-mf)*fine   # flatten light, compress mid contrast, keep fine grain
    a2 = a*(np.maximum(L2, 0.01)/np.maximum(L, 0.01))[..., None]
    a2 = a2*(tgt_luma/100/ max(luma(a2).mean(), 1e-6))
    g = luma(a2)[..., None]; s = sat(a2).mean(); a2 = g+(a2-g)*(tgt_sat/100/max(s, 1e-6))
    if hue_g:                                                       # pull olive/yellow toward leaf green: move a little red into blue-green balance
        a2[..., 0] *= (1-hue_g); a2[..., 2] *= (1+hue_g*0.6)
    a2 = a2*(tgt_luma/100/ max(luma(a2).mean(), 1e-6))
    return np.clip(a2, 0, 1)
REC = {"GRASS_A": (43, 47, 0.62, 0.35, 0.04), "GRASS_B": (44, 47, 0.62, 0.35, 0.04), "FOREST": (37, 42, 0.55, 0.35, 0.02), "EARTH": (46, 40, 0.60, 0.35, 0.0), "PAVER_A": (66, 36, 0.55, 0.35, 0.0)}
M = {}
FINE = {"PAVER_A": 0.62, "FOREST": 0.62}
for k, (tl, ts, c, lk, hg) in REC.items():
    a = grade(load(k), tl, ts, c, lk, hg, FINE.get(k, 0.85))
    Image.fromarray((a*255+0.5).astype(np.uint8)).save(f"cut/tile_{k}_final.png")
    L = luma(a)*100; M[k] = {"luma": round(float(L.mean()), 1), "sat_pct": round(float(sat(a).mean()*100), 1), "texture_std": round(float(np.abs(L-gf(L, 6)).mean()), 2)}; print(k, M[k])
json.dump(M, open("cut/tile_final_metrics.json", "w"), indent=1)
